"""Correcciones de la vereda sur entre Sargento Cabral y Maipú y de la galería de enfrente (decisión 74), con 16 capturas del usuario.

Bar Oviedo, galería de ladrillo con su patio, Municipalidad, Paseo La Villa y cuatro locales inventados. Mismas claves que obras_centro.py:
en la vereda sur x corre de Yrigoyen hacia Balbín, así que x = 0 cae en la esquina de la derecha en s.
"""
from __future__ import annotations

import math

from obras import DARK, STEEL, WHITE
from obras_centro import N, PIEDRA, S, Centro, mesa, pizarra, sombrilla, vid
from obras_goycochea import maceta
from obras_yrigoyen import B, C, P, awning, bars, glass, hip

LAD, TEJA = "#a5604a", "#e5946f"


def ventana(k, x0, x1, y0, y1, z, n=2, marco=WHITE, reja=None, vidrio="#7f8f9a"):
    """Ventana sobre una cara en z, con reja opcional."""
    k.box(x0 - 0.06, x1 + 0.06, y0 - 0.06, y1 + 0.06, z, z + 0.04, marco); k.box(x0, x1, y0, y1, z + 0.03, z + 0.06, vidrio, "glass")
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        k.box(x - 0.03, x + 0.03, y0, y1, z + 0.04, z + 0.09, marco)
    if reja:
        bars(k, x0, x1, y0, y1, z + 0.12, reja, 0.17)


def arco(k, x, r, y0, y1, z, col, tex="plain", alza=0.62):
    """Vano con arco rebajado: y1 = arranque del arco."""
    k.prof([(x - r, y0), (x + r, y0), (x + r, y1)] + [(x + r * math.cos(math.pi * j / 8), y1 + alza * r * math.sin(math.pi * j / 8)) for j in range(1, 8)] + [(x - r, y1)], z, z + 0.05, col, tex)


def dos_aguas(k, x0, x1, z0, z1, y0, y1, col, tex="roof_tiles", pared=None):
    """Techo con la cumbrera hacia el fondo; el frontis mira a la calle."""
    m = (x0 + x1) / 2
    k.face([[x0, y0, z0], [x0, y0, z1], [m, y1, z1], [m, y1, z0]], col, tex); k.face([[x1, y0, z1], [x1, y0, z0], [m, y1, z0], [m, y1, z1]], col, tex)
    k.prof([(x0 + 0.15, y0 - 0.05), (x1 - 0.15, y0 - 0.05), (m, y1 - 0.12)], z0 + 0.1, z1 - 0.25, pared or col)


def faldon(k, x0, x1, y0, y1, z0, z1, col=TEJA):
    """Alero de tejas que baja hacia la calle: (z1, y0) abajo y (z0, y1) contra la pared."""
    k.face([[x0, y0, z1], [x1, y0, z1], [x1, y1, z0], [x0, y1, z0]], col, "roof_tiles"); k.box(x0, x1, y0 - 0.06, y0, z0, z1, "#d9cfc0", "plaster")


