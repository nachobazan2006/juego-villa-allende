"""Papanato, bar de papas (Av. Río de Janeiro 179): casa con porche, escalinata, patio con guirnaldas, cerco con carteles y muro pintado.

Se nombra en rio_janeiro.json ("obras"); el cuerpo macizo de la casa es el edificio "rio_casa_amarilla" del mismo archivo.
Mirado en siete fotos del usuario; medidas estimadas. Ejes: x = derecha de quien mira la casa, z = hacia la calle, y = arriba.
"""
from __future__ import annotations

import math

import obras_estacion
import obras_hoppiness
from obras import Obra

WALL, TRIM, WHITE, RED, BLACK = "#f6ecd2", "#6b5346", "#e6e9ec", "#dd4a2c", "#3a3b3e"
YARD, FLOOR, EAVE, PEAK, SLOPE = 1.2, 2.8, 6.6, 8.8, 2.2 / 6.2      # patio, piso de la casa, alero, cumbrera
MID, DOOR = 6.2, 7.4


def _roof_y(x):
    return PEAK - abs(x - MID) * SLOPE


def _table(o, x, z, y, guests, sit=()):
    """Mesa negra con dos sillas de madera; 'sit' = lados con alguien sentado."""
    o.box(x - 0.42, x + 0.42, y + 0.71, y + 0.76, z - 0.42, z + 0.42, BLACK)
    for a in (-0.34, 0.34):
        o.box(x + a - 0.025, x + a + 0.025, y, y + 0.71, z - 0.3, z + 0.3, BLACK, "metal")
    o.box(x - 0.08, x + 0.08, y + 0.76, y + 0.98, z - 0.02, z + 0.02, "#d98a52")
    for s in (-1, 1):
        c = x + s * 0.92
        o.box(c - 0.2, c + 0.2, y + 0.43, y + 0.47, z - 0.2, z + 0.2, "#7b4a30", "slats")
        o.box(c + s * 0.19 - 0.015, c + s * 0.19 + 0.015, y + 0.62, y + 0.92, z - 0.2, z + 0.2, "#7b4a30", "slats")
        for b in (-0.18, 0.18):
            o.box(c + s * 0.19 - 0.015, c + s * 0.19 + 0.015, y, y + 0.92, z + b - 0.015, z + b + 0.015, BLACK, "metal")
            o.box(c - s * 0.17 - 0.015, c - s * 0.17 + 0.015, y, y + 0.43, z + b - 0.015, z + b + 0.015, BLACK, "metal")
        if s in sit:
            foot, look = o.w(x + s * 0.62, z), [-s * v for v in o.r]
            guests.append([*foot, round(look[0], 3), round(look[1], 3), y, 0.47, *o.w(7.2, 9.6)])
    o.hit(x - 1.15, x + 1.15, y, y + 0.8, z - 0.42, z + 0.42)


def _banana(o, x, z, y, h):
    """Planta de hojas anchas: cada hoja sube y se dobla."""
    for i in range(7):
        a = i * 2.4 + x
        c, s, r, k = math.cos(a), math.sin(a), h * 0.5, h * (0.75 + 0.25 * (i % 3) / 2)
        p, w = lambda q, up, side: [x + c * q - s * side, y + up, z + s * q + c * side], 0.14 * h
        o.face([p(0, 0, 0), p(r * 0.4, k * 0.75, -w), p(r * 0.4, k * 0.75, w)], "#77965c", "plain")
        o.face([p(r * 0.4, k * 0.75, -w), p(r, k * 0.92, -w * 0.6), p(r * 1.45, k * 0.7, 0), p(r, k * 0.92, w * 0.6), p(r * 0.4, k * 0.75, w)], "#8fb06c", "plain")


