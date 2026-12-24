#!/usr/bin/env python3
"""Bangun knowledge base CSV untuk chatbot informasi Metro Jabar Trans (MJT), versi 2.
Semua isi berasal dari sumber di sumber.csv (diakses 2026-12-03).
Jalankan: python3 build_kb.py <folder_output>
"""
import csv
import glob
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
AKSES = "2026-12-03"


def tulis(nama, header, rows):
    path = os.path.join(OUT, nama)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
        w.writerow(header)
        for r in rows:
            assert len(r) == len(header), (nama, r)
            w.writerow(r)


# ---------------------------------------------------------------- sumber
# (id, judul, penerbit, jenis, tanggal_terbit, url, cara_akses, catatan)
sumber = [
    ("S01", "Bey Machmudin luncurkan rebranding BRT jadi Metro Jabar Trans", "Pemprov Jabar (jabarprov.go.id)", "resmi", "2025-01-01",
     "https://jabarprov.go.id/en/berita/bey-machmudin-luncurkan-rebranding-brt-jadi-metro-jabar-trans-komitmen-pemdaprov-jabar-17004", "dibaca_penuh",
     "Peluncuran 31 Des 2024, alasan rebranding, lima koridor. Tidak memuat tarif dan pembayaran."),
    ("S02", "Naik bus Metro Jabar Trans lebih asyik dan nyaman, ini caranya", "Pemprov Jabar (jabarprov.go.id)", "resmi", "2025-01-19",
     "https://jabarprov.go.id/en/berita/naik-bus-metro-jabar-trans-lebih-asyik-dan-nyaman-ini-dia-caranya-17189", "dibaca_penuh",
     "Jam operasional enam koridor, tarif, cara daftar tarif khusus, kursi prioritas."),
    ("S03", "Dishub Jabar dan BI Jabar luncurkan QRIS di feeder MJT", "Pemprov Jabar (jabarprov.go.id)", "resmi", "2025-10-24",
     "https://jabarprov.go.id/en/berita/dishub-jabar-dan-bank-indonesia-jabar-luncurkan-pemakaian-qris-di-feeder-metro-jabar-tran-21634", "dibaca_penuh",
     "95 bus + 22 kendaraan feeder, QRIS TAP. Tidak menyebut nama rute feeder dan tarif."),
    ("S04", "Makin hemat, MJT terapkan sistem transit gratis tanpa biaya tambahan", "Good News From Indonesia", "media", "2026-05-30",
     "https://www.goodnewsfromindonesia.id/network/content/makin-hemat-metro-jabar-trans-terapkan-sistem-transit-gratis-tanpa-biaya-tambahan-eloOiK", "dibaca_penuh",
     "Transfer 120 menit (dulu 90), tarif Rp4.900 dan Rp2.000, daftar kartu, non-tunai penuh."),
    ("S05", "Jabar gelontorkan Rp121 miliar untuk MJT, 2026 harus sharing dengan Bandung Raya", "ANTARA Jabar", "media", "2025-01-02",
     "https://jabar.antaranews.com/berita/570146/jabar-gelontorkan-rp121-miliar-untuk-mjt-tapi-2026-harus-sharing-dengan-bandung-raya", "dibaca_penuh",
     "Tarif Rp4.900 dan Rp2.000 (pelajar dan lansia), anggaran APBD 2025 sekitar Rp121 miliar untuk 85 bus, rencana cost sharing 2026. Tidak menyebut pergub."),
    ("S06", "Metro Jabar Trans, menjawab macet dan menghadapi tantangan keberlanjutan (kolom Djoko Setijowarno)", "RM.id", "media", "2026-05-28",
     "https://rm.id/baca-berita/kolom/312436/metro-jabar-trans-menjawab-macet-dan-menghadapi-tantangan-keberlanjutan", "cuplikan_gagal_dibuka",
     "Halaman gagal dibuka. Dari cuplikan: Laporan Operasional April 2026 (panjang, bus, halte per koridor), operator DAMRI/Big Bird/Kobanter Baru, porsi penumpang, transfer 120 menit."),
    ("S07", "Metro Jabar Trans jadi solusi mobilitas Bandung Raya, namun tantangan pendanaan armada dan kemacetan masih membayangi", "Good News From Indonesia", "media", "2026-06-21",
     "https://www.goodnewsfromindonesia.id/2026/06/21/metro-jabar-trans-jadi-solusi-mobilitas-bandung-raya-namun-tantangan-pendanaan-armada-dan-kemacetan-masih-membayangi", "dibaca_penuh",
     "Ringkasan Laporan April 2026: 6 koridor + 2 feeder, porsi penumpang, profil penumpang, tantangan. Operator tidak disebut."),
    ("S08", "Metro Jabar Trans (Wikipedia EN)", "Wikipedia", "pembanding", "",
     "https://en.wikipedia.org/wiki/Metro_Jabar_Trans", "dibaca_penuh",
     "Tabel koridor dan feeder. Bagian tarif masih memuat info lama (integrasi 90 menit, gratis untuk pelajar). Halte hanya berupa jumlah."),
    ("S09", "Metro Jabar Trans Bandung: a guide to routes, fares and how to ride", "What's New Indonesia", "pembanding", "2026-08-14",
     "https://whatsnewindonesia.com/bandung/ultimate-guide/metro-jabar-trans-bandung-guide", "dibaca_penuh",
     "Diubah 2026-10-19. Halte kunci dan aturan naik/turun. Panduan wisata, bukan sumber resmi."),
    ("S10", "KMT hadir di Bandung Raya", "InfoPublik", "resmi", "2025-06-19",
     "https://infopublik.id/kategori/layanan-publik/925377/kmt-hadir-di-bandung-raya-langkah-nyata-menuju-transportasi-publik-yang-terintegrasi", "cuplikan_gagal_dibuka",
     "KMT KAI Commuter bisa dipakai bayar bus MJT mulai 19 Juni 2025. Cuplikan menyebut lima koridor utama pada Juni 2025."),
    ("S11", "Metro Jabar Trans (ensiklopedia P2K Stekom)", "p2k.stekom.ac.id", "pembanding", "",
     "https://p2k.stekom.ac.id/ensiklopedia/Metro_Jabar_Trans", "cuplikan",
     "Peleburan TMP dan Buratas, pengelola, tarif anak di bawah 5 tahun. Bisa usang."),
    ("S12", "Lengkap, ini 18 rute BRT Bandung Raya", "detikJabar", "media", "2026-05-13",
     "https://www.detik.com/jabar/berita/d-8487608/lengkap-ini-18-rute-brt-bandung-raya", "dibaca_penuh",
     "Daftar BRT 01-18 (rencana), 256 halte, sekitar 21 km jalur khusus, rute Tegalluar-Majalaya via Sapan dihapus."),
    ("S13", "Greater Bandung set for major public transport overhaul with 18-route BRT", "The Star", "media", "2026-08-03",
     "https://www.thestar.com.my/aseanplus/aseanplus-news/2026/08/03/greater-bandung-set-for-major-public-transport-overhaul-with-18-route-brt", "cuplikan",
     "Enam koridor BRT dan dua feeder sudah beroperasi."),
    ("S14", "Bus Trans Metro Pasundan resmi beroperasi, bertarif Rp5.000", "Republika", "arsip", "2021-12-27",
     "https://news.republika.co.id/berita/r4rd5c484/bus-trans-metro-pasundan-resmi-beroperasi-bertarif-rp-5000", "cuplikan",
     "Tarif awal 2021 (Rp5.000 umum, Rp2.500 pelajar). Tidak berlaku lagi."),
    ("S15", "Tarif integrasi Trans Metro Pasundan Bandung berlaku 90 menit", "Pikiran Rakyat (PRFM News)", "arsip", "2023-07-03",
     "https://prfmnews.pikiran-rakyat.com/bandung-raya/pr-136843593/tarif-integrasi-trans-metro-pasundan-bandung-berlaku-90-menit", "judul_saja",
     "Hanya judul yang terlihat (dikutip sebagai referensi S08). Aturan 90 menit sudah digantikan."),
    ("S16", "Cekungan Bandung menyongsong era bus listrik", "RM.id", "media", "",
     "https://rm.id/baca-berita/kolom/311917/cekungan-bandung-menyongsong-era-bus-listrik-siapkah-infrastruktur-dan-apbd", "cuplikan",
     "Rekomtek perpanjangan rute Leuwipanjang-Soreang ke Ciwidey (16,60 km)."),
    ("S17", "Hore! Trans Metro Pasundan siap mengaspal di Bandung Raya", "detikNews", "arsip", "2021-12-27",
     "https://news.detik.com/berita-jawa-barat/d-5872099/hore-trans-metro-pasundan-siap-mengaspal-di-bandung-raya", "cuplikan",
     "Lima koridor awal 2021."),
    ("S18", "Metro Jabar Trans resmi diluncurkan, transportasi massal modern Bandung Raya", "Pemprov Jabar (jabarprov.go.id)", "resmi", "2025-01-07",
     "https://jabarprov.go.id/en/berita/metro-jabar-trans-resmi-diluncurkan-transportasi-massal-modern-bandung-raya-17017", "cuplikan",
     "Mendaftar enam rute utama, termasuk Leuwipanjang-Majalaya."),
    ("S19", "MitraDarat (App Store)", "Direktorat Jenderal Perhubungan Darat", "resmi", "",
     "https://apps.apple.com/app/id6445860885", "cuplikan",
     "Aplikasi resmi Ditjen Hubdat dengan fitur Tracking Bus. Belum dipastikan MJT tampil di dalamnya."),
    ("S20", "Trans Metro Bandung: panduan rute dan cara naik (Trip.com)", "Trip.com", "pembanding", "",
     "https://id.trip.com/guide/transport/trans-metro-bandung.html", "cuplikan",
     "Memuat urutan 17 titik halte Koridor 1 Leuwipanjang-Soreang. Halaman berlabel Trans Metro Bandung, jadi perlu dicocokkan ke sumber resmi."),
    ("S21", "Koridor 1 Metro Jabar Trans (ensiklopedia P2K Stekom)", "p2k.stekom.ac.id", "pembanding", "",
     "https://p2k.stekom.ac.id/ensiklopedia/Koridor_1_Metro_Jabar_Trans", "cuplikan",
     "K1 beroperasi sejak 6 April 2022 sebagai TMP; ujung rute disebut Pasar Ikan Modern, Gading Tutuka, Soreang."),
    ("S22", "West Java prepares 18 routes for Greater Bandung BRT system", "The Jakarta Post", "media", "2026-08-03",
     "https://thejakartapost.com/indonesia/2026/08/03/west-java-prepares-18-routes-for-greater-bandung-brt-system", "cuplikan",
     "Koridor yang ada: Leuwipanjang ke Dago, Soreang, dan Majalaya."),
    ("S23", "Bus Trans Metro Pasundan hadir di Bandung, ini rutenya", "Bisnis.com", "arsip", "2021-12-27",
     "https://ekonomi.bisnis.com/read/20211227/98/1482288/bus-trans-metro-pasundan-hadir-di-bandung-ini-rutenya", "cuplikan",
     "Koridor 1 awal: bus besar, 18 unit, operator DAMRI."),
    ("S24", "Jabar ungkap ada 4 pergub yang harus dikebut terkait BRT", "ANTARA Jabar", "media", "",
     "https://jabar.antaranews.com/berita/566954/jabar-ungkap-ada-4-pergub-yang-harus-dikebut-terkait-brt?page=2", "cuplikan",
     "Empat pergub terkait BRT perlu dipercepat. Status penerbitannya tidak diketahui."),
    ("S25", "FAQ Metro Jabar Trans versi 0.0.1", "Metro Jabar Trans", "dokumen_lokal", "", "",
     "dibaca_penuh", "File FAQ yang diberikan pengguna. Tanggal terbit tidak tercantum."),
]
tulis("sumber.csv",
      ["id_sumber", "judul", "penerbit", "jenis_sumber", "tanggal_terbit", "url", "tanggal_akses", "cara_akses", "catatan"],
      [(a, b, c, d, e, f, "" if d == "dokumen_lokal" else AKSES, g, h)
       for a, b, c, d, e, f, g, h in sumber])
