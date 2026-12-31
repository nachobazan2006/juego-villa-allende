"""Entorno de la iglesia (decisión 81): atrio y jardín, plaza Manuel Belgrano y las esquinas de Rivadavia con Tablada y Saavedra.

Trazado de la plaza (senderos, canteros, fuente, surtidores y árboles) y calles: OSM. Aspecto mirado en 34 capturas del usuario
(primero las de 2026); medidas de muros, escalones, casas y retiros, estimadas. El proyecto del concurso de 2022 no se usó.
La iglesia y la plaza cruzan el borde de la zona original: partir() reparte cada sector entre el cuadrado ("base") y la franja.
"""
from __future__ import annotations

import functools
import json
import math

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import obras_iglesia as igl
from obras import DARK, STEEL, WHITE, Obra
from obras_centro import vid
from obras_goycochea import maceta, murete, poste, seto
from obras_yrigoyen import B, P, bars, glass, hip, strips
from zone import ROOT, Projector, load_zone

CUADRADO = box(-500, -500, 500, 500)
LV, LADR, GRIS, HORM = "ladrillo_viejo", "#e2d6d0", "#a7a39b", "#c9c2b5"
TEJA, VERDE, HIERRO = "#d9a083", "#3f5f45", "#2c3a33"


@functools.lru_cache(1)
def _osm():
    """(caminos por número, nodos con etiqueta) de la descarga original, en metros."""
    raw = ROOT / "data/raw/polideportivo"
    z = load_zone("polideportivo")
    pr = Projector(z["center_lat"], z["center_lon"])
    d = json.loads((raw / json.loads((raw / "meta.json").read_text("utf-8"))["file"]).read_text("utf-8"))["elements"]
    xy = {e["id"]: pr.to_xz(e["lat"], e["lon"]) for e in d if e["type"] == "node"}
    return {e["id"]: ([xy[i] for i in e["nodes"]], e.get("tags", {})) for e in d if e["type"] == "way"}, [(xy[e["id"]], e["tags"]) for e in d if e["type"] == "node" and e.get("tags")]


def _anillo(g):
    return [[round(x, 2), round(z, 2)] for x, z in g.exterior.coords[:-1]]


def _partes(g):
    return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 0.05]


def piso(k, g, **extra):
    """Suelo de un polígono; los que tienen agujeros se cortan en dos para que el contorno alcance."""
    out = []
    for p in _partes(g):
        if p.interiors:
            x0, z0, x1, z1 = p.bounds
            c = p.interiors[0].centroid.x
            for q in (p.intersection(box(x0 - 1, z0 - 1, c, z1 + 1)), p.intersection(box(c, z0 - 1, x1 + 1, z1 + 1))):
                out += piso(k, q, **extra)
        else:
            out.append(dict({"k": k, "p": _anillo(p), "borde": None}, **extra))
    return out


def partir(sec: dict, base: bool) -> dict:
    """La parte del sector que cae en el cuadrado original o la que cae en la franja."""
    corte = CUADRADO if base else Polygon(sec["zona"]).buffer(5).difference(CUADRADO)
    adentro = lambda x, z: CUADRADO.contains(Point(x, z)) is base
    out = dict(sec, base=base, hito=sec.get("hito", []) if base else [], zona=_anillo(max(_partes(Polygon(sec["zona"]).intersection(corte)), key=lambda p: p.area)))
    out["suelo"] = [dict(e, p=_anillo(q)) for e in sec.get("suelo", []) for q in _partes(Polygon(e["p"]).buffer(0).intersection(corte))]
    out["piezas"] = [o for o in sec.get("piezas", []) if adentro(*o["pos"])]
    out["arboles"] = [t for t in sec.get("arboles", []) if adentro(t[0], t[1])]
    out["muritos"] = [m for m in sec.get("muritos", []) if adentro(*m[0][0])]
    out["frentes"] = [f for f in sec.get("frentes", []) if adentro((f["a"][0] + f["b"][0]) / 2, (f["a"][1] + f["b"][1]) / 2)]
    autos = []
    for a, b, n, yaw in sec.get("estacionados", []):          # de a uno, para que cada auto quede de su lado
        for i in range(n):
            q = [a[j] + (b[j] - a[j]) * (i + 0.5) / n for j in (0, 1)]
            if adentro(*q):
                autos.append([q, q, 1, yaw])
    out["estacionados"] = autos
    return out


COMUN = {"aclarar": 0.62, "vereda_min": 3.0, "arboles_fijos": True}


# ---------------------------------------------------------------- piezas de la plaza

def farol_doble(k, x, z, luz=True):
    """Columna verde con dos brazos."""
    k.cyl(x, 0, z, 0.09, 5.6, VERDE, "metal"); k.cyl(x, 0, z, 0.16, 0.8, VERDE, "metal"); k.hit(x - 0.1, x + 0.1, 0, 3, z - 0.1, z + 0.1)
    k.box(x - 1.3, x + 1.3, 5.45, 5.55, z - 0.04, z + 0.04, VERDE, "metal")
    for s in (-1.2, 1.2):
        k.box(x + s - 0.35, x + s + 0.35, 5.5, 5.64, z - 0.14, z + 0.14, "#b9bdbb", "metal"); k.box(x + s - 0.28, x + s + 0.28, 5.47, 5.5, z - 0.1, z + 0.1, "#fff0d0", "luz")
    if luz:
        k.luz(x, 5.3, z, 13, "#ffe0ae", 1.2, 0.55)


def globo(k, x, z, y=0.0, h=3.0, luz=True, col=VERDE):
    k.cyl(x, y, z, 0.06, h, col, "metal"); k.ball(x, y + h + 0.2, z, 0.22, "#f3ead6", "luz")
    if luz:
        k.luz(x, y + h + 0.2, z, 8, "#ffe6bd", 0.9, 0.7)


def banco(k, x, z, w=1.8, col=GRIS):
    """Bloque de hormigón gris."""
    k.box(x - w / 2, x + w / 2, 0, 0.45, z - 0.27, z + 0.27, col, "concrete", True); k.box(x - w / 2 - 0.03, x + w / 2 + 0.03, 0.4, 0.48, z - 0.3, z + 0.3, "#bdb9b0", "concrete")


def chorro(k, x, z, y=0.42, h=1.7):
    """Surtidor: penacho blanco sobre su boquilla."""
    k.cyl(x, y - 0.1, z, 0.05, 0.16, STEEL, "metal")
    k._put(x, z, lambda a, b: ["agua", [round(x - a, 3), y, round(z - b, 3)], h])


def bandera(k, x, z, h, franjas, sol=False):
    k.cyl(x, 0.35, z, 0.05, h, "#c9cccd", "metal"); k.ball(x, h + 0.42, z, 0.09, "#d9c27a", "metal")
    n = len(franjas)
    for i, c in enumerate(franjas):                       # tela con dos pliegues
        y1 = h + 0.2 - i * 1.05 / n
        for j, (a, b, g) in enumerate(((0.06, 0.6, 8), (0.6, 1.15, -9), (1.15, 1.65, 7))):
            z0, z1 = z + (0, 0.1, 0.0)[j], z + (0.1, 0.0, 0.08)[j]
            k.face([(x + a, y1 - 1.05 / n - j * 0.05, z0), (x + b, y1 - 1.05 / n - (j + 1) * 0.05, z1), (x + b, y1 - (j + 1) * 0.05, z1), (x + a, y1 - j * 0.05, z0)], c)
    if sol:
        for s in (-0.02, 0.03):
            k.box(x + 0.78, x + 0.96, h - 0.5, h - 0.32, z + 0.06 + s, z + 0.07 + s, "#e0b23c", "plain", False, 45)


def cantero_ladrillo(k, x0, x1, z0, z1, h, y=0.0, plantas=0, col=LADR):
    k.box(x0, x1, y, y + h, z0, z1, col, LV, True); k.box(x0 - 0.05, x1 + 0.05, y + h, y + h + 0.08, z0 - 0.05, z1 + 0.05, "#c7ada0", LV); k.box(x0 + 0.2, x1 - 0.2, y + h + 0.05, y + h + 0.1, z0 + 0.2, z1 - 0.2, "#7a6248", "tierra_clara")
    for i in range(plantas):
        a = x0 + (x1 - x0) * (i + 0.5) / plantas
        k.ball(a, y + h + 0.38, (z0 + z1) / 2, 0.42, ("#6f9a3c", "#8aa83f", "#5f8740")[i % 3], "grass")


# ---------------------------------------------------------------- plaza Belgrano

ESQ = [(-441.5, 410.2), (-348.4, 443.0), (-381.8, 536.6), (-475.3, 502.3)]
PINOS = "pine"


def _especie(i, x, z):
    """Especie por zona de la satelital y de las fotos: pinos y cedros al norte y este, copas anchas al sur, palmeras junto a la fuente."""
    if math.dist((x, z), (-450.4, 470.2)) < 1:
        return "lapacho"
    if math.dist((x, z), (-392.5, 485.5)) < 1 or math.dist((x, z), (-394.9, 452.7)) < 1:
        return "cipres"
    if math.dist((x, z), (-402.5, 446.1)) < 1 or math.dist((x, z), (-387.8, 473.5)) < 1 or math.dist((x, z), (-431.8, 491.8)) < 1:
        return "pindo"
    if z < 455 and x > -432:
        return ("pine", "cedro", "tall", "pine", "tipa", "casuarina")[i % 6]
    if x > -392:
        return ("tall", "pine", "paraiso", "cedro", "street", "tipa")[i % 6]
    if z > 498:
        return ("tipa", "street", "paraiso", "tall", "ligustro", "round")[i % 6]
    return ("tipa", "round", "tall", "jacaranda", "paraiso")[i % 5]


