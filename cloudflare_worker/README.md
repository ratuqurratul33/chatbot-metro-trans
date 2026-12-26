# Tanya MJT di Cloudflare Workers

Frontend React dan API berjalan di Worker yang sama. RAG mencari dokumen lokal dengan BM25. Gemini dan Groq hanya dipanggil untuk generasi jawaban. Rute yang ditemukan dari data peta dijawab langsung oleh Worker.

## Build dan deploy

Dari root proyek:

```powershell
npm.cmd --prefix frontend run build
.venv\Scripts\python.exe scripts\package_cloudflare_worker.py
Set-Location cloudflare_worker
..\.venv\Scripts\uv.exe run pywrangler deploy
```

Atur kunci tiap penyedia sebagai secret Worker. Perintah ini meminta nilai kunci secara interaktif.

```powershell
..\.venv\Scripts\uv.exe run pywrangler secret put GEMINI_API_KEY
..\.venv\Scripts\uv.exe run pywrangler secret put GROQ_API_KEY
```

Worker memakai Google Gemini 3.5 Flash-Lite (`gemini-3.5-flash-lite`) dan OpenAI GPT-OSS 20B melalui Groq (`openai/gpt-oss-20b`). Penghitung SQLite Durable Object membatasi maksimal 30 percobaan panggilan per penyedia per hari, dengan reset pukul 00.00 WIB. Namespace KV lama dipakai untuk membaca pemakaian yang sudah tercatat saat migrasi.

[Batas Workers Free](https://developers.cloudflare.com/workers/platform/limits/) berlaku terpisah. Pertahankan proyek Gemini pada Free Tier dan organisasi Groq pada Free Plan untuk pemakaian tanpa tagihan AI. Batas aplikasi tidak mengubah paket atau penagihan penyedia.

- [Harga Gemini](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite)
- [Batas Groq Free Plan](https://console.groq.com/docs/rate-limits)
