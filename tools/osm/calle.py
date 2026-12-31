"""Detalles de calle de barrio y especies de árboles: visten lo generado, nunca lo relevado con fotos (decisión 80).

Todo sale de la geometría de las calles y de las casas inventadas, con azar fijo: siempre da lo mismo.
- especies(): a cada árbol automático le toca una especie de acá; en una cuadra domina una. Los puestos a mano no se tocan.
- pisos(): cordón cuneta y veredas que cambian de frente en frente (baldosa, cemento, tierra).
- vestir(): postes de hormigón con cables, entradas de auto, cestos, pilares de luz, tapas, bocas de tormenta, parches y lomos.
"""
from __future__ import annotations

import math
import random
import zlib

from shapely.geometry import LineString, Point, Polygon
from shapely.ops import substring, unary_union
from shapely.prepared import prep
from shapely.strtree import STRtree

from roads import SIDEWALK_W, is_skipped, road_width

CUNETA = 0.42
COCHERA = 1.75         # del borde del frente al centro del portón (lo usa también game/world/houses.gd)
VEREDA = ["paraiso", "paraiso", "street", "street", "ligustro", "ligustro", "jacaranda", "jacaranda", "crespon", "aguaribay", "tipa"]
PATIO = ["round", "round", "ligustro", "paraiso", "espinillo", "aguaribay", "jacaranda", "pindo", "tall"]
RIO = ["sauce", "sauce", "sauce", "espinillo", "espinillo", "tall", "round", "cortadera", "cortadera"]


class Auto(str):
    """Tipo de árbol o farol puesto por el generador (no por una foto). Se comporta como el texto de siempre."""
    donde = ""

    def __new__(cls, ty: str, donde: str = ""):
        o = super().__new__(cls, ty)
        o.donde = donde
        return o


def _azar(*k) -> random.Random:
    return random.Random(zlib.crc32(repr(k).encode()))


def especies(trees: list) -> list:
    out = []
    for x, z, ty in trees:
        if not isinstance(ty, Auto) or ty in ("palm", "bush"):
            out.append((x, z, str(ty)))
            continue
        r = _azar("arbol", round(x, 1), round(z, 1))
        if ty == "lamp":
            out.append((x, z, "farol" if ty.donde else "lamp"))
            continue
        if ty.donde == "rio":
            out.append((x, z, r.choice(RIO)))
        elif ty.donde:                                           # vereda: una especie manda en la calle
            if r.random() < 0.1:
                continue
            main = _azar("calle", ty.donde).choice(VEREDA)
            out.append((x, z, main if r.random() < 0.68 else r.choice(VEREDA)))
        elif ty == "tall":
            out.append((x, z, r.choice(["tall", "tall", "casuarina", "casuarina", "eucalipto"])))
        else:                                                    # patios y verdes: manchones de 40 m de la misma especie
            main = _azar("patio", x // 40, z // 40).choice(PATIO)
            pick = main if r.random() < 0.55 else r.choice(PATIO)
            out.append((x, z, "cortadera" if r.random() < 0.05 else pick))
    return out


def calles(feats) -> list:
    """[(línea, ancho, nombre)] de las calles de barrio."""
    return [(f.geom, road_width(f.tags) or 7.0, f.tags.get("name", f.osm_id)) for f in feats
            if f.tags.get("highway") == "residential" and isinstance(f.geom, LineString) and not is_skipped(f.tags)
            and f.tags.get("junction") != "roundabout"]


def pisos(layers: dict, ways: list, skip) -> dict:
    side = layers["sidewalk"]
    out = dict(layers)
    gutter = layers["road"].intersection(side.buffer(CUNETA)).difference(skip)
    out["cuneta"] = gutter
    out["road"] = layers["road"].difference(gutter)
    kinds: dict = {"vereda_cemento": [], "vereda_vieja": [], "vereda_tierra": []}
    for g, w, name in ways:
        for sg in (1, -1):
            r = _azar("vereda", name, sg, round(g.coords[0][0]), round(g.coords[0][1]))
            d = r.uniform(0, 8)
            while d < g.length - 3:
                e = min(d + r.uniform(9, 14), g.length)
                k = r.random()
                kind = "vereda_cemento" if k < 0.3 else "vereda_vieja" if k < 0.45 else "vereda_tierra" if k < 0.54 else None
                if kind:
                    kinds[kind].append(substring(g, d, e).buffer(sg * (w / 2 + SIDEWALK_W + 0.8), single_sided=True, cap_style="flat"))
                d = e
    done = skip
    for kind, ps in kinds.items():
        area = unary_union(ps).difference(done).intersection(side) if ps else Polygon()
        out[kind] = area
        done = unary_union([done, area.buffer(0.01)])
    out["sidewalk"] = side.difference(unary_union([out[k] for k in kinds]))
    return out


def _frente(b: dict):
    """(esquina, dirección, normal hacia la calle, largo) de la pared del frente: la misma que elige el juego."""
    fx, fz = b["front"]
    ring = list(b["poly"].exterior.coords)[:-1]
    s = 1.0 if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(ring, ring[1:] + ring[:1])) > 0 else -1.0
    best = None
    for p, q in zip(ring, ring[1:] + ring[:1]):
        ln = math.dist(p, q)
        if ln < 0.05:
            continue
        u = ((q[0] - p[0]) / ln, (q[1] - p[1]) / ln)
        n = (u[1] * s, -u[0] * s)
        if n[0] * fx + n[1] * fz > 0.7 and (best is None or ln > best[3]):
            best = (p, u, n, ln)
    return best


