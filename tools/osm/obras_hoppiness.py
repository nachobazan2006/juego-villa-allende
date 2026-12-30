"""Hoppiness Club, hamburguesería (Av. Río de Janeiro, al lado de Papanato): se entra por la puerta de los postigos rojos.

Se nombra en rio_janeiro.json ("obras"). Mirado en siete fotos del usuario (2024-2026); medidas y divisiones interiores estimadas.
Ejes: x = derecha de quien mira el frente, z = hacia la calle, y = arriba. Recorrido: vereda y terraza, salón rojo con la barra,
escalón y salón azul con techo de madera.
"""
from __future__ import annotations

import math

from obras import Obra

BRICK, COPING, BLACK, BLUE, NAVY = "#dce3d0", "#cdcdbb", "#3f4044", "#4470b8", "#2f55a0"
RED, WOOD, YELLOW, PLASTER = "#e8503a", "#8f4430", "#f4c22c", "#f1ede6"
T, F0, F1, H = 0.12, 0.14, 0.42, 3.0                # terraza, piso de la barra, piso del salón azul, cielo raso
X0, X1, XM, Z0, Z1, ZR = 5.0, 17.0, 11.5, -1.0, -11.5, -5.0      # contorno (en ejes corridos LADO), medianera interior y arranque del techo a dos aguas
LADO = -1.9                                         # el lote es angosto: la vereda de la esquina empieza a los 15,5 m
RIDGE = (-8.25, 5.6)


def _wall(o, a, b, y0, y1, holes, out, inn, t=0.3):
    """Pared de dos capas (afuera, adentro) entre a y b, con huecos [x0, x1, y0, y1]; se mira desde afuera."""
    k = o.side(a, b)
    ln = math.dist(a, b)
    cuts = sorted({0.0, ln, *(v for h in holes for v in h[:2])})
    for p, q in zip(cuts, cuts[1:]):
        gaps = [h for h in holes if h[0] <= p + 1e-6 and h[1] >= q - 1e-6]
        spans = [(y0, y1)] if not gaps else [(y0, gaps[0][2]), (gaps[0][3], y1)]
        for u, v in spans:
            if v - u > 0.01:
                k.box(p, q, u, v, -t / 2, 0, *out); k.box(p, q, u, v, -t, -t / 2, *inn); k.hit(p, q, u, v, -t, 0)
    return k


def _prism(o, pts, y0, y1, col, tex="plain"):
    o.slab(pts, y0, y1, col, tex=tex)
    for p, q in zip(pts, pts[1:] + pts[:1]):
        o.face([[p[0], y0, p[1]], [q[0], y0, q[1]], [q[0], y1, q[1]], [p[0], y1, p[1]]], col, tex)


def _chair(o, x, z, y, s):
    """Silla amarilla de caño; el respaldo queda del lado s de z."""
    o.box(x - 0.21, x + 0.21, y + 0.43, y + 0.46, z - 0.2, z + 0.2, YELLOW)
    for a in (-0.2, 0.2):
        o.box(x + a - 0.014, x + a + 0.014, y, y + 0.88, z + s * 0.21 - 0.014, z + s * 0.21 + 0.014, YELLOW)
        o.box(x + a - 0.014, x + a + 0.014, y, y + 0.43, z - s * 0.19 - 0.014, z - s * 0.19 + 0.014, YELLOW)
    o.box(x - 0.2, x + 0.2, y + 0.85, y + 0.88, z + s * 0.21 - 0.014, z + s * 0.21 + 0.014, YELLOW)
    for i in range(4):
        a = -0.12 + i * 0.08
        o.box(x + a - 0.014, x + a + 0.014, y + 0.46, y + 0.85, z + s * 0.21 - 0.01, z + s * 0.21 + 0.01, YELLOW)


def _table(o, x, z, y, guests=None, sit=(), n=2, gate=(8.0, 5.5)):
    """Mesa negra con sillas amarillas a los dos lados; 'sit' = [(silla, lado)] con alguien sentado."""
    w = 0.4 * n
    o.box(x - w, x + w, y + 0.72, y + 0.76, z - 0.38, z + 0.38, BLACK)
    for a in (-w + 0.03, w - 0.03):
        for b in (-0.35, 0.35):
            o.box(x + a - 0.025, x + a + 0.025, y, y + 0.72, z + b - 0.025, z + b + 0.025, BLACK)
    for i in range(n):
        c = x - w + 0.8 * (i + 0.5)
        for s in (-1, 1):
            _chair(o, c, z + s * 0.72, y, s)
            if (i, s) in sit:
                look = [-s * v for v in o.f]
                guests.append([*o.w(c, z + s * 0.42), round(look[0], 3), round(look[1], 3), y, 0.46, *o.w(*gate)])
    o.hit(x - w, x + w, y, y + 0.8, z - 0.93, z + 0.93)