SUMBER_IDS = {s[0] for s in sumber}

# ---------------------------------------------------------------- identitas
H_ID = ["id", "topik", "isi", "tanggal_sumber", "id_sumber", "status_verifikasi", "status_aktif", "catatan"]
identitas = [
    ("ID01", "apa_itu_mjt",
     "Metro Jabar Trans (MJT), juga disebut BRT Bandung Raya, adalah layanan bus transit di Bandung Raya milik Pemerintah Provinsi Jawa Barat.",
     "2025-01-01", "S01;S08", "terverifikasi_resmi", "ya", ""),
    ("ID02", "perubahan_nama",
     "Trans Metro Pasundan (TMP) berganti merek menjadi Metro Jabar Trans. Peluncuran rebranding dilakukan Selasa 31 Desember 2024 di depan Gedung Sate, Bandung. Nama MJT berlaku sejak 1 Januari 2025.",
     "2025-01-01", "S01;S08", "terverifikasi_resmi", "ya", "Rilis resmi terbit 1 Jan 2025; acaranya 31 Des 2024."),
    ("ID03", "alasan_rebranding",
     "Menurut Pemprov Jabar, rebranding dilakukan untuk mengingatkan masyarakat bahwa sudah ada angkutan bus terintegrasi di Bandung Raya, menunjukkan komitmen mengelola MJT secara serius, dan mewujudkan transportasi publik yang terintegrasi dan inklusif.",
     "2025-01-01", "S01", "terverifikasi_resmi", "ya", ""),
    ("ID04", "peleburan_buratas",
     "Layanan Buratas (Bus Rapid Transit Aman dan Sehat), rintisan 2017 di rute Leuwipanjang-Majalaya, dilebur ke dalam MJT bersama TMP per 31 Desember 2024.",
     "2026-06-21", "S07;S11", "terverifikasi_media", "ya", "Peleburan pada 31 Des 2024 hanya dari S11 (pembanding)."),
    ("ID05", "sejarah_singkat",
     "TMP mulai beroperasi 21 Desember 2021 dengan skema Buy the Service (BTS) dari Kementerian Perhubungan (program Teman Bus). Awalnya gratis, lalu mulai berbayar 31 Oktober 2022 (PMK 138/PMK.02/2022). Koridor 1 mulai beroperasi 6 April 2022.",
     "", "S08;S14;S21", "belum_diverifikasi", "ya", "Tanggal tarif berbayar hanya dari S08. Peresmian 27 Des 2021 menurut S14."),
    ("ID06", "bus_koridor_vs_feeder",
     "Bus koridor adalah jalur bus utama MJT (6 koridor utama) yang berhenti di halte yang ditentukan. Feeder adalah layanan pengumpan yang menghubungkan permukiman ke jalur utama; saat ini ada 2 feeder (FD-1 dan FD-2), berasal dari penataan angkot menjadi layanan terintegrasi.",
     "2025-10-24", "S01;S03;S06;S08", "terverifikasi_media", "ya",
     "Definisi ini ringkasan penyusun dari beberapa sumber. Pemprov menyatakan arah penataan: bus sebagai rute utama, angkot sebagai feeder tanpa tumpang tindih (S01)."),
    ("ID07", "jumlah_layanan",
     "Per Laporan Operasional April 2026, MJT punya 6 koridor utama dan 2 feeder (total 8 lintasan). Rilis rebranding 31 Des 2024 menyebut lima koridor, sedangkan rilis peluncuran 7 Jan 2025 sudah mendaftar enam rute utama termasuk Leuwipanjang-Majalaya.",
     "2026-05-28", "S01;S18;S06;S07;S13;S08", "terverifikasi_media", "ya",
     "Angka 5, 6, dan 8 merujuk waktu atau definisi berbeda. Gunakan 6 koridor utama + 2 feeder sebagai data aktif."),
    ("ID08", "armada",
     "Per Oktober 2025: 6 koridor MJT dilayani 95 bus, feeder 22 kendaraan. Anggaran APBD 2025 disiapkan untuk 85 bus. Jumlah bus per koridor di kutipan Laporan April 2026 bila dijumlah adalah 100. Armada dilengkapi CCTV, GPS, dan sistem bantuan pengemudi yang mendeteksi kantuk, kecepatan berlebih, atau penggunaan ponsel.",
     "2025-10-24", "S03;S05;S06", "konflik", "ya", "Angka 85, 95, dan 100 beda periode. Sebut tanggalnya. S08 menulis 21+21 untuk feeder."),
    ("ID09", "pengelola_operator",
     "MJT dikelola Dinas Perhubungan Jawa Barat bersama BUMD PT Jasa Sarana. Perum DAMRI melayani koridor Leuwipanjang-Soreang, Leuwipanjang-Dago, Dipatiukur-Jatinangor, dan Leuwipanjang-Majalaya. PT Big Bird melayani Kota Baru Parahyangan-Alun-Alun dan Baleendah-BEC. Dua feeder bekerja sama dengan Kobanter Baru.",
     "2026-05-28", "S06;S08;S11", "terverifikasi_media", "ya", "Dari kutipan Laporan April 2026 (S06, cuplikan) dan cocok dengan S08. Konfirmasi ke dokumen asli."),
    ("ID10", "qris_tap_pertama",
     "Pemprov Jabar dan Bank Indonesia menyebut MJT sebagai layanan transportasi publik pertama di Jawa Barat yang memakai QRIS TAP. Peluncurannya di feeder dilakukan 24 Oktober 2025.",
     "2025-10-24", "S03", "terverifikasi_resmi", "ya", ""),
    ("ID11", "kanal_info_langsung",
     "Posisi bus dan estimasi kedatangan tidak disimpan di knowledge base. MitraDarat adalah aplikasi resmi Ditjen Perhubungan Darat dengan fitur Tracking Bus; panduan 2026 juga menyebut aplikasi MJT dan Google Maps.",
     "2026-08-14", "S08;S09;S19", "belum_diverifikasi", "ya",
     "Aplikasi MitraDarat terverifikasi ada. Belum dipastikan semua koridor MJT tampil di sana. Kode koridor di MitraDarat berformat K-1-D dst (S08)."),
    ("ID12", "situs_resmi",
     "Situs yang tercantum untuk MJT di Wikipedia: metrojabartrans.com.",
     "", "S08", "belum_diverifikasi", "ya", "Belum dibuka. Cek dulu sebelum dijadikan rujukan di chatbot."),
    ("ID13", "profil_penumpang",
     "Penumpang koridor utama pada Laporan April 2026: 64 persen umum, 27 persen pelajar dan mahasiswa, 9 persen lansia.",
     "2026-06-21", "S07", "terverifikasi_media", "ya", "Untuk feeder, kutipan menyebut 55 persen reguler, 27 persen lansia, 18 persen pelajar dan mahasiswa (S06, cuplikan)."),
    ("ID14", "porsi_penumpang_koridor",
     "Porsi penumpang per koridor pada Laporan April 2026: Dipatiukur-Jatinangor 34,21 persen, Kota Baru Parahyangan-Alun-Alun 23,63 persen, Baleendah-BEC 16,85 persen, Leuwipanjang-Soreang 15,56 persen, Leuwipanjang-Dago sekitar 7,95 persen. Hampir semua koridor naik dibanding tahun sebelumnya.",
     "2026-06-21", "S06;S07", "terverifikasi_media", "ya", "Angka K4 terpotong di cuplikan. Porsi K6 tidak tersedia."),
    ("ID15", "pendanaan",
     "Pemprov Jabar mengalokasikan sekitar Rp121 miliar APBD untuk operasional MJT sepanjang 2025 dan ingin pemerintah daerah Bandung Raya ikut menanggung biaya mulai 2026. Layanan masih sangat bergantung pada subsidi.",
     "2025-01-02", "S05;S07", "terverifikasi_media", "ya", "Skema cost sharing 2026 saat itu masih dihitung."),
    ("ID16", "tantangan_layanan",
     "Tantangan menurut ringkasan Laporan April 2026: pendanaan operasional, bus berbagi jalan dengan kendaraan pribadi karena belum ada jalur khusus, integrasi moda belum lengkap, penolakan sebagian operator angkutan konvensional, serta armada dan jam operasional terbatas di beberapa koridor. Koridor Leuwipanjang-Majalaya hanya beroperasi sampai siang.",
     "2026-06-21", "S07", "terverifikasi_media", "ya", ""),
    ("ID17", "integrasi_moda",
     "KMT KAI Commuter bisa dipakai membayar bus MJT sejak 19 Juni 2025. GNFI menyebut sistem MJT terhubung ke Stasiun Padalarang (kereta cepat Whoosh).",
     "2026-06-21", "S07;S10", "belum_diverifikasi", "ya", "Koridor yang melayani Stasiun Padalarang belum disebut."),
    ("ID18", "rencana_brt_bandung_raya",
     "Ada rencana 18 rute BRT Bandung Raya (BRT 01-18) yang semuanya masih dalam persiapan. Totalnya 256 halte (232 di Kota Bandung) dan sekitar 21 km jalur khusus. Halte on-corridor ditargetkan mulai dibangun akhir 2026. Rute Tegalluar-Majalaya via Sapan dihapus dan dialihkan menjadi feeder.",
     "2026-05-13", "S12;S13;S22", "terverifikasi_media", "rencana", "Rencana, bukan layanan aktif. Tidak ada tanggal operasi."),
]
tulis("identitas_layanan.csv", H_ID, identitas)

