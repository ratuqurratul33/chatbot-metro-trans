"""Package the existing Tanya MJT data and frontend for a Cloudflare Worker."""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend import rag
from backend.metro_trip import network

WORKER = ROOT / "cloudflare_worker"
PUBLIC = WORKER / "public"


def copy_tree(source, destination):
    if source.exists():
        shutil.copytree(source, destination, dirs_exist_ok=True)


def main():
    dist = ROOT / "frontend" / "dist"
    if not (dist / "index.html").is_file():
        raise SystemExit("Build frontend terlebih dahulu: npm --prefix frontend run build")
    PUBLIC.mkdir(parents=True, exist_ok=True)
    copy_tree(dist, PUBLIC)
    copy_tree(ROOT / "assets" / "route-images", PUBLIC / "route-images")
    shutil.copy2(ROOT / "frontend" / "metro_map.html", PUBLIC / "metro_map.html")

    routes_dir = PUBLIC / "data" / "routes"
    routes_dir.mkdir(parents=True, exist_ok=True)
    for name in ("metro_routes.json", "metro_stops.json", "metro_stop_order.json"):
        shutil.copy2(ROOT / "data" / "routes" / name, routes_dir / name)

    documents = [
        {"text": doc.page_content, "metadata": doc.metadata}
        for doc in rag.build_documents()
    ]
    corridors = rag.read_csv("koridor.csv")
    geometry = json.loads((ROOT / "data" / "routes" / "metro_routes.json").read_text(encoding="utf-8"))
    stops = json.loads((ROOT / "data" / "routes" / "metro_stops.json").read_text(encoding="utf-8"))
    route_rows = [
        {"code": row["kode"], "label": f"{row['kode']} · {row['nama_rute']}",
         "color": geometry[row["kode"]]["color"], "lines": geometry[row["kode"]]["lines"],
         **stops.get(row["kode"], {})}
        for row in corridors if row["kode"] in geometry
    ]
    offline = [
        {"code": route, "direction": direction, "stops": [point[0] for point in points]}
        for route, direction, points in network() if route.startswith("K")
    ]
    image_files = {
        item.stem.upper(): item.name for item in (ROOT / "assets" / "route-images").iterdir()
        if item.is_file() and item.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
    }
    data = {
        "documents": documents,
        "sources": rag.read_csv("sumber.csv"),
        "system_prompt": rag.build_system_prompt(),
        "faq": [{"question": question, "answer": answer}
                for _, question, answer in rag.read_official_faq()],
        "offline": offline,
        "routes": route_rows,
        "trip_network": [[route, direction, [list(point) for point in points]]
                         for route, direction, points in network()],
        "images": sorted(image_files),
        "image_files": image_files,
    }
    (PUBLIC / "data").mkdir(parents=True, exist_ok=True)
    (PUBLIC / "data" / "worker_data.json").write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    print(f"Worker siap dikemas: {len(documents)} dokumen RAG, {len(route_rows)} rute, {len(image_files)} gambar.")


if __name__ == "__main__":
    main()