def _shutter(k, a, b, y0, y1):
    k.box(a, b, y0, y1, 0.02, 0.08, WOOD, "slats")


def _bars(k, a, b, y0, y1, z):
    """Ventana de madera con vidrio repartido."""
    for x in (a, (a + b) / 2, b):
        k.box(x - 0.05, x + 0.05, y0, y1, z - 0.05, z + 0.05, WOOD)
    for y in (y0, y1):
        k.box(a, b, y - 0.05, y + 0.05, z - 0.05, z + 0.05, WOOD)
    for i in range(1, 6):
        x = a + (b - a) * i / 6
        k.box(x - 0.012, x + 0.012, y0, y1, z - 0.015, z + 0.015, WOOD)
    for i in (1, 2):
        y = y0 + (y1 - y0) * i / 3
        k.box(a, b, y - 0.012, y + 0.012, z - 0.015, z + 0.015, WOOD)
    k.hit(a, b, y0, y1, z - 0.05, z + 0.05)


def _shell(o):
    br, blue, red, white = (BRICK, "brick"), (BLUE, "plain"), (RED, "plain"), (PLASTER, "plaster")
    # pisos, terraza y rampas para subir caminando
    o.box(1.3, X0, 0, T, -9.5, 3.0, "#d8cdbb", "concrete", True); o.box(X0, X1 + 0.2, 0, T, Z0, 2.6, "#d8cdbb", "concrete", True)
    o.ramp(1.3, X0, 3.5, 3.0, 0, T); o.ramp(X0, X1 + 0.2, 3.1, 2.6, 0, T)
    o.box(X0, XM, 0, F0, ZR - 3, Z0, "#cfc8c8", "concrete", True); o.box(XM, X1, 0, F1, Z1, Z0 - 0.3, "#b3a48e", "slats", True)
    # paredes de afuera; la del frente lleva la puerta y dos ventanas
    f = _wall(o, (X0, Z0), (XM + 0.3, Z0), 0, 3.2, [(2.0, 3.7, F0, 2.45)], br, red)
    g = _wall(o, (XM + 0.3, Z0), (X1, Z0), 0, 3.2, [(1.2, 2.9, 1.2, 2.45)], br, blue)
    s = _wall(o, (X0, Z1), (X0, Z0), 0, 3.2, [(7.7, 9.3, 1.1, 2.45)], br, white)
    r = _wall(o, (X1, Z0), (X1, Z1), 0, 3.2, [], br, blue)
    b = _wall(o, (X1, Z1), (X0, Z1), 0, 3.2, [(0.5, 2.1, 1.35, 2.7)], br, blue)
    for k, ln in ((f, 6.8), (g, 5.2), (s, 10.5), (r, 10.5), (b, 12.0)):
        k.box(-0.04, ln + 0.04, 3.2, 3.36, -0.34, 0.05, COPING, "brick")
    # puerta de entrada: dintel azul y postigos rojos abiertos
    f.box(1.9, 3.8, 2.45, 2.6, 0, 0.06, BLUE)
    for a, c in ((1.15, 1.95), (3.75, 4.55)):
        _shutter(f, a, c, T, 2.45)
    for a in (2.0, 3.64):
        f.box(a, a + 0.06, F0, 2.45, -0.3, 0.02, WOOD)
    for a, c in ((1.2, 2.9),):
        _bars(g, a, c, 1.2, 2.45, -0.12); _shutter(g, a - 0.85, a - 0.03, 1.15, 2.5); _shutter(g, c + 0.03, c + 0.85, 1.15, 2.5)
    _bars(s, 7.7, 9.3, 1.1, 2.45, -0.12); _shutter(s, 6.85, 7.67, 1.05, 2.5); _shutter(s, 9.33, 10.15, 1.05, 2.5)
    s.box(4.3, 5.4, T, 2.5, 0, 0.05, BLUE); s.box(4.42, 5.28, T, 2.38, 0.05, 0.07, "#4a4f55", "glass"); s.box(1.6, 2.9, 1.1, 2.4, 0, 0.05, "#4a4f55", "glass")
    s.box(1.2, 3.3, T, 1.1, 0, 0.03, RED)
    s.prof([(6.2 + 0.2 * math.cos(math.tau * i / 12), 2.15 + 0.2 * math.sin(math.tau * i / 12)) for i in range(12)], 0, 0.04, "#f08a24")
    _bars(b, 0.5, 2.1, 1.35, 2.7, -0.2)
    # techo plano adelante y a dos aguas atrás, con madera a la vista en el salón azul
    o.box(X0, X1, H, 3.2, ZR, Z0 - 0.02, "#e9e4dc", "plain", True); o.box(X0, XM + 0.3, H, 3.12, Z1, ZR, "#e9e4dc", "plain", True)
    zr, yr = RIDGE
    for z, zz in ((ZR + 0.35, 1), (Z1 - 0.45, -1)):
        o.face([[X0 - 0.4, 3.26, z], [X1 + 0.4, 3.26, z], [X1 + 0.4, yr + 0.12, zr], [X0 - 0.4, yr + 0.12, zr]], "#55585e", "roof_tiles")
        o.face([[XM + 0.3, 3.16, z], [X1, 3.16, z], [X1, yr, zr], [XM + 0.3, yr, zr]], "#c9b494", "slats")
    tri = lambda x: [[x, 3.1, ZR + 0.1], [x, 3.1, Z1 - 0.1], [x, yr, zr]]
    o.face(tri(XM + 0.3), BLUE)
    for x, nx in ((X0, -1), (X1, 1)):
        o.face(tri(x), "#566a78", "glass")
        k = o.side((x, zr - 3.5), (x, zr + 3.5)) if nx < 0 else o.side((x, zr + 3.5), (x, zr - 3.5))
        _truss(k, 0.0)
    for x in (13.0, 14.4, 15.8):
        _truss(o.side((x, zr - 3.5), (x, zr + 3.5)), 0.0)
    o.cyl(9.0, 4.4, -8.9, 0.16, 2.0, "#b9bdc1", "metal"); o.cyl(9.0, 6.4, -8.9, 0.22, 0.12, "#8f9498", "metal")


