"""Valkiria (Goycoechea 1399, esquina Alfonsina Storni), salón de fiestas: por fuera y por dentro (decisión 99).

Distribución: el GLB del usuario (maqueta/Valkiria.glb), usado como plano. Aspecto: fotos del usuario (frente de piedra con arcos, pedregullo,
guirnaldas, piso de cemento, sillas con funda y moño lila). Medidas estimadas. Del GLB sólo se dibuja el cartel.
Ejes, en metros: x a la derecha desde la medianera con Auto Express, z hacia la avenida (0 = cerco), y arriba.
"""
from __future__ import annotations

import math

from shapely.geometry import Polygon
from shapely.ops import triangulate

import modelo
from malla import Malla
from obras import Obra
from obras_yrigoyen import bars

GLB = "Valkiria.glb"
S0, S1 = 195.1, 222.0
W, FONDO = 26.9, -27.0                       # cerco
F, A = 0.30, 0.78                            # pisos: salón y casona
TECHO = 3.6                                  # cielorraso
SX0, SX1, SZ0, SZ1 = 12.4, 25.8, -25.6, -13.2      # salón por fuera
DX = 16.1                                    # pared que separa el salón del vestíbulo
CX0, CX1, CZ0, CZ1 = 0.9, 11.9, -23.4, -16.4       # casona
IZ = -18.6                                   # pared de atrás de la recova
T = 0.25
NARANJA, OCRE, BLANCO, MARFIL = "#dd7635", "#d8923c", "#fdfbf5", "#e6e0d2"
HIERRO, MADERA, MADERA2, CEMENTO = "#26292c", "#7d4e35", "#94603f", "#ddd2c0"
PIEDRA, TELA, LILA, CALIDA, LED = "#c9b49a", "#f3f0ec", "#b98fd6", "#ffcf8a", "#8a6bff"
MESAS = [(18.0, -15.2), (21.1, -15.2), (18.0, -18.35), (21.1, -18.35), (24.1, -18.35)]
PALMERAS = [(3.0, -3.0), (9.6, -2.4), (16.2, -1.9), (1.8, -11.0), (26.0, -8.3), (4.2, -25.4), (9.6, -25.4)]
POSTES = [(20.4, -3.4), (13.4, -5.2), (6.0, -6.2), (2.2, -13.6), (12.1, -10.6)]


# ---------------------------------------------------------------- piezas

def muro(o, x0, x1, y0, y1, z0, z1, col, tex="plaster", vanos=(), solido=True):
    """Pared recta a lo largo de x con vanos (x0, x1, y0, y1)."""
    x = x0
    for a, b, ya, yb in sorted(vanos):
        if a > x:
            o.box(x, a, y0, y1, z0, z1, col, tex, solido)
        if ya > y0:
            o.box(a, b, y0, ya, z0, z1, col, tex, solido)
        if yb < y1:
            o.box(a, b, yb, y1, z0, z1, col, tex, solido)
        x = b
    if x < x1:
        o.box(x, x1, y0, y1, z0, z1, col, tex, solido)


def lado(k, x, za, zb):
    """Obra para una pared a lo largo de z: su x va de za hacia zb (za > zb) y su z mira hacia la derecha."""
    return k.side((x, za), (x, zb))


def marco(o, a, b, y0, y1, z, col=MADERA, t=0.11, sale=0.07, tex="slats"):
    """Marco de puerta o ventana, con espesor, que sobresale de las dos caras de una pared centrada en z."""
    e = T / 2 + sale
    o.box(a - t, a, y0, y1 + t, z - e, z + e, col, tex)
    o.box(b, b + t, y0, y1 + t, z - e, z + e, col, tex)
    o.box(a, b, y1, y1 + t, z - e, z + e, col, tex)


def hoja(o, ancho, alto, y, col=MADERA, vidrio=False):
    """Hoja de puerta de 0 a `ancho` en su propia obra: tablero con bastidor y picaporte, de los dos lados."""
    if vidrio:
        for q in ((0, 0.1, 0, alto), (ancho - 0.1, ancho, 0, alto), (0.1, ancho - 0.1, 0, 0.3), (0.1, ancho - 0.1, alto - 0.1, alto), (0.1, ancho - 0.1, 1.1, 1.16)):
            o.box(q[0], q[1], y + q[2], y + q[3], -0.025, 0.025, col, "metal")
    else:
        o.box(0, ancho, y, y + alto, -0.02, 0.02, col, "slats")
        for y0, y1 in ((0.15, 0.85), (1.05, alto - 0.15)):
            for s in (-1, 1):
                z = sorted((s * 0.02, s * 0.045))
                o.box(0.1, ancho - 0.1, y + y0, y + y1, *z, MADERA2, "slats")
    for s in (-1, 1):
        o.box(ancho - 0.17, ancho - 0.05, y + 1.0, y + 1.03, *sorted((s * 0.04, s * 0.09)), "#b9a26a", "metal")
    o.hit(0, ancho, y, y + alto, -0.03, 0.03)


def abierta(k, x, z, giro, ancho, alto, y, **q):
    """Hoja con la bisagra en (x, z); giro en grados desde +x, hacia el fondo."""
    a = math.radians(giro)
    hoja(k.side((x, z), (x + math.cos(a) * ancho, z - math.sin(a) * ancho)), ancho, alto, y, **q)


def reja(o, a, b, y0, y1, z):
    """Reja de ventana con volutas arriba, como la de la foto."""
    bars(o, a, b, y0, y1, z, HIERRO, 0.14, 0.03)
    for y in (y0 + 0.08, (y0 + y1) / 2, y1 - 0.08):
        o.box(a, b, y - 0.02, y + 0.02, z - 0.025, z + 0.025, HIERRO, "metal")
    n = 9
    for i in range(n):
        p = [(a + (b - a) * (i + j) / n, y1 + 0.30 * math.sin(math.pi * (i + j) / n)) for j in (0, 1)]
        ln = math.dist(*p)
        o.box((p[0][0] + p[1][0] - ln) / 2, (p[0][0] + p[1][0] + ln) / 2, (p[0][1] + p[1][1]) / 2 - 0.02, (p[0][1] + p[1][1]) / 2 + 0.02, z - 0.02, z + 0.02, HIERRO, "metal",
              gz=math.degrees(math.atan2(p[1][1] - p[0][1], p[1][0] - p[0][0])))


def silla(c: Malla, x, z, giro, y=F):
    """Silla de fiesta con funda hasta el piso y moño; mira hacia +z antes de girar."""
    c.en(x, y, z, giro)
    def anillo(w, f, b, y, pliegue=0.0):
        q = []
        for i in range(20):
            t = math.tau * i / 20
            s, r = math.cos(t), math.sin(t)
            m = 1.0 / max(abs(s), abs(r)) ** 0.75
            e = 1.0 + pliegue * (1 if i % 2 else -1)
            q.append((s * m * w * e, y, (b + f) / 2 + r * m * (f - b) / 2 * e))
        return q
    c.anillos([anillo(0.23, 0.24, -0.27, 0.0, 0.05), anillo(0.215, 0.225, -0.25, 0.25, 0.03), anillo(0.205, 0.215, -0.235, 0.44), anillo(0.19, 0.20, -0.23, 0.475)], TELA)
    c.anillos([anillo(0.205, -0.15, -0.25, 0.44), anillo(0.20, -0.19, -0.27, 0.75), anillo(0.185, -0.21, -0.285, 0.93), anillo(0.13, -0.225, -0.285, 0.985)], TELA)
    c.anillos([anillo(0.212, -0.155, -0.272, 0.62), anillo(0.21, -0.165, -0.28, 0.71)], LILA, tapa=False)
    for s in (-1, 1):                                    # moño atrás: dos lazos y dos puntas
        c._add([[(0, 0.67, -0.30), (s * 0.15, 0.75, -0.33), (s * 0.16, 0.61, -0.33)], [(0, 0.66, -0.30), (s * 0.03, 0.42, -0.31), (s * 0.10, 0.44, -0.31)]], LILA, "plain", None, True)
    c.caja(-0.025, 0.025, 0.64, 0.70, -0.325, -0.28, "#a77cc8")


