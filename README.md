# Tanya MJT

Tanya MJT adalah chatbot informasi Metro Jabar Trans (MJT) Bandung Raya. Chatbot menjadi fitur utama project ini: pengguna dapat bertanya tentang layanan MJT dengan bahasa sehari-hari dan menerima jawaban yang disusun dari knowledge base, disertai sumber jika tersedia.

Aplikasi saat ini menggunakan Streamlit, LangChain, Google Gemini, dan FAISS. Knowledge base disimpan sebagai kumpulan CSV di `kb_mjt/` dan diindeks untuk pencarian berbasis RAG (*Retrieval-Augmented Generation*).

## Fitur utama: chatbot

- Menjawab pertanyaan tentang tarif, pembayaran, aturan layanan, koridor, feeder, halte kunci, dan FAQ.
- Mengambil konteks relevan dari knowledge base sebelum meminta Gemini menyusun jawaban.
- Menampilkan sumber yang digunakan jika tersedia pada data.
- Menjaga riwayat percakapan untuk mendukung pertanyaan lanjutan.
- Mengarahkan pertanyaan tentang data langsung, seperti posisi bus atau estimasi kedatangan, ke kanal resmi karena data real-time belum tersedia.

## Rencana fitur tambahan

Fitur berikut merupakan rencana pengembangan. Chatbot tetap menjadi pusat aplikasi.

1. **FAQ tambahan sebagai sumber RAG** — teks FAQ tambahan akan dimasukkan ke knowledge base dan indeks RAG setelah materinya tersedia. Setelah CSV diperbarui, indeks FAISS perlu dibangun ulang.
2. **Peta online dan offline** — menambahkan akses peta jalur MJT yang dapat digunakan secara online dan, bila memungkinkan, tetap dibuka saat offline.
3. **Gambar jalur setiap koridor** — menampilkan gambar rute Metro Jabar Trans. Gambar yang tersedia akan ditinjau dan ditingkatkan kualitasnya agar nyaman dilihat.
4. **WhatsApp Customer Service** — menambahkan akses atau integrasi WhatsApp untuk menghubungi customer service. Detail API dan mekanisme integrasi ditentukan saat implementasi.

## Struktur project

| File/folder | Fungsi |
|---|---|
| `project_app.py` | Antarmuka chat Streamlit |
| `rag.py` | Membaca knowledge base, mengambil konteks, menyusun prompt, dan menjalankan guardrail |
| `build_index.py` | Membuat indeks FAISS dari data di `kb_mjt/` |
| `evaluate.py` | Menjalankan pertanyaan evaluasi dan menghitung indikator dari penilaian manual |
| `test_rag.py` | Pemeriksaan fungsi RAG tanpa menjalankan aplikasi penuh |
| `kb_mjt/` | Knowledge base CSV, data sumber, dan pertanyaan uji |
| `faiss_mjt_db/` | Indeks vektor FAISS untuk retrieval |

## Persiapan

Pastikan Python sudah terpasang, lalu instal dependensi:

```bash
pip install -r requirements.txt
```

Buat file `.env` di folder project dan isi kunci API Gemini:

```env
GEMINI_API_KEY=masukkan_kunci_api_anda
```

## Menjalankan aplikasi

```bash
python test_rag.py          # opsional: pemeriksaan cepat
python build_index.py       # jalankan pertama kali dan setelah data KB berubah
streamlit run project_app.py
```

Untuk menjalankan evaluasi chatbot:

```bash
python evaluate.py          # menghasilkan hasil_uji.csv
python evaluate.py --skor   # setelah kolom 'benar' diisi manual dengan 1 atau 0
```

## Knowledge base dan evaluasi

Data pada `kb_mjt/` mencakup identitas layanan, koridor, halte kunci, tarif, pembayaran, aturan layanan, feeder, rencana ekspansi, FAQ, serta sumber dan status verifikasinya. FAQ tambahan dapat dimasukkan ke alur yang sama ketika teksnya tersedia.

Pertanyaan evaluasi disimpan di `kb_mjt/uji_pertanyaan.csv`. `evaluate.py` membandingkan keluaran chatbot dengan jawaban acuan dalam berkas hasil; penilaian benar atau salah dilakukan manual sebelum skor dihitung.

## Catatan

- Simpan `GEMINI_API_KEY` di `.env` lokal dan jangan commit file tersebut.
- Chatbot menjawab berdasarkan data yang tersedia; tarif, rute, dan aturan layanan dapat berubah.
- Data knowledge base dapat memiliki status terverifikasi, konflik, belum terverifikasi, atau usang. Periksa sumber dan tanggal yang ditampilkan.
- Posisi bus dan estimasi tiba tidak disediakan oleh aplikasi saat ini.
