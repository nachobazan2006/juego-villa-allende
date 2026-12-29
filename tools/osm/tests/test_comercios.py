from pathlib import Path

from shapely.geometry import Polygon

import comercios
from osm import Feature

ROOT = Path(__file__).resolve().parents[3]


def _area():
    return [Feature("way/1", {"leisure": "park"}, Polygon([(-30, -200), (30, -200), (30, 200), (-30, 200)]))]


def test_locales_fill_the_front_and_follow_the_line():
    spec = {"frame_area": "way/1", "linea_m": 50.0, "reemplaza_osm": ["node/9"], "edificios": [
        {"id": "a", "s0": 0.60, "s1": 0.50, "fondo": 12, "h": 6, "pared": "#ffffff",
         "locales": [{"w": 3, "frente": "vidriera"}, {"w": 7, "frente": "cortina"}]}]}
    r = comercios.resolve(spec, _area())
    b = r["buildings"][0]
    fa = b["facade"]
    length = ((fa["b"][0] - fa["a"][0]) ** 2 + (fa["b"][1] - fa["a"][1]) ** 2) ** 0.5
    assert abs(length - 40.0) < 0.5                     # 0.1 del largo del predio (400 m)
    locs = fa["locales"]
    assert locs[0]["u0"] == 0 and abs(locs[-1]["u1"] - length) < 0.05
    assert abs((locs[0]["u1"] - locs[0]["u0"]) / length - 0.3) < 0.01   # proporciones respetadas
    assert all(x < -49 for x, _ in [fa["a"], fa["b"]])                  # sobre la línea, al oeste
    assert "node/9" in r["replaces"]
    assert r["zone"].contains(b["poly"].representative_point())


def test_patio_sets_building_back_and_adds_props():
    spec = {"frame_area": "way/1", "linea_m": 50.0, "edificios": [
        {"id": "p", "s0": 0.6, "s1": 0.5, "fondo": 14, "h": 5, "pared": "#888888",
         "patio": {"fondo": 6, "mesas": 3, "arboles": 2, "kiosco": True},
         "locales": [{"w": 5, "frente": "patio"}, {"w": 5, "frente": "vidriera"}]}]}
    r = comercios.resolve(spec, _area())
    locs = r["buildings"][0]["facade"]["locales"]
    assert locs[0]["retiro"] == 6 and locs[1].get("retiro", 0) == 0
    types = [p["type"] for p in r["props"]]
    assert types.count("cafe_table") == 3 and "kiosk_hut" in types
    assert len(r["trees"]) == 2


def test_real_file_has_no_overlaps_and_ids_are_unique():
    spec = comercios.load(ROOT / "data/corrections/polideportivo/comercios.json")
    ids = [e["id"] for e in spec["edificios"]]
    assert len(ids) == len(set(ids))
    spans = sorted((min(e["s0"], e["s1"]), max(e["s0"], e["s1"])) for e in spec["edificios"])
    for (a0, a1), (b0, b1) in zip(spans, spans[1:]):
        assert b0 >= a1 - 1e-4, (a0, a1, b0, b1)
