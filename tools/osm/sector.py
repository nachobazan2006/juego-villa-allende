"""Sector relevado de la franja del recorrido (p. ej. data/corrections/<zona>/rotondas.json): suelo calcado de la satelital,
canteros con cordón, frentes, árboles y objetos armados con "piezas". Reemplaza lo generado dentro de "zona".

Formato en docs/correcciones.md. Los carriles de OSM mandan: ningún cantero les queda encima.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points, unary_union

import areas
import comercios as com
import obras
import obras_carmen
import obras_centro
import obras_costanera
import obras_goycochea
import obras_goycoechea_sur
import obras_rio_corredor
import obras_yrigoyen
import osm
import roads

KERB_YELLOW = "#edcf66"
OBRAS = {**obras.TODAS, **obras_yrigoyen.TODAS, **obras_costanera.TODAS, **obras_goycochea.TODAS, **obras_centro.TODAS, **obras_rio_corredor.TODAS, **obras_carmen.TODAS, **obras_goycoechea_sur.TODAS}


def load(folder: Path, names: list) -> list[dict]:
    out = [OBRAS[n[5:]]() if n.startswith("obra:") else json.loads((folder / n).read_text(encoding="utf-8")) for n in names]
    for sec in out:
        for k in ("frentes", "modelos", "piezas", "muritos", "hito"):
            sec[k] = _lift(sec.get(k, []), sec.get("aclarar", 1.0))
    return out


def _lift(v, g: float):
    """El juego oscurece los colores medios: acá se aclaran para que se vean como en la foto. Los textos no llevan luz y quedan igual."""
    if isinstance(v, dict):
        return v if v.get("k") == "texto" else {k: _lift(x, g) for k, x in v.items()}
    if isinstance(v, list):
        return v if v and v[0] == "texto" else [_lift(x, g) for x in v]
    if isinstance(v, str) and len(v) == 7 and v[0] == "#":
        return "#" + "".join(f"{round(255 * (int(v[i:i + 2], 16) / 255) ** g):02x}" for i in (1, 3, 5))
    return v


def _shape(e: dict):
    if "circulo" in e:
        c, r = e["circulo"]
        return Point(c).buffer(r, 12).difference(Point(c).buffer(e.get("hueco", 0.0), 12))
    return Polygon(e["p"]).buffer(0)


def _kerb(poly, col: str, w: float = 0.24) -> list:
    out = []
    for p in osm.polygons_of(poly.buffer(-w / 2)):
        for ring in [p.exterior, *p.interiors]:
            cs = [[round(v, 2) for v in q] for q in ring.simplify(0.08).coords]
            out += [{"type": "strip", "pos": cs[k], "ring": cs[k:k + 9], "h": 0.15, "w": w, "capa": "concrete", "c": col, "solido": False}
                    for k in range(0, len(cs) - 1, 8)]
    return out


def vias(feats, area) -> tuple:
    """Calzada sin las calles de servicio y lo que ocupan los autos que circulan."""
    full, lanes = [], []
    for f in feats:
        w = roads.road_width(f.tags)
        if w is None or roads.is_skipped(f.tags) or not isinstance(f.geom, LineString) or f.tags["highway"] == "service" \
                or f.tags.get("access") == "private" or not f.geom.intersects(area):
            continue
        full.append(f.geom.buffer(w / 2, cap_style="flat"))
        lanes.append(f.geom.buffer(w / 2 - 0.75))
    return unary_union(full), unary_union(lanes)


def ground(sec: dict, feats, surf: dict, g: dict, built) -> dict:
    """Redibuja calles y suelos dentro de la zona. Devuelve los canteros ya recortados, con su cordón.
    built: huellas relevadas; donde llegan más cerca de la calle que la vereda automática, la vereda se angosta."""
    z = Polygon(sec["zona"])
    street, lanes = vias(feats, z)
    side = surf["sidewalk"].intersection(z)
    beds, new = [], {}
    for e in sec["suelo"]:
        p = _shape(e).difference(lanes)
        if e.get("tras_vereda"):
            p = p.difference(side).difference(street)
        for b in beds:
            p = p.difference(b[0])
        # las puntas finitas que deja el recorte no son canteros
        p = unary_union([q for q in osm.polygons_of(p.buffer(-0.35).buffer(0.35)) if q.area > 4.0]) if e["k"] == "green" else p
        beds.append((unary_union([q for q in osm.polygons_of(p.buffer(0)) if q.area > 0.05]), e))
    for p, e in beds:
        new.setdefault(e["k"], []).append(p)
    new = {k: unary_union(v) for k, v in new.items()}
    taken = unary_union(list(new.values()))
    # restos de vereda entre calzadas que en la foto no existen
    keep = side.difference(taken)
    keep = keep.buffer(-0.7).buffer(0.7, join_style="mitre").intersection(keep)       # sin puntas finitas
    keep = unary_union([p for p in osm.polygons_of(keep) if p.area > sec.get("vereda_min", 30.0)])
    old_side = surf["sidewalk"]
    surf["sidewalk"] = unary_union([old_side.difference(z), keep])
    surf["road"] = unary_union([surf["road"], side]).difference(taken).difference(keep)
    surf["path"] = surf["path"].difference(taken)
    for k in areas.GROUND_KINDS:
        if k != "marking":
            g[k] = g[k].difference(z)
    g["marking"] = g["marking"].difference(taken)
    for k, p in new.items():
        g[k] = unary_union([g[k], p])
    paint = unary_union([Polygon(q) for e in sec.get("sendas", []) for q in _zebra(*e)])
    g["marking"] = unary_union([g["marking"], paint])
    for k in ["parking", "plaza", "concrete"]:
        g[k] = g[k].difference(paint)
    for k in ("road", "sidewalk"):
        surf[k] = surf[k].difference(paint).difference(built)
    # sin líneas ni puntos sueltos de los recortes: con eso GEOS corta las operaciones siguientes
    solo = lambda q: unary_union(osm.polygons_of(q)).buffer(0)
    for k in areas.GROUND_KINDS:
        g[k] = solo(g[k])
    for k in ("road", "sidewalk", "path"):
        surf[k] = solo(surf[k])
    kerbs = []
    for p, e in beds:
        col = e.get("borde", KERB_YELLOW if e["k"] == "green" else None)      # "borde": null = sin cordón
        if col:
            kerbs += _kerb(p, col, e.get("borde_w", 0.24))
    return {"zona": z, "cordones": kerbs, "canteros": unary_union([p for p, e in beds if e["k"] in ("green", "dirt")]), "tomado": taken}


def _zebra(a, b, w: float) -> list:
    """Senda peatonal: bastones de 0,5 m cada 1 m entre a y b, de w metros de largo."""
    ln = math.dist(a, b)
    ux, uz = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
    h = w / 2
    out = []
    for k in range(int(ln)):
        s, e = k + 0.25, k + 0.75
        out.append([(a[0] + ux * d - uz * t, a[1] + uz * d + ux * t) for d, t in ((s, -h), (e, -h), (e, h), (s, h))])
    return out


def buildings(sec: dict) -> tuple:
    blds, props, trees, polys = [], [], [], []
    for b in sec.get("frentes", []):
        a, bb = b["a"], b["b"]
        ln = math.dist(a, bb)
        ux, uz = (bb[0] - a[0]) / ln, (bb[1] - a[1]) / ln
        d = {k: v for k, v in b.items() if k not in ("a", "b")}
        com._facade(d, a, bb, (uz, -ux), float(b["fondo"]), blds, props, trees, polys)
    for e in sec.get("nuevos", []):
        blds.append(dict(e, poly=Polygon(e["poly"]), h_src="correction", invented=False))
        polys.append(blds[-1]["poly"])
    return blds, props, trees, unary_union(polys)


def plants(sec: dict, green) -> list:
    """Árboles de los datos; el que cae justo afuera de un cantero se corre adentro."""
    inner = green.buffer(-0.7)
    out = []
    for x, z, ty in sec.get("arboles", []):
        p = Point(x, z)
        if sec.get("arboles_fijos"):
            out.append((x, z, ty))
            continue
        if not inner.contains(p):
            q = nearest_points(inner, p)[0]
            if q.distance(p) < 3.0:
                x, z = round(q.x, 2), round(q.y, 2)
            elif ty == "bush":
                continue
        out.append((x, z, ty))
    return out


def objects(sec: dict, green) -> list:
    out = []
    for o in sec.get("piezas", []):
        out.append(dict({"type": "piezas", "pos": o["pos"], "yaw": round(math.radians(o.get("yaw", 0.0)), 4),
                         "p": (sec["modelos"][o["modelo"]] if "modelo" in o else []) + o.get("p", [])}, **{c: 1 for c in ("hito", "cerca") if c in o}))
    for x0, z0, x1, z1, n, h in sec.get("pastos", []):
        line = LineString([(x0, z0), (x1, z1)])
        for q in getattr(line.intersection(green.buffer(-0.2)), "geoms", [line.intersection(green.buffer(-0.2))]):
            if q.length > 0.5:
                cs = [[round(v, 2) for v in c] for c in (q.coords[0], q.coords[-1])]
                out.append({"type": "tall_grass", "pos": cs[0], "ring": cs, "n": max(2, round(n * q.length / line.length)), "h": h})
    for ring, h, w, col, *capa in sec.get("muritos", []):
        out.append({"type": "strip", "pos": ring[0], "ring": ring, "h": h, "w": w, "capa": capa[0] if capa else "plaster", "c": col})
    return out


def hitos(secs: list) -> list:
    """Siluetas de los edificios que se ven desde varias cuadras; van en zone.json porque su celda no siempre está cargada."""
    return [[{"pos": o["pos"], "yaw": round(math.radians(o["yaw"]), 4), "p": o["p"]} for o in s["hito"]] for s in secs if s.get("hito")]


def keeps(secs: list):
    """Filtro de lo automático: afuera de los sectores todo; adentro sólo lo que pida "veredas_auto" (tipos de árbol, y con eso autos y carteles)."""
    zones = [(Polygon(s["zona"]), s.get("veredas_auto")) for s in secs]

    def ok(x, z, kind=None) -> bool:
        for area, auto in zones:
            if area.contains(Point(x, z)):
                return auto is not None and (kind is None or kind in auto)
        return True
    return ok


def parked(sec: dict) -> list:
    """Filas de estacionados: [desde, hasta, cantidad, giro en grados]."""
    cols = ["blanco", "gris", "negro", "rojo", "gris", "azul"]
    out = []
    for k, (a, b, n, yaw) in enumerate(sec.get("estacionados", [])):
        for i in range(n):
            t = (i + 0.5) / n
            out.append({"type": "parked_car", "pos": [round(a[0] + (b[0] - a[0]) * t, 2), round(a[1] + (b[1] - a[1]) * t, 2)],
                        "yaw": round(math.radians(yaw), 4), "color": cols[(i * 5 + k * 2) % len(cols)]})
    return out