def oviedo(q: Centro) -> None:
    """Life Music y Bar Oviedo: dos plantas con mirador en la esquina y aleros blancos corridos. x = 0 es Sargento Cabral."""
    bl, rj, am, w, d = "#ecebe7", "#c9382c", "#e8b23a", 15.0, 11.0
    det = [P(2.9, w - 0.2, 0.05, 2.8, "#2b2623")] + glass(6.2, 14.4, 0.4, 2.7, 5, DARK)
    k = q.lote("oviedo", 478.2, 493.2, S + 0.2, d, 6.5, bl, det); q.lote("medianera4", 476.4, 478.2, S + 1.2, 8, 3.0, "#d9d6cd")
    f = k.side((0, -d), (0, 0))
    for g, ln, a, b in ((k, w, 2.7, w - 0.5), (f, d, 0.5, d - 2.7)):
        g.box(-0.05, ln + 0.05, 3.05, 3.95, 0, 0.7, "#f1f0ec", "plaster"); g.box(-0.05, ln + 0.05, 5.75, 6.75, 0, 0.45, "#f1f0ec", "plaster"); g.box(a, b, 4.05, 4.3, 0, 0.12, "#d9d6cd", "plaster")
        n = max(2, round((b - a) / 1.5))
        for i in range(n):
            x = a + (b - a) * i / n
            ventana(g, x + 0.12, x + (b - a) / n - 0.12, 4.4, 5.6, 0.02, 2, WHITE)
    # local de la esquina: persianas amarillas con marcos rojos
    f.box(4.4, d, 0, 0.28, 0, 0.1, WHITE, "plaster")
    for i in range(3):
        x = 4.5 + i * 2.13
        f.box(x, x + 2.1, 0.28, 2.95, 0, 0.09, rj, "plaster"); f.box(x + 0.12, x + 1.98, 0.42, 2.12, 0.08, 0.12, am, "slats"); f.box(x + 0.12, x + 1.98, 1.1, 1.28, 0.11, 0.14, "#f4dc7a"); f.box(x + 0.12, x + 1.98, 2.2, 2.85, 0.08, 0.12, "#d9d6cb")
    f.calco(8.8, 2.55, 0.15, "cen_life", 2.0); f.box(1.2, 2.1, 0.05, 2.2, 0, 0.05, "#7a5138", "door")
    k.box(0, 0.35, 0, 3.0, 0, 0.12, am, "plaster"); k.box(0.35, 2.8, 0, 3.0, 0, 0.08, rj, "plaster"); k.box(0.5, 2.7, 2.2, 2.92, 0.07, 0.13, "#d9d6cb"); k.calco(1.6, 2.56, 0.15, "cen_life", 2.1); k.box(0.7, 1.75, 0.05, 2.1, 0.07, 0.12, am, "door"); k.box(1.95, 2.65, 0.3, 2.1, 0.07, 0.12, "#2b2623")
    # mirador
    k.box(-0.35, 2.4, 3.95, 7.7, -2.4, 0.35, bl, "plaster"); k.box(-0.95, 3.0, 7.7, 8.15, -3.0, 0.95, "#f1f0ec", "plaster"); k.box(-0.6, 2.65, 8.15, 8.4, -2.65, 0.6, "#d9d6cd", "concrete")
    ventana(k, 0.1, 1.95, 5.3, 7.2, 0.36, 2, "#5a6068"); g = k.side((-0.36, -2.4), (-0.36, 0.35)); ventana(g, 0.45, 2.3, 5.3, 7.2, 0.01, 2, "#5a6068")
    k.calco(1.15, 4.35, 0.76, "cen_sevende", 2.3); k.box(0, 2.3, 3.6, 5.1, 0.7, 0.74, "#eef0f2"); f.box(d - 2.3, d, 3.6, 5.1, 0.7, 0.74, "#eef0f2"); f.calco(d - 1.15, 4.35, 0.76, "cen_sevende", 2.3)
    # toldo de chapa del bar con su cartel
    k.face([[2.9, 2.6, 4.0], [w, 2.6, 4.0], [w, 3.05, 0], [2.9, 3.05, 0]], "#b9b4a4", "corrugated"); k.face([[w, 2.55, 4.0], [2.9, 2.55, 4.0], [2.9, 3.0, 0], [w, 3.0, 0]], "#8f8a7c", "corrugated")
    k.box(3.0, 6.5, 2.65, 3.9, 3.95, 4.07, "#5d4f3a"); k.calco(4.75, 3.28, 4.09, "cen_oviedo", 3.4, luz=0.5); g = k.side((2.88, 0.75), (2.88, 4.05)); g.box(0, 3.3, 2.65, 3.9, 0, 0.08, "#5d4f3a"); g.calco(1.65, 3.28, 0.1, "cen_oviedo", 3.2, luz=0.5)
    for x in (3.0, 6.0, 9.0, 12.0, 14.9):
        k.box(x - 0.05, x + 0.05, 0, 2.6, 3.85, 3.95, "#e4e2dc", "metal", True)
    for x in (4.6, 7.5, 10.5, 13.3):
        mesa(k, x, 1.9, 0, "#c9702c", "#a5522a", "x")
    k.luz(9, 2.4, 2, 9, "#ffd9a0", 0.9, 0.0, 3.4)


