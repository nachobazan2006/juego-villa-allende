"""Nada sólido sobre calles, veredas ni senderos (lee el mapa generado que usa el juego)."""
import json
from pathlib import Path

import pytest
from shapely.affinity import rotate, translate
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep

CELLS = sorted((Path(__file__).resolve().parents[3] / "game" / "generated" / "polideportivo").glob("cell_*.json"))


def _area(t):
    return unary_union([Polygon([(t[i], t[i + 1]), (t[i + 2], t[i + 3]), (t[i + 4], t[i + 5])]).buffer(0.01) for i in range(0, len(t) - 5, 6)])


@pytest.mark.parametrize("path", CELLS, ids=lambda p: p.stem)
def test_calles_libres(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    road, walk, path_ = (_area(d["ground"].get(k, [])) for k in ("road", "sidewalk", "path"))
    walk = unary_union([walk] + [_area(d["ground"].get(k, [])) for k in ("vereda_cemento", "vereda_vieja", "vereda_tierra")])
    road = unary_union([road] + [_area(t) for k, t in d["ground"].items() if k == "cuneta" or (k.startswith("road_") and k != "road_adoquin")])   # el adoquín es playa de estacionamiento, con árboles
    paved = unary_union([road, walk, path_])
    for b in d["buildings"]:
        p = Polygon(list(zip(b["ring"][::2], b["ring"][1::2]))).buffer(0)
        # un techo de surtidores sí puede cubrir su carril de servicio, pero no una vereda
        assert p.intersection(walk if b["kind"] == "roof" else paved).area < 0.5, b["id"]
        if b["kind"] in ("fachada", "roof"):
            continue        # tienen su propia colisión
        for c in b.get("solids") or [b["box"][:4]]:
            q = translate(rotate(box(-c[2] / 2, -c[3] / 2, c[2] / 2, c[3] / 2), b["box"][4], origin=(0, 0), use_radians=True), c[0], c[1])
            assert q.intersection(paved).area < 3.0, ("pared invisible sobre la calle", b["id"])
    soft = prep(unary_union([road, path_]))
    side = prep(walk)
    for ty, xy in d["trees"].items():
        for x, z in zip(xy[::2], xy[1::2]):
            assert not soft.contains(Point(x, z)), (ty, x, z)
            if ty not in ("street", "lamp", "palm", "jacaranda", "crespon", "tipa", "ramificado",
                          "farol", "paraiso", "ligustro", "aguaribay", "pindo"):    # arbolado y postes de vereda
                assert not side.contains(Point(x, z)), (ty, x, z)


def test_paso_angosto_marcado_en_las_dos_manos():
    """Si sólo lo sabe el que se corre, los que vienen de frente chocan."""
    import traffic
    zone = json.loads((CELLS[0].parent / "zone.json").read_text(encoding="utf-8"))
    lanes = [{"p": list(zip(v["p"][::2], v["p"][1::2])), "n": list(v["n"])} for v in zone["traffic"]["lanes"]]
    traffic._share(lanes)
    faltan = [k for k, v in enumerate(lanes) if v["n"] != zone["traffic"]["lanes"][k]["n"]]
    assert not faltan, faltan[:10]
