"""Mobiliario de calle generado desde OSM: carteles con nombre en las esquinas y arbolado de vereda."""
from __future__ import annotations

import math
import random
import zlib

from shapely.geometry import LineString, Point
from shapely.prepared import prep

from zone import area_of

from calle import Auto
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
    area = prep(area_of(half))
    out = []
    for nid, lst in ways_at.items():
        names = {}
        for nm, p, nb, w in lst:
            names.setdefault(nm, (p, nb, w))
        if len(names) < 2:
            continue
        p = lst[0][1]
        if not area.contains(Point(p)):
            continue
        maxw = max(v[2] for v in names.values())
        best = None
        for k in range(64):
            r = maxw / 2 + 1.4 + (k // 16)
            a = (k % 16) * math.pi / 8 + math.pi / 16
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
    area = prep(area_of(half))
    pts = []
    for f in features:
        hw = f.tags.get("highway")
        if hw not in ("residential", "secondary", "tertiary", "living_street") or is_skipped(f.tags):
            continue
        if not isinstance(f.geom, LineString) or f.tags.get("junction") == "roundabout":
            continue
        off = (road_width(f.tags) or 7.0) / 2 + 0.6   # contra el cordón: deja libre el paso de peatones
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
                if area.contains(q) and not pav.contains(q):
                    pts.append((q.x, q.y, "palm" if "Derqui" in f.tags.get("name", "") else Auto("street", f.tags.get("name") or f.osm_id)))
                d += spacing
    return pts


def street_lamps(features, avoid, half: float, spacing: float = 32.0) -> list:
    """Faroles en el borde de vereda: en avenidas, alternando lados; en calles de barrio, postes con cables de un solo lado."""
    pav = prep(avoid)
    area = prep(area_of(half))
    pts = []
    for f in features:
        hw = f.tags.get("highway")
        if hw not in ("residential", "secondary", "tertiary", "primary") or is_skipped(f.tags):
            continue
        if not isinstance(f.geom, LineString) or f.tags.get("junction") == "roundabout":
            continue
        off = (road_width(f.tags) or 7.0) / 2 + 0.5
        name = f.tags.get("name") or f.osm_id
        barrio = hw == "residential"
        one = off if zlib.crc32(name.encode()) % 2 else -off
        for k, side in enumerate((one,) if barrio else (off, -off)):
            try:
                line = f.geom.offset_curve(side)
            except Exception:
                continue
            if line.is_empty or line.geom_type != "LineString":
                continue
            d = spacing * (0.25 + 0.5 * k)
            while d < line.length:
                q = line.interpolate(d)
                if area.contains(q) and not pav.contains(q):
                    pts.append((q.x, q.y, Auto("lamp", name if barrio else "")))
                    d += spacing if not barrio else 29.0
                else:
                    d += spacing if not barrio else 3.0
    return pts


def parked_cars(features, avoid, half: float, seed: int, spacing: float = 26.0) -> list:
    """Autos estacionados contra el cordón derecho de las calles de barrio, mirando en el sentido de circulación."""
    rng = random.Random(seed)
    pav = prep(avoid)
    inner = prep(area_of(half).buffer(-3, join_style="mitre"))
    out = []
    for f in features:
        if f.tags.get("highway") != "residential" or is_skipped(f.tags) or not isinstance(f.geom, LineString):
            continue
        w = road_width(f.tags) or 7.0
        if w < 6.5 or f.tags.get("junction") == "roundabout":
            continue
        d = rng.uniform(4.0, spacing)
        while d < f.geom.length - 4.0:
            p, q = f.geom.interpolate(d - 0.5), f.geom.interpolate(d + 0.5)
            ux, uz = q.x - p.x, q.y - p.y
            n = math.hypot(ux, uz) or 1.0
            ux, uz = ux / n, uz / n
            # en doble mano se estaciona de los dos lados, cada uno en su sentido
            s = -1.0 if f.tags.get("oneway") != "yes" and rng.random() < 0.5 else 1.0
            ux, uz = ux * s, uz * s
            off = w / 2 - 1.15
            c = Point((p.x + q.x) / 2 - uz * off, (p.y + q.y) / 2 + ux * off)
            body = LineString([(c.x - ux * 2.0, c.y - uz * 2.0), (c.x + ux * 2.0, c.y + uz * 2.0)]).buffer(0.9, cap_style=2)
            if inner.contains(c) and not pav.intersects(body):
                out.append({"type": "parked_car", "pos": [round(c.x, 2), round(c.y, 2)], "yaw": round(math.atan2(uz, ux), 4),
                            "color": rng.choice(["blanco", "gris", "rojo", "azul", "negro"])})
            d += spacing * rng.uniform(0.6, 1.6)
    return out
