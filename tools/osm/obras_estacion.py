"""Estación Villa Anita (Sáenz Peña y Azcuénaga) y Betos Lomitos (la punta de Sáenz Peña y Rivera Indarte).

Se nombran en alrededores.json ("obras"). Mirados en diez capturas del usuario (enero de 2026); medidas estimadas.
Los puntos van en metros del mapa; cada frente se arma sobre sus ejes: x = derecha de quien lo mira, z = hacia afuera.
"""
from __future__ import annotations

import math
import random

from obras import Obra
from obras_hoppiness import _prism
from obras_yrigoyen import bar

BRICK, STEEL, DARK, RUST = "#bdb0ae", "#5d6266", "#2f3236", "#6e4636"
LOGS = ("#a08d62", "#8d7b55", "#b09c6e", "#96855d", "#7f7150")
GRASS = ("#7f9a4e", "#94a95c", "#6c8a48", "#a9ad6a")
CREAM, WHITE = "#cfcac0", "#ecece8"
SOFT, PARAPET, TOP, DECK = 3.9, 6.75, 8.3, 3.6              # base y remate de los troncos, borde del techo, piso de la terraza


def _logs(k, x0, x1, y0=SOFT, y1=PARAPET, step=0.36):
    k.box(x0, x1, y0, y1, 0, 0.04, "#2c2a29")
    for i in range(int((x1 - x0) / step)):
        k.cyl(round(x0 + step * (i + 0.5), 3), y0, 0.17, 0.095, round(y1 - y0, 2), LOGS[i * 7 % 5])


def _shopwin(k, x0, x1, y1=3.1, n=3, door=(), col="#9c968c"):
    """Vidriera con carpintería gris; 'door' = paños que son puerta."""
    k.box(x0, x1, 0.12, y1, 0, 0.05, col, "glass"); k.box(x0, x1, 0, 0.12, 0, 0.1, DARK); k.box(x0, x1, y1, y1 + 0.1, 0, 0.12, DARK)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        k.box(x - 0.04, x + 0.04, 0.1, y1, 0.02, 0.12, STEEL)
    for i in door:
        a, b = (x0 + (x1 - x0) * v / n for v in (i, i + 1))
        k.box(a, b, 2.25, 2.32, 0.02, 0.12, STEEL); k.box((a + b) / 2 - 0.03, (a + b) / 2 + 0.03, 0.1, 2.25, 0.02, 0.12, STEEL)


def _wall(k, ln, logs, canopy=2.0, pier=1.0):
    """Cuerpo de ladrillo: pilares, troncos entre logs[0] y logs[1], remate y alero de chapa gris."""
    k.box(0, logs[0], SOFT, PARAPET, 0, 0.32, BRICK, "brick"); k.box(logs[1], ln, SOFT, PARAPET, 0, 0.32, BRICK, "brick")
    k.box(-0.02, ln + 0.02, PARAPET, TOP, -0.3, 0.32, BRICK, "brick")
    _logs(k, *logs)
    for a, b in ((0, pier), (ln - pier, ln)):
        k.box(a, b, 0, SOFT, 0, 0.32, BRICK, "brick", True)
    k.box(pier, ln - pier, 0, SOFT - 0.4, 0, 0.03, "#45494d")
    if canopy:
        k.box(-0.1, ln + 0.1, 3.55, SOFT, 0, canopy, STEEL); k.box(0, ln, 3.5, 3.55, 0.05, canopy - 0.08, "#8b8680", "slats")


def _tuft(o, x, z, y, h, rnd):
    for i in range(6):
        a, w = i * 1.05 + rnd.random(), 0.05 * h + 0.02
        c, s, r = math.cos(a), math.sin(a), h * (0.25 + 0.35 * rnd.random())
        o.face([[x - s * w, y, z + c * w], [x + s * w, y, z - c * w], [x + c * r, y + h * (0.75 + 0.25 * rnd.random()), z + s * r]], GRASS[(i + int(a)) % 4])


