"""Hipólito Yrigoyen entre Maipú y Alsina: comercios de la vereda oeste, casas con jardín y la orilla del mural.

Calles de OSM; aspecto y orden mirados en las capturas 20 a 40 del usuario (enero de 2026; 25 y 26, septiembre de 2024).
Largos, alturas y posiciones exactas son estimados: el orden sale de los vecinos que se repiten entre una captura y la otra.
Ejes de cada frente: x = derecha de quien lo mira (norte), z = hacia la calle.
"""
from __future__ import annotations

import math

from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

from obras import Obra, _table
from obras_yrigoyen import DARK, GLASS, RIVER, ROAD, STONE, STONE2, WHITE, _ccw, bars, hip, salon, soil, walls

ROAD_L, RIVER_L = LineString(ROAD), LineString(RIVER)
MAIPU = LineString([(151, 533), (120, 616), (86, 710)])
SAAVEDRA = LineString([(120, 616), (215, 650), (260, 665)])
ECHEVERRIA = LineString([(215, 650), (180, 745)])
RIO = LineString([(214.8, 476.2), (240.6, 534.8), (277.8, 618.7), (301.7, 675), (327.8, 734.2)])
IRON, WOOD, LEAF = "#2e2b29", "#7a5636", "#a3c47e"


def _at(line, s, off):
    """Punto a s metros sobre la línea y a off metros hacia el este (negativo: oeste)."""
    p, q = line.interpolate(s - 0.5), line.interpolate(s + 0.5)
    n = math.dist((p.x, p.y), (q.x, q.y))
    c = line.interpolate(s)
    return c.x + (q.y - p.y) / n * off, c.y - (q.x - p.x) / n * off


def _lote(s0, s1, off, bag):
    """Marco de la vereda oeste entre s0 (norte) y s1 (sur), y su largo."""
    a, b = _at(ROAD_L, s1, -off), _at(ROAD_L, s0, -off)
    return Obra(a, (b[0] - a[0], b[1] - a[1]), bag), math.dist(a, b)


def _band(line, s0, s1, o0, o1, step=4.0):
    n = max(1, math.ceil((s1 - s0) / step))
    ss = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    return Polygon([_at(line, s, o0) for s in ss] + [_at(line, s, o1) for s in ss[::-1]]).buffer(0)


def _ring(p):
    return [[round(v, 2) for v in q] for q in p.exterior.coords[:-1]]


def _big(g):
    return max(getattr(g, "geoms", [g]), key=lambda q: q.area)


def _disc(o, x, y, r, z, col, ry=None, n=16):
    o.prof([(x + r * math.cos(math.tau * i / n), y + (ry or r) * math.sin(math.tau * i / n)) for i in range(n)], z - 0.02, z, col)


def _win(o, x0, x1, y0, y1, col=GLASS, frame=WHITE, n=1, tex="glass", z=0.0):
    o.box(x0 - 0.08, x1 + 0.08, y0 - 0.08, y1 + 0.08, z, z + 0.05, frame)
    o.box(x0, x1, y0, y1, z + 0.05, z + 0.07, col, tex)
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        o.box(x - 0.03, x + 0.03, y0, y1, z + 0.07, z + 0.1, frame)


def _grille(o, x0, x1, y0, y1, z=0.12, col=WHITE, gap=0.16):
    bars(o, x0, x1, y0, y1, z, col, gap)
    for y in (y0, (y0 + y1) / 2, y1):
        o.box(x0, x1, y - 0.02, y + 0.02, z - 0.02, z + 0.02, col)


def _body(o, x0, x1, h, d, col, tex="plaster", z=0.0):
    """Volumen con techo plano y pretil."""
    o.box(x0, x1, 0, h, z - d, z, col, tex, True)
    o.box(x0 + 0.2, x1 - 0.2, h, h + 0.02, z - d + 0.2, z - 0.2, "#a8a49a", "roof_flat")


def _board(o, x, z, w=0.6, h=1.1, col="#22262a", lines=()):
    """Pizarra de vereda en caballete."""
    o.box(x - w / 2, x + w / 2, 0.08, h, z, z + 0.05, col, gx=-10)
    o.box(x - w / 2 - 0.04, x + w / 2 + 0.04, 0.0, 0.1, z - 0.25, z + 0.18, WOOD)
    for i, (t, tw) in enumerate(lines):
        o.text(x, h - 0.25 - i * 0.28, z + 0.16, t, tw, "#f4f2ea")


def _bush(o, x, y, z, r, col=LEAF):
    o.ball(x, y, z, r, col, "leaves")


def _crespon(o, x, z, h=2.9):
    """Crespón de vereda en flor: tronco fino y copa rosada."""
    o.cyl(x, 0, z, 0.05, h - 1.0, "#8a7764", "bark")
    for dx, dy, dz, r, c in ((0, 0, 0, 0.75, "#f07fb4"), (0.6, -0.25, 0.2, 0.55, "#e873aa"), (-0.6, -0.2, -0.15, 0.58, "#f59ac4"), (0.1, 0.35, -0.4, 0.5, "#c8d898"), (-0.1, -0.35, 0.5, 0.5, "#f07fb4")):
        o.ball(x + dx, h - 0.35 + dy, z + dz, r, c, "blossom")


def _fruit(o, x0, x1, z):
    """Exhibidor inclinado de frutas en cajones."""
    cs = ("#d9822b", "#c23b2e", "#7fa83e", "#e0b23a", "#8e3b52", "#e58a2e")
    for j in range(3):
        o.box(x0, x1, 0.35 + j * 0.42, 0.45 + j * 0.42, z - 0.5 - j * 0.45, z - j * 0.45, "#9a7a52", "slats")
        n = int((x1 - x0) / 0.5)
        for i in range(n):
            x = x0 + (i + 0.5) * (x1 - x0) / n
            o.box(x - 0.2, x + 0.2, 0.45 + j * 0.42, 0.6 + j * 0.42, z - 0.46 - j * 0.45, z - 0.04 - j * 0.45, cs[(i * 2 + j) % 6], "leaves")
    o.hit(x0, x1, 0, 1.3, z - 1.3, z)


# ---------------------------------------------------------------- comercios, de Maipú a Saavedra/Echeverría

