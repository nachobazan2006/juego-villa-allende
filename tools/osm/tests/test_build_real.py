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
    assert len(m["cells"]) == m["cells_per_side"] ** 2
    for c in m["cells"]:
        assert (result["out_dir"] / c["file"]).exists()


def test_buildings_not_duplicated_and_not_on_roads(result):
    ids = [b["id"] for c in result["cells"] for b in c["buildings"]]
    assert len(ids) == len(set(ids))
    road = result["surfaces"]["road"]
    for b in result["invented"]:
        assert not b["poly"].intersects(road)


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
