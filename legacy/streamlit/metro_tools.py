"""Panel peta dan layanan penumpang untuk Tanya MJT."""

import json
from html import escape
from pathlib import Path
from urllib.parse import urlencode

import streamlit as st

from backend.rag import read_csv, read_official_faq


BASE_DIR = Path(__file__).resolve().parents[2]
ROUTE_SOURCE = "https://transportforbandung.org/peta/metro-jabar-trans"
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


def render_online_map(routes, code):
    geometry = json.loads((BASE_DIR / "data" / "routes" / "metro_routes.json").read_text(encoding="utf-8"))
    stop_data = json.loads((BASE_DIR / "data" / "routes" / "metro_stops.json").read_text(encoding="utf-8"))
    visible_routes = [
        {"code": key, "label": f"{key} · {name}", "color": geometry[key]["color"],
         "lines": geometry[key]["lines"], **stop_data.get(key, {})}
        for key, name in routes.items() if key in geometry and (code is None or key == code)
    ]
    if not visible_routes:
        st.info("Garis rute online untuk jalur ini belum tersedia.")
        return

    selected_stop = None
    if code is not None and visible_routes[0].get("stops"):
        route = visible_routes[0]
        stops = route["stops"]
        directions = route["directions"]

        def stop_label(index):
            name, _, _, direction_ids, *reference = stops[index]
            status = " (referensi diagram)" if reference else ""
            return f"{name}{status} · {' / '.join(directions[i] for i in direction_ids)}"

        route["selectedStop"] = st.selectbox(
            "Cari halte atau titik", range(len(stops)), index=None,
            format_func=stop_label, key=f"online_stop_{code}",
            placeholder="Pilih halte untuk memperbesar peta",
        )
        if route["selectedStop"] is not None:
            selected_stop = stops[route["selectedStop"]]

    template = (BASE_DIR / "frontend" / "metro_map.html").read_text(encoding="utf-8")
    route_data = json.dumps(visible_routes, separators=(",", ":")).replace("<", "\\u003c")
    st.iframe(
        template.replace("__ROUTE_DATA__", route_data), height=372,
        alt="Peta interaktif berwarna Metro Jabar Trans",
    )
    legend = "".join(
        f'<span><i style="--route-color:{escape(route["color"])}"></i>{escape(route["code"])}</span>'
        for route in visible_routes
    )
    st.html(f'<div class="metro-route-legend" aria-label="Warna rute">{legend}</div>')
    if code is None:
        st.caption("Ketuk garis untuk fokus ke satu rute. Garis putus-putus menandai feeder.")
    else:
        st.caption("Perbesar peta untuk melihat halte. Ketuk titik untuk melihat nama dan arah.")
        if any(len(stop) > 4 for stop in visible_routes[0].get("stops", [])):
            st.caption("Titik berbingkai putus-putus merujuk diagram. Layanan K5 saat ini belum terkonfirmasi di titik tersebut.")
    st.caption(f"Data lintasan dan halte dari [Transport for Bandung]({ROUTE_SOURCE}).")
    if selected_stop:
        _, lon, lat, *_ = selected_stop
        query = urlencode({"api": 1, "query": f"{lat},{lon}"})
        st.link_button("Buka titik halte di Google Maps", f"https://www.google.com/maps/search/?{query}")


def render_map(routes):
    mode = st.segmented_control(
        "Mode peta", ["Online", "Offline"], default="Online", required=True,
        key="map_mode",
    )
    online = mode == "Online"
    options = [None, *routes] if online else list(routes)
    code = st.selectbox(
        "Koridor atau feeder", options,
        format_func=lambda key: f"{key} · {routes[key]}" if key else "Semua rute",
        key="map_online_route" if online else "map_offline_route",
    )
    if online:
        render_online_map(routes, code)
        return

    stops = list(dict.fromkeys(
        row["nama_halte_atau_titik"] for row in read_csv("halte_kunci.csv")
        if row["kode_koridor"] == code and row["nama_halte_atau_titik"]
    ))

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


def render_passenger_tools(feature):
    routes = {
        row["kode"]: row["nama_rute"] for row in read_csv("koridor.csv")
        if row["status_aktif"] == "ya"
    }
    with st.container(key="metro_tools", border=True):
        st.subheader(feature)
        if feature == "Peta":
            render_map(routes)
        elif feature == "FAQ":
            st.caption("FAQ Metro Jabar Trans · versi 0.0.1")
            for _, question, answer in read_official_faq():
                with st.expander(question):
                    st.markdown(answer)
        elif feature == "Gambar jalur":
            code = st.selectbox(
                "Pilih jalur", list(routes), key="image_route",
                format_func=lambda code: f"{code} · {routes[code]}",
            )
            folder = BASE_DIR / "assets" / "route-images"
            images = sorted(
                path for path in folder.glob("*")
                if path.is_file() and path.stem.upper() == code
                and path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
            )
            if images:
                st.image(str(images[0]), caption=f"{code} · {routes[code]}")
            else:
                st.info(f"Gambar belum tersedia. Simpan {code}.png atau {code}.jpg di folder assets/route-images.")
        else:
            st.write("Layanan pelanggan Metro Jabar Trans · 0821-2121-1800")
            st.link_button("Buka WhatsApp", "https://wa.me/6282121211800")