@functools.lru_cache(1)
def _plaza() -> dict:
    ways, nodes = _osm()
    manzana = Polygon(ESQ)
    zona = manzana.buffer(3.4, join_style="mitre")
    plaza = Polygon(ways[304681475][0]).buffer(0)
    poly = lambda i: Polygon(ways[i][0]).buffer(0)
    verdes, solado = [], []
    for i in list(range(1302169672, 1302169710)) + list(range(1302174987, 1302175014)):
        if i not in ways or ways[i][0][0] != ways[i][0][-1]:
            continue
        t = ways[i][1]
        if t.get("natural") == "water":
            agua = poly(i)
        elif t.get("landuse") == "grass":
            verdes.append(poly(i))
        elif t.get("highway") == "pedestrian":
            solado.append(poly(i))
    plataforma = poly(1302169709)
    pasto = unary_union(verdes).difference(agua)
    camino = plaza.difference(pasto).difference(agua.buffer(0.02)).difference(plataforma.buffer(0.02))
    # lugares para estacionar en 90°: de la calzada al borde de la plaza, en tres lados
    calle = LineString(ESQ + ESQ[:1]).buffer(3.5, join_style="mitre")
    lado_iglesia = Polygon([(-441.5, 410.2), (-475.3, 502.3), (-466.5, 505.5), (-432.7, 413.4)])
    playa = manzana.difference(calle).difference(plaza).difference(lado_iglesia)
    suelo = piso("walkway", camino.buffer(0.03)) + piso("walkway", manzana.intersection(lado_iglesia).difference(calle).difference(plaza)) + piso("green", pasto) + piso("parking", playa)

    o = Obra((0, 0), (1, 0))                               # en coordenadas del mapa
    # fuente en medialuna: borde bajo de ladrillo, interior celeste y agua verdosa
    muritos = strips(LineString(agua.buffer(-0.16).exterior.coords), 0.52, 0.32, "#bf9a86", LV) + strips(LineString(agua.buffer(-0.42).exterior.coords), 0.46, 0.2, "#7fa9ae", "plain")
    espejo = agua.buffer(-0.5)
    for p in _partes(espejo.simplify(0.08)):
        c = p.representative_point()
        o.slab([(round(x, 2), round(z, 2)) for x, z in p.exterior.coords[:-1]], 0.28, 0.36, "#b5a77c", None, "water", 3.0)
    for (x, z), t in nodes:
        if t.get("amenity") == "fountain" and plaza.contains(Point(x, z)):
            chorro(o, x, z)
    # cordón bajo de los canteros
    for g in _partes(pasto):
        muritos += strips(LineString(g.buffer(-0.07).exterior.coords), 0.1, 0.14, "#c4b9ab", "concrete")
    # muretes curvos de ladrillo con plantas, junto a la fuente (fotos 22 y 23)
    for i in (1302169698, 1302169699, 1302169700, 1302169701):
        c = poly(i).centroid
        o.cyl(c.x, 0, c.y, 1.45, 0.62, LADR, LV); o.cyl(c.x, 0.62, c.y, 1.5, 0.08, "#c7ada0", LV); o.cyl(c.x, 0.7, c.y, 1.25, 0.03, "#7a6248", "tierra_clara"); o.hit(c.x - 1.2, c.x + 1.2, 0, 0.7, c.y - 1.2, c.y + 1.2)
        for a in range(5):
            o.ball(c.x + 0.8 * math.cos(a * 1.257), 0.95, c.y + 0.8 * math.sin(a * 1.257), 0.36, ("#7f9a3f", "#c8a53a", "#668a42")[a % 3], "grass")

    # plataforma cívica: x = derecha de quien viene de Del Carmen, z = 0 en el primer escalón
    k = Obra((-418.4, 460.5), (-0.339, 0.941), o.bag)
    h, a, b, zf = 0.6, 3.2, 16.2, -16.5
    k.box(a, b, 0, h, zf, -2.3, LADR, LV, True); k.box(a - 0.06, b + 0.06, h, h + 0.05, zf - 0.06, -2.2, "#d9cdbd", "pavers")
    for i in range(4):
        k.box(a, b, 0.15 * i, 0.15 * (i + 1), -2.3, -0.58 * i, "#d2b7a6", LV); k.box(a, b, 0.15 * (i + 1) - 0.03, 0.15 * (i + 1) + 0.005, -0.58 * i - 0.3, -0.58 * i + 0.03, "#c9bfb0", "concrete")
    k.ramp(a, b - 2.0, 0.0, -2.3, 0, h + 0.03); k.ramp(b - 2.0, b - 0.3, 0.9, -2.3, 0, h + 0.05, "#c4b9a6")
    for s, xs in ((-1, (0.0, 1.0, 2.1, 3.2)), (1, (19.4, 18.4, 17.3, 16.2))):       # canteros escalonados a los lados
        for i in range(3):
            x0, x1 = sorted((xs[i], xs[i + 1]))
            cantero_ladrillo(k, x0, x1, -2.6 + 0.3 * i, -0.2 - 0.5 * i, 0.55 + 0.35 * i, 0, 1)
    k.cyl(6.2, h, -8.2, 1.75, 0.3, "#b9654f", LV); k.cyl(6.2, h + 0.3, -8.2, 1.8, 0.05, "#c98a74", LV)
    q = Obra(k.w(6.2, -8.2), (-0.339, 0.941), o.bag)
    bandera(q, -0.9, 0.0, 8.2, ("#7fb4dd", "#f4f4f1", "#7fb4dd"), True); bandera(q, 0.9, 0.2, 8.0, ("#c23a34",)); q.cyl(0, 0.9, 0.5, 0.05, 8.4, "#c9cccd", "metal"); q.hit(-1.6, 1.6, 0, 3, -1.4, 1.4)
    cantero_ladrillo(k, 9.6, 12.6, -15.9, -15.2, 0.95, h, 0); k.box(10.2, 10.7, h + 0.35, h + 0.65, -15.2, -15.17, "#4a4a48", "metal"); cantero_ladrillo(k, 12.6, 15.6, -15.6, -14.0, 0.55, h, 3)
    cantero_ladrillo(k, 3.6, 5.2, -15.9, -13.6, 0.5, h, 2); k.rail(a + 0.1, b - 0.1, h, zf + 0.1, VERDE, 0.95, 1.7)
    for x in (1.2, 18.2):
        globo(k, x, -4.6, 0.0, 3.2)

    # faroles, bancos, cestos y cartel por los senderos
    for x, z in ((-447.5, 456.5), (-450.8, 484.5), (-436.0, 498.0), (-412.0, 510.6), (-391.0, 507.0), (-380.5, 485.6), (-375.0, 462.0), (-397.5, 440.5), (-424.0, 429.4), (-426.5, 452.0), (-428.6, 490.2), (-404.0, 497.5), (-385.6, 465.5)):
        farol_doble(o, x, z)
    c = Obra((-450.9, 454.0), (-0.339, 0.941), o.bag)       # hacia Del Carmen: bloques grises a los lados de la explanada
    for x in (1.2, 3.6, 10.8, 13.2):
        banco(c, x, -1.5)
    for (x, z), g in (((-436.5, 458.5), -20), ((-441.5, 478.5), -20), ((-428.0, 456.6), 50), ((-389.6, 476.0), 90), ((-396.0, 493.8), -40), ((-412.5, 497.0), 0), ((-409.0, 447.8), 0), ((-396.8, 452.6), 40), ((-378.9, 469.0), 70), ((-384.0, 499.0), 70), ((-440.5, 441.5), 110)):
        r = math.radians(g)
        banco(Obra((x, z), (math.cos(r), math.sin(r)), o.bag), 0, 0, 1.7, "#b7a99a")
    for x, z in ((-446.0, 461.0), (-425.0, 494.0), (-393.8, 459.0), (-376.8, 487.0)):
        o.cyl(x, 0, z, 0.24, 0.85, VERDE, "metal"); o.cyl(x, 0.85, z, 0.27, 0.06, DARK, "metal")
    e = Obra((-462.6, 492.0), (-0.339, 0.941), o.bag)       # esquina de Alsina: bolardos amarillos
    for i in range(7):
        x, z = -2.0 + i * 1.7, 2.1
        e.cyl(x, 0, z, 0.13, 0.7, "#e2b32e"); e.ball(x, 0.74, z, 0.15, "#e2b32e"); e.hit(x - 0.13, x + 0.13, 0, 0.85, z - 0.13, z + 0.13)
    n = Obra((-441.0, 420.8), (-0.339, 0.941), o.bag)       # cartel municipal y bolardos de la esquina de Saavedra
    n.box(-0.05, 0.05, 0, 2.3, -0.05, 0.05, VERDE, "metal"); n.box(1.35, 1.45, 0, 2.3, -0.05, 0.05, VERDE, "metal"); n.box(-0.05, 1.45, 1.0, 2.25, -0.03, 0.05, "#dfe5df"); n.box(0.05, 1.35, 1.85, 2.15, 0.05, 0.07, "#4f8a58"); n.box(0.05, 1.35, 1.1, 1.75, 0.05, 0.07, "#a9c4a4")
    for i in range(4):
        x = -4.2 + i * 1.5
        n.cyl(x, 0, 1.0, 0.13, 0.7, "#e2b32e"); n.ball(x, 0.74, 1.0, 0.15, "#e2b32e")
    # cajones: rayas blancas y autos en 90°
    autos = []
    for (p, q2), desde, hasta, llenos in (((ESQ[0], ESQ[1]), 14, 84, 0.6), ((ESQ[1], ESQ[2]), 16, 86, 0.65), ((ESQ[2], ESQ[3]), 14, 86, 0.55)):
        ln = math.dist(p, q2)
        f = Obra(p, ((q2[0] - p[0]) / ln, (q2[1] - p[1]) / ln), o.bag)         # z hacia el centro de la manzana
        n2 = int((hasta - desde) / 2.6)
        for i in range(n2 + 1):
            x = desde + i * 2.6
            w = f.w(x, 4.9)
            if playa.contains(Point(w)):
                f.box(x - 0.05, x + 0.05, 0.025, 0.04, 3.6, 6.3, WHITE)
            c2 = f.w(x + 1.3, 5.0)
            if i < n2 and playa.contains(Point(c2)) and (i * 37 + int(ln)) % 100 < llenos * 100:
                autos.append([c2, c2, 1, f.yaw + (180 if i % 5 == 2 else 0)])
    # árboles mapeados
    arboles = []
    i = 0
    estorbo = unary_union([camino.buffer(0.2), agua.buffer(0.8), plataforma])
    for (x, z), t in nodes:
        if t.get("natural") == "tree" and plaza.contains(Point(x, z)):
            i += 1
            if estorbo.contains(Point(x, z)):
                near = min(_partes(pasto.buffer(-0.7)), key=lambda g: g.distance(Point(x, z)))
                q3 = near.exterior.interpolate(near.exterior.project(Point(x, z)))
                if q3.distance(Point(x, z)) > 4:
                    continue
                x, z = q3.x, q3.y
            arboles.append((round(x, 2), round(z, 2), _especie(i, x, z)))
    for x, z, t in ((-421.5, 458.8, "palm"), (-427.5, 480.6, "palm"), (-419.0, 488.6, "cortadera"), (-400.8, 495.6, "cortadera"), (-399.0, 456.0, "cortadera"), (-436.5, 494.0, "santarita"), (-388.5, 482.8, "bush"), (-386.0, 463.8, "bush"), (-428.0, 440.0, "bush"), (-434.0, 445.0, "bush"), (-452.0, 489.6, "bush")):
        if pasto.contains(Point(x, z)):
            arboles.append((x, z, t))
    return dict(COMUN, zona=_anillo(zona), suelo=suelo, piezas=list(o.bag.values()), muritos=muritos, arboles=arboles, estacionados=autos, quitar_edificios=[])


