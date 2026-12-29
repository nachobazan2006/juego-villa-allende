"""Edificios: huellas OSM, altura (etiquetas o por tipo), relleno de manzanas vacías y árboles."""
from __future__ import annotations

import hashlib
import math
import random
import re

from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep

from osm import polygons_of


def stable_rand(key: str) -> float:
    """0..1 determinístico a partir de un texto (mismo id => misma altura siempre)."""
    h = hashlib.sha1(key.encode()).digest()
    return int.from_bytes(h[:4], "little") / 2**32


def parse_meters(v: str | None) -> float | None:
    if not v:
        return None
    m = re.match(r"\s*([0-9]+(?:[.,][0-9]+)?)", v)
    return float(m.group(1).replace(",", ".")) if m else None


def building_height(osm_id: str, tags: dict, types: dict) -> tuple[float, str]:
    """Devuelve (altura, origen) donde origen es 'height', 'levels' o 'default'."""
    h = parse_meters(tags.get("height"))
    if h and h > 0:
        return h, "height"
    lv = parse_meters(tags.get("building:levels"))
    if lv and lv > 0:
        return lv * types["levels_m"] + types["roof_extra_m"], "levels"
    kind = tags.get("building", "yes")
    lo, hi = types.get(kind, types["default"])
    return round(lo + (hi - lo) * stable_rand(osm_id), 2), "default"


def osm_buildings(features, types: dict) -> list[dict]:
    out = []
    for f in features:
        if "building" not in f.tags:
            continue
        for i, p in enumerate(polygons_of(f.geom)):
            if p.area < 4:
                continue
            bid = f.osm_id if i == 0 else f"{f.osm_id}#{i}"
            h, src = building_height(f.osm_id, f.tags, types)
            out.append({"id": bid, "kind": f.tags.get("building", "yes"), "h": h, "h_src": src,
                        "invented": False, "poly": Polygon(p.exterior)})
    return out


HOUSE_TYPES = [("casa_teja", 0.45), ("casa_plana", 0.4), ("dos_plantas", 0.15)]


def _pick(rng: random.Random, table):
    r = rng.random()
    acc = 0.0
    for name, w in table:
        acc += w
        if r <= acc:
            return name
    return table[-1][0]


def fill_blocks(zone_box: Polygon, blocked, buildings: list[dict], types: dict, seed: int,
                fences: list | None = None) -> list[dict]:
    """Casas genéricas por lotes frente a la calle, con retiro y tapia o reja. Marcadas invented=True.

    Recorre el borde de cada manzana libre y arma lotes de 9-13 m de frente. Los lotes que no entran se descartan.
    """
    rng = random.Random(seed)
    occupied = unary_union([b["poly"].buffer(2.5) for b in buildings]) if buildings else Polygon()
    free = zone_box.difference(blocked).difference(occupied)
    out: list[dict] = []
    placed: list[Polygon] = []
    for block in polygons_of(free):
        if block.area < 120:
            continue
        inner = block.buffer(-0.4)
        if inner.is_empty:
            continue
        pinner = prep(inner)
        ring = block.exterior.simplify(1.0)
        cs = list(ring.coords)
        local: list[Polygon] = []
        for k in range(len(cs) - 1):
            a, b = cs[k], cs[k + 1]
            L = math.dist(a, b)
            if L < 10.0:
                continue
            d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            n = (-d[1], d[0])
            mid = ((a[0] + b[0]) / 2 + n[0], (a[1] + b[1]) / 2 + n[1])
            if not block.contains(Point(mid)):
                n = (-n[0], -n[1])
            ang = math.degrees(math.atan2(d[1], d[0]))
            pos = 1.5
            while pos + 9.0 <= L - 1.5:
                front = rng.uniform(9.0, 13.0)
                if pos + front > L - 1.5:
                    break
                gap = rng.uniform(1.2, 3.0)
                setback = rng.choice([0.0, 2.5, 4.0, 4.0, 6.0])
                depth = rng.uniform(9.0, 14.0)
                w = front - gap
                ox = a[0] + d[0] * (pos + gap / 2) + n[0] * setback
                oz = a[1] + d[1] * (pos + gap / 2) + n[1] * setback
                foot = Polygon([(ox, oz), (ox + d[0] * w, oz + d[1] * w),
                                (ox + d[0] * w + n[0] * depth, oz + d[1] * w + n[1] * depth),
                                (ox + n[0] * depth, oz + n[1] * depth)])
                if pinner.contains(foot) and not any(foot.intersects(q) for q in local):
                    kind = _pick(rng, HOUSE_TYPES)
                    h = {"casa_teja": rng.uniform(3.0, 3.6), "casa_plana": rng.uniform(3.0, 3.6),
                         "dos_plantas": rng.uniform(6.0, 6.8)}[kind]
                    out.append({"id": f"inv/{len(out)}", "kind": kind, "h": round(h, 2), "h_src": "invented",
                                "invented": True, "poly": foot, "front": [round(-n[0], 4), round(-n[1], 4)],
                                "tank": kind != "casa_teja" and rng.random() < 0.85})
                    local.append(foot.buffer(1.0))
                    if fences is not None and setback >= 2.5:
                        f0 = (a[0] + d[0] * pos + n[0] * 0.3, a[1] + d[1] * pos + n[1] * 0.3)
                        f1 = (f0[0] + d[0] * front, f0[1] + d[1] * front)
                        if pinner.contains(Point(f0)) and pinner.contains(Point(f1)):
                            fences.append([round(f0[0], 2), round(f0[1], 2), round(f1[0], 2), round(f1[1], 2),
                                           round(rng.uniform(1.2, 1.9), 2), rng.choice(["tapia", "reja", "reja"])])
                pos += front
        placed.extend(local)
    return out