def _victoria(bag):
    """Panificación Victoria: una sola esquina, con ochava hacia el cruce."""
    o = Obra((0, 0), (1, 0), bag)
    a1, a0 = _at(ROAD_L, 34.5, -8.6), _at(ROAD_L, 24, -8.6)
    b0, b1 = (153.4, 547.4), (149.4, 558.4)
    ring = [a0, a1, b1, b0]
    navy, brick, cream = "#2b303a", "#e9cbbb", "#e6d3a0"
    walls(o, ring, 2.7, 3.7, brick, "brick"); walls(o, ring, 0, 2.7, brick, "brick"); walls(o, ring, 3.7, 5.3, navy, "plain", 0.3, True, 0.12)
    walls(o, ring, 2.68, 2.92, "#1f2126", "plain", 1.0, False, 0.95); o.slab(_ccw(ring), 5.0, 5.1, "#8c8a85", tex="roof_flat")
    y, c = o.side(a1, a0), o.side(a0, b0)
    m, ly, lc = o.side(b0, b1), math.dist(a1, a0), math.dist(a0, b0)
    # ochava: vidrios con marcos crema, cortinas claras y puerta oscura en el medio
    c.box(0.1, lc - 0.1, 0.05, 2.6, 0, 0.06, cream, "plain"); c.box(lc / 2 - 0.75, lc / 2 + 0.75, 0.05, 2.45, 0.06, 0.09, "#2b2a28", "glass")
    for x0, x1 in ((0.3, lc / 2 - 0.95), (lc / 2 + 0.95, lc - 0.3)):
        c.box(x0, x1, 0.25, 2.45, 0.06, 0.09, "#cfd6d8", "glass"); c.box((x0 + x1) / 2 - 0.05, (x0 + x1) / 2 + 0.05, 0.25, 2.45, 0.09, 0.13, cream)
    c.text(lc / 2, 4.95, 0.16, "PANIFICACIÓN", min(4.2, lc - 0.7), "#c9cdd2")
    _disc(c, lc / 2, 3.85, 0.98, 0.2, "#d6d7d4", 0.86); c.calco(lc / 2, 3.85, 0.22, "vp", 1.96, 1.76, 0.5)
    # sobre Yrigoyen
    for x0, x1 in ((1.0, 2.6), (3.6, 5.2), (6.4, 9.9)):
        y.box(x0 - 0.1, x1 + 0.1, 0.2, 2.6, 0, 0.06, cream); y.box(x0, x1, 0.3, 2.5, 0.06, 0.09, "#c4cdd0", "glass")
        for i in range(1, max(2, round((x1 - x0) / 0.9))):
            x = x0 + (x1 - x0) * i / max(2, round((x1 - x0) / 0.9)); y.box(x - 0.05, x + 0.05, 0.3, 2.5, 0.09, 0.13, cream)
    y.calco(ly / 2, 4.5, 0.15, "victoria", min(ly - 0.1, 9.8), 1.58, 0.5)
    m.box(1.2, 3.0, 0.3, 2.5, 0, 0.08, "#c4cdd0", "glass"); m.box(5, 9, 0.3, 2.5, 0, 0.08, cream, "slats"); m.text(5.5, 4.5, 0.16, "PANIFICACIÓN VICTORIA", 7.5, "#e8e6de")
    for x in (2.6, 5.8):                             # canteros de ladrillo
        y.box(x - 0.9, x + 0.9, 0, 0.42, 0.25, 0.95, brick, "brick", True)
        for i in range(4):
            _bush(y, x - 0.6 + i * 0.4, 0.6, 0.6, 0.27)
    for i in range(5):                               # postes de madera apoyados
        m.box(0.35 + i * 0.12, 0.42 + i * 0.12, 0, 2.5, 0.15, 0.22, cream, gx=8)
    # cancha con cerco azul atrás
    for q0, q1 in ((a1, b1), (b1, b0), (a0, a1)):
        k = o.side(q0, q1); ln = math.dist(q0, q1)
        for i in range(int(ln / 2.4) + 1):
            k.box(i * 2.4, i * 2.4 + 0.07, 5.1, 7.4, -1.6, -1.53, "#3b5fae", "metal")
        for yy in (6.2, 7.35):
            k.box(0, ln, yy, yy + 0.05, -1.6, -1.55, "#3b5fae", "metal")
    # corralito blanco de motos en la punta de la vereda
    k = Obra((157.2, 543.6), (0.45, 0.89), bag)
    for x in (0, 2.3):
        for z in (0, 1.5):
            k.box(x - 0.06, x + 0.06, 0, 1.0, z - 0.06, z + 0.06, WHITE)
    for x0, x1, z0, z1 in ((0, 2.3, 0, 0), (0, 2.3, 1.5, 1.5), (0, 0, 0, 1.5)):
        for yy in (0.45, 0.9):
            k.box(x0 - 0.04, x1 + 0.04, yy, yy + 0.09, z0 - 0.04, z1 + 0.04, WHITE)
    k.hit(0, 2.3, 0, 1.0, 0, 1.5)
    for z, col in ((0.45, "#2446a0"), (1.05, "#33363b")):
        for x in (0.45, 1.75):
            k.ball(x, 0.3, z, 0.27, "#1c1d20", "rubber")
        k.box(0.5, 1.7, 0.42, 0.72, z - 0.13, z + 0.13, col); k.box(0.9, 1.65, 0.72, 0.84, z - 0.12, z + 0.12, "#6b3a30"); k.box(0.42, 0.5, 0.7, 1.08, z - 0.3, z + 0.3, "#26282b")
    for s in (27.5, 33.5):
        q = _at(ROAD_L, s, -7.0); _crespon(o, q[0], q[1])
    q = (148.6, 553.0); _crespon(o, *q)