def vestir(houses: list, trees: list, fences: list, ways: list, road, sidewalk, skip, junctions: list, log: list) -> tuple[dict, list, list]:
    """-> (piezas por tipo en coordenadas de zona, árboles, tapias). Marca en cada casa su cochera."""
    out: dict = {k: [] for k in ("cable", "cesto", "pilar", "tapa", "boca", "parche", "lomo", "entrada")}
    off = prep(skip)
    in_side = prep(sidewalk)
    in_road = prep(road)
    veredas = [q for q in getattr(sidewalk, "geoms", [sidewalk]) if q.geom_type == "Polygon"]      # de a una: cruzar cada casa con todas a la vez es lentísimo
    near_side = STRtree(veredas)
    lines = [w[0] for w in ways]
    tree = STRtree(lines)
    poles = [(x, z) for x, z, ty in trees if isinstance(ty, Auto) and ty == "lamp" and ty.donde]
    trunks = [Point(x, z) for x, z, ty in trees if ty != "bush"]
    near_trunk = STRtree(trunks)
    pole_pts = STRtree([Point(p) for p in poles]) if poles else None

    # --- casas: entrada de auto, cesto, pilar de luz y canteros
    drives, garden = [], []
    for b in houses:
        if not b["kind"].startswith(("casa", "dos")) or "front" not in b:
            continue
        f = _frente(b)
        if f is None or off.contains(b["poly"].centroid):
            continue
        p, u, n, ln = f
        r = _azar("casa", round(p[0], 1), round(p[1], 1))

        def salida(a: float):
            """Distancias desde la pared hasta la vereda y hasta el cordón, saliendo derecho en 'a' metros del frente."""
            o = (p[0] + u[0] * a, p[1] + u[1] * a)
            ray = LineString([o, (o[0] + n[0] * 15, o[1] + n[1] * 15)])
            cut = [ray.intersection(veredas[i]) for i in sorted(near_side.query(ray, predicate="intersects"))]
            parts = [q for g in cut for q in getattr(g, "geoms", [g]) if q.length > 1.0]
            if not parts:
                return None
            q = min(parts, key=lambda q: q.distance(Point(o)))
            ds = [math.dist(o, c) for c in q.coords]
            edge = (o[0] + n[0] * (max(ds) + 0.6), o[1] + n[1] * (max(ds) + 0.6))
            return (o, min(ds), max(ds)) if in_road.contains(Point(edge)) else None

        way = salida(COCHERA) if ln >= 7.2 and r.random() < 0.6 else None
        if way:
            o, d0, d1 = way
            line = LineString([o, (o[0] + n[0] * d1, o[1] + n[1] * d1)])
            if pole_pts is not None and len(pole_pts.query(line.buffer(1.9), predicate="intersects")):
                way = None
            else:
                b["cochera"] = 1
                if d0 > 4.6 and r.random() < 0.55:
                    b["alero"] = 3.4
                out["entrada"].append([*o, *n, round(d0, 2), round(d1, 2)])
                drives.append(line)
        end = salida(ln - 1.1)
        if end:
            o, d0, d1 = end
            q = (o[0] + n[0] * (d1 - 0.5), o[1] + n[1] * (d1 - 0.5))
            if r.random() < 0.5 and in_side.contains(Point(q)) and not len(near_trunk.query(Point(q).buffer(1.0), predicate="intersects")):
                out["cesto"].append([*q, math.atan2(n[1], n[0])])
            if d0 > 2.2 and r.random() < 0.7:
                out["pilar"].append([o[0] + u[0] * 0.5 + n[0] * (d0 - 0.45), o[1] + u[1] * 0.5 + n[1] * (d0 - 0.45), math.atan2(n[1], n[0])])
            if d0 > 2.6:
                for _ in range(r.randint(0, 3)):
                    a = r.uniform(COCHERA + 2.4 if way else 0.5, ln - 1.6)
                    if abs(a - ln / 2) > 0.9:
                        k = r.uniform(0.7, 1.1) if r.random() < 0.6 else r.uniform(1.2, d0 - 1.0)
                        garden.append((p[0] + u[0] * a + n[0] * k, p[1] + u[1] * a + n[1] * k, r.choice(["bush", "bush", "santarita", "cortadera"])))
    cross = STRtree(drives) if drives else None
    before = len(trees)
    if cross is not None:
        trees = [t for t in trees if not isinstance(t[2], Auto) or t[2] == "lamp" or not len(cross.query(Point(t[0], t[1]).buffer(1.9), predicate="intersects"))]
    log.append(f"entradas de auto: {len(drives)}; {before - len(trees)} árboles automáticos sacados de adelante")
    taken = unary_union([w[0].buffer(0.1) for w in ways]) if ways else Polygon()
    trees = trees + [t for t in garden if not in_side.contains(Point(t[0], t[1])) and not taken.contains(Point(t[0], t[1]))]

    # --- tapias y rejas: el tramo de la entrada pasa a ser portón
    cut = []
    for f in fences:
        a, b_ = (f[0], f[1]), (f[2], f[3])
        g = LineString([a, b_])
        hits = [drives[i].intersection(g) for i in cross.query(g, predicate="intersects")] if cross is not None else []
        hits = sorted(g.project(h) for h in hits if h.geom_type == "Point")
        pos = 0.0
        for h in hits:
            s0, s1 = max(pos, h - 1.45), min(g.length, h + 1.45)
            for q0, q1, kind in ((pos, s0, f[5]), (s0, s1, "porton")):
                if q1 - q0 > 0.4:
                    p0, p1 = g.interpolate(q0), g.interpolate(q1)
                    cut.append([round(p0.x, 2), round(p0.y, 2), round(p1.x, 2), round(p1.y, 2), f[4], kind])
            pos = s1
        if g.length - pos > 0.4:
            p0 = g.interpolate(pos)
            cut.append([round(p0.x, 2), round(p0.y, 2), f[2], f[3], f[4], f[5]])

    # --- cables: de poste a poste sobre la misma mano y bajadas a las casas
    rows: dict = {}
    yaw: dict = {}
    for x, z in poles:
        q = Point(x, z)
        i = int(tree.nearest(q))
        g = lines[i]
        s = g.project(q)
        c = g.interpolate(s)
        a, b_ = g.interpolate(max(0, s - 1)), g.interpolate(min(g.length, s + 1))
        side = (b_.x - a.x) * (z - a.y) - (b_.y - a.y) * (x - a.x) > 0
        yaw[(round(x, 2), round(z, 2))] = math.atan2(c.y - z, c.x - x)
        rows.setdefault((i, side), []).append((s, x, z))
    joined = set()

    def tender(p, q):
        key = tuple(sorted([(round(p[0], 1), round(p[1], 1)), (round(q[0], 1), round(q[1], 1))]))
        if key not in joined:
            joined.add(key)
            out["cable"].append([p[0], 7.35, p[1], q[0], 7.35, q[1], 0])

    ends = []
    for row in rows.values():
        row.sort()
        for (s0, *p), (s1, *q) in zip(row, row[1:]):
            if math.dist(p, q) < 52:
                tender(p, q)
        ends += [(row[0][1:], row[1][1:] if len(row) > 1 else None), (row[-1][1:], row[-2][1:] if len(row) > 1 else None)]
    for p, back in ends:                                         # sigue en la cuadra siguiente si va más o menos derecho
        best = None
        for q, _ in ends:
            d = math.dist(p, q)
            if not 4 < d < 48 or back is not None and (back == q or (p[0] - back[0]) * (q[0] - p[0]) + (p[1] - back[1]) * (q[1] - p[1]) < 0.75 * d * math.dist(p, back)):
                continue
            if best is None or d < best[0]:
                best = (d, q)
        if best:
            tender(p, best[1])
    drops: dict = {}
    if pole_pts is not None:
        for b in houses:
            if "front" not in b or not b["kind"].startswith(("casa", "dos")):
                continue
            f = _frente(b)
            if f is None:
                continue
            p, u, n, ln = f
            top = (p[0] + u[0] * ln * 0.8, p[1] + u[1] * ln * 0.8)
            i = int(pole_pts.nearest(Point(top)))
            if math.dist(top, poles[i]) < 17 and drops.get(i, 0) < 3:
                drops[i] = drops.get(i, 0) + 1
                out["cable"].append([poles[i][0], 6.6, poles[i][1], top[0], b["h"] + 0.15, top[1], 1])

    # --- calzada: tapas, bocas de tormenta, parches y lomos
    jz = prep(unary_union([Point(j).buffer(9) for j in junctions])) if junctions else prep(Polygon())
    for g, w, name in ways:
        r = _azar("calzada", name, round(g.coords[0][0]), round(g.coords[0][1]))

        def punto(s: float, lado: float):
            a, b_ = g.interpolate(max(0, s - 0.5)), g.interpolate(min(g.length, s + 0.5))
            ln = math.hypot(b_.x - a.x, b_.y - a.y) or 1.0
            ux, uz = (b_.x - a.x) / ln, (b_.y - a.y) / ln
            c = g.interpolate(s)
            return c.x - uz * lado, c.y + ux * lado, math.atan2(uz, ux)

        def libre(x, z):
            q = Point(x, z)
            return in_road.contains(q) and not off.contains(q)
        d = r.uniform(8, 40)
        while d < g.length - 4:
            x, z, a = punto(d, r.uniform(-0.6, 0.6))
            if libre(x, z):
                out["tapa"].append([x, z, a])
            d += r.uniform(45, 80)
        d = r.uniform(2, 20)
        while d < g.length - 4:
            pw, pl = r.uniform(0.7, 1.9), r.uniform(1.0, 4.5)
            x, z, a = punto(d, r.uniform(-1, 1) * max(0.0, w / 2 - 0.7 - pw / 2))
            if libre(x, z) and not jz.contains(Point(x, z)):
                out["parche"].append([x, z, a + (math.pi / 2 if r.random() < 0.2 else 0.0) + r.uniform(-0.05, 0.05), pl, pw, r.uniform(0.0, 1.0)])
            d += r.uniform(9, 30)
        for s in (11.5, g.length - 11.5):
            for lado in (1, -1):
                if g.length > 40 and r.random() < 0.6:
                    x, z, a = punto(s, lado * (w / 2 - 0.2))
                    if libre(x, z):
                        out["boca"].append([x, z, a + (0.0 if lado > 0 else math.pi)])
        if g.length > 130 and r.random() < 0.7:
            x, z, a = punto(g.length * r.uniform(0.4, 0.6), 0.0)
            if libre(x, z) and not jz.contains(Point(x, z)):
                out["lomo"].append([x, z, a, w - 2 * CUNETA])
    log.append("calle de barrio: " + ", ".join(f"{len(v)} {k}" for k, v in out.items()))
    out["giro"] = yaw
    return out, trees, cut


