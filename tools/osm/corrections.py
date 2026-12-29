"""Aplica correcciones manuales (data/corrections/<zona>/corrections.json). Sólo lee; nunca escribe."""
from __future__ import annotations

import json
from pathlib import Path

from dataclasses import replace

from shapely.geometry import LineString, Point, Polygon

from zone import Projector

EMPTY = {"remove": [], "building_overrides": {}, "add_buildings": [], "no_fill_areas": [],
         "tag_overrides": {}, "way_shifts": {}}


def load(path: Path) -> dict:
    if not path.exists():
        return dict(EMPTY)
    d = json.loads(path.read_text(encoding="utf-8"))
    out = dict(EMPTY)
    out.update({k: v for k, v in d.items() if not k.startswith("_")})
    return out


def shift_line(line: LineString, dx: float, dz: float, taper_m: float) -> LineString:
    """Corre una vía (dx, dz) metros. Los extremos (cruces con otras vías) quedan fijos y el
    corrimiento crece linealmente en los primeros/últimos `taper_m` metros."""
    total = line.length
    out = []
    for x, z in line.coords:
        d = line.project(Point(x, z))
        w = 1.0 if taper_m <= 0 else max(0.0, min(1.0, min(d, total - d) / taper_m))
        out.append((x + dx * w, z + dz * w))
    return LineString(out)


def apply_to_features(features, corr: dict):
    rm = set(corr["remove"])
    tag_ov = corr.get("tag_overrides", {})
    shifts = corr.get("way_shifts", {})
    out = []
    for f in features:
        if f.osm_id in rm:
            continue
        if f.osm_id in tag_ov:
            f = replace(f, tags={**f.tags, **{k: str(v) for k, v in tag_ov[f.osm_id].items() if not k.startswith("_")}})
        if f.osm_id in shifts and isinstance(f.geom, LineString):
            sh = shifts[f.osm_id]
            f = replace(f, geom=shift_line(f.geom, float(sh["shift_m"][0]), float(sh["shift_m"][1]),
                                           float(sh.get("taper_m", 40.0))))
        out.append(f)
    return out


def apply_to_buildings(buildings: list[dict], corr: dict, proj: Projector) -> list[dict]:
    ov = corr["building_overrides"]
    for b in buildings:
        base_id = b["id"].split("#")[0]
        if base_id in ov:
            o = ov[base_id]
            if "height" in o:
                b["h"], b["h_src"] = float(o["height"]), "correction"
            if "kind" in o:
                b["kind"] = o["kind"]
    for a in corr["add_buildings"]:
        pts = [proj.to_xz(lat, lon) for lat, lon in a["latlon"]]
        buildings.append({"id": a["id"], "kind": a.get("kind", "yes"), "h": float(a.get("height", 5.0)),
                          "h_src": "correction", "invented": False, "poly": Polygon(pts)})
    return buildings


def no_fill_polys(corr: dict, proj: Projector) -> list[Polygon]:
    return [Polygon([proj.to_xz(lat, lon) for lat, lon in a["latlon"]]) for a in corr["no_fill_areas"]]
