"""Partición en celdas y triangulación. Coordenadas de salida: locales al centro de la celda."""
from __future__ import annotations

import base64

import numpy as np
import shapely
import shapely.prepared
from shapely.geometry import box
from shapely.ops import unary_union

from osm import polygons_of


def cell_grid(size_m: float, cell_m: float) -> list[tuple[int, int, object]]:
    n = int(round(size_m / cell_m))
    half = size_m / 2
    cells = []
    for j in range(n):
        for i in range(n):
            x0, z0 = -half + i * cell_m, -half + j * cell_m
            cells.append((i, j, box(x0, z0, x0 + cell_m, z0 + cell_m)))
    return cells


def cell_box(i: int, j: int, size_m: float, cell_m: float):
    x0, z0 = -size_m / 2 + i * cell_m, -size_m / 2 + j * cell_m
    return box(x0, z0, x0 + cell_m, z0 + cell_m)


def _simple(p):
    p = p.simplify(0.05)
    return p.buffer(0) if p.is_empty or not p.is_valid else p


def slits(layers: dict, solid=None) -> dict:
    """Ranuras de hasta 5 cm que quedan entre dos pisos al simplificar cada uno por su lado: {capa que las tapa: forma}.

    Se ven como rayitas de pasto. Las tapa la primera capa de la lista que las toque; contra lo verde no se notan.
    Las veredas van primero: si ganara la calle, árboles y postes del borde quedarían parados sobre asfalto. solid: edificios, ahí no hace falta."""
    hard = {k: v for k, v in layers.items() if k in FILL and not v.is_empty}
    if not hard:
        return {}
    drawn = unary_union([_simple(p) for v in layers.values() for p in polygons_of(v) if p.area >= 0.05])
    gaps = unary_union(list(layers.values())).difference(drawn)
    if solid is not None:
        gaps = gaps.difference(solid)
    near = {k: shapely.prepared.prep(hard[k].buffer(0.01)) for k in FILL if k in hard}
    out: dict = {}
    for p in polygons_of(gaps):
        if p.area < 0.002:
            continue
        touch = [k for k in near if near[k].intersects(p)]
        if any(k.startswith("road_") for k in touch):      # calzada relevada: gana el piso que más la rodea, o una rayita de vereda cruza la calle
            touch.sort(key=lambda k: -p.boundary.intersection(hard[k].buffer(0.01)).length)
        if touch:
            out.setdefault(touch[0], []).append(p)
    return out


FILL = ("sidewalk", "vereda_cemento", "vereda_vieja", "road", "road_vieja", "road_nueva", "road_hormigon", "road_hormigon_viejo", "road_adoquin", "road_banquina", "cuneta", "path", "concrete", "parking", "plaza")


def triangulate(geom, cx: float, cz: float, extra: list | None = None) -> list[float]:
    """Lista plana [x,z, x,z, x,z, ...] de triángulos (cada 6 números = 1 triángulo). extra: ranuras, sin simplificar."""
    out: list[float] = []
    for p in [_simple(q) for q in polygons_of(geom) if q.area >= 0.05] + (extra or []):
        for sub in polygons_of(p):
            tris = shapely.constrained_delaunay_triangles(sub)
            for t in tris.geoms:
                cs = list(t.exterior.coords)[:3]
                for x, z in cs:
                    out.append(round(x - cx, 2))
                    out.append(round(z - cz, 2))
    return out


def ring_local(poly, cx: float, cz: float) -> list[float]:
    cs = list(poly.exterior.coords)[:-1]
    out = []
    for x, z in cs:
        out += [round(x - cx, 2), round(z - cz, 2)]
    return out


def obb(poly, cx: float, cz: float) -> list[float]:
    """Caja orientada [cx, cz, ancho, prof, angulo_rad] para colisión barata."""
    import math
    mrr = poly.minimum_rotated_rectangle
    cs = list(mrr.exterior.coords)
    e1 = (cs[1][0] - cs[0][0], cs[1][1] - cs[0][1])
    e2 = (cs[2][0] - cs[1][0], cs[2][1] - cs[1][1])
    c = mrr.centroid
    return [round(c.x - cx, 2), round(c.y - cz, 2), round(math.hypot(*e1), 2), round(math.hypot(*e2), 2),
            round(math.atan2(e1[1], e1[0]), 4)]