def galeria(q: Centro) -> None:
    """Galería de la esquina de Sargento Cabral: pabellón de ladrillo con pérgola verde, pasaje peatonal, patio con palmera y locales de dos plantas."""
    vd, os, w, d = "#2f5f4c", "#3d463f", 12.4, 6.6
    k = q.lote("galeria", 505.8, 518.2, N, d, 3.5, "#6e5a4c", [B(0, w, 0, 0.7, 0, 0.12, LAD, "brick"), B(0, w, 2.55, 3.35, 0, 0.15, "#3f3a34"), B(0, w, 3.3, 3.5, 0, 0.3, LAD, "brick"), C(3.0, 2.98, "cen_angry", 2.3, 0.18), C(9.6, 2.98, "cen_dega", 2.9, 0.18)] + vid(w, "VDVPV", 2.5, 0.7, vd) + [awning(a, a + 4.0, 2.55, "#8fb8d8", "#7fa9cc", 0.9) for a in (0.1, 4.2, 8.3)])
    for g, ln, name in ((k.side((0, -d), (0, 0)), d, "cen_angry"), (k.side((w, 0), (w, -d)), d, None), (k.side((w, -d), (0, -d)), w, None)):
        g.box(0, ln, 0, 0.7, 0, 0.12, LAD, "brick"); g.box(0, ln, 2.55, 3.35, 0, 0.15, "#3f3a34"); g.box(0, ln, 3.3, 3.5, 0, 0.3, LAD, "brick")
        n = round(ln / 2.1)
        for i in range(n):
            ventana(g, 0.25 + i * (ln - 0.3) / n, 0.05 + (i + 1) * (ln - 0.3) / n, 0.75, 2.45, 0.01, 1, vd)
        if name:
            g.calco(ln / 2, 2.98, 0.17, name, 2.3)
    for x in (0.2, 3.2, 6.2, 9.2, 12.2):                 # pérgola de caños verdes
        for z in (-0.2, -3.3, -6.4):
            k.box(x - 0.05, x + 0.05, 3.5, 5.9, z - 0.05, z + 0.05, vd, "metal")
        k.box(x - 0.04, x + 0.04, 5.85, 5.95, -6.4, -0.2, vd, "metal")
    for z in (-0.2, -3.3, -6.4):
        for y in (4.1, 4.6, 5.9):
            k.box(0.2, 12.2, y - 0.03, y + 0.03, z - 0.03, z + 0.03, vd, "metal")
    for i in range(6):                                   # cúpula de la punta
        a0, a1 = math.pi * i / 6, math.pi * (i + 1) / 6
        p, r = (1.9 - 1.7 * math.cos(a0), 6.7 + 1.0 * math.sin(a0)), (1.9 - 1.7 * math.cos(a1), 6.7 + 1.0 * math.sin(a1))
        for u, v in ((p, r), (r, p)):
            k.face([[u[0], u[1], -0.2], [v[0], v[1], -0.2], [v[0], v[1], -3.3], [u[0], u[1], -3.3]], "#a9c4c8", "metal")
    for x in (0.2, 3.6):
        for z in (-0.2, -3.3):
            k.box(x - 0.05, x + 0.05, 5.9, 6.75, z - 0.05, z + 0.05, vd, "metal")
    pizarra(k, 5.2, 1.3, "cen_piz")
    # cuerpo del fondo: locales abajo, módulos con techito a dos aguas arriba
    w = 21.4
    k = q.lote("galeria_fondo", 506.2, 527.6, N - 14, 5.3, 5.3, os, [B(0, w, 0, 0.7, 0, 0.1, LAD, "brick")] + vid(w, "VPVVPVVPVVP", 2.45, 0.7, vd))
    for i in range(6):
        a = 0.1 + i * 3.55
        sale = 0.9 if i % 2 == 0 else 0.0
        k.box(a, a + 3.45, 3.3, 5.35, -1.0, sale, os, "slats"); ventana(k, a + 0.35, a + 3.1, 3.95, 5.05, sale, 3, WHITE); dos_aguas(k, a - 0.1, a + 3.6, -5.8, sale + 0.35, 5.3, 6.9, "#66736d", "corrugated", os)
        k.box(a + 0.3, a + 3.1, 2.62, 3.08, 0.1, 0.2, ("#b8322c", "#e9e6de", "#d9d6c4", "#4f8a5a", "#e9e6de", "#8c2f5e")[i]); k.box(a, a + 3.45, 3.1, 3.3, -0.1, 1.2, vd)
    k.face([[0, 2.45, 1.5], [w, 2.45, 1.5], [w, 2.75, 0.1], [0, 2.75, 0.1]], "#4f7fae", "corrugated")
    for x in (0.1, 3.6, 7.2, 10.7, 14.3, 17.8, 21.3):
        k.box(x - 0.06, x + 0.06, 0, 3.2, 1.05, 1.17, vd, "metal", True)
    k.luz(6, 2.8, 2.5, 10, "#ffe2b4", 0.8, 0.0, 3.6); k.luz(16, 2.8, 2.0, 8, "#ffe2b4", 0.7, 0.0, 3.6)
    # patio y pasaje
    k = q.eje(505.4, 527.6, N)[2]
    k.box(17.0, 22.2, 0, 5.0, -14.0, -10.7, os, "brick", True); g = k.side((17.0, -14.0), (17.0, -10.7)); g.box(0, 3.3, 3.1, 3.3, 0, 0.6, vd); ventana(g, 0.4, 2.9, 0.7, 2.4, 0.01, 2, vd); ventana(g, 0.6, 2.7, 3.7, 4.7, 0.01, 2, WHITE)
    k.cyl(5.6, 0, -10.6, 1.0, 0.14, "#7fa04c", "grass")
    for x, z in ((8.6, -11.2), (9.5, -10.6), (9.2, -11.9), (2.4, -11.8), (3.2, -12.4), (12.6, -9.2)):
        k.ball(x, 0.45, z, 0.62, ("#7f9a45", "#6d8d4b")[round(x) % 2], "grass"); k.hit(x - 0.4, x + 0.4, 0, 0.9, z - 0.4, z + 0.4)
    for x, z in ((3.0, -8.6), (10.8, -11.6), (16.4, -9.6)):
        k.cyl(x, 0, z, 0.05, 3.0, vd, "metal"); k.ball(x, 3.15, z, 0.2, "#fff6e0", "luz"); k.luz(x, 3.0, z, 9, "#ffe2b4", 0.8, 0.5); k.hit(x - 0.06, x + 0.06, 0, 2.5, z - 0.06, z + 0.06)
    k.box(5.0, 6.6, 0.4, 0.48, -8.4, -8.0, "#8d9297", "concrete", True)
    q.arbol(511.0, N - 10.6, "palm")


