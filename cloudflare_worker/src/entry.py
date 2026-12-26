import html
import json
import math
import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse, parse_qs

from js import Object, fetch
from pyodide.ffi import to_js
from markdown_it import MarkdownIt
from workers import DurableObject, Response, WorkerEntrypoint
from trip import find_trip

MARKDOWN = MarkdownIt('commonmark', {'html': False})
MODELS = {'gemini': ('Gemini', 'gemini-3.5-flash-lite'), 'groq': ('Groq', 'openai/gpt-oss-20b')}
WIB = timezone(timedelta(hours=7))
DYNAMIC_PATTERNS = [
    r"\b(sekarang|saat ini|barusan)\b.*\b(di ?mana|posisi)\b",
    r"\b(di ?mana|posisi)\b.*\b(sekarang|saat ini)\b",
    r"\bposisi (bus|armada)\b",
    r"\bberapa menit lagi\b",
    r"\bkapan\b.*\b(sampai|datang|tiba|lewat)\b",
    r"\b(telat|terlambat|macet|dialihkan|gangguan)\b.*\b(sekarang|hari ini|saat ini)\b",
    r"\blive tracking\b|\btracking bus\b",
]


def response_json(value, status=200):
    return Response(json.dumps(value, ensure_ascii=False), status=status,
                    headers={"Content-Type": "application/json; charset=utf-8",
                             "Cache-Control": "no-store",
                             "X-Content-Type-Options": "nosniff",
                             "Referrer-Policy": "no-referrer",
                             "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'"})


def render_html(text):
    return MARKDOWN.render(text)


def normalize_generated_answer(text):
    text = re.sub(r"\[([^\]\n]+)\]\s*\(https?://[^)\s]+\)", r"\1", text)
    text = re.sub(r"<?https?://[^\s<>]+>?", "", text)
    text = re.sub(r"(?m)^ {0,3}#{1,6}[ \t]+", "", text)
    return text.replace("**", "").replace("__", "").strip()


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.casefold())


def rank_documents(documents, question, limit=5):
    query = Counter(tokenize(question))
    if not query:
        return []
    tokenized = [tokenize(doc["text"]) for doc in documents]
    df = Counter(token for tokens in tokenized for token in set(tokens))
    total = max(1, len(documents))
    average_length = max(1, sum(map(len, tokenized)) / total)
    ranked = []
    for document, tokens in zip(documents, tokenized):
        frequencies = Counter(tokens)
        length = max(1, len(tokens))
        score = 0.0
        for token, q_count in query.items():
            frequency = frequencies[token]
            if not frequency:
                continue
            inverse = math.log(1 + (total - df[token] + 0.5) / (df[token] + 0.5))
            score += inverse * (frequency * 2.2) / (frequency + 1.2 * (0.25 + 0.75 * length / average_length))
            if q_count > 1:
                score *= 1 + min(q_count - 1, 2) * 0.05
        if score > 0:
            ranked.append((score, document))
    ranked.sort(key=lambda row: row[0], reverse=True)
    return [document for _, document in ranked[:limit]]


class DailyQuota(DurableObject):
    async def count(self, provider, reserve):
        day = datetime.now(WIB).date().isoformat()
        sql = self.ctx.storage.sql
        sql.exec("CREATE TABLE IF NOT EXISTS quota (provider TEXT, day TEXT, used INTEGER, PRIMARY KEY (provider, day))")
        rows = sql.exec("SELECT used FROM quota WHERE provider = ? AND day = ?", provider, day).toArray()
        if not rows:
            previous = int(await self.env.MJT_QUOTA.get(f"chat:{provider}:{day}") or "0")
            sql.exec("DELETE FROM quota WHERE day < ?", day)
            sql.exec("INSERT OR IGNORE INTO quota VALUES (?, ?, ?)", provider, day, previous)

        if reserve:
            limit = min(30, int(self.env.DAILY_CHAT_LIMIT))
            result = sql.exec(
                "UPDATE quota SET used = used + 1 WHERE provider = ? AND day = ? AND used < ? RETURNING used",
                provider, day, limit,
            )
            return bool(result.toArray())
        row = sql.exec("SELECT used FROM quota WHERE provider = ? AND day = ?", provider, day).one()
        return int(row["used"] if isinstance(row, dict) else row.used)