# ---------------------------------------------------------------- atrio de la iglesia

@functools.lru_cache(1)
def _iglesia() -> dict:
    k = igl.Hito(igl.O, igl.R)
    q = Obra(igl.O, igl.R)
    pol = lambda pts: Polygon([q.w(*p) for p in pts])
    zona = pol([(-34, 17.2), (30.9, 17.2), (30.9, -52), (-34, -52)])
    # reja sobre murete beige, con la entrada hundida en curva frente al portal
    cx = igl.CX
    curva = [(cx + 4.7 * math.cos(math.radians(a)), 12.2 + 2.9 * -math.sin(math.radians(a))) for a in range(180, -1, -20)]
    izq = [(-10.4, -4.0), (-10.4, 12.2)] + curva[:4]
    der = curva[-4:] + [(29.0, 12.2), (30.7, 10.6), (30.7, -17.0)]
    patio = pol([(-10.4, -4), (-10.4, 12.2)] + curva + [(29.0, 12.2), (30.7, 10.6), (30.7, -40), (24, -40), (24, -4)])
    atrio = unary_union([pol([(-2.5, 0), (cx - 4.7, 12.2)] + curva[1:-1] + [(cx + 4.7, 12.2), (20.6, 0)]), pol([(-2.5, 1.5), (20.6, 1.5), (20.6, -1.3), (-2.5, -1.3)])])
    verde = patio.difference(atrio).buffer(0)
    vereda = pol([(-10.4, 13.7), (-10.4, 12.2)] + curva + [(29.0, 12.2), (30.7, 10.6), (30.7, 13.7)])
    fondo = pol([(-10.4, -4), (24, -4), (24, -40), (30.7, -40), (30.7, -52), (-34, -52), (-34, -14), (-10.4, -14)])
    suelo = piso("lajas", atrio) + piso("green", verde) + piso("walkway", vereda) + piso("green", fondo.difference(verde)) + piso("concrete", pol([(-34, 13.6), (-10.4, 13.6), (-10.4, -14), (-34, -14)]))
    # detrás de la fuente de la vereda de Mariano Moreno queda la automática

    def reja(pts, alto=1.75):
        for a, b in zip(pts, pts[1:]):
            ln = math.dist(a, b)
            if ln < 0.2:
                continue
            f = k.side(a, b)
            f.box(0, ln, 0, 0.55, -0.14, 0.14, "#cdb9a2", "plaster"); f.box(-0.02, ln + 0.02, 0.55, 0.63, -0.18, 0.18, "#dccbb6", "concrete")
            for y in (0.78, 1.5, alto + 0.18):
                f.box(0, ln, y, y + 0.045, -0.02, 0.02, HIERRO, "metal")
            n = max(1, round(ln / 0.17))
            for i in range(n):
                x = ln * (i + 0.5) / n
                f.box(x - 0.012, x + 0.012, 0.63, alto + (0.42 if i % 2 else 0.3), -0.012, 0.012, HIERRO, "metal")
            m = max(1, round(ln / 4.6))
            if ln > 3:
                for i in range(m + 1):                    # pilares calados con bola
                    x = ln * i / m
                    for s in (-0.13, 0.13):
                        f.box(x + s - 0.03, x + s + 0.03, 0.6, 2.5, -0.03, 0.03, HIERRO, "metal")
                    f.box(x - 0.2, x + 0.2, 2.5, 2.58, -0.2, 0.2, HIERRO, "metal"); f.ball(x, 2.82, 0, 0.25, "#cfa98e", "plaster")
                    if i % 2 == 0:
                        q.side(a, b).luz(x, 2.8, 0.4, 7, "#ffdcae", 0.7, 0.35)
            q.side(a, b).hit(0, ln, 0, 2.2, -0.1, 0.1)
    reja(izq); reja(der)
    # portón: dos hojas con arabescos y arco de hierro
    a, b = curva[3], curva[-4]
    f = k.side(a, b)
    w = math.dist(a, b)
    for x in (0.0, w):
        for dx in (-0.22, 0.22):
            for dz in (-0.22, 0.22):
                f.box(x + dx - 0.04, x + dx + 0.04, 0, 3.1, dz - 0.04, dz + 0.04, HIERRO, "metal")
        f.box(x - 0.34, x + 0.34, 3.1, 3.22, -0.34, 0.34, HIERRO, "metal"); f.box(x - 0.17, x + 0.17, 3.25, 3.7, -0.17, 0.17, "#f0e2be", "luz"); f.cono(x, 3.7, 0, 0.3, 0.03, 0.35, HIERRO, "metal")
    f.box(0.3, w - 0.3, 0.05, 1.15, -0.03, 0.03, HIERRO, "metal")
    for i in range(round((w - 0.6) / 0.15) + 1):
        x = 0.3 + i * 0.15
        top = 2.35 + 0.75 * math.sin(math.pi * x / w)
        f.box(x - 0.014, x + 0.014, 1.15, top, -0.014, 0.014, HIERRO, "metal")
    arco = [(w * t / 10, 2.4 + 0.85 * math.sin(math.pi * t / 10)) for t in range(11)]
    for p, r in zip(arco, arco[1:]):
        igl.barra(f, *p, *r, 0.07, -0.03, 0.03, HIERRO, "metal")
    for x in (w * 0.3, w * 0.7):
        igl.aro(f, x, 1.85, 0.32, 0.27, -0.03, 0.03, HIERRO, "metal", 12); f.box(x - 0.05, x + 0.05, 1.62, 2.05, -0.03, 0.03, "#8d8a78", "metal")
    igl.aro(f, w / 2, 3.5, 0.3, 0.24, -0.03, 0.03, HIERRO, "metal", 12); igl.cruz(f, w / 2, 3.75, 0, 0.55, HIERRO)
    q.side(a, b).hit(0, w, 0, 2.6, -0.1, 0.1)
    f.box(w / 2 - 0.02, w / 2 + 0.02, 0.05, 3.1, -0.05, 0.05, DARK, "metal")

    # jardín: dos cipreses altísimos, palmeritas y matas
    arb = [(24.8, 5.6, "cipres"), (23.4, 3.6, "cipres"), (28.0, 0.0, "pine"), (27.0, -8.5, "round"), (28.4, -14.5, "ligustro"), (-6.6, 7.6, "santarita"), (-8.4, 2.0, "bush"), (1.0, 10.2, "bush"), (-3.6, 10.6, "bush"), (22.0, 9.8, "bush"), (18.6, 10.4, "cortadera"), (26.4, 9.8, "cortadera"), (21.8, 6.4, "bush"), (26.8, 3.0, "bush"), (22.6, -1.5, "bush"), (25.4, -4.0, "cortadera"),
           (-15.0, -20.0, "tipa"), (-20.0, -30.0, "tall"), (-10.0, -28.0, "round"), (-24.0, -42.0, "paraiso"), (6.0, -50.5, "round"), (24.0, -47.0, "street")]
    # salón parroquial de al lado: bajo, beige, techo de chapa y el tanque con visera (foto 30)
    q.box(-33, -14, 0, 3.2, -13, 3.5, "#c3ab98", "plaster", True); q.box(-33.4, -13.6, 3.2, 3.45, -13.4, 4.1, "#d6cec2", "corrugated"); q.box(-16.5, -14.6, 3.2, 6.6, -1.0, 0.9, "#bda491", "plaster"); q.box(-17.4, -13.7, 6.6, 6.85, -1.9, 1.8, "#c9b5a4", "concrete"); q.box(-16.3, -14.8, 6.85, 7.9, -0.8, 0.7, "#bda491", "plaster")
    for x in (-31, -27.5, -24, -20.5):
        q.box(x, x + 1.8, 1.0, 2.3, 3.5, 3.56, "#54655c", "glass")
    q.box(-17.6, -15.6, 0, 2.3, 3.5, 3.57, "#5b4a3f", "door"); murete(q, -34, -10.5, 1.0, 13.3, "#c3ab98"); bars(q, -34, -10.5, 1.0, 2.0, 13.2, HIERRO, 0.24)
    # postes y tendido sobre Del Carmen
    for i, x in enumerate((-30, -4.5, 26.5)):
        p = Obra(q.w(x, 15.6), (igl.R[0], igl.R[1]), q.bag); poste(p, 0, 0, 8.6, "#8a6f5a")
        if i < 2:
            for z in (-0.8, 0, 0.8):
                p.box(0, (25.5, 31.0)[i], 7.75, 7.775, z - 0.012, z + 0.012, "#26272a")
        p.box(-0.04, 0.04, 6.4, 6.48, 0, 2.3, "#9aa0a3", "metal"); p.box(-0.12, 0.12, 6.36, 6.5, 1.9, 2.6, "#b5babb", "metal"); p.box(-0.08, 0.08, 6.33, 6.36, 1.95, 2.55, "#fff0d0", "luz"); p.luz(0, 6.2, 3.0, 17, "#ffe0b0", 1.3, 0.5)
    piezas = igl.iglesia(k.bag) + [o for o in q.bag.values()]
    return dict(COMUN, zona=_anillo(zona), suelo=suelo, piezas=piezas, arboles=[(*q.w(x, z), t) for x, z, t in arb], quitar_edificios=["way/1302627428"], hito=igl.lejos())


