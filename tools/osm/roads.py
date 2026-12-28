"""Calles: ancho por tipo, calzada unificada (intersecciones por unión), veredas y grafo vial."""
from __future__ import annotations

from shapely.geometry import LineString
from shapely.ops import unary_union

# Ancho total de calzada en metros por tipo de highway. Sin entrada = no se dibuja como calle.
ROAD_WIDTH = {
    "motorway": 14.0, "trunk": 12.0, "primary": 10.0, "secondary": 9.0, "tertiary": 8.0,
    "primary_link": 6.0, "secondary_link": 6.0, "tertiary_link": 6.0,
    "residential": 7.0, "unclassified": 6.5, "living_street": 6.0, "service": 4.5,
    "track": 3.5, "raceway": 6.0,
}
# Caminos peatonales: se dibujan como suelo "path", no van al grafo de autos.
PATH_WIDTH = {"footway": 2.0, "path": 1.8, "pedestrian": 4.0, "cycleway": 2.0, "steps": 2.0}
# Tipos que no entran al grafo de conducción (se dibujan igual).
NOT_IN_GRAPH = {"raceway", "track"}
SIDEWALK_W = 2.5


def road_width(tags: dict) -> float | None:
    hw = tags.get("highway")
    if hw not in ROAD_WIDTH:
        return None
    w = ROAD_WIDTH[hw]
    lanes = tags.get("lanes")
    if lanes:
        try:
            w = max(w, float(lanes.split(";")[0]) * 3.2)
        except ValueError:
            pass
    return w


def is_skipped(tags: dict) -> str | None:
    """Motivo para ignorar una vía en el prototipo, o None."""
    # Terreno plano: los puentes se dibujan a nivel del suelo (si no, quedan huecos en la calle).
    if tags.get("tunnel") not in (None, "no"):
        return "tunel"
    layer = tags.get("layer", "0")
    if layer not in ("0", "") and tags.get("bridge") in (None, "no"):
        return "layer"
    if tags.get("highway") in ("construction", "proposed", "platform", "elevator"):
        return "no_construida"
    return None


def build_surfaces(features) -> dict:
    """Devuelve calzada, vereda y caminos como geometrías sin solapes entre sí."""
    road_bufs, walk_bufs, path_bufs = [], [], []
    for f in features:
        if "highway" not in f.tags or not isinstance(f.geom, LineString):
            continue
        if is_skipped(f.tags):
            continue
        w = road_width(f.tags)
        if w is not None:
            road_bufs.append(f.geom.buffer(w / 2, cap_style="flat", join_style="round"))
            if f.tags["highway"] not in ("service", "track", "raceway"):
                walk_bufs.append(f.geom.buffer(w / 2 + SIDEWALK_W, cap_style="flat", join_style="round"))
            continue
        pw = PATH_WIDTH.get(f.tags["highway"])
        if pw:
            path_bufs.append(f.geom.buffer(pw / 2, cap_style="round"))
    road = unary_union(road_bufs) if road_bufs else LineString().buffer(0)
    # Los extremos planos dejan muescas en las esquinas: un cierre morfológico chico las rellena.
    road = road.buffer(0.6, join_style="round").buffer(-0.6, join_style="round")
    sidewalk = unary_union(walk_bufs).difference(road) if walk_bufs else road.buffer(0).difference(road)
    path = unary_union(path_bufs).difference(road).difference(sidewalk) if path_bufs else sidewalk.difference(sidewalk)
    return {"road": road, "sidewalk": sidewalk, "path": path}


def build_graph(features, half: float) -> dict:
    """Grafo de conducción en coordenadas de zona. Nodos = nodos OSM; aristas = tramos consecutivos."""
    nodes: dict[str, list[float]] = {}
    edges: set[tuple[str, str]] = set()
    names: dict[str, set] = {}
    border: set[str] = set()
    for f in features:
        if not isinstance(f.geom, LineString) or is_skipped(f.tags):
            continue
        hw = f.tags.get("highway")
        if hw not in ROAD_WIDTH or hw in NOT_IN_GRAPH:
            continue
        coords = list(f.geom.coords)
        for a in range(len(coords) - 1):
            pa, pb = coords[a], coords[a + 1]
            ida, idb = str(f.node_ids[a]), str(f.node_ids[a + 1])
            ia, ib = _inside(pa, half), _inside(pb, half)
            if ia != ib:
                inside_id, inside_p = (ida, pa) if ia else (idb, pb)
                border.add(inside_id)
                nodes[inside_id] = [round(inside_p[0], 2), round(inside_p[1], 2)]
            if not (ia and ib):
                continue
            nodes[ida] = [round(pa[0], 2), round(pa[1], 2)]
            nodes[idb] = [round(pb[0], 2), round(pb[1], 2)]
            if ida != idb:
                edges.add((min(ida, idb), max(ida, idb)))
            nm = f.tags.get("name")
            if nm:
                names.setdefault(ida, set()).add(nm)
                names.setdefault(idb, set()).add(nm)
    corners = []
    for nid, ns in names.items():
        if len(ns) >= 2:
            corners.append({"node": nid, "pos": nodes[nid], "streets": sorted(ns)})
    # Nodos que quedaron sueltos (sólo de borde, sin aristas internas) se descartan.
    used = {n for e in edges for n in e}
    nodes = {k: v for k, v in nodes.items() if k in used}
    return {"nodes": nodes, "edges": sorted(edges), "corners": corners, "border": sorted(border & used)}


def _inside(p, half: float) -> bool:
    return -half <= p[0] <= half and -half <= p[1] <= half