def comercios() -> dict:
    o0 = Obra((0, 0), (1, 0))
    bag = o0.bag
    _victoria(bag)
    # paredón con enredadera y portón oscuro al lado de la panadería
    o, L = _lote(35.0, 43.5, 9.2, bag)
    o.box(0, L, 0, 2.6, -0.3, 0, "#dccfc0", "brick", True); o.box(0.6, 3.6, 0, 2.4, 0, 0.06, "#4a4d50", "slats")
    for i in range(8):
        _bush(o, 4.2 + i * 0.55, 1.6 + 0.4 * (i % 3), 0.12, 0.5)
    # verdulería La Costanera (planta baja) con vivienda arriba, y el cerco de chapa amarilla con medianera de ladrillo
    o, L = _lote(43.5, 60.0, 11.0, bag)
    a, wall = L - 5.2, "#ece6da"
    o.box(a + 0.1, L, 0, 2.3, -0.12, 0, "#dcb93e", "corrugated", True); o.box(a, L, 0, 5.4, -9, -8.7, "#e6ccb8", "brick", True); o.box(L - 0.3, L, 0, 5.6, -8.7, -0.2, "#e6ccb8", "brick", True)
    for i in range(6):
        _bush(o, a + 0.6 + i * 0.8, 2.35, -0.3, 0.38)
    _body(o, 0, a, 3.1, 10, wall); o.box(0, a, 3.1, 6.2, -10, -1.3, wall, "plaster", True)
    o.box(-0.1, a + 0.1, 3.0, 3.3, -1.4, 0.05, wall, "plaster"); o.rail(0.1, a - 0.1, 3.3, 0.0, "#4a4038", 1.0, 1.3); bars(o, 0.1, a - 0.1, 3.3, 4.2, 0.0, "#4a4038", 0.2)
    o.face([(-0.6, 6.1, 0.3), (a + 0.6, 6.1, 0.3), (a + 0.6, 7.4, -5.5), (-0.6, 7.4, -5.5)], "#9d9a94", "corrugated", 2.0)
    o.face([(a + 0.6, 6.1, -10.4), (-0.6, 6.1, -10.4), (-0.6, 7.4, -5.5), (a + 0.6, 7.4, -5.5)], "#9d9a94", "corrugated", 2.0)
    o.box(-0.6, a + 0.6, 6.0, 6.12, 0.2, 0.32, "#6a4a34"); o.prof([(0, 6.1), (a, 6.1), (a, 6.15), (0, 6.15)], -1.35, 0.2, "#8a5f42")
    for x in (1.6, a - 2.0):                         # ventanas con postigos y puerta-balcón abierta
        o.box(x - 0.8, x + 0.8, 4.0, 5.5, -1.3, -1.22, "#8a4a30", "shutter")
    m = a / 2
    o.box(m - 0.75, m + 0.75, 3.3, 5.6, -1.3, -1.24, "#d9dcd8", "glass"); o.box(m - 1.4, m - 0.78, 3.3, 5.6, -1.24, -1.18, "#8a4a30", "shutter"); o.box(m + 0.78, m + 1.4, 3.3, 5.6, -1.24, -1.18, "#8a4a30", "shutter")
    o.box(m - 2.9, m - 2.1, 3.4, 4.0, -1.0, -0.65, "#e8e8e4")
    o.box(0.3, 5.4, 0.05, 2.6, 0, 0.03, "#2a2622"); _fruit(o, 2.0, 5.3, 1.5)          # local abierto y frutas
    _win(o, 5.9, 8.6, 0.5, 2.5, "#4a4f50", WHITE, 3); o.text(6.8, 2.05, 0.12, "HUEVOS", 1.3, "#f4f2ea"); o.text(6.8, 1.6, 0.12, "MAPLE", 1.0, "#f4f2ea"); o.text(8.0, 1.8, 0.12, "CREMA", 0.8, "#f4f2ea")
    if a > 9.8:
        _win(o, 8.9, 9.8, 0.05, 2.5, "#c9d0d0", WHITE)
    o.face([(5.4, 2.95, 0.0), (5.4, 2.55, 2.6), (a + 1.6, 2.55, 2.6), (a + 1.6, 2.95, 0.0)], "#8f8c86", "corrugated", 2.0); o.face([(a + 1.6, 2.94, 0.0), (a + 1.6, 2.54, 2.6), (5.4, 2.54, 2.6), (5.4, 2.94, 0.0)], "#a33a30", "corrugated", 2.0)
    for x in (5.5, a + 1.4):
        o.cyl(x, 0, 2.5, 0.06, 2.55, "#d9d5cc", "metal")
    o.box(-0.4, 5.5, 2.6, 4.05, 1.9, 2.0, "#eef0e4"); o.text(2.55, 3.42, 2.03, "La Costanera", 4.2, "#8fa23c"); o.box(-0.4, 5.5, 2.62, 2.92, 2.0, 2.02, "#5f8f3e"); o.text(2.55, 2.77, 2.04, "VENTAS POR MAYOR Y MENOR", 4.4, "#ffffff"); o.text(2.55, 3.85, 2.03, "VERDULERÍA", 2.2, "#6d8f3a")
    for x in (-0.3, 5.4):
        o.cyl(x, 0, 1.95, 0.05, 2.6, "#b9b6ae", "metal")
    for i in range(3):                               # cajones apilados y pizarras
        for j in range(5 - i):
            o.box(0.1 + i * 0.62, 0.66 + i * 0.62, j * 0.3, j * 0.3 + 0.26, 2.3, 2.75, "#a8875a", "slats")
    o.hit(0.1, 1.9, 0, 1.5, 2.3, 2.75); _board(o, -0.7, 2.9, 1.0, 1.5, lines=(("NARANJA", 0.85), ("3 KG 2000", 0.85))); _board(o, 8.2, 2.2, 0.7, 1.2)
    # ¡Qué Pollo!: local amarillo y rojo, enrejado, un escalón más adelante que el pasaje de Miriam
    o, L = _lote(60.0, 64.8, 9.6, bag)
    _body(o, 0, L, 3.3, 8, "#e9c230"); o.box(0.25, L - 0.25, 0.5, 2.5, 0, 0.04, "#c9cfcb", "glass"); o.box(0, L, 0, 0.5, 0, 0.08, "#ecd0c2", "brick"); _grille(o, 0.25, L - 0.25, 0.5, 2.5)
    o.box(-0.15, L + 0.1, 2.55, 3.75, 0, 1.15, "#c9252d"); o.calco(L / 2 - 0.025, 3.15, 1.17, "pollo", L + 0.25, 1.2, 0.5)
    o.box(2.2, 3.3, 2.05, 2.5, 0.05, 0.35, "#e8e8e4"); o.box(L - 0.1, L + 0.7, 0, 1.15, 0.7, 1.5, "#e3bf2f", "plaster", True); o.box(L + 0.05, L + 0.5, 0.4, 1.0, 1.5, 1.53, "#8d9092")
    # pasaje de Miriam: locales chicos atrás, jardín con reja y árbol grande
    o, L = _lote(64.8, 70.8, 9.6, bag)
    _body(o, 0.2, L, 3.0, 5, WHITE, "plaster", -6.5); o.box(L - 1.9, L - 0.1, 2.1, 2.9, -6.5, -6.1, "#8f2f55"); o.text(L - 1.0, 2.5, -6.06, "MIRIAM", 1.4, "#ffffff")
    for x in (L - 1.6, L - 3.2):
        _win(o, x, x + 0.9, 0.05, 2.1, GLASS, WHITE, 1, "glass", -6.5); _grille(o, x, x + 0.9, 0.05, 2.1, -6.38)
    for x0, x1 in ((0.3, 2.9),):
        bars(o, x0, x1, 0.1, 1.5, -0.6, IRON, 0.16); o.box(x0, x1, 1.45, 1.5, -0.63, -0.57, IRON); o.hit(x0, x1, 0, 1.5, -0.65, -0.55)
    for x, z, r in ((0.8, -1.4, 0.6), (1.7, -1.8, 0.7), (2.4, -1.2, 0.5), (1.2, -2.6, 0.8)):
        _bush(o, x, r * 0.8, z, r)
    o.cyl(0.35, 0, 0.3, 0.05, 3.6, "#8d9092", "metal"); o.box(-0.1, 1.5, 2.3, 3.6, 0.25, 0.35, "#a8322e"); o.text(0.7, 3.15, 0.38, "MIRIAM", 1.3, "#ffffff")
    o.box(0.0, 0.9, 0, 1.25, 0.8, 1.4, "#c22f2b", "plaster", True); o.box(-1.0, -0.05, 0, 1.25, 0.8, 1.4, "#8b8f93", "plaster", True); _board(o, 3.4, 0.9, 0.45, 1.3, "#d2553f")
    # lavandería: frente gris de dos plantas en tres paños
    o, L = _lote(70.8, 80.3, 11.0, bag)
    g1, g2 = "#8f9498", "#73787d"
    _body(o, 0, L, 5.7, 12, g1); o.box(L * 0.42, L * 0.6, 0, 5.9, 0, 0.3, g2, "plaster"); o.box(-0.05, L + 0.05, 5.5, 5.85, 0, 0.12, g2, "plaster")
    for x0, x1 in ((0.7, L * 0.4), (L * 0.64, L - 0.5)):
        _win(o, x0, x1, 3.3, 5.0, "#4f5a60", g2, 3); _grille(o, x0, x1, 3.3, 5.0, 0.16, "#c9cccc", 0.2)
        _win(o, x0, x1, 0.3 if x0 > 2 else 0.05, 2.5, "#59646a", g2, 3); _grille(o, x0, x1, 0.4, 2.5, 0.16, "#c9cccc", 0.2)
    o.text(L * 0.24, 2.85, 0.1, "LA LAVANDERÍA", 3.3, "#5f8fd0"); o.box(L * 0.44, L * 0.58, 0.9, 2.5, 0.3, 0.33, "#2f6fb8"); _disc(o, L * 0.51, 1.9, 0.5, 0.36, "#e8f1fa"); o.text(L * 0.51, 1.9, 0.38, "100", 0.6, "#2f6fb8")
    o.box(-0.35, 0.35, 0, 1.5, 1.0, 1.5, WHITE, "plaster", True)
    # servicio técnico: casita de ladrillo con galpón blanco detrás
    o, L = _lote(80.3, 87.2, 11.0, bag)
    _body(o, 0, L, 3.1, 3, "#ecd0c2", "brick"); o.box(-0.05, L + 0.05, 2.95, 3.2, 0, 0.1, "#f0dbd0", "brick"); _body(o, 0.2, L, 5.0, 9, WHITE, "plaster", -3.0); o.box(1.6, L - 1.4, 5.0, 5.8, -9, -4.5, WHITE, "plaster")
    for i in range(4):
        o.box(2.0 + i * 0.95, 2.6 + i * 0.95, 5.2, 5.6, -4.5, -4.46, "#6b757b", "glass")
    for x0, x1 in ((0.5, 2.3), (L - 2.3, L - 0.5)):
        _win(o, x0, x1, 0.9, 2.3, "#6d777c", WHITE); _grille(o, x0, x1, 0.9, 2.3, 0.14, "#efefec", 0.22); o.box(x0 + 0.3, x1 - 0.3, 1.3, 1.75, 0.18, 0.2, "#e9e9e6"); o.text((x0 + x1) / 2, 1.52, 0.22, "REPARACIÓN", 1.05, "#26282b")
    _win(o, L / 2 - 0.55, L / 2 + 0.55, 0.05, 2.3, "#59646a", DARK, 2); o.box(L / 2 - 1.1, L / 2 + 1.1, 2.5, 3.75, 0.1, 0.18, "#eceeee"); o.text(L / 2, 3.5, 0.2, "SERVICIO TÉCNICO", 1.95, "#26282b"); o.box(L / 2 - 0.55, L / 2 + 0.55, 2.7, 3.2, 0.18, 0.2, "#b5312c")
    o.box(0.3, L - 0.3, 0, 0.16, 0, 1.3, "#b9b4a8", "concrete")
    # entrada de autos y ferretería / corralón
    o, L = _lote(87.2, 101.5, 11.0, bag)
    f, ye = L - 3.9, "#e8c12c"
    _body(o, 0, f, 5.0, 13, ye); o.box(-0.05, f + 0.05, 4.8, 5.1, 0, 0.1, "#f0d560", "plaster"); o.box(f, f + 0.03, 0, 4.9, -13, 0, "#d9d6cf", "plaster")
    for i in range(3):
        x0 = 0.35 + i * (f - 0.5) / 3; x1 = x0 + (f - 0.5) / 3 - 0.3
        o.box(x0, x1, 0.02, 2.75, 0, 0.05, "#d29a2a", "shutter"); _win(o, (x0 + x1) / 2 - 0.55, (x0 + x1) / 2 + 0.55, 3.75, 4.55, "#4a5054", ye); _grille(o, (x0 + x1) / 2 - 0.55, (x0 + x1) / 2 + 0.55, 3.75, 4.55, 0.13, "#26282b")
    o.box(0.9, f - 0.9, 2.9, 3.5, 0, 0.12, "#f0e9ea"); o.box(0.9, 3.9, 2.9, 3.5, 0.12, 0.14, "#d8527c"); o.box(f - 3.9, f - 0.9, 2.9, 3.5, 0.12, 0.14, "#d8527c"); o.text(2.4, 3.2, 0.17, "FERRETERÍA", 2.7, "#ffffff"); o.text(f - 2.4, 3.2, 0.17, "CORRALÓN", 2.5, "#ffffff")
    for x in (0.1, f * 0.68):
        o.box(x, x + 0.9, 0, 2.0, 0.12, 0.22, "#7d8286", "corrugated", gx=5)
    for x in (-0.12, f + 0.05):                      # muritos amarillos que separan los playones
        o.box(x, x + 0.18, 0, 0.75, 0.1, 3.6, ye, "plaster", True)
    # casa naranja con local blanco adelante
    o, L = _lote(101.5, 109.6, 11.0, bag)
    oc = "#e0a23c"
    _body(o, 0, L, 6.0, 10, oc, "plaster", -2.2); o.box(-0.05, L + 0.05, 5.8, 6.1, -2.3, -2.05, "#edd7a4", "plaster"); o.box(1.5, 4.6, 3.6, 5.6, -2.2, -2.14, "#8b6a34")
    _win(o, L - 2.2, L - 0.9, 4.2, 5.4, "#4a5054", oc, 1, "glass", -2.2); _grille(o, L - 2.2, L - 0.9, 4.2, 5.4, -2.07, "#26282b"); o.box(L - 2.0, L - 0.25, 0.02, 2.6, -2.2, -2.12, "#cf6a28", "slats")
    _body(o, 0.2, L - 2.3, 3.5, 2.4, "#f3eeea", "plaster", 0.2); _win(o, 0.8, L - 2.9, 0.25, 2.4, "#8a9296", "#b8432f", 4, "glass", 0.2); _grille(o, 0.8, L - 2.9, 0.25, 2.4, 0.34, "#b8432f", 0.45)
    for x in (1.5, 2.6, 3.6):
        _bush(o, x, 0.75, 0.42, 0.22)
    o.cyl(L - 0.6, 0, 2.6, 0.07, 4.2, "#3f5a48", "metal"); o.box(L - 2.4, L - 0.65, 2.7, 3.6, 2.56, 2.64, "#f0e79a"); o.text(L - 1.5, 3.15, 2.68, "SANREMO", 1.5, "#7a4a9a")
    # El Chiru: carnicería y verdulería
    o, L = _lote(109.6, 118.2, 10.6, bag)
    _body(o, 0, L, 6.0, 13, "#f1f0ec"); o.box(-0.05, L + 0.05, 5.85, 6.1, 0, 0.1, "#dad9d4"); o.box(0.3, L - 0.3, 2.5, 3.2, 0, 0.06, "#4b5054"); _win(o, 0.3, L - 1.6, 0.35, 2.45, "#5b5f58", WHITE, 2); _win(o, L - 1.4, L - 0.4, 0.05, 2.45, "#3a3e40", WHITE)
    h = L / 2
    for x0, x1, t, sub, c1 in ((0.35, h - 0.05, "CARNICERÍA", "TERNERA - POLLO - CERDO", "#8fae5c"), (h + 0.05, L - 0.35, "VERDULERÍA", "FRUTAS - VERDURAS - FRUTOS SECOS", "#7fa23e")):
        c = (x0 + x1) / 2
        o.box(x0, x1, 3.3, 4.75, 0, 0.1, c1); o.box(c - 1.2, c + 1.2, 4.2, 4.62, 0.1, 0.13, "#c4242b"); o.text(c, 4.41, 0.15, t, 2.0, "#ffffff"); o.text(c, 3.92, 0.13, "El Chiru", 1.5, "#ffffff"); o.box(x0, x1, 3.3, 3.58, 0.1, 0.12, "#1f2226"); o.text(c, 3.44, 0.14, sub, 3.1, "#ffffff")
    for i in range(8):                               # mostrador de verduras detrás del vidrio
        o.box(h + 0.1 + i * 0.26, h + 0.32 + i * 0.26, 0.9, 1.1, 0.08, 0.12, ("#d9822b", "#7fa83e", "#c23b2e", "#e0b23a")[i % 4])
    o.box(h - 1.1, h + 1.1, 2.55, 3.15, 0.06, 0.1, "#cfc7a4"); o.text(h, 2.85, 0.12, "El Chiru", 1.4, "#26282b")
    o.box(0, L, 0, 0.18, 0, 1.0, "#c9c5bb", "concrete"); _board(o, 1.0, 1.9, 0.7, 1.2, lines=(("OFERTA", 0.55),)); _board(o, L - 0.8, 1.7, 0.7, 1.2); _board(o, -0.9, 1.4, 1.1, 1.7, "#2f4a3c", (("OFERTA", 0.85), ("ASADO", 0.8), ("MANZANA", 0.9)))
    o.box(L + 0.05, L + 0.75, 0, 1.5, 1.0, 1.5, WHITE, "plaster", True); o.box(L + 0.8, L + 1.9, 0, 1.4, 1.0, 1.5, oc, "plaster", True)
    # terreno arbolado con cerco verde y casa al fondo
    o, L = _lote(118.2, 126.2, 9.6, bag)
    o.box(0, L - 0.2, 0, 1.6, -0.1, 0, "#2f6b52", "slats", True); _body(o, 0.5, L - 1.5, 3.0, 5, "#e2dccb", "plaster", -8); hip(o, 0, L - 1, -13.5, -7.5, 3.0, 4.2, 2.2)
    for i in range(6):
        _bush(o, 0.6 + i * 1.2, 1.5, -0.7, 0.65)
    # galpones de la esquina: San Ignacio, Casa Moresi, Maxi Kiosco Costanera y el local rosa de las tres ventanas redondas
    o, L = _lote(126.2, 131.0, 8.6, bag)
    _body(o, 0, L, 5.3, 12, "#c9a99c", "corrugated"); o.box(0, L, 5.2, 5.45, 0, 0.1, "#7a8086", "metal"); o.box(0.1, 3.7, 2.95, 4.95, 0, 0.12, "#2f62ae"); o.box(0.25, 3.55, 3.0, 3.95, 0.12, 0.14, "#e9e4da")
    o.text(1.9, 4.45, 0.16, "SAN IGNACIO", 3.0, "#ffffff"); o.text(1.5, 3.5, 0.17, "FAWNA", 1.9, "#4a5560"); _win(o, 0.25, 3.6, 0.1, 2.4, "#6e8790", "#5a7f8c", 3)
    for x in (4.0, 4.45):                            # escalera marinera
        o.box(x, x + 0.05, 1.4, 5.6, 0.1, 0.15, "#7b4a3a", "metal")
    for i in range(11):
        o.box(4.0, 4.5, 1.6 + i * 0.36, 1.64 + i * 0.36, 0.1, 0.15, "#7b4a3a", "metal")
    o.face([(-0.3, 2.85, 0.1), (-0.3, 2.45, 1.7), (5.6, 2.45, 1.7), (5.6, 2.85, 0.1)], "#7fb2dc", "plain", 2.0); o.face([(5.6, 2.84, 0.1), (5.6, 2.44, 1.7), (-0.3, 2.44, 1.7), (-0.3, 2.84, 0.1)], "#a9cce6", "plain", 2.0)
    o, L = _lote(131.0, 136.4, 8.6, bag)
    _body(o, 0, L, 5.8, 11, "#565b60", "corrugated"); o.box(0.2, L - 0.15, 3.1, 5.3, 0, 0.12, "#1f5bb5"); o.box(L * 0.6, L - 0.3, 3.75, 5.1, 0.12, 0.14, "#dfe9f4"); o.box(L * 0.7, L - 0.6, 4.55, 4.8, 0.14, 0.2, "#b9c6d2"); o.box(L * 0.7, L * 0.7 + 0.3, 3.95, 4.6, 0.14, 0.2, "#b9c6d2"); o.box(L * 0.66, L - 0.5, 3.85, 4.0, 0.14, 0.2, "#b9c6d2")
    o.text(L * 0.31, 4.88, 0.15, "CASA MORESI", 2.9, "#ffffff"); o.text(L * 0.31, 4.45, 0.15, "SERVICE OFICIAL", 1.6, "#dfe9f4"); o.text(L * 0.31, 4.08, 0.15, "JANOME", 1.9, "#ffffff"); o.text(L * 0.4, 3.35, 0.15, "3543 433488", 1.7, "#ffffff")
    o.box(0.15, L - 0.1, 2.5, 2.85, 0, 0.14, "#e4e4e2"); o.text(L / 2, 2.68, 0.17, "SINGER  SIRUBA  ALFA", 4.0, "#b5312c"); _win(o, 1.5, L - 0.3, 0.45, 2.4, "#5f6c72", "#d2d3d2", 2); o.box(0.2, 1.3, 0.05, 2.4, 0, 0.04, "#2b2d30"); o.box(1.5, L - 0.3, 0.12, 0.42, 0, 0.1, "#dcdcda"); o.text(L * 0.62, 0.27, 0.12, "MÁQUINAS DE COSER - REPUESTOS", 3.0, "#26282b")
    for x in (2.2, 3.1, 4.0):
        o.box(x - 0.25, x + 0.25, 0.55, 0.62, 0.08, 0.14, "#f4f4f2"); o.box(x - 0.2, x + 0.22, 0.85, 0.95, 0.08, 0.14, "#f4f4f2"); o.box(x + 0.12, x + 0.22, 0.6, 0.9, 0.08, 0.14, "#f4f4f2")
    o, L = _lote(136.4, 143.0, 8.6, bag)
    red = "#c8242c"
    _body(o, 0, L, 5.9, 8, "#c9973a", "corrugated"); o.box(0.2, L - 0.1, 3.1, 5.6, 0, 0.12, red); o.box(L * 0.45, L - 0.2, 3.45, 5.5, 0.12, 0.14, "#7d2a2a"); o.text(L * 0.24, 4.7, 0.15, "Coca-Cola", 2.3, "#ffffff")
    for x, c in ((L * 0.6, "#caa07e"), (L * 0.82, "#b98a68")):                       # las dos personas de la publicidad, apenas sugeridas
        _disc(o, x, 4.65, 0.36, 0.17, c); o.box(x - 0.55, x + 0.55, 3.5, 4.3, 0.14, 0.16, "#d9c9b8" if x < L * 0.7 else "#4a6a9a"); _disc(o, x, 4.87, 0.37, 0.18, "#2a201c", 0.2)
    o.box(-1.2, L + 0.1, 2.55, 3.05, 0.1, 0.25, red); o.text(L * 0.45, 2.8, 0.28, "Maxi Kiosco Costanera", 3.7, "#ffffff"); o.text(-0.45, 2.8, 0.28, "Coca-Cola", 1.0, "#ffffff"); o.text(L - 0.65, 2.8, 0.28, "Coca-Cola", 1.0, "#ffffff")
    o.box(0.1, L - 0.1, 0.02, 2.5, 0, 0.05, "#3a2224"); o.box(1.6, 4.9, 1.05, 2.2, 0.05, 0.08, "#33383a", "glass"); o.box(1.6, 4.9, 0.05, 1.0, 0.05, 0.12, red); o.text(3.2, 0.55, 0.14, "Coca-Cola", 2.0, "#ffffff"); o.box(0.15, 0.55, 0.1, 2.2, 0.05, 0.1, "#b5202a"); o.text(0.35, 1.9, 0.12, "HIELO", 0.36, "#ffffff"); o.box(5.0, L - 0.2, 0.1, 2.4, 0.05, 0.1, "#8d2a30")
    for x in (1.6, 4.6):
        _table(o, x, 1.3, 0, red, red)
    o, L = _lote(143.0, 153.0, 8.6, bag)
    d = 4.6                                          # la manzana termina en punta: poca profundidad
    _body(o, 0, L, 5.9, d, "#dfa3b8", "corrugated"); o.box(-0.08, L, 5.8, 6.05, -d, 0.1, "#8d9297", "metal"); o.box(-0.06, 0.12, 0, 5.9, 0, 0.08, "#c98aa2", "metal")
    for i in range(3):
        x = 2.0 + i * 2.75
        _disc(o, x, 4.25, 0.72, 0.06, "#b98a9c"); _disc(o, x, 4.25, 0.6, 0.09, "#4b5054")
    for i in range(3):
        o.box(0.25 + i * (L - 0.3) / 3, i * (L - 0.3) / 3 + (L - 0.3) / 3, 0.05, 2.75, 0, 0.05, "#8c8f90", "shutter")
    o.box(L * 0.52, L * 0.7, 1.4, 1.9, 0.05, 0.07, "#e9e9e6"); o.box(0, L, 2.8, 2.92, 0, 0.12, "#c98aa2", "metal")
    # suelo
    block = Polygon([(151, 533), (120, 616), (215, 650), (260, 665)] + [tuple(ROAD_L.interpolate(s).coords[0]) for s in range(176, 8, -4)]).buffer(0)
    z = _big(block.intersection(_band(ROAD_L, 16, 172, -6.6, -24.0)).difference(unary_union([MAIPU.buffer(6.4), SAAVEDRA.buffer(6.4)]))).simplify(0.05)
    pave = _band(ROAD_L, 14, 44, -6.0, -24).union(_band(ROAD_L, 126, 172, -6.0, -8.8)).union(_band(ROAD_L, 44, 60, -6.0, -11.2))
    green = _band(ROAD_L, 118.4, 126, -9.8, -24).union(_band(ROAD_L, 65, 70.6, -10.2, -16)).union(_band(ROAD_L, 35, 43, -9.6, -24))
    g = lambda q: q.intersection(z)
    ground = soil("green", g(green)) + soil("lajas", g(pave.difference(green))) + soil("concrete", g(z.difference(unary_union([pave, green]))))
    trees = [(*_at(ROAD_L, 67.6, -9.0), "round"), (*_at(ROAD_L, 123, -13), "tall"), (*_at(ROAD_L, 120, -11.2), "round"), (*_at(ROAD_L, 39, -12.5), "tall"), (*_at(ROAD_L, 41, -17), "palm"), (*_at(ROAD_L, 124.5, -10.6), "round")]
    yaw = lambda s: math.degrees(math.atan2(*reversed([q - p for p, q in zip(ROAD_L.interpolate(s - 1).coords[0], ROAD_L.interpolate(s + 1).coords[0])])))
    car = list(_at(ROAD_L, 89.2, -12.5))
    return {"aclarar": 0.62, "vereda_min": 3.0, "zona": [[round(v, 2) for v in q] for q in z.exterior.coords[:-1]], "piezas": o0.out(), "suelo": ground,
            "arboles": [(round(x, 2), round(q, 2), t) for x, q, t in trees], "arboles_fijos": True, "sin_arboles": [_ring(_band(ROAD_L, 14, 176, -3.0, -8.6))], "estacionados": [[car, car, 1, yaw(89) + 90]]}


