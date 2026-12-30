"""Prueba de punta a punta sobre la descarga real, escribiendo a una carpeta temporal."""
import json
import shutil

import pytest

import build
from zone import ROOT


@pytest.fixture(scope="module")
def result(tmp_path_factory):
    out = tmp_path_factory.mktemp("gen")
    return build.build("polideportivo", out_root=out)


def test_all_cells_written(result):
    m = result["manifest"]
    n = m["cells_per_side"]
    ids = [tuple(c["cell"]) for c in m["cells"]]
    assert len(ids) == len(set(ids))
    assert {(i, j) for i in range(n) for j in range(n)} <= set(ids)      # la franja del recorrido suma, no reemplaza
    for c in m["cells"]:
        assert (result["out_dir"] / c["file"]).exists()


def test_buildings_not_duplicated_and_not_on_roads(result):
    ids = [b["id"] for c in result["cells"] for b in c["buildings"]]
    assert len(ids) == len(set(ids))
    road = result["surfaces"]["road"]
    for b in result["invented"]:
        assert not b["poly"].intersects(road)


def test_road_trip_has_lanes_both_ways(result):
    """Del Poli se llega al VAS, a la costanera y a Goycoechea por los carriles, y se vuelve; largo parecido al real."""
    import heapq
    import math
    lanes = result["manifest"]["traffic"]["lanes"]
    pts = [list(zip(l["p"][::2], l["p"][1::2])) for l in lanes]
    size = [sum(math.dist(a, b) for a, b in zip(p, p[1:])) for p in pts]

    def near(x, z):
        return min(range(len(pts)), key=lambda k: min(math.dist(q, (x, z)) for q in pts[k]))

    def trip(a, b):
        best, todo = {a: 0.0}, [(0.0, a)]
        while todo:
            d, k = heapq.heappop(todo)
            if k == b:
                return d
            for n in lanes[k]["to"]:
                e = d + size[n] + math.dist(pts[k][-1], pts[n][0])
                if e < best.get(n, 1e9):
                    best[n] = e
                    heapq.heappush(todo, (e, n))
        return None

    home = near(-30, 2)
    for name, x, z, top in (("vas", 1560, 1245, 3500), ("costanera", 230, 680, 1800), ("goycoechea", 350, 1040, 2500)):
        there = near(x, z)
        go, back = trip(home, there), trip(there, home)
        print(name, go, back)
        assert go and back and go < top and back < top


def test_nothing_solid_on_the_lanes(result):
    from shapely.geometry import LineString, Polygon
    from shapely.strtree import STRtree
    solid = []
    for c in result["cells"]:
        cx, cz = c["center"]
        solid += [LineString([(q[0] + cx, q[1] + cz) for q in p["ring"]]) for p in c["props"] if p["type"] == "strip" and "choca_h" in p]
        for b in c["buildings"]:
            if b["kind"] != "roof":
                r = b["ring"]
                solid.append(Polygon([(r[k] + cx, r[k + 1] + cz) for k in range(0, len(r), 2)]))
    tree = STRtree(solid)
    for l in result["manifest"]["traffic"]["lanes"]:
        line = LineString(list(zip(l["p"][::2], l["p"][1::2]))).buffer(0.95)
        assert not any(solid[k].intersects(line) for k in tree.query(line)), l["p"][:2]


def test_roundabouts_leave_the_lanes_free(result):
    """Rotondas calcadas a mano: ni canteros, ni árboles, ni objetos con choque sobre los carriles."""
    import math
    from shapely.geometry import LineString, Point, Polygon
    from shapely.ops import unary_union
    zone = Polygon([(445, 1125), (480, 1040), (555, 1030), (630, 1055), (630, 1145), (528, 1220), (480, 1200)])
    lanes = unary_union([LineString(list(zip(l["p"][::2], l["p"][1::2]))).buffer(0.95) for l in result["manifest"]["traffic"]["lanes"]]).intersection(zone)
    assert lanes.area > 500          # que el recorte tenga carriles de verdad
    bad = []
    for c in result["cells"]:
        cx, cz = c["center"]
        for k in ("green", "plaza", "ladrillo", "concrete"):
            t = c["ground"].get(k, [])
            for i in range(0, len(t), 6):
                q = Polygon([(t[i] + cx, t[i + 1] + cz), (t[i + 2] + cx, t[i + 3] + cz), (t[i + 4] + cx, t[i + 5] + cz)])
                if q.intersection(lanes).area > 0.3:
                    bad.append((k, q.centroid.coords[0]))
        for ty, t in c["trees"].items():
            bad += [(ty, t[i] + cx, t[i + 1] + cz) for i in range(0, len(t), 2) if lanes.buffer(0.3).contains(Point(t[i] + cx, t[i + 1] + cz))]
        for p in c["props"]:
            if p["type"] != "piezas":
                continue
            f = (math.cos(p["yaw"]), math.sin(p["yaw"]))
            for v in p["p"]:
                if v[0] == "choca":
                    (x, _, z), (sx, _, sz) = v[1], v[2]
                    q = [(x + a * sx / 2, z + b * sz / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    if Polygon([(p["pos"][0] + cx + a * f[1] + b * f[0], p["pos"][1] + cz - a * f[0] + b * f[1]) for a, b in q]).intersects(lanes):
                        bad.append(("choca", p["pos"][0] + cx, p["pos"][1] + cz))
    assert not bad, bad[:8]


def test_graph_is_connected_enough(result):
    g = result["graph"]
    adj = {n: set() for n in g["nodes"]}
    for a, b in g["edges"]:
        adj[a].add(b)
        adj[b].add(a)
    start = next(iter(adj))
    seen, stack = {start}, [start]
    while stack:
        for n in adj[stack.pop()]:
            if n not in seen:
                seen.add(n)
                stack.append(n)
    # el componente principal debe tener la mayoría de los nodos
    biggest = max(len(seen), 1)
    assert biggest / len(adj) > 0.3


def test_regeneration_never_touches_corrections(tmp_path):
    corr = ROOT / "data" / "corrections" / "polideportivo" / "corrections.json"
    before = corr.read_bytes()
    build.build("polideportivo", out_root=tmp_path)
    build.build("polideportivo", out_root=tmp_path)
    assert corr.read_bytes() == before


def test_corrections_override_and_remove(tmp_path):
    # copia mínima del proyecto con una corrección
    root = tmp_path / "proj"
    for sub in ["data/zones", "data/raw/polideportivo", "data/corrections/polideportivo"]:
        (root / sub).mkdir(parents=True)
    shutil.copy(ROOT / "data/zones/polideportivo.json", root / "data/zones/")
    shutil.copy(ROOT / "data/building_types.json", root / "data/")
    for f in (ROOT / "data/raw/polideportivo").iterdir():
        shutil.copy(f, root / "data/raw/polideportivo/")
    base = build.build("polideportivo", root=root, out_root=tmp_path / "g0")
    target = base["osm_buildings"][0]["id"].split("#")[0]
    victim = base["osm_buildings"][1]["id"].split("#")[0]
    (root / "data/corrections/polideportivo/corrections.json").write_text(json.dumps({
        "remove": [victim], "building_overrides": {target: {"height": 42}}}), "utf-8")
    r = build.build("polideportivo", root=root, out_root=tmp_path / "g1")
    hs = {b["id"]: b["h"] for b in r["osm_buildings"]}
    assert hs[target] == 42
    assert victim not in hs
