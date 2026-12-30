"""Fachadas de comercios cargadas a mano (data/corrections/<zona>/comercios.json) -> edificios 'fachada' + props.

Cada edificio va sobre la línea de edificación (linea_m al oeste del eje del predio), entre s0 (sur) y s1 (norte),
con 'fondo' metros hacia adentro de la manzana. Un edificio con "desde"/"hasta" ([s, t] del predio) tiene un frente libre
(p. ej. sobre una calle transversal) y crece hacia el punto "adentro". Si se pasa 'paved' (calzadas + veredas del mapa),
el frente retrocede hasta dejar la vereda entera y los extremos se recortan para no pisar calles transversales. Los locales se reparten a lo largo del frente en el orden del archivo
(sur -> norte); sus anchos se escalan para llenar exactamente el frente medido. Un local 'patio' deja el frente abierto
(el edificio retrocede 'patio.fondo') y se amuebla con mesas, árboles, kiosco o palmera según los datos.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.prepared import prep

import landmarks as lmk
from osm import polygons_of


def load(path: Path) -> dict | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _r(v: float) -> float:
    return round(v, 2)


def resolve(spec: dict, features, paved=None) -> dict:
    """-> {'buildings': [dict], 'props': [dict], 'trees': [(x, z, tipo)], 'zone': Polygon, 'replaces': set(ids)}"""
    by_id = {f.osm_id: f for f in features}
    fr = lmk.Frame(polygons_of(by_id[spec["frame_area"]].geom)[0])
    half_w = fr.width / 2
    line_m = float(spec.get("linea_m", 51.0))
    blds, props, trees, polys, log = [], [], [], [], []
    pending = []
    lots: list[set] = []
    pv = prep(paved.buffer(0.15)) if paved is not None and not paved.is_empty else None

    def at(s: float, back: float) -> tuple[float, float]:
        x, z = fr.at(s, -line_m / half_w)
        return (x - fr.perp[0] * back, z - fr.perp[1] * back)

    for b in spec["edificios"]:
        fondo = float(b.get("fondo", 14.0))
        if "desde" in b:
            a = fr.at(*b["desde"])
            bb = fr.at(*b["hasta"])
            ux, uz = (bb[0] - a[0]) / math.dist(a, bb), (bb[1] - a[1]) / math.dist(a, bb)
            west = (-uz, ux)
            ins = fr.at(*b["adentro"])
            if (ins[0] - a[0]) * west[0] + (ins[1] - a[1]) * west[1] < 0:
                west = (uz, -ux)
        else:
            a, bb = at(float(b["s0"]), 0.0), at(float(b["s1"]), 0.0)
            west = (-fr.perp[0], -fr.perp[1])       # hacia adentro de la manzana
        if pv is not None:
            a0, b0 = a, bb
            a, bb = _clear(a, bb, west, fondo, pv)
            # si todavía pisa la calle, se achica el fondo; si ni así entra, el lote no existe en este lugar
            while fondo > 4.0 and pv.intersects(_rect(a, bb, west, 0.0, fondo)):
                fondo -= 0.5
                a, bb = _clear(a0, b0, west, fondo, pv)
            if math.dist(a, bb) < 2.5 or pv.intersects(_rect(a, bb, west, 0.0, fondo)):
                pending.append((b, a0, b0, west))
                continue
            if fondo < float(b.get("fondo", 14.0)):
                log.append(f"fachada/{b['id']}: fondo {b.get('fondo', 14.0)} -> {fondo:g} m para no pisar la calle")
        _facade(b, a, bb, west, fondo, blds, props, trees, polys)
        lots += [set(b.get("lotes", []))] * (len(polys) - len(lots))
    # los que no entran se ubican al final, en el hueco libre más cercano entre los demás
    for b, a0, b0, west in pending:
        # los cuerpos de un mismo lote son un solo edificio: entre ellos sí se pueden tocar
        others = [p for p, l in zip(polys, lots) if not l & set(b.get("lotes", [])) or not b["id"].startswith("estacion")]
        full, spot = float(b.get("fondo", 14.0)), None
        for fondo, k in ((full, 1.0), (8.0, 1.0), (8.0, 0.75), (5.0, 0.75)):
            m = (1.0 - k) / 2
            a1 = (a0[0] + (b0[0] - a0[0]) * m, a0[1] + (b0[1] - a0[1]) * m)
            b1 = (b0[0] - (b0[0] - a0[0]) * m, b0[1] - (b0[1] - a0[1]) * m)
            spot = _relocate(a1, b1, west, min(fondo, full), pv, others)
            if spot is not None:
                fondo = min(fondo, full)
                break
        if spot is None:
            log.append(f"fachada/{b['id']}: sacada, no entra sin pisar la calle")
            continue
        a, bb, d = spot
        log.append(f"fachada/{b['id']}: corrida {d:.0f} m (fondo {fondo:g} m) para no pisar la calle")
        _facade(b, a, bb, west, fondo, blds, props, trees, polys)
    zone = unary_union(polys)
    return {"buildings": blds, "props": props, "trees": trees, "zone": zone, "log": log, "replaces": set(spec.get("reemplaza_osm", []))}


def insertar(spec: dict, features, paved, blds: list, trees: list, fences: list, ground: dict, kinds, log: list, viejos: list) -> tuple:
    """Suma un tramo relevado al final de la generación: saca sólo lo que ocupa su lugar y deja igual todo lo demás.

    Además de "edificios": "despejar" y "suelo" son rectángulos [s0, s1, t0, t1] del predio, "arboles" y "mesas" puntos [s, t].
    """
    park = next(f.geom for f in features if f.osm_id == spec["frame_area"])
    fr = lmk.Frame(polygons_of(park)[0])
    half_w = fr.width / 2
    quad = lambda s0, s1, t0, t1: Polygon([fr.at(s0, t0), fr.at(s1, t0), fr.at(s1, t1), fr.at(s0, t1)])
    r = resolve(spec, features, paved)
    log += r["log"]
    # "frentes": aspecto nuevo de comercios ya ubicados en comercios.json (misma huella); "ajustes": claves sueltas de otro edificio
    for b in blds:
        nuevo = spec.get("frentes", {}).get(b["id"].removeprefix("fachada/")) if b["kind"] == "fachada" else None
        if nuevo:
            fa = {k: b["facade"][k] for k in ("a", "b", "n", "fondo")}
            fa.update({k: v for k, v in nuevo.items() if k not in ("h", "fotos")})
            fa["locales"] = [{"u0": u["u0"], "u1": u["u1"], "retiro": u["retiro"], "frente": "pared", "pared": nuevo["pared"]}
                             for u in b["facade"]["locales"]]
            b["facade"], b["h"] = fa, float(nuevo["h"])
        b.update(spec.get("ajustes", {}).get(b["id"], {}))
    area = unary_union([r["zone"]] + [quad(*q) for q in spec.get("despejar", [])])
    gone = prep(area)
    out = [b for b in blds if b["id"] not in r["replaces"] and not (b.get("invented") and gone.intersects(b["poly"]))]
    solid = prep(unary_union([b["poly"].buffer(0.5) for b in r["buildings"]]))
    keep = [t for t in trees if t[2] == "lamp" and not solid.contains(Point(t[0], t[1])) or not gone.contains(Point(t[0], t[1]))]
    street = prep(paved)
    for s, t, k in spec.get("arboles", []):
        if street.contains(Point(fr.at(s, t))):
            log.append(f"árbol en s={s} t={t}: cae sobre la calle o la vereda, no se pone")
        else:
            keep.append((*fr.at(s, t), k))
    keep += r["trees"]
    fences = [f for f in fences if not gone.intersects(LineString([f[:2], f[2:4]]))]
    for k, *q in spec.get("suelo", []):
        p = quad(*q).difference(unary_union([paved] + [ground[g] for g in kinds if g != k]))
        ground[k] = ground[k].union(p)
    yaw = math.atan2(fr.ax[1], fr.ax[0])
    props = r["props"] + [{"type": "cafe_table", "pos": [_r(v) for v in fr.at(s, t)], "yaw": round(yaw, 4)} for s, t in spec.get("mesas", [])]
    props += [{"type": "bench", "pos": [_r(v) for v in fr.at(s, t)], "yaw": round(yaw + math.radians(g), 4)} for s, t, g in spec.get("bancos", [])]
    viejos[:] = [p for p in viejos if "pos" not in p or not gone.contains(Point(p["pos"]))]
    return out + r["buildings"], keep, fences, props


def _rect(a, bb, west, d0: float, d1: float) -> Polygon:
    return Polygon([(a[0] + west[0] * d0, a[1] + west[1] * d0), (bb[0] + west[0] * d0, bb[1] + west[1] * d0),
                    (bb[0] + west[0] * d1, bb[1] + west[1] * d1), (a[0] + west[0] * d1, a[1] + west[1] * d1)])


def _relocate(a, bb, west, fondo: float, pv, polys: list):
    """Lugar libre más cercano (hasta 20 m) para un frente que no entra donde figura en el relevamiento."""
    ln = math.dist(a, bb)
    u = ((bb[0] - a[0]) / ln, (bb[1] - a[1]) / ln)
    cand = [(math.hypot(i, j), i, j) for i in range(-20, 21) for j in range(-4, 17)]
    for d, i, j in sorted(cand):
        dx, dz = u[0] * i + west[0] * j, u[1] * i + west[1] * j
        a2, b2 = (a[0] + dx, a[1] + dz), (bb[0] + dx, bb[1] + dz)
        r = _rect(a2, b2, west, 0.0, fondo)
        if d <= 20 and not pv.intersects(r) and not any(q.buffer(-0.05).intersects(r) for q in polys):
            return a2, b2, d
    return None


def _clear(a, bb, west, fondo: float, pv) -> tuple:
    """Corre el frente hacia adentro hasta dejar libre la vereda (medido en el tramo central) y después recorta
    cada extremo que todavía pise una calle transversal o su vereda. Pasos de 0,25 m."""
    ln = math.dist(a, bb)
    u = ((bb[0] - a[0]) / ln, (bb[1] - a[1]) / ln)
    m = min(2.5, ln * 0.25)
    ca, cb = (a[0] + u[0] * m, a[1] + u[1] * m), (bb[0] - u[0] * m, bb[1] - u[1] * m)
    back = 0.0
    while back < 8.0 and pv.intersects(_rect(ca, cb, west, back, back + 0.6)):
        back += 0.25
    a = (a[0] + west[0] * back, a[1] + west[1] * back)
    bb = (bb[0] + west[0] * back, bb[1] + west[1] * back)
    for _ in range(80):
        ln = math.dist(a, bb)
        if ln < 3.0 or not pv.intersects(_rect(a, bb, west, 0.0, fondo)):
            break
        ea = pv.intersects(_rect(a, (a[0] + u[0] * 1.0, a[1] + u[1] * 1.0), west, 0.0, fondo))
        eb = pv.intersects(_rect((bb[0] - u[0] * 1.0, bb[1] - u[1] * 1.0), bb, west, 0.0, fondo))
        if not ea and not eb:
            break
        if ea:
            a = (a[0] + u[0] * 0.25, a[1] + u[1] * 0.25)
        if eb:
            bb = (bb[0] - u[0] * 0.25, bb[1] - u[1] * 0.25)
    return a, bb


def _facade(b: dict, a, bb, west, fondo: float, blds: list, props: list, trees: list, polys: list) -> None:
    length = math.dist(a, bb)
    ux, uz = (bb[0] - a[0]) / length, (bb[1] - a[1]) / length
    out_n = (-west[0], -west[1])            # el frente mira a la calle
    raw = [float(u["w"]) for u in b["locales"]]
    k = length / sum(raw)
    units, pieces = [], []
    u0 = 0.0
    for u, w in zip(b["locales"], raw):
        u1 = u0 + w * k
        back = float(b.get("patio", {}).get("fondo", 6.0)) if u.get("frente") == "patio" else float(u.get("retiro", 0.0))
        q0 = (a[0] + ux * u0, a[1] + uz * u0)
        q1 = (a[0] + ux * u1, a[1] + uz * u1)
        pieces.append(_rect(q0, q1, west, back, fondo))
        e = {k2: v for k2, v in u.items() if k2 not in ("w", "nota", "terraza")}
        e["u0"], e["u1"], e["retiro"] = _r(u0), _r(u1), _r(back)
        units.append(e)
        if u.get("frente") == "patio":
            _patio(b.get("patio", {}), q0, q1, (ux, uz), west, back, props, trees)
        elif back > 0.0 and u.get("terraza"):
            _patio(u["terraza"], q0, q1, (ux, uz), west, back, props, trees)
        u0 = u1
    poly = unary_union(pieces).buffer(0.01).buffer(-0.01)
    poly = max(polygons_of(poly), key=lambda p: p.area)
    poly = Polygon([(round(x, 3), round(z, 3)) for x, z in poly.exterior.coords])
    fa = {k2: v for k2, v in b.items() if k2 not in ("id", "s0", "s1", "desde", "hasta", "adentro", "locales", "fotos",
                                                       "lotes", "dudoso", "nota", "patio")}
    fa.update({"a": [_r(a[0]), _r(a[1])], "b": [_r(bb[0]), _r(bb[1])], "n": [round(out_n[0], 4), round(out_n[1], 4)],
               "fondo": fondo, "locales": units})
    blds.append({"id": "fachada/" + b["id"], "kind": "fachada", "h": float(b["h"]), "h_src": "manual", "invented": False,
                 "poly": poly, "front": [round(out_n[0], 4), round(out_n[1], 4)], "tank": False, "facade": fa})
    polys.append(poly)
    # la franja entre el frente y el fondo también es del comercio (patios incluidos): ahí no se generan casas
    polys.append(_rect(a, bb, west, 0.0, fondo))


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