def solids(poly, cx: float, cz: float, full: float = 0.88) -> list[list[float]]:
    """Edificios en L, U o irregulares: varias cajas que siguen la huella, en vez de una que tape patios y calles.

    Corta la huella en franjas según el eje de su rectángulo mínimo. Lista vacía = alcanza con la caja única.
    """
    import math
    from shapely.affinity import rotate, translate
    box0 = obb(poly, 0.0, 0.0)
    if poly.area > full * box0[2] * box0[3]:
        return []
    ang = box0[4]
    q = rotate(translate(poly, -box0[0], -box0[1]), -ang, origin=(0, 0), use_radians=True)
    ys = [q.bounds[1]]
    for y in sorted({round(p[1], 2) for g in polygons_of(q) for p in g.exterior.coords}) + [q.bounds[3]]:
        n = max(1, math.ceil((y - ys[-1]) / 4.0)) if y - ys[-1] >= 0.6 else 0
        ys += [ys[-1] + (y - ys[-1]) * k / n for k in range(1, n + 1)]
    out = []
    for y0, y1 in zip(ys, ys[1:]):
        for part in polygons_of(q.intersection(box(q.bounds[0], y0, q.bounds[2], y1))):
            if part.area < 0.3:
                continue
            x0, _, x1, _ = part.bounds
            w = part.area / (y1 - y0)            # ancho medio: en bordes oblicuos no se pasa de la pared
            mx, my = part.centroid.x if w < 0.9 * (x1 - x0) else (x0 + x1) / 2, (y0 + y1) / 2
            c = math.cos(ang), math.sin(ang)
            out.append([round(box0[0] + mx * c[0] - my * c[1] - cx, 2), round(box0[1] + mx * c[1] + my * c[0] - cz, 2),
                        round(w, 2), round(y1 - y0, 2)])
    return out


def _in(cb, x: float, z: float, half: float | None = None) -> bool:
    """Intervalo semiabierto; el borde exterior de la zona (x o z == half) pertenece a la última celda."""
    b = cb.bounds
    okx = b[0] <= x < b[2] or (half is not None and x == b[2] == half)
    okz = b[1] <= z < b[3] or (half is not None and z == b[3] == half)
    return okx and okz


