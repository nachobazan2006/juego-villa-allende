"""Carriles para el tráfico: mano derecha, sentidos de OSM y corrimientos para pasar al lado de los estacionados."""
from __future__ import annotations

import math

from shapely.geometry import LineString, Point
from shapely.ops import substring
from shapely.strtree import STRtree
from shapely.prepared import prep

from zone import area_of
from roads import NOT_IN_GRAPH, ROAD_WIDTH, is_skipped, road_width

STEP = 4.0            # m entre puntos de un carril
CAR_HALF = 0.95       # medio ancho del auto que circula
CLEAR = 0.25          # aire al costado de un estacionado
PASS = 2.2            # m entre carriles de manos contrarias para que pasen dos autos a la vez
SPEED = {"secondary": 11.5, "tertiary": 10.0, "residential": 8.5}   # m/s


def _oneway(tags: dict) -> int:
    if tags.get("oneway") == "-1":
        return -1
    return 1 if tags.get("oneway") == "yes" or tags.get("junction") == "roundabout" else 0


def _chains(features) -> tuple[list[dict], dict[str, int]]:
    """Tramos entre cruces, con ancho y sentido uniformes. También cuántos tramos llegan a cada nodo."""
    pos, adj = {}, {}
    for f in features:
        hw = f.tags.get("highway")
        if hw not in ROAD_WIDTH or hw in NOT_IN_GRAPH or hw in ("service", "living_street") or is_skipped(f.tags) \
                or not isinstance(f.geom, LineString) or f.tags.get("access") in ("private", "no"):
            continue
        ow = _oneway(f.tags)
        cs = list(f.geom.coords)
        ids = [str(n) for n in f.node_ids]
        if ow < 0:
            cs, ids, ow = cs[::-1], ids[::-1], 1
        attr = (road_width(f.tags), ow, SPEED.get(hw, 8.5))
        for k in range(len(cs) - 1):
            a, b = ids[k], ids[k + 1]
            pos[a], pos[b] = cs[k], cs[k + 1]
            adj.setdefault(a, []).append((b, attr, True))
            adj.setdefault(b, []).append((a, attr, False))

    def passes(n) -> bool:
        e = adj[n]
        return len(e) == 2 and e[0][1] == e[1][1] and (e[0][1][1] == 0 or e[0][2] != e[1][2])

    used, out = set(), []
    for n in sorted(adj):
        if passes(n):
            continue
        for b, attr, fwd in adj[n]:
            if (attr[1] and not fwd) or (n, b) in used:
                continue
            path = [n, b]
            used |= {(n, b), (b, n)}
            while passes(path[-1]) and path[-1] != n:
                nx = next(e[0] for e in adj[path[-1]] if e[0] != path[-2])
                used |= {(path[-1], nx), (nx, path[-1])}
                path.append(nx)
            out.append({"ids": path, "line": [pos[i] for i in path], "w": attr[0], "oneway": attr[1], "v": attr[2]})
    return out, {n: len(e) for n, e in adj.items()}


def _lane(line: LineString, base: float, tree: STRtree, cars: list) -> tuple[list, list[int]]:
    """Puntos del carril a `base` metros a la derecha del eje, corrido a la izquierda donde hay estacionados."""
    n = max(2, round(line.length / STEP) + 1)
    axis = []
    for k in range(n):
        d = line.length * k / (n - 1)
        p, a, b = line.interpolate(d), line.interpolate(max(0, d - 1.5)), line.interpolate(min(line.length, d + 1.5))
        m = math.hypot(b.x - a.x, b.y - a.y) or 1.0
        axis.append((p.x, p.y, (b.x - a.x) / m, (b.y - a.y) / m))
    raw = []
    for x, z, ux, uz in axis:
        off = base
        while off > base - 2.6:
            cx, cz = x - uz * off, z + ux * off
            body = LineString([(cx - ux * 2.2, cz - uz * 2.2), (cx + ux * 2.2, cz + uz * 2.2)]).buffer(CAR_HALF + CLEAR, cap_style="flat")
            if not any(cars[i].intersects(body) for i in tree.query(body)):
                break
            off -= 0.15
        raw.append(off)
    low = [min(raw[max(0, k - 1):k + 2]) for k in range(n)]
    pts, narrow = [], []
    for k, (x, z, ux, uz) in enumerate(axis):
        off = low[k]
        pts.append((round(x - uz * off, 2), round(z + ux * off, 2)))
        narrow.append(1 if off < base - 0.5 else 0)
    return pts, narrow


def _unhook(p: list, n: list) -> None:
    """Saca los quiebres cortos en las puntas (calles que doblan justo en el cruce): de eso se ocupa la curva del cruce."""
    for tip, a, b, c in ((-1, -1, -2, -3), (0, 0, 1, 2)):
        while len(p) > 3 and math.dist(p[a], p[b]) < 3.0 and sum(u * v for u, v in zip(_dir(p[a], p[b]), _dir(p[b], p[c]))) < 0.65:
            p.pop(tip)
            n.pop(tip)


def _share(lanes: list[dict]) -> None:
    """Marca angosto ("n") donde el carril de la mano contraria pasa a menos de PASS: si no, sólo cede el que se corre."""
    segs, whose = [], []
    for k, l in enumerate(lanes):
        for a, b in zip(l["p"], l["p"][1:]):
            if math.dist(a, b) > 0.01:
                segs.append(LineString([a, b]))
                whose.append((k, _dir(a, b)))
    tree = STRtree(segs)
    for k, l in enumerate(lanes):
        p = l["p"]
        for i in range(len(p)):
            here = Point(p[i])
            d = _dir(p[max(0, i - 1)], p[min(len(p) - 1, i + 1)])
            for s in tree.query(here.buffer(PASS)):
                o, od = whose[s]
                if o != k and d[0] * od[0] + d[1] * od[1] < -0.7 and segs[s].distance(here) < PASS:
                    l["n"][i] = 1
                    break