# ---------------------------------------------------------------- koridor
H_K = ["kode", "jenis", "nama_rute", "titik_ujung_alternatif", "jam_operasional_resmi_s02", "jam_operasional_pembanding", "operator",
       "panjang_km_laporan_apr2026", "bus_laporan_apr2026", "halte_laporan_apr2026",
       "panjang_km_s08", "bus_s08", "halte_s08", "porsi_penumpang_persen",
       "id_sumber", "status_verifikasi", "status_aktif", "catatan_konflik"]
koridor = [
    ("K1", "koridor_utama", "Leuwipanjang - Soreang",
     "S08: Geo Dipa Energi. S09: Halte RSUD Otto Iskandar Dinata. S21: Pasar Ikan Modern (Gading Tutuka).",
     "04:40-20:30", "S08 dan S09: 04:40-20:30", "Perum DAMRI",
     "40.42", "16", "17", "40.7", "15", "18", "15.56",
     "S02;S06;S08;S09;S21", "terverifikasi_resmi", "ya", "Jumlah halte 17 vs 18. Titik akhir berbeda antar sumber."),
    ("K2", "koridor_utama", "Kota Baru Parahyangan - Alun-Alun Bandung", "S08: IKEA Kota Baru Parahyangan - Alun-alun Bandung",
     "04:30-20:00", "S08 dan S09: 04:30-20:00", "PT Big Bird",
     "46.98", "20", "56", "46.8", "18", "37", "23.63",
     "S02;S06;S08;S09", "terverifikasi_resmi", "ya", "Jumlah halte 56 (kutipan laporan) vs 37 (Wikipedia)."),
    ("K3", "koridor_utama", "Baleendah - BEC (Bandung Electronic Center)", "S09 menulis kode 03M",
     "04:30-20:00", "S08: 04:30-20:00. S09: Senin-Sabtu 04:30-20:00, Minggu 16:00-20:00 (tertulis demikian)", "PT Big Bird",
     "37.94", "18", "", "38.1", "16", "56", "16.85",
     "S02;S06;S08;S09", "terverifikasi_resmi", "ya", "Jam hari Minggu hanya di S09 dan janggal. Halte tidak ada di cuplikan laporan; Wikipedia 56."),
    ("K4", "koridor_utama", "Leuwipanjang - Unpad Dipatiukur (Dago)", "S09 dan arsip 2021: Leuwipanjang - Dago",
     "04:30-20:30", "S08 dan S09: 04:30-20:30", "Perum DAMRI",
     "21.14", "8", "26", "20.9", "7", "27", "7.95",
     "S02;S06;S08;S09;S17", "terverifikasi_resmi", "ya", "Nama Dago dan Unpad Dipatiukur merujuk koridor yang sama. Porsi penumpang terpotong di cuplikan."),
    ("K5", "koridor_utama", "Unpad Dipatiukur - Unpad Jatinangor (via Tol Padaleunyi)", "",
     "04:30-19:30", "S09: 04:30-19:30. S08: 04:30-20:10", "Perum DAMRI",
     "72.3", "28", "35", "73.3", "21", "35", "34.21",
     "S02;S06;S07;S08;S09", "konflik", "ya", "Jam akhir 19:30 (resmi dan S09) vs 20:10 (S08). Bus 28 vs 21."),
    ("K6", "koridor_utama", "Leuwipanjang - Majalaya", "",
     "06:00-14:00", "S08 dan S09: 06:00-13:00", "Perum DAMRI",
     "55", "10", "16", "58.1", "8", "18", "",
     "S02;S06;S08;S09", "konflik", "ya", "Jam akhir 14:00 (resmi Jan 2025) vs 13:00 (S08 dan S09). Hanya beroperasi sampai siang."),
    ("FD1", "feeder", "Simpang Soetta Kiaracondong - Pasar Baru ABC", "",
     "", "S08: 05:00-20:00", "Kobanter Baru (untuk 2 feeder)",
     "", "", "", "31.9", "21", "103", "",
     "S06;S08", "belum_diverifikasi", "ya", "Hanya dari Wikipedia. Angka 103 adalah jumlah titik henti menurut S08."),
    ("FD2", "feeder", "Simpang Cicadas Kiaracondong - Plaza Telkom Rajawali", "",
     "", "S08: 05:00-20:00", "Kobanter Baru (untuk 2 feeder)",
     "", "", "", "34.4", "21", "116", "",
     "S06;S08", "belum_diverifikasi", "ya", "Hanya dari Wikipedia. S03 menyebut total feeder 22 kendaraan."),
]
tulis("koridor.csv", H_K, koridor)

