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


def fill_blocks(zone_box: Polygon, blocked, buildings: list[dict], types: dict, seed: int) -> list[dict]:
    """Casas genéricas en manzanas vacías. Marcadas invented=True."""
    rng = random.Random(seed)
    occupied = unary_union([b["poly"].buffer(3.0) for b in buildings]) if buildings else Polygon()
    free = zone_box.difference(blocked).difference(occupied)
    out = []
    lo, hi = types["invented"]
    for block in polygons_of(free):
        if block.area < 120:
            continue
        inner = block.buffer(-1.0)
        if inner.is_empty:
            continue
        pinner = prep(inner)
        # Orientación de la manzana: lado largo de su rectángulo mínimo.
        mrr = block.minimum_rotated_rectangle
        cs = list(mrr.exterior.coords)
        e1 = (cs[1][0] - cs[0][0], cs[1][1] - cs[0][1])
        e2 = (cs[2][0] - cs[1][0], cs[2][1] - cs[1][1])
        e = e1 if math.hypot(*e1) >= math.hypot(*e2) else e2
        ang = math.degrees(math.atan2(e[1], e[0]))
        c = block.centroid
        # Se rota la manzana a ejes, se recorre una grilla y se vuelve a rotar cada casa.
        rb = affinity.rotate(block, -ang, origin=c)
        minx, minz, maxx, maxz = rb.bounds
        step_x, step_z = 17.0, 19.0
        x = minx + 2.0
        while x < maxx:
            z = minz + 2.0
            while z < maxz:
                w = 8.0 + rng.random() * 4.0
                d = 9.0 + rng.random() * 4.0
                fx = x + rng.uniform(-1.0, 1.0)
                fz = z + rng.uniform(-1.0, 1.0)
                foot = affinity.rotate(box(fx, fz, fx + w, fz + d), ang, origin=c)
                if pinner.contains(foot):
                    bid = f"inv/{len(out)}"
                    out.append({"id": bid, "kind": "house", "h": round(lo + (hi - lo) * rng.random(), 2),
                                "h_src": "invented", "invented": True, "poly": foot})
                z += step_z
            x += step_x
    return out


def scatter_trees(osm_tree_points: list, areas: list, avoid, seed: int, spacing: float) -> list:
    """Árboles OSM + árboles dispersos (determinísticos) dentro de 'areas', lejos de 'avoid'."""
    rng = random.Random(seed + 7)
    pavoid = prep(avoid) if not avoid.is_empty else None
    pts = [(p.x, p.y) for p in osm_tree_points]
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
                    pts.append((p.x, p.y))
                z += spacing
            x += spacing
    return pts