# ---------------------------------------------------------------- Rivadavia, entre Tablada y Saavedra

RO, RU = (-314.5, 348.6), (-0.3380, 0.9411)


def G(s, t):
    """s = metros por Rivadavia desde Tablada hacia Saavedra; t = metros hacia el este del eje."""
    return (round(RO[0] + RU[0] * s + RU[1] * t, 2), round(RO[1] + RU[1] * s - RU[0] * t, 2))


class Barrio:
    def __init__(self):
        self.fr, self.bag, self.trees, self.suelo, self.autos = [], {}, [], [], []

    def eje(self, a, b):
        return Obra(a, (b[0] - a[0], b[1] - a[1]), self.bag)

    def lado(self, donde, s0, s1, atras=0.0):
        """Frente con x desde la izquierda de quien mira. O/E = veredas de Rivadavia (s0 < s1); N/S = veredas de Tablada (acá s0, s1 son t)."""
        d = (6.1 if donde in "OE" else 7.1) + atras       # la calzada de Tablada es más ancha
        a, b = {"O": ((s1, -d), (s0, -d)), "E": ((s0, d), (s1, d)), "S": ((d, s1), (d, s0)), "N": ((-d, s0), (-d, s1))}[donde]
        return self.eje(G(*a), G(*b)), s1 - s0

    def casa(self, i, o, x0, x1, atras, fondo, h, col, det=(), **k):
        """Volumen con frente propio a 'atras' metros de la línea municipal."""
        c = o.side((x0, -atras), (x1, -atras))
        self.fr.append({"id": "riv-" + i, "a": c.w(0, 0), "b": c.w(x1 - x0, 0), "fondo": fondo, "h": h, "pared": col, "locales": [{"w": 1, "frente": "pared"}], "detalles": list(det), **k})
        return c

    def piso(self, k, o, x0, x1, z0, z1):
        self.suelo += [{"k": k, "p": [list(o.w(*p)) for p in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], "borde": None, "tras_vereda": True}]

    def arbol(self, o, x, z, t):
        self.trees.append((*o.w(x, z), t))


def visera(k, x0, x1, y, sale=0.7, col="#e9dfc4", d=0.28):
    k.box(x0, x1, y, y + d, -0.2, sale, col, "plaster")


def ventana(x0, x1, y0=0.9, y1=2.2, marco=WHITE, reja=True, c="#4d5a62"):
    out = glass(x0, x1, y0, y1, 2, marco, c)
    return out + ([B(x0 + (x1 - x0) * i / 6 - 0.015, x0 + (x1 - x0) * i / 6 + 0.015, y0, y1, 0.12, 0.15, "#2b2d30", "metal") for i in range(7)] if reja else [])


def persiana(x0, x1, y0, y1, col="#7a4a30"):
    """Ventana con hojas de madera abiertas."""
    w = (x1 - x0) * 0.27
    return [P(x0, x0 + w, y0, y1, col, "slats"), P(x1 - w, x1, y0, y1, col, "slats")] + glass(x0 + w, x1 - w, y0, y1, 1, col)


def reja(k, x0, x1, z=0.0, muro=0.5, alto=1.7, mcol="#b98a72", mtex="brick", col="#26282b", paso=0.17):
    if muro:
        murete(k, x0, x1, muro, z, mcol, mtex)
    bars(k, x0, x1, muro, alto, z - 0.1, col, paso)
    for y in (muro + 0.15, alto - 0.12):
        k.box(x0, x1, y, y + 0.04, z - 0.12, z - 0.08, col, "metal")
    k.hit(x0, x1, 0, alto, z - 0.16, z - 0.04)


def chimenea(k, x, z, y, h=1.6, w=1.1, col="#c08268", tex="brick"):
    k.box(x - w / 2, x + w / 2, y, y + h, z - 0.4, z + 0.4, col, tex); k.box(x - w / 2 - 0.06, x + w / 2 + 0.06, y + h, y + h + 0.1, z - 0.46, z + 0.46, "#b9b0a2", "concrete")


def tanque(k, x, z, y, col="#eceae4", h=1.3, r=0.55, base="#e6e2d8"):
    k.box(x - 0.7, x + 0.7, y, y + 0.9, z - 0.7, z + 0.7, base, "plaster"); k.cyl(x, y + 0.9, z, r, h, col); k.cyl(x, y + 0.9 + h, z, r * 0.7, 0.15, col)


def cobertizo(k, x0, x1, z0, z1, y0, y1, col="#b9bcbb", tex="corrugated", poste_col=WHITE):
    """Techito inclinado: y0 en la calle (z1), y1 contra la casa (z0)."""
    k.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z0), (x0, y1, z0)], col, tex); k.box(x0, x1, y0 - 0.12, y0 + 0.02, z1 - 0.06, z1, "#8d9092", "metal")
    for x in (x0 + 0.12, x1 - 0.12):
        k.box(x - 0.1, x + 0.1, 0, y0, z1 - 0.25, z1 - 0.05, poste_col, "plaster", True)


