"""Hitos cargados a mano (data/corrections/<zona>/landmarks.json) resueltos a coordenadas de zona.

Marco del predio: rectángulo mínimo del polígono OSM indicado. s: 0 = punta norte, 1 = punta sur.
t: -1 = lado oeste, +1 = lado este. 'rot' en grados, relativo al eje del predio.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from shapely import affinity
from shapely.geometry import Point, LineString, Polygon, box

from shapely.ops import substring
from osm import polygons_of


class Frame:
    def __init__(self, area: Polygon):
        cs = list(area.minimum_rotated_rectangle.exterior.coords)[:4]
        edges = [(cs[i], cs[(i + 1) % 4]) for i in range(4)]
        edges.sort(key=lambda e: math.dist(*e))
        short = edges[:2]
        mids = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in short]
        mids.sort(key=lambda m: m[1])  # norte = z menor
        self.n, self.s = mids
        self.length = math.dist(self.n, self.s)
        self.width = math.dist(*short[0])
        self.ax = ((self.s[0] - self.n[0]) / self.length, (self.s[1] - self.n[1]) / self.length)
        px, pz = -self.ax[1], self.ax[0]
        self.perp = (px, pz) if px > 0 else (-px, -pz)  # hacia el este
        self.yaw_axis = math.atan2(self.ax[1], self.ax[0])
        self.area = area

    def at(self, s: float, t: float) -> tuple[float, float]:
        return (self.n[0] + self.ax[0] * s * self.length + self.perp[0] * t * self.width / 2,
                self.n[1] + self.ax[1] * s * self.length + self.perp[1] * t * self.width / 2)

    def rect(self, s: float, t: float, length: float, width: float, rot: float = 0.0) -> Polygon:
        cx, cz = self.at(s, t)
        r = box(cx - length / 2, cz - width / 2, cx + length / 2, cz + width / 2)
        return affinity.rotate(r, math.degrees(self.yaw_axis) + rot, origin=(cx, cz))


def _rounded(fr: "Frame", s: float, t: float, length: float, width: float, radius: float) -> Polygon:
    """Rectángulo redondeado alineado con el predio (largo a lo largo de s)."""
    r = min(radius, length / 2 - 0.01, width / 2 - 0.01)
    core = fr.rect(s, t, length - 2 * r, width - 2 * r)
    return core.buffer(r, quad_segs=6)


def load(path: Path) -> dict | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def resolve(spec: dict, features) -> dict:
    """Devuelve {'ground': {kind: [Polygon]}, 'props': [dict], 'trees': [(x, z, tipo)], 'markings': [Polygon]}."""
    by_id = {f.osm_id: f for f in features}
    area = polygons_of(by_id[spec["frame_area"]].geom)[0]
    fr = Frame(area)
    out = {"ground": {}, "props": [], "trees": [], "markings": [], "places": []}
    for it in spec["items"]:
        ty = it["type"]
        yaw = fr.yaw_axis + math.radians(it.get("rot", 0.0))
        if ty == "ground":
            if "osm" in it:
                polys = polygons_of(by_id[it["osm"]].geom)
            else:
                polys = [fr.rect(it["s"], it.get("t", 0.0), it["len"], it["wid"], it.get("rot", 0.0))]
            out["ground"].setdefault(it["kind"], []).extend(polys)
            if it.get("wall"):
                # murito bajo de cemento alrededor (con una abertura de 2,5 m en el primer lado)
                for p in polys:
                    cs = [list(map(lambda v: round(v, 2), c)) for c in list(p.exterior.coords)]
                    cx, cz = p.centroid.x, p.centroid.y
                    out["props"].append({"type": "low_wall", "pos": [round(cx, 2), round(cz, 2)], "ring": cs,
                                         "h": it["wall"], "gap": 2.5})
            if it.get("lines"):
                for p in polys:
                    out["markings"].append(p.exterior.buffer(0.08).intersection(p))
                    # línea media: transversal (por defecto) o a lo largo del predio ("mid_along")
                    cx, cz = fr.at(it["s"], it.get("t", 0.0))
                    dv, half = (fr.ax, it["len"] / 2) if it.get("mid_along") else (fr.perp, it["wid"] / 2)
                    mid = LineString([(cx - dv[0] * half, cz - dv[1] * half),
                                      (cx + dv[0] * half, cz + dv[1] * half)])
                    out["markings"].append(mid.buffer(0.08).intersection(p))
        elif ty == "place":
            # edificio con nombre ubicado a mano (no está en OSM): w x d, frente hacia 'face' (n/s/e/o)
            x, z = fr.at(it["s"], it.get("t", 0.0))
            fdir = {"north": (0.0, -1.0), "south": (0.0, 1.0), "east": (1.0, 0.0), "west": (-1.0, 0.0)}[it.get("face", "north")]
            w, d = it.get("w", 14.0), it.get("d", 10.0)
            px, pz = -fdir[1], fdir[0]
            poly = Polygon([(x + px * w / 2 + fdir[0] * d / 2, z + pz * w / 2 + fdir[1] * d / 2),
                            (x - px * w / 2 + fdir[0] * d / 2, z - pz * w / 2 + fdir[1] * d / 2),
                            (x - px * w / 2 - fdir[0] * d / 2, z - pz * w / 2 - fdir[1] * d / 2),
                            (x + px * w / 2 - fdir[0] * d / 2, z + pz * w / 2 - fdir[1] * d / 2)])
            out["places"].append({"id": "place/" + it["name"], "kind": it.get("kind", "shop"), "h": float(it.get("h", 5.0)),
                                  "h_src": "manual", "invented": False, "poly": poly, "front": list(fdir),
                                  "name": it["name"], "tank": False})
        elif ty == "oval":
            # pista de atletismo: rectángulo redondeado de tierra con línea blanca interna y murito de ladrillo con aberturas
            s_mid = (it["s0"] + it["s1"]) / 2
            ln = (it["s1"] - it["s0"]) * fr.length
            hw, rad = it["half_w"], it.get("radius", 12.0)
            outer = _rounded(fr, s_mid, it.get("t", 0.0), ln, hw * 2, rad)
            inner = outer.buffer(-it.get("ring", 5.0), join_style="round")
            # sólo el anillo es de tierra: adentro queda el pasto del parque (foto aérea ene-2026)
            out["ground"].setdefault("dirt", []).append(outer.difference(inner) if it.get("ring_only", True) else outer)
            out["markings"].append(inner.exterior.buffer(0.08).intersection(outer))
            if it.get("wall"):
                ring = LineString(list(outer.exterior.coords))
                per = ring.length
                gaps = sorted(it.get("gaps", [0.12, 0.38, 0.62, 0.88]))
                cuts = [0.0]
                for g in gaps:
                    cuts += [g * per - 1.6, g * per + 1.6]
                cuts.append(per)
                for a, b in zip(cuts[0::2], cuts[1::2]):
                    piece = substring(ring, a, b)
                    cs = [[round(c[0], 2), round(c[1], 2)] for c in piece.coords]
                    out["props"].append({"type": "low_wall", "pos": cs[0], "ring": cs, "h": it["wall"], "gap": 0.0, "brick": True})
            if it.get("terrace"):
                # muro de contención de ladrillo que sigue la curva norte de la pista (terraza de pasto del cartel arriba)
                tr = it["terrace"]
                arc = outer.buffer(tr.get("off", 4.0), quad_segs=8).exterior
                cut_s = it["s0"] + (hw + tr.get("off", 4.0)) / fr.length
                north = fr.rect(cut_s / 2 - 0.05, 0.0, (cut_s + 0.1) * fr.length, fr.width * 3)
                part = arc.intersection(north)
                for piece in getattr(part, "geoms", [part]):
                    if piece.length < 2:
                        continue
                    cs = [[round(c[0], 2), round(c[1], 2)] for c in piece.coords]
                    out["props"].append({"type": "low_wall", "pos": cs[0], "ring": cs, "h": tr.get("h", 0.9), "gap": 0.0, "brick": True})
        elif ty == "paint_oval":
            base = _rounded(fr, it["s"], it.get("t", 0.0), it["len"], it["wid"], it["wid"] / 2 - 0.01)
            for k, ln_spec in enumerate(it.get("lines", [{"off": 0.0, "yellow": True}])):
                ring_p = base.buffer(-ln_spec["off"]) if ln_spec["off"] else base
                if ring_p.is_empty:
                    continue
                cs = [[round(c[0], 2), round(c[1], 2)] for c in ring_p.exterior.coords]
                out["props"].append({"type": "paint_ring", "pos": cs[0], "ring": cs, "yellow": ln_spec.get("yellow", False)})
        elif ty == "paint_circle":
            x, z = fr.at(it["s"], it.get("t", 0.0))
            cs = [[round(c[0], 2), round(c[1], 2)] for c in Point(x, z).buffer(it.get("r", 2.5), quad_segs=6).exterior.coords]
            out["props"].append({"type": "paint_ring", "pos": [round(x, 2), round(z, 2)], "ring": cs, "yellow": False})
        elif ty == "wall_line":
            # murito recto de ladrillo/cemento entre (s0,t0) y (s1,t1)
            a = fr.at(it["s0"], it["t0"])
            b = fr.at(it["s1"], it["t1"])
            out["props"].append({"type": "low_wall", "pos": [round(a[0], 2), round(a[1], 2)],
                                 "ring": [[round(a[0], 2), round(a[1], 2)], [round(b[0], 2), round(b[1], 2)]],
                                 "h": it.get("h", 0.6), "gap": 0.0, "brick": it.get("brick", True), "rail": it.get("rail", False)})
        elif ty == "tube_rail_line":
            a = fr.at(it["s0"], it["t0"])
            b = fr.at(it["s1"], it["t1"])
            out["props"].append({"type": "tube_rail", "pos": [round(a[0], 2), round(a[1], 2)],
                                 "ring": [[round(a[0], 2), round(a[1], 2)], [round(b[0], 2), round(b[1], 2)]]})
        elif ty == "railing_line":
            a = fr.at(it["s0"], it["t0"])
            b = fr.at(it["s1"], it["t1"])
            out["props"].append({"type": "railing", "pos": [round(a[0], 2), round(a[1], 2)],
                                 "ring": [[round(a[0], 2), round(a[1], 2)], [round(b[0], 2), round(b[1], 2)]]})
        elif ty == "track_lines":
            # pista pintada sobre el pasto: anillos concéntricos amarillo/blanco dentro del polígono OSM
            poly = polygons_of(by_id[it["osm"]].geom)[0]
            for k in range(it.get("count", 4)):
                inner = poly.buffer(-(0.4 + k * it.get("spacing", 1.2)), join_style="mitre")
                if inner.is_empty or inner.geom_type != "Polygon":
                    continue
                cs = [[round(c[0], 2), round(c[1], 2)] for c in inner.exterior.coords]
                out["props"].append({"type": "paint_ring", "pos": [round(inner.centroid.x, 2), round(inner.centroid.y, 2)],
                                     "ring": cs, "yellow": k % 2 == 0})
        elif ty in ("palm", "flood", "tree"):
            x, z = fr.at(it["s"], it["t"])
            out["trees"].append((x, z, it.get("kind", "round") if ty == "tree" else ty))
        elif ty == "walk_loop":
            ring = area.buffer(-it["inset"]).exterior
            # recorta la parte que va de s0 a s1 (los puntos del anillo con s en rango)
            band = fr.rect((it["s0"] + it["s1"]) / 2, 0.0, (it["s1"] - it["s0"]) * fr.length, fr.width * 2)
            path = ring.intersection(band).buffer(it["width"] / 2, cap_style="flat")
            out["ground"].setdefault("walkway", []).append(path)
        elif ty == "benches":
            # bancos de cemento al costado interno de la pista para caminar
            ring = area.buffer(-(it["inset"] + it["width"] + 0.9)).exterior
            band = fr.rect((it["s0"] + it["s1"]) / 2, 0.0, (it["s1"] - it["s0"]) * fr.length, fr.width * 2)
            pathl = ring.intersection(band)
            parts = list(getattr(pathl, "geoms", [pathl]))
            for part in parts:
                d = it["spacing"] * 0.5
                while d < part.length:
                    q = part.interpolate(d)
                    q2 = part.interpolate(min(d + 1.0, part.length))
                    yaw2 = math.atan2(q2.y - q.y, q2.x - q.x)
                    out["props"].append({"type": "bench", "pos": [round(q.x, 2), round(q.y, 2)], "yaw": round(yaw2 + math.pi / 2, 4)})
                    d += it["spacing"]
        elif ty == "steps":
            a = fr.at(it["s0"], it["t"])
            b = fr.at(it["s1"], it["t"])
            out["props"].append({"type": "steps", "a": [round(a[0], 2), round(a[1], 2)], "b": [round(b[0], 2), round(b[1], 2)],
                                 "count": it["count"], "depth": it["depth"], "rise": it["rise"],
                                 "brick": bool(it.get("brick", False)),
                                 "toward": [round(fr.perp[0], 4), round(fr.perp[1], 4)]})
        else:
            x, z = fr.at(it["s"], it.get("t", 0.0))
            p = {k: v for k, v in it.items() if k not in ("s", "t", "rot", "note")}
            p["pos"] = [round(x, 2), round(z, 2)]
            p["yaw"] = round(yaw, 4)
            if ty == "city_sign":
                p["yaw"] = round(math.atan2(-1.0, 0.0) if it.get("face") == "north" else yaw, 4)
                p["face_dir"] = [round(-fr.ax[0], 4), round(-fr.ax[1], 4)]
            out["props"].append(p)
    return out


def parking_layout(poly, seed: int, fill: float = 0.55) -> tuple[list, list]:
    """Cajones de estacionamiento (líneas blancas) y autos estacionados en un polígono de estacionamiento.

    Dos filas de cajones de 2,6 x 5 m a lo largo del lado largo del rectángulo mínimo; autos en ~'fill' de los cajones.
    Devuelve (marcas: [Polygon], autos: [dict de prop 'parked_car']).
    """
    import random
    rng = random.Random(seed)
    mrr = poly.minimum_rotated_rectangle
    cs = list(mrr.exterior.coords)[:4]
    e0 = (cs[1][0] - cs[0][0], cs[1][1] - cs[0][1])
    e1 = (cs[2][0] - cs[1][0], cs[2][1] - cs[1][1])
    L0, L1 = math.hypot(*e0), math.hypot(*e1)
    if L0 < L1:
        cs = cs[1:] + cs[:1]
        e0, e1, L0, L1 = e1, (cs[2][0] - cs[1][0], cs[2][1] - cs[1][1]), L1, L0
    u = (e0[0] / L0, e0[1] / L0)
    v = (e1[0] / L1, e1[1] / L1)
    marks, cars = [], []
    inner = poly.buffer(-0.5)
    rows = [0.6] if L1 < 12 else [0.6, L1 - 5.6]
    colors = ["blanco", "gris", "rojo", "azul", "negro"]
    for r0 in rows:
        x = 1.0
        while x + 2.6 < L0 - 1.0:
            o = (cs[0][0] + u[0] * x + v[0] * r0, cs[0][1] + u[1] * x + v[1] * r0)
            ln = LineString([o, (o[0] + v[0] * 5.0, o[1] + v[1] * 5.0)])
            if inner.contains(ln):
                marks.append(ln.buffer(0.07))
                c = (o[0] + u[0] * 1.3 + v[0] * 2.5, o[1] + u[1] * 1.3 + v[1] * 2.5)
                if rng.random() < fill and inner.contains(Point(c).buffer(2.4)):
                    yaw = math.atan2(v[1], v[0]) + (math.pi if rng.random() < 0.5 else 0.0)
                    cars.append({"type": "parked_car", "pos": [round(c[0], 2), round(c[1], 2)], "yaw": round(yaw, 4),
                                 "color": rng.choice(colors)})
            x += 2.6
    return marks, cars
