"""Última pasada del mapa: nada sólido puede quedar sobre calzada, veredas ni senderos.

- Árboles y postes: se corren al punto libre más cercano (hasta MAX_SHIFT m); si no hay, se sacan.
- Frentes de comercios: se achica el fondo; si ni así entran, se sacan.
- Lugares puestos a mano ("place"): se corren al hueco libre más cercano.
- Edificios de OSM que rozan la calzada: se recorta la huella.
Todo lo que cambia se devuelve como texto para el reporte.
"""
from __future__ import annotations

import math

from shapely.affinity import translate
from shapely.geometry import LineString, Point
from shapely.ops import nearest_points, unary_union
from shapely.prepared import prep

from zone import area_of

MAX_SHIFT = 6.0
TRUNK = 0.45          # separación entre el eje del tronco y el borde de un sendero
ON_SIDEWALK = {"street", "lamp", "palm"}   # van sobre la vereda, contra el cordón


def _spiral(step: float, reach: float):
    yield 0.0, 0.0
    r = step
    while r <= reach:
        n = max(8, int(2 * math.pi * r / step))
        for k in range(n):
            a = 2 * math.pi * k / n
            yield r * math.cos(a), r * math.sin(a)
        r += step


def trees(items: list, road, sidewalk, walks, solid, log: list) -> list:
    """road/sidewalk/walks: superficies; solid: huellas de edificios."""
    on_walk = prep(unary_union([road.buffer(0.35), walks.buffer(TRUNK), solid.buffer(0.3)]))
    on_grass = prep(unary_union([road.buffer(TRUNK), sidewalk.buffer(TRUNK), walks.buffer(TRUNK), solid.buffer(0.8)]))
    out, moved, gone = [], 0, 0
    for x, z, ty in items:
        bad = on_walk if ty in ON_SIDEWALK else on_grass
        for dx, dz in _spiral(0.5, 1.5 if ty in ON_SIDEWALK else MAX_SHIFT):
            if not bad.contains(Point(x + dx, z + dz)):
                moved += 1 if (dx or dz) else 0
                out.append((x + dx, z + dz, ty))
                break
        else:
            gone += 1
    log.append(f"árboles y postes: {moved} corridos y {gone} sacados por pisar calles, veredas, senderos o edificios")
    return out


def far_side_trees(items: list, park, road, log: list) -> list:
    """Saca los árboles de la vereda de enfrente del predio (la que queda cruzando la calle que lo bordea)."""
    if park is None or park.is_empty:
        return items
    out = []
    for x, z, ty in items:
        q = Point(x, z)
        if ty != "lamp" and 4.0 < park.distance(q) < 45.0 and road.distance(q) < 2.0:
            across = LineString([q, nearest_points(park, q)[0]])
            hit = across.intersection(road)
            # de su cordón hasta el predio es casi todo calzada: está justo enfrente, no a la vuelta
            if hit.length > 0.6 * across.length:
                continue
        out.append((x, z, ty))
    log.append(f"árboles sacados de las veredas de enfrente del predio: {len(items) - len(out)}")
    return out


def places(blds: list, paved, others, log: list) -> list:
    """Busca un hueco libre para cada lugar aproximado puesto a mano."""
    out = []
    bad = prep(unary_union([paved.buffer(0.3), others.buffer(1.0)]))
    for b in blds:
        for dx, dz in _spiral(1.0, 45.0):
            p = translate(b["poly"], dx, dz)
            if not bad.intersects(p):
                if dx or dz:
                    log.append(f"{b['id']}: corrido {math.hypot(dx, dz):.0f} m para no pisar la calle")
                out.append(dict(b, poly=p))
                break
        else:
            log.append(f"{b['id']}: sacado, no hay lugar libre cerca")
    return out


def trim(blds: list, paved, log: list) -> list:
    """Recorta las huellas de OSM que rozan calzada, vereda o senderos (no techos ni fachadas, que se dibujan aparte)."""
    out = []
    rb = paved.buffer(0.1)
    for b in blds:
        if b["kind"] not in ("fachada", "roof") and b["poly"].intersects(rb):
            p = b["poly"].difference(rb)
            if p.geom_type == "MultiPolygon":
                p = max(p.geoms, key=lambda g: g.area)
            if p.area < 0.5 * b["poly"].area:
                log.append(f"{b['id']}: sacado, la mayor parte pisa la vía pública")
                continue
            log.append(f"{b['id']}: huella recortada {b['poly'].area - p.area:.1f} m² sobre la vía pública")
            b = dict(b, poly=p)
        out.append(b)
    return out


def steps(items: list, paved, log: list) -> list:
    """Acorta las gradas por las puntas hasta que dejen libres calle y vereda."""
    bad = prep(paved.buffer(0.1))
    out = []
    for p in items:
        if p["type"] != "steps":
            out.append(p)
            continue
        t, deep = p["toward"], p["count"] * p["depth"]
        a, b = p["a"], p["b"]
        ln = math.dist(a, b)
        u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)

        def free(d: float) -> bool:
            q = (a[0] + u[0] * d, a[1] + u[1] * d)
            return not bad.intersects(LineString([q, (q[0] + t[0] * deep, q[1] + t[1] * deep)]))

        best, start = (0.0, 0.0), None
        for k in range(int(ln * 2) + 2):        # tramo libre más largo
            d = k * 0.5
            if d <= ln and free(d):
                start = d if start is None else start
                if d - start > best[1] - best[0]:
                    best = (start, d)
            else:
                start = None
        if best[1] - best[0] < 3.0:
            log.append("gradas: sacadas, pisan la vía pública")
            continue
        if best[1] - best[0] < ln - 1.0:
            log.append(f"gradas: acortadas de {ln:.0f} a {best[1] - best[0]:.0f} m para no pisar la calle")
        out.append(dict(p, a=[round(a[i] + u[i] * best[0], 2) for i in (0, 1)], b=[round(a[i] + u[i] * best[1], 2) for i in (0, 1)]))
    return out


def road_ends(road, half: float) -> list:
    """Vallas de calle cortada donde una calzada llega al borde del mapa."""
    out = []
    ring = list(area_of(half).buffer(-1.5, join_style="mitre").exterior.coords)
    for a, b in zip(ring, ring[1:]):
        cut = road.intersection(LineString([a, b]))
        for g in getattr(cut, "geoms", [cut]):
            if g.geom_type == "LineString" and g.length > 2.0:
                p, q = g.coords[0], g.coords[-1]
                out.append({"type": "barrier", "a": [round(v, 2) for v in p], "b": [round(v, 2) for v in q]})
    return out


def props(items: list, paved, log: list) -> list:
    """Saca mesas, muritos y demás objetos de los comercios que caen sobre calzada o vereda."""
    bad = prep(paved.buffer(-0.1))
    out = []
    for p in items:
        pts = [p[k] for k in ("pos", "a", "b") if isinstance(p.get(k), (list, tuple))]
        if pts and any(bad.contains(Point(q[0], q[1])) for q in pts):
            continue
        out.append(p)
    if len(out) < len(items):
        log.append(f"objetos de comercios sacados de la vía pública: {len(items) - len(out)}")
    return out