def _truss(k, z):
    """Cabriada de madera: tirante, pendolón, pares y diagonales; el centro queda en x = 3.5."""
    c = "#ad8262"
    def beam(x0, y0, x1, y1, h=0.1):
        ln = math.hypot(x1 - x0, y1 - y0)
        m, n = (x0 + x1) / 2, (y0 + y1) / 2
        k.box(m - ln / 2, m + ln / 2, n - h / 2, n + h / 2, z - 0.05, z + 0.05, c, gz=round(math.degrees(math.atan2(y1 - y0, x1 - x0)), 2))
    beam(0.1, 3.28, 6.9, 3.28, 0.14); k.box(3.43, 3.57, 3.3, 5.5, z - 0.05, z + 0.05, c)
    for s in (-1, 1):
        beam(*((0.05, 3.2, 3.5, 5.52) if s < 0 else (3.5, 5.52, 6.95, 3.2)), 0.12)
        beam(*((1.8, 4.3, 3.45, 3.35) if s < 0 else (3.55, 3.35, 5.2, 4.3)))


def _inside(o, guests):
    zb = -5.1                                          # frente de la barra
    # medianera entre los dos salones: ventana, pilar de ladrillo y paso con escalón
    m = _wall(o, (XM, zb), (XM, Z0 - 0.3), 0, H, [(0.15, 1.5, F0, 2.45), (1.95, 3.45, 1.25, 2.4)], (RED, "plain"), (BRICK, "brick"))
    for a, b, y0, y1 in ((1.85, 3.55, 1.15, 1.25), (1.85, 3.55, 2.4, 2.5), (1.85, 1.95, 1.25, 2.4), (3.45, 3.55, 1.25, 2.4)):
        m.box(a, b, y0, y1, -0.33, 0.03, RED)
    m.ramp(0.15, 1.5, 0.9, 0.0, F0, F1); m.box(0.15, 1.5, F0, F0 + 0.14, 0, 0.45, "#d8d2cc", "concrete")
    m.box(1.7, 3.7, F0, 1.0, 0, 0.5, NAVY, "plain", True); m.box(1.65, 3.75, 1.0, 1.06, 0, 0.54, "#4a2f28")
    m.calco(2.7, 0.57, 0.51, "hop_azulejo", 2.0, 0.86, 0.1)
    back = _wall(o, (XM, Z1), (XM, zb), 0, H, [], (PLASTER, "plaster"), (BLUE, "plain"))
    # barra azul con guarda naranja, pantallas, heladeras y chopera
    o.box(5.3, XM, F0, 1.1, zb - 0.6, zb, NAVY, "plain", True); o.box(5.3, XM, 1.1, 1.17, zb - 0.68, zb + 0.08, "#2b2422")
    for x in (6.85, 9.95):
        o.calco(x, 0.62, zb + 0.015, "hop_azulejo", 3.1, 0.96, 0.15)
    o.box(5.6, 10.6, 2.1, 2.92, zb - 0.32, zb - 0.22, BLACK); o.calco(8.1, 2.51, zb - 0.2, "hop_menu", 5.0, 0.82, 1.0)
    for x, n in ((5.55, "hop_pedi"), (11.0, "hop_retira")):
        o.box(x - 0.15, x + 0.15, 1.75 if x > 6 else 1.45, 2.45, zb - 0.1, zb - 0.02, "#2b3f86"); o.calco(x, 2.1 if x > 6 else 1.95, zb, n, 0.3, 0.7 if x > 6 else 1.0, 0.9)
    _wall(o, (X0 + 0.3, -8.0), (XM, -8.0), 0, H, [], (PLASTER, "plain"), (PLASTER, "plain"), 0.1)
    for x in (6.0, 6.9):
        o.box(x, x + 0.8, F0, 2.1, -7.95, -7.35, "#e8eaec", "plain", True); o.box(x + 0.06, x + 0.74, F0 + 0.2, 1.7, -7.35, -7.33, "#6d8290", "glass"); o.box(x + 0.02, x + 0.78, 1.76, 2.06, -7.35, -7.33, "#f7f6f2")
        o.calco(x + 0.4, 1.91, -7.32, "hop_heladera", 0.72, 0.26, 0.6)
        for j in range(3):
            o.box(x + 0.1, x + 0.7, 0.55 + j * 0.36, 0.72 + j * 0.36, -7.325, -7.32, "#3f6fc0" if j % 2 else "#d9dde2")
    o.box(8.2, 11.2, F0, 1.0, -7.9, -7.2, "#c9cdd1", "metal", True); o.box(8.4, 11.0, 1.9, 2.0, -7.9, -7.5, "#c9cdd1", "metal"); o.box(8.7, 9.5, 1.0, 1.35, -7.8, -7.3, "#8f9498", "metal")
    o.box(6.2, 6.7, 1.3, 1.65, zb - 0.45, zb - 0.41, "#1f2023"); o.box(6.42, 6.48, 1.17, 1.35, zb - 0.44, zb - 0.4, "#1f2023")
    o.cyl(9.6, 1.17, zb - 0.35, 0.04, 0.4, "#b0764f", "metal"); o.box(9.3, 9.9, 1.55, 1.65, zb - 0.4, zb - 0.3, "#b0764f", "metal")
    for i in range(4):
        o.box(9.36 + i * 0.15, 9.39 + i * 0.15, 1.62, 1.82, zb - 0.32, zb - 0.29, BLACK)
    # tubos naranjas del cielo raso
    for x0, x1, z in ((5.8, 7.6, -2.0), (6.6, 8.6, -3.4), (8.9, 10.7, -4.4)):
        o.box(x0, x1, 2.9, 2.95, z - 0.025, z + 0.025, "#ff9a3c", "luz")
    o.box(10.2, 10.25, 2.9, 2.95, -3.6, -1.8, "#ff9a3c", "luz")
    o.luz(8.2, 2.7, -3.2, 5.5, "#ff7a4a", 0.95, 0.0, 3.0); o.luz(8.2, 2.7, -6.6, 4, "#eef4ff", 0.8, 0.0, 3.0)
    o.box(7.4, 8.3, 2.55, 2.8, -1.34, -1.32, "#e9f3ea"); o.calco(7.85, 2.68, -1.36, "hop_salida", 0.8, 0.22, 0.9, True)
    # salón azul: murales, ventana y aire
    p = o.side((XM + 0.31, zb), (XM + 0.31, Z1))        # medianera vista desde el salón
    p.calco(1.0, 1.75, 0.02, "hop_mascota", 1.25, luz=0.35)
    p.box(2.0, 3.8, F1 + 0.35, 2.6, 0, 0.03, BRICK, "brick")
    for a, b, y0, y1 in ((1.9, 2.0, F1, 2.7), (3.8, 3.9, F1, 2.7), (1.9, 3.9, 2.6, 2.7)):
        p.box(a, b, y0, y1, 0, 0.06, RED)
    p.box(2.75, 3.05, 1.85, 2.25, 0.03, 0.06, "#2a2422"); p.box(2.79, 3.01, 1.89, 2.21, 0.06, 0.065, "#c98a4a")
    p.calco(4.4, 2.1, 0.02, "hop_hps", 0.6, luz=0.35)
    w = o.side((XM + 0.3, Z1 + 0.3), (X1 - 0.3, Z1 + 0.3))
    w.box(0.7, 1.7, F1 + 0.35, 2.5, 0, 0.03, NAVY); w.calco(1.2, 1.55, 0.05, "hop_mascota_linea", 0.95, luz=0.3)
    for a, b, y0, y1 in ((0.6, 0.7, F1, 2.6), (1.7, 1.8, F1, 2.6), (0.6, 1.8, 2.5, 2.6)):
        w.box(a, b, y0, y1, 0, 0.06, RED)
    w.box(3.2, 4.6, 2.84, 3.12, 0, 0.24, "#2a55c4"); w.box(3.25, 4.55, 2.86, 2.9, 0.2, 0.25, "#1b2c5c")
    q = o.side((X1 - 0.31, Z1 + 0.3), (X1 - 0.31, Z0 - 0.3))
    q.calco(5.9, 1.95, 0.02, "hop_logo", 1.75, luz=0.4); q.calco(2.7, 1.95, 0.02, "hop_slogan", 1.5, luz=0.4)
    # grada gris ondulada con mesitas redondas
    x, z = XM + 0.36, Z1 + 0.36
    grey = "#aeb0b2"
    _prism(o, [(x, -6.7), (x + 0.9, -6.8), (x + 1.35, -7.3), (x + 1.2, -8.1), (x + 1.3, -8.9), (x + 1.7, -9.7), (x + 2.3, -9.9), (x + 2.5, -10.4), (x + 2.4, z), (x, z)], F1, F1 + 0.4, grey)
    _prism(o, [(x, -7.2), (x + 0.55, -7.3), (x + 0.7, -8.0), (x + 0.65, -9.0), (x + 1.0, -10.1), (x + 1.6, -10.5), (x + 1.8, z), (x, z)], F1 + 0.4, F1 + 0.8, grey)
    o.hit(x, x + 1.25, F1, F1 + 0.4, -9.4, -6.8); o.hit(x, x + 2.4, F1, F1 + 0.4, z, -9.6); o.hit(x, x + 0.65, F1, F1 + 0.8, -9.4, -7.25); o.hit(x, x + 1.75, F1, F1 + 0.8, z, -10.3)
    for a, b, y in ((0.95, -7.5, 0.4), (0.4, -8.8, 0.8), (1.35, -10.8, 0.8), (2.12, -10.4, 0.4)):
        o.cyl(x + a, F1 + y, b, 0.05, 0.5, grey, "metal"); o.cyl(x + a, F1 + y + 0.5, b, 0.24, 0.04, "#d2d4d6", "metal")
    for a, b, y, h in ((12.6, 14.2, 3.0, -6.4), (14.6, 16.2, 3.0, -7.6), (13.8, 15.4, 2.95, -9.2)):
        o.box(a, b, y, y + 0.05, h - 0.025, h + 0.025, "#ffb45c", "luz")
        for e in (a + 0.1, b - 0.1):
            o.box(e - 0.006, e + 0.006, y + 0.05, 3.9, h - 0.006, h + 0.006, "#d9d9d9")
    for a in (12.5, 14.8):
        o.box(a, a + 1.6, 2.93, 2.97, -2.9, -2.86, "#ffb45c", "luz")
    o.luz(14.4, 2.8, -3.2, 4.5, "#ffc890", 0.85, 0.0, 3.2); o.luz(14.4, 2.8, -8.2, 5.5, "#ffc890", 0.9, 0.0, 5.5)
    for a, b, sit in ((13.7, -2.7, ((0, 1),)), (15.9, -2.7, ()), (15.0, -6.1, ((1, 1), (1, -1))), (15.9, -8.7, ((0, -1),))):
        _table(o, a, b, F1, guests, sit, 1 if a == 15.9 else 2, (12.6, -4.2))


