from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import buildings as b

TYPES = {"default": [3.5, 6.5], "house": [3.5, 6.5], "apartments": [9, 18], "invented": [3, 7],
         "levels_m": 3.0, "roof_extra_m": 1.0}


def test_height_priority_height_then_levels_then_default():
    assert b.building_height("way/1", {"building": "yes", "height": "12 m", "building:levels": "2"}, TYPES) == (12.0, "height")
    assert b.building_height("way/1", {"building": "yes", "building:levels": "3"}, TYPES) == (10.0, "levels")
    h, src = b.building_height("way/1", {"building": "apartments"}, TYPES)
    assert src == "default" and 9 <= h <= 18


def test_height_is_deterministic():
    assert b.building_height("way/77", {"building": "yes"}, TYPES) == b.building_height("way/77", {"building": "yes"}, TYPES)


def test_fill_respects_blocked_and_existing():
    zone = box(-100, -100, 100, 100)
    road = box(-100, -4, 100, 4)
    existing = [{"id": "way/1", "poly": box(10, 10, 20, 20)}]
    inv = b.fill_blocks(zone, road, existing, TYPES, seed=1)
    assert len(inv) > 10
    occ = existing[0]["poly"]
    for h in inv:
        assert h["invented"] is True
        assert not h["poly"].intersects(road)
        assert not h["poly"].intersects(occ)
        assert zone.contains(h["poly"])
    u = unary_union([h["poly"] for h in inv])
    assert abs(u.area - sum(h["poly"].area for h in inv)) < 1e-6  # sin solapes entre inventados


def test_fill_is_deterministic():
    zone = box(0, 0, 80, 80)
    a = b.fill_blocks(zone, Polygon(), [], TYPES, seed=3)
    c = b.fill_blocks(zone, Polygon(), [], TYPES, seed=3)
    assert [x["poly"].wkt for x in a] == [x["poly"].wkt for x in c]