def _loops(n: int, to: list[list[int]]) -> set[int]:
    """Mayor conjunto de carriles desde los que siempre se puede seguir y volver (Kosaraju)."""
    order, seen = [], set()
    for s in range(n):
        stack = [(s, iter(to[s]))] if s not in seen else []
        seen.add(s)
        while stack:
            v, it = stack[-1]
            for w in it:
                if w not in seen:
                    seen.add(w)
                    stack.append((w, iter(to[w])))
                    break
            else:
                order.append(v)
                stack.pop()
    back = [[] for _ in range(n)]
    for a in range(n):
        for b in to[a]:
            back[b].append(a)
    best, done = set(), set()
    for s in reversed(order):
        if s in done:
            continue
        comp, stack = {s}, [s]
        while stack:
            for w in back[stack.pop()]:
                if w not in done and w not in comp:
                    comp.add(w)
                    stack.append(w)
        done |= comp
        if len(comp) > len(best):
            best = comp
    return best


def build(features, parked: list, half: float) -> dict:
    """{"lanes": [{"p": [x, z, …], "n": [0/1 angosto], "to": [carriles], "node": cruce al final (-1 = sin cruce), "v": m/s}]}"""
    cars = [LineString([(x - math.cos(y) * 2.2, z - math.sin(y) * 2.2), (x + math.cos(y) * 2.2, z + math.sin(y) * 2.2)]).buffer(0.9, cap_style="flat")
            for (x, z), y in ((p["pos"], p["yaw"]) for p in parked)]
    tree = STRtree(cars)
    chains, degree = _chains(features)
    width: dict[str, float] = {}
    for c in chains:
        for e in (c["ids"][0], c["ids"][-1]):
            width[e] = max(width.get(e, 0.0), c["w"])
    lim = area_of(half).buffer(-9.0, join_style="mitre")
    plim = prep(lim)
    lanes = []
    for ci, c in enumerate(chains):
        line = LineString(c["line"])
        ends = [min((width[e] / 2 + 2.0) if degree[e] > 2 else (7.0 if degree[e] == 1 else 0.6), line.length * 0.35) for e in (c["ids"][0], c["ids"][-1])]
        core = substring(line, ends[0], line.length - ends[1])
        if core.length < 1.0 or not plim.contains(core):
            # tramo que sale del mapa: se corta antes del borde
            cut = core.intersection(lim)
            if cut.geom_type != "LineString" or cut.length < 12.0:
                continue
            core = cut
        a_in = math.dist(core.coords[0], substring(line, ends[0], line.length - ends[1]).coords[0]) < 0.1
        b_in = math.dist(core.coords[-1], substring(line, ends[0], line.length - ends[1]).coords[-1]) < 0.1
        a = c["ids"][0] if a_in else f"borde{ci}a"
        b = c["ids"][-1] if b_in else f"borde{ci}b"
        q = c["w"] / 4
        if c["oneway"]:
            dirs = [(core, off, a, b) for off in ((-q, q) if c["w"] >= 9.0 else (0.0,))]
        else:
            dirs = [(core, q, a, b), (LineString(list(core.coords)[::-1]), q, b, a)]
        for ln, off, frm, to in dirs:
            p, nar = _lane(ln, off, tree, cars)
            _unhook(p, nar)
            lanes.append({"p": p, "n": nar, "from": frm, "end": to, "chain": ci, "v": c["v"]})
    _share(lanes)
    starts: dict[str, list[int]] = {}
    for k, l in enumerate(lanes):
        starts.setdefault(l["from"], []).append(k)
    nxt = []
    for l in lanes:
        opts = starts.get(l["end"], [])
        ahead = [k for k in opts if lanes[k]["chain"] != l["chain"]]
        d0 = _dir(l["p"][-2], l["p"][-1])
        # sin vueltas en U salvo que no quede otra
        ahead = [k for k in ahead if sum(u * v for u, v in zip(d0, _dir(*lanes[k]["p"][:2]))) > -0.75]
        nxt.append(ahead or opts)
    keep = sorted(_loops(len(lanes), nxt))
    ren = {k: i for i, k in enumerate(keep)}
    # cruces a pocos metros (avenidas de doble calzada, rotondas) valen como uno solo
    pos = {n: c["line"][i] for c in chains for i, n in ((0, c["ids"][0]), (-1, c["ids"][-1]))}
    real = sorted({lanes[k]["end"] for k in keep if degree.get(lanes[k]["end"], 0) > 2})
    nodes = {n: i for i, n in enumerate(real)}
    for a in real:
        for b in real:
            if nodes[a] != nodes[b] and math.dist(pos[a], pos[b]) < 14.0:
                old, new = nodes[b], nodes[a]
                nodes = {n: new if v == old else v for n, v in nodes.items()}
    return {"lanes": [{"p": [v for q in lanes[k]["p"] for v in q], "n": lanes[k]["n"], "to": [ren[j] for j in nxt[k] if j in ren],
                       "node": nodes.get(lanes[k]["end"], -1), "v": lanes[k]["v"]} for k in keep]}


def _dir(a, b) -> tuple[float, float]:
    m = math.dist(a, b) or 1.0
    return (b[0] - a[0]) / m, (b[1] - a[1]) / m