def _oeste(q: Barrio) -> None:
    """Vereda de la iglesia. x corre de Saavedra (izquierda) a Tablada."""
    o, w = q.lado("O", 8.0, 94.0)
    X = lambda s: 94.0 - s
    # esquina de Saavedra: casa de ladrillo blanco con torre de piedra y jardín a los dos lados (fotos 17 y 19)
    cr = "#ece7d8"
    k = q.casa("saavedra-99", o, 1.6, 10.6, 1.9, 11, 2.9, cr, [B(0, 9, 0, 0.5, 0, 0.1, "#d9cfae", "piedra")] + ventana(0.9, 2.3) + ventana(4.4, 5.9) + ventana(6.7, 8.2))
    hip(k, -0.5, 9.5, -11.5, 0.6, 2.85, 4.5, 3.0, TEJA); k.box(-0.35, 1.0, 0, 4.4, -1.6, 0.25, "#ddd0b4", "piedra", True); k.box(-0.45, 1.1, 4.4, 4.52, -1.7, 0.35, "#cfc4a8", "concrete"); tanque(k, 5.2, -6.5, 3.8)
    f = k.side((0, -11), (0, 0))                          # costado sobre Saavedra
    for x in (1.2, 6.6):
        f.box(x, x + 1.5, 0.9, 2.2, 0, 0.05, "#4d5a62", "glass"); bars(f, x, x + 1.5, 0.9, 2.2, 0.1, "#2b2d30", 0.22)
    f.box(4.2, 5.2, 0.05, 2.2, 0, 0.05, "#7a3f2c", "door"); f.box(2.9, 6.2, 2.5, 2.62, 0, 1.4, cr, "plaster")
    for x in (3.0, 6.1):
        f.box(x - 0.05, x + 0.05, 0, 2.5, 1.25, 1.35, WHITE, "metal")
    q.piso("green", o, -1.5, 10.6, -2, 0)
    for a, b in (((-0.4, -15), (-0.4, 0.0)), ((-0.4, 0.0), (10.6, 0.0))):
        g = o.side(a, b); g.box(0, math.dist(a, b), 0, 0.5, -0.24, 0, "#e3dcc0", "ladrillo_viejo", True)
    for x, z in ((0.6, -0.8), (3.0, -0.9), (5.6, -0.8), (8.4, -0.9), (0.4, -5.0), (0.4, -9.0)):
        q.arbol(o, x, z, "bush")
    q.arbol(o, 0.9, -12.5, "pindo"); q.arbol(o, -1.6, 1.6, "pindo")
    # garaje blanco y cochera oscura con glicina
    k = q.casa("garaje", o, 10.6, 14.6, 0.4, 6, 3.0, "#f0eee8", [P(0.6, 3.4, 0.05, 2.35, "#e2ddd0", "garage", 1, 0.05), B(-0.05, 4.05, 2.7, 3.1, 0, 0.35, "#f4f2ec", "plaster"), B(0, 0.4, 0, 2.7, 0, 0.08, "#e3dcc0", "ladrillo_viejo"), B(3.6, 4.0, 0, 2.7, 0, 0.08, "#e3dcc0", "ladrillo_viejo")])
    cobertizo(o, 14.8, 18.2, -6, -0.2, 2.35, 2.5, "#4b5148", "corrugated", "#3b3f3c"); q.piso("ladrillo", o, 14.6, 18.4, -6, 0)
    # lapacho, portón verde, enredadera y chapas: terreno con pindó (foto 16)
    q.arbol(o, 18.6, -1.6, "lapacho"); o.box(18.4, 21.2, 0, 1.9, -0.15, -0.05, "#4f8a72", "metal", True); seto(o, 21.4, 23.8, -0.6, 2.3)
    o.box(23.8, 26.4, 0, 2.0, -0.16, -0.08, "#b3b7b8", "corrugated", True); seto(o, 26.4, 29.6, -0.7, 2.0); q.arbol(o, 25.2, -4.5, "pindo"); q.arbol(o, 20.5, -9, "tall"); q.arbol(o, 27.5, -8, "round")
    q.piso("green", o, 18.4, 29.6, -14, -0.3)
    # casa baja blanca con tejitas, reja y tanque azul; entrada de auto con techo de chapa
    k = q.casa("tanque-azul", o, 29.6, 39.2, 3.4, 9, 3.0, "#e9e8e4", ventana(3.6, 5.6) + [P(1.2, 2.2, 0.05, 2.2, "#8a7a62", "door"), B(2.7, 3.3, 0, 2.7, 0, 0.14, "#c99a80", "piedra")])
    k.face([(-0.1, 2.9, 0.4), (9.7, 2.9, 0.4), (9.7, 3.35, -0.8), (-0.1, 3.35, -0.8)], "#e58a6a", "roof_tiles"); tanque(k, 6.4, -4.5, 3.0, "#2f74c8", 1.5, 0.75); cobertizo(k, -0.1, 2.9, 0, 2.2, 2.4, 2.7, "#d6c9a0")
    cobertizo(o, 35.8, 39.2, -3.4, -0.3, 2.5, 2.85, "#c9cccc", "corrugated", "#4a4d50"); murete(o, 29.8, 35.6, 0.6, 0, "#d0a48f", "piedra"); reja(o, 29.8, 35.6, 0, 0.6, 1.75, "#d0a48f", "piedra", "#7a7f82"); bars(o, 35.9, 39.1, 0.05, 2.2, -0.15, "#7a7f82", 0.2); o.hit(35.9, 39.1, 0, 2.2, -0.2, -0.1)
    q.piso("green", o, 29.8, 35.6, -3.4, -0.3); q.piso("concrete", o, 35.6, 39.2, -3.4, 0)
    # dos plantas con balcón de madera y arco de ladrillo; cochera de tejas (fotos 12 y 14)
    k = q.casa("balcon-madera", o, 39.4, 46.6, 5.0, 9, 5.7, "#f1f0ec", [B(0, 7.2, 0, 2.7, 0, 0.12, "#c4795a", "brick")] + persiana(1.4, 3.0, 3.3, 5.2) + persiana(5.0, 6.4, 3.6, 4.9) + persiana(4.4, 5.9, 0.9, 2.2) + [P(3.0, 3.9, 0.05, 2.2, "#6d4028", "door", 1, 0.13)])
    k.box(-0.2, 7.4, 2.75, 2.92, 0, 1.6, "#8a5a3a", "slats")
    for y in (3.25, 3.55, 3.85):
        k.box(-0.2, 7.4, y, y + 0.12, 1.52, 1.6, "#9a6840", "slats")
    for x in (-0.15, 1.7, 3.6, 5.5, 7.35):
        k.box(x - 0.05, x + 0.05, 2.9, 4.0, 1.5, 1.6, "#7d5031", "slats")
    k.face([(-0.5, 5.6, 0.9), (7.7, 5.6, 0.9), (7.7, 6.3, -9.2), (-0.5, 6.3, -9.2)], TEJA, "roof_tiles"); chimenea(k, 1.6, -4.0, 5.9, 1.3)
    igl.aro_ojival(k, 1.3, 0, 1.3, (1.3, 2.55), (0.95, 2.2), 0.2, 1.5, "#c98a6e", "brick")
    k = q.casa("cochera-tejas", o, 46.6, 50.2, 6.5, 6, 2.7, "#efece4", [P(0.4, 3.2, 0.05, 2.3, "#5a4c40", "slats")]); k.face([(-0.2, 2.45, 2.6), (3.8, 2.45, 2.6), (3.8, 3.7, -1.8), (-0.2, 3.7, -1.8)], TEJA, "roof_tiles")
    for x in (0.0, 3.6):
        k.box(x - 0.14, x + 0.14, 0, 2.5, 2.2, 2.5, "#5d4232", "slats", True)
    o.box(39.5, 45.6, 0, 1.75, -0.14, -0.06, "#232528", "metal", True); o.box(45.6, 46.2, 0, 1.9, -0.45, 0, "#b98a72", "brick", True); o.box(50.0, 50.5, 0, 1.6, -0.4, 0, "#b98a72", "brick", True); q.arbol(o, 41.6, -2.2, "ramificado"); q.piso("lajas", o, 46.2, 50.0, -6.5, 0); q.piso("green", o, 39.5, 46.2, -5, -0.3)
    # casa blanca de tejas con reja negra sobre ladrillo, y su portón (foto 10)
    k = q.casa("tejas-blanca", o, 50.6, 58.4, 4.6, 9, 2.85, "#f3f2ee", persiana(1.0, 2.8, 0.9, 2.2) + persiana(4.8, 6.8, 0.9, 2.2) + [P(3.3, 4.2, 0.05, 2.2, "#6d3f28", "door")])
    k.face([(-0.4, 2.75, 0.9), (8.2, 2.75, 0.9), (8.2, 3.75, -4.5), (-0.4, 3.75, -4.5)], TEJA, "roof_tiles"); k.face([(8.2, 2.75, -9.4), (-0.4, 2.75, -9.4), (-0.4, 3.75, -4.5), (8.2, 3.75, -4.5)], TEJA, "roof_tiles"); tanque(k, 6.6, -10.4, 2.8)
    reja(o, 50.6, 57.0, 0, 0.6, 1.85); o.box(57.2, 60.8, 0, 0.9, -0.14, -0.08, "#26282b", "metal"); bars(o, 57.2, 60.8, 0.9, 1.9, -0.11, "#26282b", 0.18); o.hit(57.2, 60.8, 0, 1.9, -0.16, -0.06); q.piso("green", o, 50.6, 57.0, -4.6, -0.3); q.piso("concrete", o, 57.0, 61.0, -14, 0); q.arbol(o, 53.0, -1.1, "santarita"); q.arbol(o, 55.4, -1.2, "bush"); q.arbol(o, 56.6, -17.0, "washingtonia")
    # casa ocre de techo plano con murete (fotos 9 y 10)
    oc = "#d3ac6c"
    k = q.casa("ocre-plana", o, 61.2, 72.2, 3.0, 9, 3.0, oc, ventana(2.2, 4.0, 0.9, 2.2, DARK) + [P(8.4, 9.6, 0.05, 2.2, "#343a48", "door"), P(8.1, 9.9, 0.05, 2.3, "#6d3f2f", "plain", 1, 0.02)]); visera(k, -0.2, 11.2, 2.75, 0.6, "#dfbf85", 0.32)
    murete(o, 61.2, 68.6, 0.75, 0, oc); o.box(68.6, 69.1, 0, 1.05, -0.4, 0, oc, "plaster", True); o.box(71.8, 72.2, 0, 1.15, -0.4, 0, oc, "plaster", True); q.piso("green", o, 61.2, 68.6, -3, -0.3); q.piso("ladrillo", o, 68.6, 72.2, -3, 0); q.arbol(o, 63.6, 1.9, "ramificado")
    o.box(72.2, 74.0, 0, 2.0, -0.2, -0.05, "#23493d", "metal", True); q.arbol(o, 71.0, -13.0, "ligustro"); q.arbol(o, 64.0, -13.5, "ligustro")
    # casa blanca y gris con ventanas de rombos y reja gris (foto 9)
    k = q.casa("blanca-gris", o, 74.0, 84.0 - 8.0 + 0.6, 4.0, 9, 3.0, "#f0efeb", ventana(0.4, 2.3, 0.7, 2.2)); visera(k, -0.1, 2.7, 2.8, 0.3, "#f3f2ef")
    k = q.casa("blanca-gris-2", o, 76.6, 79.6, 5.0, 8, 3.0, "#b3a294", ventana(1.5, 2.8, 0.7, 2.2) + [P(0.3, 1.2, 0.05, 2.2, "#54483f", "door")]); visera(k, -0.1, 3.1, 2.75, 1.0, "#f0efeb"); k.box(-0.1, 0.1, 0, 2.75, 0.8, 1.0, "#f0efeb", "plaster", True); chimenea(k, 2.0, -4, 3.0, 1.4, 1.2, "#f0efeb", "plaster")
    reja(o, 74.0, 79.6, 0, 0.35, 1.6, "#c9a184", "plaster", "#a5aaac", 0.2); q.piso("green", o, 76.6, 79.6, -4.8, -0.3); q.arbol(o, 79.0, 1.9, "street"); q.arbol(o, 74.6, -1.3, "santarita")


