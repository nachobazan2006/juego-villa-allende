"""Plano del minimapa: lugares bien cargados, nombres de calles derechos."""
import math
from pathlib import Path

from shapely.geometry import LineString, box

import mapa
from osm import Feature

RAIZ = Path(__file__).resolve().parents[3]


def test_lugares():
    ls = mapa.lugares(RAIZ / "data" / "corrections" / "polideportivo" / "mapa.json")
    assert len({q[0] for q in ls}) == len(ls) > 10
    assert {q[3] for q in ls} <= {"comida", "compras", "nafta", "servicio", "deporte", "casa"}


def test_calles_se_leen_derechas():
    fs = [Feature("way/1", {"highway": "residential", "name": "A"}, LineString([(300, 0), (0, 10)])),
          Feature("way/2", {"highway": "residential", "name": "corta"}, LineString([(0, 0), (20, 0)]))]
    out = mapa.calles(fs, box(-10, -10, 200, 50))
    assert [q[0] for q in out] == ["A"]
    assert abs(out[0][3]) < math.pi / 2 and out[0][1] == 100.0
