"""Hitos cargados a mano (data/corrections/<zona>/landmarks.json) resueltos a coordenadas de zona.

Marco del predio: rectángulo mínimo del polígono OSM indicado. s: 0 = punta norte, 1 = punta sur.
t: -1 = lado oeste, +1 = lado este. 'rot' en grados, relativo al eje del predio.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from shapely import affinity
from shapely.geometry import LineString, Polygon, box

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


def load(path: Path) -> dict | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def resolve(spec: dict, features) -> dict:
    """Devuelve {'ground': {kind: [Polygon]}, 'props': [dict], 'trees': [(x, z, tipo)], 'markings': [Polygon]}."""
    by_id = {f.osm_id: f for f in features}
    area = polygons_of(by_id[spec["frame_area"]].geom)[0]
    fr = Frame(area)
    out = {"ground": {}, "props": [], "trees": [], "markings": []}
    for it in spec["items"]:
        ty = it["type"]
        yaw = fr.yaw_axis + math.radians(it.get("rot", 0.0))
        if ty == "ground":
            if "osm" in it:
                polys = polygons_of(by_id[it["osm"]].geom)
            else:
                polys = [fr.rect(it["s"], it.get("t", 0.0), it["len"], it["wid"], it.get("rot", 0.0))]
            out["ground"].setdefault(it["kind"], []).extend(polys)
            if it.get("lines"):
                for p in polys:
                    out["markings"].append(p.exterior.buffer(0.08).intersection(p))
                    # línea media transversal
                    cx, cz = fr.at(it["s"], it.get("t", 0.0))
                    half = it["wid"] / 2
                    mid = LineString([(cx - fr.perp[0] * half, cz - fr.perp[1] * half),
                                      (cx + fr.perp[0] * half, cz + fr.perp[1] * half)])
                    out["markings"].append(mid.buffer(0.08).intersection(p))
        elif ty == "palm":
            x, z = fr.at(it["s"], it["t"])
            out["trees"].append((x, z, "palm"))
        elif ty == "walk_loop":
            ring = area.buffer(-it["inset"]).exterior
            # recorta la parte que va de s0 a s1 (los puntos del anillo con s en rango)
            band = fr.rect((it["s0"] + it["s1"]) / 2, 0.0, (it["s1"] - it["s0"]) * fr.length, fr.width * 2)
            path = ring.intersection(band).buffer(it["width"] / 2, cap_style="flat")
            out["ground"].setdefault("walkway", []).append(path)
        elif ty == "steps":
            a = fr.at(it["s0"], it["t"])
            b = fr.at(it["s1"], it["t"])
            out["props"].append({"type": "steps", "a": [round(a[0], 2), round(a[1], 2)], "b": [round(b[0], 2), round(b[1], 2)],
                                 "count": it["count"], "depth": it["depth"], "rise": it["rise"],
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