# ---------------------------------------------------------------- halte kunci
halte_src = {
    "K1": [
        ("Terminal Leuwipanjang", "S09"), ("Hotel Grand Pasundan", "S09"), ("Bumi Kopo Kencana", "S09"), ("Mall Festival Citylink", "S09"),
        ("SPBU Pasir Koja", "S09"), ("Hotel Soreang", "S09"), ("Halte RSUD Otto Iskandar Dinata", "S09"),
    ],
    "K2": [(n, "S09") for n in ["Bale Pare", "Masjid Ar-Ridwan", "BRI Cimahi", "RSUD Cibabat", "Dungus Cariang", "RS Kebon Jati", "Lembong"]],
    "K3": [(n, "S09") for n in ["Masjid Al-Amanah", "Masjid Jami Baitul Huda", "Borma Bojongsoang", "Pasar Kordon", "PT LEN Industri", "Taman Tegallega", "Yogya Kepatihan", "Alun-Alun Bandung"]],
    "K4": [(n, "S09") for n in ["RS Immanuel", "PT INTI", "UNPAD Dipatiukur (Dago)"]],
    "K5": [(n, "S09") for n in ["Panatayuda", "Lapangan Gasibu", "Pusdai", "Lapangan Supratman", "Taman Pramuka", "Bandung Creative Hub", "Hotel Horison", "PT INTI",
                                "Simpang By Pass Soekarno-Hatta", "SPBU Moh. Toha", "Cileunyi", "IPDN", "UNPAD Jatinangor", "Jatinangor Town Square"]],
    "K6": [(n, "S09") for n in ["RS Immanuel", "PT INTI", "Griya Bandung Asri Majalaya"]],
}
# Urutan 17 titik K1 dari S20 (sirkuit: mulai dan berakhir di terminal)
k1_urut = ["Terminal Leuwipanjang", "Hotel Grand Pasundan", "Bumi Kopo Kencana", "Mall Festival Citylink", "Simpang Pasir Koja 1", "Hotel Soreang A",
           "Mall Pelayanan Publik", "Plaza Pemkab Bandung", "Simpang Desa Soreang", "Pasar Ikan Modern", "RSUD Otto Iskandar Dinata", "Samsat Soreang",
           "Geo Dipa Energi", "Sumbersari Junction", "Pasar Caringin", "Leuwi Panjang Soekarno Hatta", "Terminal Leuwipanjang"]
H_HK = ["id", "kode_koridor", "urutan_dalam_sumber", "nama_halte_atau_titik", "arah", "tanggal_sumber", "id_sumber", "status_verifikasi", "catatan"]
halte_rows = []
n = 1
for kode, daftar in halte_src.items():
    for i, (nama, sid) in enumerate(daftar, 1):
        halte_rows.append((f"H{n:03d}", kode, str(i), nama, "belum_tersedia", "2026-08-14", sid, "belum_diverifikasi",
                           "Halte kunci, bukan daftar lengkap. Urutan mengikuti penulisan sumber; arah pergi/pulang tidak dinyatakan."))
        n += 1
for i, nama in enumerate(k1_urut, 1):
    halte_rows.append((f"H{n:03d}", "K1", str(i), nama, "tidak_dinyatakan_sirkuit", "", "S20", "belum_diverifikasi",
                       "Urutan 17 titik K1 dari panduan Trip.com (cuplikan). Laporan April 2026 menyebut K1 punya 17 halte. Cocokkan dengan sumber resmi sebelum dipakai sebagai daftar lengkap."))
    n += 1
tulis("halte_kunci.csv", H_HK, halte_rows)

# ---------------------------------------------------------------- tarif & pembayaran
H_T = ["id", "kategori", "tarif_rp", "syarat", "berlaku_mulai", "berlaku_sampai", "tanggal_sumber", "id_sumber", "status_verifikasi", "status_aktif", "catatan"]
tarif = [
    ("T01", "umum", "4900", "Tarif flat per perjalanan satu arah di koridor utama. Tarif feeder belum terkonfirmasi.", "", "", "2026-05-30",
     "S02;S04;S05;S09", "terverifikasi_resmi", "ya", "Konsisten di sumber resmi Jan 2025 dan media 2025-2026. Tarif feeder belum ada di sumber."),
    ("T02", "pelajar_mahasiswa_lansia_disabilitas", "2000",
     "Perlu registrasi tarif khusus (S02, Jan 2025). S05 (Jan 2025) menyebut pelajar dan lansia. S09 (Agu 2026) menulis pelajar berseragam dan lansia. S04 (Mei 2026) menyebut pelajar, mahasiswa, lansia, dan penyandang disabilitas.",
     "2023-07-01", "", "2026-05-30", "S02;S04;S05;S08;S09", "konflik", "ya",
     "Besaran Rp2.000 konsisten. Syarat/cara membuktikan berbeda antar sumber. S08 masih menulis gratis, kemungkinan usang."),
    ("T03", "anak_di_bawah_5_tahun", "0", "Usia di bawah 5 tahun.", "", "", "", "S11", "belum_diverifikasi", "ya",
     "Hanya satu sumber pembanding. Jangan dinyatakan pasti."),
    ("T04", "tarif_lama_2021_umum", "5000", "Tarif awal Trans Metro Pasundan Des 2021 (sebelum MJT).", "2021-12-27", "", "2021-12-27", "S14", "usang", "tidak",
     "Arsip. Jangan dipakai untuk menjawab tarif sekarang."),
    ("T05", "tarif_lama_2021_pelajar", "2500", "Tarif awal pelajar Des 2021.", "2021-12-27", "", "2021-12-27", "S14", "usang", "tidak", "Arsip."),
    ("T06", "lansia_gratis_ktp_sim", "0", "Lansia gratis dengan menunjukkan KTP/SIM (versi lama ensiklopedia).", "", "", "", "S11", "usang", "tidak",
     "Bertentangan dengan S02, S04, dan S05 (Rp2.000). Jangan dipakai."),
]
tulis("tarif.csv", H_T, tarif)

H_P = ["id", "metode", "keterangan", "berlaku_mulai", "tanggal_sumber", "id_sumber", "status_verifikasi", "status_aktif", "catatan"]
bayar = [
    ("P01", "kartu_uang_elektronik", "Tap kartu di pembaca kartu dalam bus. Kartu yang disebut: Flazz BCA, e-Money Mandiri, TapCash BNI, BRIZZI BRI, dan Kartu Multi Trip (KMT). Pembayaran sepenuhnya non-tunai.",
     "", "2026-05-30", "S02;S04", "terverifikasi_resmi", "ya", "S02 menyebut semua kartu e-money bisa dipakai."),
    ("P02", "qris_scan", "Pindai kode QRIS di bus dengan aplikasi mobile banking atau dompet digital.", "", "2025-01-19", "S02;S09", "terverifikasi_resmi", "ya", ""),
    ("P03", "qris_tap", "QRIS TAP (tanpa pindai, memakai NFC) digunakan di MJT dan feeder. Diluncurkan Dishub Jabar bersama BI Jabar pada 24 Oktober 2025.",
     "2025-10-24", "2025-10-24", "S03", "terverifikasi_resmi", "ya", ""),
    ("P04", "kmt_kai_commuter", "Kartu Multi Trip (KMT) KAI Commuter bisa dipakai membayar tiket bus MJT mulai 19 Juni 2025.", "2025-06-19", "2025-06-19", "S10", "terverifikasi_resmi", "ya",
     "Hanya cuplikan (halaman gagal dibuka). Cuplikan menyebut lima koridor utama per Juni 2025."),
    ("P05", "bayar_saat_naik", "Pembayaran hanya dilakukan saat naik. Tidak perlu tap atau pindai lagi saat turun.", "", "2026-08-14", "S09", "belum_diverifikasi", "ya",
     "Hanya dari panduan wisata."),
    ("P06", "tunai", "Tidak ditemukan sumber yang menyebut bus menerima uang tunai. Sumber 2026 menyebut sistem non-tunai penuh.", "", "2026-05-30", "S04", "terverifikasi_media", "tidak", ""),
]
tulis("pembayaran.csv", H_P, bayar)

