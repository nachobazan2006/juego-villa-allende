"""Genera el mapa jugable desde OSM crudo + correcciones.

Uso: python tools/osm/build.py --zone polideportivo
Lee:     data/raw/<zona>/, data/corrections/<zona>/, data/zones/<zona>.json, data/building_types.json
Escribe: game/generated/<zona>/ (se borra y regenera entero) y reports/<zona>_calidad.md
Nunca escribe en data/.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import polygonize, unary_union  # noqa: E402
from shapely.prepared import prep  # noqa: E402

import areas  # noqa: E402
import buildings as bmod  # noqa: E402
import calle  # noqa: E402
import calzada as cz  # noqa: E402
import cells as cmod  # noqa: E402
import corrections as cor  # noqa: E402
import landmarks as lmk  # noqa: E402
import comercios as com  # noqa: E402
import mapa  # noqa: E402
import maqueta as mq  # noqa: E402
import obras_papanato  # noqa: E402
import paradas  # noqa: E402
import punta_norte as pn  # noqa: E402
import recorrido as rcr  # noqa: E402
import clean  # noqa: E402
import luces  # noqa: E402
import streets  # noqa: E402
import traffic  # noqa: E402
import walk  # noqa: E402
import osm  # noqa: E402
import roads  # noqa: E402
import sector  # noqa: E402
from report import make_report  # noqa: E402
from zone import ROOT, Projector, load_zone  # noqa: E402


def park_poly(feats, lm_spec):
    """Predio que sirve de marco a los hitos (vacío si no hay)."""
    return next((f.geom for f in feats if f.osm_id == (lm_spec or {}).get("frame_area")), box(0, 0, 0, 0))


def build(zone_id: str, root: Path = ROOT, out_root: Path | None = None) -> dict:
    zone = load_zone(zone_id) if root == ROOT else json.loads((root / "data/zones" / f"{zone_id}.json").read_text("utf-8"))
    raw_dir = root / "data" / "raw" / zone_id
    meta = json.loads((raw_dir / "meta.json").read_text(encoding="utf-8"))
    data = json.loads((raw_dir / meta["file"]).read_text(encoding="utf-8"))
    types = json.loads((root / "data" / "building_types.json").read_text(encoding="utf-8"))
    corr = cor.load(root / "data" / "corrections" / zone_id / "corrections.json")

    proj = Projector(zone["center_lat"], zone["center_lon"])
    half = zone["size_m"] / 2
    zone_box = box(-half, -half, half, half)

    all_feats = osm.parse(data, proj)
    feats = cor.apply_to_features(all_feats, corr)
    lm_spec = lmk.load(root / "data" / "corrections" / zone_id / "landmarks.json")
    # maqueta 3D del usuario: dentro de su predio reemplaza los hitos a mano, el suelo y los árboles OSM
    mq_spec = mq.load(root / "data" / "corrections" / zone_id / "maqueta.json")
    mq_park = None
    lm_dropped: list = []
    if mq_spec:
        mq_park = next(osm.polygons_of(f.geom)[0] for f in all_feats if f.osm_id == mq_spec["predio"])
        if lm_spec:
            fr = lmk.Frame(mq_park)
            inside = mq_park.buffer(0.5)
            kept = []
            for it in lm_spec["items"]:
                s_ = it.get("s", it.get("s0"))
                x, z = fr.at(float(s_), float(it.get("t", 0.0))) if s_ is not None else (0.0, 0.0)
                (lm_dropped if s_ is not None and inside.contains(Point(x, z)) else kept).append(it)
            lm_spec = dict(lm_spec, items=kept)
    # los hitos ven los rasgos OSM antes de las correcciones: pueden reusar la forma de uno quitado
    lm = lmk.resolve(lm_spec, all_feats) if lm_spec else {"ground": {}, "props": [], "trees": [], "markings": [], "places": []}

    com_spec = com.load(root / "data" / "corrections" / zone_id / "comercios.json")
    # los comercios relevados reemplazan a los nodos/edificios OSM de esa franja (no se duplican)
    feats = [f for f in feats if f.osm_id not in set((com_spec or {}).get("reemplaza_osm", []))]

    rec = rcr.load(root, zone_id, zone, proj, corr, all_feats, feats)
    net_feats = rec["feats"] if rec else feats      # calles de toda el área jugable (zona + recorrido)
    net_area = unary_union([zone_box, rec["region"]]) if rec else zone_box

    surfaces = roads.build_surfaces(feats)
    # dentro del predio de la maqueta valen sus senderos, no los de OSM (se dibujaban encima, cortados)
    if mq_park is not None:
        surfaces["path"] = surfaces["path"].difference(mq_park)
    fixes: list[str] = []
    # los frentes se apoyan detrás de la vereda real y no pisan calles transversales
    paved_streets = unary_union([surfaces["road"], surfaces["sidewalk"]])
    cm = com.resolve(com_spec, all_feats, paved_streets) if com_spec else {"buildings": [], "props": [], "trees": [],
                                                                          "zone": box(0, 0, 0, 0), "replaces": set()}
    fixes += cm.get("log", [])
    cm["props"] = clean.props(cm["props"], paved_streets, fixes)
    graph = roads.build_graph(net_feats, net_area)
    junctions = roads.junction_points(feats)
    extra = {k: list(v) for k, v in lm["ground"].items()}
    extra.setdefault("marking", []).extend(lm["markings"] + roads.build_markings(feats, junctions))
    # islas de rotonda: verdes y sin casas
    rb = [f.geom for f in feats if f.tags.get("junction") == "roundabout"]
    islands = list(polygonize(unary_union(rb))) if rb else []
    extra.setdefault("green", []).extend(islands)
    ground = areas.build_ground(feats, extra)
    paved = unary_union([surfaces["road"], surfaces["sidewalk"], surfaces["path"]])
    road_marks = ground["marking"].intersection(surfaces["road"])
    for k in areas.GROUND_KINDS:
        if k != "marking":
            ground[k] = ground[k].difference(paved)
    ground["marking"] = ground["marking"].difference(paved).union(road_marks)
    surfaces["road"] = surfaces["road"].difference(road_marks)

    mqr = None
    tip = None      # retoques a mano sobre la maqueta (punta norte)
    if mq_spec:
        mqr = mq.resolve(mq_spec, zone, mq_park, paved)
        tip_spec = pn.load(root / "data" / "corrections" / zone_id / "punta_norte.json")
        if tip_spec:
            tip = pn.apply(tip_spec, lmk.Frame(mq_park), mqr, mq_park, paved, paved_streets.difference(surfaces["sidewalk"]),
                           surfaces["sidewalk"])
        for k in areas.GROUND_KINDS:
            if k not in ("green", "marking"):
                ground[k] = ground[k].difference(mq_park)
        ground["marking"] = ground["marking"].difference(mq_park)
        ground["green"] = ground["green"].union(mq_park.difference(paved))

    blds = cor.apply_to_buildings(bmod.osm_buildings(feats, types), corr, proj)
    if mq_park is not None:
        blds = [b for b in blds if not mq_park.contains(b["poly"].representative_point())]
    no_fill = unary_union([ground["_no_fill"]] + islands + cor.no_fill_polys(corr, proj) + [cm["zone"]])
    blds = [b for b in blds if not b["poly"].intersects(cm["zone"])] + cm["buildings"]
    blds = clean.trim(blds, paved, fixes)
    lm["places"] = clean.places(lm["places"], unary_union([paved, park_poly(feats, lm_spec)]), unary_union([b["poly"] for b in blds]), fixes)
    blds += lm["places"]
    blds += bmod.shops_from_pois(feats, surfaces["road"], blds, unary_union([paved, no_fill]))
    # estacionamientos: cajones pintados y autos estacionados
    parked: list = []
    pk_marks: list = []
    lm_places = unary_union([b["poly"].buffer(1.5) for b in lm["places"]]) if lm["places"] else box(0, 0, 0, 0)
    ground["parking"] = ground["parking"].difference(lm_places)
    for k, pk in enumerate(bmod.polygons_of(ground["parking"])):
        if pk.area > 150:
            mk, cars = lmk.parking_layout(pk, zone["seed"] + k)
            pk_marks += mk
            parked += cars
    if pk_marks:
        mk = unary_union(pk_marks).intersection(ground["parking"])
        ground["marking"] = ground["marking"].union(mk)
        ground["parking"] = ground["parking"].difference(mk)
    invented = []
    fences: list = []
    if zone.get("fill_empty_blocks", True):
        blocked = unary_union([paved.buffer(0.3), no_fill])
        park = next((f.geom for f in feats if f.osm_id == (lm_spec or {}).get("frame_area")), None)
        commercial = park.buffer(48.0).difference(park) if park is not None else None
        invented = bmod.fill_blocks(zone_box, blocked, blds, types, zone["seed"], fences, commercial)
    all_b = blds + invented

    footprint = unary_union([b["poly"].buffer(2.0) for b in all_b]) if all_b else box(0, 0, 0, 0)
    tree_nodes = [f.geom for f in feats if f.osm_id.startswith("node/") and f.tags.get("natural") == "tree"]
    if mq_park is not None:
        tree_nodes = [p for p in tree_nodes if not mq_park.contains(p)]
        footprint = unary_union([footprint, mq_park])   # el arbolado del predio es el de la maqueta
    yards = zone_box.difference(paved.buffer(0.5)).difference(no_fill)
    lm_paved = unary_union([ground[k] for k in ("plaza", "concrete", "dirt", "rubber", "walkway", "marking")])
    trees = bmod.scatter_trees(tree_nodes, [ground["green"], ground["forest"]],
                               unary_union([footprint, paved, lm_paved.buffer(2.0)]), zone["seed"], 14.0, tall_ratio=0.35)
    trees += bmod.scatter_trees([], [yards], unary_union([footprint, paved.buffer(1.0), lm_paved]), zone["seed"] + 1, 24.0)
    jz = unary_union([Point(p).buffer(9.0) for p in junctions]) if junctions else box(0, 0, 0, 0)
    trees += streets.street_trees(feats, unary_union([surfaces["road"].buffer(0.5), surfaces["path"].buffer(0.6), footprint, jz]), half)
    trees += lm["trees"] + cm["trees"] + (mqr["trees"] if mqr else [])
    walks = [surfaces["path"], ground["walkway"], ground["concrete"], ground["plaza"], ground["marking"]]
    if mqr:
        walks += mq.hard_floor(mqr)
    solid = unary_union([b["poly"] for b in all_b]) if all_b else box(0, 0, 0, 0)
    trees = clean.trees(trees, surfaces["road"], surfaces["sidewalk"], unary_union(walks), solid, fixes)
    trees = clean.far_side_trees(trees, park_poly(feats, lm_spec), unary_union([surfaces["road"], ground["marking"].intersection(surfaces["road"].buffer(0.5))]), fixes)
    lm["props"] += clean.road_ends(paved_streets.difference(surfaces["sidewalk"]) if not rec else roads.build_surfaces(net_feats)["road"], net_area)
    lm["props"] = clean.steps(lm["props"], paved_streets, fixes)
    signs = streets.corner_signs(feats, unary_union([paved_streets.difference(surfaces["sidewalk"]).buffer(0.3), solid.buffer(0.3),
                                                     surfaces["path"].buffer(0.3)]), half)
    off_road = zone_box.difference(paved_streets.buffer(0.05))
    parked += streets.parked_cars(feats, unary_union([off_road, jz, surfaces["sidewalk"]]), half, zone["seed"] + 5)
    tree_pts = unary_union([Point(t[0], t[1]).buffer(2.0) for t in trees])
    trees += streets.street_lamps(feats, unary_union([surfaces["road"].buffer(0.2), footprint, jz, tree_pts, surfaces["path"].buffer(0.5)]), half)

    if tip:
        trees = pn.trees(trees, tip)
        lm["props"] = pn.steps(lm["props"], tip["cut"]) + tip["props"]

    ext = None
    if rec:
        # sectores relevados que caen en la zona original ("base"): reemplazan lo generado dentro de su zona, al final para no mover el resto
        for s in [q for q in rec["sectores"] if q.get("base")]:
            s_blds, s_props, s_trees, s_foot = sector.buildings(s)
            g = sector.ground(s, feats, surfaces, ground, s_foot)
            z = g["zona"]
            paved_streets = unary_union([surfaces["road"], surfaces["sidewalk"]])
            paved = unary_union([paved_streets, surfaces["path"]])
            for k in areas.GROUND_KINDS:
                if k != "marking":
                    ground[k] = ground[k].difference(paved)
            invented = [b for b in invented if b["poly"].intersection(z).area < 0.15 * b["poly"].area and b["poly"].intersection(s_foot).area < 0.1]
            blds = [b for b in blds if b["id"].split("#")[0] not in s.get("quitar_edificios", [])] + s_blds
            free = sector.keeps([s])
            foot = s_foot.buffer(0.5)
            trees = [t for t in trees if free(*t) and not foot.contains(Point(t[0], t[1]))] + sector.plants(s, g["canteros"]) + s_trees
            fences = [f for f in fences if not z.contains(Point((f[0] + f[2]) / 2, (f[1] + f[3]) / 2))]
            parked = [p for p in parked if free(*p["pos"])] + sector.parked(s)
            cm["props"] = cm["props"] + g["cordones"] + s_props + sector.objects(s, g["canteros"])
        all_b = blds + invented
        solid = unary_union([b["poly"] for b in all_b])
        ext = rcr.build(rec, zone, types, zone_box, paved, unary_union([b["poly"] for b in blds]), fixes)
        chan = ext["channel"]
        # el arroyo también cruza la zona original: ahí sólo se quitan casas de relleno y árboles
        dry = chan.buffer(1.5)
        invented = [b for b in invented if not b["poly"].intersects(dry)]
        all_b = blds + invented
        solid = unary_union([b["poly"] for b in all_b])
        fences = [f for f in fences if not dry.intersects(LineString([f[:2], f[2:4]]))]
        trees = [t for t in trees if not dry.contains(Point(t[0], t[1]))]
        parked = [p for p in parked if not dry.contains(Point(p["pos"]))]

    # red de peatones
    trunks = [Point(t[0], t[1]).buffer(0.3) for t in trees if t[2] != "bush"]
    walls = (walk.oriented_boxes(mqr["boxes"]) if mqr else []) + (tip["solid"] if tip else [])
    floor = unary_union([ground["walkway"]] + (mq.hard_floor(mqr) if mqr else [])
                        + ([pn.track_floor(tip_spec, lmk.Frame(mq_park), tip)] if tip else []))
    w_road, w_side, w_solid = paved_streets.difference(surfaces["sidewalk"]), surfaces["sidewalk"], [solid] + trunks + walls
    if ext:
        w_road = unary_union([w_road.intersection(zone_box), ext["road"].intersection(rec["region"])])
        w_side = unary_union([w_side.intersection(zone_box), ext["surfaces"]["sidewalk"].intersection(rec["region"])])
        w_solid += [ext["solid"]] + [Point(t[0], t[1]).buffer(0.3) for t in ext["trees"] if t[2] != "bush"]
        junctions = junctions + [p for p in ext["junctions"] if p not in set(junctions)]
    walk_net = walk.build(w_road, w_side, floor, unary_union(w_solid), junctions, net_area)
    seats = pn.seats(tip_spec, lmk.Frame(mq_park), mqr["boxes"], walk_net, unary_union(trunks + walls)) if tip else {"dir": [0, 1], "p": []}
    # invitados del salón: cada asiento mira para su lado
    knots = [(walk_net["p"][i], walk_net["p"][i + 1]) for i in range(0, len(walk_net["p"]), 2)]
    for x, z, dx, dz, y, h, gx, gz in [q for s in (rec["sectores"] if rec else []) for q in s.get("asientos", [])]:
        near = min(range(len(knots)), key=lambda i: (knots[i][0] - gx) ** 2 + (knots[i][1] - gz) ** 2)
        seats["p"].append([x, z, y, h, gx, gz, near, dx, dz])

    # tramos relevados aparte: entran al final para no alterar el resto del mapa
    for name in ("rio_janeiro.json", "alrededores.json"):
        tramo = com.load(root / "data" / "corrections" / zone_id / name)
        if not tramo:
            continue
        n0 = {b["id"] for b in blds}
        all_b, trees, fences, more = com.insertar(tramo, all_feats, unary_union([paved, lm_paved]), all_b, trees, fences, ground,
                                                  areas.GROUND_KINDS, fixes, cm["props"])
        cm["props"] = cm["props"] + more
        for obra, casa in tramo.get("obras", {}).items():                # locales armados pieza por pieza: sobre el frente de un edificio
            if isinstance(casa, str):
                fa = next(b["facade"] for b in all_b if b["id"] == "fachada/" + casa)
                p, q = fa["a"], fa["b"]
            else:                                                       # o entre dos puntos [s, t] del predio
                p, q = (lmk.Frame(mq_park).at(*v) for v in casa)
            made = obras_papanato.TODAS[obra](p, (q[0] - p[0], q[1] - p[1]))
            cm["props"] += [{"type": "piezas", "pos": q["pos"], "yaw": round(math.radians(q["yaw"]), 4), "p": q["p"]} for q in made["piezas"]]
            for x, z, dx, dz, y, h, gx, gz in made["asientos"]:
                near = min(range(len(knots)), key=lambda i: (knots[i][0] - gx) ** 2 + (knots[i][1] - gz) ** 2)
                seats["p"].append([x, z, y, h, gx, gz, near, dx, dz])
        invented = [b for b in all_b if b.get("invented")]
        blds = [b for b in all_b if b["id"] in n0 or not b.get("invented")]

    # cordón pintado de amarillo donde la calzada toca canteros verdes (isletas y borde del Poli)
    greens = unary_union([ground["green"], ground["plaza"], ground["dirt"], ground["walkway"]])
    yellow = surfaces["road"].buffer(0.35).difference(surfaces["road"]).intersection(greens)
    for s in [q for q in (rec["sectores"] if rec else []) if q.get("base")]:
        yellow = yellow.difference(Polygon(s["zona"]).buffer(0.5))        # los sectores relevados traen sus propios bordes
    for k in ("green", "plaza", "dirt", "walkway"):
        ground[k] = ground[k].difference(yellow)
    layers = {"road": surfaces["road"], "sidewalk": surfaces["sidewalk"], "path": surfaces["path"], "yellow": yellow}
    for k in areas.GROUND_KINDS:
        layers[k] = ground[k]

    # barrio: especies, veredas, postes con cables y detalles de calle; los sectores relevados quedan como están
    hechos = [Polygon(s["zona"]) for s in rec["sectores"] if s.get("zona")] if rec else []
    hechos += [cm["zone"]] + ([mq_park.buffer(26.0)] if mq_park is not None else [])
    skip = unary_union([q.buffer(0) for q in hechos])
    ways = calle.calles(net_feats)
    layers = calle.pisos(layers, ways, skip)
    if ext:
        ext["layers"] = calle.pisos(ext["layers"], ways, skip)
    in_rec = prep(rec["region"]) if rec else None
    ext_t, ext_f = (ext["trees"], ext["fences"]) if ext else ([], [])
    marca = {id(t) for t in ext_t}
    casas = invented + [b for b in (ext["buildings"] if ext else []) if b.get("invented")]
    calzada = prep(unary_union([q[k] for q in ([layers, ext["layers"]] if ext else [layers]) for k in ("road", "cuneta", "path") if k in q]).buffer(0.1))
    plantas = [t for t in trees + ext_t if not (t[2] == "lamp" and isinstance(t[2], calle.Auto) and calzada.contains(Point(t[0], t[1])))]
    urbano, vestidos, tapias = calle.vestir(casas, plantas, fences + ext_f, ways, w_road, w_side, skip, junctions, fixes)
    if ext:                                                  # cada lista vuelve a su lado: zona original o franja
        ext["trees"] = calle.especies([t for t in vestidos if id(t) in marca or in_rec.contains(Point(t[0], t[1])) and not zone_box.contains(Point(t[0], t[1]))])
        trees = calle.especies([t for t in vestidos if id(t) not in marca and zone_box.contains(Point(t[0], t[1]))])
        ext["fences"] = fences = tapias
    else:
        trees, fences = calle.especies(vestidos), tapias
    # entradas de autos que cortan la vereda (clave "entradas" de un sector). Al final, para no mover el sorteo de casas y árboles
    entradas = unary_union([Polygon(q) for s in (rec["sectores"] if rec else []) for q in s.get("entradas", [])])
    for lay in [layers] + ([ext["layers"]] if ext else []):
        for k in ("sidewalk", "cuneta", "vereda_cemento", "vereda_vieja", "vereda_tierra"):
            if k in lay and not entradas.is_empty and lay[k].intersects(entradas):
                lay["road"] = unary_union([lay["road"], lay[k].intersection(entradas)])
                lay[k] = lay[k].difference(entradas)

    # estado de las calles (decisión 101): reparte la calzada en materiales y prepara grietas, pintura y la lomada; el trazado no cambia
    cal_spec = cz.load(root / "data" / "corrections" / zone_id / "calzada.json")
    cal = cz.aplicar(cal_spec, net_feats, [(layers, zone_box)] + ([(ext["layers"], rec["region"].difference(zone_box))] if ext else []), fixes) if cal_spec else None

    out_dir = (out_root or (root / "game" / "generated")) / zone_id
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    cell_list = []
    cell_dicts = []
    base_props = lm["props"] + cm["props"] + parked + luces.extras(root / "data" / "corrections" / zone_id / "luces.json")
    ends = [p for p in lm["props"] if p["type"] == "barrier"]
    todo = []
    for i, j, cbox in cmod.cell_grid(zone["size_m"], zone["cell_m"]):
        wet = ext is not None and ext["channel"].intersects(cbox)
        lay = {k: g.intersection(cbox).difference(ext["channel"]) for k, g in layers.items()} if wet else layers
        todo.append((i, j, cbox, lay, all_b, trees, base_props + (ext["props"] if ext else []), signs, fences, half, mqr))
    for i, j, cbox in rec["cells"] if rec else []:
        todo.append((i, j, cbox, ext["layers"], ext["buildings"], ext["trees"], ext["props"] + ext["parked"] + ends,
                     ext["signs"], ext["fences"], None, None))
    for job in todo:
        i, j, cbox = job[:3]
        c = cmod.build_cell(*job, hole=ext["channel"] if ext else None, relief=rcr.relief(rec, ext["channel"], cbox) if ext else None)
        calle.a_celda(c, cbox, cbox.centroid.x, cbox.centroid.y, urbano)
        if cal:
            cz.a_celda(c, cbox, cbox.centroid.x, cbox.centroid.y, cal)
        name = f"cell_{i}_{j}.json"
        (out_dir / name).write_text(json.dumps(c, separators=(",", ":")), encoding="utf-8")
        cell_list.append({"cell": [i, j], "file": name, "center": c["center"],
                          "buildings": len(c["buildings"]), "trees": sum(len(v) for v in c["trees"].values()) // 2})
        cell_dicts.append(c)

    lit, png, src = luces.pintar(cell_dicts, zone["cell_m"])
    (out_dir / "luz.dat").write_bytes(png)
    (out_dir / "mapa.dat").write_bytes(mapa.pintar(cell_dicts, lit))

    spawn = min(graph["nodes"].values(), key=lambda p: p[0] ** 2 + p[1] ** 2) if graph["nodes"] else [0, 0]
    stops, benches = paradas.buscar(cell_dicts, walk_net)
    seats["p"] += benches
    manifest = {
        "zone": zone["id"], "name": zone["name"], "size_m": zone["size_m"], "cell_m": zone["cell_m"],
        "cells_per_side": int(round(zone["size_m"] / zone["cell_m"])), "cells": cell_list,
        "luz": lit, "luces": [[round(q[0], 1), round(q[1], 1), q[2], q[4]] for q in src],
        "calles": mapa.calles(net_feats, net_area),
        "lugares": mapa.lugares(root / "data" / "corrections" / zone_id / "mapa.json"),
        "semaforos": [q for s in (rec["sectores"] if rec else []) for q in s.get("semaforos", [])],
        "hitos": sector.hitos(rec["sectores"]) if rec else [],
        "spawn": spawn, "graph": graph, "walk": walk_net, "seats": seats, "paradas": stops,
        "traffic": traffic.build(net_feats, [p for p in base_props + (ext["parked"] if ext else []) if p["type"] == "parked_car"], net_area),
        "source": {"file": meta["file"], "downloaded_utc": meta["downloaded_utc"],
                   "osm_base": meta["osm_base_timestamp"], "license": meta["license"]},
    }
    (out_dir / "zone.json").write_text(json.dumps(manifest, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")

    rep = make_report(zone, meta, feats, blds, invented, graph, cell_list, len(trees), surfaces, ground)
    rep_dir = root / "reports"
    rep_dir.mkdir(exist_ok=True)
    if mqr is not None:
        lines = ["# Maqueta del predio: qué reemplaza", "",
                 f"- Triángulos con volumen importados: {len(mqr['tris'])}; pisos/líneas: {len(mqr['flat'])} grupos; "
                 f"cajas de colisión: {len(mqr['boxes'])}; árboles/palmeras/faroles: {len(mqr['trees'])}.",
                 f"- Piezas con volumen fuera del predio (no importadas): {len(mqr['removed'])}.", "",
                 "## Hitos de landmarks.json que quedan sin usar (dentro del predio)", ""]
        lines += [f"- {it.get('type')} {it.get('kind', '')} s={it.get('s', it.get('s0'))} t={it.get('t', '')}".rstrip()
                  for it in lm_dropped]
        (rep_dir / f"{zone_id}_maqueta.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    rep += "\n## Limpieza de calles y senderos\n\n" + "\n".join("- " + t for t in fixes) + "\n"
    (rep_dir / f"{zone_id}_calidad.md").write_text(rep, encoding="utf-8")
    return {"manifest": manifest, "cells": cell_dicts, "osm_buildings": blds, "invented": invented, "signs": signs,
            "surfaces": surfaces, "graph": graph, "trees": trees, "out_dir": out_dir, "fixes": fixes}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zone", required=True)
    args = ap.parse_args()
    r = build(args.zone)
    m = r["manifest"]
    print(f"OK {m['zone']}: {len(m['cells'])} celdas, {len(r['osm_buildings'])} edificios OSM, "
          f"{len(r['invented'])} inventados, {len(r['trees'])} árboles, {len(r['signs'])} carteles de esquina, "
          f"{len(m['graph']['edges'])} tramos viales")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