def municipalidad(q: Centro) -> None:
    """Municipalidad: paño liso con el escudo y el nombre, ala de tejas, piso alto retirado y frontis. x = 0 es Jujuy."""
    be, la, rj = "#e9dcc0", "#a5694e", "#e9e7e1"
    k = q.lote("muni", 570.0, 585.4, S + 8, 10, 3.4, be, [B(0, 15.4, 0, 0.9, 0, 0.12, la, "brick"), P(5.4, 7.6, 0.05, 2.7, "#efe6cf"), P(5.6, 7.4, 0.05, 2.5, "#7f8f9a", "glass", 2, 0.07)])
    k.box(5.1, 7.9, 0, 1.0, 0.02, 0.14, be, "plaster")
    for a, b in ((0.4, 4.6), (8.6, 11.8), (12.8, 14.9)):
        ventana(k, a, b, 1.0, 2.45, 0.02, 4, WHITE, rj)
    k.box(5.6, 6.5, 0.05, 2.5, 0.16, 0.2, "#7f8f9a", "glass"); bars(k, 6.6, 7.4, 0.05, 2.5, 0.3, rj, 0.14); k.box(4.8, 8.2, 0, 0.12, 0, 1.6, "#c9c0ae", "concrete"); k.box(8.05, 8.4, 1.3, 1.6, 0.02, 0.05, "#8a745c")
    p = q.eje(566.4, 592.6, S)[2]
    faldon(p, 7.0, 18.2, 3.15, 4.05, -9.6, -7.0); faldon(p, 18.2, 23.0, 3.15, 3.7, -8.2, -7.0)
    p.box(7.0, 18.0, 3.4, 6.1, -17.8, -9.6, be, "plaster"); p.box(6.7, 18.0, 6.1, 6.3, -18.1, -8.9, "#f3ead4", "plaster"); hip(p, 6.7, 18.0, -18.1, -8.9, 6.3, 7.3, 3.6, TEJA)
    for a in (7.6, 11.1, 14.6):
        ventana(p, a, a + 2.9, 4.6, 5.7, -9.6, 3, WHITE)
        p.box(a + 0.9, a + 1.7, 4.0, 4.5, -9.6, -9.1, "#dcdcd8", "metal")
    p.box(18.0, 22.8, 3.4, 7.0, -17.8, -8.2, be, "plaster"); dos_aguas(p, 17.4, 23.4, -18.0, -7.5, 6.9, 8.5, TEJA, "roof_tiles", be)
    ventana(p, 18.6, 21.0, 5.2, 6.1, -8.2, 2, "#5a4636"); ventana(p, 21.5, 22.5, 4.7, 6.1, -8.2, 1, "#5a4636"); p.box(21.3, 22.7, 3.8, 4.6, -8.2, -8.1, la, "brick")
    # paño del nombre y ala de Jujuy
    p.box(0.2, 7.0, 0, 4.9, -20, -4.6, be, "plaster", True); p.box(0.1, 7.1, 4.9, 5.0, -20, -4.5, "#f3ead4", "plaster"); p.calco(3.2, 2.9, -4.57, "cen_muni", 4.4)
    p.box(0.2, 6.8, 5.0, 6.9, -20, -9.4, be, "plaster"); p.box(0.0, 7.1, 6.9, 7.05, -20, -9.0, "#b9684c", "roof_tiles"); p.box(6.1, 6.9, 1.6, 2.6, -4.6, -4.56, WHITE); p.ball(6.5, 2.1, -4.55, 0.22, "#d9a22c")
    for x in (1.2, 3.6, 6.0):
        p.box(x - 0.12, x + 0.12, 4.3, 4.42, -4.6, -4.3, "#4a4a46", "metal"); p.luz(x, 3.9, -3.9, 5, "#ffe2b4", 0.7, 0.0, 4.6)
    g = p.side((0.2, -20), (0.2, -4.6))
    for x in (2.0, 5.2, 9.4, 12.6):
        ventana(g, x, x + 1.4, 1.35, 2.5, 0.01, 2, "#6a5a48", "#4a453c"); g.box(x - 0.1, x + 1.5, 0, 1.3, 0, 0.1, la, "brick")
    for x in (1.4, 4.4, 8.0):
        ventana(g, x, x + 1.2, 5.3, 6.3, 0.01, 2, "#8a4a3a"); g.box(x - 0.1, x + 1.3, 4.4, 5.25, 0, 0.1, la, "brick")
    g.box(7.1, 8.9, 0, 4.4, 0, 0.12, PIEDRA, "piedra"); g.box(7.6, 8.4, 0.4, 2.0, 0.1, 0.16, "#8f9ba6", "concrete")
    # banderas, cantero de piedra, escultura, rocas y sendero
    for x in (5.4, 6.1, 6.8):
        p.cyl(x, 0, -4.0, 0.045, 7.6, "#d9d9d6", "metal"); p.hit(x - 0.06, x + 0.06, 0, 2.5, -4.06, -3.94)
    for i in range(3):                                   # Córdoba, Argentina y la verde y roja de la derecha
        p.box(4.95 - i * 0.4, 5.35 - i * 0.4, 6.6, 7.4, -4.01, -3.99, ("#c4322c", "#f1efe9", "#7fb4e0")[i]); p.box(4.85, 6.05, 6.85 - i * 0.27, 7.12 - i * 0.27, -3.89, -3.87, ("#7fb4e0", "#f1efe9", "#7fb4e0")[i])
    p.box(6.85, 8.0, 6.75, 7.4, -4.01, -3.99, "#2f9a86"); p.box(6.85, 8.0, 6.55, 6.75, -4.01, -3.99, "#c4322c")
    for a, b in ((0.3, 11.9), (15.4, 25.6)):             # cerco bajo de troncos
        p.box(a, b, 0.32, 0.46, -0.75, -0.65, "#5a4636", "slats", True)
        for i in range(round((b - a) / 2.3) + 1):
            x = a + (b - a) * i / round((b - a) / 2.3)
            p.box(x - 0.09, x + 0.09, 0, 0.68, -0.8, -0.62, "#4d3b2d", "slats")
    for i in range(9):                                   # murito curvo
        a = math.pi * (0.04 + 0.92 * i / 8)
        x, z = 4.4 - 3.1 * math.cos(a), -4.5 + 1.5 * math.sin(a)
        p.box(x - 0.42, x + 0.42, 0, 0.42, z - 0.22, z + 0.22, PIEDRA, "piedra", True)
    for x, z, r in ((2.4, -4.0, 0.6), (3.5, -3.8, 0.75), (4.6, -3.8, 0.7), (5.7, -4.1, 0.6)):
        p.ball(x, 0.6, z, r, ("#8fa04c", "#76914a")[int(x) % 2], "grass")
    for i in range(16):
        a = math.tau * i / 16
        p.box(8.8 + 0.75 * math.cos(a) - 0.05, 8.8 + 0.75 * math.cos(a) + 0.05, 1.5 + 1.25 * math.sin(a) - 0.24, 1.5 + 1.25 * math.sin(a) + 0.24, -3.3, -3.2, "#a3a45c", "metal", False, math.degrees(math.atan2(1.25 * math.cos(a), -0.75 * math.sin(a))) - 90)
    p.prof([(8.5, 0.25), (9.1, 0.25), (8.98, 1.5), (8.8, 2.25), (8.62, 1.5)], -3.3, -3.2, "#a3a45c", "metal"); p.box(8.3, 9.3, 0, 0.26, -3.6, -2.9, PIEDRA, "piedra", True)
    for x, z, r in ((1.6, -1.6, 0.5), (2.5, -1.3, 0.35), (10.6, -4.6, 0.55), (16.4, -4.8, 0.45)):
        p.ball(x, 0.1, z, r, "#cdbfa8", "piedra")
    p.luz(13.5, 2.9, -6.5, 8, "#ffe2b4", 0.8, 0.0, 3.6)
    for s, t, ty in ((575.4, 14.2, "round"), (571.5, 15.5, "bush"), (582.6, 17.2, "bush"), (576.2, 17.4, "bush"), (569, 13.4, "street")):
        q.arbol(s, t, ty)