def _string(o, p, q, sag, n):
    """Cable con lamparitas entre dos puntos [x, y, z]."""
    k = o.side((p[0], p[2]), (q[0], q[2]))
    ln = math.dist((p[0], p[2]), (q[0], q[2]))
    y = lambda t: p[1] + (q[1] - p[1]) * t - sag * 4 * t * (1 - t)
    m = 8
    for i in range(m):
        a, b = i / m, (i + 1) / m
        dx, dy = ln / m, y(b) - y(a)
        c, half, mid = (a + b) / 2 * ln, math.hypot(dx, dy) / 2 + 0.01, (y(a) + y(b)) / 2
        k.box(c - half, c + half, mid - 0.012, mid + 0.012, -0.012, 0.012, BLACK, gz=round(math.degrees(math.atan2(dy, dx)), 2))
    for i in range(n):
        t = (i + 0.5) / n
        k.cyl(t * ln, round(y(t) - 0.09, 3), 0, 0.025, 0.09, BLACK)
        k.ball(t * ln, round(y(t) - 0.15, 3), 0, 0.075, "#fff0c8", "luz")
        k.luz(t * ln, y(t) - 0.15, 0, 4.5, "#ffd9a0", 0.12, 0.38, 5)


def _pillar(o, x, z, h, w=0.6):
    o.box(x - w / 2, x + w / 2, 0, h, z - w / 2, z + w / 2, WALL, "plaster", True)
    o.box(x - w / 2 - 0.06, x + w / 2 + 0.06, h, h + 0.12, z - w / 2 - 0.06, z + w / 2 + 0.06, WALL, "plaster")


def _disc(o, x, z, y):
    """Cartel redondo rojo que cuelga hacia la calle desde un pilar, con el logo de los dos lados."""
    c, s = math.cos(math.radians(24)), math.sin(math.radians(24))
    k = o.side((x, z), (x + s, z + c))                 # sale hacia la calle, apenas girado
    k.cyl(0, y, 0, 0.06, 0.62, RED, "metal")
    for h in (0.16, 0.48):
        k.box(0, 0.5, y + h - 0.04, y + h + 0.04, -0.04, 0.04, RED, "metal")
    ring = [(0.86 + 0.44 * math.cos(math.tau * i / 24), y + 0.34 + 0.44 * math.sin(math.tau * i / 24)) for i in range(24)]
    k.prof(ring, -0.07, 0.07, RED)
    for z1, back in ((0.085, False), (-0.085, True)):
        k.calco(0.86, y + 0.34, z1, "papanato_disco", 0.88, luz=0.7, back=back)


