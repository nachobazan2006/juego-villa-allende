"""Punta norte del predio: retoques a mano que se aplican después de la maqueta (data/corrections/<zona>/punta_norte.json).

Saca de la maqueta lo que cae en 'quitar', suaviza la pista y agrega murete, muros, barandas, postes y plantas.
Las coordenadas del archivo son [X, t] en metros sobre el marco del predio (ver landmarks.Frame).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import linemerge, unary_union

from osm import polygons_of


def load(path: Path) -> dict | None:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def smooth(pts: list, cut: float, closed: bool, rounds: int = 3) -> list:
    """Redondea las esquinas (Chaikin), cortando como mucho 'cut' metros de cada lado."""
    for _ in range(rounds):
        out = [] if closed else [pts[0]]
        n = len(pts)
        for i in range(n if closed else n - 1):
            a, b = pts[i], pts[(i + 1) % n]
            ln = math.dist(a, b)
            k = min(0.25, cut / ln) if ln > 0 else 0.25
            out += [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for f in (k, 1 - k)]
        pts = out if closed else out[:1] + out[2:-1] + [pts[-1]]
    return pts


def _blob(x: float, z: float, r: float, k: int) -> Polygon:
    """Manchón irregular, siempre igual para el mismo lugar."""
    n = 20
    return Polygon([(x + math.cos(a) * r * q * 1.25, z + math.sin(a) * r * q * 0.85) for a, q in
                    ((math.tau * i / n, 1.0 + 0.22 * math.sin(2 * math.tau * i / n + k) + 0.13 * math.sin(3 * math.tau * i / n + 2 * k)) for i in range(n))])


def apply(spec: dict, fr, mqr: dict, park, paved, road, sidewalk) -> dict:
    """Cambia mqr en el lugar. -> {'props', 'trees', 'solid' (polígonos que tapan el paso), 'cut', 'cut_street'}"""
    def at(p) -> tuple[float, float]:
        return fr.at(p[0] / fr.length, p[1] / (fr.width / 2))

    def rect(r) -> Polygon:
        return Polygon([at((r[0], r[1])), at((r[2], r[1])), at((r[2], r[3])), at((r[0], r[3]))])

    def rnd(pts) -> list:
        return [[round(p[0], 2), round(p[1], 2)] for p in pts]

    cut = unary_union([rect(r) for r in spec["quitar"]])
    shapely.prepare(cut)
    mqr["tris"] = [t for t in mqr["tris"] if not shapely.contains_xy(cut, *t[0].mean(axis=0)[[0, 2]])]
    mqr["boxes"] = [b for b in mqr["boxes"] if not shapely.contains_xy(cut, b[0], b[2])]
    no_tree = unary_union([cut] + [rect(r) for r in spec.get("quitar_arboles", [])])
    mqr["trees"] = [t for t in mqr["trees"] if not shapely.contains_xy(no_tree, t[0], t[1])]

    # pisos: pista suave, cancha clara y pasto gastado; lo demás queda como en la maqueta
    pi, ca, ga = spec["pista"], spec["cancha"], spec["gastado"]
    clip = park.difference(paved)
    flats, track, line, court = [], Polygon(), Polygon(), Polygon()
    for g, y, lay, col in mqr["flat"]:
        if col == pi["color_maqueta"]:
            big = max(polygons_of(g), key=lambda p: p.area)
            outer = Polygon(smooth(list(Polygon(big.exterior).simplify(0.8).exterior.coords)[:-1], pi["corte"], True))
            track = outer.difference(outer.buffer(-pi["ancho"])).intersection(clip)
            north = rect([-20.0, -60.0, pi["linea_hasta"], 60.0])
            line = outer.exterior.buffer(0.06).intersection(track).intersection(north)
            flats.append((track.difference(line), y, pi["capa"], pi["c"]))
            flats.append((line, y, "plain", "#f2efe6"))
        elif col == ca["color_maqueta"]:
            court = g
            flats.append((g, y, ca["capa"], ca["c"]))
        elif lay in ("concrete", "dirt"):
            flats.append((g.difference(cut), y, lay, col))
        else:
            flats.append((g, y, lay, col))
    if track.is_empty or court.is_empty:
        raise ValueError("punta_norte.json: no se encontró la pista o la cancha de la maqueta por su color")
    hard = unary_union([g for g, _y, _l, _c in flats])
    for f in spec["piso"]:
        g = Polygon([at(p) for p in f["poly"]]).intersection(clip).difference(hard)
        flats.append((g, 0.055, f["capa"], f["c"]))
        hard = hard.union(g)
    spots = unary_union([_blob(*at(m), m[2], k) for k, m in enumerate(spec["manchones"])]).intersection(clip).difference(hard)
    worn = rect([-20.0, -60.0, ga["hasta"], 60.0]).intersection(clip).difference(hard)
    flats += [(worn.difference(spots), 0.02, ga["capa"], ga["c"]), (spots, 0.02, pi["capa"], pi["c"])]
    mqr["flat"] = [f for f in flats if not f[0].is_empty]

    props, solid = [], []

    def strip(pts, d: dict, base: float = 0.0) -> None:
        p = {"type": "strip", "pos": rnd(pts[:1])[0], "ring": rnd(pts), "base": base}
        p.update({k: d[k] for k in ("h", "w", "capa", "c", "escala", "vueltas", "tapa", "solido") if k in d})
        props.append(p)
        if d.get("solido", True):
            solid.append(LineString(pts).buffer(d["w"] / 2, cap_style="flat"))

    for d in spec["muros"]:
        pts = [at(p) for p in d["linea"]]
        if d.get("curva"):
            pts = list(LineString(smooth(pts, 99.0, False)).simplify(0.03).coords)
        if "paso" in d:
            ls = LineString(pts)
            n = max(1, round(ls.length / d["paso"]))
            pts = [ls.interpolate(k / n, normalized=True).coords[0] for k in range(n + 1)]
        strip(pts, d)
    for d in spec["cordon_calle"]:      # pintura: 1 cm por delante del cordón, el resto sobre la vereda
        edge = road.buffer(0.08).boundary.intersection(sidewalk).intersection(rect([d["x0"], -60.0, d["x1"], -20.0]))
        for ls in polylines(edge):
            if ls.length > 1.0:
                strip(list(ls.simplify(0.03).coords), {"h": 0.135, "w": 0.18, "capa": "plain", "c": d["c"], "solido": False})
    for d in spec["barandas"]:
        a, b = at(d["a"]), at(d["b"])
        p = {"type": "loop_rail", "pos": rnd([a])[0], "ring": rnd([a, b])}
        p.update({k: d[k] for k in ("y0", "y1", "postes", "base", "solido") if k in d})
        props.append(p)
        if d.get("solido"):
            solid.append(LineString([a, b]).buffer(0.05))
    for d in spec["postes"]:
        q = at(d["p"])
        props.append({"type": "post", "pos": rnd([q])[0], "yaw": round(fr.yaw_axis, 4), **{k: v for k, v in d.items() if k not in ("p", "nota")}})
        solid.append(Point(q).buffer(d["r"]))
    for d in spec["piedras"]:
        q = at(d["p"])
        props.append({"type": "rock", "pos": rnd([q])[0], "r": d["r"], "h": d["h"]})
        solid.append(Point(q).buffer(d["r"]))
    for d in spec["pastos"]:
        pts = [at(p) for p in d["linea"]]
        props.append({"type": "tall_grass", "pos": rnd(pts[:1])[0], "ring": rnd(pts), "n": d["n"], "h": d["h"]})
    trees = [(*(round(v, 2) for v in at(t)), t[2]) for t in spec["arboles"]]
    return {"props": props, "trees": trees, "solid": solid, "cut": cut, "cut_street": rect(spec["quitar_arboles_vereda"]),
            "track": track}


def track_floor(spec: dict, fr, res: dict):
    """Tramo de pista al pie de las terrazas: por ahí llegan los que se sientan."""
    a = spec["asientos"]
    q = [fr.at(x / fr.length, t / (fr.width / 2)) for x, t in ((a["x0"] - 8, -32), (a["x1"] + 2, -32), (a["x1"] + 2, -18), (a["x0"] - 8, -18))]
    return res["track"].intersection(Polygon(q))


def seats(spec: dict, fr, boxes: list, net: dict, block) -> dict:
    """Lugares para sentarse en las terrazas de la maqueta, mirando a la cancha.

    -> {"dir": [x, z], "p": [[x, z de los pies, alto del piso, alto del asiento sobre los pies, x, z al pie de la terraza, punto de la red], ...]}
    """
    a = spec["asientos"]
    half = fr.width / 2
    ux, uz = (fr.at(0.5, 1)[k] - fr.at(0.5, 0)[k] for k in (0, 1))
    ln = math.hypot(ux, uz)
    ux, uz = ux / ln, uz / ln
    o = fr.at(0, 0)
    e = fr.at(1, 0)
    ax = ((e[0] - o[0]) / fr.length, (e[1] - o[1]) / fr.length)

    def xt(x, z):
        dx, dz = x - o[0], z - o[1]
        return dx * ax[0] + dz * ax[1], dx * ux + dz * uz

    # cada terraza: niveles de abajo hacia arriba; de dos cajas del mismo nivel (ladrillo y tapa) vale la más alta
    blocks: dict = {}
    for b in boxes:
        x, t = xt(b[0], b[2])
        if a["x0"] < x < a["x1"] and a["t0"] < t < a["t1"]:
            blocks.setdefault(round(x), {})
            lv = blocks[round(x)]
            k = round(t, 1)
            top = b[1] + b[4] / 2
            if k not in lv or lv[k][0] < top:
                lv[k] = (top, x, t, max(b[3], b[5]), min(b[3], b[5]))
    merged: list = []
    for x in sorted(blocks):
        if merged and x - merged[-1][0] <= 1:
            for k, v in blocks[x].items():
                merged[-1][1].setdefault(k, v)
        else:
            merged.append((x, dict(blocks[x])))
    pts = [(net["p"][i], net["p"][i + 1]) for i in range(0, len(net["p"]), 2)]
    inner = [(i, p) for i, p in enumerate(pts) if a["t1"] < xt(*p)[1] < 0]
    out = []
    for _x, lv in merged:
        tiers = sorted(lv.values(), key=lambda v: v[0])
        foot_y = 0.0
        ground_t = tiers[0][2] + tiers[0][4] / 2 + 0.7
        for n, (top, cx, t, long, deep) in enumerate(tiers):
            first = cx - long / 2 + 0.5 + (a["paso"] / 2 if n % 2 else 0)
            for k in range(int((long - 1.0) / a["paso"]) + 1):
                x = first + k * a["paso"]
                if x > cx + long / 2 - 0.45:
                    continue
                foot = fr.at(x / fr.length, (t + deep / 2 + 0.38) / half)
                g = fr.at(x / fr.length, ground_t / half)
                near = sorted(inner, key=lambda q: math.dist(q[1], g))[:6]
                node = next((i for i, p in near if math.dist(p, g) < 12 and not block.intersects(LineString([p, g]))), None)
                if node is not None:
                    out.append([round(foot[0], 2), round(foot[1], 2), round(foot_y, 2), round(top - foot_y, 2), round(g[0], 2), round(g[1], 2), node])
            foot_y = top
    return {"dir": [round(ux, 4), round(uz, 4)], "p": out}


def polylines(g) -> list:
    parts = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "LineString"]
    m = linemerge(parts) if len(parts) > 1 else (parts[0] if parts else LineString())
    return list(getattr(m, "geoms", [m]))


def steps(items: list, cut) -> list:
    """Corta las gradas de landmarks.json donde ahora hay otra cosa."""
    out = []
    for p in items:
        if p["type"] == "steps":
            for ls in polylines(LineString([p["a"], p["b"]]).difference(cut)):
                if ls.length > 3.0:
                    a, b = ls.coords[0], ls.coords[-1]
                    out.append(dict(p, a=[round(v, 2) for v in a], b=[round(v, 2) for v in b]))
            continue
        out.append(p)
    return out


def trees(items: list, res: dict) -> list:
    """Saca los árboles de la vereda en el tramo relevado y suma los de la foto."""
    gone = res["cut_street"]
    return [t for t in items if t[2] == "lamp" or not gone.contains(Point(t[0], t[1]))] + res["trees"]