# ---------------------------------------------------------------- casas con jardín, de Saavedra al salón

def casas() -> dict:
    o0 = Obra((0, 0), (1, 0))
    bag = o0.bag

    def run(s0, s1, off=8.2, step=4.5):
        """Tramos rectos del cerco, de sur a norte."""
        n = max(1, round((s1 - s0) / step))
        return [_lote(s1 - (s1 - s0) * (i + 1) / n, s1 - (s1 - s0) * i / n, off, bag) for i in range(n)]

    def pier(s, h=2.0, off=8.2):
        o, _ = _lote(s - 0.5, s + 0.5, off, bag)
        o.box(0.12, 0.88, 0, h, -0.6, 0.15, STONE, "piedra", True); o.box(0.06, 0.94, h, h + 0.12, -0.66, 0.21, STONE2, "piedra")

    def slats(o, L, base, top, col, tight=0.13, w=0.09):
        o.box(0, L, 0, base, -0.4, 0, STONE, "piedra", True)
        bars(o, 0.05, L, base, top, -0.2, col, tight, w)
        for y in (base + 0.12, top - 0.25):
            o.box(0, L, y, y + 0.06, -0.26, -0.22, col, "metal")
        o.hit(0, L, base, top, -0.28, -0.12)
    # casa del jardín (captura 36): enredadera, portoncito, reja tapada y reja oscura hasta la esquina
    for o, L in run(209, 222):
        slats(o, L, 0.4, 1.7, IRON, 0.3, 0.05)
        for i in range(int(L / 0.62) + 1):
            _bush(o, i * 0.62, 1.45 + 0.12 * (i % 3), -0.2, 0.6, "#a4c87a"); _bush(o, i * 0.62 + 0.3, 0.8, 0.05, 0.48, "#95bb6c")
    for s in (222.4, 208.6, 206.8, 196.6, 187.6):
        pier(s)
    for o, L in run(207.2, 208.2):
        bars(o, 0.05, L, 0.1, 1.8, -0.2, IRON, 0.14); o.hit(0, L, 0, 1.8, -0.28, -0.12)
    for o, L in run(197, 206.4):
        slats(o, L, 0.55, 1.75, IRON, 0.18, 0.04)
        for i in range(int(L / 0.6) + 1):
            _bush(o, i * 0.6, 1.9 + 0.15 * (i % 2), -0.15, 0.68, "#b0d284"); _bush(o, i * 0.6 + 0.2, 1.15, 0.15, 0.42 + 0.12 * (i % 3), "#a4c87a")
    for o, L in run(188, 196.2):
        slats(o, L, 0.5, 1.95, "#34373a")
    k = o0.side(_at(ROAD_L, 187.6, -8.4), (252.2, 669.6))
    ln = math.dist(_at(ROAD_L, 187.6, -8.4), (252.2, 669.6)); slats(k, ln, 0.5, 1.95, "#34373a")
    o, L = _lote(192, 212, 20.0, bag)                # vivienda blanca de dos plantas, al fondo
    w = "#eceae4"
    o.box(3, 13, 0, 3.0, -9, 0, w, "plaster", True); hip(o, 2.3, 13.7, -9.7, 0.7, 3.0, 4.6, 3.4, "#a9a59c", "corrugated"); o.box(6, 12, 3, 5.9, -8.5, -2.5, w, "plaster", True); hip(o, 5.4, 12.6, -9.1, -1.9, 5.9, 7.0, 2.6, "#8f9296", "corrugated")
    for x in (4.2, 7.4, 10.6):
        _win(o, x, x + 1.4, 1.0, 2.2, GLASS, "#c9c5bb", 2)
    for x in (7.2, 9.8):
        _win(o, x, x + 1.1, 3.9, 5.1, GLASS, "#c9c5bb", 2, "glass", -2.5)
    # casa de las palmeras (37): portón chico, zócalo alto de piedra con tablitas grises y entrada de autos
    grey = "#7d776f"
    for s in (245.2, 242.4, 228.2):
        pier(s, 2.05)
    for o, L in run(242.9, 244.7):
        bars(o, 0.05, L, 0.1, 1.75, -0.2, "#5e5953", 0.14); o.box(0, L, 0.2, 0.9, -0.24, -0.18, "#5e5953", "metal"); o.hit(0, L, 0, 1.8, -0.28, -0.12)
    for o, L in run(228.7, 241.9):
        slats(o, L, 0.75, 2.0, grey)
        for i in range(int(L / 0.45)):
            o.box(i * 0.45 + 0.05, i * 0.45 + 0.09, 2.0, 2.18, -0.22, -0.18, grey)
    o, L = _lote(224.4, 243.0, 16.5, bag)
    o.box(4.6, L, 0, 2.7, -8.5, 0, "#b79a90", "brick", True); hip(o, 3.8, L + 0.8, -9.3, 0.9, 2.7, 4.5, 3.6, "#a2a4a4", "corrugated"); o.box(L - 3.4, L - 0.6, 0.02, 2.3, 0, 0.06, "#8d9092", "slats")
    _win(o, 6.4, 8.8, 0.9, 2.1, GLASS, WHITE, 3); _win(o, 10.2, 11.2, 0.05, 2.2, "#5a3a28", WHITE, 1, "door")
    o.box(0.5, 7.5, 0, 5.4, -15.5, -9.5, "#eee7d2", "plaster", True); hip(o, -0.1, 8.1, -16.1, -8.9, 5.4, 6.7, 2.8, "#b9b4a8", "corrugated")
    for x in (1.4, 4.6):
        _win(o, x, x + 1.4, 3.6, 4.8, GLASS, WHITE, 2, "glass", -9.5)
    for i in range(7):                               # copete verde detrás del cerco
        q = _at(ROAD_L, 230.5 + i * 1.7, -9.4); o0.ball(q[0], 1.7, q[1], 0.6, LEAF, "leaves")
    for i in range(17):                              # cerco vivo detrás de la reja del salón (40 y 41)
        q = _at(ROAD_L, 252 + i * 1.35, -8.5); o0.ball(q[0], 0.95 + 0.25 * (i % 2), q[1], 0.62, "#9fc07a", "leaves")
    lot = Polygon(salon()["zona"]).buffer(0.25)
    z = _band(ROAD_L, 182, 252, -6.7, -36.0).difference(unary_union([lot, SAAVEDRA.buffer(6.4), ECHEVERRIA.buffer(6.4)]))
    z = _big(z).simplify(0.05)
    drive = _band(ROAD_L, 223.0, 227.8, -6.6, -17.5).intersection(z)
    trees = [(238.5, -10.6, "pindo"), (233.0, -10.8, "pindo"), (243.6, -7.4, "pindo"), (247.4, -7.4, "pindo"), (241.0, -13.0, "palm"), (236, -12, "round"), (203, -14, "round"), (194, -13, "tall"), (214, -13, "palm"), (218, -16, "pindo"), (210, -24, "tipa"), (225, -30, "tall"), (191, -26, "round")]
    return {"aclarar": 0.62, "vereda_min": 3.0, "zona": [[round(v, 2) for v in q] for q in z.exterior.coords[:-1]], "piezas": o0.out(),
            "suelo": soil("concrete", drive) + soil("green", z.difference(drive)),
            "arboles": [(*[round(v, 2) for v in _at(ROAD_L, s, d)], t) for s, d, t in trees], "arboles_fijos": True, "sin_arboles": [_ring(_band(ROAD_L, 184, 282, -3.0, -8.0))]}