def _house(o):
    # frente con techo a dos aguas: a los lados de la puerta en arco y del balcón
    arch = [(DOOR + 0.75 * math.cos(math.pi * i / 12), 4.75 + 0.75 * math.sin(math.pi * i / 12)) for i in range(13)]      # de derecha a izquierda
    o.box(0, 12.4, 0, FLOOR, -0.3, 0, WALL, "plaster", True)
    o.prof([(0, FLOOR), (DOOR - 0.75, FLOOR)] + arch[:5:-1] + [(DOOR, _roof_y(DOOR)), (MID, PEAK), (0, EAVE)], -0.3, 0, WALL, "plaster")
    o.prof([(DOOR, 5.5)] + arch[6::-1] + [(DOOR + 0.75, FLOOR), (8.9, FLOOR), (8.9, 5.5), (11.7, 5.5), (11.7, FLOOR), (12.4, FLOOR), (12.4, EAVE), (DOOR, _roof_y(DOOR))], -0.3, 0, WALL, "plaster")
    for a, b in ((0, DOOR - 0.75), (DOOR + 0.75, 8.9), (11.7, 12.4)):
        o.hit(a, b, FLOOR, 6.6, -0.3, 0)
    out = [(DOOR + 0.87 * math.cos(math.pi * i / 12), 4.75 + 0.87 * math.sin(math.pi * i / 12)) for i in range(13)]
    for i in range(12):
        o.prof([arch[i], out[i], out[i + 1], arch[i + 1]], -0.31, 0.04, TRIM)
    for s in (-1, 1):
        o.box(DOOR + s * 0.81 - 0.06, DOOR + s * 0.81 + 0.06, FLOOR, 4.75, -0.31, 0.04, TRIM)
    # porche: piso, cielo raso, fondo con puerta y mural de costado
    o.box(6.4, 12.4, 0, FLOOR, -3.3, -0.3, "#c9b9a0", "mosaico_terracota", True)
    o.box(6.4, 12.4, 5.75, 5.85, -3.3, -0.3, "#efe6cc")
    o.box(7.0, 8.2, FLOOR, 5.1, -3.3, -3.22, TRIM, "door"); o.box(6.9, 8.3, 5.1, 5.2, -3.3, -3.18, TRIM)
    o.box(9.3, 11.3, 3.7, 5.2, -3.3, -3.24, "#d9b27a", "glass"); o.box(9.2, 11.4, 3.58, 3.7, -3.3, -3.18, TRIM); o.box(9.2, 11.4, 5.2, 5.3, -3.3, -3.18, TRIM); o.box(10.25, 10.35, 3.7, 5.2, -3.3, -3.2, TRIM)
    o.box(8.35, 9.1, FLOOR, 5.7, -3.3, -3.26, "#e2662f")
    m = o.side((6.4, -0.3), (6.4, -3.3)); m.box(0, 3, FLOOR, 5.75, 0, 0.06, "#efe1bd"); m.calco(1.5, 4.2, 0.08, "papanato_mural", 2.0, 2.75, 0.5)
    # balcón del frente y del costado: baranda con balaustres
    side = o.side((12.4, 0), (12.4, -3.3))
    side.box(0, 0.6, FLOOR, 5.5, -0.7, 0, WALL, "plaster", True); side.box(0, 3.3, 5.5, EAVE, -0.3, 0, WALL, "plaster"); side.box(2.8, 3.3, FLOOR, 5.5, -0.3, 0, WALL, "plaster", True); side.box(0, 3.3, 0, FLOOR, -0.3, 0, WALL, "plaster")
    for k, a, b in ((o, 8.9, 11.7), (side, 0.6, 2.8)):
        k.box(a, b, FLOOR - 0.02, FLOOR + 0.12, -0.3, 0.06, TRIM); k.box(a, b, FLOOR + 0.8, FLOOR + 0.93, -0.3, 0.06, TRIM); k.box(a, b, FLOOR + 1.12, FLOOR + 1.22, -0.26, 0.03, TRIM)
        n = round((b - a) / 0.23)
        for i in range(n):
            x = a + (b - a) * (i + 0.5) / n
            k.cyl(x, FLOOR + 0.12, -0.13, 0.05, 0.68, TRIM); k.ball(x, FLOOR + 0.36, -0.13, 0.085, TRIM)
        k.box(a - 0.1, a, FLOOR, 5.5, -0.31, 0.03, TRIM); k.box(b, b + 0.1, FLOOR, 5.5, -0.31, 0.03, TRIM); k.box(a - 0.1, b + 0.1, 5.5, 5.62, -0.31, 0.03, TRIM)
        k.hit(a, b, FLOOR, FLOOR + 1.25, -0.3, 0)
    for x in (9.6, 11.0):                              # lámparas del porche
        o.box(x - 0.01, x + 0.01, 5.0, 5.75, -1.61, -1.59, BLACK); o.ball(x, 4.95, -1.6, 0.1, "#fff0c8", "luz")
    o.luz(9.4, 4.9, -1.6, 7, "#ffcf8c", 0.4, 0.5, 6.4)
    # carteles, número y aplique
    o.calco(6.35, 6.42, 0.07, "papanato_letras", 4.5, luz=0.45)
    o.calco(8.5, 4.55, 0.02, "papanato_179", 0.2, luz=0.3)
    o.luz(6.4, 6.0, 1.2, 9, "#fff0d0", 0.4, 0.0, 9)
    # ventana izquierda con postigos de madera
    o.box(1.7, 3.1, 3.8, 5.3, 0, 0.04, "#7b7a68", "glass"); o.box(1.6, 3.2, 3.68, 3.8, 0, 0.12, WALL, "plaster"); o.box(2.37, 2.43, 3.8, 5.3, 0, 0.06, TRIM)
    for a in (0.95, 3.15):
        o.box(a, a + 0.7, 3.8, 5.3, 0.02, 0.08, "#a9713f", "slats")
    # techo a dos aguas y ala derecha
    tile = "#c98d74"
    for s in (-1, 1):
        x = MID + s * 6.6
        o.face([[MID, PEAK + 0.08, 0.6], [x, _roof_y(x) + 0.08, 0.6], [x, _roof_y(x) + 0.08, -11], [MID, PEAK + 0.08, -11]], tile, "roof_tiles")
        o.face([[MID, PEAK, 0.58], [x, _roof_y(x), 0.58], [x, _roof_y(x), 0], [MID, PEAK, 0]], "#d9cfae")
        # guarda blanca calada en el borde
        n = 24
        for i in range(n):
            a, b = MID + s * 6.6 * i / n, MID + s * 6.6 * (i + 1) / n
            c = (a + b) / 2
            o.prof([(a, _roof_y(a) + 0.12), (b, _roof_y(b) + 0.12), (b, _roof_y(b) - 0.17), (c, _roof_y(c) - 0.36), (a, _roof_y(a) - 0.17)], 0.6, 0.65, WHITE)
        for d in (1.7, 3.6, 5.5):
            c = MID + s * d
            o.box(c - 0.09, c + 0.09, _roof_y(c) - 0.28, _roof_y(c) - 0.06, 0, 0.56, TRIM)
    o.face([[0, EAVE, -10.5], [12.4, EAVE, -10.5], [MID, PEAK, -10.5]], WALL, "plaster")
    top, half = 7.86, 3.6
    o.face([[12.4, 6.5, -3.0], [15.6, 6.5, -3.0], [15.6, top, -6.9], [MID + (PEAK - top) / SLOPE, top, -6.9]], tile, "roof_tiles")
    o.face([[12.4, 6.5, -10.8], [15.6, 6.5, -10.8], [15.6, top, -6.9], [MID + (PEAK - top) / SLOPE, top, -6.9]], tile, "roof_tiles")
    w = o.side((15.21, -3.3), (15.21, -10.5))
    w.face([[0, EAVE, 0], [7.2, EAVE, 0], [half, top - 0.05, 0]], WALL, "plaster")
    for s in (-1, 1):
        for i in range(12):
            a, b = half + s * 3.9 * i / 12, half + s * 3.9 * (i + 1) / 12
            y = lambda q: top - abs(q - half) * (top - 6.5) / 3.9
            w.prof([(a, y(a) + 0.05), (b, y(b) + 0.05), (b, y(b) - 0.15), ((a + b) / 2, y((a + b) / 2) - 0.3), (a, y(a) - 0.15)], 0.36, 0.41, WHITE)
    for a, y0, y1 in ((1.2, 3.8, 5.2), (4.6, 3.8, 5.2), (1.4, 0.9, 1.9), (4.6, 0.9, 1.9)):
        w.box(a, a + 1.2, y0, y1, 0, 0.05, "#6f7b80", "glass"); w.box(a - 0.1, a + 1.3, y0 - 0.12, y0, 0, 0.1, WALL, "plaster"); w.box(a + 0.57, a + 0.63, y0, y1, 0, 0.07, TRIM)
    for i in range(6):                                 # rosetón de yeso
        t = math.tau * i / 6
        o.prof([(13.8 + 0.26 * math.cos(t) + 0.17 * math.cos(math.tau * j / 10), 5.3 + 0.26 * math.sin(t) + 0.17 * math.sin(math.tau * j / 10)) for j in range(10)], -3.3, -3.24, "#e0cd9c", "plaster")
    for a in (9.4, 11.0, 13.3):                        # ventanitas del sótano
        z = -3.3 if a > 12.4 else 0
        o.box(a, a + 0.8, YARD + 0.25, YARD + 1.15, z, z + 0.04, "#3a3a3a", "glass")
    # cochera del fondo
    o.box(12.4, 20.2, 0, 3.0, -14.5, -10.5, WALL, "plaster", True); o.box(12.2, 20.4, 3.0, 3.15, -14.7, -10.1, tile, "roof_tiles")
    o.box(16.2, 19.4, 0, 2.4, -10.5, -10.44, "#4a4540", "slats")


