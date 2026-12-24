# Laporan Project Tanya MJT

## Ringkasan

Tanya MJT adalah chatbot informasi untuk Metro Jabar Trans (MJT) di wilayah Bandung Raya. Pengguna dapat bertanya dalam bahasa sehari-hari tentang layanan seperti tarif, metode pembayaran, aturan perjalanan, koridor, feeder, dan halte kunci.

Aplikasi menggunakan pendekatan **Retrieval-Augmented Generation (RAG)**. Informasi layanan disimpan dalam knowledge base berbentuk CSV. Saat ada pertanyaan, sistem mencari potongan data yang relevan di indeks FAISS, lalu mengirim pertanyaan beserta konteks tersebut ke model Gemini untuk menyusun jawaban. Sumber yang cocok juga ditampilkan di antarmuka.

## Tujuan

- Menyediakan antarmuka tanya-jawab sederhana untuk informasi MJT.
- Mengarahkan jawaban agar merujuk pada data yang dikumpulkan dan mencantumkan sumber serta tanggal.
- Menandai informasi yang belum terverifikasi, berasal dari media, atau memiliki konflik sumber.
- Menghindari klaim tentang informasi real-time yang tidak tersedia di knowledge base, seperti posisi bus dan estimasi kedatangan.
- Menyediakan kumpulan pertanyaan uji untuk membantu mengevaluasi kualitas jawaban.

## Teknologi

| Komponen | Peran |
|---|---|
| Python | Bahasa implementasi aplikasi dan pipeline data |
| Streamlit | Antarmuka percakapan berbasis web |
| LangChain | Dokumen, pesan percakapan, dan integrasi model |
| Google Gemini | Embedding knowledge base dan pembuatan jawaban |
| FAISS | Pencarian kemiripan untuk mengambil konteks relevan |
| CSV | Penyimpanan knowledge base dan pertanyaan evaluasi |
| python-dotenv | Membaca konfigurasi lokal dari file `.env` |

## Alur kerja

1. Data pada `kb_mjt/` dibaca dan diubah menjadi dokumen. Baris data menjadi potongan teks yang dilengkapi metadata seperti kategori, status verifikasi, tanggal, dan ID sumber.
2. `build_index.py` membuat embedding untuk dokumen dan menyimpannya sebagai indeks FAISS di `faiss_mjt_db/`.
3. Ketika pengguna bertanya, aplikasi mengambil hingga lima dokumen terdekat dari indeks.
4. Dokumen yang ditemukan, pertanyaan, dan sebagian riwayat percakapan dikirim ke Gemini.
5. Jawaban serta daftar sumber ditampilkan di aplikasi Streamlit.
6. Pertanyaan yang meminta data dinamis tertentu, seperti posisi bus saat ini, ditangani oleh guardrail dan tidak diteruskan sebagai pertanyaan biasa ke model.

## Struktur project

| Path | Fungsi |
|---|---|
| `project_app.py` | Aplikasi chat Streamlit, pengelolaan riwayat, serta tampilan sumber |
| `rag.py` | Pembacaan CSV, pembentukan dokumen, retrieval FAISS, prompt, guardrail, dan pemanggilan Gemini |
| `build_index.py` | Membuat atau memperbarui indeks FAISS dari knowledge base |
| `evaluate.py` | Menjalankan pertanyaan uji dan menghitung indikator dari penilaian manual |
| `test_rag.py` | Pemeriksaan cepat fungsi RAG tanpa menjalankan aplikasi penuh |
| `kb_mjt/` | Knowledge base CSV dan dokumentasi skema/data |
| `faiss_mjt_db/` | Berkas indeks vektor FAISS yang digunakan aplikasi |
| `requirements.txt` | Daftar dependensi Python |

Knowledge base mencakup sumber, identitas layanan, koridor, halte kunci, tarif, pembayaran, aturan layanan, feeder, rencana ekspansi, FAQ, pertanyaan di luar cakupan, celah/konflik data, dan pertanyaan uji.

## Menyiapkan dan menjalankan

Gunakan Python yang mendukung dependensi pada `requirements.txt`.

```bash
pip install -r requirements.txt
```

Buat file `.env` di folder project dan masukkan kunci API Gemini:

```env
GEMINI_API_KEY=masukkan_kunci_api_anda
```

Kemudian jalankan:

```bash
python test_rag.py
python build_index.py
streamlit run project_app.py
```

Jalankan ulang `python build_index.py` setelah isi CSV knowledge base berubah. Aplikasi memerlukan indeks FAISS dan kunci API Gemini agar dapat memuat layanan embedding serta model chat.

## Evaluasi

`evaluate.py` menjalankan pertanyaan dalam `kb_mjt/uji_pertanyaan.csv` dan menulis hasil ke `hasil_uji.csv`. Kolom `benar` dapat diisi manual dengan `1` atau `0`, lalu skor indikator dihitung dengan:

```bash
python evaluate.py --skor
```

Kode evaluasi menetapkan target minimal 80% untuk pertanyaan informasi dan 90% untuk pertanyaan yang harus ditolak atau diarahkan. Nilai tersebut adalah target evaluasi, bukan hasil yang otomatis sudah tercapai.

## Batasan dan catatan data

- Chatbot tidak memiliki sumber data langsung untuk posisi armada, ETA, gangguan, atau kondisi layanan terkini. Pengguna diarahkan ke kanal resmi untuk informasi tersebut.
- Data halte yang tersedia adalah halte kunci dan tidak selalu berupa daftar lengkap atau urutan resmi per arah.
- Sebagian angka atau informasi diberi status belum diverifikasi, berasal dari pemberitaan, usang, atau konflik antarsumber. Status dan catatan tersebut perlu dipertimbangkan saat menafsirkan jawaban.
- Perubahan tarif, rute, dan aturan layanan perlu diperiksa terhadap sumber resmi terbaru.
- File indeks di `faiss_mjt_db/` perlu dibangun ulang jika data knowledge base berubah.
- Kunci API harus disimpan di `.env` lokal dan tidak dimasukkan ke repositori.

## Pengembangan lanjutan

Prioritas pengembangan yang masuk akal adalah memperbarui data dari sumber resmi, melengkapi daftar halte dan informasi operasional, meninjau konflik data, lalu menjalankan evaluasi ulang setelah perubahan knowledge base atau prompt.