def _esquina_ocre(q: Barrio) -> None:
    """Tablada y Rivadavia, lado de la iglesia: volúmenes ocres con aleros crema y cerco de chapa perforada (fotos 7 y 8)."""
    oc, cre = "#e0b050", "#ead9b0"
    o, w = q.lado("S", -26.0, -7.5)                       # frente a Tablada; x corre hacia el oeste... izquierda = Rivadavia
    k = q.casa("esquina-ocre", o, 3.4, 12.4, 2.2, 4.6, 2.95, oc, [B(5.6, 9.0, 0, 2.7, 0, 0.1, "#c07a5a", "brick"), P(1.8, 2.8, 0.05, 2.2, "#8a5a34", "door")] + ventana(6.4, 8.2, 1.0, 2.2) + ventana(3.6, 4.8, 0.4, 2.2))
    visera(k, -0.8, 9.2, 2.75, 0.9, cre, 0.36); k.box(-0.8, 0.0, 2.75, 3.11, -4.8, 0.9, cre, "plaster"); k.box(0.8, 5.0, 2.45, 2.7, 0, 2.2, cre, "plaster"); k.box(0.9, 1.4, 0, 2.45, 1.7, 2.1, "#c2a27c", "piedra", True); chimenea(k, 6.2, -2.4, 3.0, 2.2, 1.7)
    g = k.side((0, -4.6), (0, 0))
    g.box(0.5, 1.8, 0.9, 2.2, 0, 0.05, "#4d5a62", "glass"); g.box(2.7, 4.0, 0.9, 2.2, 0, 0.05, "#4d5a62", "glass")
    k = q.casa("fondo-ocre", o, 12.4, 18.4, 2.6, 9, 2.9, "#e6d7b8", ventana(1.0, 2.8) + ventana(3.8, 5.2)); visera(k, -0.1, 6.1, 2.7, 0.5, "#efe6d0")
    # cerco: murete crema y chapa perforada gris, doblando en la esquina
    for a, b in (((-0.2, -7.2), (-0.2, -1.8)), ((-0.2, -1.8), (1.6, 0)), ((1.6, 0), (12.4, 0))):
        f, ln = o.side(a, b), math.dist(a, b)
        f.box(0, ln, 0, 0.62, -0.2, 0, "#e0c49c", "plaster", True); f.box(0, ln, 0.66, 1.62, -0.12, -0.08, "#a9afb1", "corrugated"); f.hit(0, ln, 0, 1.7, -0.16, -0.04)
        for i in range(max(2, round(ln / 1.7)) + 1):
            x = ln * i / max(2, round(ln / 1.7))
            f.box(x - 0.035, x + 0.035, 0.6, 1.7, -0.14, -0.06, "#8d9396", "metal")
    q.piso("green", o, 0, 12.4, -2.2, -0.2); q.piso("lajas", o, 0, 3.4, -7.0, -2.2)
    for x in (4.2, 9.8, 15.4):
        q.arbol(o, x, 2.0, "ligustro")
    q.arbol(o, 1.6, -3.4, "bush"); q.arbol(o, 1.8, -5.6, "bush")


def _edificio_blanco(q: Barrio) -> None:
    """Esquina noroeste: edificio blanco moderno sobre escalinata oscura, con palmeras y reja (foto 6)."""
    bl, osc = "#f4f4f1", "#8b8279"
    o, w = q.lado("N", -44.0, -7.0)                       # x hacia el este: la esquina queda a la derecha
    esc, h = 3.0, 0.75
    x0, x1 = 24.5, 35.0
    o.box(x0, x1, 0, h, -13.0, -3.0, osc, "concrete", True)
    k = o.side((x0, -3.6), (x1 - 0.6, -3.6))
    q.fr.append({"id": "riv-edificio-blanco", "a": k.w(0, 0), "b": k.w(9.9, 0), "fondo": 9.4, "h": 4.9, "pared": bl, "locales": [{"w": 1, "frente": "pared"}],
                 "detalles": glass(1.0, 3.2, h, 3.7, 2, WHITE) + glass(4.6, 6.8, h, 3.7, 2, WHITE) + [B(0, 9.9, 3.9, 4.9, 0, 0.35, bl, "plaster")] + [B(a, b, 0, 3.9, 0, 0.9, bl, "plaster") for a, b in ((-0.02, 0.8), (3.4, 4.4), (7.0, 7.8))] + glass(8.0, 9.7, h, 3.7, 2, WHITE)})
    g = k.side((9.9, 0), (9.9, -9.4))
    g.box(0.8, 5.0, h + 0.1, 3.7, 0, 0.06, "#6f8f8a", "glass")
    for i in range(6):
        g.box(0.8 + i * 0.84 - 0.03, 0.8 + i * 0.84 + 0.03, h + 0.1, 3.7, 0, 0.12, WHITE)
    g.box(0.7, 5.1, 2.4, 2.5, 0, 0.12, WHITE); k.box(1.0, 3.6, 4.9, 6.2, -7, -4.5, "#b7ab9a", "piedra")
    for i in range(5):                                   # gradas largas que doblan la esquina
        y, d = h * (5 - i) / 5 - 0.15, 0.42 * i
        o.box(x0, x1 + d, y, y + 0.15, -13, -3.0 + d + 0.42, osc, "concrete")
    o.ramp(x0, x1, 0.9 - 1.8, -3.0, 0, h); f = o.side((x1, -3.0), (x1, -13)); f.ramp(0, 10, 2.1, 0, 0, h)
    # ala larga de dos plantas detrás de las palmeras
    k = q.casa("ala-blanca", o, 2.0, 24.5, 7.5, 9, 6.2, "#eeece7", [e for i in range(6) for e in glass(1.0 + i * 3.7, 3.4 + i * 3.7, 0.6, 2.6, 2, DARK)] + [e for i in range(6) for e in glass(1.0 + i * 3.7, 3.4 + i * 3.7, 3.6, 5.4, 2, DARK)] + [B(0, 22.5, 2.9, 3.3, 0, 1.1, bl, "plaster"), B(0, 22.5, 5.9, 6.3, 0, 0.9, bl, "plaster")])
    k.rail(0.1, 22.4, 3.3, 1.0, DARK, 0.9, 1.6, False)
    reja(o, 0.0, 24.3, 0, 0.75, 1.9, "#eceae5", "plaster")
    for x, t in ((3.5, "pindo"), (8.0, "pindo"), (12.5, "pindo"), (17.0, "pindo"), (21.5, "pindo"), (10.0, "bush"), (15.0, "bush"), (5.5, "bush")):
        q.arbol(o, x, -2.6, t)
    q.piso("green", o, 0, 24.4, -7.5, -0.3); q.piso("concrete", o, 24.4, 37, -3, 0)
    f = o.side((36.9, -13), (36.9, -21)); reja(f, 0, 8, 0, 0.75, 1.9, "#eceae5", "plaster"); q.arbol(o, 36.0, 1.8, "ramificado"); q.arbol(o, 37.4 + 1.6, -12, "ramificado")


def _norte(q: Barrio) -> None:
    """Esquina noreste y casa vecina sobre Tablada (fotos 3 y 5)."""
    bl = "#f3f3f0"
    o, w = q.lado("N", 6.5, 37.0)
    k = q.casa("esquina-blanca", o, 2.6, 13.0, 4.0, 9.5, 3.1, bl, [B(0.2, 5.0, 2.7, 3.1, 0, 0.6, bl, "plaster")] + ventana(6.2, 8.4, 0.9, 2.2, DARK)); visera(k, -0.4, 10.6, 2.85, 0.6, bl)
    f = k.side((0, -9.5), (0, 0))
    for i in range(5):                                   # ventanas angostas sobre Rivadavia
        f.box(1.6 + i * 1.1, 2.1 + i * 1.1, 0.6, 2.3, 0, 0.06, "#3f5a55", "glass")
    f.box(0, 9.5, 2.7, 3.12, 0, 0.55, bl, "plaster"); k.box(5.5, 9.6, 3.1, 5.2, -9, -4, bl, "plaster"); k.face([(5.2, 5.2, -3.6), (9.9, 5.2, -3.6), (9.9, 5.9, -6.5), (5.2, 5.9, -6.5)], TEJA, "roof_tiles")
    for i in range(6):                                   # chimenea de tablillas
        k.box(3.2, 4.4, 3.1 + i * 0.42, 3.38 + i * 0.42, -5.6, -4.8, "#efeee9", "plaster")
    k.box(3.35, 4.25, 3.1, 5.6, -5.5, -4.9, "#c9c6bf", "plaster")
    for a, b in (((0, -14), (0, 0)), ((0, 0), (13, 0))):
        g, ln = o.side(a, b), math.dist(a, b)
        g.box(0, ln, 0, 0.4, -0.2, 0, bl, "ladrillo_viejo", True)
        for i in range(5):
            g.box(ln * i / 4 - 0.25, ln * i / 4 + 0.25, 0, 0.85, -0.3, 0.02, bl, "ladrillo_viejo", True)
    q.piso("green", o, 0, 13, -4, -0.2); q.piso("green", o, 0, 2.6, -14, -4); q.arbol(o, 3.4, -2.0, "crespon"); q.arbol(o, 1.2, -6.5, "ligustro"); q.arbol(o, 8.6, -2.0, "round"); q.arbol(o, 5.4, 1.9, "ramificado"); q.arbol(o, -1.9, -9.0, "ramificado")
    k = q.casa("ocre-oscura", o, 13.6, 25.0, 5.2, 9, 3.0, "#b8923e", [P(0.8, 4.6, 0.05, 2.3, "#a98f80", "garage", 1), P(7.4, 8.4, 0.05, 2.2, "#7a3f24", "door")] + ventana(5.4, 7.0, 0.3, 2.2, DARK)); visera(k, -0.2, 11.6, 2.7, 1.0, "#8f7a34", 0.5); k.face([(3, 3.2, -4), (12, 3.2, -4), (12, 4.8, -8.6), (3, 4.8, -8.6)], "#8b8f92", "corrugated"); chimenea(k, 1.2, -2, 3.0, 1.2, 0.9, "#efece4", "plaster")
    reja(o, 13.6, 25.0, 0, 0.6, 1.9); q.piso("green", o, 13.6, 25, -5.2, -0.3); q.arbol(o, 15.0, -2.0, "ligustro"); q.arbol(o, 20.0, 1.9, "street")


