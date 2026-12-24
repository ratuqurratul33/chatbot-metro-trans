"""Serve Tanya MJT and its data and chat endpoints."""
import argparse
import json
import mimetypes
import os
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
from backend.quota import quota_error, quota_status

ROOT = Path(__file__).resolve().parent
FRONTEND = ROOT / "frontend" / "dist"
MARKDOWN = MarkdownIt("commonmark", {"html": False})


@cache
def resources(provider):
    return rag.get_llm(provider), rag.load_index(rag.get_embeddings())


def data_file(name):
    return json.loads((ROOT / "data" / "routes" / name).read_text(encoding="utf-8"))


def render_faq_answer(answer):
    answer = re.sub(
        r"(?<=[.!?]) (?=(?:Layanan MJT|Sejak tanggal|Selain itu|Metro Jabar Trans juga|Informasi ETA|Aplikasi ini)\b)",
        "\n\n", answer,
    )
    answer = re.sub(r"(?m)^(- .+)\n(?=[A-Z])", r"\1\n\n", answer)
    return MARKDOWN.render(answer)


class App(BaseHTTPRequestHandler):
    def handle(self):
        try:
            super().handle()
        except ConnectionError:
            return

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
            index = FRONTEND / "index.html"
            if not index.is_file():
                return self.respond("Build frontend terlebih dahulu dengan npm --prefix frontend run build.",
                                    "text/plain; charset=utf-8", 503)
            return self.respond(index.read_bytes())
        if url.path == "/api/quota":
            return self.json({
                **quota_status(), "models": rag.model_options(), "defaultProvider": rag.default_provider(),
            })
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
                "faq": [{"question": q, "answer": render_faq_answer(a)} for _, q, a in rag.read_official_faq()],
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
        if not url.path.startswith("/api/"):
            path = (FRONTEND / url.path.lstrip("/")).resolve()
            if path.is_relative_to(FRONTEND) and path.is_file():
                kind = {
                    ".js": "text/javascript",
                    ".webmanifest": "application/manifest+json",
                }.get(path.suffix) or mimetypes.guess_type(path.name)[0] or "application/octet-stream"
                return self.respond(path.read_bytes(), kind)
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
            provider = data.get("provider") or rag.default_provider()
            if provider not in ("gemini", "groq"):
                raise ValueError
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
                messages.extend((HumanMessage if row["role"] == "user" else AIMessage)(row["text"][:1500])
                                for row in history)
                if not rag.model_options()[provider]["available"]:
                    return self.json({"error": "API key model ini belum tersedia di server."}, 503)
                answer, sources = rag.ask(*resources(provider), messages, question)
            return self.json({"text": answer, "html": MARKDOWN.render(answer), "sources": sources})
        except Exception as error:
            limit = quota_error(error)
            if limit:
                return self.json({"error": f"{limit} Peta, FAQ, dan rute dari data halte tetap tersedia."}, 429)
            return self.json({"error": "Chat belum bisa menjawab. Periksa konfigurasi penyedia model dan indeks FAISS."}, 503)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=int(os.getenv("PORT", "8501")))
    args = parser.parse_args()
    with ThreadingHTTPServer((args.host, args.port), App) as server:
        print(f"Tanya MJT siap di http://{args.host}:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