def _outside(o, guests):
    # estructura de hierro negro con el nombre
    o.box(-1.0, 13.6, 3.3, 4.15, 2.55, 2.75, BLACK); o.box(-1.0, -0.8, 3.3, 3.75, -8.0, 2.55, BLACK)
    o.calco(3.6, 3.73, 2.77, "hop_nombre", 7.2, luz=1.0)
    for z in (-0.4, -3.0, -5.6, -8.0):
        o.box(-0.8, X0 + LADO, 3.35, 3.55, z - 0.06, z + 0.06, BLACK)
    for x in (7.4, 10.4, 13.5):
        o.box(x - 0.06, x + 0.06, 3.4, 3.6, Z0, 2.55, BLACK)
    for x, z in ((2.85, -0.75), (-0.9, -7.9), (13.5, 2.6)):
        o.box(x - 0.07, x + 0.07, 0, 3.4, z - 0.07, z + 0.07, BLACK, "plain", True)
    k = o.side((2.85, -0.65), (2.85, 0.05))             # H chica a bandera
    k.box(-0.02, 0.02, 2.0, 3.0, -0.02, 0.02, BLACK)
    for z, bk in ((0.05, False), (-0.05, True)):
        k.calco(0.34, 2.55, z, "hop_h", 0.62, luz=0.9, back=bk)
    # H grande de la entrada
    h = o.side((-1.5, 4.35), (0.85, 4.75))
    pts = [(0, 0), (0.8, 0), (0.8, 0.8), (1.5, 0.8), (1.5, 0), (2.3, 0), (2.3, 2.3), (1.5, 2.3), (1.5, 1.55), (0.8, 1.55), (0.8, 2.3), (0, 2.3)]
    h.prof([(a, b + 0.05) for a, b in pts], -0.3, 0, "#23365f"); h.hit(0, 2.3, 0, 2.3, -0.3, 0)
    for z, bk in ((0.015, False), (-0.315, True)):
        h.calco(1.15, 1.2, z, "hop_h", 2.3, 2.3, 0.95, bk)
    h.luz(1.15, 1.6, 0.6, 6, "#bfe0ff", 0.55, 0.0, 3)
    # medianera colorada con Papanato
    o.box(-2.19, -2.1, 0, 1.6, -10.0, 3.7, "#e0553f", "plaster"); o.box(-2.2, -2.06, 1.6, 1.72, -10.0, 3.7, COPING, "brick")
    # apliques y guirnaldas de la terraza
    for x, y, z in ((3.6, 2.75, -0.85), (8.4, 2.75, -0.85), (14.4, 2.75, -0.85)):
        o.box(x - 0.08, x + 0.08, y - 0.06, y + 0.1, z - 0.15, z, "#e8e8e6"); o.luz(x, y, z + 0.1, 8, "#ffe0b0", 0.7, 0.55, 4)
    from obras_papanato import _string
    for z in (-1.7, -4.3, -6.8):
        _string(o, (-0.85, 3.5, z), (X0 + LADO, 3.4, z + 0.5), 0.3, 7)
    for x, z, sit, n in ((0.5, 1.7, ((0, -1), (1, 1)), 2), (0.5, -0.9, (), 2), (0.5, -3.4, ((1, -1),), 2), (0.5, -5.9, (), 2), (2.55, -2.6, ((0, 1),), 1), (3.3, 1.4, ((1, 1), (1, -1)), 2),
                         (9.4, 1.0, ((0, -1),), 2), (11.6, 1.0, ((1, -1), (0, 1)), 2), (13.9, 1.0, (), 2)):
        _table(o, x, z, T, guests, sit, n, (6.0, 5.5))
    # losetas del ingreso, escalonadas en el pasto
    for x, z in ((6.6, 4.0), (7.5, 5.9), (8.4, 7.8)):
        o.box(x - 1.2, x + 1.2, 0, 0.05, z - 0.85, z + 0.85, "#d8cdbb", "concrete")


def hoppiness(origin, right) -> dict:
    o, guests = Obra(origin, right), []
    b = Obra(o.w(LADO, 0), right, o.bag)
    _shell(b)
    _inside(b, guests)
    _outside(o, guests)
    return {"piezas": o.out(), "asientos": guests}
