"""Plano de la zona para el minimapa y el mapa grande (game/ui/game_map.gd).

Dibuja las celdas ya armadas vistas desde arriba, 1 píxel = 1 metro, y lo guarda como mapa.dat (un PNG con otro nombre para que
Godot no lo importe). Los nombres de calles salen de OSM y los lugares, de data/corrections/<zona>/mapa.json (a mano).
"""
from __future__ import annotations

import io
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw
from shapely.geometry import LineString
from shapely.ops import linemerge

COLOR = {"base": "#59663f", "forest": "#4c6b3a", "green": "#64863f", "dirt": "#8a7a58", "pitch": "#6f9a48", "water": "#4f86a8", "gravel": "#8f8876",
         "sidewalk": "#8b887f", "plaza": "#8b887f", "walkway": "#9a9484", "lajas": "#8b887f", "ladrillo": "#94786a", "concrete": "#85837d",
         "path": "#9a9484", "vereda_cemento": "#8b887f", "vereda_vieja": "#8b887f", "vereda_tierra": "#7d7a5c", "cuneta": "#34363a", "rubber": "#a0604c", "parking": "#5d5f62", "road": "#34363a"}
COLOR.update({"road_adoquin": "#5d5f62"} | {k: COLOR["road"] for k in ("road_vieja", "road_nueva", "road_hormigon", "road_hormigon_viejo", "road_banquina")})
TECHO, BORDE = "#b9a890", "#6d6252"


def pintar(cells: list[dict], box: dict) -> bytes:
    im = Image.new("RGB", (round(box["w"]), round(box["h"])), COLOR["base"])
    d = ImageDraw.Draw(im)

    def tris(t, ox, oz, col):
        for i in range(0, len(t) - 5, 6):
            d.polygon([(t[i + k] + ox, t[i + k + 1] + oz) for k in (0, 2, 4)], fill=col)
    at = [(c, c["center"][0] - box["x"], c["center"][1] - box["z"]) for c in cells]
    for k, col in COLOR.items():
        for c, ox, oz in at:
            tris(c["ground"].get(k, []), ox, oz, col)
    for c, ox, oz in at:
        for b in c["buildings"]:
            r = b["ring"]
            q = [(r[i] + ox, r[i + 1] + oz) for i in range(0, len(r) - 1, 2)]
            if len(q) > 2:
                d.polygon(q, fill=TECHO, outline=BORDE)
        for p in c["props"]:
            if p["type"] != "piezas":
                continue
            f = (math.cos(p.get("yaw", 0.0)), math.sin(p.get("yaw", 0.0)))
            w = lambda x, z: (p["pos"][0] + f[1] * x + f[0] * z + ox, p["pos"][1] - f[0] * x + f[1] * z + oz)
            for v in p["p"]:                                   # techos de los locales armados pieza por pieza
                if v[0] == "piso" and v[3] > 2.4:
                    d.polygon([w(*q) for q in v[1]], fill=TECHO, outline=BORDE)
                elif v[0] == "caja" and v[1][1] > 2.4 and min(v[2][0], v[2][2]) > 3.0:
                    (x, _, z), (a, _, b) = v[1], v[2]
                    d.polygon([w(x + i * a / 2, z + j * b / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fill=TECHO, outline=BORDE)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=COLOR["base"], width=3)      # lo de afuera repite el borde
    buf = io.BytesIO()
    im.save(buf, "PNG", compress_level=9)
    return buf.getvalue()


def calles(feats, area) -> list:
    """[nombre, x, z, giro en radianes, largo] en la mitad del tramo más largo de cada calle con nombre."""
    by: dict = {}
    for f in feats:
        if f.tags.get("highway") and f.tags.get("name") and isinstance(f.geom, LineString):
            g = f.geom.intersection(area)
            by.setdefault(f.tags["name"], []).extend(p for p in getattr(g, "geoms", [g]) if isinstance(p, LineString) and p.length > 1)
    out = []
    for name, ls in sorted(by.items()):
        m = linemerge(ls) if len(ls) > 1 else (ls[0] if ls else None)
        if m is None:
            continue
        long = max(getattr(m, "geoms", [m]), key=lambda q: q.length)
        if long.length < 60:
            continue
        a, c, b = (long.interpolate(t, normalized=True) for t in (0.4, 0.5, 0.6))
        yaw = math.atan2(b.y - a.y, b.x - a.x)
        yaw = yaw - math.pi if yaw > math.pi / 2 else yaw + math.pi if yaw <= -math.pi / 2 else yaw
        out.append([name, round(c.x, 1), round(c.y, 1), round(yaw, 3), round(long.length)])
    return out


def lugares(path: Path) -> list:
    return json.loads(path.read_text(encoding="utf-8"))["lugares"] if path.exists() else []
