"""Panel peta dan layanan penumpang untuk Tanya MJT."""

from html import escape
from urllib.parse import urlencode

import streamlit as st

from rag import read_csv


OSM_EMBED = "https://www.openstreetmap.org/export/embed.html?" + urlencode({
    "bbox": "107.40,-7.07,107.84,-6.80",
    "layer": "mapnik",
})
SCHEME_NOTE = "Titik yang tercatat di basis pengetahuan. Daftar dan urutan halte bisa berbeda menurut arah dan sumber."
SCHEME_STYLE = """
body { font: 1rem system-ui, sans-serif; color: #e4f4ff; background: #102743;
       max-width: 42rem; margin: 2rem auto; padding: 0 1rem; }
.metro-scheme { margin: .75rem 0; padding: .25rem 0 .25rem 1.35rem;
                list-style: none; border-left: 2px solid #58b9f4; }
.metro-scheme li { position: relative; padding: .3rem 0; }
.metro-scheme li::before { content: ""; position: absolute; left: -1.72rem;
    top: .75rem; width: .55rem; height: .55rem; border-radius: 50%;
    background: #91e8ff; box-shadow: 0 0 0 2px #102743; }
"""


def render_map(routes):
    code = st.selectbox(
        "Koridor atau feeder", list(routes),
        format_func=lambda code: f"{code} · {routes[code]}",
        key="map_route",
    )
    stops = list(dict.fromkeys(
        row["nama_halte_atau_titik"] for row in read_csv("halte_kunci.csv")
        if row["kode_koridor"] == code and row["nama_halte_atau_titik"]
    ))
    mode = st.segmented_control(
        "Mode peta", ["Online", "Offline"], default="Online", required=True,
        key="map_mode",
    )

    if mode == "Online":
        st.iframe(OSM_EMBED, height=260, alt="Peta interaktif Bandung Raya dari OpenStreetMap")
        if stops:
            stop = st.selectbox("Cari halte atau titik", stops, key=f"map_stop_{code}")
            query = urlencode({"api": 1, "query": f"{stop}, Bandung Raya"})
            st.link_button("Cari titik di Google Maps", f"https://www.google.com/maps/search/?{query}")
        else:
            st.caption("Daftar titik untuk feeder ini belum tersedia.")
        return

    if not stops:
        st.info("Skema offline untuk feeder ini belum tersedia.")
        return

    heading = escape(f"{code} · {routes[code]}")
    items = "".join(f"<li>{escape(stop)}</li>" for stop in stops)
    diagram = f'<ul class="metro-scheme">{items}</ul>'
    st.caption(SCHEME_NOTE)
    with st.container(height=250, border=False):
        st.html(diagram)

    document = f"""<!doctype html>
<html lang="id">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Skema halte MJT · {heading}</title>
<style>{SCHEME_STYLE}</style>
<h1>{heading}</h1>
<p>{SCHEME_NOTE}</p>
{diagram}
</html>"""
    st.download_button(
        "Unduh skema offline", document, file_name=f"mjt-{code.lower()}.html",
        mime="text/html", on_click="ignore",
    )


def render_passenger_tools():
    routes = {
        row["kode"]: row["nama_rute"] for row in read_csv("koridor.csv")
        if row["status_aktif"] == "ya"
    }
    with st.container(key="metro_tools", border=True):
        st.subheader("Info perjalanan")
        feature = st.segmented_control(
            "Fitur", ["Peta", "FAQ", "Gambar jalur", "WhatsApp"],
            default="Peta", required=True, label_visibility="collapsed",
        )
        if feature == "Peta":
            render_map(routes)
        elif feature == "FAQ":
            st.info("FAQ tambahan akan ditampilkan setelah materi tersedia.")
        elif feature == "Gambar jalur":
            st.selectbox(
                "Pilih jalur", list(routes), key="image_route",
                format_func=lambda code: f"{code} · {routes[code]}",
            )
            st.info("Gambar untuk jalur ini belum tersedia.")
        else:
            st.info("Layanan pelanggan via WhatsApp belum tersedia.")
            st.button("Hubungi layanan pelanggan", disabled=True)
