import math
import re
from urllib.parse import urlencode

TRIP = re.compile(
    r"\bdari\s+(.+?)\s+(?:(?:mau|ingin|menuju)(?:\s+ke)?|ke)\s+(.+?)"
    r"(?=\s+(?:naik|pakai|gimana|bagaimana|lewat|turun|harus|bus(?:nya)?|angkot|berapa|tolong)\b|[?!.]|$)"
)
MAP_SOURCE = {
    "judul": "Peta Metro Jabar Trans",
    "url": "https://transportforbandung.org/peta/metro-jabar-trans",
}


def normalize(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def match_stop(text, stops):
    query = normalize(text.removeprefix("halte "))
    if query == "jatinangor":
        query = "unpad jatinangor"
    if not query:
        return None
    exact = [stop for stop in stops if normalize(stop[0]) == query]
    if exact:
        return sorted(exact)[0]
    matches = {tuple(stop) for stop in stops if f" {query} " in f" {normalize(stop[0])} "}
    return list(matches)[0] if len(matches) == 1 else None


def distance(a, b):
    lon_scale = 111_195 * math.cos(math.radians((a[2] + b[2]) / 2))
    return math.hypot((a[1] - b[1]) * lon_scale, (a[2] - b[2]) * 111_195)


def map_link(stop):
    name, lon, lat = stop
    query = urlencode({"api": 1, "query": f"{lat},{lon}"})
    return f"[{name}](https://www.google.com/maps/search/?{query})"


def find_trip(question, trip_network):
    match = TRIP.search(question.casefold())
    if not match:
        return None
    trips = [(route, direction, [tuple(point) for point in points])
             for route, direction, points in trip_network]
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
        return (f"Aku belum menemukan sambungan satu kali transit dari {origin[0]} ke "
                f"{destination[0]} pada data peta MJT.", [MAP_SOURCE])

    _, legs = min(choices, key=lambda option: option[0])
    steps = []
    for index, (code, direction, board, alight) in enumerate(legs, start=1):
        step = f"{index}. Naik **{code} arah {direction}** dari {map_link(board)}, lalu turun di {map_link(alight)}."
        if index == 2:
            meters = round(distance(legs[0][-1], board) / 10) * 10
            if meters:
                step += f" Halte transit berjarak sekitar **{meters} m** dalam garis lurus."
        steps.append(step)

    answer = [f"Berangkat dari {legs[0][2][0]}.", "\n".join(steps)]
    alight = legs[-1][-1]
    meters = round(distance(alight, destination) / 10) * 10
    if meters and alight[0] != destination[0]:
        answer.append(f"**Lanjut jalan kaki.** Dari {alight[0]} ke {map_link(destination)} sekitar "
                      f"**{meters} m** dalam garis lurus. Jarak berjalan kaki bisa lebih jauh.")
    return "\n\n".join(answer), [MAP_SOURCE]
