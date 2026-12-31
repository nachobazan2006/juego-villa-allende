"""Franja de celdas fuera del cuadrado de la zona, a lo largo de un recorrido (data/corrections/<zona>/recorrido.json).

La zona original se genera igual que siempre; esto suma celdas con sus calles, casas, estacionamientos y arroyo.
"""
from __future__ import annotations

import dataclasses
import json
import math
from pathlib import Path

import shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import polygonize, unary_union

import areas
import buildings as bmod
import calle
import cells as cmod
import clean
import corrections as cor
import landmarks as lmk
import obras_yrigoyen
import osm
import roads
import sector
import streets


def _restar(a, b):
    """a - b. Si GEOS no puede con dos bordes casi pegados, repite redondeando al milímetro."""
    try:
        return a.difference(b)
    except shapely.errors.GEOSException:
        return shapely.difference(shapely.make_valid(a), shapely.make_valid(b), grid_size=0.001)


def load(root: Path, zone_id: str, zone: dict, proj, corr: dict, base_feats: list, feats: list, etapa: dict | None = None) -> dict | None:
    """antes: el recorrido como era antes de la última ampliación (clave "antes" del json), para no volver a sortear lo ya terminado."""
    path = root / "data" / "corrections" / zone_id / "recorrido.json"
    if not path.exists():
        return None
    spec = json.loads(path.read_text(encoding="utf-8"))
    if etapa is not None:
        spec = etapa
    raw = root / "data" / "raw" / spec["raw"]
    meta = json.loads((raw / "meta.json").read_text(encoding="utf-8"))
    extra = osm.parse(json.loads((raw / meta["file"]).read_text(encoding="utf-8")), proj)
    known = {f.osm_id for f in base_feats}
    skip = set(spec.get("quitar", []))
    # lo que ya estaba en la zona vale con sus correcciones; de la descarga nueva sólo entra lo que falta
    merged = feats + [f for f in cor.apply_to_features(extra, corr) if f.osm_id not in known and f.osm_id not in skip]
    wide = spec.get("anchos", {})       # anchos estimados en fotos, donde OSM no los trae
    merged = [dataclasses.replace(f, tags={**f.tags, "width": str(wide[f.osm_id])}) if f.osm_id in wide else f for f in merged]
    quiet = set(spec.get("sin_trafico", []))
    merged = [dataclasses.replace(f, tags={**f.tags, "access": "private"}) if f.osm_id in quiet else f for f in merged]
    n = int(round(zone["size_m"] / zone["cell_m"]))
    way = unary_union([LineString(r) for r in spec["ruta"]]).buffer(spec["margen_m"])
    x0, z0, x1, z1 = way.bounds
    if z0 < -zone["size_m"] / 2:
        raise ValueError("el recorrido no puede extender la zona hacia el norte")
    top = [int((v + zone["size_m"] / 2) // zone["cell_m"]) + 1 for v in (x1, z1)]
    low = min(0, int((x0 + zone["size_m"] / 2) // zone["cell_m"]))
    cells = []
    for j in range(top[1]):
        for i in range(low, top[0]):
            b = cmod.cell_box(i, j, zone["size_m"], zone["cell_m"])
            if not (0 <= i < n and j < n) and b.intersection(way).area > 400.0:
                cells.append((i, j, b))
    region = unary_union([c[2] for c in cells])
    rivers = [f.geom for f in extra if f.tags.get("waterway") == "river"]
    secs = sector.load(path.parent, spec.get("sectores", []))
    prev = None
    if "antes" in spec:
        anterior = {k: v for k, v in spec.items() if k not in ("antes", "sorteo")}
        # La ampliación del centro introdujo los anchos corregidos; su etapa anterior usaba OSM.
        if "ruta" in spec["antes"] and "anchos" not in spec["antes"]:
            anterior["anchos"] = {}
        anterior.update(spec["antes"])
        prev = load(root, zone_id, zone, proj, corr, base_feats, feats, anterior)
    return {"antes": prev, "spec": spec, "sectores": secs, "meta": meta, "feats": merged, "cells": cells, "region": region, "river": unary_union(rivers)}


def channel(rec: dict, area, paved, solid):
    """Cauce: lo que ocupa el arroyo sin lo pavimentado (puentes y calles de la orilla) ni edificios relevados."""
    w = rec["spec"]["arroyo"]["medio_ancho"]
    c = rec["river"].buffer(w).intersection(area).difference(paved.buffer(0.55)).difference(solid.buffer(1.0))
    return unary_union([p for p in osm.polygons_of(c.buffer(-0.3).buffer(0.3)) if p.area > 25.0])


def relief(rec: dict, chan, cbox) -> list:
    """Taludes, muros y agua de una celda: triángulos [x, y, z] con capa y color."""
    a = rec["spec"]["arroyo"]
    w, slope, deep = a["medio_ancho"], a["talud"], a["fondo"]
    here = chan.intersection(cbox)
    if here.is_empty:
        return []
    river = rec["river"].intersection(cbox.buffer(40.0))
    bed = river.buffer(w - slope)

    def y(p) -> float:
        return -deep * max(0.0, min(1.0, (w - river.distance(Point(p[0], p[1]))) / slope))

    def tris(geom, height) -> list:
        out = []
        for p in osm.polygons_of(geom):
            for t in shapely.constrained_delaunay_triangles(p).geoms:
                if t.area > 0.002:
                    out += [(q[0], height(q), q[1]) for q in list(t.exterior.coords)[:3]]
        return out

    bank = here.difference(bed)
    water = here.intersection(river.buffer(w - slope * a["agua"] / deep + 0.05))
    out = [{"capa": "grass", "c": "#b9ab86", "t": tris(bank, y)},
           {"capa": "water", "c": "#b3a584", "t": tris(water, lambda _q: -a["agua"])}]
    # paredes donde el cauce está cortado por una calle: viga y sombra en los puentes, muro en la orilla
    stone, dark = [], []
    for p in osm.polygons_of(chan):
        p = shapely.geometry.polygon.orient(p)      # así las paredes miran hacia el agua
        for ring in [p.exterior, *p.interiors]:
            cs = list(ring.segmentize(3.0).coords)
            for q0, q1 in zip(cs, cs[1:]):
                mid = Point((q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2)
                if not cbox.contains(mid) or max(-y(q0), -y(q1)) < 0.08:
                    continue
                bridge = river.distance(mid) < w - slope
                parts = [(stone, 0.0, 0.6), (dark, 0.6, deep)] if bridge else [(stone, 0.0, deep)]
                for dst, h0, h1 in parts:
                    t0, t1 = (-min(h0, -y(q)) for q in (q0, q1))
                    b0, b1 = (-min(h1, -y(q)) for q in (q0, q1))
                    A, B, C, D = (q0[0], b0, q0[1]), (q1[0], b1, q1[1]), (q1[0], t1, q1[1]), (q0[0], t0, q0[1])
                    dst += [A, B, C, A, C, D]
    out += [{"capa": "concrete", "c": "#b8b2a6", "t": stone}, {"capa": "plain", "c": "#2b2d2a", "t": dark}]
    return [r for r in out if r["t"]]


def _free(pos, bad) -> list:
    """Punto libre más cercano a uno aproximado."""
    for dx, dz in clean._spiral(0.5, 30.0):
        if not bad.contains(Point(pos[0] + dx, pos[1] + dz)):
            return [round(pos[0] + dx, 2), round(pos[1] + dz, 2)]
    raise ValueError(f"sin lugar para el cartel en {pos}")


def parapets(chan, area, rails=(), river=None) -> list:
    """Murete a los dos lados del cauce y en los puentes. No se puede bajar al arroyo.
    rails: [{"p": [x, z], "estilo"}] = baranda propia para el borde de puente más cercano (queda el choque, con el murete reducido a un cordón)."""
    out = []
    edge = area.buffer(-0.5, join_style="mitre")
    for p in osm.polygons_of(chan.buffer(0.25)):
        for ring in [p.exterior, *p.interiors]:
            line = ring.simplify(0.15).intersection(edge)
            for ls in getattr(line, "geoms", [line]):
                if ls.geom_type != "LineString" or ls.length < 0.5:
                    continue
                cs = [[round(v, 2) for v in q] for q in ls.coords]
                own = []
                for a, b in zip(cs, cs[1:]):
                    m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    r = min(rails, key=lambda q: m.distance(Point(q["p"])), default=None)
                    if r and river.distance(m) < 3.0 and m.distance(Point(r["p"])) < 6.0 and math.dist(a, b) > 5.0:
                        own.append((a, b))
                        out.append({"type": "strip", "pos": a, "ring": [a, b], "h": 0.1, "w": 0.3, "capa": "concrete", "c": "#d2ccbf", "choca_h": 2.2})
                        out += [{"type": "piezas", "pos": q["pos"], "yaw": round(math.radians(q["yaw"]), 4), "p": sector._lift(q["p"], 0.62)}
                                for q in obras_yrigoyen.railing(r["estilo"], a, b)]
                if own:
                    k = cs.index(own[0][1])
                    for part in (cs[:k], cs[k:]):
                        if len(part) > 1:
                            out += [{"type": "strip", "pos": part[i], "ring": part[i:i + 9], "h": 0.55, "w": 0.34, "capa": "piedra", "c": "#e2dac9", "choca_h": 2.2}
                                    for i in range(0, len(part) - 1, 8)]
                    continue
                for k in range(0, len(cs) - 1, 8):          # de a tramos, para que cada uno quede en su celda
                    out.append({"type": "strip", "pos": cs[k], "ring": cs[k:k + 9], "h": 0.55, "w": 0.34, "capa": "piedra",
                                "c": "#e2dac9", "choca_h": 2.2})
    return out


def build(rec: dict, zone: dict, types: dict, base_area, base_paved, base_solid, log: list) -> dict:
    out = _build(rec, zone, types, base_area, base_paved, base_solid, log)
    if rec["antes"]:
        _keep(out, build(rec["antes"], zone, types, base_area, base_paved, base_solid, []), rec)
        if rec["spec"].get("sorteo"):
            _fijar(out, rec, Path(__file__).resolve().parents[2] / "data" / "corrections" / zone["id"] / rec["spec"]["sorteo"])
    return out


def _fijar(out: dict, rec: dict, path: Path) -> None:
    """Clave "sorteo" (sólo en la etapa final): casas, árboles, cercos, autos y esquinas de lo ampliado, guardados en un archivo.
    Sin esto, tocar cualquier cosa adentro de un sector vuelve a sortear los barrios de alrededor. Si el archivo no existe, se escribe."""
    names, before = rec["spec"]["sectores"], rec["spec"]["antes"]["sectores"]
    zona = unary_union([Polygon(s["zona"]) for n, s in zip(names, rec["sectores"]) if n not in before])
    libre = shapely.prepared.prep(rec["region"].difference(rec["antes"]["region"]).difference(zona))
    pos = {"buildings": lambda q: q["poly"].representative_point(), "trees": lambda q: Point(q[:2]), "parked": lambda q: Point(q["pos"]),
           "signs": lambda q: Point(q["pos"]), "fences": lambda q: Point((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)}
    es = lambda k, q: (k != "buildings" or q["id"].startswith("rec/")) and libre.contains(pos[k](q))
    if not path.exists():
        data = {k: [q for q in out[k] if es(k, q)] for k in pos}
        data["buildings"] = [dict(q, poly=[list(c) for c in q["poly"].exterior.coords]) for q in data["buildings"]]
        data["trees"] = [[*q, q[2].donde] if isinstance(q[2], calle.Auto) else list(q) for q in data["trees"]]    # calle.especies() necesita "donde"
        path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("},{", "},\n{").replace("],[", "],\n[") + "\n", encoding="utf-8")
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    data["buildings"] = [dict(q, poly=Polygon(q["poly"])) for q in data["buildings"]]
    data["trees"] = [(q[0], q[1], calle.Auto(q[2], q[3]) if len(q) > 3 else q[2]) for q in data["trees"]]
    data["buildings"] = [q for q in data["buildings"] if q["poly"].intersection(zona).area < 0.5]
    for k in pos:                                          # lo guardado que cayó adentro de un sector más nuevo ya no va
        out[k] = [q for q in out[k] if not es(k, q)] + [q for q in data[k] if es(k, q)]
    out["solid"] = unary_union([b["poly"] for b in out["buildings"]])


def _keep(out: dict, old: dict, rec: dict) -> None:
    """Casas, árboles, cercos y autos sorteados: donde ya había mapa quedan los de antes; los nuevos van sólo en lo ampliado."""
    names, before = rec["spec"]["sectores"], rec["spec"]["antes"]["sectores"]
    new = unary_union([Polygon(s["zona"]) for n, s in zip(names, rec["sectores"]) if n not in before])
    was = shapely.prepared.prep(rec["antes"]["region"].difference(new))
    house = lambda r, yes: [b for b in r["buildings"] if b["id"].startswith("rec/") is yes]
    kept = [b for b in house(old, True) if b["poly"].intersection(new).area < 0.5]
    solid = unary_union([b["poly"] for b in kept])
    kept += [dict(b, id="rec/n" + b["id"][4:]) for b in house(out, True) if not was.contains(b["poly"].representative_point()) and not b["poly"].intersects(solid)]
    mine = {b["id"] for b in out["buildings"]}
    kept += [b for b in house(old, False) if b["id"] not in mine and not b["poly"].intersects(new)]    # locales de OSM que cambiaron de lugar
    out["buildings"] = house(out, False) + kept
    out["solid"] = unary_union([b["poly"] for b in out["buildings"]])
    out["invented"] = len(house(out, True))
    spot = {"trees": lambda q: q[:2], "parked": lambda q: q["pos"], "signs": lambda q: q["pos"], "fences": lambda q: ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)}
    for k, pos in spot.items():
        out[k] = [q for q in old[k] if was.contains(Point(*pos(q)))] + [q for q in out[k] if not was.contains(Point(*pos(q)))]


def _build(rec: dict, zone: dict, types: dict, base_area, base_paved, base_solid, log: list) -> dict:
    spec, feats, R = rec["spec"], rec["feats"], rec["region"]
    seed = zone["seed"] + 100
    near = R.buffer(60.0)
    local = [f for f in feats if f.geom.intersects(near)]
    surf = roads.build_surfaces(local)
    junctions = roads.junction_points(local)
    rb = [f.geom for f in local if f.tags.get("junction") == "roundabout"]
    islands = [p for p in polygonize(unary_union(rb)) if p.area < 3000.0] if rb else []
    ground = areas.build_ground(local, {"marking": roads.build_markings(local, junctions), "green": islands})
    secs = [(s, sector.buildings(s)) for s in rec["sectores"] if not s.get("base")]
    secs = [(s, sector.ground(s, local, surf, ground, r[3]), r) for s, r in secs]
    hand = unary_union([g["zona"] for _, g, _ in secs])       # sectores relevados: adentro no se inventa nada
    paved = unary_union([surf["road"], surf["sidewalk"], surf["path"]])
    streets_ = unary_union([surf["road"], surf["sidewalk"]])

    over = spec.get("edificios", {})
    blds = [b for b in bmod.osm_buildings(local, types) if R.contains(b["poly"].representative_point())]
    for b in blds:
        o = over.get(b["id"].split("#")[0], {})
        b.update({k: v for k, v in o.items()})
    gone = {i for s, _, _ in secs for i in s.get("quitar_edificios", [])}
    blds = [b for b in blds if b["id"].split("#")[0] not in gone]
    # un local dibujado adentro de otro edificio (el súper del shopping) se le recorta al grande
    for b in blds:
        for c in blds:
            if c is not b and c["poly"].area < b["poly"].area and c["kind"] != "roof" and b["kind"] != "roof":
                inter = b["poly"].intersection(c["poly"]).area
                if inter > 0.5 * c["poly"].area:
                    b["poly"] = max(osm.polygons_of(b["poly"].difference(c["poly"].buffer(0.02, join_style="mitre"))), key=lambda g: g.area)
    blds = clean.trim(blds, paved, log)
    for b in blds:
        if b["poly"].area > 400.0:      # en los grandes, una sola caja se pasaría de la pared sobre la calle
            b["caja_unica"] = 0.99
    blds += [dict(e, poly=Polygon(e["poly"]), h_src="correction", invented=False) for e in spec.get("nuevos", [])]
    blds += [b for _, _, r in secs for b in r[0]]
    solid = unary_union([b["poly"] for b in blds])

    area = unary_union([base_area, R])
    chan = channel(rec, area, unary_union([base_paved.intersection(base_area), paved.intersection(R)]),
                   unary_union([base_solid, unary_union([b["poly"] for b in blds if b["kind"] != "roof"])]))
    lots = unary_union([f.geom for f in local if f.osm_id in set(spec.get("playas", []))])
    ground["parking"] = unary_union([ground["parking"], lots]).difference(solid.buffer(1.5))
    marks = ground["marking"].intersection(unary_union([surf["road"], hand]))
    # playón de las estaciones y vereda contra las paredes de los locales con estacionamiento
    roofs = unary_union([b["poly"] for b in blds if b["kind"] == "roof"])
    yard = unary_union([Point(c).buffer(r) for c, r in spec.get("playones", [])]).difference(unary_union([streets_, hand]))
    ground["concrete"] = unary_union([ground["concrete"], solid.buffer(1.5).intersection(lots)]
                                     + [p for p in osm.polygons_of(yard) if p.intersects(roofs)])
    for k in areas.GROUND_KINDS:
        if k != "marking":
            ground[k] = _restar(ground[k], unary_union([paved, chan, marks.intersection(hand)]))
            if k != "parking":
                ground[k] = _restar(ground[k], ground["parking"])
            if k not in ("parking", "concrete"):
                ground[k] = _restar(ground[k], ground["concrete"])
    ground["marking"] = marks
    surf["road"] = surf["road"].difference(marks)

    # locales de OSM con nombre: sólo los que caen en la franja
    hands = unary_union([Point(c).buffer(r[0]) for c, r in spec.get("sin_casas", [])] + [lots])
    no_fill = unary_union([ground["_no_fill"], hands, chan.buffer(2.0), hand] + [r[3] for _, _, r in secs] + islands)
    pois = [f for f in local if f.osm_id.startswith("node/") and R.contains(f.geom) and not lots.contains(f.geom)]
    blds += [b for b in bmod.shops_from_pois(pois, surf["road"], blds, unary_union([paved, no_fill])) if R.contains(b["poly"])]
    parked, pk = [], []
    for k, p in enumerate(osm.polygons_of(ground["parking"].intersection(R).difference(hand).buffer(-0.4).buffer(0.4))):
        if p.area > 150:
            m, cars = lmk.parking_layout(p, seed + k)
            pk += m
            parked += cars
    if pk:
        mk = unary_union(pk).intersection(ground["parking"])
        ground["marking"] = ground["marking"].union(mk)
        ground["parking"] = ground["parking"].difference(mk)

    com = spec.get("comercial", {})
    shops = unary_union([f.geom.buffer(com["m"]) for f in local if com.get("calle", "?") in f.tags.get("name", "")]) if com else None
    fences: list = []
    house = bmod.fill_blocks(R, unary_union([paved.buffer(0.3), no_fill]), blds, types, seed, fences, shops)
    # el borde de la franja también es "frente" de manzana: ahí no van casas mirando a la nada
    pav = shapely.prepared.prep(streets_.buffer(9.5))
    house = [dict(b, id="rec/" + b["id"]) for b in house if pav.intersects(b["poly"])]
    pf = shapely.prepared.prep(streets_.buffer(2.0))
    fences = [f for f in fences if pf.intersects(Point((f[0] + f[2]) / 2, (f[1] + f[3]) / 2))]
    all_b = blds + house

    solid = unary_union([b["poly"] for b in all_b])
    foot = unary_union([solid.buffer(2.0), chan.buffer(0.8), ground["parking"], ground["marking"]])
    tree_nodes = [f.geom for f in pois if f.tags.get("natural") == "tree"]
    trees = bmod.scatter_trees(tree_nodes, [ground["green"].intersection(R), ground["forest"].intersection(R)], unary_union([foot, paved]), seed, 14.0, tall_ratio=0.35)
    yards = R.difference(unary_union([paved.buffer(0.5), no_fill]))
    trees += bmod.scatter_trees([], [yards], unary_union([foot, paved.buffer(1.0)]), seed + 1, 24.0)
    # arboleda de la orilla
    banks = chan.buffer(5.0).difference(chan.buffer(1.0)).intersection(R)
    trees += bmod.scatter_trees([], [banks], unary_union([solid.buffer(2.0), paved.buffer(0.8)]), seed + 2, 9.0, tall_ratio=0.5, donde="rio")
    jz = unary_union([Point(p).buffer(9.0) for p in junctions])
    trees += streets.street_trees(local, unary_union([surf["road"].buffer(0.5), surf["path"].buffer(0.6), foot, jz]), R)
    trees = clean.trees(trees, surf["road"], surf["sidewalk"], unary_union([surf["path"], ground["marking"], chan]), solid, log)
    off = unary_union([R.difference(streets_.buffer(0.05)), jz, surf["sidewalk"]])
    parked += streets.parked_cars(local, off, R, seed + 5)
    pts = unary_union([Point(t[0], t[1]).buffer(2.0) for t in trees])
    trees += streets.street_lamps(local, unary_union([surf["road"].buffer(0.2), foot, jz, pts, surf["path"].buffer(0.5)]), R)
    signs = streets.corner_signs(local, unary_union([surf["road"].buffer(0.3), solid.buffer(0.3), surf["path"].buffer(0.3), chan.buffer(0.3)]), R)
    # sectores relevados: sólo lo que figura en sus datos
    free = sector.keeps([s for s, _, _ in secs])
    trees, parked = [t for t in trees if free(*t)], [p for p in parked if free(*p["pos"])]
    signs = [s for s in signs if free(*s["pos"])]
    parked = [p for p in parked if not any(math.dist(p["pos"], q[:2]) < q[2] for s, _, _ in secs for q in s.get("sin_estacionar", []))]
    asfalto = unary_union([Polygon(q) for s, _, _ in secs for q in s.get("sin_carteles", [])])     # cortes de cantero: ahí un poste queda en la calzada
    signs = [s for s in signs if not asfalto.contains(Point(s["pos"]))] + [c for s, _, _ in secs for c in s.get("carteles", [])]
    fences = [f for f in fences if free((f[0] + f[2]) / 2, (f[1] + f[3]) / 2)]
    clear = unary_union([Polygon(q) for s, _, _ in secs for q in s.get("sin_arboles", [])])
    trees = [q for q in trees if not clear.contains(Point(q[0], q[1]))]
    more: list = []
    for s, g, r in secs:
        trees += sector.plants(s, g["canteros"]) + [(x, z, "lamp") for x, z in s.get("faroles", [])] + r[2]
        parked += sector.parked(s)
        more += g["cordones"] + r[1] + sector.objects(s, g["canteros"])
    rails = [b for s in rec["sectores"] for b in s.get("barandas", [])]
    props = more + parapets(chan, area, rails, rec["river"]) + [dict(t, type="totem", pos=_free(t["pos"], unary_union([paved, solid, chan]).buffer(1.2))) for t in spec.get("totems", [])]

    greens = ground["green"]
    yellow = surf["road"].buffer(0.35).difference(surf["road"]).difference(marks).intersection(greens).difference(hand)
    ground["green"] = greens.difference(yellow)
    layers = {"road": surf["road"], "sidewalk": surf["sidewalk"], "path": surf["path"], "yellow": yellow}
    layers.update({k: ground[k] for k in areas.GROUND_KINDS})
    return {"layers": layers, "surfaces": surf, "junctions": junctions, "buildings": all_b, "trees": trees, "fences": fences, "signs": signs,
            "props": props, "parked": parked, "channel": chan, "area": area, "road": unary_union([surf["road"], marks]), "solid": solid,
            "invented": len(house)}
