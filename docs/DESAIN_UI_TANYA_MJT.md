# Struktur Desain UI Baru — Tanya MJT

Dokumen ini merancang pemisahan antarmuka **Tanya MJT** menjadi dua mode utama menggunakan **pill toggle switch**:

1. **Chat MJT** — Fokus penuh pada percakapan AI Agent (RAG + pencari rute perjalanan).
2. **Fitur MJT** — Hub fitur tambahan penumpang (Peta, Cari Rute, Gambar Jalur, Tarif & Bayar, FAQ Resmi, WhatsApp CS).

Inspirasi struktur mengadaptasi pola navigasi dua-tab bersih pada referensi aplikasi (desktop: toggle di tengah header atas; mobile: *floating pill toggle* di bawah layar), dengan identitas visual dan warna rute **Metro Jabar Trans (MJT)**.

---

## 1. Tujuan Perubahan

- **Fokus percakapan:** Saat membuka chatbot, pengguna langsung disambut layar chat yang lapang tanpa gangguan tab `Peta`, `FAQ`, `Gambar jalur`, `WhatsApp` di atas setiap pesan.
- **Pemisahan fungsi jelas:** Alat bantu non-AI (peta, gambar jalur, FAQ statis, WhatsApp) berkumpul di satu ruang khusus **Fitur MJT**.
- **Satu jempol di mobile:** Toggle mengambang di bagian bawah layar memudahkan perpindahan mode saat dipegang satu tangan.
- **Jembatan dua arah:** Dari halaman **Fitur MJT**, pengguna dapat langsung menekan *Tanya di Chat MJT* pada kartu rute atau FAQ untuk kembali ke chat dengan pertanyaan yang sudah terisi.

---

## 2. Peta Navigasi & Struktur Responsif

### A. Desktop (`>= 769px`)

```text
+-------------------------------------------------------------------+
| [Logo] Tanya MJT       (  [Chat MJT]  |  Fitur MJT  )   Riwayat  +Chat baru |
+-------------------------------------------------------------------+
|                                                                   |
|                    ( Konten Aktif: Chat / Fitur )                 |
|                                                                   |
+-------------------------------------------------------------------+
```

- **Kiri Header:** Ikon bus/rute + wordmark `Tanya MJT`.
- **Tengah Header:** *Pill toggle* putih dengan bayangan lembut berisi 2 tab:
  - `Chat MJT` (aktif: latar biru lembut `#E8EEFF`, teks `#254EDB`)
  - `Fitur MJT` (non-aktif: transparan, teks `#475569`)
- **Kanan Header:** Aksi sekunder `Riwayat` (membuka panel riwayat chat) dan `Chat baru` (reset percakapan).

### B. Mobile (`<= 768px`)

```text
+-------------------------------+
| [Logo] Tanya MJT     Riwayat +|
+-------------------------------+
|                               |
|   ( Konten Aktif:             |
|     Chat / Fitur )            |
|                               |
|   [ Input Chat (saat Chat) ]  |
|                               |
|   (  [Chat MJT] | Fitur MJT ) |  <- Floating bottom pill toggle
+-------------------------------+
```

- **Header Atas:** Ringkas (brand di kiri, tombol `Riwayat` dan ikon `Chat baru` di kanan).
- **Toggle Bawah Mengambang:** Posisi `fixed` di tengah bawah layar, menghormati `env(safe-area-inset-bottom)`.
- **Padding Bawah Konten:** Diberi jarak aman (`>= 88px`) agar daftar rute atau input chat tidak tertutup toggle.

---

## 3. Rincian Mode 1: Chat MJT (AI Agent)

### Status Awal (Belum Ada Pesan)
1. **Orb / Ikon Visual** kecil di tengah dengan gradasi biru–teal lembut.
2. **Sapaan Dinamis:** `Selamat pagi / siang / sore / malam!` (teks sekunder).
3. **Judul Utama:** `Ada yang bisa saya bantu?` (tebal, `clamp(1.6rem, 3.2vw, 2.25rem)`).
4. **Grid Saran Pertanyaan (2×2):** 4 tombol kapsul putih dengan ikon pastel:
   - `Tarif pelajar` → *"Berapa tarif MJT untuk pelajar?"*
   - `Beda koridor & feeder` → *"Apa bedanya bus koridor dan feeder?"*
   - `Pindah rute bayar lagi?` → *"Pindah rute bayar lagi nggak?"*
   - `Bayar pakai QRIS` → *"Bisa bayar pakai QRIS?"*
5. **Input Bar Pill Besar:** Placeholder *"Tulis pesan, contoh: dari UNPAD Jatinangor ke IP naik apa?"* + tombol kirim bulat di kanan.
6. **Catatan Kaki Tipis:** *"Jawaban dari knowledge base MJT · Posisi bus real-time belum tersedia."*

### Status Percakapan Aktif
- Pesan pengguna tampil di kanan (bubble biru lembut).
- Pesan AI tampil di kiri (kartu putih tipis + avatar ikon bus) dengan expander **`Lihat sumber`** dari metadata CSV (bukan karangan LLM).
- Area sambutan menghilang otomatis setelah pesan pertama terkirim.
- Tombol `Chat baru` mengembalikan layar ke status awal.

---

## 4. Rincian Mode 2: Fitur MJT (Hub Informasi & Alat)

Mengadaptasi struktur bersih dari layar menu referensi (grid ikon bulat pastel + strip status + daftar item di bawah):

