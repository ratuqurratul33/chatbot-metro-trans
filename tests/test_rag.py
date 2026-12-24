"""
Tes cepat TANPA API (memakai embedding palsu), untuk memastikan kabel-kabel RAG benar.
Jalankan:  python -m tests.test_rag     (atau: pytest test_rag.py)
Catatan: tes ini memeriksa struktur data, filter, dan prompt, BUKAN kualitas jawaban Gemini.
"""
import tempfile

from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from backend import rag


def test_dokumen_dan_filter():
    docs = rag.build_documents()
    assert 80 <= len(docs) <= 100, len(docs)
    teks = " ".join(d.page_content for d in docs)
    # data usang tidak boleh ikut diindeks
    assert "Rp5000" not in teks and "transfer 90 menit lama" not in teks
    assert all(d.metadata["status_verifikasi"] != "usang" for d in docs)
    # kolom yang tidak seragam sudah dinormalkan
    assert all(d.metadata["status_aktif"] in ("ya", "tidak", "rencana") for d in docs)
    # halte digabung per koridor, rencana digabung jadi satu chunk
    assert sum(d.metadata["file"] == "halte_kunci.csv" for d in docs) == 7
    rencana = [d for d in docs if d.metadata["file"] == "rencana_ekspansi.csv"]
    assert len(rencana) == 1 and rencana[0].page_content.startswith("RENCANA (BELUM BEROPERASI)")
    # semua baris punya sumber, kecuali baris yang memang mencatat "data belum tersedia" (F04)
    assert all(d.metadata["id_sumber"] or d.metadata["status_verifikasi"] == "belum_tersedia" for d in docs)
    # kode internal sumber (S08, S09, ...) tidak boleh bocor ke teks yang dibaca LLM
    import re
    assert not any(re.search(r"\bS\d{2}\b", d.page_content + d.metadata["catatan"]) for d in docs)


def test_sumber_valid():
    for d in rag.build_documents():
        for sid in [s for s in d.metadata["id_sumber"].replace(",", ";").split(";") if s.strip()]:
            assert sid.strip() in rag.load_sources(), (d.metadata["row_id"], sid)


def test_guardrail_data_langsung():
    harus = ["Bus koridor 1 sekarang di mana?", "Berapa menit lagi bus ke Soreang?",
             "Kapan bus sampai di halte Dipatiukur?", "posisi bus MJT dimana ya sekarang"]
    jangan = ["Berapa tarif MJT untuk pelajar?", "Bus MJT ke Soreang dari mana?",
              "Berapa menit sekali bus datang?", "Pindah rute bayar lagi nggak?"]
    assert all(rag.check_dynamic(q) for q in harus)
    assert not any(rag.check_dynamic(q) for q in jangan)
    assert "MitraDarat" in rag.check_dynamic(harus[0])


def test_susun_pesan():
    history = [SystemMessage("SISTEM")]
    for i in range(10):
        history += [HumanMessage(f"tanya {i}"), AIMessage(f"jawab {i}")]
    msgs = rag.build_messages(history, "tarif?", "KONTEKS-X")
    assert isinstance(msgs[0], SystemMessage) and msgs[0].content == "SISTEM"
    assert isinstance(msgs[1], HumanMessage)                      # giliran pertama selalu user
    assert len(msgs) <= rag.MAX_HISTORY + 2
    assert "KONTEKS-X" in msgs[-1].content and "tarif?" in msgs[-1].content
    assert all("KONTEKS-X" not in m.content for m in history)     # riwayat tidak tercemar konteks


def test_query_lanjutan():
    h = [SystemMessage("s"), HumanMessage("Berapa tarif MJT umum?"), AIMessage("Rp4.900")]
    assert rag.make_search_query(h, "kalau pelajar?") == "Berapa tarif MJT umum? kalau pelajar?"
    assert rag.make_search_query(h, "Apa bedanya bus koridor dan feeder di MJT sekarang?").startswith("Apa bedanya")


def test_system_prompt():
    p = rag.build_system_prompt()
    assert "{penolakan}" not in p and "MitraDarat" in p and "RENCANA" in p
    assert p.count("- Jika ditanya seperti") == 8                  # 8 baris di_luar_cakupan.csv


def test_alur_end_to_end_dengan_llm_palsu():
    class LLMPalsu:
        def invoke(self, messages):
            self.pesan = messages
            return AIMessage("jawaban uji")
    with tempfile.TemporaryDirectory() as tmp:
        emb = DeterministicFakeEmbedding(size=64)
        db = rag.build_index(embeddings=emb, index_dir=tmp, pause=0)
        db2 = rag.load_index(emb, index_dir=tmp)
        llm = LLMPalsu()
        jawaban, sumber = rag.ask(llm, db2, [SystemMessage("S")], "Berapa tarif MJT umum?")
        assert jawaban == "jawaban uji" and len(sumber) >= 1
        assert "KONTEKS:" in llm.pesan[-1].content and "status:" in llm.pesan[-1].content
        # pertanyaan data langsung tidak boleh memanggil LLM
        llm2 = LLMPalsu()
        j2, s2 = rag.ask(llm2, db2, [SystemMessage("S")], "Bus koridor 1 sekarang di mana?")
        assert not hasattr(llm2, "pesan") and s2 == [] and "MitraDarat" in j2


if __name__ == "__main__":
    for nama, fn in list(globals().items()):
        if nama.startswith("test_"):
            fn()
            print("lulus:", nama)
