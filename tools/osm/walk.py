"""Red por donde caminan los peatones: veredas (una línea por cuadra), cruces en las esquinas y pisos del predio.

Sale en zone.json como {"p": [x, z, ...], "e": [i, j, ...], "cross": [i, j, ...]}; "cross" son los tramos sobre calzada.
"""
from __future__ import annotations

import math

from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point, box
from shapely.ops import linemerge, unary_union
from shapely.prepared import prep

from zone import area_of

FROM_CURB = 1.7      # a mitad de vereda: entre los postes del cordón y las casas
STEP = 7.0
GRID = 4.0


def oriented_boxes(boxes) -> list:
    return [translate(rotate(box(-b[3] / 2, -b[5] / 2, b[3] / 2, b[5] / 2), -b[6], origin=(0, 0), use_radians=True), b[0], b[2])
            for b in boxes]


def build(road, sidewalk, floor, solid, junctions, half: float) -> dict:
    """solid: todo lo que tapa el paso (edificios, muros, troncos)."""
    zone = area_of(half).buffer(-2, join_style="mitre")
    line = road.buffer(FROM_CURB).boundary.intersection(sidewalk.buffer(-0.3)).intersection(zone).difference(solid.buffer(0.35))
    merged = linemerge(line) if line.geom_type == "MultiLineString" else line
    pts: list = []
    edges: set = set()
    cross: set = set()
    strands: list = []
    for ls in getattr(merged, "geoms", [merged]):
        if ls.geom_type != "LineString" or ls.length < 6.0:
            continue
        n = max(1, round(ls.length / STEP))
        ids = []
        for k in range(n + 1):
            if ls.is_ring and k == n:
                ids.append(ids[0])
                break
            q = ls.interpolate(k / n, normalized=True)
            ids.append(len(pts))
            pts.append((q.x, q.y))
        edges.update((a, b) for a, b in zip(ids, ids[1:]) if a != b)
        strands.append(sorted(set(ids)))
    block = prep(solid.buffer(0.3))
    # cruces: en cada esquina se une la punta más cercana de cada vereda con la siguiente en ángulo
    proad = prep(road)
    for jx, jz in junctions:
        near = []
        for s in strands:
            i = min(s, key=lambda k: math.hypot(pts[k][0] - jx, pts[k][1] - jz))
            if math.hypot(pts[i][0] - jx, pts[i][1] - jz) < 17.0:
                near.append(i)
        near.sort(key=lambda k: math.atan2(pts[k][1] - jz, pts[k][0] - jx))
        for a, b in zip(near, near[1:] + near[:1]):
            if a == b or (min(a, b), max(a, b)) in cross:
                continue
            seg = LineString([pts[a], pts[b]])
            if seg.length < 24.0 and not block.intersects(seg):
                (cross if proad.intersects(seg) else edges).add((min(a, b), max(a, b)))
    # predio: grilla sobre los pisos caminables
    n_street = len(pts)
    inner = floor.buffer(-0.35).difference(solid.buffer(0.4))
    if not inner.is_empty:
        pin = prep(inner)
        ids = {}
        x0, z0, x1, z1 = inner.bounds
        for i in range(int((x1 - x0) / GRID) + 1):
            for j in range(int((z1 - z0) / GRID) + 1):
                q = (x0 + i * GRID, z0 + j * GRID)
                if pin.contains(Point(q)):
                    ids[(i, j)] = len(pts)
                    pts.append(q)
        for (i, j), a in ids.items():
            for di, dj in ((1, 0), (0, 1), (1, 1), (1, -1)):
                b = ids.get((i + di, j + dj))
                if b is not None and pin.contains(LineString([pts[a], pts[b]])):
                    edges.add((a, b))
        for a in range(n_street, len(pts)):
            for b in range(n_street):
                if math.dist(pts[a], pts[b]) < 7.0:
                    seg = LineString([pts[a], pts[b]])
                    if not block.intersects(seg) and not proad.intersects(seg):
                        edges.add((b, a))
    return _pack(pts, edges, cross)


def _pack(pts, edges, cross) -> dict:
    """Se queda con las partes conectadas de más de 8 puntos y renumera."""
    nb: dict = {}
    for a, b in edges | cross:
        nb.setdefault(a, set()).add(b)
        nb.setdefault(b, set()).add(a)
    seen, keep = set(), []
    for s in nb:
        if s in seen:
            continue
        comp, todo = {s}, [s]
        while todo:
            for v in nb[todo.pop()]:
                if v not in comp:
                    comp.add(v)
                    todo.append(v)
        seen |= comp
        if len(comp) > 8:
            keep += sorted(comp)
    idx = {k: i for i, k in enumerate(keep)}
    flat = lambda es: [idx[v] for e in sorted(es) if e[0] in idx for v in e]
    return {"p": [round(c, 2) for k in keep for c in pts[k]], "e": flat(edges - cross), "cross": flat(cross)}