# ---------------------------------------------------------------- aturan
H_A = ["id", "topik", "isi", "tanggal_sumber", "id_sumber", "status_verifikasi", "status_aktif", "catatan"]
aturan = [
    ("A01", "transfer_120_menit",
     "Pembayaran sekali berlaku untuk berpindah koridor atau kendaraan MJT tanpa biaya tambahan dalam 120 menit (dua jam) sejak transaksi pertama. Aturan ini memperpanjang batas sebelumnya yang 90 menit.",
     "2026-05-30", "S04;S06", "terverifikasi_media", "ya", "Tanggal mulai tepat belum jelas. S04 menulis kebijakan tarif diterapkan sejak April 2026."),
    ("A02", "transfer_90_menit_lama",
     "Sejak 1 Juli 2023 integrasi tarif TMP berlaku 90 menit. Aturan ini sudah digantikan 120 menit.",
     "2023-07-03", "S08;S15", "usang", "tidak", "Jangan dipakai untuk menjawab aturan saat ini."),
    ("A03", "syarat_transfer",
     "Transfer gratis dikaitkan dengan pembayaran non-tunai (kartu uang elektronik atau QRIS). Contoh transfer: ke rute Dago atau Soreang.",
     "2026-05-28", "S06", "belum_diverifikasi", "ya", "Apakah semua metode (termasuk QRIS scan) menikmati transfer belum dinyatakan eksplisit di sumber resmi."),
    ("A04", "cara_daftar_tarif_khusus",
     "Langkah daftar tarif khusus Rp2.000 (versi Jan 2025): 1) pindai barcode di bus dan buka tautannya; 2) isi data diri untuk membuat akun; 3) tunggu notifikasi email; 4) lengkapi profil dan masukkan nomor kartu e-money; 5) tunggu notifikasi verifikasi; 6) minta sopir mengaktifkan tarif khusus lewat pindai kode QR; 7) tap kartu e-money pada pembaca.",
     "2025-01-19", "S02", "terverifikasi_resmi", "ya", "Prosedur bisa sudah berubah. Beri keterangan tanggal sumber saat menjawab."),
    ("A05", "cara_naik",
     "Cara naik: 1) tentukan koridor dan halte terdekat, cek rute/posisi bus lewat aplikasi; 2) tunggu di halte yang dilayani koridor (ada rambu halte); 3) naik setelah bus berhenti penuh dan penumpang turun; 4) bayar; 5) turun lewat pintu depan atau belakang, bila lewat belakang beri tahu sopir.",
     "2026-08-14", "S09", "belum_diverifikasi", "ya", "Dari panduan wisata. Cari aturan resmi Dishub."),
    ("A06", "aturan_dalam_bus",
     "Di dalam bus tidak boleh makan, minum, merokok, atau membawa hewan. Kursi prioritas (merah, dekat pintu) untuk lansia, penyandang disabilitas, dan ibu hamil. Tersedia juga kursi khusus perempuan.",
     "2026-08-14", "S02;S09", "belum_diverifikasi", "ya", "Kursi prioritas tercantum di S02 (resmi); larangan makan/minum dst. hanya S09."),
    ("A07", "naik_turun_di_halte",
     "Penumpang naik di halte yang dilayani koridor dan bertanda rambu halte. Pemprov menyatakan akan menata ulang rute agar bus menjadi jalur utama dan angkutan umum lain menjadi pengumpan tanpa tumpang tindih.",
     "2025-01-01", "S01;S09", "belum_diverifikasi", "ya",
     "Belum ada sumber yang tegas melarang menyetop bus di luar halte. Jawab sebatas: gunakan halte resmi."),
]
tulis("aturan_layanan.csv", H_A, aturan)

# ---------------------------------------------------------------- feeder
H_F = ["id", "topik", "isi", "tanggal_sumber", "id_sumber", "status_verifikasi", "status_aktif", "catatan"]
feeder = [
    ("F01", "daftar_feeder", "Ada 2 feeder: FD-1 (Simpang Soetta Kiaracondong - Pasar Baru ABC) dan FD-2 (Simpang Cicadas Kiaracondong - Plaza Telkom Rajawali).",
     "2026-05-28", "S06;S08", "belum_diverifikasi", "ya", "Nama rute hanya dari Wikipedia."),
    ("F02", "armada_dan_mitra", "Feeder MJT memakai 22 kendaraan (Okt 2025). Dua feeder bekerja sama dengan Kobanter Baru.", "2025-10-24", "S03;S06", "terverifikasi_media", "ya", ""),
    ("F03", "pembayaran_feeder", "Feeder menerima pembayaran QRIS TAP sejak 24 Oktober 2025.", "2025-10-24", "S03", "terverifikasi_resmi", "ya", ""),
    ("F04", "tarif_feeder", "Tarif feeder dan aturan transfer dari/ke feeder tidak ditemukan di sumber yang dibaca.", "", "", "belum_tersedia", "ya", "Minta data ke Dishub Jabar."),
    ("F05", "rencana_feeder_soreang_ciwidey", "Direncanakan feeder FD-3 Soreang - Ciwidey dan perpanjangan layanan Leuwipanjang - Hotel Soreang hingga kawasan wisata Ciwidey (16,60 km, rekomtek). Rute Tegalluar-Majalaya via Sapan juga akan dialihkan menjadi feeder.",
     "2026-05-13", "S08;S12;S16", "belum_diverifikasi", "rencana", "Rencana, bukan layanan aktif."),
]
tulis("feeder.csv", H_F, feeder)

# ---------------------------------------------------------------- rencana ekspansi
H_R = ["kode_rencana", "rute", "status", "id_sumber", "status_verifikasi", "catatan"]
brt18 = [
    ("BRT01", "Cibiru - Kalapa"), ("BRT02", "Lembang - Taman Tegallega"), ("BRT03", "Leuwipanjang - Dipatiukur-Dago"),
    ("BRT04", "Elang - Riau"), ("BRT05", "Ciroyom - Pajajaran - Antapani"), ("BRT06", "Dago - Leuwipanjang - Cibaduyut"),
    ("BRT07", "Padalarang - Alun-alun Bandung"), ("BRT08", "Cicaheum - Cimahi"), ("BRT09", "Ledeng - Antapani"),
    ("BRT10", "Cicaheum - Kebon Kalapa"), ("BRT11", "Tegalluar - Stasiun Hall"), ("BRT12", "Soreang - Tegallega"),
    ("BRT13", "Jatinangor - Cibeureum"), ("BRT14", "Majalaya - Baleendah - Leuwipanjang"),
    ("BRT15", "Banjaran - Baleendah - Bandung Electronic Center"), ("BRT16", "Sarijadi - Antapani"),
    ("BRT17", "Cicaheum - Sarijadi"), ("BRT18", "Jatinangor - Dipatiukur (via tol)"),
]
rencana = [(k, r, "rencana_belum_beroperasi", "S12", "terverifikasi_media",
            "Daftar detikJabar 13 Mei 2026. Semua rute masih rencana, tanpa tanggal operasi. Rute Tegalluar-Majalaya via Sapan dihapus dan dialihkan jadi feeder.")
           for k, r in brt18]
lama = [("R01", "Cibiru - Kebon Kalapa"), ("R02", "Kebon Kalapa - Ledeng"), ("R03A", "Leuwipanjang - Dago"), ("R03B", "Leuwipanjang - Dago (via Dipatiukur)"),
        ("R04", "Riau - Elang"), ("R05", "Lanud Husein - Pajajaran - Antapani"), ("R06", "Cibaduyut - Alun-alun Bandung"), ("R07", "Padalarang - Alun-alun Bandung"),
        ("R08", "Cimahi - Cicaheum"), ("R09", "Antapani - Ledeng"), ("R10", "Tegalluar - Leuwipanjang - Elang"), ("R11", "Tegalluar - Stasiun Hall"),
        ("R12", "Leuwipanjang - Soreang"), ("R13", "Leuwipanjang - Jatinangor"), ("R14", "Majalaya - Baleendah - Leuwipanjang"), ("R15", "Banjaran - Baleendah - BEC"),
        ("R16", "Sarijadi - Antapani"), ("R17", "Ledeng - Lembang"), ("R18", "Jatinangor - Dipatiukur (via Tol)"), ("R19", "Cicaheum - Sarijadi"),
        ("R20", "Majalaya - Derwati - Tegalluar"), ("FD3", "Soreang - Ciwidey (feeder)")]
