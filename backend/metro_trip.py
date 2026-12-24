"""Rute perjalanan dari urutan halte OpenStreetMap dan titik pada peta MJT."""

import json
import math
import re
from functools import cache
from pathlib import Path
from urllib.parse import urlencode

BASE_DIR = Path(__file__).resolve().parents[1] / "data" / "routes"
MAP_SOURCE = {
    "judul": "Peta Metro Jabar Trans",
    "penerbit": "Transport for Bandung / OpenStreetMap",
    "url": "https://transportforbandung.org/peta/metro-jabar-trans",
    "cara_akses": "dibaca_penuh",
    "tanggal_terbit": "",
}
TRIP = re.compile(
    r"\bdari\s+(.+?)\s+(?:(?:mau|ingin|menuju)(?:\s+ke)?|ke)\s+(.+?)"
    r"(?=\s+(?:naik|pakai|gimana|bagaimana|lewat|turun|harus|bus(?:nya)?|angkot|berapa|tolong)\b|[?!.]|$)"
)


def normalize(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


@cache
def network():
    stops = json.loads((BASE_DIR / "metro_stops.json").read_text(encoding="utf-8"))
    orders = json.loads((BASE_DIR / "metro_stop_order.json").read_text(encoding="utf-8"))
    trips = []
    for code, direction_orders in orders.items():
        for direction, names in enumerate(direction_orders):
            points = {
                name: (name, lon, lat)
                for name, lon, lat, ids, *reference in stops[code]["stops"]
                if direction in ids and not reference
            }
            sequence = [points[name] for name in names if name in points]
            if len(sequence) >= 2:
                trips.append((code, sequence[-1][0], sequence))
    return trips


def match_stop(text, stops):
    query = normalize(text.removeprefix("halte "))
    if query == "jatinangor":
        query = "unpad jatinangor"
    if not query:
        return None
    exact = [stop for stop in stops if normalize(stop[0]) == query]
    if exact:
        return sorted(exact)[0]
    matches = {stop for stop in stops if f" {query} " in f" {normalize(stop[0])} "}
    return next(iter(matches)) if len(matches) == 1 else None


def distance(a, b):
    """Jarak lurus antar titik dalam meter."""
    lon_scale = 111_195 * math.cos(math.radians((a[2] + b[2]) / 2))
    return math.hypot((a[1] - b[1]) * lon_scale, (a[2] - b[2]) * 111_195)


def map_link(stop):
    name, lon, lat = stop
    query = urlencode({"api": 1, "query": f"{lat},{lon}"})
    return f"[{name}](https://www.google.com/maps/search/?{query})"


def find_trip(question):
    match = TRIP.search(question.casefold())
    if not match:
        return None
    trips = network()
    points = {stop for _, _, sequence in trips for stop in sequence}
    origin, destination = (match_stop(name.strip(), points) for name in match.groups())
    if not origin or not destination or origin == destination:
        return None

    starts = [(code, direction, stops[i:]) for code, direction, stops in trips
              for i, stop in enumerate(stops) if stop[0] == origin[0]]
    ends = []
    for code, direction, stops in trips:
        for i, stop in enumerate(stops[1:], start=1):
            walking = 0 if stop[0] == destination[0] else distance(stop, destination)
            if walking <= 600:
                ends.append((code, direction, stops[:i + 1], walking))
    choices = []
    for code, direction, first in starts:
        for last_code, last_direction, last, final_walk in ends:
            if last_code == code:
                if last[-1] in first[1:]:
                    legs = [(code, direction, first[0], last[-1])]
                    choices.append(((final_walk, len(legs), first.index(last[-1])), legs))
                continue
            for i, transfer in enumerate(first[1:], start=1):
                for j, board in enumerate(last[:-1]):
                    walking = distance(transfer, board)
                    if walking <= 180:
                        legs = [(code, direction, first[0], transfer),
                                (last_code, last_direction, board, last[-1])]
                        choices.append(((final_walk + walking, len(legs), i + len(last) - j), legs))
    if not choices:
        return f"Aku belum menemukan sambungan satu kali transit dari {origin[0]} ke {destination[0]} pada data peta MJT.", [MAP_SOURCE]

    _, legs = min(choices, key=lambda option: option[0])
    answer = [f"Aku pakai {legs[0][2][0]} sebagai titik berangkat."]
    for index, (code, direction, board, alight) in enumerate(legs, start=1):
        answer.append(f"{index}. Naik **{code} arah {direction}** dari {map_link(board)}, lalu turun di {map_link(alight)}.")
    alight = legs[-1][-1]
    meters = round(distance(alight, destination) / 10) * 10
    if meters and alight[0] != destination[0]:
        answer.append(f"Dari {alight[0]} ke titik {map_link(destination)} sekitar **{meters} m jarak lurus**. Jalur jalan kaki bisa lebih jauh.")
    if len(legs) == 2:
        meters = round(distance(legs[0][-1], legs[1][-2]) / 10) * 10
        if meters:
            answer.append(f"Saat transit, kedua halte berjarak sekitar **{meters} m jarak lurus**.")
    return "\n\n".join(answer), [MAP_SOURCE]