class Default(WorkerEntrypoint):
    async def asset_json(self, path):
        asset = await self.env.ASSETS.fetch("https://mjt-assets.local/" + path.lstrip("/"))
        if not asset.ok:
            raise FileNotFoundError(path)
        return await asset.json()

    async def worker_data(self):
        return await self.asset_json("data/worker_data.json")

    def env_value(self, name, default=None):
        return getattr(self.env, name, default)

    def model_info(self, provider):
        label, model = MODELS[provider]
        return {"label": label, "model": model, "available": bool(self.env_value(f"{provider.upper()}_API_KEY"))}

    def quota_counter(self):
        return self.env.DAILY_QUOTA.getByName("mjt")

    async def quota_status(self):
        limit = min(30, int(self.env.DAILY_CHAT_LIMIT))
        models = {provider: self.model_info(provider) for provider in MODELS}
        remaining = {
            info["label"]: max(0, limit - await self.quota_counter().count(provider, False)) if info["available"] else 0
            for provider, info in models.items()
        }
        default = next((provider for provider, info in models.items() if info["available"]), "gemini")
        return {"limit": limit, "remaining": remaining, "defaultProvider": default,
                "models": models, "retrieval": "bm25"}

    async def gemini_answer(self, data, history, question, context):
        api_key = self.env_value("GEMINI_API_KEY")
        model = MODELS["gemini"][1]
        contents = []
        for turn in history[-6:]:
            contents.append({
                "role": "user" if turn["role"] == "user" else "model",
                "parts": [{"text": turn["text"][:1500]}],
            })
        contents.append({"role": "user", "parts": [{
            "text": f"KONTEKS:\n{context}\n\nPERTANYAAN PENGGUNA:\n{question}"
        }]})
        payload = {
            "system_instruction": {"parts": [{"text": data["system_prompt"]}]},
            "contents": contents,
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 900},
        }
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        body = await self.model_request(url, {"x-goog-api-key": api_key}, payload)
        candidates = body.get("candidates") or []
        parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
        answer = "".join(part.get("text", "") for part in parts if not part.get("thought")).strip()
        if not answer:
            raise RuntimeError("Gemini mengembalikan jawaban kosong.")
        return answer

    async def groq_answer(self, data, history, question, context):
        messages = [{"role": "system", "content": data["system_prompt"]}]
        messages.extend({
            "role": "user" if turn["role"] == "user" else "assistant",
            "content": turn["text"][:1500],
        } for turn in history)
        messages.append({"role": "user", "content": f"KONTEKS:\n{context}\n\nPERTANYAAN PENGGUNA:\n{question}"})
        payload = {
            "model": MODELS["groq"][1], "messages": messages, "temperature": 0.2,
            "max_completion_tokens": 900, "reasoning_effort": "low",
        }
        body = await self.model_request(
            "https://api.groq.com/openai/v1/chat/completions",
            {"Authorization": f"Bearer {self.env.GROQ_API_KEY}"}, payload,
        )
        answer = (body["choices"][0]["message"].get("content") or "").strip()
        if not answer:
            raise RuntimeError("Groq mengembalikan jawaban kosong.")
        return answer

    async def model_request(self, url, headers, payload):
        options = to_js({
            "method": "POST",
            "headers": {"Content-Type": "application/json", **headers},
            "body": json.dumps(payload, ensure_ascii=False),
        }, dict_converter=Object.fromEntries)
        result = await fetch(url, options)
        if not result.ok:
            raise RuntimeError(f"HTTP {result.status}")
        return (await result.json()).to_py()

    def selected_sources(self, documents, sources):
        by_id = {item.get("id_sumber"): item for item in sources}
        selected = {}
        for document in documents:
            meta = document.get("metadata", {})
            ids = re.split(r"[;,\s]+", meta.get("id_sumber", ""))
            for source_id in ids:
                source = by_id.get(source_id)
                if source:
                    selected[source_id] = {"judul": source.get("judul", ""),
                                           "url": source.get("url", ""),
                                           "penerbit": source.get("penerbit", ""),
                                           "tanggal_terbit": source.get("tanggal_terbit", "")}
        return list(selected.values())

    def make_context(self, documents, sources):
        by_id = {item.get("id_sumber"): item for item in sources}
        blocks = []
        for index, document in enumerate(documents, 1):
            meta = document.get("metadata", {})
            source_rows = [by_id[item] for item in re.split(r"[;,\s]+", meta.get("id_sumber", ""))
                           if item in by_id]
            source_names = "; ".join(
                f"{row.get('penerbit', '')}, {row.get('judul', '')}" for row in source_rows[:2]
            ) or "sumber tidak tercatat"
            date = meta.get("tanggal_sumber") or (
                source_rows[0].get("tanggal_terbit", "") if source_rows else ""
            ) or "tanggal tidak tersedia"
            block = (f"[{index}] {document['text']}\n"
                     f"(status: {meta.get('status_verifikasi') or 'tidak_diketahui'}; "
                     f"tanggal: {date}; sumber: {source_names})")
            if meta.get("catatan") and not (meta.get("status_verifikasi") or "").startswith("terverifikasi"):
                block += f"\nCatatan data: {meta['catatan']}"
            blocks.append(block)
        return "\n\n".join(blocks)

    async def fetch(self, request):
        url = urlparse(request.url)
        query = parse_qs(url.query)
        if url.path == "/api/quota" and request.method == "GET":
            return response_json(await self.quota_status())

        if url.path == "/api/features" and request.method == "GET":
            data = await self.worker_data()
            return response_json({"faq": data["faq"], "offline": data["offline"], "images": data["images"]})

        if url.path == "/api/map" and request.method == "GET":
            data = await self.worker_data()
            code = query.get("code", ["ALL"])[0]
            routes = [route for route in data["routes"] if code == "ALL" or route["code"] == code]
            if not routes:
                return Response("Rute tidak ditemukan", status=404)
            asset = await self.env.ASSETS.fetch("https://mjt-assets.local/metro_map.html")
            template = await asset.text()
            embedded = json.dumps(routes, ensure_ascii=False).replace("<", "\\u003c")
            return Response(template.replace("__ROUTE_DATA__", embedded),
                            headers={"Content-Type": "text/html; charset=utf-8"})

        if url.path in ("/api/image", "/api/offline") and request.method == "GET":
            code = query.get("code", [""])[0].upper()
            if not re.fullmatch(r"K[1-6]|FD[12]", code):
                return Response("Rute tidak ditemukan", status=404)
            data = await self.worker_data()
            if url.path == "/api/image":
                image = data["image_files"].get(code)
                if not image:
                    return Response("Gambar tidak ditemukan", status=404)
                return await self.env.ASSETS.fetch("https://mjt-assets.local/route-images/" + image)
            directions = [item for item in data["offline"] if item["code"] == code]
            if not directions:
                return Response("Urutan halte tidak ditemukan", status=404)
            sections = []
            for direction in directions:
                stops = "".join(f"<li>{html.escape(stop)}</li>" for stop in direction["stops"])
                sections.append(f"<h2>Arah {html.escape(direction['direction'])}</h2><ol>{stops}</ol>")
            doc = ("<!doctype html><html lang='id'><meta charset='utf-8'>"
                   "<meta name='viewport' content='width=device-width, initial-scale=1'>"
                   f"<title>Halte {code}</title><h1>Urutan halte {code}</h1>{''.join(sections)}</html>")
            return Response(doc, headers={"Content-Type": "text/html; charset=utf-8",
                                          "Content-Disposition": f'attachment; filename="mjt-{code.lower()}.html"'})

        if url.path == "/api/chat" and request.method == "POST":
            try:
                size = int(request.headers.get("Content-Length", "0"))
                if size <= 0 or size > 100_000:
                    raise ValueError
                body = await request.json()
                question = body["question"].strip()
                history = body.get("history", [])[-6:]
                provider = body.get("provider") or "gemini"
                if (provider not in MODELS or not 0 < len(question) <= 500 or not all(
                    item["role"] in ("user", "bot") and isinstance(item["text"], str) for item in history
                )):
                    raise ValueError
            except (ValueError, KeyError, TypeError, AttributeError):
                return response_json({"error": "Pertanyaan tidak valid atau melebihi 500 karakter."}, 400)

            if any(re.search(pattern, question.casefold()) for pattern in DYNAMIC_PATTERNS):
                return response_json({
                    "text": "Saya belum punya data langsung untuk posisi bus, estimasi kedatangan, atau gangguan layanan. Silakan cek kanal resmi Dishub Jabar atau aplikasi MitraDarat.",
                    "html": "<p>Saya belum punya data langsung untuk posisi bus, estimasi kedatangan, atau gangguan layanan. Silakan cek kanal resmi Dishub Jabar atau aplikasi MitraDarat.</p>",
                    "sources": [],
                })

            data = await self.worker_data()
            trip = find_trip(question, data["trip_network"])
            if trip:
                answer, sources = trip
                return response_json({"text": answer, "html": render_html(answer), "sources": sources})

            model = self.model_info(provider)
            if not model["available"]:
                return response_json({"error": f"{model['label']} belum dikonfigurasi di Cloudflare Worker."}, 503)
            try:
                chosen = rank_documents(data["documents"], question)
                context = self.make_context(chosen, data["sources"])[:6000]
                if not await self.quota_counter().count(provider, True):
                    return response_json({"error": "Kuota model ini habis. Kuota kembali pukul 00.00 WIB."}, 429)
                generate = self.gemini_answer if provider == "gemini" else self.groq_answer
                answer = normalize_generated_answer(await generate(data, history, question, context))
                return response_json({"text": answer, "html": render_html(answer),
                                      "sources": self.selected_sources(chosen, data["sources"])})
            except Exception as error:
                print(f"Tanya MJT {provider}: {type(error).__name__}")
                if isinstance(error, RuntimeError) and str(error) == "HTTP 429":
                    return response_json({"error": f"{model['label']} sedang membatasi pemakaian. Coba lagi nanti."}, 429)
                return response_json({"error": f"{model['label']} belum bisa menjawab. Coba lagi nanti."}, 503)

        if not url.path.startswith("/api/"):
            return await self.env.ASSETS.fetch(request)
        return Response("Endpoint tidak ditemukan", status=404)