def shops_from_pois(features, roads_geom, buildings: list[dict], blocked) -> list[dict]:
    """Locales para cada comercio con nombre de OSM (nodos amenity/shop) que no esté dentro de un edificio.

    Se arma un local de 9 x 12 m mirando a la calle más cercana. La estación de servicio usa un tinglado grande.
    """
    out = []
    taken = [b["poly"] for b in buildings]
    for f in features:
        if not f.osm_id.startswith("node/"):
            continue
        t = f.tags
        cat = t.get("shop") or t.get("amenity")
        name = t.get("name")
        if not cat or not name or cat in ("bench", "waste_basket", "parking", "bicycle_parking", "telephone"):
            continue
        p = f.geom
        host = next((b for b in buildings if b["poly"].contains(p)), None)
        if host is not None:
            host["name"] = name
            continue
        # calle más cercana: dirección y lado
        nearest = roads_geom.boundary.interpolate(roads_geom.boundary.project(p))
        nx, nz = p.x - nearest.x, p.y - nearest.y
        L = math.hypot(nx, nz) or 1.0
        nx, nz = nx / L, nz / L
        fuel = cat == "fuel"
        w, dpt = (26.0, 22.0) if fuel else (9.0, 12.0)
        dx, dz = -nz, nx
        for shift in (0.0, 10.0, -10.0, 20.0, -20.0):
            cx = nearest.x + nx * (3.2 + dpt / 2) + dx * shift
            cz = nearest.y + nz * (3.2 + dpt / 2) + dz * shift
            hw, hd = w / 2, dpt / 2
            foot = Polygon([(cx - dx * hw - nx * hd, cz - dz * hw - nz * hd), (cx + dx * hw - nx * hd, cz + dz * hw - nz * hd),
                            (cx + dx * hw + nx * hd, cz + dz * hw + nz * hd), (cx - dx * hw + nx * hd, cz - dz * hw + nz * hd)])
            if not any(foot.intersects(q) for q in taken) and not foot.intersects(blocked):
                kind = "fuel" if fuel else "shop"
                out.append({"id": f.osm_id, "kind": kind, "h": 5.5 if fuel else 4.2, "h_src": "poi", "invented": False,
                            "poly": foot, "front": [round(-nx, 4), round(-nz, 4)], "name": name, "tank": False})
                taken.append(foot.buffer(0.5))
                break
    return out


def scatter_trees(osm_tree_points: list, areas: list, avoid, seed: int, spacing: float,
                  tall_ratio: float = 0.0) -> list:
    """Árboles OSM + árboles dispersos (determinísticos) dentro de 'areas', lejos de 'avoid'."""
    rng = random.Random(seed + 7)
    pavoid = prep(avoid) if not avoid.is_empty else None
    pts = [(p.x, p.y, "round") for p in osm_tree_points]
    for area in areas:
        if area.is_empty:
            continue
        parea = prep(area)
        minx, minz, maxx, maxz = area.bounds
        x = minx
        while x < maxx:
            z = minz
            while z < maxz:
                p = Point(x + rng.uniform(0, spacing), z + rng.uniform(0, spacing))
                if parea.contains(p) and (pavoid is None or not pavoid.contains(p)):
                    pts.append((p.x, p.y, "tall" if rng.random() < tall_ratio else "round"))
                z += spacing
            x += spacing
    return pts
