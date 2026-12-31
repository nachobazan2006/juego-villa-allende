"""Estado de las calles (decisión 101): la tabla está completa y lo dibujado respeta el relevamiento."""
import json
import math
from pathlib import Path

import pytest
from shapely.geometry import LineString, Polygon, box

import calzada as cz

ROOT = Path(__file__).resolve().parents[3]
SPEC = cz.load(ROOT / "data/corrections/polideportivo/calzada.json")
CELLS = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "game/generated/polideportivo").glob("cell_*.json"))]


def _detalle(*names):
    """Triángulos de esos detalles en coordenadas de zona."""
    for c in CELLS:
        cx, cz_ = c["center"]
        for name, t in c.get("calzada", {}).get("detalle", []):
            if name in names:
                for i in range(0, len(t), 12):
                    yield name, [(t[i + k] + cx, t[i + k + 1] + cz_) for k in (0, 4, 8)]


def test_tabla_completa():
    ids = [t["id"] for t in SPEC["tramos"]]
    assert ids == [f"{k:02d}" for k in range(1, 54)]
    for t in SPEC["tramos"]:
        assert {"surface", "wearProfile", "markings", "localDefects", "speedCalming", "evidence", "sourceDate"} <= t.keys()
        assert t["estado"] in ("aplicado", "parcial", "pendiente")
        if t["estado"] == "pendiente" or t["wearProfile"]["perfil"] == "P":
            assert t["estado"] == "pendiente"
            assert not (t["surface"] or t["markings"] or t["localDefects"] or t["speedCalming"]), t["id"]


def test_una_sola_lomada():
    assert [s["id"] for t in SPEC["tramos"] for s in t["speedCalming"]] == ["L01"]
    assert sum(len(c.get("calzada", {}).get("lomada", [])) for c in CELLS) == 1


def test_doble_amarilla_solo_en_rio_786():
    tris = list(_detalle("linea_amarilla"))
    assert tris
    for _, p in tris:
        x, z = p[0]
        rio = 340 < x < 440 and 785 < z < 910
        senda = 0 < x < 21 and 84 < z < 100          # filetes de la senda junto a Betos
        assert rio or senda, (x, z)


def test_detalles_sobre_la_calzada():
    """Nada pintado ni agrietado arriba de una vereda, un cantero o el pasto."""
    for c in CELLS:
        det = c.get("calzada", {}).get("detalle", [])
        if not det:
            continue
        firme = [Polygon([(t[i], t[i + 1]), (t[i + 2], t[i + 3]), (t[i + 4], t[i + 5])])
                 for k, t in c["ground"].items() if k in cz.VEREDAS + ("green", "base", "yellow") for i in range(0, len(t), 6)]
        from shapely.strtree import STRtree
        tree = STRtree(firme)
        half = box(-125, -125, 125, 125)
        for name, t in det:
            for i in range(0, len(t), 12):
                p = Polygon([(t[i + k], t[i + k + 1]) for k in (0, 4, 8)]).intersection(half)
                over = sum(p.intersection(firme[j]).area for j in tree.query(p))
                assert over < 0.12, (name, c["cell"], t[i], t[i + 1], over)


def test_sin_rayitas_de_vereda_en_la_calle():
    """Las ranuras entre materiales no las tapa la vereda (dejaba un cordón cruzando la avenida)."""
    for c in CELLS:
        if not any(c["ground"].get(k) for k in cz.SUELOS):
            continue
        for k in cz.VEREDAS:
            t = c["ground"].get(k, [])
            for i in range(0, len(t), 6):
                p = Polygon([(t[i + j], t[i + j + 1]) for j in (0, 2, 4)])
                largo = p.length / 2
                if largo > 8 and p.area / largo < 0.03:
                    cerca = p.buffer(0.5).intersection(box(-125, -125, 125, 125))      # la rayita puede caer en el borde de la celda
                    road = sum(cerca.intersection(Polygon([(q[n], q[n + 1]), (q[n + 2], q[n + 3]), (q[n + 4], q[n + 5])])).area
                               for s in cz.SUELOS for q in [c["ground"].get(s, [])] for n in range(0, len(q), 6))
                    assert road < cerca.area * 0.75, (c["cell"], k, t[i:i + 6])


def test_tira_no_se_sale_del_periodo():
    dib = cz.Dibujo(box(-50, -50, 50, 50))
    dib.tira("junta", LineString([(-20, 0), (0, 3), (17, -4)]), -0.2, 0.2, 1.3)
    tris = dib.tris["junta"]
    assert tris and all(-1e-6 <= q[2] <= 1 + 1e-6 and -1e-6 <= q[3] <= 1 + 1e-6 for p in tris for q in p)
    assert all(max(q[2] for q in p) - min(q[2] for q in p) > 1e-4 for p in tris)
    assert math.isclose(sum(Polygon([q[:2] for q in p]).area for p in tris), 0.4 * LineString([(-20, 0), (0, 3), (17, -4)]).length, rel_tol=0.05)


def test_calle_inexistente_avisa():
    with pytest.raises(ValueError):
        cz.eje({}, {"vias": ["1"]})