def build_cell(i: int, j: int, cbox, layers: dict, buildings: list[dict], trees: list,
               props: list | None = None, signs: list | None = None, fences: list | None = None,
               zone_half: float | None = None, maq: dict | None = None, hole=None, relief: list | None = None) -> dict:
    cx, cz = cbox.centroid.x, cbox.centroid.y
    ground, parts = {}, {}
    used = []
    for kind, geom in layers.items():
        g = geom.intersection(cbox)
        used.append(g)
        parts[kind] = g
    fill = slits(parts, unary_union([b["poly"] for b in buildings if b["kind"] != "roof" and b["poly"].intersects(cbox)]))
    for kind, g in parts.items():
        ground[kind] = triangulate(g, cx, cz, fill.get(kind))
    base = cbox.difference(unary_union(used))
    if hole is not None:
        base = base.difference(hole)
    ground["base"] = triangulate(base, cx, cz)
    bl = []
    for b in buildings:
        rp = b["poly"].representative_point()
        if _in(cbox, rp.x, rp.y, zone_half):
            e = {"id": b["id"], "kind": b["kind"], "h": b["h"], "invented": b["invented"],
                 "ring": ring_local(b["poly"], cx, cz), "roof": triangulate(b["poly"], cx, cz),
                 "box": obb(b["poly"], cx, cz)}
            sol = solids(b["poly"], cx, cz, b.get("caja_unica", 0.88))
            if sol:
                e["solids"] = sol
            for k in ("front", "tank", "name", "fuel", "sin_cartel", "cochera", "alero"):
                if b.get(k) not in (None, False):
                    e[k] = b[k]
            if "facade" in b:
                fa = dict(b["facade"])
                for key in ("a", "b"):
                    fa[key] = [round(fa[key][0] - cx, 2), round(fa[key][1] - cz, 2)]
                e["facade"] = fa
            bl.append(e)
    tl = {}
    for x, z, ty in trees:
        if _in(cbox, x, z):
            tl.setdefault(ty, []).extend([round(x - cx, 2), round(z - cz, 2)])
    pl = []
    for p in props or []:
        ref = p["pos"] if "pos" in p else p["a"]
        if _in(cbox, ref[0], ref[1]):
            q = dict(p)
            for key in ("pos", "a", "b"):
                if key in q:
                    q[key] = [round(q[key][0] - cx, 2), round(q[key][1] - cz, 2)]
            if "ring" in q:
                q["ring"] = [[round(v[0] - cx, 2), round(v[1] - cz, 2)] for v in q["ring"]]
            pl.append(q)
    sl = []
    for sg in signs or []:
        if _in(cbox, sg["pos"][0], sg["pos"][1]):
            sl.append({"pos": [round(sg["pos"][0] - cx, 2), round(sg["pos"][1] - cz, 2)], "blades": sg["blades"]})
    fl = []
    for f in fences or []:
        if _in(cbox, (f[0] + f[2]) / 2, (f[1] + f[3]) / 2):
            fl.append([round(f[0] - cx, 2), round(f[1] - cz, 2), round(f[2] - cx, 2), round(f[3] - cz, 2), f[4], f[5]])
    out = {"cell": [i, j], "center": [round(cx, 2), round(cz, 2)], "ground": ground,
           "buildings": bl, "trees": tl, "props": pl, "signs": sl, "fences": fl}
    rl = [dict(r, t=[round(v - o, 2) for p in r["t"] for v, o in zip(p, (cx, 0.0, cz))]) for r in relief or []]
    if rl:
        out["relieve"] = rl
    if maq:
        out["maqueta"] = maqueta_cell(cbox, cx, cz, maq, zone_half)
    return out


def _b64(a) -> str:
    return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode("ascii")


def maqueta_cell(cbox, cx: float, cz: float, maq: dict, zone_half: float | None) -> dict:
    """Piezas de la maqueta de esta celda. Volumen: triángulos en binario (base64) para leer rápido en Godot:
    p = float32 xyz x3 por triángulo (local a la celda), n = int8 normal x127, c = uint8 rgb, l = uint8 índice en 'capas'."""
    flats = []
    for geom, y, lay, col in maq["flat"]:
        g = geom.intersection(cbox)
        if g.is_empty:
            continue
        t = triangulate(g, cx, cz)
        if t:
            flats.append({"y": y, "capa": lay, "c": col, "t": t})
    names: list[str] = []
    P, N, C, L = [], [], [], []
    for tri, nrm, col, lay in maq["tris"]:
        c = tri.mean(axis=0)
        if not _in(cbox, float(c[0]), float(c[2]), zone_half):
            continue
        if lay not in names:
            names.append(lay)
        P.append(tri - np.array([cx, 0.0, cz]))
        N.append(np.clip(np.round(nrm * 127), -127, 127))
        C.append([int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16)])
        L.append(names.index(lay))
    bx = []
    for b in maq["boxes"]:
        if _in(cbox, b[0], b[2], zone_half):
            bx.append([round(b[0] - cx, 2), b[1], round(b[2] - cz, 2), b[3], b[4], b[5], b[6]])
    out = {"suelo": flats, "cajas": bx, "capas": names, "n_tris": len(P)}
    if P:
        out.update({"p": _b64(np.array(P, dtype=np.float32)), "n": _b64(np.array(N, dtype=np.int8)),
                    "c": _b64(np.array(C, dtype=np.uint8)), "l": _b64(np.array(L, dtype=np.uint8))})
    return out