def _gallo(k, x, y, z):
    k.cyl(x, y, z, 0.025, 0.8, "#2b2c2e", "metal"); k.box(x - 0.3, x + 0.3, y + 0.35, y + 0.39, z - 0.02, z + 0.02, "#2b2c2e", "metal"); k.prof([(x - 0.3, y + 0.95), (x - 0.12, y + 0.72), (x + 0.12, y + 0.72), (x + 0.3, y + 1.05), (x + 0.16, y + 0.92), (x - 0.08, y + 0.9), (x - 0.2, y + 1.1)], z - 0.02, z + 0.02, "#2b2c2e")


def _torre(k, x0, x1, z0, z1, y0, y1, r, alero=0.45):
    """Torre blanca con un arco por cara, techo de tejas y veleta."""
    bl = "#f3f1ec"
    k.box(x0, x1, y0, y1, z0, z1, bl, "plaster"); k.box(x0 - 0.15, x1 + 0.15, y1 - 0.35, y1, z0 - 0.15, z1 + 0.15, bl, "plaster")
    for g, ln in ((k.side((x0, z1), (x1, z1)), x1 - x0), (k.side((x1, z1), (x1, z0)), z1 - z0), (k.side((x0, z0), (x0, z1)), z1 - z0), (k.side((x1, z0), (x0, z0)), x1 - x0)):
        arco(g, ln / 2, r, y1 - 0.75 - 2.4 * r, y1 - 0.75 - 0.62 * r, 0, "#4a453f")
    m = min(x1 - x0, z1 - z0) / 2 + alero - 0.02
    hip(k, x0 - alero, x1 + alero, z0 - alero, z1 + alero, y1, y1 + 0.62 * m, m, TEJA); _gallo(k, (x0 + x1) / 2, y1 + 0.6 * m, (z0 + z1) / 2)