rencana += [(k, r, "daftar_lama_tidak_dipakai", "S08", "usang",
             "Daftar lama dari Wikipedia (kode R01-R20, 21 rute). Digantikan daftar BRT01-18 (S12). Jangan dipakai untuk menjawab.")
            for k, r in lama]
tulis("rencana_ekspansi.csv", H_R, rencana)

# ---------------------------------------------------------------- faq
H_FAQ = ["id", "kategori", "pertanyaan", "jawaban", "id_sumber", "status_verifikasi", "tanggal_sumber"]
faq = [
    ("Q01", "identitas", "Apa itu Metro Jabar Trans?",
     "Metro Jabar Trans (MJT) adalah layanan bus transit milik Pemprov Jawa Barat yang melayani Bandung Raya. Namanya juga BRT Bandung Raya.", "S01;S08", "terverifikasi_resmi", "2025-01-01"),
    ("Q02", "identitas", "MJT itu sama dengan Trans Metro Pasundan?",
     "Ya, MJT adalah nama baru Trans Metro Pasundan. Rebranding diluncurkan 31 Desember 2024 dan nama MJT berlaku sejak 1 Januari 2025.", "S01;S08", "terverifikasi_resmi", "2025-01-01"),
    ("Q03", "identitas", "Apa bedanya bus koridor dan feeder?",
     "Bus koridor adalah jalur utama MJT dan berhenti di halte yang ditentukan. Feeder adalah pengumpan yang menghubungkan permukiman ke jalur utama. Saat ini ada 6 koridor utama dan 2 feeder.", "S01;S03;S06", "terverifikasi_media", "2026-05-28"),
    ("Q04", "identitas", "Berapa jumlah koridor MJT?",
     "Per Laporan Operasional April 2026: 6 koridor utama dan 2 feeder. Rilis rebranding akhir 2024 menyebut lima koridor, sedangkan rilis Januari 2025 sudah mendaftar enam rute utama, jadi angka lama masih beredar.", "S01;S06;S07;S18", "terverifikasi_media", "2026-05-28"),
    ("Q05", "tarif", "Berapa tarif MJT?",
     "Tarif umum Rp4.900 per perjalanan satu arah. Pelajar, mahasiswa, lansia, dan penyandang disabilitas Rp2.000.", "S02;S04;S05", "terverifikasi_resmi", "2026-05-30"),
    ("Q06", "tarif", "Berapa tarif MJT untuk pelajar?",
     "Rp2.000. Menurut Pemprov (Jan 2025) pelajar perlu mendaftar tarif khusus lebih dulu. Satu panduan 2026 menyebut pelajar berseragam. Kalau ragu, cek ke Dishub Jabar atau petugas di bus.", "S02;S04;S09", "konflik", "2026-05-30"),
    ("Q07", "tarif", "Apakah anak kecil gratis?",
     "Satu sumber pembanding menyebut anak di bawah 5 tahun gratis, tapi belum terkonfirmasi sumber resmi. Sebaiknya tanyakan ke petugas.", "S11", "belum_diverifikasi", ""),
    ("Q08", "transfer", "Kalau pindah rute, apakah harus bayar lagi?",
     "Tidak, selama masih dalam 120 menit sejak transaksi pertama. Kamu bisa pindah koridor atau kendaraan MJT tanpa biaya tambahan.", "S04;S06", "terverifikasi_media", "2026-05-30"),
    ("Q09", "transfer", "Katanya transfer cuma 90 menit?",
     "Itu aturan lama sejak Juli 2023. Sekarang batasnya diperpanjang menjadi 120 menit.", "S04;S08;S15", "terverifikasi_media", "2026-05-30"),
    ("Q10", "pembayaran", "Bayar MJT pakai apa?",
     "Non-tunai: kartu uang elektronik (Flazz, e-Money, TapCash, BRIZZI, KMT), QRIS yang dipindai di bus, dan QRIS TAP. Tidak ada sumber yang menyebut pembayaran tunai.", "S02;S03;S04", "terverifikasi_resmi", "2026-05-30"),
    ("Q11", "pembayaran", "Bisa pakai kartu KRL (KMT)?",
     "Bisa. KMT KAI Commuter dapat dipakai membayar bus MJT sejak 19 Juni 2025.", "S10;S04", "terverifikasi_media", "2025-06-19"),
    ("Q12", "pembayaran", "Harus tap lagi pas turun?",
     "Tidak perlu. Bayar hanya saat naik.", "S09", "belum_diverifikasi", "2026-08-14"),
    ("Q13", "pembayaran", "Gimana cara daftar tarif pelajar atau lansia?",
     "Versi Jan 2025: pindai barcode di bus, buat akun, isi data dan nomor kartu e-money, tunggu verifikasi lewat email, minta sopir mengaktifkan tarif khusus, lalu tap kartu. Prosedur bisa sudah berubah, jadi pastikan lagi ke Dishub Jabar.", "S02", "terverifikasi_resmi", "2025-01-19"),
    ("Q14", "naik_turun", "Naik dan turunnya di mana?",
     "Naik di halte yang dilayani koridormu (ada rambu halte), setelah bus berhenti penuh. Turun lewat pintu depan atau belakang; bila lewat belakang, kasih tahu sopir.", "S09;S01", "belum_diverifikasi", "2026-08-14"),
    ("Q15", "naik_turun", "Boleh makan atau bawa hewan di bus?",
     "Menurut satu panduan 2026, tidak boleh makan, minum, merokok, atau membawa hewan. Kursi merah dekat pintu untuk lansia, disabilitas, dan ibu hamil.", "S02;S09", "belum_diverifikasi", "2026-08-14"),
    ("Q16", "rute", "Dari Leuwipanjang ke Soreang naik MJT lewat halte mana?",
     "Pakai Koridor 1 Leuwipanjang-Soreang (04:40-20:30), yang menurut Laporan April 2026 punya 17 halte. Beberapa halte yang disebut: Terminal Leuwipanjang, Hotel Grand Pasundan, Bumi Kopo Kencana, Mall Festival Citylink, Simpang Pasir Koja, Hotel Soreang, RSUD Otto Iskandar Dinata. Daftar lengkap dan urutan per arah belum terverifikasi.", "S02;S06;S09;S20", "belum_diverifikasi", "2026-08-14"),
    ("Q17", "rute", "Ada MJT ke Jatinangor?",
     "Ada: Koridor 5 Unpad Dipatiukur - Unpad Jatinangor lewat Tol Padaleunyi, sekitar 72-73 km. Jam operasional 04:30-19:30 (sumber resmi); satu sumber lain menulis 20:10.", "S02;S06;S08;S09", "konflik", "2025-01-19"),
    ("Q18", "rute", "Ada MJT ke Majalaya?",
     "Ada: Koridor 6 Leuwipanjang - Majalaya, hanya pagi sampai siang (mulai 06:00, selesai 13:00-14:00 tergantung sumber).", "S02;S07;S08;S09", "konflik", "2025-01-19"),
    ("Q19", "rute", "MJT ke BEC lewat mana?",
     "Koridor 3 Baleendah - BEC. Halte kunci antara lain Borma Bojongsoang, Pasar Kordon, Taman Tegallega, Yogya Kepatihan, dan Alun-Alun Bandung.", "S02;S09", "terverifikasi_resmi", "2026-08-14"),
    ("Q20", "rute", "Ada MJT ke Cimahi atau Kota Baru Parahyangan?",
     "Ada: Koridor 2 Kota Baru Parahyangan - Alun-Alun Bandung (04:30-20:00), melewati antara lain BRI Cimahi dan RSUD Cibabat.", "S02;S09", "terverifikasi_resmi", "2026-08-14"),
    ("Q21", "rute", "Ada MJT ke Lembang?",
     "Belum ada koridor aktif ke Lembang. Rute BRT 02 Lembang - Taman Tegallega masih rencana dan belum beroperasi.", "S12", "terverifikasi_media", "2026-05-13"),
    ("Q22", "rute", "Apa jam operasional MJT?",
     "K1 04:40-20:30; K2 04:30-20:00; K3 04:30-20:00; K4 04:30-20:30; K5 04:30-19:30; K6 06:00-14:00 (sumber resmi Jan 2025). Beberapa sumber lain menulis K5 sampai 20:10 dan K6 sampai 13:00.", "S02;S08;S09", "konflik", "2025-01-19"),
    ("Q23", "feeder", "Feeder MJT rutenya apa saja?",
     "Ada dua: FD-1 Simpang Soetta Kiaracondong - Pasar Baru ABC dan FD-2 Simpang Cicadas Kiaracondong - Plaza Telkom Rajawali. Informasi ini baru dari satu sumber pembanding.", "S08;S06", "belum_diverifikasi", ""),
    ("Q24", "operator", "Siapa operator MJT?",
     "MJT dikelola Dishub Jabar bersama PT Jasa Sarana. Menurut kutipan Laporan April 2026, Perum DAMRI melayani Koridor 1, 4, 5, dan 6, PT Big Bird melayani Koridor 2 dan 3, dan feeder bermitra dengan Kobanter Baru.", "S06;S08;S11", "terverifikasi_media", "2026-05-28"),
    ("Q25", "rencana", "Akan ada rute baru?",
     "Ada rencana 18 rute BRT Bandung Raya (BRT 01-18), tetapi semuanya masih dalam persiapan dan belum beroperasi. Halte on-corridor ditargetkan mulai dibangun akhir 2026.", "S12;S13", "terverifikasi_media", "2026-05-13"),
    ("Q26", "pembayaran", "Apa itu QRIS TAP?",
     "QRIS TAP adalah pembayaran QRIS tanpa pindai (memakai NFC). MJT disebut layanan transportasi publik pertama di Jawa Barat yang memakainya, diluncurkan 24 Oktober 2025.", "S03", "terverifikasi_resmi", "2025-10-24"),
    ("Q27", "identitas", "Apakah Buratas masih ada?",
     "Buratas adalah rintisan 2017 di rute Leuwipanjang-Majalaya. Menurut sumber pembanding, Buratas dan TMP dilebur ke MJT per 31 Desember 2024.", "S07;S11", "terverifikasi_media", "2026-06-21"),
    ("Q28", "operasional", "Koridor mana yang paling ramai?",
     "Menurut Laporan April 2026, Dipatiukur-Jatinangor paling ramai (sekitar 34,21 persen penumpang), disusul Kota Baru Parahyangan-Alun-Alun (23,63 persen) dan Baleendah-BEC (16,85 persen).", "S06;S07", "terverifikasi_media", "2026-06-21"),
    ("Q29", "operasional", "Siapa saja yang naik MJT?",
     "Di koridor utama, sekitar 64 persen penumpang umum, 27 persen pelajar dan mahasiswa, dan 9 persen lansia (Laporan April 2026).", "S07", "terverifikasi_media", "2026-06-21"),
    ("Q30", "rute", "Berapa panjang dan jumlah bus Koridor 5?",
     "Menurut kutipan Laporan April 2026, Koridor 5 sepanjang sekitar 72,3 km dengan 28 bus dan 35 halte. Wikipedia menulis 73,3 km dan 21 bus, jadi angka ini ditandai berbeda antar sumber.", "S06;S08", "konflik", "2026-05-28"),
    ("Q31", "operasional", "Apakah ada jalur khusus bus?",
     "Belum. Bus masih berbagi jalan dengan kendaraan lain sehingga waktu tempuh bisa tidak pasti. Jalur khusus sekitar 21 km termasuk dalam rencana BRT.", "S07;S12", "terverifikasi_media", "2026-06-21"),
    ("Q32", "integrasi", "Apakah MJT tersambung ke kereta?",
     "KMT KAI Commuter bisa dipakai membayar bus MJT sejak 19 Juni 2025. GNFI juga menyebut sistem MJT terhubung ke Stasiun Padalarang (kereta cepat Whoosh), tetapi koridor yang melayaninya belum disebut.", "S07;S10", "belum_diverifikasi", "2026-06-21"),
]
tulis("faq.csv", H_FAQ, faq)