def mesa(c: Malla, k, x, z, sillas=7, y=F):
    """Mesa redonda de 1,6 m con mantel que cae en pliegues, camino lila, platos, copas y centro de flores."""
    c.en(x, y, z)
    n = 32
    def falda(r, y, onda):
        return [((r + onda * math.cos(math.pi * i)) * math.cos(math.tau * i / n), y, (r + onda * math.cos(math.pi * i)) * math.sin(math.tau * i / n)) for i in range(n)]
    c.anillos([falda(0.88, 0.02, 0.045), falda(0.84, 0.35, 0.03), falda(0.81, 0.68, 0.012), falda(0.80, 0.745, 0.0), falda(0.78, 0.76, 0.0)], TELA)
    c.torno([(0.42, 0.761), (0.41, 0.768)], LILA, n=16)
    c.torno([(0.10, 0.768), (0.05, 0.80), (0.035, 0.95), (0.09, 1.08)], "#d9dde2", "metal", 8)
    for i in range(9):                                   # ramo
        a, r = i * 2.4, 0.13 * math.sqrt(i / 9)
        c.bola(r * math.cos(a), 1.15 - r * 0.6, r * math.sin(a), 0.07, ("#f4eef6", "#c9a3df", "#e6b8cf")[i % 3], n=5, m=3)
    for i in range(sillas):
        a = math.tau * i / sillas + 0.3
        px, pz = 0.6 * math.cos(a), 0.6 * math.sin(a)
        c.torno([(0.085, 0.762), (0.135, 0.778)], "#fbfaf7", n=10, x=px, z=pz)
        qx, qz = 0.5 * math.cos(a + 0.32), 0.5 * math.sin(a + 0.32)
        c.torno([(0.03, 0.765), (0.008, 0.775), (0.008, 0.86), (0.034, 0.90), (0.03, 0.96)], "#cfdbe2", "metal", 5, x=qx, z=qz)
    for i in range(sillas):
        a = math.tau * i / sillas + 0.3
        silla(c, x + 1.02 * math.cos(a), z + 1.02 * math.sin(a), math.degrees(a) + 90, y)
    for giro in (0, 45, 90, 135):                        # octógono un poco más chico que las sillas: así se pasa entre mesas
        k.hit(x - 1.0, x + 1.0, y, y + 1.0, z - 0.415, z + 0.415, gy=giro)


def banqueta(c: Malla, k, x, z, y=F):
    c.en(x, y, z)
    c.torno([(0.17, 0.0), (0.17, 0.02), (0.03, 0.04), (0.03, 0.68)], "#8d9298", "metal", 8)
    c.torno([(0.15, 0.66), (0.18, 0.69), (0.18, 0.75), (0.15, 0.78)], "#33231c", n=10)
    c.torno([(0.13, 0.28), (0.13, 0.30)], "#8d9298", "metal", 8)
    k.hit(x - 0.15, x + 0.15, y, y + 0.78, z - 0.15, z + 0.15)


def botella(c: Malla, x, y, z, i):
    c.en(x, y, z)
    h = (0.0, 0.03, -0.02, 0.05)[i % 4]
    c.torno([(0.038, 0.0), (0.038, 0.17 + h), (0.013, 0.22 + h), (0.013, 0.29 + h)], ("#2f5a34", "#b5792c", "#dfe6e8", "#6e2020", "#28456e", "#c9b45a")[(i * 5) % 6], "metal", 6)


def parlante(c: Malla, k, x, z, giro, y=F):
    """Columna: grave abajo, medio y bocina arriba, con sus conos."""
    c.en(x, y, z, giro)
    for y0, y1, w in ((0.0, 0.72, 0.30), (0.74, 1.62, 0.25)):
        c.caja(-w, w, y0, y1, -0.27, 0.25, "#1b1c1f"); c.caja(-w + 0.03, w - 0.03, y0 + 0.03, y1 - 0.03, 0.25, 0.26, "#2b2d31", "metal")
    for cy, r in ((0.36, 0.24), (1.03, 0.19), (1.42, 0.08)):
        for r0, r1, z0, z1, col in ((r, r * 0.86, 0.262, 0.285, "#4a4d53"), (r * 0.86, r * 0.3, 0.283, 0.265, "#101113"), (r * 0.3, 0.001, 0.266, 0.29, "#5b5f66")):
            p = [[(q * math.cos(math.tau * i / 12), cy + q * math.sin(math.tau * i / 12), w) for i in range(12)] for q, w in ((r0, z0), (r1, z1))]
            for i in range(12):
                j = (i + 1) % 12
                c._add([[p[0][i], p[0][j], p[1][j]], [p[0][i], p[1][j], p[1][i]]], col, "plain", (0, cy, -1))
    k.hit(x - 0.3, x + 0.3, y, y + 1.62, z - 0.3, z + 0.3)


def lucecitas(c: Malla, largo, alto, y, n):
    """Cortina de luces con tul sobre una pared (x de 0 a largo, z hacia adentro)."""
    filas = [[(largo * i / 28, y + alto * (1 - j), 0.08 + 0.025 * math.cos(math.pi * i)) for i in range(29)] for j in (0, 1)]
    return filas, [(largo * (i + 0.5) / n, y + alto * (0.94 - 0.115 * j - 0.03 * (i % 2)), 0.13) for i in range(n) for j in range(8)]


# ---------------------------------------------------------------- armado

def armar(q) -> None:
    k = q.eje_ne(S0, S1, 9.0)[2]
    cerca = Obra(k.o, k.r, {})                           # sólo se dibuja a menos de 90 m (Detalle.near)
    c = Malla()
    _suelo(q, k, c)
    _cerco(k, cerca)
    _jardin(q, k, c)
    _salon(k, cerca)
    _casona(k, cerca, c)
    _fiesta(k, cerca, c)
    _luces(k)
    c.a(cerca)
    q.bag.update({("valkiria", i): dict(o, cerca=1) for i, o in enumerate(cerca.out())})


def _suelo(q, k, c) -> None:
    def pol(t, pts):
        q.suelo.append({"k": t, "tras_vereda": True, "borde": None, "p": [k.w(*p) for p in pts]})
    # el pedregullo entra desde la vereda de la esquina, pasa frente a la galería y termina en patio delante de los arcos
    camino = [(20.9, 2.2), (28.2, 2.2), (28.2, -6.2), (25.6, -8.0), (22.0, -9.3), (12.6, -10.2), (12.3, -13.6), (12.3, CZ1), (5.4, CZ1), (4.9, -13.4), (6.6, -10.9), (10.4, -9.0), (15.4, -6.6), (19.0, -3.6)]
    pol("gravel", camino)
    # piedritas: una lámina 3 cm arriba del suelo, por debajo de la vereda
    for t in triangulate(Polygon(camino)):
        if Polygon(camino).contains(t.representative_point()):
            c._add([[(x, 0.03, z) for x, z in list(t.exterior.coords)[:3]]], "#efe6d6", "pedregullo", (t.centroid.x, -5, t.centroid.y))
    q.suelo_ne(S0 - 0.1, S1 + 0.9, 8.3, 9.0 - FONDO + 0.3, "green")


