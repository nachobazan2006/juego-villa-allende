"""Lectura de OSM crudo (JSON de Overpass) a geometrías shapely en metros locales."""
from __future__ import annotations

from dataclasses import dataclass, field

from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import polygonize, unary_union

from zone import Projector


@dataclass
class Feature:
    osm_id: str            # "way/123", "relation/9", "node/5"
    tags: dict
    geom: object           # shapely geometry (metros locales)
    node_ids: list = field(default_factory=list)  # sólo para ways


def parse(data: dict, proj: Projector) -> list[Feature]:
    nodes: dict[int, tuple[float, float]] = {}
    ways: dict[int, dict] = {}
    rels: list[dict] = []
    for e in data["elements"]:
        if e["type"] == "node":
            nodes[e["id"]] = proj.to_xz(e["lat"], e["lon"])
        elif e["type"] == "way":
            ways[e["id"]] = e
        elif e["type"] == "relation":
            rels.append(e)

    feats: list[Feature] = []
    for e in data["elements"]:
        if e["type"] == "node" and e.get("tags"):
            feats.append(Feature(f"node/{e['id']}", e["tags"], Point(nodes[e["id"]])))

    member_ways: set[int] = set()
    for r in rels:
        tags = r.get("tags", {})
        if tags.get("type") != "multipolygon":
            continue
        outers, inners = [], []
        for m in r.get("members", []):
            if m["type"] != "way" or m["ref"] not in ways:
                continue
            pts = [nodes[n] for n in ways[m["ref"]]["nodes"] if n in nodes]
            if len(pts) < 2:
                continue
            (inners if m.get("role") == "inner" else outers).append(LineString(pts))
            member_ways.add(m["ref"])
        outer = unary_union(list(polygonize(outers)))
        if outer.is_empty:
            continue
        if inners:
            outer = outer.difference(unary_union(list(polygonize(inners))))
        feats.append(Feature(f"relation/{r['id']}", tags, outer))

    for wid, w in ways.items():
        tags = w.get("tags")
        if not tags:
            continue
        ids = [n for n in w["nodes"] if n in nodes]
        pts = [nodes[n] for n in ids]
        if len(pts) < 2:
            continue
        closed = ids[0] == ids[-1] and len(ids) >= 4
        is_line = "highway" in tags and tags.get("area") != "yes"
        if closed and not is_line:
            poly = Polygon(pts)
            if not poly.is_valid:
                poly = poly.buffer(0)
            geom = poly
        else:
            geom = LineString(pts)
        feats.append(Feature(f"way/{wid}", tags, geom, ids))
    return feats


def polygons_of(geom) -> list[Polygon]:
    if geom.is_empty:
        return []
    if isinstance(geom, Polygon):
        return [geom]
    if isinstance(geom, MultiPolygon):
        return list(geom.geoms)
    if hasattr(geom, "geoms"):
        out = []
        for g in geom.geoms:
            out.extend(polygons_of(g))
        return out
    return []