# ---------------------------------------------------------------- orilla de enfrente: mural, edificio oscuro y terraza de madera

SKY = "#7fb0d6"
MURAL = (74.0, 108.0, 138.0)                         # metros sobre el arroyo: inicio, quiebre y fin


def _este(s0, s1, off, bag):
    """Marco de la orilla este mirado desde Yrigoyen: x = sur."""
    a, b = _at(RIVER_L, s0, off), _at(RIVER_L, s1, off)
    return Obra(a, (b[0] - a[0], b[1] - a[1]), bag), math.dist(a, b)


def _barco(o, x):
    """Barco pirata negro con las velas C, A y B."""
    k = "#1b1c1f"
    o.prof([(x, 1.15), (x + 0.9, 0.95), (x + 7.6, 0.95), (x + 8.8, 1.2), (x + 8.1, 0.45), (x + 7.6, 0.2), (x + 1.9, 0.2), (x + 1.3, 0.55)], 0.01, 0.03, k)
    for i in range(13):
        _disc(o, x + 2.0 + i * 0.42, 0.72, 0.07, 0.05, "#e8eef2", n=8)
    for mx, w, t in ((1.7, 0.85, "C"), (4.3, 1.0, "A"), (6.8, 0.8, "B")):
        o.box(x + mx - 0.04, x + mx + 0.04, 0.9, 2.62, 0.01, 0.03, k); o.prof([(x + mx - w, 1.78), (x + mx + w, 1.78), (x + mx + w * 0.8, 2.36), (x + mx - w * 0.8, 2.36)], 0.02, 0.04, k); o.text(x + mx, 2.07, 0.06, t, 0.36, "#ffffff")
        o.prof([(x + mx, 2.4), (x + mx + 0.55, 2.5), (x + mx, 2.62)], 0.02, 0.04, k)
        if t != "A":
            o.prof([(x + mx - w * 0.9, 1.15), (x + mx + w * 0.9, 1.15), (x + mx + w * 0.8, 1.7), (x + mx - w * 0.8, 1.7)], 0.02, 0.04, k); _disc(o, x + mx, 1.5, 0.13, 0.06, "#ffffff"); o.box(x + mx - 0.28, x + mx + 0.28, 1.27, 1.32, 0.04, 0.06, "#ffffff", gz=18); o.box(x + mx - 0.28, x + mx + 0.28, 1.27, 1.32, 0.04, 0.06, "#ffffff", gz=-18)
    o.box(x + 2.75, x + 5.85, 1.05, 1.74, 0.03, 0.05, k); o.text(x + 4.3, 1.56, 0.07, "VILLA ALLENDE ES", 2.8, "#ffffff"); o.text(x + 4.3, 1.24, 0.07, "PIRATA", 1.5, "#ffffff")