def _leafy(o, x, z, y, h, r, rnd, n=26):
    """Mata de hojas sueltas alrededor de un tallo."""
    for i in range(n):
        a, t = i * 2.4, rnd.random()
        q, u = r * (0.35 + 0.65 * rnd.random()) * (1 - 0.45 * abs(2 * t - 0.8)), 0.09 + 0.05 * rnd.random()
        c, s, cx, cz, cy = math.cos(a), math.sin(a), x + q * math.cos(a), z + q * math.sin(a), y + h * t
        o.face([[cx - s * u, cy, cz + c * u], [cx - c * u, cy - u * 0.5, cz - s * u], [cx + s * u, cy, cz - c * u], [cx + c * u, cy + u, cz + s * u]], ("#9db072", "#b3c283", "#839c5a", "#c3cc98")[i % 4])


def _roofgarden(k, x0, x1, rnd):
    """Canteros de hierro oxidado del techo, con pastos y arbolitos flacos."""
    n = int((x1 - x0) / 3.4)
    for i in range(n):
        a = x0 + (x1 - x0) * i / n
        k.box(a + 0.2, a + 2.6, TOP, TOP + 0.3 + 0.12 * (i % 2), -1.1, -0.35, RUST)
        for j in range(3):
            _tuft(k, a + 0.5 + j * 0.8, -0.7, TOP + 0.3, 0.5 + 0.3 * rnd.random(), rnd)
        for j in range(2):
            x, h = a + 0.8 + j * 1.1, 1.3 + 0.9 * rnd.random()
            k.cyl(x, TOP + 0.3, -0.7, 0.02, h, "#6b5a45")
            _leafy(k, x, -0.7, TOP + 0.3 + h * 0.45, h * 0.6, 0.38, rnd, 14)


def _bridge(k, ln, y, beam, h, walk):
    """Pasarela de reticulado: viga de chapa y barandas en zigzag; con 'walk' se puede cruzar."""
    k.box(-0.9 if walk else 0, ln + 0.05, y - 0.2, y, -2.05, 0, "#8d9194", "metal", True)
    for z in (0.03, -2.05):
        a = 0.35 if walk and z < 0 else 0.0
        k.box(a, ln, y - beam, y + 0.12, z - 0.04, z + 0.04, STEEL); k.box(a, ln, y + h - 0.12, y + h, z - 0.06, z + 0.06, STEEL)
        n = round(ln / 1.5)
        for i in range(n):
            p, q = a + (ln - a) * i / n, a + (ln - a) * (i + 1) / n
            bar(k, p, y + 0.1, (p + q) / 2, y + h - 0.06, z, 0.1, STEEL); bar(k, (p + q) / 2, y + h - 0.06, q, y + 0.1, z, 0.1, STEEL)
        k.hit(a, ln, y, y + h, z - 0.06, z + 0.06)


def _table(o, x, z, y, guests, sit, gate, top=WHITE, chair=WHITE):
    """Mesa con dos sillas de caño enfrentadas sobre el eje x."""
    o.box(x - 0.4, x + 0.4, y + 0.72, y + 0.76, z - 0.38, z + 0.38, top)
    for a in (-0.36, 0.36):
        for b in (-0.34, 0.34):
            o.box(x + a - 0.02, x + a + 0.02, y, y + 0.72, z + b - 0.02, z + b + 0.02, chair)
    for s in (-1, 1):
        c = x + s * 0.72
        o.box(c - 0.21, c + 0.21, y + 0.43, y + 0.46, z - 0.21, z + 0.21, chair)
        for b in (-0.2, 0.2):
            o.box(c + s * 0.21 - 0.014, c + s * 0.21 + 0.014, y, y + 0.8, z + b - 0.014, z + b + 0.014, chair)
            o.box(c - s * 0.19 - 0.014, c - s * 0.19 + 0.014, y, y + 0.43, z + b - 0.014, z + b + 0.014, chair)
        for h in (0.6, 0.78):
            o.box(c + s * 0.21 - 0.014, c + s * 0.21 + 0.014, y + h - 0.02, y + h + 0.03, z - 0.2, z + 0.2, chair)
        if s in sit:
            look = [-s * v for v in o.r]
            guests.append([*o.w(x + s * 0.42, z), round(look[0], 3), round(look[1], 3), y, 0.46, *gate])
    o.hit(x - 0.93, x + 0.93, y, y + 0.8, z - 0.38, z + 0.38)


