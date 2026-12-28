"""Aplica correcciones manuales (data/corrections/<zona>/corrections.json). Sólo lee; nunca escribe."""
from __future__ import annotations

import json
from pathlib import Path

from shapely.geometry import Polygon

from zone import Projector

EMPTY = {"remove": [], "building_overrides": {}, "add_buildings": [], "no_fill_areas": []}


def load(path: Path) -> dict:
    if not path.exists():
        return dict(EMPTY)
    d = json.loads(path.read_text(encoding="utf-8"))
    out = dict(EMPTY)
    out.update({k: v for k, v in d.items() if not k.startswith("_")})
    return out


def apply_to_features(features, corr: dict):
    rm = set(corr["remove"])
    return [f for f in features if f.osm_id not in rm]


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