def _este(q: Barrio) -> None:
    """Super Max, el lote verde y la vereda este de Rivadavia hasta Saavedra."""
    nar = "#e0603c"
    o, w = q.lado("S", 6.5, 54.0)                         # frente a Tablada mirando al sur: x = 0 en el este
    X = lambda t: 54.0 - t
    k = q.casa("super-max", o, X(38), X(23), 5.5, 16, 4.2, nar, [B(-0.05, 15.05, 2.9, 4.1, 0, 0.3, "#e2663f", "plaster"), P(5.6, 9.6, 0.05, 2.6, "#1f1d1c"), P(1.4, 3.0, 0.4, 2.2, "#8a8d90", "slats")] + [{"k": "calco", "u": [7.6], "y": 3.5, "d": 0.32, "n": "car_supermax", "ancho": 14.4, "alto": 0}])
    k.box(-0.1, 15.1, 4.2, 4.4, -16, -0.4, "#cfc9bd", "concrete"); k.face([(4.6, 2.55, 2.4), (12.5, 2.55, 2.4), (12.5, 2.95, 0.1), (4.6, 2.95, 0.1)], "#dfe0de", "corrugated")
    for x in (1.2, 5.2, 9.4, 12.4):
        k.box(x - 0.15, x + 0.15, 4.35, 4.6, 0.2, 0.5, "#1c1d1f"); k.luz(x, 4.2, 1.2, 6, "#ffe6bf", 0.7, 0.0)
    for x, c in ((5.9, "#2f6fb0"), (6.6, "#3c9a5a"), (9.0, "#d9b23a")):     # cajones en la entrada
        k.box(x, x + 0.55, 0, 0.7, 0.3, 0.75, c, "slats")
    for a, b in ((0.0, 5.4), (9.8, 15.0)):
        murete(o, X(38) + a, X(38) + b, 0.7, 0, "#b98a72", "brick")
        bars(o, X(38) + a, X(38) + b, 0.75, 1.75, -0.11, "#c98a80", 0.2); o.box(X(38) + a, X(38) + b, 1.68, 1.75, -0.14, -0.08, "#c98a80", "metal")
        for x in (a, b):
            o.box(X(38) + x - 0.28, X(38) + x + 0.28, 0, 1.95, -0.45, 0.02, "#b98a72", "brick", True)
    globo(o, X(38) + 14.9, -0.2, 1.95, 1.9, True, "#c9b9a0"); q.piso("concrete", o, X(38), X(23), -5.5, 0); q.arbol(o, X(38) + 1.8, -2.2, "round")
    # galpón gris de atrás y lote verde de la esquina, con postecitos
    s = o.side((X(23), -5.5), (X(23), -22)); s.box(0.2, 16, 0, 1.4, 0, 0.08, "#b9b5ac", "concrete"); s.box(0.2, 16, 1.4, 3.7, 0, 0.06, "#8f9496", "corrugated"); s.box(1.2, 2.2, 0.05, 2.0, 0.08, 0.12, "#d9d9d6", "door")
    q.piso("green", o, X(23), X(6.6), -17, 0)
    for x, z in ((X(20), -0.3), (X(13), -0.3), (X(6.8), -0.6), (X(6.8), -7), (X(6.8), -13)):
        o.box(x - 0.09, x + 0.09, 0, 1.6, z - 0.09, z + 0.09, "#d0ccc2", "concrete", True)
    for x0 in (X(12.5),):                                # arquito de fútbol oxidado
        for x in (x0, x0 + 1.8):
            o.box(x - 0.04, x + 0.04, 0, 1.1, -7.04, -6.96, "#c0552f", "metal")
        o.box(x0, x0 + 1.8, 1.04, 1.12, -7.04, -6.96, "#c0552f", "metal")
    q.arbol(o, X(9), -13.5, "round"); q.arbol(o, X(17), -14.5, "paraiso"); q.arbol(o, X(30), 1.9, "street")
    # Tablada 124: vivienda baja con portones de madera (foto 2)
    k = q.casa("tablada-124", o, X(53), X(39.5), 5.5, 9, 2.9, "#efede6", [P(4.6, 11.0, 0.05, 2.2, "#8d5230", "garage", 2), B(-0.1, 13.6, 2.3, 2.9, 0, 0.5, "#cfae7a", "plaster")] + ventana(1.0, 2.8)); k.face([(-0.3, 2.9, -0.5), (13.8, 2.9, -0.5), (13.8, 4.3, -5), (-0.3, 4.3, -5)], "#d8d0c6", "roof_tiles"); k.face([(13.8, 2.9, -9.4), (-0.3, 2.9, -9.4), (-0.3, 4.3, -5), (13.8, 4.3, -5)], "#d8d0c6", "roof_tiles")
    reja(o, X(53), X(48.6), 0, 0.6, 1.7); reja(o, X(41.8), X(39.5), 0, 0.6, 1.7); q.piso("ladrillo", o, X(49), X(41.8), -5.5, 0); q.piso("green", o, X(53), X(49), -5.5, -0.3); q.arbol(o, X(51), -2.2, "ligustro"); q.arbol(o, X(43), 1.9, "ligustro"); q.arbol(o, X(48.6), -2.0, "bush")

    # vereda este de Rivadavia: x corre de Tablada hacia Saavedra
    o, w = q.lado("E", 24.0, 94.0)
    X2 = lambda s: s - 24.0
    k = q.casa("dos-plantas-manchada", o, 0.4, 9.0, 0.3, 11, 6.2, "#d6c6ae", [P(1.0, 4.4, 0.05, 2.5, "#c9b594", "shutter", 2)] + glass(1.2, 3.2, 3.8, 5.0, 2, WHITE) + [B(-0.02, 8.62, 2.9, 3.05, 0, 0.25, "#b9ab96", "concrete"), P(5.8, 6.8, 0.05, 2.2, "#7a6a58", "door")]); f = k.side((8.6, 0), (8.6, -11)); f.box(0, 11, 0, 6.2, 0, 0.02, "#a59a8c", "concrete")
    # inmobiliaria: casa baja de tejas, cochera de chapa y pilares blancos (foto 11)
    be = "#cdb896"
    k = q.casa("inmobiliaria", o, 9.2, 21.6, 4.6, 9, 2.9, be, [P(4.9, 5.8, 0.05, 2.2, "#5e2f1f", "door"), P(9.4, 10.5, 0.05, 2.2, "#f0f0ee", "door"), {"k": "texto", "u": [9.9], "y": 2.5, "d": 0.08, "t": "INMOBILIARIA", "ancho": 2.0, "c": "#4a4038"}, B(6.2, 8.8, 0, 2.7, 0, 0.05, "#f0eee8", "plaster")] + ventana(6.6, 8.4, 0.9, 2.2, DARK))
    k.face([(-0.2, 2.8, 0.9), (12.6, 2.8, 0.9), (12.6, 4.1, -4.5), (-0.2, 4.1, -4.5)], TEJA, "roof_tiles"); k.face([(12.6, 2.8, -9.4), (-0.2, 2.8, -9.4), (-0.2, 4.1, -4.5), (12.6, 4.1, -4.5)], TEJA, "roof_tiles"); chimenea(k, 7.4, -4.4, 3.8, 1.3)
    cobertizo(o, 9.2, 13.8, -4.6, -0.1, 2.45, 2.75, "#d5d9d9"); o.box(9.7, 13.3, 0.05, 2.25, -0.5, -0.42, "#6d3324", "garage", True)
    for a, b in ((14.2, 17.6), (18.6, 21.6)):
        murete(o, a, b, 0.8, 0, "#f0eee9")
        for x in (a, b):
            o.box(x - 0.2, x + 0.2, 0, 1.75, -0.32, 0.03, "#f0eee9", "plaster", True)
    maceta(o, 16.8, -2.6); q.piso("lajas", o, 13.8, 18.6, -4.6, 0); q.piso("green", o, 18.6, 21.6, -4.6, -0.3); q.arbol(o, 17.0, 1.9, "ramificado")
    # ladrillo de dos plantas con balcón blanco (fotos 11 y 13)
    la = "#bd7454"
    k = q.casa("ladrillo-balcon", o, 21.8, 35.4, 5.0, 9, 5.7, la, [B(0, 2.6, 0, 5.7, 0, 0.1, "#f3f2ee", "plaster")] + persiana(5.0, 6.4, 3.2, 5.0) + persiana(8.2, 9.8, 3.6, 4.9) + persiana(11.2, 12.8, 3.6, 4.9) + [P(4.4, 5.4, 0.05, 2.2, "#5e3322", "door"), P(6.2, 9.4, 0.05, 2.3, "#2c2622")] + persiana(10.6, 12.4, 0.9, 2.2), material="ladrillo")
    k.face([(-0.4, 5.6, 0.8), (14.0, 5.6, 0.8), (14.0, 7.0, -4.5), (-0.4, 7.0, -4.5)], TEJA, "roof_tiles"); k.face([(14.0, 5.6, -9.4), (-0.4, 5.6, -9.4), (-0.4, 7.0, -4.5), (14.0, 7.0, -4.5)], TEJA, "roof_tiles"); chimenea(k, 7.2, -3.6, 6.4, 1.4, 1.8)
    k.box(3.8, 10.4, 2.65, 2.9, 0, 2.2, "#f3f2ee", "plaster")
    for x in (3.9, 7.1, 10.3):
        k.box(x - 0.35, x + 0.35, 2.9, 3.85, 1.95, 2.2, "#f3f2ee", "plaster"); k.box(x - 0.13, x + 0.13, 0, 2.65, 1.85, 2.1, "#f3f2ee", "plaster", True)
    bars(k, 4.2, 10.0, 2.9, 3.75, 2.1, DARK, 0.18); k.face([(10.6, 2.6, 1.5), (14.0, 2.6, 1.5), (14.0, 3.3, 0), (10.6, 3.3, 0)], TEJA, "roof_tiles"); k.face([(0, 2.6, 1.5), (3.6, 2.6, 1.5), (3.6, 3.3, 0), (0, 3.3, 0)], TEJA, "roof_tiles")
    reja(o, 21.8, 35.4, 0, 0.0, 1.8, col="#4f5a66"); q.piso("ladrillo", o, 27.4, 31.8, -5, 0); q.piso("green", o, 21.8, 27.4, -5, -0.3); q.piso("green", o, 31.8, 35.4, -5, -0.3); q.arbol(o, 27.0, -1.6, "ligustro"); q.arbol(o, 23.4, -1.4, "santarita"); q.arbol(o, 25.0, 1.9, "ramificado")
    # tapia ocre con portón negro; canaria enorme y arboleda detrás (foto 15)
    oc = "#c58e55"
    for a, b in ((35.6, 44.0), (48.0, 57.0)):
        o.box(a, b, 0, 2.0, -0.2, 0, oc, "plaster", True); o.box(a, b, 2.0, 2.08, -0.24, 0.04, "#b9834d", "concrete")
    o.box(44.0, 48.0, 0, 1.95, -0.14, -0.05, "#27282b", "slats", True); q.piso("green", o, 35.6, 57.0, -20, -0.3)
    k = q.casa("fondo-tejas", o, 41.0, 53.0, 12.0, 8, 2.8, "#d39a5e", ventana(1.5, 3.5) + ventana(7.5, 9.5)); hip(k, -0.5, 12.5, -8.5, 0.8, 2.75, 4.3, 3.2, TEJA)
    for x, z, t in ((37.6, -2.8, "canaria"), (43.0, -6.0, "round"), (49.0, -4.0, "tall"), (53.5, -5.5, "tipa"), (55.6, -13.0, "round"), (39.6, -14.0, "ligustro")):
        q.arbol(o, x, z, t)
    # casa ocre de la esquina de Saavedra, con zócalo de piedra (foto 18)
    oc = "#d08a45"
    k = q.casa("esquina-naranja", o, 57.4, 69.0, 1.4, 10, 2.95, oc, ventana(1.0, 2.8, 0.8, 2.2, "#5a3423") + [P(4.0, 5.0, 0.05, 2.2, "#5a3423", "door"), B(7.6, 11.6, 0, 1.0, 0, 0.14, "#b9a184", "piedra"), B(7.0, 7.8, 0, 2.9, 0, 0.3, "#b9a184", "piedra")] + ventana(5.6, 7.0, 0.8, 2.2, "#5a3423") + ventana(8.4, 10.4, 1.0, 2.2, WHITE))
    hip(k, -0.6, 12.2, -10.6, 0.9, 2.85, 4.6, 3.4, TEJA); k.box(3.4, 8.4, 2.9, 5.2, -8, -3.5, "#c98a58", "brick"); k.box(3.1, 8.7, 5.2, 5.35, -8.3, -3.2, "#cfc4b0", "concrete"); chimenea(k, 7.4, -1.6, 3.4, 1.7, 1.0, "#b9a184", "piedra")
    f = k.side((11.6, 0), (11.6, -10))
    for x in (1.4, 6.0):
        f.box(x, x + 1.7, 0.9, 2.2, 0, 0.05, "#4d5a62", "glass"); f.box(x - 0.1, x + 1.8, 0.8, 0.9, 0, 0.12, WHITE)
    reja(o, 57.4, 69.6, 0, 0.45, 1.3, "#c08a5a", "plaster"); q.piso("green", o, 57.4, 69.6, -1.4, -0.2); q.arbol(o, 58.8, 1.0, "street"); q.arbol(o, 63.6, 1.0, "ramificado"); q.arbol(o, 67.4, 1.0, "ramificado")


