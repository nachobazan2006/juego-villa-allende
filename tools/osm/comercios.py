"""Fachadas de comercios cargadas a mano (data/corrections/<zona>/comercios.json) -> edificios 'fachada' + props.

Cada edificio va sobre la línea de edificación (linea_m al oeste del eje del predio), entre s0 (sur) y s1 (norte),
con 'fondo' metros hacia adentro de la manzana. Los locales se reparten a lo largo del frente en el orden del archivo
(sur -> norte); sus anchos se escalan para llenar exactamente el frente medido. Un local 'patio' deja el frente abierto
(el edificio retrocede 'patio.fondo') y se amuebla con mesas, árboles, kiosco o palmera según los datos.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from shapely.geometry import Polygon
from shapely.ops import unary_union

import landmarks as lmk
from osm import polygons_of


def load(path: Path) -> dict | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _r(v: float) -> float:
    return round(v, 2)


def resolve(spec: dict, features) -> dict:
    """-> {'buildings': [dict], 'props': [dict], 'trees': [(x, z, tipo)], 'zone': Polygon, 'replaces': set(ids)}"""
    by_id = {f.osm_id: f for f in features}
    fr = lmk.Frame(polygons_of(by_id[spec["frame_area"]].geom)[0])
    half_w = fr.width / 2
    line_m = float(spec.get("linea_m", 51.0))
    west = (-fr.perp[0], -fr.perp[1])       # hacia adentro de la manzana
    out_n = (fr.perp[0], fr.perp[1])        # el frente mira al este (al Poli)
    blds, props, trees, polys = [], [], [], []

    def at(s: float, back: float) -> tuple[float, float]:
        x, z = fr.at(s, -line_m / half_w)
        return (x + west[0] * back, z + west[1] * back)

    for b in spec["edificios"]:
        s0, s1 = float(b["s0"]), float(b["s1"])
        a = at(s0, 0.0)
        bb = at(s1, 0.0)
        length = math.dist(a, bb)
        ux, uz = (bb[0] - a[0]) / length, (bb[1] - a[1]) / length
        fondo = float(b.get("fondo", 14.0))
        raw = [float(u["w"]) for u in b["locales"]]
        k = length / sum(raw)
        units, pieces = [], []
        u0 = 0.0
        for u, w in zip(b["locales"], raw):
            u1 = u0 + w * k
            back = float(b.get("patio", {}).get("fondo", 6.0)) if u.get("frente") == "patio" else 0.0
            q0 = (a[0] + ux * u0, a[1] + uz * u0)
            q1 = (a[0] + ux * u1, a[1] + uz * u1)
            pieces.append(Polygon([(q0[0] + west[0] * back, q0[1] + west[1] * back), (q1[0] + west[0] * back, q1[1] + west[1] * back),
                                   (q1[0] + west[0] * fondo, q1[1] + west[1] * fondo), (q0[0] + west[0] * fondo, q0[1] + west[1] * fondo)]))
            e = {k2: v for k2, v in u.items() if k2 not in ("w", "nota")}
            e["u0"], e["u1"], e["retiro"] = _r(u0), _r(u1), _r(back)
            units.append(e)
            if back > 0.0:
                _patio(b.get("patio", {}), q0, q1, (ux, uz), west, back, props, trees)
            u0 = u1
        poly = unary_union(pieces).buffer(0.01).buffer(-0.01)
        poly = max(polygons_of(poly), key=lambda p: p.area)
        poly = Polygon([(round(x, 3), round(z, 3)) for x, z in poly.exterior.coords])
        fa = {k2: v for k2, v in b.items() if k2 not in ("id", "s0", "s1", "locales", "fotos", "lotes", "dudoso", "nota", "patio")}
        fa.update({"a": [_r(a[0]), _r(a[1])], "b": [_r(bb[0]), _r(bb[1])], "n": [round(out_n[0], 4), round(out_n[1], 4)],
                   "fondo": fondo, "locales": units})
        blds.append({"id": "fachada/" + b["id"], "kind": "fachada", "h": float(b["h"]), "h_src": "manual", "invented": False,
                     "poly": poly, "front": [round(out_n[0], 4), round(out_n[1], 4)], "tank": False, "facade": fa})
        polys.append(poly)
        # la franja entre la línea y la vereda también es del frente (patios incluidos): ahí no se generan casas
        polys.append(Polygon([a, bb, at(s1, fondo), at(s0, fondo)]))
    zone = unary_union(polys)
    return {"buildings": blds, "props": props, "trees": trees, "zone": zone, "replaces": set(spec.get("reemplaza_osm", []))}


def _patio(p: dict, q0, q1, u, west, depth: float, props: list, trees: list) -> None:
    """Muebles del patio delantero entre q0 y q1 (sobre la línea), 'depth' metros hacia adentro."""
    ln = math.dist(q0, q1)
    # murito con pilares y baranda sobre la línea, con una entrada al medio
    a = (q0[0] + west[0] * 0.2, q0[1] + west[1] * 0.2)
    b = (q1[0] + west[0] * 0.2, q1[1] + west[1] * 0.2)
    props.append({"type": "low_wall", "pos": [_r(a[0]), _r(a[1])], "ring": [[_r(a[0]), _r(a[1])], [_r(b[0]), _r(b[1])]],
                  "h": 0.7, "gap": 2.2, "brick": bool(p.get("canteros")), "rail": not p.get("canteros")})
    yaw = math.atan2(u[1], u[0])
    n = int(p.get("mesas", 0))
    for i in range(n):
        f = (i + 0.5) / n
        row = 0.35 if i % 2 == 0 else 0.68
        x = q0[0] + u[0] * ln * f + west[0] * depth * row
        z = q0[1] + u[1] * ln * f + west[1] * depth * row
        props.append({"type": "cafe_table", "pos": [_r(x), _r(z)], "yaw": round(yaw, 4)})
    na = int(p.get("arboles", 0))
    for i in range(na):
        f = (i + 0.5) / na
        trees.append((q0[0] + u[0] * ln * f + west[0] * depth * 0.5, q0[1] + u[1] * ln * f + west[1] * depth * 0.5, "round"))
    if p.get("kiosco"):
        x = q0[0] + u[0] * ln * 0.78 + west[0] * depth * 0.55
        z = q0[1] + u[1] * ln * 0.78 + west[1] * depth * 0.55
        props.append({"type": "kiosk_hut", "pos": [_r(x), _r(z)], "yaw": round(yaw, 4)})
    if p.get("palmera"):
        trees.append((q1[0] + west[0] * 1.5 - u[0] * 1.5, q1[1] + west[1] * 1.5 - u[1] * 1.5, "palm"))
    if p.get("canteros"):
        for f in (0.25, 0.75):
            cx = q0[0] + u[0] * ln * f + west[0] * depth * 0.85
            cz = q0[1] + u[1] * ln * f + west[1] * depth * 0.85
            ring = []
            for dx, dz in ((-2.0, -0.5), (2.0, -0.5), (2.0, 0.5), (-2.0, 0.5), (-2.0, -0.5)):
                ring.append([_r(cx + u[0] * dx + west[0] * dz), _r(cz + u[1] * dx + west[1] * dz)])
            props.append({"type": "low_wall", "pos": ring[0], "ring": ring, "h": 0.6, "gap": 0.0, "brick": True})
            props.append({"type": "planting", "pos": [_r(cx), _r(cz)], "yaw": round(yaw, 4), "len": 3.6, "wid": 0.8, "count": 5})
