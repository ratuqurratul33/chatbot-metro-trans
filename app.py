"""Serve the Tanya MJT prototype and its local data and chat endpoints."""
import argparse
import json
import re
from functools import cache
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit
from pathlib import Path

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from markdown_it import MarkdownIt

from backend import rag
from backend.metro_trip import find_trip, network

ROOT = Path(__file__).resolve().parent
MARKDOWN = MarkdownIt("commonmark", {"html": False})


@cache
def resources():
    return rag.get_llm(), rag.load_index(rag.get_embeddings())


def data_file(name):
    return json.loads((ROOT / "data" / "routes" / name).read_text(encoding="utf-8"))


class App(BaseHTTPRequestHandler):
    def respond(self, value, kind="text/html; charset=utf-8", status=200, filename=None):
        data = value.encode("utf-8") if isinstance(value, str) else value
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.end_headers()
        self.wfile.write(data)

    def json(self, value, status=200):
        self.respond(json.dumps(value), "application/json; charset=utf-8", status)

    def do_GET(self):
        url = urlsplit(self.path)
        code = parse_qs(url.query).get("code", ["ALL"])[0]
        if url.path == "/":
            return self.respond((ROOT / "frontend" / "index.html").read_bytes())
        if url.path == "/api/map":
            geometry = data_file("metro_routes.json")
            stops = data_file("metro_stops.json")
            routes = [
                {"code": key, "label": f"{key} · {row['nama_rute']}", "color": geometry[key]["color"],
                 "lines": geometry[key]["lines"], **stops.get(key, {})}
                for row in rag.read_csv("koridor.csv") if (key := row["kode"]) in geometry
                and (code == "ALL" or code == key)
            ]
            if not routes:
                return self.send_error(404)
            template = (ROOT / "frontend" / "metro_map.html").read_text(encoding="utf-8")
            return self.respond(template.replace("__ROUTE_DATA__", json.dumps(routes).replace("<", "\\u003c")))
        if url.path == "/api/features":
            return self.json({
                "faq": [{"question": q, "answer": MARKDOWN.render(a)} for _, q, a in rag.read_official_faq()],
                "offline": [
                    {"code": route, "direction": direction, "stops": [point[0] for point in points]}
                    for route, direction, points in network() if route.startswith("K")
                ],
                "images": [p.stem.upper() for p in (ROOT / "assets" / "route-images").iterdir()
                           if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}],
            })
        if url.path in ("/api/image", "/api/offline") and re.fullmatch(r"K[1-6]|FD[12]", code):
            if url.path == "/api/image":
                types = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
                for path in (ROOT / "assets" / "route-images").iterdir():
                    if path.is_file() and path.stem.upper() == code and path.suffix.lower() in types:
                        return self.respond(path.read_bytes(), types[path.suffix.lower()])
            else:
                directions = [(direction, points) for route, direction, points in network() if route == code]
                if directions:
                    sections = []
                    for direction, points in directions:
                        items = "".join(f"<li>{escape(name)}</li>" for name, _, _ in points)
                        sections.append(f"<h2>Arah {escape(direction)}</h2><ol>{items}</ol>")
                    return self.respond(
                        f'<!doctype html><html lang="id"><meta charset="utf-8">'
                        f'<meta name="viewport" content="width=device-width, initial-scale=1">'
                        f'<title>Halte {code}</title><h1>Urutan halte {code}</h1>{"".join(sections)}</html>',
                        filename=f"mjt-{code.lower()}.html",
                    )
        self.send_error(404)

    def do_POST(self):
        if self.path != "/api/chat":
            return self.send_error(404)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 100_000 or self.headers.get_content_type() != "application/json":
                raise ValueError
            data = json.loads(self.rfile.read(size))
            question = data["question"].strip()
            history = data.get("history", [])[-6:]
            if not 0 < len(question) <= 500 or not all(
                row["role"] in ("user", "bot") and isinstance(row["text"], str) for row in history
            ):
                raise ValueError
        except (ValueError, KeyError, TypeError, AttributeError):
            return self.json({"error": "Pertanyaan tidak valid atau melebihi 500 karakter."}, 400)
        try:
            direct = rag.check_dynamic(question)
            trip = find_trip(question) if not direct else None
            if direct or trip:
                answer, sources = (direct, []) if direct else trip
            else:
                messages = [SystemMessage(rag.build_system_prompt())]
                messages.extend((HumanMessage if row["role"] == "user" else AIMessage)(row["text"][:12000])
                                for row in history)
                answer, sources = rag.ask(*resources(), messages, question)
            return self.json({"text": answer, "html": MARKDOWN.render(answer), "sources": sources})
        except Exception:
            return self.json({"error": "Chat belum bisa menjawab. Periksa konfigurasi Gemini dan indeks FAISS."}, 503)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8501)
    port = parser.parse_args().port
    print(f"Tanya MJT siap di http://127.0.0.1:{port}", flush=True)
    with ThreadingHTTPServer(("127.0.0.1", port), App) as server:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
