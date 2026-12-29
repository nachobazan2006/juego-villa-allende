"""Partición en celdas y triangulación. Coordenadas de salida: locales al centro de la celda."""
from __future__ import annotations

import shapely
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


def triangulate(geom, cx: float, cz: float) -> list[float]:
    """Lista plana [x,z, x,z, x,z, ...] de triángulos (cada 6 números = 1 triángulo)."""
    out: list[float] = []
    for p in polygons_of(geom):
        if p.area < 0.05:
            continue
        p = p.simplify(0.05)
        if p.is_empty or not p.is_valid:
            p = p.buffer(0)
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


def _in(cb, x: float, z: float, half: float | None = None) -> bool:
    """Intervalo semiabierto; el borde exterior de la zona (x o z == half) pertenece a la última celda."""
    b = cb.bounds
    okx = b[0] <= x < b[2] or (half is not None and x == b[2] == half)
    okz = b[1] <= z < b[3] or (half is not None and z == b[3] == half)
    return okx and okz


def build_cell(i: int, j: int, cbox, layers: dict, buildings: list[dict], trees: list,
               props: list | None = None, signs: list | None = None, fences: list | None = None,
               zone_half: float | None = None) -> dict:
    cx, cz = cbox.centroid.x, cbox.centroid.y
    ground = {}
    used = []
    for kind, geom in layers.items():
        g = geom.intersection(cbox)
        used.append(g)
        ground[kind] = triangulate(g, cx, cz)
    base = cbox.difference(unary_union(used))
    ground["base"] = triangulate(base, cx, cz)
    bl = []
    for b in buildings:
        rp = b["poly"].representative_point()
        if _in(cbox, rp.x, rp.y, zone_half):
            e = {"id": b["id"], "kind": b["kind"], "h": b["h"], "invented": b["invented"],
                 "ring": ring_local(b["poly"], cx, cz), "roof": triangulate(b["poly"], cx, cz),
                 "box": obb(b["poly"], cx, cz)}
            for k in ("front", "tank", "name", "fuel"):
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
    return {"cell": [i, j], "center": [round(cx, 2), round(cz, 2)], "ground": ground,
            "buildings": bl, "trees": tl, "props": pl, "signs": sl, "fences": fl}