def _tendido(q: Barrio) -> None:
    """Postes de hormigón y madera con cables a los dos lados de la cuadra, luminarias, cestos y el nomenclador azul."""
    for t, ss, luz in ((-4.2, (-7.5, 13, 38, 62, 87), True), (4.2, (-7.0, 25.5, 55, 90.5), False)):
        for i, s in enumerate(ss):
            p = G(s, t)
            e = G(ss[i + 1], t) if i + 1 < len(ss) else None
            k = Obra(p, RU, q.bag)
            poste(k, 0, 0, 8.8, "#b7ad9e" if i % 2 == 0 else "#8a6a50")
            if e:
                for z in (-0.8, 0.0, 0.8):
                    k.box(0, math.dist(p, e), 7.98, 8.005, z - 0.012, z + 0.012, "#26272a")
                k.box(0, math.dist(p, e), 6.9, 6.94, -0.02, 0.02, "#26272a")
            if luz:
                d = 1 if RU[1] * 1 > 0 else -1
                k.box(-0.04, 0.04, 6.9, 6.98, -2.2 * d if t > 0 else -2.2, 0, "#9aa0a3", "metal"); k.box(-0.13, 0.13, 6.86, 7.0, -2.7, -1.9, "#b5babb", "metal"); k.box(-0.09, 0.09, 6.83, 6.86, -2.65, -1.95, "#fff0d0", "luz"); k.luz(0, 6.6, -2.8, 18, "#ffdca4", 1.4, 0.5)
    for s, t in ((3.9 + 0.5, -4.4), (-4.4, 4.6), (95.6, -4.5)):
        k = Obra(G(s, t), RU, q.bag); k.cyl(0, 0, 0, 0.04, 2.7, "#2f5f9a", "metal"); k.box(-0.45, 0.45, 2.3, 2.6, -0.03, 0.03, "#2a4f86"); k.box(-0.03, 0.03, 2.62, 2.92, -0.45, 0.45, "#2a4f86")
    for s, t in ((31, -4.6), (68, -4.6), (47, 4.6)):
        k = Obra(G(s, t), RU, q.bag); k.cyl(0, 0.25, 0, 0.22, 0.6, "#e0a024" if t < 0 and s < 40 else "#8d9297", "metal"); k.box(-0.3, -0.24, 0, 0.9, -0.04, 0.04, "#c9502c", "metal"); k.box(0.24, 0.3, 0, 0.9, -0.04, 0.04, "#c9502c", "metal")
    for a, b, n in ((12, 32, 2), (52, 74, 2)):            # autos contra el cordón
        q.autos.append([list(G(a, 2.5)), list(G(b, 2.5)), n, math.degrees(math.atan2(RU[1], RU[0]))])


@functools.lru_cache(1)
def _rivadavia() -> dict:
    q = Barrio()
    for f in (_oeste, _esquina_ocre, _edificio_blanco, _norte, _este, _tendido):
        f(q)
    zona = [G(*p) for p in ((-26, -44.5), (24, -44.5), (24, -30), (96.7, -30), (96.7, 30), (26, 30), (26, 55), (-24, 55))]
    return dict(COMUN, zona=[list(p) for p in zona], suelo=q.suelo, frentes=q.fr, piezas=list(q.bag.values()), arboles=q.trees, estacionados=q.autos,
                quitar_edificios=["node/2701612179"])      # consultorios de OSM: en la foto 18 hay una casa


@functools.lru_cache(1)
def _saavedra() -> dict:
    """Esquina sureste de Saavedra: tapia de bloques con enredadera, portón y casa de tejas atrás (foto 20)."""
    q = Barrio()
    o, w = q.lado("E", 106.6, 128.0)
    for a, b in ((0, 3.0), (3.6, 8.6), (8.6, 13.0)):
        o.box(a, b, 0, 2.15, -0.2, 0, "#a5a29b", "concrete", True)
    o.box(2.9, 3.6, 0, 2.3, -0.3, 0.04, "#efeee9", "plaster", True); o.box(13.0, 13.5, 0, 2.35, -0.3, 0.04, "#efeee9", "plaster", True); o.box(13.5, 17.4, 0, 2.2, -0.15, -0.05, "#3a4048", "slats", True); o.box(17.4, 18.2, 0, 2.35, -0.3, 0.04, "#efeee9", "plaster", True)
    reja(o, 18.2, 21.4, 0, 0.9, 2.2); f = o.side((0, -14), (0, 0)); f.box(0, 14, 0, 2.15, -0.2, 0, "#a5a29b", "concrete", True)
    for i, (x, z, r) in enumerate(((1.6, -0.9, 1.2), (3.4, -0.7, 1.35), (5.2, -0.9, 1.25), (6.8, -0.7, 0.95), (2.6, -0.2, 0.9), (4.4, -0.1, 0.85))):
        o.ball(x, 2.3 + 0.12 * (i % 3), z, r * 0.8, ("#6b9142", "#7aa04a", "#5e8439")[i % 3], "grass")
    k = q.casa("saavedra-bloques", o, 5.0, 18.0, 6.0, 9, 2.9, "#e8e5dd", ventana(1.0, 3.0) + ventana(8.4, 10.4)); hip(k, -0.5, 13.5, -9.5, 0.7, 2.85, 4.5, 3.4, TEJA); tanque(k, 9.6, -6, 3.6)
    q.piso("green", o, 0, 21.4, -6, -0.2); q.arbol(o, 3.0, -4.5, "round"); q.arbol(o, 19.8, -2.0, "aguaribay")
    zona = [G(*p) for p in ((106, 5.9), (128, 5.9), (128, 26), (106, 26))]
    return dict(COMUN, zona=[list(p) for p in zona], suelo=q.suelo, frentes=q.fr, piezas=list(q.bag.values()), arboles=q.trees, base=True)


def rivadavia():
    return dict(_rivadavia(), base=True)


TODAS = {"carmen_iglesia": lambda: partir(_iglesia(), True), "carmen_plaza": lambda: partir(_plaza(), True), "carmen_rivadavia": rivadavia, "carmen_saavedra": _saavedra,
         "carmen_iglesia_o": lambda: partir(_iglesia(), False), "carmen_plaza_s": lambda: partir(_plaza(), False)}