def _edge(o, pts, h, t, col, tex="concrete", solid=False):
    """Cordón a lo largo de un contorno cerrado."""
    for p, q in zip(pts, pts[1:] + pts[:1]):
        k = o.side(p, q); k.box(-t / 2, math.dist(p, q) + t / 2, 0, h, -t / 2, t / 2, col, tex, solid)


def _inside(p, pts):
    r = False
    for a, b in zip(pts, pts[1:] + pts[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
            r = not r
    return r


def _bed(o, pts, rnd, holes=()):
    """Cantero de borde curvo con pastos altos y flores amarillas."""
    o.slab(pts, 0.0, 0.14, "#6f6146", tex="dirt"); _edge(o, pts, 0.24, 0.2, "#d6d2c8")
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    z0, z1 = min(p[1] for p in pts), max(p[1] for p in pts)
    x = x0
    while x < x1:
        z = z0
        while z < z1:
            p = (x + rnd.random() * 0.4, z + rnd.random() * 0.4)
            if _inside(p, pts) and all(math.dist(p, c) > r for *c, r in holes):
                _tuft(o, *p, 0.12, 0.5 + 0.6 * rnd.random(), rnd)
                if rnd.random() < 0.3:
                    o.ball(p[0], 0.75, p[1], 0.07, "#e7b92f")
            z += 0.7
        x += 0.7


def _blade(o, p, d, y, r, name):
    """Cartel redondo a bandera: sale desde p en la dirección d."""
    k = o.side(p, (p[0] + d[0], p[1] + d[1]))
    k.box(0, 0.25, y - 0.03, y + 0.03, -0.03, 0.03, DARK)
    k.prof([(0.25 + r + r * math.cos(math.tau * i / 20), y + r * math.sin(math.tau * i / 20)) for i in range(20)], -0.06, 0.06, "#d9d9d5")
    for z, bk in ((0.075, False), (-0.075, True)):
        k.calco(0.25 + r, y, z, name, 2 * r, luz=0.6, back=bk)


def _machine(o, x, z):
    """Válvula antigua de hierro con volantes y caño alto."""
    c = "#7d8781"
    o.box(x - 0.9, x + 0.9, 0, 0.35, z - 0.7, z + 0.7, "#8b8a84", "concrete"); o.cyl(x, 0.35, z, 0.55, 0.45, c, "metal"); o.box(x - 0.75, x + 0.75, 0.8, 1.5, z - 0.45, z + 0.45, c, "metal")
    for a in (-0.4, 0.4):
        o.cyl(x + a, 1.5, z, 0.3, 0.12, "#8a6a55", "metal"); o.ball(x + a, 1.62, z, 0.24, "#8a6a55", "metal")
    o.cyl(x, 1.6, z, 0.07, 4.4, RUST, "metal")
    for y in (0.75, 1.4):
        o.box(x + 0.7, x + 1.15, y - 0.04, y + 0.04, z - 0.04, z + 0.04, "#4b4543")
        w = o.side((x + 1.15, z + 0.4), (x + 1.15, z - 0.4))
        for i in range(12):
            a, b = math.tau * i / 12, math.tau * (i + 1) / 12
            bar(w, 0.4 + 0.27 * math.cos(a), y + 0.27 * math.sin(a), 0.4 + 0.27 * math.cos(b), y + 0.27 * math.sin(b), 0, 0.05, "#4b4543")
        for a in (0, math.pi / 2):
            bar(w, 0.4 - 0.27 * math.cos(a), y - 0.27 * math.sin(a), 0.4 + 0.27 * math.cos(a), y + 0.27 * math.sin(a), 0, 0.035, "#4b4543")
    o.hit(x - 0.9, x + 0.9, 0, 1.6, z - 0.7, z + 0.7)


def estacion(_origin, _right) -> dict:
    o, guests, rnd = Obra((0, 0), (1, 0)), [], random.Random(1920)
    ne, se, nw, sw = (-29.03, 45.97), (-33.39, 58.21), (-53.5, 37.24), (-57.87, 49.49)      # cuerpo norte
    a, b, c = (-14.83, 75.11), (-28.82, 66.57), (-34.03, 75.11)                              # cuerpo sur
    # piso de ladrillo del patio, con vetas de adoquín gris
    o.slab([(-23.1, 42.1), (-7.4, 78), (-11.1, 87.9), (-14.6, 87.9), (-10.7, 77.7), a, b, c, (-36, 78.7), (-46, 61.7), (-48, 53), se, ne, nw, (-52.4, 33.0), (-31, 40.5), (-25.3, 41.9)], 0, 0.05, "#b9a49b", tex="pavers", scale=1.6)
    for q in ([(-17.6, 55.2), (-16.4, 58), (-23, 61.5), (-29.5, 62), (-36, 65.5), (-36.6, 64), (-29.5, 60), (-23.4, 59)], [(-10.6, 71), (-9.8, 72.8), (-15, 72.4), (-20.5, 67.4), (-24, 65), (-23.6, 64), (-20, 65.8), (-15.4, 70.9)]):
        o.slab(q, 0.05, 0.065, "#a9a8a4", tex="pavers", scale=1.6)
    # ---------------------------------------------------------------- cuerpo norte
    n = o.side(ne, nw)                                 # Azcuénaga
    _wall(n, 25.98, (0.5, 24.9), 1.9, 0.9)
    n.calco(14.6, 7.5, 0.35, "estacion", 14.0, luz=0.25); n.calco(2.6, 5.4, 0.36, "briskbox", 3.2, luz=0.6)
    _shopwin(n, 1.0, 2.7, n=1); n.calco(1.85, 1.75, 0.08, "portho_promo", 0.8, luz=0.4); n.calco(3.9, 2.3, 0.06, "portho", 1.9, luz=0.6)
    for x0, x1, m, dr in ((5.2, 10.4, 4, (0,)), (11.0, 14.6, 3, (2,)), (15.2, 19.4, 3, (0,))):
        _shopwin(n, x0, x1, n=m, door=dr, col="#c3c8c6")
    _shopwin(n, 20.4, 24.0, 2.6, 3, (2,)); n.calco(22.2, 3.06, 0.14, "feliz_viaje", 1.6, luz=0.7)
    n.prof([(24.6 + 0.3 * math.cos(math.tau * i / 16), 2.7 + 0.3 * math.sin(math.tau * i / 16)) for i in range(16)], 0, 0.1, "#6f97c4")
    for x0, x1 in ((0.6, 11.4), (13.0, 21.0)):         # canteros largos de la vereda, con baranda oxidada
        n.box(x0, x1, 0, 0.75, 3.0, 4.3, BRICK, "brick", True); n.box(x0 + 0.12, x1 - 0.12, 0.75, 0.78, 3.12, 4.18, "#6f6146", "dirt")
        for z in (3.05, 4.25):
            n.box(x0, x1, 1.0, 1.1, z - 0.05, z + 0.05, RUST)
            for i in range(int((x1 - x0) / 1.8) + 1):
                n.box(x0 + i * 1.8, x0 + i * 1.8 + 0.08, 0.75, 1.0, z - 0.04, z + 0.04, RUST)
        for i in range(int((x1 - x0) / 0.55)):
            _tuft(n, x0 + 0.35 + i * 0.55, 3.4 + 0.5 * rnd.random(), 0.76, 0.5 + 0.55 * rnd.random(), rnd)
    e = o.side(se, ne)                                 # frente al patio: Portho
    _wall(e, 12.99, (0.9, 12.3), 2.1, 1.1)
    _shopwin(e, 1.3, 11.7, n=8, door=(3, 4)); e.calco(10.6, 1.8, 0.14, "portho_promo", 0.8, luz=0.4)
    e.calco(1.1, 4.1, 2.16, "portho", 2.3, luz=0.9); e.calco(11.6, 4.1, 2.16, "portho", 2.5, luz=0.9)
    _blade(o, e.w(0.55, 0.32), e.f, 2.75, 0.33, "portho_disco"); _blade(o, n.w(0.45, 0.32), n.f, 2.75, 0.33, "portho_disco")
    gate = (-17.4, 57.4)
    for i, sit in enumerate(((1,), (), (-1, 1), (), (1,))):
        _table(e, 2.0 + i * 2.2, 1.35, 0.05, guests, sit, gate)
    for x, sit in ((2.4, (-1,)), (5.0, ())):
        _table(e, x, 3.3, 0.05, guests, sit, gate)
    for x in (1.25, 12.0):
        e.box(x - 0.2, x + 0.2, 0.05, 0.75, 0.45, 0.8, "#e9ebe8"); e.box(x - 0.21, x + 0.21, 0.75, 0.85, 0.44, 0.81, "#8fc046")
    s = o.side(sw, se)                                 # espalda, hacia el fondo del patio
    _wall(s, 25.98, (11.5, 24.9), 1.6, 1.0); _shopwin(s, 13.0, 24.4, n=7, door=(2,)); s.calco(18.6, 5.4, 0.36, "briskbox", 2.8, luz=0.5)
    # ---------------------------------------------------------------- cuerpo sur
    k = o.side(a, b)
    _wall(k, 16.39, (0.7, 15.6), 2.1, 0.9)
    k.calco(8.6, 7.5, 0.35, "estacion", 13.2, luz=0.25); k.calco(13.6, 5.2, 0.36, "briskbox", 3.2, luz=0.6)
    _shopwin(k, 1.3, 8.2, n=5, door=(3,)); _shopwin(k, 8.7, 15.3, n=5, door=(1,)); k.calco(13.4, 3.72, 2.14, "pisocompartido", 4.6, luz=0.95)
    for i, sit in enumerate(((), (1,), (-1,), (), (1, -1))):
        _table(k, 2.2 + i * 2.7, 1.3, 0.05, guests, sit, (-12.2, 65.0), "#3a3c3e", "#3a3c3e")
    w = o.side(b, c)
    _wall(w, 10.0, (0.8, 9.2), 0, 0.8); w.box(4.6, 6.0, DECK, DECK + 2.2, 0.2, 0.3, "#3a3d40", "door")
    ring = [k.w(8.6 + 5.2 * math.cos(math.tau * i / 24), -5.2 + 2.9 * math.sin(math.tau * i / 24)) for i in range(24)]
    big = [k.w(8.6 + 5.7 * math.cos(math.tau * i / 24), -5.2 + 3.4 * math.sin(math.tau * i / 24)) for i in range(24)]
    _prism(o, ring, 8.2, 9.9, "#7c8b92", "glass"); _prism(o, big, 9.9, 10.05, "#9b4b3c"); _prism(o, big, 10.05, 10.55, "#dcd8cf", "slats")
    for q, x0, x1 in ((n, 1, 25), (e, 1, 12.5), (k, 1, 15.6)):
        _roofgarden(q, x0, x1, rnd)
    # ---------------------------------------------------------------- pasarelas, ascensor, terraza y escalinata
    p = o.side(b, se)
    ln = math.dist(b, se)
    _bridge(p, ln, DECK, 0.85, 1.35, True); _bridge(p, ln, 7.25, 0.45, 1.5, False)
    for i in range(7):
        _tuft(p, 0.8 + i * 1.3, -0.3, DECK, 0.5, rnd)
    p.box(ln / 2 - 0.85, ln / 2 + 0.85, 6.95, 8.75, 0.08, 0.14, "#777c80", "metal")
    p.calco(ln / 2, 7.85, 0.16, "estacion_medalla", 1.45, luz=0.3)
    m = o.side((-36, 78.7), (-46, 61.7))               # edificio viejo del fondo
    lm = math.dist((-36, 78.7), (-46, 61.7))
    m.box(0, lm, 0, 7.2, -7, 0, BRICK, "brick", True); m.box(6.8, lm, 0, DECK, 0, 0.06, "#b5a898", "plaster"); m.box(-0.1, lm + 0.1, 7.2, 7.4, -7.1, 0.12, STEEL)
    _logs(m, 8.5, lm - 1, 4.2, 6.6)
    for x in (14.2, 15.9, 17.6):
        m.box(x - 0.1, x + 1.3, 0, 2.95, 0.06, 0.12, WHITE); m.box(x, x + 1.2, 0.05, 2.85, 0.12, 0.15, "#6b4436", "door")
    m.box(2.6, 4.6, DECK, DECK + 2.4, 0, 0.06, "#5b686e", "glass")
    p1, p2, p3 = p.w(0.3, -2.1), m.w(6.7, 3.2), m.w(6.7, 0)
    o.slab([p.w(0.3, -2.05), p2, p3, (-36, 78.7), c, b], DECK - 0.25, DECK, "#b9a49b", tex="pavers"); m.hit(0, 6.7, 0, DECK, 0, 10.2); m.hit(6.7, 7.1, 0, DECK, 3.2, 10.2)
    g = o.side(p1, p2)
    lg = math.dist(p1, p2)
    g.box(0, lg, 0, DECK, -0.3, 0, BRICK, "brick"); g.box(0, lg, DECK - 0.35, DECK + 0.05, -0.1, 0.06, STEEL); g.rail(0, lg, DECK, -0.05, STEEL)
    st = o.side(p2, p3)                                # escalinata clara, se sube caminando
    st.stairs(0, 3.2, 6.8, 0, DECK, 18, "#dcd6ca")
    for i in range(1, 6):
        st.hit(0, 3.2, 0, DECK * i / 6 - 0.25, 0, 6.8 * (1 - i / 6))
    st.rail(3.05, 3.15, DECK, 0.0, STEEL, solid=False)
    g.box(3.0, 5.2, 0, 10.6, 0.15, 2.35, "#8fa3ab", "glass", True)                        # ascensor vidriado
    for x in (3.0, 5.2):
        for z in (0.15, 2.35):
            g.box(x - 0.07, x + 0.07, 0, 10.7, z - 0.07, z + 0.07, STEEL)
    for y in (DECK, 7.1, 10.6):
        g.box(2.9, 5.3, y - 0.1, y + 0.1, 0.05, 2.45, STEEL)
    g.cyl(4.1, 10.7, 1.2, 0.04, 4.2, "#c9cccd", "metal")
    for i, col in enumerate(("#74acdf", "#f6f6f4", "#74acdf")):
        g.box(4.14, 5.7, 13.9 + i * 0.32, 14.22 + i * 0.32, 1.18, 1.22, col)
    for i, (x, z) in enumerate(((16.4, 2.4), (18.8, 2.4), (16.4, 4.4), (18.8, 4.4))):
        _table(m, x, z, 0.05, guests, (1,) if i % 2 else (), gate)
    # ---------------------------------------------------------------- canteros, máquina y cartel de vereda
    bed2 = [(-22.2, 45.4), (-19.9, 50.4), (-18.9, 53.4), (-19.8, 55.6), (-22.2, 56), (-24.2, 54), (-25.4, 50.5), (-25.2, 46.8), (-24, 45.1)]
    bed1 = [(-15.6, 61.4), (-13.8, 62.2), (-11.0, 68.4), (-11.1, 70.2), (-12.6, 70.8), (-15.2, 69.4), (-17.6, 66.6), (-18.2, 63.8), (-17.4, 61.9)]
    _bed(o, bed2, rnd, ((-21.6, 53.4, 1.5),)); _bed(o, bed1, rnd, ((-13.8, 67.2, 0.9),)); _machine(o, -21.6, 53.4)
    f = o.side((-26.4, 53.4), (-26.2, 47.0))
    f.rail(0, 6.4, 0, 0, DARK, 0.95)
    v = o.side((-19.6, 60.0), (-19.0, 59.2))
    for z, bk in ((0.03, False), (-0.03, True)):
        v.calco(0.5, 0.72, z, "portho_promo", 0.72, back=bk)
    v.box(0.1, 0.9, 0.15, 1.28, -0.02, 0.02, DARK); v.box(0, 1, 0, 0.12, -0.3, 0.3, DARK)
    # luces cálidas bajo los aleros y en el patio
    for q, xs in ((n, (4, 13, 22)), (e, (3, 10)), (k, (4, 12.5)), (s, (18.5,))):
        for x in xs:
            q.luz(x, 3.3, 1.3, 7.5, "#ffd9a0", 0.6, 0.3, 4.5)
    for x, z in ((-29.0, 61.5), (-36, 65.5), (-41.5, 62.0)):
        o.luz(x, 2.8, z, 8, "#ffd9a0", 0.75, 0.0, 6)
    return {"piezas": o.out(), "asientos": guests}


BLUE, BLUE2, BLUE3 = "#a3afc6", "#919db5", "#6d7991"


def betos(_origin, _right) -> dict:
    o, guests, rnd = Obra((0, 0), (1, 0)), [], random.Random(318)
    ne, nw, se, sw = (2.65, 101.4), (-3.15, 103.9), (3.55, 103.7), (-5.0, 107.7)
    k, e, w = o.side(ne, nw), o.side(se, ne), o.side(nw, sw)
    ln, le, lw = math.dist(ne, nw), math.dist(se, ne), math.dist(nw, sw)
    _prism(o, [ne, se, sw, nw], 0, 5.3, BLUE, "plaster")
    k.hit(0, ln, 0, 5.3, -2.4, 0); w.hit(0, lw, 0, 5.3, -5.5, 0)
    k.box(2.1, 5.0, 5.0, 6.25, -2.2, 0.1, BLUE, "plaster")              # paño central, más alto
    for q, x0, x1, y in ((k, -0.1, 2.1, 5.3), (k, 2.0, 5.1, 6.25), (k, 5.0, ln + 0.1, 5.3), (e, 0, le + 0.1, 5.3), (w, -0.1, lw, 5.3)):
        q.box(x0, x1, y - 0.12, y + 0.1, -0.2, 0.24, BLUE2, "plaster"); q.box(x0, x1, y - 0.75, y - 0.62, 0, 0.2, BLUE2, "plaster")
    for q, x0, x1 in ((k, 0, 2.3), (k, 4.8, ln), (e, 0, le), (w, 0, lw)):
        q.box(x0, x1, 0, 0.5, 0, 0.16, BLUE2, "plaster"); q.box(x0, x1, 0.5, 0.6, 0, 0.22, BLUE2, "plaster")
    for q, xs in ((k, (0, 2.1, 4.75, ln - 0.3)), (e, (0, le - 0.3)), (w, (0, 2.0, lw - 0.3))):
        for x in xs:
            q.box(x, x + 0.3, 0, 4.6, 0, 0.1, BLUE2, "plaster")
    # ventanales altos, puerta, alero con las letras y ventanitas
    for q, x0, x1 in ((k, 0.45, 1.95), (e, 0.45, le - 0.45)):
        q.box(x0, x1, 0.65, 3.5, 0.01, 0.05, "#5f6c74", "glass")
        for x in (x0, x1):
            q.box(x - 0.05, x + 0.05, 0.6, 3.55, 0, 0.1, DARK)
        for y in (0.65, 0.8, 0.95, 1.1, 3.5):
            q.box(x0, x1, y - 0.03, y + 0.03, 0.05, 0.08, "#8d949a" if y < 3 else DARK)
    k.calco(1.15, 4.05, 0.06, "betos_delivery", 1.35, luz=0.6)
    k.box(2.7, 4.5, 0.15, 2.75, 0.01, 0.05, "#59656c", "glass")
    for x in (2.7, 3.15, 3.6, 4.05, 4.5):
        k.box(x - 0.035, x + 0.035, 0.15, 2.75, 0.03, 0.12, "#7b7f80", "metal")
    for i in range(5):
        k.box(3.15, 4.05, 0.35 + i * 0.13, 0.4 + i * 0.13, 0.06, 0.09, "#9ba1a4")
    k.box(2.7, 4.5, 2.3, 2.37, 0.03, 0.12, "#7b7f80", "metal")
    k.box(2.35, 4.8, 2.95, 3.02, 0, 0.95, DARK); k.box(2.35, 4.8, 2.95, 3.12, 0.9, 0.95, DARK); k.calco(3.58, 3.36, 0.94, "betos_letras", 2.9, luz=0.95)
    for x0, x1, y0, y1 in ((3.2, 3.95, 3.85, 4.75), (3.2, 3.95, 5.35, 5.75)):
        k.box(x0 - 0.06, x1 + 0.06, y0 - 0.06, y1 + 0.06, 0.1, 0.13, BLUE3); k.box(x0, x1, y0, y1, 0.12, 0.15, "#3d464e", "glass")
    k.box(5.15, 5.95, 0.65, 3.9, 0.0, 0.03, BLUE3, "plaster"); k.calco(4.93, 1.85, 0.13, "pedidos", 0.28, luz=0.6)
    for x0, x1 in ((0.45, 1.85), (2.45, lw - 0.45)):
        w.box(x0, x1, 0.65, 3.9, 0.0, 0.03, BLUE3, "plaster")
    for x in (2.5, 4.72):
        k.box(x - 0.07, x + 0.07, 1.95, 2.3, 0.1, 0.22, "#d9dcdc"); k.luz(x, 2.2, 0.3, 5, "#ffe0b0", 0.6, 0.35, 5)
    # escalón con borde amarillo, macetones claros y pizarra
    k.box(2.2, 5.3, 0, 0.28, 0, 1.15, "#bdb6aa", "concrete", True); k.box(2.2, 5.3, 0.13, 0.29, 1.15, 1.2, "#e2b21f")
    k.box(5.3, 5.35, 0.13, 0.29, 0, 1.2, "#e2b21f")
    k.ramp(2.2, 5.3, 1.9, 1.15, 0, 0.28)
    v = o.side(k.w(4.75, 0.95), k.w(5.35, 0.75)); v.box(0, 0.64, 0.28, 1.45, -0.06, -0.01, WHITE); v.calco(0.32, 0.86, 0.0, "betos_pizarra", 0.64)

    def pot(x, z, col, h, r, y=0.14):
        o.cyl(x, y, z, r, h, col); o.cyl(x, y + h * 0.35, z, r * 1.12, h * 0.4, col)
        o.cyl(x, y + h, z, 0.03, 0.5, "#6b5a45")
        _leafy(o, x, z, y + h + 0.05, 0.75, 0.36, rnd)
        o.hit(x - r, x + r, 0, 1.2, z - r, z + r)
    for x in (2.35, 5.05):
        pot(*k.w(x, 0.4), "#c8c4ba", 0.6, 0.17, 0.28)
    # terraza: piso, baranda con bochas, postes negros y guirnaldas
    ter = [(2.45, 100.9), (0.75, 95.7), (-0.55, 95.7), (-3.0, 102.2), nw, ne]
    o.slab(ter, 0.0, 0.15, "#cbc3b6", tex="concrete")
    corners = [ter[3], ter[2], ter[1], ter[0]]
    for i, (p, q) in enumerate(zip(corners, corners[1:])):
        f = o.side(p, q); d = math.dist(p, q); x0 = 1.5 if i == 0 else 0.0
        f.box(x0, d, 1.04, 1.09, -0.025, 0.025, DARK); f.box(x0, d, 0.88, 0.92, -0.02, 0.02, DARK); f.box(x0, d, 0.25, 0.29, -0.02, 0.02, DARK); f.hit(x0, d, 0, 0.97, -0.04, 0.04)
        m = max(2, round((d - x0) / 0.42))
        for j in range(m + 1):
            x = x0 + (d - x0) * j / m
            f.box(x - 0.014, x + 0.014, 0, 1.07, -0.014, 0.014, DARK)
            if j % 2:
                f.ball(x, 0.58, 0, 0.055, DARK)
    from obras_papanato import _string
    mid = [(-2.05, 99.7), (1.75, 98.75)]
    posts = [corners[0], mid[0], corners[1], corners[2], mid[1], corners[3]]
    for x, z in posts:
        o.box(x - 0.045, x + 0.045, 0, 3.1, z - 0.045, z + 0.045, "#1f2124", "plain", True)
    for p, q in ((0, 5), (1, 4), (0, 4), (1, 5), (2, 4), (3, 1)):
        _string(o, (posts[p][0], 3.05, posts[p][1]), (posts[q][0], 3.05, posts[q][1]), 0.22, 4)
    g = o.side((2.1, 98.3), (-3.7, 100.8))
    for x, z, sit in ((1.75, -0.6, (1,)), (3.7, -0.75, ()), (2.55, 0.75, (-1, 1)), (1.6, -2.0, ())):
        _table(g, x, z, 0.14, guests, sit, (-4.0, 101.3), "#26282b", "#26282b")
    for p in ((1.55, 99.2), (0.95, 97.5), (-1.1, 98.2), (0.1, 98.95), (0.0, 96.3)):
        pot(*p, "#1f2023", 0.55, 0.19)
    # cordón amarillo de la punta
    for run in ([(-6.0, 102), (-3.3, 95), (-1.1, 89.1), (-0.45, 88.55), (0.25, 89.1), (2.7, 95), (5.7, 102)],):
        for p, q in zip(run, run[1:]):
            f = o.side(p, q); f.box(0, math.dist(p, q), 0, YELLOW_H, -0.14, 0.02, "#e0ad22")
    return {"piezas": o.out(), "asientos": guests}


YELLOW_H = 0.17                                         # apenas por encima del cordón
