"""Punta norte del Poli: retoques sobre la maqueta."""
import json
import math

import pytest
from shapely.geometry import LineString, Point, Polygon

import build as B
import landmarks as lmk
import maqueta as mq
import osm
import punta_norte as pn
import roads
from zone import ROOT, Projector, load_zone


@pytest.fixture(scope="module")
def tip():
    zone = load_zone("polideportivo")
    raw = ROOT / "data/raw/polideportivo"
    meta = json.loads((raw / "meta.json").read_text("utf-8"))
    data = json.loads((raw / meta["file"]).read_text("utf-8"))
    corr = B.cor.load(ROOT / "data/corrections/polideportivo/corrections.json")
    feats = osm.parse(data, Projector(zone["center_lat"], zone["center_lon"]))
    sf = roads.build_surfaces(B.cor.apply_to_features(feats, corr))
    paved = sf["road"].union(sf["sidewalk"])
    spec = mq.load(ROOT / "data/corrections/polideportivo/maqueta.json")
    park = next(osm.polygons_of(f.geom)[0] for f in feats if f.osm_id == spec["predio"])
    m = mq.resolve(spec, zone, park, paved)
    fr = lmk.Frame(park)
    r = pn.apply(pn.load(ROOT / "data/corrections/polideportivo/punta_norte.json"), fr, m, park, paved, sf["road"], sf["sidewalk"])
    return fr, m, r, sf


def _pista(m):
    g = max((f[0] for f in m["flat"] if f[2] == "tierra_clara"), key=lambda q: q.convex_hull.area)
    line = next(f[0] for f in m["flat"] if f[3] == "#f2efe6")
    return g.union(line.buffer(0.02)).buffer(0.1).buffer(-0.1)


def test_nada_sobre_la_calzada(tip):
    _, _, r, sf = tip
    for s in r["solid"]:
        assert s.intersection(sf["road"]).area < 1e-6
    for x, z, _ in r["trees"]:
        assert not sf["road"].union(sf["sidewalk"]).buffer(0.2).contains(Point(x, z))


def test_arboles_no_tocan_muros_ni_pista(tip):
    _, m, r, _ = tip
    track = _pista(m)
    for x, z, ty in r["trees"]:
        if ty == "ramificado":
            assert min(Point(x, z).distance(s) for s in r["solid"]) > 0.3
            assert not track.contains(Point(x, z))


def test_se_entra_caminando(tip):
    fr, m, r, _ = tip
    at = lambda X, t: fr.at(X / fr.length, t / (fr.width / 2))
    walls = r["solid"] + B.walk.oriented_boxes(m["boxes"])
    for way in ([(66.8, -34.0), (66.8, -26.0), (60.0, -10.0)], [(46.8, -33.5), (46.8, -29.5), (48.0, -26.0), (55.0, -15.0)]):
        body = LineString([at(*p) for p in way]).buffer(0.35)
        assert not any(body.intersects(w) for w in walls)


def test_pista_suave(tip):
    _, m, _, _ = tip
    cs = list(max(osm.polygons_of(_pista(m)), key=lambda q: Polygon(q.exterior).area).exterior.simplify(0.1).coords)
    for a, b, c in zip(cs, cs[1:], cs[2:]):
        d = abs(math.degrees(math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]))) % 360
        assert min(d, 360 - d) < 25


def test_terrazas_sin_arboles_encima_y_pista_libre(tip):
    fr, m, r, _ = tip
    tiers = [b for b in B.walk.oriented_boxes(m["boxes"]) if b.centroid.distance(LineString([fr.at(80 / fr.length, -30.5 / (fr.width / 2)), fr.at(166 / fr.length, -30.5 / (fr.width / 2))])) < 2]
    assert len(tiers) > 30
    for x, z, ty in [(t[0], t[1], t[2]) for t in m["trees"]] + r["trees"]:
        if ty != "bush":
            assert min(Point(x, z).distance(b) for b in tiers) > 0.4
    free = r["track"].difference(B.unary_union(tiers))
    for x in range(84, 134, 5):         # la pista queda pasable al pie de las terrazas
        across = LineString([fr.at(x / fr.length, t / (fr.width / 2)) for t in (-33, -18)])
        assert free.intersection(across).length > 3.5
    marks = json.loads((ROOT / "data/corrections/polideportivo/landmarks.json").read_text("utf-8"))
    assert not [i for i in marks["items"] if i["type"] == "steps"]


def test_asientos(tip):
    fr, m, _, _ = tip
    g = [fr.at(x / fr.length, -26.5 / (fr.width / 2)) for x in range(78, 168, 3)]
    s = pn.seats(pn.load(ROOT / "data/corrections/polideportivo/punta_norte.json"), fr, m["boxes"], {"p": [c for p in g for c in p]}, Point(0, 0).buffer(0.01))
    assert len(s["p"]) > 150
    assert {p[3] for p in s["p"]} == {0.45, 0.35, 0.4}
    walls = B.walk.oriented_boxes(m["boxes"])
    assert all(not any(Point(p[4], p[5]).buffer(0.3).intersects(w) for w in walls) for p in s["p"])


def test_gradas_se_cortan():
    cut = Polygon([(0, -1), (10, -1), (10, 1), (0, 1)])
    out = pn.steps([{"type": "steps", "a": [0, 0], "b": [30, 0]}, {"type": "bench"}], cut)
    assert out[0]["a"] == [10.0, 0.0] and out[0]["b"] == [30.0, 0.0] and out[1]["type"] == "bench"