def paseo(q: Centro) -> None:
    """Paseo La Villa: recova blanca de dos plantas, pasaje peatonal con fuente y glorieta, y bar con torre en la esquina de Jujuy."""
    bl, vd, vo = "#f3f1ec", "#3f6a55", "#2b3a36"
    # recova: x corre hacia el pasaje
    w = 11.0
    k = q.lote("paseo_ala", 617.6, 628.6, S, 14, 6.2, bl, [B(0, w, 3.05, 3.2, 0, 0.12, bl, "plaster"), B(0, w, 3.62, 3.78, 0, 0.12, bl, "plaster")])
    f = k.side((w, 0), (w, -14))
    for g, ln, n in ((k, w, 4), (f, 14.0, 5)):
        for i in range(n):
            x = ln * (i + 0.5) / n
            arco(g, x, 0.98, 0.05, 1.95, 0, bl); arco(g, x, 0.9, 0.05, 1.9, 0.02, vo, "glass"); g.box(x - 0.03, x + 0.03, 0.05, 2.4, 0.06, 0.1, vd, "metal"); g.box(x - 0.9, x + 0.9, 1.85, 1.92, 0.06, 0.1, vd, "metal")
            arco(g, x, 1.0, 4.0, 5.0, 0, "#e4e0d6"); arco(g, x, 0.92, 4.05, 4.95, 0.02, "#6f8a94", "glass"); g.box(x - 0.03, x + 0.03, 4.05, 5.45, 0.06, 0.1, "#5a6068", "metal")
        g.box(-0.1, ln + 0.1, 5.95, 6.2, 0, 0.5, "#4a5a5c", "metal"); g.face([[-0.4, 6.15, 0.7], [ln + 0.4, 6.15, 0.7], [ln - 1.6, 7.0, -2.4], [1.6, 7.0, -2.4]], TEJA, "roof_tiles")
    faldon(k, -0.1, w + 0.9, 2.45, 3.05, 0.0, 1.2); faldon(f, -0.9, 4.0, 2.45, 3.05, 0.0, 1.1); faldon(f, 8.6, 14.0, 2.45, 3.05, 0.0, 1.1); k.slab([(1.2, -11.9), (9.6, -11.9), (9.6, -2.3), (1.2, -2.3)], 6.9, 7.0, "#b9a898", "#b9a898")
    k.calco(7.4, 3.42, 0.16, "cen_paseo", 2.0); f.box(0, 14, 3.05, 3.2, 0, 0.12, bl, "plaster"); f.box(0, 14, 3.62, 3.78, 0, 0.12, bl, "plaster"); f.calco(1.7, 3.42, 0.16, "cen_villa", 2.6); f.box(0.55, 2.25, 4.4, 5.1, 0.1, 0.12, "#eef0f2"); f.calco(1.4, 4.75, 0.14, "cen_aparicio", 1.5)
    k.box(5.0, 6.6, 7.0, 8.2, -6, -4.4, "#b9b4a8", "plaster")
    # fondo del pasaje con torrecita
    k = q.lote("paseo_fondo", 612.8, 617.6, S + 15.5, 4, 5.4, bl); arco(k, 2.4, 1.3, 0.05, 2.0, 0.0, vo, "glass"); arco(k, 1.3, 0.7, 3.7, 4.3, 0, "#5a5048"); arco(k, 3.5, 0.7, 3.7, 4.3, 0, "#5a5048"); faldon(k, 0, 4.8, 5.3, 5.9, -1.5, 0.5); _torre(k, 2.6, 4.7, -3.4, -1.3, 5.2, 7.6, 0.45, 0.35)
    # bar de la esquina: x crece hacia Jujuy
    w, d = 7.0, 13.0
    k = q.lote("paseo_bar", 605.8, 612.8, S + 4.6, d, 3.3, bl)
    lados = ((k, w), (k.side((w, 0), (w, -d)), d), (k.side((0, -d), (0, 0)), d))
    for i, (g, ln) in enumerate(lados):
        n = (2, 4, 4)[i]
        for j in range(n):
            x = ln * (j + 0.5) / n
            arco(g, x, 1.1, 0.05, 1.75, 0, bl); arco(g, x, 1.0, 0.1, 1.7, 0.02, vo, "glass"); g.box(x - 0.03, x + 0.03, 0.1, 2.3, 0.06, 0.1, vd, "metal")
        a, b = ((-0.9, ln + 0.9), (-0.9, 7.0), (6.0, ln + 0.9))[i]
        faldon(g, a, b, 2.45, 3.2, 0.0, 1.3)
    k.box(0.25, 1.85, 0.3, 1.9, 0.08, 0.12, "#d3222a"); k.calco(1.05, 1.1, 0.14, "cen_magia", 1.5)
    for x0, x1, z0, z1 in ((0, w, -0.25, 0), (0, 0.25, -5, 0), (w - 0.25, w, -5, 0)):
        k.box(x0, x1, 3.3, 4.0, z0, z1, bl, "plaster")
    for x in (0.25, 2.4, 4.6, 6.75):
        k.box(x - 0.22, x + 0.22, 3.3, 5.3, -0.45, 0.0, bl, "plaster")
    k.box(0, w, 5.3, 5.5, -0.35, -0.1, "#a5794e", "slats"); k.box(1.1, 3.6, 4.0, 5.15, 0.02, 0.1, "#1a1b1d"); k.calco(2.35, 4.58, 0.12, "cen_drug", 2.3, luz=0.7)
    k.box(0, w, 3.3, 6.2, -d, -5.0, bl, "plaster"); arco(k, 1.7, 0.95, 3.4, 4.6, -5.0, "#5a5048"); faldon(k, -0.2, w + 0.4, 6.1, 6.9, -7.4, -4.5); g = k.side((w, -5.0), (w, -d)); arco(g, 5.6, 0.8, 4.3, 5.0, 0, "#3a3632"); faldon(g, 3.4, 8.2, 6.1, 6.8, -2.0, 0.4)
    _torre(k, 3.6, 6.9, -8.4, -5.1, 6.0, 9.9, 0.68)
    # fuente bajo la glorieta de hierro, mesas y sombrillas
    k = q.eje(605.0, 617.6, S)[2]                        # x = 0 pasaje, 12.6 Jujuy
    cx, cz, pt = 2.2, -1.9, "#dccfb2"
    for y, r, h, c in ((0, 1.2, 0.55, "#e9e2d2"), (0.55, 1.02, 0.02, "#7fa9b8"), (0.5, 0.2, 0.75, pt), (1.2, 0.78, 0.14, pt), (1.34, 0.12, 0.5, pt), (1.8, 0.45, 0.1, pt), (1.9, 0.08, 0.3, pt), (2.15, 0.2, 0.08, pt)):
        k.cyl(cx, y, cz, r, h, c, "water" if c == "#7fa9b8" else "concrete")
    k.hit(cx - 1.15, cx + 1.15, 0, 1.0, cz - 1.15, cz + 1.15)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = cx + 1.5 * sx, cz + 1.5 * sz
            k.box(x - 0.05, x + 0.05, 0, 2.6, z - 0.05, z + 0.05, vd, "metal", True)
            for j in range(5):                           # costillas curvas que suben al centro
                a0, a1 = math.pi / 2 * j / 5, math.pi / 2 * (j + 1) / 5
                p0, p1 = (1.5 * math.cos(a0), 2.6 + 1.3 * math.sin(a0)), (1.5 * math.cos(a1), 2.6 + 1.3 * math.sin(a1))
                xa, za, xb, zb = cx + p0[0] * sx, cz + p0[0] * sz, cx + p1[0] * sx, cz + p1[0] * sz
                for m in range(3):
                    t0, t1 = m / 3, (m + 1) / 3
                    k.box(min(xa + (xb - xa) * t0, xa + (xb - xa) * t1) - 0.03, max(xa + (xb - xa) * t0, xa + (xb - xa) * t1) + 0.03, p0[1] + (p1[1] - p0[1]) * t0 - 0.03, p0[1] + (p1[1] - p0[1]) * t1 + 0.03,
                          min(za + (zb - za) * t0, za + (zb - za) * t1) - 0.03, max(za + (zb - za) * t0, za + (zb - za) * t1) + 0.03, vd, "metal")
    for z in (cz - 1.5, cz + 1.5):
        k.box(cx - 1.5, cx + 1.5, 2.55, 2.63, z - 0.04, z + 0.04, vd, "metal")
    for x in (cx - 1.5, cx + 1.5):
        k.box(x - 0.04, x + 0.04, 2.55, 2.63, cz - 1.5, cz + 1.5, vd, "metal")
    k.cyl(cx, 3.85, cz, 0.12, 0.7, vd, "metal")
    for x, z, c in ((6.6, -0.6, "#d8405e"), (9.2, -0.9, "#2b2c2e"), (11.6, -0.6, "#e8a8a4"), (6.4, -2.9, "#2b2c2e"), (9.0, -3.0, "#d8405e")):
        mesa(k, x, z, 0, "#2b2523", "#3a2a24", "x"); sombrilla(k, x, z, c, 0, 1.15)
    k.luz(7, 2.8, -2, 10, "#ffdca8", 1.0, 0.0, 5.0); k.luz(2.4, 2.6, -9, 8, "#ffdca8", 0.8, 0.0, 5.0)
    for s, t in ((606.6, 8.3), (610.8, 8.3), (619.0, 8.5), (604.9, 15.0)):
        q.arbol(s, t, "crespon")