def a_celda(c: dict, cbox, cx: float, cz: float, items: dict) -> None:
    """Agrega a la celda ya armada lo que cae adentro, en coordenadas locales."""
    x0, z0, x1, z1 = cbox.bounds
    mine = {}
    for k, vs in items.items():
        if k == "giro":
            continue
        rows = [v for v in vs if x0 <= v[0] < x1 and z0 <= (v[2] if k == "cable" else v[1]) < z1]
        if k == "cable":
            rows = [[v[0] - cx, v[1], v[2] - cz, v[3] - cx, v[4], v[5] - cz, v[6]] for v in rows]
        else:
            rows = [[v[0] - cx, v[1] - cz, *v[2:]] for v in rows]
        if rows:
            mine[k] = [[round(q, 2) for q in v] for v in rows]
    t = c["trees"].get("farol", [])
    if t:
        yaw = items["giro"]
        mine["giro"] = [round(_giro(yaw, t[i] + cx, t[i + 1] + cz), 3) for i in range(0, len(t) - 1, 2)]
    if mine:
        c["calle"] = mine


def _giro(yaw: dict, x: float, z: float) -> float:
    k = (round(x, 2), round(z, 2))
    if k in yaw:
        return yaw[k]
    q = min(yaw, key=lambda p: (p[0] - x) ** 2 + (p[1] - z) ** 2)
    return yaw[q]
