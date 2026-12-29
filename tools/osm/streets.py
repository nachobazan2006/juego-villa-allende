"""Mobiliario de calle generado desde OSM: carteles con nombre en las esquinas y arbolado de vereda."""
from __future__ import annotations

import math

from shapely.geometry import LineString, Point
from shapely.prepared import prep

from roads import ROAD_WIDTH, SIDEWALK_W, is_skipped, road_width, short_name


def corner_signs(features, road_geom, half: float) -> list[dict]:
    """Un poste por esquina con nombre (nodo compartido por calles de distinto nombre)."""
    ways_at: dict[int, list] = {}
    for f in features:
        if f.tags.get("highway") not in ROAD_WIDTH or not isinstance(f.geom, LineString) or is_skipped(f.tags):
            continue
        nm = f.tags.get("name")
        if not nm:
            continue
        cs = list(f.geom.coords)
        for k, nid in enumerate(f.node_ids):
            nb = cs[k + 1] if k + 1 < len(cs) else cs[k - 1]
            ways_at.setdefault(nid, []).append((short_name(nm), cs[k], nb, road_width(f.tags) or 6.0))
    proad = prep(road_geom)
    out = []
    for nid, lst in ways_at.items():
        names = {}
        for nm, p, nb, w in lst:
            names.setdefault(nm, (p, nb, w))
        if len(names) < 2:
            continue
        p = lst[0][1]
        if not (-half < p[0] < half and -half < p[1] < half):
            continue
        maxw = max(v[2] for v in names.values())
        r = maxw / 2 + 1.4
        best = None
        for k in range(16):
            a = k * math.pi / 8 + math.pi / 16
            q = Point(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r)
            if not proad.contains(q):
                best = q
                break
        if best is None:
            continue
        blades = []
        for nm, (pp, nb, w) in list(names.items())[:2]:
            blades.append({"text": nm, "angle": round(math.atan2(nb[1] - pp[1], nb[0] - pp[0]), 4)})
        out.append({"pos": [round(best.x, 2), round(best.y, 2)], "blades": blades})
    return out


def street_trees(features, avoid, half: float, spacing: float = 10.0) -> list:
    """Árboles alineados en las veredas de calles residenciales y avenidas."""
    pav = prep(avoid)
    pts = []
    for f in features:
        hw = f.tags.get("highway")
        if hw not in ("residential", "secondary", "tertiary", "living_street") or is_skipped(f.tags):
            continue
        if not isinstance(f.geom, LineString) or f.tags.get("junction") == "roundabout":
            continue
        off = (road_width(f.tags) or 7.0) / 2 + SIDEWALK_W - 0.7
        for side in (off, -off):
            try:
                line = f.geom.offset_curve(side)
            except Exception:
                continue
            if line.is_empty or line.geom_type != "LineString":
                continue
            d = spacing * 0.5
            while d < line.length:
                q = line.interpolate(d)
                if -half < q.x < half and -half < q.y < half and not pav.contains(q):
                    pts.append((q.x, q.y, "palm" if "Derqui" in f.tags.get("name", "") else "street"))
                d += spacing
    return pts


def street_lamps(features, avoid, half: float, spacing: float = 32.0) -> list:
    """Faroles en el borde de vereda de avenidas y calles, alternando lados."""
    pav = prep(avoid)
    pts = []
    for f in features:
        hw = f.tags.get("highway")
        if hw not in ("residential", "secondary", "tertiary", "primary") or is_skipped(f.tags):
            continue
        if not isinstance(f.geom, LineString) or f.tags.get("junction") == "roundabout":
            continue
        off = (road_width(f.tags) or 7.0) / 2 + 0.5
        for k, side in enumerate((off, -off)):
            try:
                line = f.geom.offset_curve(side)
            except Exception:
                continue
            if line.is_empty or line.geom_type != "LineString":
                continue
            d = spacing * (0.25 + 0.5 * k)
            while d < line.length:
                q = line.interpolate(d)
                if -half < q.x < half and -half < q.y < half and not pav.contains(q):
                    pts.append((q.x, q.y, "lamp"))
                d += spacing
    return pts
