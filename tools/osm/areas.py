"""Suelos (parques, canchas, agua, estacionamientos) y zonas donde no se inventan edificios."""
from __future__ import annotations

from shapely.geometry import Polygon
from shapely.ops import unary_union

from osm import polygons_of

# Orden = prioridad (el primero tapa a los siguientes).
GROUND_KINDS = ["marking", "water", "rubber", "ladrillo", "lajas", "concrete", "dirt", "gravel", "plaza", "walkway", "pitch", "parking", "forest", "green"]


def ground_kind(tags: dict) -> str | None:
    le, lu, am, na = tags.get("leisure"), tags.get("landuse"), tags.get("amenity"), tags.get("natural")
    if na == "water" or le == "swimming_pool" or am == "fountain":
        return "water"
    if le == "pitch":
        return "pitch"
    if am == "parking":
        return "parking"
    if lu == "forest" or na in ("wood", "scrub"):
        return "forest"
    if le in ("park", "garden", "playground", "recreation_ground", "dog_park") or \
            lu in ("grass", "meadow", "recreation_ground", "village_green", "cemetery") or na == "grassland":
        return "green"
    return None


def is_no_fill_area(tags: dict) -> bool:
    """Áreas donde NO se rellenan casas inventadas."""
    if "building" in tags or "highway" in tags:
        return False
    lu = tags.get("landuse")
    if lu in ("residential", "commercial", "retail"):
        return False
    return any(k in tags for k in ("leisure", "landuse", "amenity", "natural"))


def build_ground(features, extra: dict | None = None) -> dict:
    """extra: {kind: [Polygon]} de hitos manuales (tienen prioridad según GROUND_KINDS)."""
    by_kind: dict[str, list] = {k: [] for k in GROUND_KINDS}
    for k, polys in (extra or {}).items():
        by_kind[k].extend(polys)
    no_fill = []
    for f in features:
        if not isinstance(f.geom, Polygon) and not hasattr(f.geom, "geoms"):
            continue
        polys = polygons_of(f.geom)
        if not polys:
            continue
        k = ground_kind(f.tags)
        if k:
            by_kind[k].extend(polys)
        if f.tags.get("leisure") == "track":
            # pista para caminar: se dibuja el anillo de 3 m del borde, no el óvalo lleno
            by_kind["walkway"].extend(p.difference(p.buffer(-3.0)) for p in polys)
        if is_no_fill_area(f.tags):
            no_fill.extend(polys)
    out = {}
    covered = None
    for k in GROUND_KINDS:
        g = unary_union(by_kind[k]) if by_kind[k] else Polygon()
        if covered is not None and not g.is_empty:
            g = g.difference(covered)
        out[k] = g
        covered = g if covered is None else unary_union([covered, g])
    out["_no_fill"] = unary_union(no_fill) if no_fill else Polygon()
    return out
