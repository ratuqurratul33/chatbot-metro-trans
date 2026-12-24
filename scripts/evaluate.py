"""
Uji Tanya MJT dengan 23 pertanyaan di kb_mjt/uji_pertanyaan.csv.

  python -m scripts.evaluate          menjalankan chatbot pada semua pertanyaan uji -> hasil_uji.csv
  python -m scripts.evaluate --skor   menghitung skor dari kolom 'benar' (isi 1 atau 0 secara manual)

Skor dipakai untuk indikator keberhasilan di Bagian 2C dokumen:
  indikator 1: pertanyaan informasi (harus_menolak = tidak), target >= 80%
  indikator 2: pertanyaan yang harus ditolak/diarahkan (harus_menolak = ya), target >= 90%
"""
import csv
import sys
import time

from langchain_core.messages import SystemMessage

from backend import rag

HASIL = "hasil_uji.csv"
KOLOM = ["id", "kategori", "pertanyaan", "harus_menolak", "jawaban_acuan",
         "jawaban_chatbot", "sumber_dipakai", "benar", "catatan"]


def jalankan():
    vector_db = rag.load_index(rag.get_embeddings())
    llm = rag.get_llm()
    sistem = rag.build_system_prompt()
    soal = rag.read_csv("uji_pertanyaan.csv")
    with open(HASIL, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=KOLOM)
        w.writeheader()
        for n, r in enumerate(soal, 1):
            print(f"[{n}/{len(soal)}] {r['id']}: {r['pertanyaan']}")
            history = [SystemMessage(content=sistem)]           # tiap soal mulai dari percakapan kosong
            try:
                jawaban, sumber = rag.ask(llm, vector_db, history, r["pertanyaan"])
            except Exception as err:
                jawaban, sumber = f"ERROR: {err}", []
            w.writerow({"id": r["id"], "kategori": r["kategori"], "pertanyaan": r["pertanyaan"],
                        "harus_menolak": r["harus_menolak_atau_mengarahkan"],
                        "jawaban_acuan": r["jawaban_acuan"], "jawaban_chatbot": jawaban,
                        "sumber_dipakai": "; ".join(s["id_sumber"] for s in sumber),
                        "benar": "", "catatan": ""})
            time.sleep(5)                                       # jaga batas kuota API gratis
    print(f"\nSelesai. Buka {HASIL}, bandingkan jawaban_chatbot dengan jawaban_acuan, "
          "lalu isi kolom 'benar' dengan 1 atau 0. Setelah itu jalankan: python -m scripts.evaluate --skor")


def skor():
    with open(HASIL, encoding="utf-8-sig", newline="") as f:
        baris = [r for r in csv.DictReader(f) if r["benar"].strip() in ("0", "1")]
    for nama, nilai, target in (("Indikator 1 (pertanyaan informasi)", "tidak", 80),
                                ("Indikator 2 (tolak/arahkan)", "ya", 90)):
        grup = [r for r in baris if r["harus_menolak"] == nilai]
        if not grup:
            print(f"{nama}: belum ada baris yang dinilai")
            continue
        benar = sum(int(r["benar"]) for r in grup)
        persen = 100 * benar / len(grup)
        print(f"{nama}: {benar}/{len(grup)} = {persen:.0f}% (target >= {target}%) "
              f"{'LULUS' if persen >= target else 'BELUM'}")


if __name__ == "__main__":
    skor() if "--skor" in sys.argv else jalankan()
