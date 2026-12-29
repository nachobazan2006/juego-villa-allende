from pathlib import Path
from shapely.geometry import LineString, Point

import roads
from osm import Feature


def street(oid, coords, hw="residential", **tags):
    return Feature(oid, {"highway": hw, **tags}, LineString(coords), list(range(len(coords))))


def test_cross_intersection_is_one_polygon_without_overlap():
    f = [street("way/1", [(-50, 0), (50, 0)]), street("way/2", [(0, -50), (0, 50)])]
    s = roads.build_surfaces(f)
    assert s["road"].geom_type == "Polygon"
    w = roads.ROAD_WIDTH["residential"]
    expected = 2 * 100 * w - w * w  # dos franjas menos el cuadrado compartido
    assert abs(s["road"].area - expected) / expected < 0.02
    assert s["road"].contains(Point(0, 0))
    assert s["sidewalk"].intersection(s["road"]).area < 1e-6


def test_t_junction_has_no_notch():
    f = [street("way/1", [(-50, 0), (50, 0)]), street("way/2", [(0, 0), (0, 50)])]
    s = roads.build_surfaces(f)
    # el punto en la unión de la T debe ser calzada
    assert s["road"].contains(Point(0, 3.4))
    assert s["road"].contains(Point(3.0, 3.0))


def test_bridge_drawn_tunnel_skipped():
    assert roads.is_skipped({"highway": "secondary", "bridge": "yes", "layer": "1"}) is None
    assert roads.is_skipped({"highway": "secondary", "tunnel": "culvert", "layer": "-1"}) == "tunel"


def test_lanes_widen_road():
    assert roads.road_width({"highway": "residential", "lanes": "4"}) == 4 * 3.2
    assert roads.road_width({"highway": "footway"}) is None


def test_graph_shared_nodes_and_named_corners():
    a = Feature("way/1", {"highway": "residential", "name": "A"}, LineString([(-10, 0), (0, 0), (10, 0)]), [1, 2, 3])
    b = Feature("way/2", {"highway": "residential", "name": "B"}, LineString([(0, -10), (0, 0)]), [4, 2])
    g = roads.build_graph([a, b], 100)
    assert set(g["nodes"]) == {"1", "2", "3", "4"}
    assert len(g["edges"]) == 3
    assert [c["node"] for c in g["corners"]] == ["2"]


def test_border_nodes_marked():
    a = Feature("way/1", {"highway": "residential"}, LineString([(-10, 0), (50, 0), (150, 0)]), [1, 2, 3])
    g = roads.build_graph([a], 100)
    assert g["border"] == ["2"]
    assert "3" not in g["nodes"]


def test_width_tag_wins():
    assert roads.road_width({"highway": "secondary", "lanes": "2", "width": "14"}) == 14.0
    assert roads.road_width({"highway": "secondary", "width": "ancho"}) == 9.0


def test_way_shift_keeps_ends_and_moves_middle():
    import corrections as cor
    from osm import Feature
    from shapely.geometry import LineString
    f = Feature("way/1", {"highway": "secondary"}, LineString([(0, 0), (50, 0), (100, 0), (150, 0), (200, 0)]))
    corr = cor.load(Path("no_existe.json"))
    corr["way_shifts"] = {"way/1": {"shift_m": [0, -4], "taper_m": 40}}
    corr["tag_overrides"] = {"way/1": {"width": 14}}
    (g,) = cor.apply_to_features([f], corr)
    cs = list(g.geom.coords)
    assert cs[0] == (0, 0) and cs[-1] == (200, 0)
    assert cs[2] == (100, -4)
    assert g.tags["width"] == "14" and f.tags.get("width") is None
