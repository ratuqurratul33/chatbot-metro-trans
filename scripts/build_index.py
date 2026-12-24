"""
Bangun indeks FAISS dari knowledge base MJT.
Jalankan SEKALI (dan ulangi setiap isi knowledge base atau FAQ berubah):
    python -m scripts.build_index
"""
from backend import rag

docs = rag.build_documents()
print(f"{len(docs)} chunk siap diindeks")
for kategori in sorted({d.metadata["kategori"] for d in docs}):
    n = sum(1 for d in docs if d.metadata["kategori"] == kategori)
    print(f"  {kategori:<28}{n}")

rag.build_index(docs=docs)
print(f"Selesai. Indeks tersimpan di: {rag.INDEX_DIR}")