def _cerco(k, cerca) -> None:
    def tramo(o, ln):
        n = max(1, round(ln / 2.9))
        o.box(0, ln, 0, 0.66, -0.13, 0.13, MARFIL, "plaster"); o.box(0, ln, 0.66, 0.73, -0.17, 0.17, "#d9d2c4", "concrete")
        o.hit(0, ln, 0, 1.9, -0.13, 0.13)
        g = cerca.side(*o.tag)
        for i in range(n):
            a, b = ln * i / n + 0.22, ln * (i + 1) / n - 0.22
            bars(g, a, b, 0.73, 1.72, 0.0, HIERRO, 0.16, 0.028)
            for y in (0.86, 1.56):
                g.box(a, b, y - 0.02, y + 0.02, -0.02, 0.02, HIERRO, "metal")
        for i in range(n + 1):
            pilar(o, ln * i / n)
    def pilar(o, x, w=0.2, h=1.8):
        o.box(x - w, x + w, 0, h, -w, w, MARFIL, "plaster")
        o.box(x - w - 0.05, x + w + 0.05, h, h + 0.08, -w - 0.05, w + 0.05, "#d9d2c4", "concrete")
        for d in ([(-w, -w), (w, -w)], [(w, -w), (w, w)], [(w, w), (-w, w)], [(-w, w), (-w, -w)]):
            o.face([(x + d[0][0], h + 0.08, d[0][1]), (x + d[1][0], h + 0.08, d[1][1]), (x, h + 0.26, 0)], "#d9d2c4", "concrete")
    x1 = W - 0.5                                         # Storni no es del todo perpendicular: el fondo queda medio metro más angosto
    for a, b in (((0.13, 0), (20.6, 0)), ((W, -5.6), (x1, FONDO)), ((x1, FONDO), (0.13, FONDO)), ((0.13, FONDO), (0.13, 0))):
        tramo(k.side(a, b), math.dist(a, b))
    # portón de la esquina, abierto
    for x, z, giro in ((20.6, 0.0, 62.0), (W, -5.6, 152.0)):
        o = k.side((x, z), (x + 1, z))
        pilar(o, 0.0, 0.3, 2.15); o.hit(-0.3, 0.3, 0, 2.2, -0.3, 0.3)
        a = math.radians(giro)
        g = cerca.side((x, z), (x + 2.7 * math.cos(a), z - 2.7 * math.sin(a)))
        bars(g, 0.35, 2.7, 0.12, 1.85, 0.0, HIERRO, 0.17, 0.032)
        for y in (0.16, 0.95, 1.8):
            g.box(0.33, 2.72, y - 0.03, y + 0.03, -0.025, 0.025, HIERRO, "metal")
        g.hit(0.33, 2.72, 0, 1.9, -0.05, 0.05)


def _jardin(q, k, c) -> None:
    for x, z in PALMERAS:
        q.trees.append((*k.w(x, z), "palma_vestida"))
    for x, z in ((6.4, -1.2), (12.8, -1.1), (18.6, -1.2), (1.2, -6.6), (1.2, -19.5), (25.4, -11.6)):
        q.trees.append((*k.w(x, z), "santarita"))
    for x, z in ((14.2, -9.7), (16.4, -9.7), (18.6, -9.6), (20.8, -9.6), (3.9, -15.6), (2.6, -15.7), (1.5, -15.5), (4.4, -1.1), (15.0, -1.0), (1.1, -8.8), (8.05, -15.9), (12.1, -15.6)):
        q.trees.append((*k.w(x, z), "bush"))
    for x, z in ((10.9, -1.0), (1.2, -4.4)):
        q.trees.append((*k.w(x, z), "cortadera"))
    # maceta larga de la foto, a la izquierda de los arcos
    k.box(4.0, 5.1, 0, 0.42, -15.2, -14.8, "#dcd5c6", "concrete", True)
    # juegos de puffs blancos con mesita
    for x, z, g in ((4.6, -6.4, 15), (9.4, -5.6, -20), (3.4, -11.6, 40), (13.2, -3.2, 10)):
        c.en(x, 0, z, g)
        c.caja(-0.4, 0.4, 0.38, 0.44, -0.4, 0.4, MADERA2, "slats"); c.torno([(0.05, 0.0), (0.05, 0.38)], HIERRO, "metal", 6)
        for a, b in ((-0.95, 0), (0.95, 0), (0, 0.95)):
            c.anillos([[(a + s * e, y, b + t * e) for s, t in ((-1, -0.8), (-0.8, -1), (0.8, -1), (1, -0.8), (1, 0.8), (0.8, 1), (-0.8, 1), (-1, 0.8))] for e, y in ((0.27, 0.0), (0.29, 0.05), (0.29, 0.38), (0.26, 0.44))], "#f1eee8")
        a = math.radians(g)
        for u, v in ((0, 0), (-0.95, 0), (0.95, 0), (0, 0.95)):
            px, pz = x + u * math.cos(a) - v * math.sin(a), z + u * math.sin(a) + v * math.cos(a)
            k.hit(px - 0.28, px + 0.28, 0, 0.44, pz - 0.28, pz + 0.28)
    # guirnaldas
    c.en()
    for x, z in POSTES:
        c.torno([(0.07, 0.0), (0.06, 3.5)], MADERA2, "bark", 6, x=x, z=z); k.hit(x - 0.08, x + 0.08, 0, 3.5, z - 0.08, z + 0.08)
    puntas = [(x, 3.45, z) for x, z in POSTES]
    for a, b in ((puntas[0], puntas[1]), (puntas[1], puntas[2]), (puntas[2], puntas[3]), (puntas[3], (5.2, 3.55, CZ1 + 0.1)), (puntas[1], puntas[4]), (puntas[4], (11.7, 3.55, CZ1 + 0.1)), (puntas[0], (22.6, 3.35, -10.4)), (puntas[4], puntas[2])):
        ln = math.dist(a, b)
        n = max(4, round(ln / 1.1))
        p = [tuple(a[j] + (b[j] - a[j]) * i / n - (0.075 * ln * 4 * (i / n) * (1 - i / n) if j == 1 else 0) for j in range(3)) for i in range(n + 1)]
        for u, v in zip(p, p[1:]):
            c.tubo(u, v, 0.018, "#1d1d1f", "plain", 3)
        for i, (x, y, z) in enumerate(p[1:-1]):
            c.torno([(0.02, y - 0.09), (0.02, y)], "#1d1d1f", n=5, x=x, z=z); c.bola(x, y - 0.14, z, 0.055, "#ffe2a8", "luz", 7, 5)
            k.luz(x, y - 0.14, z, 4.2 if i % 3 == 1 else 1.0, CALIDA, 0.6 if i % 3 == 1 else 0.05, 0.2)