def _yard(o):
    green, gravel, stone = "#9aae72", "#e4d8bf", "#d6c8a8"
    # terraza alta de granza, taludes y bajada al paso de autos
    o.box(-3, 15.4, 0, YARD, 0, 9.4, gravel, "tierra_clara", True); o.box(12.4, 15.4, 0, YARD, -3.3, 0, green, "grass", True)
    o.box(8.9, 16.2, 0, 0.75, 9.4, 15.6, gravel, "tierra_clara", True)
    o.face([[8.9, 0.76, 11.2], [16.2, 0.76, 11.2], [16.2, YARD + 0.02, 9.2], [8.9, YARD + 0.02, 9.2]], green, "grass")
    o.face([[15.4, YARD + 0.01, -3.3], [15.4, YARD + 0.01, 9.4], [16.9, 0.02, 9.4], [16.9, 0.02, -3.3]], green, "grass")
    o.box(4.7, 5.4, 0, 0.75, 9.4, 14.6, green, "grass", True)
    # ingreso: escalones, descanso y piedras hasta la terraza
    for i in range(4):
        o.box(5.4, 8.9, 0, 0.75 * (i + 1) / 4, 11.9, 15.5 - i * 0.36, stone, "concrete")
        o.box(5.4, 8.9, 0.75 * (i + 1) / 4 - 0.05, 0.75 * (i + 1) / 4 + 0.005, 15.42 - i * 0.36, 15.51 - i * 0.36, "#5a4a3e")
    o.ramp(5.4, 8.9, 15.5, 14.2, 0, 0.75); o.hit(5.4, 8.9, 0, 0.75, 9.4, 14.2)
    o.box(5.4, 8.9, 0, 0.75, 9.4, 11.9, gravel, "tierra_clara")
    for i in range(4):
        x = 7.1 - 0.1 * i
        o.box(x - 1.3, x + 1.3, 0.75, 0.75 + 0.45 * (i + 1) / 4, 9.4, 11.4 - i * 0.5, stone, "concrete")
    o.ramp(5.6, 8.6, 11.4, 9.4, 0.75, YARD)
    for i in range(9):                                 # sendero de lajas hasta la escalinata
        o.box(6.3, 8.4, YARD, YARD + 0.03, 9.1 - i * 0.62, 9.5 - i * 0.62, stone, "concrete")
    # escalinata oscura con dados a los lados, macetas y pasamanos
    n, z0, z1 = 9, 3.5, 0.0
    for i in range(n):
        a = z0 + (z1 - z0) * i / n
        o.box(6.2, 8.6, YARD, YARD + (FLOOR - YARD) * (i + 1) / n, z1, a, "#5b5450", "concrete")
    o.ramp(6.2, 8.6, z0, z1, YARD, FLOOR)
    for s, x in ((-1, 5.95), (1, 8.85)):
        for i in range(4):
            a, y = z0 - i * 0.9, YARD + 0.55 + (FLOOR - YARD) * i / 4
            o.box(x - 0.25, x + 0.25, YARD, y, max(0, a - 0.9), a, WALL, "plaster", True)
            if i in (0, 2):
                o.cyl(x, y, a - 0.45, 0.17, 0.3, "#d2562f")
                _banana(o, x, a - 0.45, y + 0.28, 0.75)
        k = o.side((x - s * 0.3, z0), (x - s * 0.3, z1))
        ang = math.degrees(math.atan2(FLOOR - YARD, z0 - z1)); ln = math.hypot(FLOOR - YARD, z0 - z1)
        k.box(1.75 - ln / 2, 1.75 + ln / 2, (YARD + FLOOR) / 2 + 0.93, (YARD + FLOOR) / 2 + 0.98, -0.025, 0.025, BLACK, "metal", gz=round(ang, 2))
        for t in (0.06, 0.5, 0.94):
            y = YARD + (FLOOR - YARD) * t
            k.box(3.5 * t - 0.02, 3.5 * t + 0.02, y, y + 0.95, -0.02, 0.02, BLACK, "metal")
    # cerco del frente: murito, malla negra y pilares con carteles
    o.box(9.2, 16.4, 0, 1.15, 15.55, 15.85, WALL, "plaster", True)
    o.box(9.2, 16.4, 1.15, 1.22, 15.5, 15.9, WALL, "plaster")
    o.box(9.5, 16.1, 1.3, 1.95, 15.68, 15.7, "#3a3b3d", "slats"); o.rail(9.5, 16.1, 1.2, 15.69, BLACK, 0.85, 1.65)
    o.box(4.5, 4.8, 0, 1.15, 14.6, 15.7, WALL, "plaster", True)
    for x, h in ((5.1, 1.75), (9.2, 1.75), (16.4, 1.95), (20.75, 2.0)):
        _pillar(o, x, 15.6, h); _disc(o, x, 15.6, h + 0.12)
    o.box(16.2, 16.6, 1.35, 1.65, 15.9, 16.0, BLACK); o.box(16.2, 16.6, 0.15, 0.85, 15.9, 15.93, "#4a4a48")
    # portón abierto contra el costado
    g = o.side((16.75, 15.3), (16.75, 11.9))
    g.box(0, 3.4, 0.2, 1.75, -0.04, 0, "#4b4038", "slats"); g.hit(0, 3.4, 0, 1.75, -0.08, 0.04)
    for a, b in ((0, 0.1), (3.3, 3.4)):
        g.box(a, b, 0.15, 1.8, -0.06, 0.05, BLACK, "metal")
    for y in (0.2, 1.72):
        g.box(0, 3.4, y - 0.04, y + 0.04, -0.06, 0.05, BLACK, "metal")
    # muro pintado del costado
    o.box(20.4, 20.6, 0, 2.7, 1.5, 15.2, WALL, "plaster", True)
    k = o.side((20.39, 1.6), (20.39, 15.2)); k.calco(6.8, 1.35, 0.03, "papanato_muro", 13.4, 2.5, 0.25)
    # barra techada negra a la izquierda del ingreso, con lonas claras
    for x in (-2.2, 1.2, 4.5):
        for z in (9.6, 15.1):
            o.box(x - 0.07, x + 0.07, 0, 3.0, z - 0.07, z + 0.07, BLACK, "plain", True)
    o.box(-2.5, 4.9, 3.0, 3.18, 9.2, 15.6, BLACK, "corrugated"); o.box(-2.2, 4.5, 0, 0.75, 9.4, 15.1, "#4a3f37", "slats", True)
    o.box(-2.2, 4.5, 0.75, 1.65, 15.02, 15.1, "#3a332e", "slats", True)
    for a, b in ((-2.0, 1.05), (1.35, 4.35)):
        o.box(a, b, 2.1, 2.95, 15.05, 15.07, "#d9d3c4")
    e = o.side((4.5, 15.1), (4.5, 9.6)); e.box(0.2, 5.3, 2.1, 2.95, -0.02, 0, "#d9d3c4")
    for x in (-0.6, 2.9):
        o.ball(x, 2.75, 12.3, 0.1, "#fff0c8", "luz")
    o.luz(1.2, 2.7, 12.3, 7, "#ffcf8c", 0.7, 0.4, 3.4)
    # farol antiguo
    o.cyl(9.6, YARD, 6.2, 0.13, 0.5, BLACK); o.cyl(9.6, YARD, 6.2, 0.05, 2.5, BLACK, "metal"); o.hit(9.45, 9.75, YARD, 3.6, 6.05, 6.35)
    o.cyl(9.6, YARD + 2.5, 6.2, 0.16, 0.42, "#fff4dc", "luz"); o.cyl(9.6, YARD + 2.92, 6.2, 0.23, 0.08, BLACK); o.cyl(9.6, YARD + 3.0, 6.2, 0.1, 0.12, BLACK)
    o.luz(9.6, YARD + 2.7, 6.2, 11, "#ffdca6", 0.85, 1.0, 5)
    guests = []
    for x, z, sit in ((12.4, 4.4, (-1, 1)), (12.0, 7.4, (-1,)), (3.6, 4.6, (-1, 1)), (0.6, 4.2, ()), (3.0, 7.6, (1,)), (14.3, 6.0, ())):
        _table(o, x, z, YARD, guests, sit)
    for x in (10.6, 12.8, 15.0):                       # mesas altas contra el cerco
        o.box(x - 0.75, x + 0.75, 1.78, 1.83, 14.7, 15.2, BLACK); o.hit(x - 0.75, x + 0.75, 0.75, 1.8, 14.1, 15.2)
        for a in (-0.7, 0.7):
            o.box(x + a - 0.025, x + a + 0.025, 0.75, 1.78, 14.72, 15.18, BLACK, "metal")
        for a in (-0.4, 0.4):
            o.cyl(x + a, 0.75, 14.3, 0.03, 0.68, BLACK, "metal"); o.cyl(x + a, 1.43, 14.3, 0.18, 0.06, "#a0623a")
    o.box(9.0, 9.6, YARD, YARD + 1.0, 4.3, 4.36, RED); o.box(9.06, 9.54, YARD + 0.08, YARD + 0.94, 4.36, 4.38, "#ecdfbf")      # pizarra del ingreso, sin texto
    for x, z, y, h in ((5.0, 12.2, 0.75, 1.7), (5.05, 10.4, 0.75, 1.3), (9.6, 10.3, 0.95, 1.4), (4.9, 8.9, YARD, 1.5), (14.9, 8.6, YARD, 1.5), (13.2, -1.6, YARD, 1.6), (14.6, 1.2, YARD, 1.4)):
        _banana(o, x, z, y, h)
    # guirnaldas de lamparitas: casa, cedro y pilares
    tree = (14.7, 5.6, 12.9)
    for p, q, sag, n in (((MID, 7.9, 0.75), tree, 0.9, 12), ((0.4, 6.3, 0.75), (5.1, 3.1, 9.4), 0.5, 8), ((12.6, 6.2, 0.6), tree, 0.8, 9), ((12.6, 6.2, 0.6), (16.6, 3.6, 9.2), 0.5, 7), ((5.1, 3.1, 9.4), tree, 0.5, 8)):
        _string(o, p, q, sag, n)
    o.cyl(16.6, 0, 9.2, 0.05, 3.6, BLACK, "metal")
    return guests


def papanato(origin, right) -> dict:
    o = Obra(origin, right)
    _house(o)
    guests = _yard(o)
    return {"piezas": o.out(), "asientos": guests}


TODAS = {"papanato": papanato, "hoppiness": obras_hoppiness.hoppiness, "estacion": obras_estacion.estacion, "betos": obras_estacion.betos}