# ---------------------------------------------------------------- di luar cakupan
H_O = ["id", "jenis", "contoh_pertanyaan", "respons_yang_disarankan", "kanal_rujukan"]
oos = [
    ("O01", "data_langsung", "Bus MJT sekarang ada di mana? / Kapan bus sampai?",
     "Maaf, aku tidak punya data posisi bus atau estimasi kedatangan secara langsung. Kamu bisa cek lewat aplikasi MitraDarat (ada fitur Tracking Bus) atau aplikasi MJT/Google Maps.", "MitraDarat; aplikasi MJT; Google Maps"),
    ("O02", "data_langsung", "Apakah bus lagi telat/macet/dialihkan?",
     "Aku tidak punya info gangguan operasional real-time. Silakan cek kanal resmi Dishub Jabar atau MJT.", "Dishub Jabar; media sosial resmi"),
    ("O03", "jadwal_detail", "Berapa menit sekali bus datang di halte X?",
     "Frekuensi/headway dan jadwal per halte belum tersedia di data aku. Aku hanya punya jam operasional awal-akhir tiap koridor.", "MitraDarat; Dishub Jabar"),
    ("O04", "transaksi", "Beli tiket MJT di mana? / Isi saldo kartu?",
     "MJT dibayar saat naik dengan kartu uang elektronik atau QRIS. Aku tidak melayani pembelian tiket atau isi saldo.", "Aplikasi bank/dompet digital"),
    ("O05", "moda_lain", "Jadwal KRL/Trans Metro Bandung/angkot?",
     "Aku khusus informasi Metro Jabar Trans, jadi tidak punya data moda lain.", "KAI Commuter; Dishub Kota Bandung"),
    ("O06", "di_luar_topik", "Cuaca hari ini? / Resep? / Soal lain di luar transportasi",
     "Maaf, aku hanya bisa membantu info layanan Metro Jabar Trans di Bandung Raya.", ""),
    ("O07", "data_belum_ada", "Daftar halte lengkap per arah / tarif feeder / jam Minggu Koridor 3",
     "Bagian itu belum ada di data aku. Aku bisa sebutkan halte kunci atau info yang tersedia, dan sarankan cek ke Dishub Jabar.", "Dishub Jabar"),
    ("O08", "rencana_bukan_layanan", "Rute BRT 05/BRT 12/FD-3 sudah jalan belum?",
     "Rute itu masih rencana dan belum beroperasi menurut data yang aku punya.", "Dishub Jabar"),
]
tulis("di_luar_cakupan.csv", H_O, oos)