def _salon(k, cerca) -> None:
    """Galpón naranja: paredes con sus vanos, techo de chapa, galería al frente; por dentro blanco, con piso de cemento."""
    zf = SZ1 - T / 2
    alto = 4.6
    frente = [(12.95, 15.85, 1.05, 2.9), (18.2, 21.9, 1.05, 2.9), (23.0, 25.0, F, 2.75)]
    muro(k, SX0, SX1, 0, alto, SZ1 - T, SZ1, NARANJA, vanos=frente)
    muro(k, SX0, SX1, 0, alto, SZ0, SZ0 + T, NARANJA)
    izq = lado(k, SX0 + T / 2, SZ1 - T, SZ0 + T)         # x de esta obra = metros hacia el fondo desde la cara de adentro del frente
    muro(izq, 0, SZ1 - SZ0 - 2 * T, 0, alto, -T / 2, T / 2, NARANJA, vanos=[(0.45, 2.45, F, 2.75), (7.2, 8.6, F, 2.95)])
    der = lado(k, SX1 - T / 2, SZ1 - T, SZ0 + T)
    largo = SZ1 - SZ0 - 2 * T
    muro(der, 0, largo, 0, alto, -T / 2, T / 2, NARANJA)
    # frontones y techo de chapa a dos aguas
    cx, cum, al = (SX0 + SX1) / 2, 7.0, 0.35
    for z0, z1 in ((SZ1 - T, SZ1), (SZ0, SZ0 + T)):
        k.prof([(SX0, alto), (SX1, alto), (cx, cum - 0.05)], z0, z1, NARANJA, "plaster")
    p = (cum - alto) / (SX1 - cx)
    for s in (-1, 1):
        xe, ye = cx + s * (SX1 - cx + al), alto - al * p
        for dy, col in ((0.06, "#83868a"), (0.0, "#5a5d60")):
            k.face([(cx, cum + dy, SZ1 + al), (xe, ye + dy, SZ1 + al), (xe, ye + dy, SZ0 - al), (cx, cum + dy, SZ0 - al)], col, "corrugated")
        k.face([(cx, cum + 0.07, SZ1 + al), (xe, ye + 0.07, SZ1 + al), (xe, ye - 0.14, SZ1 + al), (cx, cum - 0.14, SZ1 + al)], "#55585b", "metal")
        k.box(xe - 0.06, xe + 0.06, ye - 0.1, ye + 0.03, SZ0 - al, SZ1 + al, "#6e7276", "metal")
    k.box(cx - 0.2, cx + 0.2, cum + 0.02, cum + 0.09, SZ0 - al, SZ1 + al, "#6e7276", "metal")
    k.box(SX0 - 0.02, SX1 + 0.02, 0, 0.28, SZ1, SZ1 + 0.03, "#a9552a", "plaster")
    k.hit(SX0, SX1, TECHO, 6.0, SZ0, SZ1)
    # el cartel es el del modelo del usuario, más grande
    e = 1.55
    modelo.poner(k, GLB, (cx - 7.5 * e, 5.45 - 5.9 * e, SZ1 + 0.03 - 0.6 * e), {"Hierro negro": "metal"}, escala=(e, e, e), colores={"Hierro negro": (30, 30, 32)},
                 filtro=lambda n, m, t: _dos_caras(t) if n.startswith("09_") else None)
    # aberturas del frente: marco negro con parantes; los vidrios no se dibujan pero chocan
    for a, b, y0, y1 in frente:
        marco(k, a, b, y0, y1, zf, HIERRO, 0.07, 0.05, "metal")
        if y0 > F:
            k.box(a - 0.1, b + 0.1, y0 - 0.07, y0, SZ1 - T - 0.06, SZ1 + 0.1, "#d9d2c4", "concrete")
            for i in range(1, 3):
                x = a + (b - a) * i / 3
                k.box(x - 0.03, x + 0.03, y0, y1, zf - 0.04, zf + 0.04, HIERRO, "metal")
            k.box(a, b, 2.25, 2.3, zf - 0.04, zf + 0.04, HIERRO, "metal")
            k.hit(a, b, y0, y1, zf - 0.06, zf + 0.06)
    abierta(k, 23.03, SZ1 - T, 97, 0.95, 2.4, F, vidrio=True, col=HIERRO); abierta(k, 24.97, SZ1 - T, 83, 0.95, 2.4, F, vidrio=True, col=HIERRO)
    marco(izq, 0.45, 2.45, F, 2.75, 0.0, HIERRO, 0.07, 0.05, "metal")
    marco(izq, 7.2, 8.6, F + 0.1, 2.95, 0.0)
    # piso de cemento con juntas y paredes blancas con zócalo oscuro
    x0, x1, z0, z1 = SX0 + T, SX1 - T, SZ0 + T, SZ1 - T
    k.box(x0, x1, 0.1, F, z0, z1, CEMENTO, "concrete"); k.hit(SX0, SX1, 0, F, SZ0, SZ1)
    for x in (19.2, 22.4):
        cerca.box(x - 0.012, x + 0.012, F, F + 0.004, z0, z1, "#6f6459")
    for z in (-16.8, -20.0, -23.0):
        cerca.box(DX, x1, F, F + 0.004, z - 0.012, z + 0.012, "#6f6459")
    k.box(x0, x1, TECHO, TECHO + 0.05, z0, z1, BLANCO)
    for i in range(1, 21):                                # placas del cielorraso
        if i < 21:
            cerca.box(x0 + 0.62 * i - 0.012, x0 + 0.62 * i + 0.012, TECHO - 0.012, TECHO, z0, z1, "#b9b7b3")
        if i < 10:
            cerca.box(x0, x1, TECHO - 0.012, TECHO, z0 + 1.22 * i - 0.012, z0 + 1.22 * i + 0.012, "#b9b7b3")
    def blanca(o, a, b, vanos=(), s=1, z0=0.0):
        """Forro blanco y zócalo a T/2 del eje de la pared (z0); s = hacia qué lado mira."""
        tira = lambda e: sorted((z0 + s * T / 2, z0 + s * (T / 2 + e)))
        zz = tira(0.02)
        muro(o, a, b, F, TECHO, *zz, BLANCO, vanos=vanos, solido=False)
        x = a
        for v in sorted(vanos):
            if v[2] <= F + 0.11:
                o.box(x, v[0] - 0.1, F, F + 0.12, *tira(0.045), MADERA, "slats"); x = v[1] + 0.1
        o.box(x, b, F, F + 0.12, *tira(0.045), MADERA, "slats")
    blanca(k, x0, x1, frente, -1, zf); blanca(k, x0, x1, (), 1, SZ0 + T / 2)
    blanca(izq, 0, largo, [(0.45, 2.45, F, 2.75), (7.2, 8.6, F, 2.95)], 1); blanca(der, 0, largo, (), -1)
    # tabique del vestíbulo, con abertura ancha y la puerta de madera del pasillo; cuarto cerrado al medio
    tab = lado(k, DX + 0.075, SZ1 - T, SZ0 + T)
    vt = [(0.35, 2.55, F, 2.8), (7.35, 8.45, F, 2.45)]
    muro(tab, 0, largo, F, TECHO, -0.075, 0.075, BLANCO, vanos=vt)
    for s in (-1, 1):
        for a, b in ((0, 0.25), (2.65, 7.25), (8.55, largo)):
            tab.box(a, b, F, F + 0.12, *sorted((s * 0.075, s * 0.1)), MADERA, "slats")
    for a, b, y0, y1 in vt:
        t = 0.1
        for u, v, w, h in ((a - t, a, y0, y1 + t), (b, b + t, y0, y1 + t), (a, b, y1, y1 + t)):
            tab.box(u, v, w, h, -0.12, 0.12, MADERA, "slats")
    abierta(k, DX + 0.02, SZ1 - T - 8.45, 182, 1.05, 2.1, F)
    for z in (-16.45, -20.35, -22.55):
        k.box(x0, DX, F, TECHO, z - 0.075, z + 0.075, BLANCO, "plaster", True)
    # galería de chapa
    gz, y0 = SZ1 + 2.8, F + 0.06
    k.box(SX0, SX1 + 0.1, 0, y0, SZ1, gz, "#b3a899", "concrete", True)
    for i in range(6):
        x = SX0 + 0.1 + (SX1 - SX0 - 0.1) * i / 5
        k.box(x - 0.05, x + 0.05, y0, 3.2, gz - 0.15, gz - 0.05, HIERRO, "metal", True); k.box(x - 0.04, x + 0.04, 3.25, 3.35, SZ1, gz, HIERRO, "metal", gx=0)
    for dy, col in ((0.0, "#5a5d60"), (0.05, "#83868a")):
        k.face([(SX0 - 0.2, 3.62 + dy, SZ1), (SX1 + 0.3, 3.62 + dy, SZ1), (SX1 + 0.3, 3.3 + dy, gz + 0.3), (SX0 - 0.2, 3.3 + dy, gz + 0.3)], col, "corrugated")
    k.box(SX0 - 0.2, SX1 + 0.3, 3.2, 3.36, gz + 0.27, gz + 0.32, "#55585b", "metal")
    bars(cerca, SX0 + 0.15, 22.2, y0 + 0.1, y0 + 0.92, gz - 0.1, HIERRO, 0.17, 0.028)
    for y in (0.1, 0.94):
        cerca.box(SX0 + 0.1, 22.25, y0 + y - 0.025, y0 + y + 0.025, gz - 0.125, gz - 0.075, HIERRO, "metal")
    k.hit(SX0, 22.25, y0, y0 + 0.97, gz - 0.14, gz - 0.06)
    for i in range(2):
        k.box(22.35, 25.7, 0, y0 * (2 - i) / 3, gz + 0.32 * i, gz + 0.32 * (i + 1), "#c9bfae", "concrete")
    k.ramp(22.35, 25.7, gz + 0.75, gz, 0.0, y0)
    k.ramp(23.0, 25.0, SZ1 - T - 0.05, SZ1 + 0.02, F, y0)
    # escalones de la puerta del costado
    for i in range(2):
        izq.box(0.35, 2.55, 0, F * (2 - i) / 3, -T / 2 - 0.32 * (i + 1), -T / 2 - 0.32 * i, "#c9bfae", "concrete")
    izq.ramp(0.3, 2.6, -T / 2 - 0.75, -T / 2, 0.0, F)