def orilla() -> dict:
    o0 = Obra((0, 0), (1, 0))
    bag = o0.bag
    k = "#1b1c1f"
    m0, m1, m2 = MURAL
    # muro de piedra previo
    o, L = _este(m0 - 14, m0, 9.0, bag); o.box(0, L, 0, 2.3, -0.4, 0, STONE2, "piedra", True)
    # mural, primer paño: 12, escudo liso, CLUB ATLÉTICO BELGRANO, escudo liso, NO SE COMPARA
    o, L = _este(m0, m1, 9.0, bag)
    o.box(0, L, 0, 2.75, -0.25, 0, SKY, "plain", True); o.box(0, L, 2.75, 2.83, -0.3, 0.05, "#8fa6b4")
    u = L / 34.0
    for i in range(5):
        o.luz(3 + i * 7, 1.5, 2.2, 9, "#fff0d2", 0.7, 0.0, 4)
    o.text(0.9 * u, 1.35, 0.04, "12", 0.9, k)
    for x in (2.3 * u, 24.6 * u):
        o.calco(x, 1.45, 0.03, "belgrano", 1.25)
    for x, t, w in ((5.2, "CLUB", 3.6), (11.2, "ATLETICO", 6.6), (19.4, "BELGRANO", 7.4), (30.0, "NO SE COMPARA", 7.0)):
        o.text(x * u, 1.5, 0.04, t, w * u, k)
    # segundo paño: barco, filial, pirata y la frase final; cerco verde arriba
    o, L = _este(m1, m2, 9.0, bag)
    o.box(0, L, 0, 2.75, -0.25, 0, SKY, "plain", True); o.box(0, L, 2.75, 2.83, -0.3, 0.05, "#8fa6b4"); o.box(L - 12, L, 2.83, 4.0, -0.18, -0.12, "#2f9a6c", "plain")
    for i in range(5):
        o.box(L - 12 + i * 2.95, L - 11.93 + i * 2.95, 2.8, 4.1, -0.12, -0.06, "#4a4d50", "metal")
    _barco(o, 1.6)
    for i in range(4):
        o.luz(3 + i * 7.5, 1.5, 2.2, 9, "#fff0d2", 0.8, 0.0, 4)
    for y, t, w in ((1.95, "FILIAL", 1.5), (1.45, "BETO", 0.95), (0.97, "FERNÁNDEZ", 1.9)):
        o.text(12.4, y, 0.04, t, w, k)
    o.calco(16.0, 1.375, 0.03, "pirata", 2.83, 2.75); o.text(21.2, 1.85, 0.04, "Pensando en Bos", 5.6, k); o.text(21.6, 1.05, 0.04, "Siem", 1.7, k); o.text(22.75, 1.05, 0.04, "pr", 0.75, "#c4242b"); o.text(23.35, 1.05, 0.04, "e", 0.4, k)
    for x0, h, c in ((2, 3.6, "#dcbfae"), (11, 3.3, "#d8d3c8")):                       # techos bajos que asoman detrás
        _body(o, x0, x0 + 7, h, 4, c, "brick" if x0 == 2 else "plaster", -1.6)
    o.cyl(6, 3.6, -3.5, 0.6, 1.5, "#d9d2c2", "concrete")
    # edificio oscuro de dos plantas sobre el paredón pintado
    o, L = _este(m2 + 0.6, m2 + 20, 9.4, bag)
    blue = "#38435a"
    o.box(0, L, 0, 2.7, -0.3, 0, "#cfc9bd", "plaster", True); o.box(0.6, L, 2.0, 7.4, -7.2, -1.0, blue, "corrugated", True); o.box(0.6, L, 0, 2.0, -7.2, -1.0, "#b9b4a8", "plaster"); o.box(0.5, L + 0.1, 7.4, 7.55, -7.3, -0.9, "#2a3040", "metal")
    for y in (3.0, 5.4):
        for i in range(6):
            x = 1.4 + i * (L - 1.6) / 6
            _win(o, x, x + 1.7, y, y + 0.95, "#9fb0ba", WHITE, 2, "glass", -1.0)
    cs = ("#6fae7c", "#c66fa0", "#e8e6e0", "#4a4d50", "#d9a0a8", "#7f9fc8")
    for i in range(12):                              # pintadas: manchas de color, sin copiar firmas
        x = 4.6 + i * (L - 6) / 12
        o.prof([(x + (0.75 + 0.2 * ((i + j) % 2)) * math.cos(math.tau * j / 7 + i), 1.3 + (0.55 + 0.25 * ((i + j) % 2)) * math.sin(math.tau * j / 7 + i)) for j in range(7)], 0, 0.02 + 0.004 * (i % 3), cs[i % 6])
    # casa color salmón con chapa blanca, y terraza de madera con la lona
    o, L = _este(m2 + 20.6, m2 + 29, 9.6, bag)
    sal = "#e2a08e"
    o.box(0, L, 0, 2.7, -5.5, 0, sal, "plaster", True); o.box(L - 3.2, L, 2.7, 3.5, -4.5, -0.2, sal, "plaster", True)
    o.face([(-0.3, 2.75, 0.3), (L - 3.2, 2.75, 0.3), (L - 3.2, 3.5, -5.8), (-0.3, 3.5, -5.8)], "#e6e8e8", "corrugated", 2.0); o.face([(L - 3.4, 3.5, 0.2), (L + 0.9, 3.5, 0.2), (L + 0.9, 3.9, -4.8), (L - 3.4, 3.9, -4.8)], "#e6e8e8", "corrugated", 2.0)
    o.box(1.8, 2.5, 2.7, 4.3, -2.5, -1.8, "#d9d2c6", "plaster")
    o, L = _este(m2 + 29.5, m2 + 45, 9.6, bag)
    for y in (0.45, 0.9):
        o.box(0, L, y, y + 0.12, -0.06, 0.02, WOOD, "slats")
    for i in range(9):
        o.box(i * L / 8 - 0.07, i * L / 8 + 0.07, 0, 1.15, -0.08, 0.06, WOOD, "bark")
    o.hit(0, L, 0, 1.1, -0.1, 0.06)
    for x in (0.4, 3.2, 6.0):
        for z in (-0.6, -3.2):
            o.box(x - 0.06, x + 0.06, 0, 2.5, z - 0.06, z + 0.06, WOOD, "bark")
    o.box(0.2, 6.2, 2.5, 2.6, -3.4, -0.4, "#9a7a55", "slats")
    for i, c in enumerate(("#c23b2e", "#e0b23a", "#c66fa0", "#d9822b", "#c23b2e", "#e0b23a", "#8a5ab0")):
        _bush(o, 0.8 + i * 1.6, 1.12, -0.02, 0.2, c if i % 2 else LEAF)
    for x in (8.6, 13.4):
        o.box(x - 0.05, x + 0.05, 0, 2.9, -0.5, -0.4, WOOD)
    o.box(8.7, 13.3, 1.65, 2.85, -0.47, -0.43, "#e8edf0"); o.text(10.4, 2.4, -0.4, "MULEKA", 2.4, "#2f5fa8")
    for i, c in enumerate(("#d9822b", "#2f8f5c", "#b5312c")):
        o.box(12.0, 13.1, 2.45 - i * 0.28, 2.55 - i * 0.28, -0.43, -0.41, c)
    o.box(8.7, 10.6, 1.65, 1.95, -0.43, -0.41, "#8fc0e6")
    z = _band(RIVER_L, m0 - 14, m2 + 46, 11.6, 30).difference(RIO.buffer(8.4))
    z = _big(z.buffer(-0.4).buffer(0.4)).simplify(0.05)
    trees = [(m0 - 9, 14, "tipa"), (m0 - 2, 16, "tall"), (m0 + 9, 14.5, "round"), (m0 + 20, 15, "tipa"), (m0 + 31, 14.5, "tall"), (m2 + 47, 13, "sauce"), (m2 + 33, 15.5, "round")]
    return {"aclarar": 0.62, "vereda_min": 3.0, "zona": [[round(v, 2) for v in q] for q in z.exterior.coords[:-1]], "piezas": o0.out(), "suelo": soil("green", z), "arboles": [(*[round(v, 2) for v in _at(RIVER_L, s, d)], t) for s, d, t in trees if z.contains(Point(_at(RIVER_L, s, d)))], "arboles_fijos": True}


TODAS = {"costanera_comercios": comercios, "costanera_casas": casas, "costanera_orilla": orilla}