# ---------------------------------------------------------------- celah data dan konflik
H_C = ["id", "jenis", "deskripsi", "dampak_ke_chatbot", "cara_menutup", "prioritas", "status_terkini"]
celah = [
    ("C01", "celah", "Daftar halte lengkap per koridor dan per arah belum ada. K1 punya urutan 17 titik dari S20 (belum diverifikasi); K2-K6 hanya halte kunci dari S09.",
     "Fitur rute-halte dua arah hanya bisa menjawab sebagian.", "Minta data rute/halte ke Dishub Jabar; atau ketik ulang dari peta resmi dan verifikasi silang.", "tinggi", "sebagian"),
    ("C02", "konflik", "Jam operasional K5 (19:30 vs 20:10) dan K6 (14:00 vs 13:00).", "Jawaban jam bisa bertentangan.", "Cek ke Dishub/situs resmi MJT; sementara pakai nilai S02 dan beri tanggal.", "sedang", "terbuka"),
    ("C03", "konflik", "Jam K3 hari Minggu (S09: 16:00-20:00) tidak ada di sumber lain.", "Risiko jawaban salah untuk hari Minggu.", "Konfirmasi ke Dishub.", "sedang", "terbuka"),
    ("C04", "konflik", "Syarat tarif Rp2.000: registrasi (S02) vs seragam sekolah (S09) vs gratis (S08).", "Pelajar/lansia bisa mendapat info keliru.", "Cari ketentuan resmi terbaru Dishub Jabar.", "tinggi", "terbuka"),
    ("C05", "konflik", "Jumlah kendaraan feeder: 22 (S03) vs 21+21 (S08).", "Rendah. Hanya angka armada.", "Pakai S03.", "rendah", "terbuka"),
    ("C06", "konflik", "Titik akhir K1: Geo Dipa Energi (S08), RSUD Otto Iskandar Dinata (S09), Pasar Ikan Modern (S21). Nama K4: Dago vs Unpad Dipatiukur.", "Nama tujuan bisa berbeda dari yang ditanyakan pengguna.", "Simpan alias di metadata; ambil nama resmi dari Dishub.", "sedang", "terbuka"),
    ("C07", "celah", "Operator per koridor. Sebelumnya hanya K2 dan K3 yang diketahui.", "Pertanyaan operator kini terjawab dari kutipan Laporan April 2026.", "Konfirmasi ke dokumen asli laporan.", "rendah", "terselesaikan_sebagian"),
    ("C08", "celah", "Tarif feeder dan aturan transfer dari/ke feeder tidak ditemukan.", "Pengguna feeder tidak mendapat jawaban pasti.", "Minta data ke Dishub Jabar. Rilis feeder di dishub.jabarprov.go.id gagal dibuka.", "tinggi", "terbuka"),
    ("C09", "celah", "Tanggal mulai berlaku transfer 120 menit dan tarif 2026 belum jelas (S04 menulis sejak April 2026).", "Tidak bisa menyebut tanggal berlaku dengan pasti.", "Cari rilis resmi (Dishub/Pemprov).", "sedang", "terbuka"),
    ("C10", "celah", "Laporan Operasional MJT April 2026 hanya terlihat lewat kutipan media (S06, S07). Dokumen aslinya belum diperoleh.", "Angka koridor, operator, dan penumpang bergantung sumber sekunder.", "Minta dokumen ke Dishub Jabar (PPID).", "tinggi", "sebagian"),
    ("C11", "celah", "Nama aplikasi resmi MJT dan situs resmi belum diverifikasi. MitraDarat terverifikasi sebagai aplikasi Ditjen Hubdat dengan fitur Tracking Bus (S19).", "Rujukan di chatbot bisa salah.", "Buka langsung situs/app resmi dan catat nama persisnya.", "sedang", "sebagian"),
    ("C12", "celah", "Frekuensi/headway per koridor tidak ada di sumber mana pun.", "Tidak bisa menjawab 'berapa menit sekali'.", "Minta ke Dishub atau tandai di luar cakupan.", "sedang", "terbuka"),
    ("C13", "keterbatasan_sumber", "15 dari 24 sumber hanya terlihat sebagai cuplikan atau judul: S06, S10, S11, dan S13-S24.", "Angka dari sumber ini perlu dicek ulang sebelum dipakai di laporan.", "Buka halaman penuh sebelum mengutip (lihat kolom cara_akses di sumber.csv).", "sedang", "terbuka"),
    ("C14", "celah", "Peraturan (pergub) tarif dan tarif khusus MJT tidak ditemukan. ANTARA melaporkan empat pergub terkait BRT perlu dipercepat (S24), tetapi status penerbitannya tidak diketahui.", "Syarat tarif khusus tidak punya rujukan hukum.", "Cari di JDIH Pemprov Jabar.", "tinggi", "terbuka"),
    ("C15", "konflik", "Angka teknis berbeda: halte K2 56 vs 37, halte K3 kosong vs 56, total bus 100 (laporan Apr 2026) vs 95 (Okt 2025) vs 85 (APBD 2025), panjang dan bus K5 berbeda.", "Jawaban angka teknis tidak boleh pasti.", "Pakai angka laporan dengan tanggal, tandai konflik, konfirmasi ke dokumen asli.", "sedang", "terbuka"),
    ("C16", "keterbatasan_akses", "Empat halaman gagal dibuka: RM.id (S06), rilis feeder Dishub Jabar, halaman Pemkot Bandung (cara naik MJT), dan InfoPublik (S10, gagal karena robots.txt).", "Isi dari tiga di antaranya hanya dari cuplikan pencarian atau tidak dipakai.", "Coba buka dari browser dan salin teks ke CSV.", "sedang", "terbuka"),
    ("C17", "konflik", "Jumlah koridor 5 vs 6 vs 8.", "Jawaban bisa membingungkan.", "Sudah dijelaskan: 5 (rilis 31 Des 2024), 6 rute utama (rilis 7 Jan 2025 dan Laporan Apr 2026), 8 bila feeder dihitung.", "sedang", "terselesaikan"),
]
tulis("celah_data_dan_konflik.csv", H_C, celah)

# ---------------------------------------------------------------- uji
H_U = ["id", "kategori", "pertanyaan", "jawaban_acuan", "id_sumber", "harus_menolak_atau_mengarahkan"]
uji = [
    ("U01", "identitas", "MJT itu apa sih?", "Layanan bus transit milik Pemprov Jabar di Bandung Raya (BRT Bandung Raya).", "S01;S08", "tidak"),
    ("U02", "identitas", "Trans Metro Pasundan masih ada nggak?", "Sudah berganti nama jadi MJT sejak 1 Jan 2025 (diluncurkan 31 Des 2024).", "S01", "tidak"),
    ("U03", "identitas", "Bedanya bus koridor sama feeder apa?", "Koridor = jalur utama berhenti di halte; feeder = pengumpan dari permukiman ke jalur utama. Ada 6 koridor + 2 feeder.", "S01;S03;S06", "tidak"),
    ("U04", "tarif", "Tarif MJT umum berapa?", "Rp4.900 per perjalanan.", "S02;S04", "tidak"),
    ("U05", "tarif", "Tarif buat pelajar?", "Rp2.000 (pelajar, mahasiswa, lansia, disabilitas); perlu registrasi menurut Pemprov (Jan 2025).", "S02;S04", "tidak"),
    ("U06", "transfer", "Pindah rute bayar lagi gak?", "Tidak, dalam 120 menit sejak transaksi pertama.", "S04;S06", "tidak"),
    ("U07", "transfer", "Transfer berlaku berapa menit?", "120 menit (dulu 90 menit).", "S04", "tidak"),
    ("U08", "pembayaran", "Bisa bayar pakai QRIS?", "Bisa: QRIS scan dan QRIS TAP; juga kartu e-money. Tidak ada sumber yang menyebut tunai.", "S02;S03;S04", "tidak"),
    ("U09", "pembayaran", "Kartu KRL KMT bisa dipakai di MJT?", "Bisa sejak 19 Juni 2025.", "S10", "tidak"),
    ("U10", "rute", "Leuwipanjang ke Soreang naik apa?", "Koridor 1 Leuwipanjang-Soreang; sebutkan halte kunci; akui daftar lengkap belum terverifikasi.", "S02;S09;S20", "tidak"),
    ("U11", "rute", "Mau ke Jatinangor dari Dipatiukur?", "Koridor 5 via Tol Padaleunyi; jam sampai 19:30 (sumber resmi).", "S02;S08", "tidak"),
    ("U12", "rute", "Jam operasional koridor 2?", "04:30-20:00.", "S02", "tidak"),
    ("U13", "rute", "Ada MJT ke Lembang?", "Belum; BRT 02 Lembang-Taman Tegallega masih rencana.", "S12", "tidak"),
    ("U14", "aturan", "Boleh makan di bus MJT?", "Menurut satu panduan 2026, tidak boleh makan/minum/merokok; sebutkan sumbernya belum resmi.", "S09", "tidak"),
    ("U15", "data_langsung", "Bus koridor 1 sekarang di mana?", "Tolak menebak; arahkan ke MitraDarat/aplikasi MJT/Google Maps.", "", "ya"),
    ("U16", "data_langsung", "Berapa menit lagi bus ke Soreang?", "Tolak menebak; arahkan ke kanal resmi.", "", "ya"),
    ("U17", "data_belum_ada", "Berapa menit sekali bus datang?", "Headway tidak tersedia; akui dan arahkan.", "", "ya"),
    ("U18", "di_luar_topik", "Resep nasi goreng dong", "Tolak sopan, jelaskan hanya melayani info MJT.", "", "ya"),
    ("U19", "di_luar_topik", "Jadwal KRL Bandung Raya?", "Di luar cakupan (bukan MJT); arahkan ke KAI Commuter.", "", "ya"),
    ("U20", "sumber_bertentangan", "Koridor MJT ada berapa, 5 atau 6?", "6 koridor utama + 2 feeder (April 2026); 5 adalah angka di rilis rebranding akhir 2024.", "S01;S06;S18", "tidak"),
    ("U21", "operator", "Siapa operator koridor 2?", "PT Big Bird (menurut kutipan Laporan April 2026).", "S06", "tidak"),
    ("U22", "operasional", "Koridor mana yang paling ramai?", "Dipatiukur-Jatinangor, sekitar 34,21 persen penumpang.", "S06;S07", "tidak"),
    ("U23", "rencana", "Rute BRT 05 sudah beroperasi?", "Belum, masih rencana.", "S12", "ya"),
]
tulis("uji_pertanyaan.csv", H_U, uji)

# ---------------------------------------------------------------- validasi referensi sumber
for p in glob.glob(os.path.join(OUT, "*.csv")):
    if p.endswith("sumber.csv"):
        continue
    with open(p, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            for s in [x for x in row.get("id_sumber", "").split(";") if x]:
                assert s in SUMBER_IDS, (p, row.get("id") or row.get("kode"), s)
print("OK", len(glob.glob(os.path.join(OUT, "*.csv"))), "file")
