"""
Tanya MJT - Asisten informasi Metro Jabar Trans Bandung Raya
Dikembangkan dari kerangka dasar Multazam (Streamlit + LangChain + Gemini) dengan tambahan RAG.
Cara jalankan : streamlit run legacy/streamlit/project_app.py
"""
from pathlib import Path

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from backend import rag
from metro_tools import render_passenger_tools

st.set_page_config(
    page_title="Tanya MJT", page_icon="🚌", layout="wide",
    initial_sidebar_state="collapsed",
)

st.html(Path(__file__).with_name("metro.css"))


# Streamlit menjalankan ulang seluruh skrip di setiap interaksi.
# cache_resource membuat indeks FAISS dan klien Gemini dimuat SEKALI saja.
@st.cache_resource(show_spinner="Memuat basis pengetahuan MJT...")
def load_resources():
    vector_db = rag.load_index(rag.get_embeddings())
    return vector_db, rag.get_llm(), rag.build_system_prompt()


def tampilkan_sumber(sumber):
    """Sumber diambil dari metadata data (bukan karangan LLM), jadi tautannya pasti benar."""
    if not sumber:
        return
    with st.expander("Lihat sumber"):
        for s in sumber:
            peringatan = "" if s["cara_akses"] == "dibaca_penuh" else " (hanya cuplikan, perlu dicek ulang)"
            judul = f"[{s['judul']}]({s['url']})" if s["url"] else s["judul"]
            st.markdown(f"- {judul} · {s['penerbit']} · {s['tanggal_terbit']}{peringatan}")


def reset_chat():
    for key in ("chat_history", "sumber_log", "pending_prompt"):
        st.session_state.pop(key, None)


def render_chat_history(show_suggestions):
    history = st.session_state.get("chat_history", [])
    if show_suggestions and len(history) <= 1:
        with st.container(key="metro_welcome", border=True):
            st.html("""
                <h2>Mau naik MJT ke mana?</h2>
                <p>Aku bisa bantu cari rute dan halte, cek tarif, atau jelaskan cara bayar.</p>
            """)
            st.caption("Coba tanyakan")
            suggestions = (
                "Apa bedanya bus koridor dan feeder?",
                "Berapa tarif MJT untuk pelajar?",
                "Pindah rute bayar lagi nggak?",
                "Bisa bayar pakai QRIS?",
            )
            first, second = st.columns(2)
            for index, question in enumerate(suggestions):
                with (first, second)[index % 2]:
                    st.button(
                        question, width="stretch",
                        on_click=st.session_state.__setitem__, args=("pending_prompt", question),
                    )

    for i, chat in enumerate(history):
        if isinstance(chat, HumanMessage):
            with st.chat_message("user"):
                st.markdown(chat.text)
        elif isinstance(chat, AIMessage):
            with st.chat_message("assistant", avatar=":material/directions_bus:"):
                st.markdown(chat.text)
                tampilkan_sumber(st.session_state["sumber_log"].get(i))


def reply_to(user_prompt):
    if not rag.INDEX_DIR.exists():
        st.error("Indeks belum dibuat. Jalankan dulu di terminal:  python -m scripts.build_index")
        return
    try:
        vector_db, client_gemini, system_prompt = load_resources()
    except Exception as err:
        st.error(f"Gagal memuat aplikasi. Cek GEMINI_API_KEY di file .env. Detail: {err}")
        return

    # Buat chat history kalau belum ada (riwayat BERSIH: tanpa konteks RAG)
    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = [SystemMessage(content=system_prompt)]
        st.session_state["sumber_log"] = {}     # {indeks pesan AI: daftar sumber}

    with st.container(key="metro_reply"):
        with st.chat_message(name="user"):
            st.markdown(body=user_prompt)

        # retrieval + invoke response LLM, lalu tampilkan response AI
        try:
            with st.chat_message("assistant", avatar=":material/directions_bus:"):
                with st.spinner("Sedang mencari info perjalanan…"):
                    jawaban, sumber = rag.ask(client_gemini, vector_db,
                                              st.session_state["chat_history"], user_prompt)
                st.markdown(body=jawaban)
                tampilkan_sumber(sumber)
        except Exception as err:
            st.error("Maaf, ada kendala saat menghubungi Gemini (mungkin kuota habis). "
                     f"Coba lagi sebentar lagi. Detail: {err}")
            return

        # simpan ke riwayat hanya setelah berhasil
        st.session_state["chat_history"].append(HumanMessage(user_prompt))
        st.session_state["chat_history"].append(AIMessage(content=jawaban))
        st.session_state["sumber_log"][len(st.session_state["chat_history"]) - 1] = sumber


with st.container(key="metro_nav"):
    st.html('<h1 class="metro-brand">Tanya MJT</h1>')
    st.segmented_control(
        "Navigasi", ["Peta", "FAQ", "Gambar jalur", "WhatsApp"],
        key="metro_view", label_visibility="collapsed", wrap=True,
    )

feature = st.session_state["metro_view"]
if feature:
    with st.container(key="metro_back"):
        st.button(
            "Kembali ke Tanya MJT", icon=":material/directions_bus:",
            on_click=st.session_state.__setitem__, args=("metro_view", None),
        )
    render_passenger_tools(feature)
    st.stop()

typed_prompt = st.chat_input("Tanya rute, halte, tarif, atau cara bayar…", max_chars=500)
suggested_prompt = st.session_state.pop("pending_prompt", None)
user_prompt = (typed_prompt or suggested_prompt or "").strip()

with st.container(key="metro_conversation"):
    if len(st.session_state.get("chat_history", [])) > 1:
        st.button("Percakapan baru", icon=":material/add:", on_click=reset_chat)
    messages = st.container()
    with messages:
        render_chat_history(show_suggestions=not user_prompt)

if user_prompt:
    with messages:
        reply_to(user_prompt)
