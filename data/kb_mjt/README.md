# Knowledge base MJT (Metro Jabar Trans) untuk RAG, versi 2

Dikumpulkan 3 Desember 2026. Setiap baris punya `id_sumber` yang merujuk ke `sumber.csv`.
Laporan lengkap (metode, temuan, konflik, celah) ada di dokumen Docs "Laporan Pengumpulan Data Metro Jabar Trans (MJT) untuk Knowledge Base RAG".

## File dan fungsinya

| File | Isi | Dipakai untuk |
|---|---|---|
| sumber.csv | 24 sumber: jenis (resmi/media/pembanding/arsip), tanggal, URL, `cara_akses` | sitasi dan bobot sumber |
| identitas_layanan.csv | nama, rebranding, koridor vs feeder, armada, operator, penumpang, pendanaan, rencana | pertanyaan "apa itu MJT" |
| koridor.csv | 6 koridor + 2 feeder; angka Laporan Apr 2026 dan Wikipedia berdampingan | rute, jam, operator, angka teknis |
| halte_kunci.csv | halte kunci per koridor + urutan 17 titik K1 (belum diverifikasi) | tanya halte |
| tarif.csv | tarif aktif dan tarif lama (ditandai usang) | tanya tarif |
| pembayaran.csv | e-money, QRIS, QRIS TAP, KMT | tanya cara bayar |
| aturan_layanan.csv | transfer 120 menit, cara naik, aturan di bus | tanya aturan |
| feeder.csv | FD-1, FD-2, rencana FD-3 | tanya feeder |
| rencana_ekspansi.csv | BRT01-18 (rencana) dan daftar lama R01-R20 (usang) | mencegah rute rencana dijawab sebagai aktif |
| faq.csv | 32 tanya-jawab bahasa sehari-hari | retrieval utama |
| di_luar_cakupan.csv | pola pertanyaan yang ditolak/diarahkan + respons | system prompt dan guardrail |
| celah_data_dan_konflik.csv | 17 celah dan konflik, dengan `status_terkini` | Bagian 3E dokumen dan daftar tugas data |
| uji_pertanyaan.csv | 23 pertanyaan uji + jawaban acuan | indikator keberhasilan 1 dan 2 |

## Kolom penting

- `status_verifikasi`: `terverifikasi_resmi` (dibaca dari rilis Pemprov), `terverifikasi_media`, `belum_diverifikasi` (satu sumber sekunder), `konflik`, `usang`.
- `status_aktif`: `ya`, `tidak`, atau `rencana`. Filter `status_aktif = ya` saat retrieval.
- `cara_akses` (di `sumber.csv`): `dibaca_penuh`, `cuplikan`, `cuplikan_gagal_dibuka`, atau `judul_saja`. Angka dari sumber non-`dibaca_penuh` perlu dicek ulang sebelum dikutip.
- `koridor.csv` menyimpan dua set angka (`*_laporan_apr2026` dari kutipan media, `*_s08` dari Wikipedia). Pakai set laporan sebagai utama dan sebut tanggalnya bila keduanya berbeda.

## Saran ingest

1. Satu baris = satu chunk. Gabungkan kolom bermakna jadi teks (`pertanyaan + jawaban` untuk faq, `topik + isi` untuk aturan dan identitas) dan simpan sisanya sebagai metadata.
2. Jangan embed kolom `catatan`; simpan sebagai metadata dan tampilkan bila `status_verifikasi` bukan `terverifikasi_*`.
3. Untuk pertanyaan angka (tarif, jam, halte, bus), prioritaskan `terverifikasi_resmi`, lalu `terverifikasi_media`; bila `konflik`, jawab dengan rentang dan sebut sumbernya.
4. Wajibkan jawaban menyebut sumber dan tanggal (ambil dari `sumber.csv`).

## Keterbatasan

- Daftar halte lengkap per arah belum ada. K1 punya urutan dari satu panduan sekunder; K2-K6 hanya halte kunci.
- Angka koridor (panjang, bus, halte, operator, porsi penumpang) berasal dari kutipan Laporan Operasional April 2026 di media, bukan dokumen asli.
- 15 dari 24 sumber hanya terlihat sebagai cuplikan atau judul (lihat `cara_akses`).
- Tarif feeder, frekuensi bus, dan peraturan tarif tidak ditemukan.
- Pembuatan ulang: `python3 build_kb.py <folder_output>` (skrip terlampir).