def locales(q: Centro) -> None:
    """Cuatro locales de dos plantas. No hay foto ni dato público: rubros y nombres inventados a pedido."""
    w, bl = 16.4, "#e6e2d8"
    k = q.lote("locales6", 628.6, 645, S + 0.6, 12, 6.6, bl, [B(0, w, 0, 0.3, 0, 0.1, "#8d8a84", "concrete")])
    k.box(-0.05, w + 0.05, 6.3, 6.75, -0.3, 0.35, "#c9c3b4", "plaster"); k.box(0, w, 3.75, 3.9, 0, 0.6, "#c9c3b4", "concrete")
    for i, (n, col, col2, pat) in enumerate((("cen_celu", "#5a2f8c", "#d9d4e6", "vp"), ("cen_espiga", "#3b2a1e", "#e9d6ac", "pv"), ("cen_punto", "#1f6a72", "#d6e2e2", "vp"), ("cen_calma", "#e9dcc9", "#cfa98c", "pv"))):
        a = i * 4.1
        k.box(a, a + 0.3, 0, 6.3, 0, 0.3, "#d3cdbe", "plaster"); k.box(a + 0.3, a + 4.1, 2.75, 3.6, 0, 0.3, col); k.calco(a + 2.2, 3.18, 0.33, n, 3.5, luz=0.6)
        v0, v1, d0 = (a + 0.45, a + 2.75, a + 2.95) if pat == "vp" else (a + 1.65, a + 3.95, a + 0.45)
        ventana(k, v0, v1, 0.45, 2.55, 0.02, 2, DARK, None, "#8fa0aa"); ventana(k, d0, d0 + 1.0, 0.08, 2.55, 0.02, 1, DARK, None, "#8fa0aa"); k.box(d0 + 0.8, d0 + 0.84, 0.9, 1.4, 0.08, 0.13, STEEL, "metal")
        k.box(v0 + 0.1, v1 - 0.1, 0.5, 0.95, 0.07, 0.1, col2)
        ventana(k, a + 0.7, a + 3.7, 4.35, 5.75, 0.02, 3, WHITE); k.box(a + 0.6, a + 3.8, 4.15, 4.28, 0, 0.2, "#c9c3b4", "concrete")
        k.luz(a + 2.1, 2.5, 1.3, 5, "#ffe9c8", 0.7, 0.0, 3.6)
    k.box(w - 0.3, w, 0, 6.3, 0, 0.3, "#d3cdbe", "plaster")
    awn = ((4.4, 8.1, "#8c5a30"), (12.6, 16.1, "#b98a6c"))
    for a, b, c in awn:
        k.face([[a, 2.35, 1.2], [b, 2.35, 1.2], [b, 2.75, 0.3], [a, 2.75, 0.3]], c, "plain"); k.face([[b, 2.33, 1.2], [a, 2.33, 1.2], [a, 2.73, 0.3], [b, 2.73, 0.3]], c, "plain")
    for x in (2.6, 10.8):
        k.box(x, x + 0.8, 3.92, 4.12, 0.1, 0.5, "#dcdcd8", "metal")
    maceta(k, 4.35, 0.7, "#b9775c"); maceta(k, 12.5, 0.7, "#e4e0d6"); pizarra(k, 6.9, 1.7, "cen_piz", 0.65, 1.0); mesa(k, 7.6, 1.0, 0, "#8a5b3c", "#7a4e34", "x")
