from shapely.geometry import LineString, Point, Polygon

import landmarks
import roads
import streets
from osm import Feature


def test_frame_north_is_s0_and_east_is_positive_t():
    area = Polygon([(-10, -100), (10, -100), (10, 100), (-10, 100)])
    fr = landmarks.Frame(area)
    assert fr.at(0.0, 0.0)[1] < fr.at(1.0, 0.0)[1]
    e = fr.at(0.5, 1.0)
    assert abs(e[0] - 10) < 1e-6


def test_resolve_places_props_inside_area():
    area = Polygon([(-30, -200), (30, -200), (30, 200), (-30, 200)])
    feats = [Feature("way/1", {"leisure": "park"}, area)]
    spec = {"frame_area": "way/1", "items": [
        {"type": "water_tower", "s": 0.5, "t": 0.0, "h": 6},
        {"type": "ground", "kind": "dirt", "s": 0.2, "t": 0, "len": 40, "wid": 30, "lines": True},
        {"type": "walk_loop", "s0": 0.5, "s1": 0.95, "inset": 3, "width": 3}]}
    r = landmarks.resolve(spec, feats)
    p = r["props"][0]
    assert abs(p["pos"][0]) < 1e-6 and abs(p["pos"][1]) < 1e-6
    assert r["ground"]["dirt"][0].area > 1000
    assert r["markings"]
    assert r["ground"]["walkway"][0].area > 100


def test_short_names():
    assert roads.short_name("Ruta Provincial E-57 - Av. Sáenz Peña") == "Av. Sáenz Peña"
    assert roads.short_name("Ruta Provincial E-57") == "Ruta E-57"


def test_corner_sign_outside_road():
    a = Feature("way/1", {"highway": "residential", "name": "A"}, LineString([(-50, 0), (0, 0), (50, 0)]), [1, 2, 3])
    b = Feature("way/2", {"highway": "residential", "name": "B"}, LineString([(0, -50), (0, 0)]), [4, 2])
    road = roads.build_surfaces([a, b])["road"]
    s = streets.corner_signs([a, b], road, 100)
    assert len(s) == 1
    assert not road.contains(Point(s[0]["pos"]))
    assert {bl["text"] for bl in s[0]["blades"]} == {"A", "B"}