def _dos_caras(t):
    import numpy as np
    return np.concatenate([t, t[:, ::-1]])


def _arco(cx, m, y0, ys, ya, n=12):
    """Contorno de un vano de medio punto rebajado: sube por la derecha y baja por la izquierda."""
    return [(cx + m, y0)] + [(cx + m * math.cos(math.pi * i / n), ys + (ya - ys) * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(cx - m, y0)]


def _casona(k, cerca, c) -> None:
    """Casona de tejas: ala de revoque con ventana, recova de piedra con dos arcos, sala naranja con puerta doble, y los baños."""
    x0, x1, z0, z1 = CX0 + T, CX1 - T, CZ0 + T, CZ1 - T
    zf, alto, px = CZ1 - T / 2, 3.75, 4.9
    k.box(CX0, CX1, 0, A, CZ0, CZ1, "#b9a68c", "piedra", True)
    k.box(x0, x1, A - 0.02, A + 0.01, z0, z1, "#c8ab86", "pavers")
    # frente: revoque a la izquierda y piedra con los arcos a la derecha
    v = (1.75, 3.95, A + 0.85, A + 2.1)
    muro(k, CX0, px, A, alto, CZ1 - T, CZ1, MARFIL, vanos=[v]); k.box(CX0 - 0.01, px, A, A + 0.7, CZ1, CZ1 + 0.02, NARANJA, "plaster")
    marco(k, *v, zf); k.hit(v[0], v[1], v[2], v[3], zf - 0.05, zf + 0.05)
    reja(cerca, v[0], v[1], v[2] - 0.05, v[3], CZ1 + 0.12)
    arcos = [(6.55, 1.15, A + 1.1, A + 2.2), (9.95, 1.45, A + 1.1, A + 2.45)]
    borde = [(CX1, A), (CX1, alto), (px, alto), (px, A)]
    for cx, m, ys, ya in arcos:
        borde += _arco(cx, m, A, ys, ya)[::-1]
    k.prof(borde, CZ1 - 0.45, CZ1 + 0.06, PIEDRA, "piedra")
    for a, b in ((px, 5.4), (7.7, 8.5), (11.4, CX1)):
        k.hit(a, b, A, alto, CZ1 - 0.45, CZ1 + 0.06)
    for cx, m, ys, ya in arcos:                           # dovelas
        n = 13
        for i in range(n):
            t = [math.pi * (i + e) / n for e in (0.03, 0.97)]
            k.prof([(cx + (m + r) * math.cos(a), ys + (ya - ys + r) * math.sin(a)) for r, a in ((0, t[0]), (0.27, t[0]), (0.27, t[1]), (0, t[1]))], CZ1 + 0.05, CZ1 + 0.13, ("#d6c3a8", "#bda68a", "#c9b294")[i % 3], "piedra")
    # el primer arco lleva baranda; el segundo, la escalinata con bordes claros
    bars(cerca, 5.42, 7.68, A + 0.05, A + 0.95, CZ1 - 0.2, HIERRO, 0.16, 0.028); cerca.box(5.4, 7.7, A + 0.93, A + 0.98, CZ1 - 0.23, CZ1 - 0.17, HIERRO, "metal"); k.hit(5.4, 7.7, A, A + 1.0, CZ1 - 0.25, CZ1 - 0.15)
    n = 5
    for i in range(n):
        y, za = A * (n - i) / (n + 1) + 0.02, CZ1 + 0.06 + 0.33 * i
        k.box(8.2, 11.7, 0, y - 0.03, za, za + 0.33, "#a5583c", "pavers"); k.box(8.15, 11.75, y - 0.04, y, za, za + 0.36, "#e2d8c8", "concrete")
    k.ramp(8.15, 11.75, CZ1 + 1.75, CZ1 + 0.02, 0.0, A)
    # laterales y fondo
    izq, der = lado(k, CX0 + T / 2, CZ1, CZ0), lado(k, CX1 - T / 2, CZ1, CZ0)
    ln = CZ1 - CZ0
    paso = (4.35, 5.55, A, 2.95 + 0.15)
    muro(izq, 0, ln, A, alto, -T / 2, T / 2, MARFIL); muro(der, 0, ln, A, alto, -T / 2, T / 2, MARFIL, vanos=[paso])
    muro(k, CX0, CX1, A, alto, CZ0, CZ0 + T, MARFIL)
    # recova y sala, en ocre; vigas de madera
    puerta, bano = (9.0, 10.9, A, A + 2.2), [(1.95, 2.8, A, A + 2.05), (3.75, 4.6, A, A + 2.05)]
    vent = (5.75, 7.35, A + 0.85, A + 2.05)
    muro(k, x0, x1, A, TECHO + 0.1, IZ - 0.1, IZ + 0.1, OCRE, vanos=[puerta, vent, *bano])
    for p in (puerta, vent, *bano):
        t = 0.12
        for u, w, y0, y1 in ((p[0] - t, p[0], p[2], p[3] + t), (p[1], p[1] + t, p[2], p[3] + t), (p[0], p[1], p[3], p[3] + t)):
            k.box(u, w, y0, y1, IZ - 0.16, IZ + 0.16, MADERA, "slats")
    k.box(vent[0], vent[1], vent[2], vent[3], IZ - 0.02, IZ + 0.02, "#33464d", "glass"); reja(cerca, *vent, IZ + 0.2)
    abierta(k, 9.02, IZ - 0.1, 100, 0.92, 2.15, A); abierta(k, 10.88, IZ - 0.1, 80, 0.92, 2.15, A)
    for a, _, _, _ in bano:
        abierta(k, a + 0.03, IZ - 0.1, 92, 0.8, 2.0, A)
    def forro(o, a, b, zz, col, vanos=(), y1=TECHO + 0.1, zoc=True):
        muro(o, a, b, A, y1, *zz, col, vanos=vanos, solido=False)
        if zoc:
            x = a
            for q in sorted(vanos):
                o.box(x, q[0] - 0.12, A, A + 0.1, zz[0] - 0.015, zz[1] + 0.015, MADERA, "slats"); x = q[1] + 0.12
            o.box(x, b, A, A + 0.1, zz[0] - 0.015, zz[1] + 0.015, MADERA, "slats")
    div = 5.5                                             # la sala empieza donde terminan los baños
    ti = lado(k, div, IZ - 0.1, z0)
    muro(ti, 0, IZ - 0.1 - z0, A, TECHO + 0.1, -0.075, 0.075, OCRE)
    forro(k, div, x1, (z0, z0 + 0.02), OCRE)
    forro(der, T, ln - T, (-T / 2 - 0.02, -T / 2), OCRE, [paso]); forro(izq, T, 2.1, (T / 2, T / 2 + 0.02), OCRE)
    forro(k, x0, px, (z1 - 0.02, z1), OCRE, (), v[2]); k.box(x0, px, v[3] + 0.12, TECHO + 0.1, z1 - 0.02, z1, OCRE, "plaster")
    k.box(x0, x1, TECHO + 0.1, TECHO + 0.16, z0, z1, "#e9e2d2", "plaster"); k.hit(CX0, CX1, TECHO + 0.1, 4.4, CZ0, CZ1)
    for x in (2.3, 4.1, 5.9, 7.7, 9.5, 11.2):
        k.box(x - 0.07, x + 0.07, TECHO - 0.08, TECHO + 0.1, z0, z1, MADERA, "slats")
    # paso al salón: baja con escalones; costados y tapa cerrados
    a0, a1 = CZ1 - paso[0], CZ1 - paso[1]                 # z de la abertura: adelante y atrás
    for u, w, y0, y2 in ((paso[0] - 0.12, paso[0], A, paso[3] + 0.12), (paso[1], paso[1] + 0.12, A, paso[3] + 0.12), (paso[0], paso[1], paso[3], paso[3] + 0.12)):
        der.box(u, w, y0, y2, -T / 2 - 0.12, T / 2 + 0.04, MADERA, "slats")
    for z in (a0, a1 - 0.1):
        k.box(CX1 - 0.02, SX0 + 0.02, 0, 3.4, z, z + 0.1, OCRE, "plaster", True)
    k.box(CX1 - 0.02, SX0 + 0.02, 3.1, 3.4, a1, a0, OCRE, "plaster")
    k.box(CX1 - 0.3, SX0 + T, 0.1, A, a1, a0, "#c8ab86", "pavers"); k.hit(CX1 - 0.3, SX0 + 0.1, 0, A, a1, a0)
    m = SX0 + T
    for i in range(2):
        k.box(m, m + 0.32 * (i + 1), F, F + (A - F) * (2 - i) / 3, a1 - 0.1, a0 + 0.1, "#c8ab86", "pavers")
    s = k.side((0, a0 + 0.1), (0, a1 - 0.1))
    s.ramp(0.0, a0 - a1 + 0.2, m + 0.9, m - 0.15, F, A)
    # techo de tejas a dos aguas, con el borde ondulado
    zc, cum, al = (CZ0 + CZ1) / 2, 5.25, 0.4
    for s in (-1, 1):
        ze = zc + s * (CZ1 - zc + al)
        ye = alto - 0.02
        k.face([(CX0 - 0.35, ye, ze), (CX1 + 0.1, ye, ze), (CX1 + 0.1, cum, zc), (CX0 - 0.35, cum, zc)], "#f0b79a", "roof_tiles")
        k.face([(CX0 - 0.35, ye - 0.05, ze), (CX1 + 0.1, ye - 0.05, ze), (CX1 + 0.1, cum - 0.05, zc), (CX0 - 0.35, cum - 0.05, zc)], MADERA2, "slats")
        c.en()
        n = 52
        for i in range(n):                                # canaletas de teja que asoman en el alero
            x = CX0 - 0.35 + (CX1 - CX0 + 0.45) * (i + 0.5) / n
            y2, z2 = ye + (cum - ye) * 0.12, ze + (zc - ze) * 0.12
            r = 0.095
            g = [[(x + r * math.cos(math.pi * j / 4), y + r * 0.9 * math.sin(math.pi * j / 4), z) for j in range(5)] for y, z in ((ye - 0.01, ze + s * 0.06), (y2, z2))]
            c.tela(g, ("#c0704e", "#b5644a", "#cc7f5a")[i % 3])
    for x in (CX0, CX1 - T):
        k.side((x, CZ1), (x, CZ0)).prof([(0, alto - 0.1), (ln, alto - 0.1), (ln / 2, cum - 0.06)], -T, 0.0, MARFIL, "plaster")
    k.box(CX0 - 0.35, CX1 + 0.1, cum - 0.04, cum + 0.1, zc - 0.12, zc + 0.12, "#b5644a", "roof_tiles")
    # sala: cuadro, consola con velas, plantas y sillón
    cx = 9.95
    k.box(cx - 0.75, cx + 0.75, A + 1.25, A + 2.1, z0 + 0.02, z0 + 0.06, MADERA, "slats")
    for y0, y1, col in ((1.32, 1.52, "#c98f4a"), (1.52, 1.72, "#2f6f93"), (1.72, 2.03, "#8fc3dc")):
        k.box(cx - 0.68, cx + 0.68, A + y0, A + y1, z0 + 0.05, z0 + 0.07, col)
    for u, w, y, col in ((-0.35, 0.1, 1.56, "#e8e2d0"), (-0.15, -0.12, 1.75, "#e8e2d0"), (0.3, 0.55, 1.5, "#7a3b2a")):
        k.box(cx + u, cx + w, A + y - 0.03, A + y + 0.05, z0 + 0.065, z0 + 0.08, col)
    c.en(cx, A, z0 + 0.32)
    c.caja(-0.65, 0.65, 0.78, 0.83, -0.2, 0.2, MADERA2, "slats"); c.caja(-0.6, 0.6, 0.2, 0.24, -0.17, 0.17, MADERA2, "slats")
    for x in (-0.58, 0.58):
        for z in (-0.16, 0.16):
            c.caja(x - 0.03, x + 0.03, 0, 0.8, z - 0.03, z + 0.03, MADERA, "slats")
    for x in (-0.35, 0.0, 0.35):
        c.torno([(0.04, 0.83), (0.04, 0.95)], "#f4ead2", n=7, x=x); c.bola(x, 0.98, 0, 0.022, "#ffd68a", "luz", 5, 3)
    k.hit(cx - 0.65, cx + 0.65, A, A + 0.85, z0, z0 + 0.52)
    c.en(6.7, A, z0 + 0.5)                                 # sillón contra el fondo
    c.caja(-0.95, 0.95, 0.1, 0.42, -0.4, 0.4, "#6b4632"); c.caja(-0.95, 0.95, 0.42, 0.85, -0.4, -0.18, "#7a5139"); c.caja(-1.1, -0.9, 0.05, 0.6, -0.4, 0.42, "#5e3c2b"); c.caja(0.9, 1.1, 0.05, 0.6, -0.4, 0.42, "#5e3c2b")
    for x in (-0.45, 0.45):
        c.caja(x - 0.42, x + 0.42, 0.42, 0.52, -0.18, 0.38, "#86593f")
    k.hit(5.6, 7.8, A, A + 0.85, z0, z0 + 0.95)
    for x, z in ((8.1, IZ + 0.45), (11.25, IZ - 0.5)):     # macetas con hojas grandes
        c.en(x, A, z)
        c.torno([(0.15, 0), (0.2, 0.38), (0.22, 0.4)], "#b8643f", n=10)
        for i in range(11):
            a, h, r = i * 2.4, 0.75 + 0.55 * ((i * 7) % 11) / 11, 0.25 + 0.2 * ((i * 5) % 11) / 11
            u, w = math.cos(a), math.sin(a)
            p, q = (u * 0.03, 0.4, w * 0.03), (u * r, h, w * r)
            c.tubo(p, q, 0.01, "#4d7a3a", "plain", 3)
            o = [(u * (r + d) - w * s, h + e, w * (r + d) + u * s) for d, s, e in ((-0.06, 0, 0.02), (0.05, 0.15, 0.0), (0.24, 0.09, -0.09), (0.32, 0, -0.16), (0.24, -0.09, -0.09), (0.05, -0.15, 0.0))]
            c._add([[o[0], o[j], o[j + 1]] for j in range(1, 5)], ("#3f7a35", "#4f8c3f", "#356b30")[i % 3], "plain", None, True)
        k.hit(x - 0.2, x + 0.2, A, A + 0.9, z - 0.2, z + 0.2)
    # baños: azulejo blanco hasta media altura
    bz = IZ - 0.1
    tb = lado(k, 3.35, bz, z0)
    muro(tb, 0, bz - z0, A, TECHO + 0.1, -0.06, 0.06, BLANCO)
    for a, b in ((x0, 3.29), (3.41, div - 0.075)):
        k.box(a, b, A + 0.005, A + 0.015, z0, bz, "#cfd4d4", "mosaico_celeste")
        k.box(a, b, A, A + 1.5, z0, z0 + 0.03, "#f2f4f2"); k.box(a, b, A + 1.5, A + 1.56, z0, z0 + 0.04, "#5b8fa8")
        for j in range(1, 6):
            cerca.box(a, b, A + 0.25 * j - 0.004, A + 0.25 * j + 0.004, z0 + 0.03, z0 + 0.034, "#c3cac9")
        for s, x in ((1, a), (-1, b)):
            o = lado(k, x, bz, z0)
            o.box(0, bz - z0, A, A + 1.5, *sorted((0, s * 0.03)), "#f2f4f2"); o.box(0, bz - z0, A + 1.5, A + 1.56, *sorted((0, s * 0.04)), "#5b8fa8")
        c.en(a + 0.55, A, z0 + 0.42)                       # inodoro
        c.anillos([[(0.13 * math.cos(t) * e, y, 0.02 + 0.2 * math.sin(t) * e + f) for t in (math.tau * i / 12 for i in range(12))] for e, y, f in ((0.8, 0, -0.05), (0.75, 0.2, -0.04), (1.3, 0.38, 0.03), (1.35, 0.41, 0.03))], "#f7f8f6")
        c.caja(-0.19, 0.19, 0.38, 0.76, -0.38, -0.2, "#f7f8f6"); c.caja(-0.2, 0.2, 0.76, 0.79, -0.385, -0.19, "#e9ebe8")
        k.hit(a + 0.3, a + 0.8, A, A + 0.8, z0, z0 + 0.75)
        x = b - 0.55                                       # mesada con bacha, canilla y espejo
        c.en(x, A, z0 + 0.28)
        c.caja(-0.45, 0.45, 0.78, 0.84, -0.25, 0.22, "#4b4643", "metal"); c.caja(-0.42, 0.42, 0.1, 0.78, -0.25, 0.17, MADERA2, "slats")
        c.torno([(0.1, 0.845), (0.19, 0.96), (0.17, 0.955), (0.05, 0.87)], "#fafbf9", n=12, tapa=True)
        c.tubo((0, 0.84, -0.19), (0, 1.12, -0.19), 0.015, "#c9ced2"); c.tubo((0, 1.11, -0.2), (0, 1.09, -0.04), 0.012, "#c9ced2")
        k.box(x - 0.42, x + 0.42, A + 1.15, A + 2.0, z0 + 0.03, z0 + 0.06, MADERA, "slats"); k.box(x - 0.36, x + 0.36, A + 1.21, A + 1.94, z0 + 0.055, z0 + 0.07, "#b9cdd4")
        k.box(x - 0.3, x + 0.3, A + 2.08, A + 2.14, z0 + 0.03, z0 + 0.1, "#fff0cf", "luz")
        k.hit(x - 0.45, x + 0.45, A, A + 0.9, z0, z0 + 0.5)
    for x, t in ((2.375, "DAMAS"), (4.175, "CABALLEROS")):
        k.box(x - 0.42, x + 0.42, A + 2.24, A + 2.44, IZ + 0.1, IZ + 0.13, MADERA, "slats"); k.text(x, A + 2.34, IZ + 0.14, t, 0.6, "#f2e3c0")


def _fiesta(k, cerca, c) -> None:
    """Adentro del salón: mesas, barra, cabina de música, telas y luces."""
    x0, x1, z0, z1 = DX + 0.15, SX1 - T - 0.02, SZ0 + T + 0.02, SZ1 - T - 0.02
    for x, z in MESAS:
        mesa(c, k, x, z)
    # barra de madera con tapa, zócalo y luz; atrás, estantes iluminados y heladera
    a, b, zb = 16.75, 20.3, -23.75
    k.box(a, b, F, F + 1.04, zb - 0.5, zb, MADERA, "slats"); k.box(a - 0.06, b + 0.06, F + 1.04, F + 1.1, zb - 0.58, zb + 0.14, "#8a5a38", "slats"); k.hit(a, b, F, F + 1.1, zb - 0.5, zb + 0.05)
    n = 5
    for i in range(n):
        u, w = a + (b - a) * i / n + 0.07, a + (b - a) * (i + 1) / n - 0.07
        cerca.box(u, w, F + 0.2, F + 0.9, zb, zb + 0.03, MADERA2, "slats"); cerca.box(u + 0.08, w - 0.08, F + 0.28, F + 0.82, zb + 0.03, zb + 0.045, "#6e4830", "slats")
    k.box(a, b, F, F + 0.12, zb, zb + 0.05, "#2a1a12", "slats"); k.box(a, b, F + 1.0, F + 1.03, zb + 0.02, zb + 0.05, "#ffdca0", "luz")
    k.box(17.45, b, F, 2.75, z0, z0 + 0.04, "#8a6f5a", "ladrillo_viejo")
    for j, y in enumerate((F + 1.05, F + 1.5, F + 1.95)):
        k.box(17.5, b - 0.05, y, y + 0.045, z0 + 0.04, z0 + 0.32, MADERA2, "slats"); cerca.box(17.5, b - 0.05, y - 0.025, y, z0 + 0.28, z0 + 0.31, "#ffdca0", "luz")
        for i in range(17):
            botella(c, 17.65 + i * 0.155, y + 0.045, z0 + 0.19, i + j * 3)
    k.box(17.45, b, F, F + 0.88, z0, z0 + 0.3, MADERA, "slats", True); k.hit(17.45, b, F, 2.7, z0, z0 + 0.32)
    k.box(16.35, 17.05, F, F + 1.95, z0, z0 + 0.5, "#c33a30", "metal", True); k.box(16.41, 16.99, F + 0.2, F + 1.6, z0 + 0.5, z0 + 0.51, "#dff0f6", "luz")
    for y in (0.5, 0.85, 1.2):
        cerca.box(16.41, 16.99, F + y - 0.01, F + y + 0.01, z0 + 0.51, z0 + 0.525, "#7f8a90", "metal")
        for i in range(6):
            cerca.box(16.44 + i * 0.09, 16.5 + i * 0.09, F + y + 0.01, F + y + 0.24, z0 + 0.51, z0 + 0.53, ("#2f6b38", "#a8322a", "#c98a2c")[i % 3])
    for x in (17.3, 18.2, 19.1, 20.0):
        banqueta(c, k, x, zb + 0.5)
    c.en(0, F + 1.1, zb - 0.2)
    for i in range(6):
        c.torno([(0.035, 0), (0.04, 0.12)], "#d7e3e8", "metal", 7, x=19.4 + 0.11 * (i % 3), z=0.1 * (i // 3))
    # cabina de música en la esquina: mesa con frente de tela y consola
    xa, xb, zc = 22.7, 24.7, -24.05
    c.en()
    c.anillos([[(xa - e, y, zc - 0.35 - e), (xb + e, y, zc - 0.35 - e), (xb + e, y, zc + 0.35 + e), (xa - e, y, zc + 0.35 + e)] for y, e in ((F, 0.05), (F + 0.95, 0.0))], "#1f1d26")
    for i in range(12):
        x = xa + (xb - xa) * (i + 0.5) / 12
        c.caja(x - 0.05, x + 0.03, F + 0.02, F + 0.93, zc + 0.35, zc + 0.40, "#2c2937")
    k.hit(xa, xb, F, F + 1.0, zc - 0.35, zc + 0.35)
    cerca.box(xa, xb, F + 0.95, F + 0.97, zc - 0.36, zc + 0.37, LED, "luz")
    y = F + 0.97
    for x in (xa + 0.45, xb - 0.45):
        c.en(x, y, zc)
        c.caja(-0.24, 0.24, 0, 0.09, -0.2, 0.22, "#202227", "metal"); c.torno([(0.17, 0.09), (0.17, 0.105)], "#8d949c", "metal", 14); c.torno([(0.05, 0.105), (0.05, 0.11)], "#ff6a4a", "luz", 8)
    c.en((xa + xb) / 2, y, zc)
    c.caja(-0.2, 0.2, 0, 0.11, -0.2, 0.22, "#2a2d33", "metal")
    for i in range(4):
        c.caja(-0.15 + i * 0.085, -0.11 + i * 0.085, 0.11, 0.125, -0.1, 0.14, ("#58ff8a", "#5aa0ff", "#ffb14a", "#ff5ad0")[i], "luz")
    c.caja(-0.2, 0.2, 0.3, 0.32, -0.32, -0.08, "#3a3d43", "metal"); c.caja(-0.2, 0.2, 0.32, 0.57, -0.34, -0.32, "#3a3d43", "metal"); c.caja(-0.18, 0.18, 0.34, 0.55, -0.32, -0.315, "#a9c8ff", "luz"); c.caja(-0.02, 0.02, 0.1, 0.3, -0.22, -0.18, "#3a3d43", "metal")
    parlante(c, k, 21.75, -24.4, -12); parlante(c, k, 25.1, -23.0, 30)
    # cortinas de luces con tul: detrás de la cabina y en la pared de la derecha
    for o, u, ln, n in ((k.side((21.3, z0), (x1, z0)), 0.0, x1 - 21.3, 13), (k.side((x1, -14.6), (x1, -20.6)), 0.0, 6.0, 15)):
        # la segunda mira hacia adentro: su z sale para el lado de la calle Storni, por eso va con signo cambiado
        s = 1 if o.f[0] * k.f[0] + o.f[1] * k.f[1] > 0.5 else -1
        m = Malla()
        tul, foco = lucecitas(m, ln, 2.75, F + 0.05, n)
        m.tela([[(x, y, s * z) for x, y, z in f] for f in tul], "#efe9f4")
        for x, y, z in foco:
            m.bola(x, y, s * z, 0.022, "#ffd890", "luz", 5, 3)
        m.a(o_cerca(cerca, k, o))
    # telas que cruzan el cielorraso
    c.en()
    for j, z in enumerate((-15.0, -17.6, -20.2)):
        n = 20
        c.tela([[(x0 + (x1 - x0) * i / n, TECHO - 0.06 - 0.5 * abs(math.sin(math.pi * 2 * i / n)) ** 0.8 - 0.07 * math.cos(math.pi * m), z + 0.13 * m) for i in range(n + 1)] for m in range(-4, 5)], ("#f4f0f6", "#ddcbea", "#f4f0f6")[j])
    # vestíbulo: consola con espejo, banco y dos cuadros
    zv = -16.375
    cerca.box(13.3, 15.1, F + 0.78, F + 0.83, zv, zv + 0.42, MADERA2, "slats"); cerca.box(13.35, 15.05, F + 0.55, F + 0.78, zv, zv + 0.38, MADERA, "slats")
    for x in (13.36, 14.98):
        cerca.box(x, x + 0.06, F, F + 0.55, zv + 0.3, zv + 0.36, MADERA, "slats")
    k.hit(13.3, 15.1, F, F + 0.85, zv, zv + 0.42)
    cerca.box(13.55, 14.85, F + 1.15, F + 2.35, zv, zv + 0.04, "#b08a4a", "slats"); cerca.box(13.63, 14.77, F + 1.23, F + 2.27, zv + 0.04, zv + 0.05, "#c3d3d8")
    c.en(13.6, F + 0.83, zv + 0.2)
    c.torno([(0.07, 0), (0.1, 0.12), (0.05, 0.24), (0.07, 0.28)], "#f4f1ea", n=9)
    for i in range(8):
        a, r = i * 2.4, 0.12 * math.sqrt(i / 8)
        c.bola(r * math.cos(a), 0.4 - r * 0.5, r * math.sin(a), 0.065, ("#f4eef6", "#c9a3df", "#e6b8cf")[i % 3], n=5, m=3)
    for z, col in ((-22.0, ("#8fc3dc", "#3f7f5a", "#d9b46a")), (-23.6, ("#e8b27a", "#a8553a", "#5a3a4a"))):
        o = lado(cerca, SX1 - T - 0.02, z + 0.5, z - 0.5)
        o.box(0, 1.0, F + 1.4, F + 2.1, -0.05, 0.0, MADERA2, "slats")
        for i in range(3):
            o.box(0.07, 0.93, F + 1.47 + 0.187 * (2 - i), F + 1.47 + 0.187 * (3 - i), -0.06, -0.05, col[i])
    # calefactor negro de la foto y puente de luces sobre la pista
    o = lado(cerca, DX + 0.15, -17.4, -18.6)
    o.box(0, 1.1, F + 0.25, F + 0.95, 0.0, 0.2, "#1e1f22", "metal")
    for i in range(7):
        o.box(0.06, 1.04, F + 0.32 + i * 0.03, F + 0.335 + i * 0.03, 0.2, 0.21, "#4a4d52", "metal")
    k.hit(DX + 0.15, DX + 0.36, F, F + 1.0, -18.55, -17.4)
    c.en()
    ya, yb, zt = 3.12, 3.34, -21.5
    for y, z in ((ya, zt - 0.1), (ya, zt + 0.1), (yb, zt)):
        c.tubo((16.5, y, z), (25.3, y, z), 0.022, "#c5cad0")
    for i in range(22):
        u, w = 16.5 + 0.4 * i, 16.7 + 0.4 * i
        for z in (zt - 0.1, zt + 0.1):
            c.tubo((u, ya, z), (w, yb, zt), 0.011, "#aeb4bb", "metal", 3); c.tubo((w, yb, zt), (w + 0.2, ya, z), 0.011, "#aeb4bb", "metal", 3)
    for x in (16.6, 20.9, 25.2):
        c.tubo((x, yb, zt), (x, TECHO, zt), 0.012, "#8d9298", "metal", 3)
    for i, x in enumerate((17.4, 19.4, 21.4, 23.4, 24.9)):  # cabezales móviles
        col = (LED, "#ff5ad0", "#5aa0ff", LED, "#58ffd0")[i]
        c.en(x, ya - 0.02, zt)
        c.caja(-0.13, 0.13, -0.09, 0, -0.1, 0.1, "#1b1c20", "metal")
        for s in (-1, 1):
            c.caja(s * 0.13 - 0.015, s * 0.13 + 0.015, -0.32, -0.05, -0.05, 0.05, "#1b1c20", "metal")
        g = (i - 2) * 0.12
        c.tubo((-g * 0.6, -0.15, -0.06), (g, -0.42, 0.1), 0.095, "#26282d", "metal", 8); c.tubo((g * 0.96, -0.41, 0.095), (g * 1.05, -0.435, 0.11), 0.082, col, "luz", 8)
    # bola de espejos
    c.en(20.9, 0, -21.0)
    c.tubo((0, 2.95, 0), (0, TECHO, 0), 0.008, "#8d9298", "metal", 3); c.bola(0, 2.8, 0, 0.2, "#dfe6ee", "metal", 12, 8)
    # apliques y plafones
    for x, z in ((18.1, -13.9), (21.0, -13.9), (24.2, -14.2), (14.3, -14.9), (14.3, -21.4), (6.6, -20.9), (9.95, -20.6), (6.55, -17.4), (9.95, -17.4), (2.9, -17.4)):
        t = TECHO if x > 12 else TECHO + 0.1
        c.en(x, t, z)
        c.torno([(0.02, -0.12), (0.15, -0.08), (0.16, 0.0)], "#ffe9c4", "luz", 10, False)


def o_cerca(cerca, k, o):
    """La misma obra lateral, pero anotada en la bolsa de lo que se dibuja de cerca."""
    n = Obra(o.o, o.r, cerca.bag)
    return n


def _luces(k) -> None:
    """Luz pintada (decisión 66): cálida en mesas y barra, violeta en la pista. Radios cortos, para que no pase las paredes."""
    for x, z in MESAS + [(24.0, -14.8)]:
        k.luz(x, 3.2, z, 2.6, "#ffe0d6", 0.8, 0.0, 5.0)
    for x, col in ((17.6, "#a98bff"), (20.6, "#b06bff"), (23.6, "#8f86ff")):
        k.luz(x, 3.2, -21.6, 2.7, col, 1.15, 0.0, 5.0)
    for x, col, f in ((17.4, CALIDA, 0.9), (19.6, CALIDA, 0.9), (22.0, "#a06bff", 0.8), (24.1, "#c07bff", 0.8)):
        k.luz(x, 2.6, -24.1, 1.9, col, f, 0.0, 5.0)
    for x, z in ((14.3, -14.9), (14.3, -21.4), (6.9, -20.9), (9.9, -20.8), (2.2, -20.9), (4.4, -20.9)):
        k.luz(x, 3.2, z, 2.4, "#ffdca8", 1.5, 0.0, 5.0)
    for x in (2.9, 6.55, 9.95):
        k.luz(x, 3.2, -17.5, 2.3, CALIDA, 0.95, 0.0, 5.0)
    for x in (13.8, 17.2, 20.6, 24.0):
        k.luz(x, 3.1, SZ1 + 1.6, 3.4, CALIDA, 0.75, 0.0, 4.5)
    k.luz(8.1, 0.4, CZ1 + 0.7, 2.0, "#ff7a3a", 1.0, 0.0, 3.4)          # los dos focos de color de la foto
    k.luz(9.95, 3.2, CZ1 + 0.6, 1.8, "#7fe3ea", 0.8, 0.12, 4.0)
    k.luz(19.1, 5.4, SZ1 + 1.3, 4.5, "#ffe2b8", 0.8, 0.0, 7.5)