### A. Grid Fitur Utama (3 kolom × 2 baris di mobile & desktop)
| Ikon Pastel | Label | Fungsi / Sumber Data |
|---|---|---|
| Biru (`#E8EEFF`) | **Peta Rute** | Membuka peta interaktif Leaflet dari `metro_routes.json` & `metro_stops.json` |
| Hijau mint (`#E3F7EE`) | **Cari Rute** | Form asal–tujuan yang terhubung ke logika `metro_trip.py` (langsung / 1× transit) |
| Kuning lembut (`#FEF3DC`) | **Gambar Jalur** | Galeri skema & foto rute dari folder `Foto Rute/` |
| Oranye lembut (`#FDEAE7`) | **Tarif & Bayar** | Ringkasan tarif & metode bayar (QRIS, QRIS Tap, KUE) dari `kb_mjt/tarif.csv` & `pembayaran.csv` |
| Ungu lembut (`#F1EAFF`) | **FAQ Resmi** | 12 pertanyaan resmi dari `faq metro trans resmi.txt` |
| Biru langit (`#E1F4F8`) | **WhatsApp CS** | Tautan langsung ke layanan pelanggan resmi MJT |

### B. Strip Ringkasan Cepat (Pill Bar)
Satu baris kapsul lembut di bawah grid ikon:
- **`6 koridor aktif ›`** (membuka daftar / filter K1–K6)
- **`2 jalur feeder ›`** (membuka daftar / filter FD1–FD2)

### C. Daftar Jalur & Layanan
Daftar baris bersih dengan badge kode rute memakai warna asli dari `metro_routes.json`:

| Kode | Warna | Rute | Jam Operasional |
|---|---|---|---|
| `K1` | `#00A64F` | Leuwipanjang – Soreang | 04:40–20:30 |
| `K2` | `#ED1C24` | Kota Baru Parahyangan – Alun-Alun Bandung | 04:30–20:00 |
| `K3` | `#562B63` | Baleendah – BEC | 04:30–20:00 |
| `K4` | `#2E3192` | Leuwipanjang – Unpad Dipatiukur (Dago) | 04:30–20:30 |
| `K5` | `#EC008C` | Unpad Dipatiukur – Unpad Jatinangor (via Tol) | 04:30–19:30* |
| `K6` | `#F04B23` | Leuwipanjang – Majalaya | 06:00–14:00* |
| `FD1` | `#22B473` | Simpang Soetta Kiaracondong – Pasar Baru ABC | 05:00–20:00 |
| `FD2` | `#C0282C` | Simpang Cicadas Kiaracondong – Plaza Telkom Rajawali | 05:00–20:00 |

*\*K5 dan K6 memiliki catatan perbedaan jam akhir antar sumber di `kb_mjt/koridor.csv`; tampilkan label catatan kecil agar pengguna tetap waspada.*

Mengetuk salah satu baris membuka ringkasan rute (operator, panjang, status verifikasi) dengan tombol **`Tanya rute ini di Chat`**.

---

## 5. Design Tokens

| Token | Nilai | Penggunaan |
|---|---|---|
| `--bg-canvas` | `#F6F8FC` + radial wash biru `#E0EDFF` & lavender `#EFE8FF` | Latar lembut seperti referensi |
| `--surface` | `#FFFFFF` | Kartu, pill toggle, input bar, modal |
| `--surface-soft` | `#EEF3FA` | Strip ringkasan, hover ringan |
| `--border` | `#E3E9F2` | Garis pemisah & border kartu tipis |
| `--text-primary` | `#0F172A` | Judul & teks utama |
| `--text-secondary` | `#64748B` | Subtitle, keterangan, placeholder |
| `--accent` | `#2E4EE6` | Tab aktif, tombol kirim, tautan |
| `--accent-soft` | `#E8EEFF` | Latar pill aktif & bubble user |
| `--radius-pill` | `999px` | Toggle, input bar, tombol kirim |
| `--radius-card` | `20px` | Chip saran & kartu konten |
| `--shadow-soft` | `0 8px 24px rgba(15, 23, 42, 0.06)` | Floating toggle & input bar |

Tipografi: **Plus Jakarta Sans** (fallback: `system-ui, -apple-system, sans-serif`).

---

## 6. Pemetaan ke Kode Project Saat Ini

Jika desain ini diterapkan langsung ke aplikasi Streamlit yang ada:

| Bagian Desain | File Tujuan |
|---|---|
| Toggle `Chat MJT` / `Fitur MJT` | `project_app.py` (ganti `st.segmented_control` 4 tab dengan 2 mode utama) |
| Panel `Fitur MJT` (grid 3×2 + daftar koridor) | `metro_tools.py` (tambahkan tampilan hub sebelum membuka sub-alat Peta/FAQ/Gambar Jalur) |
| Styling header sticky, bottom floating toggle (mobile), orb sapaan, chip 2×2 | `metro.css` |
| Data daftar koridor & feeder | `kb_mjt/koridor.csv`, `kb_mjt/feeder.csv`, `metro_routes.json` |
| Logika pencari rute cepat dari hub | `metro_trip.py` |

## Menjalankan UI React dan PWA

Dari root proyek, instal dependensi Python dan frontend, buat build Vite, lalu jalankan server aplikasi.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm --prefix frontend ci
npm --prefix frontend run build
.\.venv\Scripts\python.exe app.py
```

Untuk mengembangkan UI dengan pemuatan ulang otomatis, jalankan `npm --prefix frontend run dev` saat backend berjalan di port 8501. Uji fitur instalasi dan offline memakai build produksi. Browser memerlukan HTTPS saat deploy atau localhost saat pengujian.

PWA menyimpan antarmuka. FAQ, urutan halte, gambar, dan unduhan HTML dapat dibuka offline setelah responsnya tersimpan. Chat AI dan peta jalan memakai koneksi internet. Browser dapat menghapus cache jika ruang penyimpanan dibutuhkan.
