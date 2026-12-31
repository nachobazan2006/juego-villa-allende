"""Zonas de Goycoechea Sur rehechas con el documento del usuario (decisión 97): El Motel por fuera, canchas Doble 5, Sentiloco, Constantina,
Mi Gorda Bella, frente oxidado con bananeros, El Gera y el costado de Barceló.

Posiciones: satélite de Esri del 29/01/2026 (±2 m). Fachadas: capturas del documento (ene y abr 2026; el patio y el cartel del motel son de 2016-2017).
Alturas estimadas por comparación con puertas y personas.
"""
from __future__ import annotations

import math
import random

from obras import DARK, WHITE, Obra
from obras_centro import alto, fascia, mesa, sombrilla, vid
from obras_goycochea import murete, poste
from obras_goycoechea_sur import TILE, G_ne, Sur
from obras_yrigoyen import B, C, P, bar, bars, glass, hip
from volumen import letras

CREMA, CREMA_OSC, LADRILLO, SALMON = "#e9dcb4", "#cdbf98", "#85483a", "#c88478"
VERDE_POSTE, OXIDO = "#33573f", "#7c5236"
ALEM = ((1026.0, 1812.0), (0.921, -0.389))              # x a lo largo de Alem hacia la avenida, z hacia el sur
MOTEL = ((1168.5, 1893.5), (0.849, -0.529))             # x hacia San Luis, z hacia Del Niágara


# ---------------------------------------------------------------- piezas chicas

def banano(o: Obra, x: float, z: float, h: float = 3.4, sem: int = 0, y: float = 0.0) -> None:
    """Mata de bananero: dos o tres tallos y hojas anchas que se doblan."""
    r = random.Random(sem * 97 + round(x * 10) * 13 + round(z * 10))
    for t in range(3):
        a = r.uniform(0, math.tau)
        px, pz, ht = x + math.cos(a) * 0.35 * (t > 0), z + math.sin(a) * 0.35 * (t > 0), h * (0.56, 0.44, 0.32)[t]
        o.cyl(px, y, pz, 0.12 - 0.02 * t, ht, ("#a89a5a", "#8f9a52", "#9c8f50")[t], "bark")
        n = (7, 6, 4)[t]
        for i in range(n):
            b = a + math.tau * i / n + r.uniform(-0.25, 0.25)
            ln, w = h * r.uniform(0.42, 0.56) * (1 - 0.15 * t), 0.30 + 0.03 * h
            dx, dz = math.cos(b), math.sin(b)
            up = r.uniform(0.75, 1.25)
            pts = [(0.0, 0.0, 0.25), (0.28, 0.50 * up, 0.95), (0.62, 0.66 * up, 1.0), (0.95, 0.30 * up, 0.12)]      # avance, altura, ancho
            for (d0, u0, w0), (d1, u1, w1) in zip(pts, pts[1:]):
                for s in (-1, 1):                              # las mitades caen a los lados de la nervadura
                    q = [(px + dx * ln * d - dz * w * s * k, y + ht + ln * u - 0.55 * w * k, pz + dz * ln * d + dx * w * s * k)
                         for d, u, k in ((d0, u0, 0.0), (d0, u0, w0), (d1, u1, w1), (d1, u1, 0.0))]
                    o.face(q, ("#4a7a34", "#56883a", "#3f6c30", "#628f40", "#6f9a48")[(i + t + (s > 0) * 2) % 5], "grass", 0.6)


def silla(o: Obra, x: float, z: float, d: tuple, y: float = 0.0, col: str = "#d22f2f", pata: str = "#e8e8e6", h: float = 0.44) -> None:
    """Silla; d = hacia dónde queda el respaldo (±1 en x o en z)."""
    o.box(x - 0.2, x + 0.2, y + h, y + h + 0.04, z - 0.2, z + 0.2, col)
    for sx in (-0.17, 0.17):
        for sz in (-0.17, 0.17):
            o.box(x + sx - 0.018, x + sx + 0.018, y, y + h, z + sz - 0.018, z + sz + 0.018, pata, "metal")
    if d[0]:
        o.box(x + d[0] * 0.2 - 0.02, x + d[0] * 0.2 + 0.02, y + h, y + h + 0.42, z - 0.2, z + 0.2, col)
    else:
        o.box(x - 0.2, x + 0.2, y + h, y + h + 0.42, z + d[1] * 0.2 - 0.02, z + d[1] * 0.2 + 0.02, col)


def juego(o: Obra, x: float, z: float, y: float = 0.0, col: str = "#d22f2f", tapa: str = "#d22f2f", pata: str = "#e8e8e6", somb: str | None = None,
          logo: str | None = None) -> None:
    """Mesa con cuatro sillas; con somb, la sombrilla en el medio."""
    o.box(x - 0.42, x + 0.42, y + 0.71, y + 0.75, z - 0.42, z + 0.42, tapa)
    o.box(x - 0.035, x + 0.035, y, y + 0.71, z - 0.035, z + 0.035, pata, "metal")
    o.hit(x - 0.42, x + 0.42, y, y + 0.76, z - 0.42, z + 0.42)
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        silla(o, x + d[0] * 0.72, z + d[1] * 0.72, d, y, col, pata)
    if somb:
        o.cyl(x, y, z, 0.17, 0.09, "#3a3d42", "concrete")
        sombrilla(o, x, z, somb, y=y, r=1.25)
        if logo:                                             # la marca va colgando del borde que mira a la calle
            o.box(x - 1.25, x + 1.25, y + 1.88, y + 2.06, z + 1.23, z + 1.25, somb)
            o.calco(x, y + 1.97, z + 1.27, logo, 0.62, 0.19)


def banqueta(o: Obra, x: float, z: float, col: str = "#b5623a", pata: str = "#1f2124", h: float = 0.74, y: float = 0.0) -> None:
    o.box(x - 0.17, x + 0.17, y + h - 0.05, y + h, z - 0.17, z + 0.17, col, "slats")
    for sx in (-0.14, 0.14):
        for sz in (-0.14, 0.14):
            o.box(x + sx - 0.016, x + sx + 0.016, y, y + h - 0.05, z + sz - 0.016, z + sz + 0.016, pata, "metal")
    o.box(x - 0.15, x + 0.15, y + 0.24, y + 0.27, z - 0.15, z + 0.15, pata, "metal")


def tejido(o: Obra, x0: float, x1: float, z: float = 0.0, h: float = 1.9, col: str = VERDE_POSTE, paso: float = 3.0, tex: str = "metal", y: float = 0.0) -> None:
    """Alambrado romboidal con postes."""
    n = max(1, round((x1 - x0) / paso))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        o.box(x - 0.045, x + 0.045, y, y + h + 0.05, z - 0.045, z + 0.045, col, tex)
    for a in range(n):
        xa, xb = x0 + (x1 - x0) * a / n, x0 + (x1 - x0) * (a + 1) / n
        o.calco((xa + xb) / 2, y + h / 2, z + 0.005, "gs_tejido", xb - xa, h)
        o.calco((xa + xb) / 2, y + h / 2, z - 0.005, "gs_tejido", xb - xa, h, back=True)
    o.box(x0, x1, y + h - 0.02, y + h + 0.01, z - 0.012, z + 0.012, "#8b9094", "metal")
    o.hit(x0, x1, y, y + h, z - 0.06, z + 0.06)


def red_alta(o: Obra, x0: float, x1: float, z: float, h: float = 7.5, y: float = 1.9, col: str = VERDE_POSTE) -> None:
    """Postes altos con tirantes y red de cancha."""
    n = max(1, round((x1 - x0) / 11.0))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        c = OXIDO if i % 2 else col
        o.cyl(x, 0, z, 0.075, h, c, "metal"); o.hit(x - 0.08, x + 0.08, 0, 3, z - 0.08, z + 0.08)
        if i in (0, n):
            s = 1 if i == 0 else -1
            bar(o, x + s * 1.5, 0.0, x, 4.6, z, 0.07, c, "metal")
    for i in range(n):
        xa, xb = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        for bk in (False, True):
            o.calco((xa + xb) / 2, (y + h) / 2, z + (-0.01 if bk else 0.01), "gs_red", xb - xa, h - y, back=bk)
    o.box(x0, x1, h - 0.03, h, z - 0.012, z + 0.012, "#2a2d2f")


def arco_futbol(o: Obra, x: float, z: float, s: int, w: float = 3.0, h: float = 2.0) -> None:
    """Arco sobre la línea x, con la boca hacia s (±1 en x)."""
    b = x - s * 0.95
    for zz in (z - w / 2, z + w / 2):
        o.box(x - 0.05, x + 0.05, 0, h, zz - 0.05, zz + 0.05, WHITE, "metal", True)
        o.box(min(x, b), max(x, b), 0.0, 0.05, zz - 0.03, zz + 0.03, WHITE, "metal")
        bar(o, x, h, b, 0.0, zz, 0.05, WHITE, "metal")
    o.box(x - 0.05, x + 0.05, h - 0.05, h + 0.05, z - w / 2, z + w / 2, WHITE, "metal")
    f = o.side((b, z - w / 2), (b, z + w / 2)) if s > 0 else o.side((b, z + w / 2), (b, z - w / 2))
    for bk in (False, True):
        f.calco(w / 2, h * 0.45, 0.0, "gs_red_arco", w, h * 0.9, back=bk)


def torre_luz(o: Obra, x: float, z: float, h: float = 9.0, col: str = "#4c5258", s: int = 1) -> None:
    o.cyl(x, 0, z, 0.09, h, col, "metal"); o.hit(x - 0.1, x + 0.1, 0, 3, z - 0.1, z + 0.1)
    o.box(x - 0.9, x + 0.9, h - 0.05, h + 0.03, z - 0.04, z + 0.04, col, "metal")
    for k in (-0.65, 0.65):
        o.box(x + k - 0.24, x + k + 0.24, h + 0.03, h + 0.36, z - 0.1, z + 0.1, "#33373c", "metal")
        o.box(x + k - 0.2, x + k + 0.2, h + 0.07, h + 0.32, z + s * 0.1 - 0.01, z + s * 0.1 + 0.01, "#fff6df", "luz")
    o.luz(x, h - 0.3, z + s * 3.0, 17, "#eef3ff", 1.1, 0.35, 4.0)


def troncos(o: Obra, x0: float, x1: float, z: float = 0.0, h: float = 2.2) -> None:
    """Cerco de palos parados."""
    n = max(2, round((x1 - x0) / 0.17))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        o.cyl(x, 0, z, 0.075, h + 0.16 * math.sin(i * 2.3), ("#9b8266", "#83694f", "#ab9478")[i % 3], "bark")
    o.hit(x0, x1, 0, h, z - 0.08, z + 0.08)


# ================================================================ EL MOTEL (San Luis 2062)

def _zocalo(k: Obra, x0: float, x1: float, z: float = 0.0) -> None:
    """Ladrillo a la vista hasta 1,95 m."""
    k.box(x0, x1, 0, 1.95, z, z + 0.11, "#8a4c38", "plaster", True)
    k.face([(x0, 0, z + 0.12), (x1, 0, z + 0.12), (x1, 1.95, z + 0.12), (x0, 1.95, z + 0.12)], "#c08468", "brick", 1.1)


def _cocheras(f: Obra, x0: float, x1: float, n: int, cerradas=(), prof: float = 4.4, luz: int = 2) -> None:
    """Hilera de cocheras: columnas ladrillo, fondo crema, techo de chapa y portón levadizo."""
    w = (x1 - x0) / n
    f.box(x0, x1, 0, 2.9, -prof - 0.15, -prof, CREMA, "plaster", True)
    f.box(x0, x1, 0.0, 0.05, -prof, 0.0, "#8a4d3c", "pavers")
    f.box(x0 - 0.15, x1 + 0.15, 2.74, 2.92, -0.16, 0.04, CREMA, "plaster")
    f.face([(x0 - 0.2, 2.98, 0.55), (x1 + 0.2, 2.98, 0.55), (x1 + 0.2, 3.42, -prof - 0.2), (x0 - 0.2, 3.42, -prof - 0.2)], "#aeb8c0", "corrugated", 1.6)
    f.box(x0 - 0.2, x1 + 0.2, 2.90, 2.99, 0.50, 0.58, "#8d979e", "metal")
    for i in range(n + 1):
        x = x0 + w * i
        f.box(x - 0.13, x + 0.13, 0, 2.76, -0.3, 0.0, LADRILLO, "plaster", True)
        f.box(x - 0.06, x + 0.06, 0, 2.95, -prof, -0.3, CREMA_OSC, "plaster", True)
    for i in range(n):
        a, b = x0 + w * i + 0.13, x0 + w * (i + 1) - 0.13
        if i in cerradas:
            f.box(a, b, 0.08, 2.7, -0.14, -0.06, CREMA, "corrugated", True)
            continue
        f.box(a + 0.05, b - 0.05, 2.52, 2.58, -2.3, 0.35, CREMA, "corrugated")          # portón levantado
        f.box(a + 0.22, a + 0.28, 0.05, 2.5, -0.42, -0.36, "#777d82", "metal")
        f.cyl(a + 0.42, 0.85, -0.42, 0.08, 0.6, "#c2c7ca", "metal")
        f.box((a + b) / 2 - 0.42, (a + b) / 2 + 0.42, 0.05, 2.05, -prof, -prof + 0.05, "#7a4632", "door")
        if i % luz == 0:
            f.box((a + b) / 2 - 0.1, (a + b) / 2 + 0.1, 2.25, 2.35, -prof, -prof + 0.12, "#ffe7b8", "luz")
            f.luz((a + b) / 2, 2.3, -prof + 1.2, 6, "#ffd69a", 0.7, 0.12, 2.8)


def _cartel_motel(f: Obra, x: float) -> None:
    """Arco con flecha y letras corpóreas: de noche el arco brilla en rojo y las letras tienen un halo verde."""
    letras(f, "motel_arco_borde", x, 2.72, 0.0, 1.0, "#8f2733", 0.10)
    letras(f, "motel_arco", x, 2.72, 0.10, 1.0, "#ff4a3a", 0.03, "luz")
    letras(f, "motel_flecha_borde", x, 2.72, 0.08, 1.0, "#8f2733", 0.10)
    letras(f, "motel_flecha", x, 2.72, 0.18, 1.0, "#ff6a55", 0.03, "luz")
    letras(f, "motel_letras", x, 1.55, 0.02, 0.44, "#2f55b0", 0.12)
    f.luz(x, 2.75, 0.55, 6, "#ff2a18", 1.7, 1.0, 4.4)
    f.luz(x, 1.5, 0.45, 2.5, "#3cff62", 0.5, 0.9, 1.7)


def motel() -> dict:
    o = Obra(*MOTEL)
    arb, luces_v = [], ("#8a4dff", "#5a5cff", "#b04dff")
    # ---- ala oeste: habitaciones y cocheras a la calle interna
    o.box(0.0, 7.9, 0, 3.35, 0.2, 57.0, "#eee6d0", "plaster", True)
    o.box(-0.1, 8.0, 3.35, 3.5, 0.1, 57.1, "#f3f1ea", "roof_flat")
    _cocheras(o.side((12.5, 57.0), (12.5, 20.6)), 0, 36.4, 9, (2, 6))
    _cocheras(o.side((12.5, 17.6), (12.5, 0.4)), 0, 17.2, 4, (1,))
    o.box(7.9, 12.5, 0, 3.0, 17.7, 20.5, CREMA, "plaster", True)
    hip(o, 7.0, 13.6, 17.3, 20.9, 3.0, 4.1, 1.5, TILE)
    o.face([(-1.9, 2.45, 1.0), (-1.9, 2.45, 26.0), (0.0, 3.45, 26.0), (0.0, 3.45, 1.0)], TILE, "roof_tiles")
    for i in range(11):
        z = 3.0 + i * 5.2
        o.box(-0.05, 0.0, 1.75, 2.25, z - 0.5, z + 0.5, "#4a5661", "glass")
        o.box(-0.07, 0.0, 2.25, 2.33, z - 0.6, z + 0.6, "#d8cdb0")
    o.box(-3.9, -0.4, 0, 6.6, 43.6, 47.1, "#f0eee6", "plaster", True)
    o.box(-4.1, -0.2, 6.6, 8.6, 43.4, 47.3, "#f4f2ec", "plaster")
    # ---- bloque central: cocheras al norte y al sur, dos niveles y tanque
    norte = o.side((36.0, 11.5), (18.0, 11.5))
    _cocheras(norte, 0, 18.0, 6, (0,))
    norte.prof([(-0.6, 0), (0.0, 0), (0.0, 3.0), (-0.6, 4.1)], -4.4, 0.35, CREMA, "plaster")
    _cocheras(o.side((16.9, 35.0), (36.0, 35.0)), 0, 19.1, 6, (3,))
    o.box(16.9, 36.0, 0, 3.4, 16.0, 30.5, CREMA, "plaster", True)
    o.box(16.7, 16.9, 0, 3.0, 11.6, 34.9, CREMA, "plaster", True)
    o.prof([(22.6, 3.4), (35.4, 3.4), (35.4, 5.9), (22.6, 7.2)], 17.2, 28.8, CREMA, "plaster")
    o.face([(22.0, 7.38, 16.5), (22.0, 7.38, 29.5), (36.0, 5.95, 29.5), (36.0, 5.95, 16.5)], "#a8543c", "corrugated", 1.6)
    for z0, z1 in ((17.12, 17.2), (28.8, 28.88)):                       # guarda de bloques calados bajo el techo
        for i in range(26):
            x = 23.0 + i * 0.47
            y = 6.62 - (x - 22.6) * 0.1016
            o.box(x, x + 0.3, y, y + 0.3, z0, z1, "#7d7050")
            o.box(x + 0.1, x + 0.2, y + 0.1, y + 0.2, z0 - 0.02, z1 + 0.02, "#ddcfa4")
    o.box(19.4, 22.2, 3.4, 7.3, 18.0, 20.8, CREMA, "plaster")
    o.box(19.1, 22.5, 7.3, 10.4, 17.7, 21.1, CREMA, "plaster")
    o.box(20.4, 21.2, 8.3, 8.9, 17.64, 17.7, "#a89c78")
    for x in (19.9, 20.4):
        o.box(x - 0.02, x + 0.02, 3.4, 7.3, 17.86, 17.9, "#d8cfae", "metal")
    for i in range(9):
        o.box(19.9, 20.4, 3.7 + i * 0.4, 3.74 + i * 0.4, 17.86, 17.9, "#d8cfae", "metal")
    for x, z, h in ((17.8, 22.0, 1.1), (25.0, 14.4, 0.9), (30.5, 14.6, 1.2)):
        o.box(x - 0.25, x + 0.25, 3.4, 3.4 + h, z - 0.25, z + 0.25, "#b9bec0", "metal")
    for dx, dz in ((0, 0), (0.35, 0), (0.17, 0.3)):                     # antena
        o.cyl(5.0 + dx, 3.4, 30.0 + dz, 0.025, 17.0, "#b04a3c", "metal")
    for i in range(16):
        o.box(5.0, 5.35, 4.3 + i, 4.33 + i, 30.0, 30.3, "#c9ccd0", "metal")
    # ---- cuerpo blanco sobre San Luis: ladrillo abajo, blanco arriba
    o.box(36.2, 48.6, 0, 3.9, 17.2, 31.0, WHITE, "plaster", True)
    lad = o.side((48.6, 31.0), (48.6, 17.2))
    _zocalo(lad, 0, 13.8)
    lad.box(9.4, 11.2, 2.2, 2.95, 0.0, 0.06, "#2c3238", "glass")
    lad.face([(9.2, 2.6, 0.8), (11.4, 2.6, 0.8), (11.4, 3.1, 0.0), (9.2, 3.1, 0.0)], "#8b9096", "corrugated")
    for x in (3.0, 6.2):
        lad.box(x, x + 1.3, 2.3, 2.95, 0.0, 0.06, "#2c3238", "glass")
    # ---- ala norte, torre blanca y pared salmón del cartel
    o.box(37.0, 48.6, 0, 3.0, 1.0, 7.4, CREMA, "plaster", True)
    o.box(43.6, 48.6, 0, 3.05, 7.4, 7.6, SALMON, "plaster", True)
    o.box(43.6, 48.6, 3.05, 3.9, 7.35, 7.6, "#eef2f0", "plaster")
    o.box(44.2, 46.8, 3.0, 7.2, 3.0, 5.6, WHITE, "plaster")
    cartel = o.side((43.6, 7.6), (48.6, 7.6))
    _cartel_motel(cartel, 1.75)
    cartel.box(3.6, 5.0, 0, 3.3, 0.0, 0.35, "#4d7a37", "grass")          # enredadera
    r = random.Random(5)
    for i in range(26):
        cartel.ball(3.55 + r.random() * 1.45, 0.4 + r.random() * 3.3, 0.25 + r.random() * 0.2, 0.28 + r.random() * 0.12, ("#4f8038", "#5d9142", "#437032")[i % 3], "grass")
    for i in range(9):
        x, y = 3.5 + r.random() * 1.4, 0.9 + r.random() * 2.4; cartel.box(x - 0.05, x + 0.05, y - 0.05, y + 0.05, 0.6, 0.66, "#a9b8f0")
    o.box(37.2, 40.0, 0.08, 2.6, 7.4, 7.48, CREMA, "corrugated"); o.box(40.0, 43.6, 0, 2.6, 7.4, 7.5, LADRILLO, "plaster")
    este_n = o.side((48.6, 7.6), (48.6, 1.0))
    _zocalo(este_n, 0, 6.6); este_n.box(0, 6.6, 1.95, 3.5, -0.1, 0.06, WHITE, "plaster")
    # portal de tejas y entrada
    for x in (37.7, 43.1):
        for z in (8.7, 14.8):
            o.box(x - 0.15, x + 0.15, 0, 2.95, z - 0.15, z + 0.15, LADRILLO, "plaster", True)
    o.box(37.5, 43.3, 2.95, 3.15, 8.5, 15.0, "#5a3a28", "slats")
    hip(o, 36.9, 43.9, 7.9, 15.6, 3.1, 4.9, 2.6, TILE)
    o.luz(39.2, 2.8, 12.4, 6, "#ffc987", 0.6, 0.2, 3.0)
    ent = o.side((48.6, 17.2), (48.6, 7.6))                              # boca de entrada, mirada desde San Luis
    ent.box(0.0, 0.35, 0, 4.2, -0.3, 0.12, WHITE, "plaster", True); ent.box(8.7, 9.6, 0, 3.9, -0.5, 0.12, WHITE, "plaster", True)
    _zocalo(ent, 8.7, 9.6, 0.12)
    bar(ent, 0.2, 4.1, 9.2, 3.55, 0.0, 0.24, "#e6e4de", "plaster")
    bar(ent, 7.4, 3.0, 8.8, 3.7, 0.0, 0.16, "#e6e4de", "plaster")
    for i in range(12):
        ent.box(1.4 + i * 0.55, 1.95 + i * 0.55, 0.98, 1.08, -3.3, -3.24, ("#d8302a", WHITE)[i % 2])     # barrera
    ent.box(8.05, 8.3, 0, 1.1, -3.42, -3.14, "#e8b53a", "metal", True)
    for x in (0.7, 7.9):
        for i in range(6):
            ent.box(x - 0.06, x + 0.06, i * 0.38, (i + 1) * 0.38, -0.9, -0.78, ("#d8302a", WHITE)[i % 2])
    ent.luz(3.0, 3.4, 1.6, 7, "#ffdca6", 0.5, 0.0, 4.0)
    # salida
    sal = o.side((48.6, 37.6), (48.6, 31.0))
    for x in (0.2, 6.4):
        sal.box(x - 0.2, x + 0.2, 0, 3.0, -0.4, 0.0, WHITE, "plaster", True)
    sal.box(0.2, 6.4, 2.9, 3.1, -0.3, -0.1, "#8d9298", "metal")
    # ---- cuerpo del este y tira del sur
    o.box(46.5, 48.6, 0, 3.4, 37.7, 57.4, "#e9e7dd", "plaster", True)
    _cocheras(o.side((42.0, 37.9), (42.0, 57.3)), 0, 19.4, 5, (0, 2, 3))
    e2 = o.side((48.6, 57.4), (48.6, 37.7)); _zocalo(e2, 0, 19.7)
    _cocheras(o.side((38.5, 52.4), (18.5, 52.4)), 0, 20.0, 7, (1, 4))
    o.box(12.6, 48.6, 0, 2.7, 57.2, 57.4, "#eeece4", "plaster", True)
    # ---- patio de arriba: jardín en media luna con muro cubierto de enredadera, palmera y luces violetas
    cx, cz, R = 24.0, 0.6, 11.6
    pts = [(cx + R * math.cos(t), cz + R * math.sin(t)) for t in (math.pi + math.pi * i / 12 for i in range(13))]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        h = 3.0 + 1.9 * math.sin(math.pi * (i + 0.5) / 12)
        k, ln = o.side(a, b), math.dist(a, b)
        k.box(-0.05, ln + 0.05, 0, h, -0.3, 0.0, "#7f8a6a", "plaster", True)
        k.box(-0.1, ln + 0.1, 0, h, 0.0, 0.26, ("#5f8a4a", "#577f43")[i % 2], "leaves")
        for j in range(4):
            k.ball(ln * (j + 0.5) / 4, h - 0.05, 0.02, 0.42, ("#5f8a4a", "#6b9853", "#527a40")[(i + j) % 3], "leaves")
        if 1 <= i <= 10:                                                 # plantas colgantes: de noche toman la luz violeta y azul
            k.calco(ln / 2, h * 0.5, 0.31, ("gs_colgante_v", "gs_colgante_a")[i % 2], ln * 0.96, h * 0.94, luz=0.4)
        if i % 3 == 1:
            k.luz(ln / 2, 1.0, 1.4, 7, luces_v[(i // 3) % 3], 1.8, 0.3, 5.0)
    for t in range(9):                                                   # piedras del borde
        x = 16.0 + t * 2.0
        z = 0.9 + 1.0 * math.sin(math.pi * t / 8)
        o.box(x - 0.95, x + 0.95, 0, 0.34 + 0.06 * (t % 3), z - 0.2, z + 0.2, ("#a49c8c", "#8f8778", "#b5ad9c")[t % 3], "piedra")
    for x in (17.5, 21.0, 24.5, 28.0, 31.0):
        z = 2.5 + 0.7 * math.sin(math.pi * (x - 16) / 16)
        o.cyl(x, 0, z, 0.06, 0.85, WHITE, "metal")
    o.box(17.5, 31.0, 0.6, 0.63, 2.85, 2.88, "#e8e8e4", "metal")
    arb += [(*o.w(24.0, -3.6), "pindo"), (*o.w(17.4, -2.4), "pindo"), (*o.w(20.5, -4.5), "bush"), (*o.w(27.6, -4.0), "bush"),
            (*o.w(30.4, -1.6), "bush"), (*o.w(22.0, -0.6), "bush"), (*o.w(26.0, -0.8), "bush"), (*o.w(29.0, -5.5), "ligustro")]
    o.luz(24.0, 0.6, -2.6, 6, "#8a4dff", 1.6, 0.2, 7.0)
    # flecha y líneas blancas del piso
    o.box(25.0, 27.4, 0.0, 0.03, 7.0, 7.16, "#e8e8e4"); o.slab([(27.4, 6.65), (28.5, 7.08), (27.4, 7.5)], 0.0, 0.03, "#e8e8e4", tex="plain")
    for i in range(14):
        a, b = 15.4 + i * 1.25, 15.4 + (i + 1) * 1.25
        f = lambda v: 3.2 + 1.3 * math.sin(math.pi * (v - 15.4) / 17.5)
        k = o.side((a, f(a)), (b, f(b))); k.box(0, math.dist((a, f(a)), (b, f(b))), 0.0, 0.03, -0.08, 0.08, "#e8e8e4")
    o.box(33.0, 35.4, 0.0, 0.03, 38.2, 38.36, "#e8e8e4"); o.slab([(35.4, 37.85), (36.5, 38.28), (35.4, 38.7)], 0.0, 0.03, "#e8e8e4", tex="plain")
    # cantero del patio de abajo
    for x0 in range(20, 35, 2):
        for z in (40.7, 43.9):
            o.box(x0, x0 + 1.95, 0, 0.32 + 0.05 * (x0 % 3), z - 0.18, z + 0.18, ("#a49c8c", "#8f8778", "#b5ad9c")[x0 % 3], "piedra")
    arb += [(*o.w(20.8, 42.3), "ligustro"), (*o.w(34.2, 42.3), "ligustro"), (*o.w(24.6, 42.3), "bush"), (*o.w(29.6, 42.3), "bush")]
    # ---- vereda de San Luis: ligustros, baranda blanca, línea amarilla
    arb += [(*o.w(50.6, z), "ligustro") for z in (5.4, 22.4, 29.0, 40.5, 47.7, 54.0, 62.0)]
    arb += [(*o.w(50.4, 19.4), "bush"), (*o.w(46.6, 1.0 - 4.5), "cedro"), (*o.w(39.5, -6.0), "round"), (*o.w(42.5, -8.5), "tall")]
    for z0 in (17.9, 6.6):
        for i in range(6):
            t0, t1 = math.pi * i / 6, math.pi * (i + 1) / 6
            p = [(49.6 + 1.5 * math.sin(t), z0 + (1 if z0 > 10 else -1) * 0.75 * (1 - math.cos(t))) for t in (t0, t1)]
            k, ln = o.side(*p), math.dist(*p)
            for y in (0.28, 0.6):
                k.box(0, ln, y, y + 0.07, -0.03, 0.03, WHITE, "metal")
            k.box(-0.03, 0.03, 0, 0.67, -0.03, 0.03, WHITE, "metal")
    o.box(50.9, 51.1, 0, 0.03, 8.4, 16.8, "#e2b52c")
    # ---- parque y cerco de Del Niágara 6: tejido con postes de hormigón, laureles en flor y árboles
    n = o.side((-46.0, 68.0), (47.5, 68.0))
    n.box(0, 93.5, 0, 0.22, -0.1, 0.1, "#c9c3b6", "concrete")
    tejido(n, 0, 93.5, 0.0, 1.95, "#bdb8ac", 3.1, "concrete", 0.0)
    r = random.Random(9)
    for i in range(46):
        x = 34.0 + i * 0.72 + r.uniform(-0.2, 0.2)
        n.ball(x, 0.75, -0.75, 0.75, ("#4f7038", "#5d8042", "#45642f")[i % 3], "leaves")
        n.ball(x + 0.3, 1.75, -0.85 + r.uniform(-0.2, 0.2), 0.72, ("#5a7d3f", "#678c49", "#4c6e35")[i % 3], "leaves")
        for _j in range(5):                                               # flores blancas
            u, y, z = x + r.uniform(-0.4, 0.4), 1.5 + r.random() * 0.95, -0.16 - r.random() * 0.2
            n.box(u - 0.05, u + 0.05, y - 0.05, y + 0.05, z - 0.04, z + 0.04, "#f1ece6", gz=45.0)
    n.hit(34.0, 67.5, 0, 2.2, -1.4, 0.0)
    for x, z, t in ((29.0, -2.8, "round"), (22.5, -5.5, "street"), (12.0, -4.0, "round"), (71.0, -3.2, "street"), (77.5, -5.0, "round"), (86.0, -3.0, "street"), (55.0, -6.0, "round")):
        arb.append((*n.w(x, z), t))
    for x in (25.2, 74.0):
        n.cyl(x, 0, 0.9, 0.09, 6.8, "#4d7a4f", "metal"); n.hit(x - 0.1, x + 0.1, 0, 3, 0.8, 1.0)
        n.box(x - 0.05, x + 0.05, 6.7, 6.8, 0.9, 2.5, "#4d7a4f", "metal"); n.box(x - 0.13, x + 0.13, 6.6, 6.7, 2.1, 2.7, "#fff2d6", "luz")
        n.luz(x, 6.4, 2.4, 16, "#ffdca6", 1.2, 0.4)
    zona = o.poly([(-6.6, -12.4), (50.9, -12.4), (50.9, 66.4), (-6.6, 66.4)])
    media = [(x, z) for x, z in pts] + [(cx + 9.0, 1.4), (cx + 4, 2.3), (cx, 2.6), (cx - 4, 2.3), (cx - 9.0, 1.4)]
    suelo = [{"k": "green", "borde": None, "p": o.poly(media)},
             {"k": "green", "borde": None, "p": o.poly([(20.0, 40.9), (35.8, 40.9), (35.8, 43.7), (20.0, 43.7)])},
             {"k": "parking", "borde": None, "p": o.poly([(12.4, 0.4), (36.9, 0.4), (36.9, 7.4), (51.4, 7.6), (51.4, 17.2), (36.2, 17.2), (36.2, 11.6), (16.8, 11.6), (16.8, 35.0),
                                                          (36.2, 35.0), (36.2, 31.0), (51.4, 31.0), (51.4, 37.6), (42.0, 37.7), (42.0, 57.2), (12.4, 57.2)])},
             {"k": "green", "borde": None, "tras_vereda": True, "p": zona}]
    yaw = lambda dx, dz: math.degrees(math.atan2(dz, dx))
    ex, ez = o.r
    return {"aclarar": 0.62, "vereda_min": 3.0, "zona": zona, "veredas_auto": [], "suelo": suelo, "frentes": [], "piezas": o.out(),
            "arboles": [(round(x, 2), round(z, 2), t) for x, z, t in arb], "arboles_fijos": True,
            "estacionados": [[o.w(9.9, 32.6), o.w(9.9, 32.8), 1, yaw(ex, ez)], [o.w(26.4, 55.0), o.w(26.6, 55.0), 1, yaw(ex, ez) + 90]],
            "entradas": [o.poly([(50.5, 8.2), (56.0, 8.2), (56.0, 16.8), (50.5, 16.8)]), o.poly([(50.5, 31.4), (56.0, 31.4), (56.0, 37.2), (50.5, 37.2)])]}


# ================================================================ CANCHAS DOBLE 5 Y SENTILOCO (Goycoechea y Alem)

def _cancha(o: Obra, x0: float, x1: float, z0: float, z1: float) -> None:
    o.box(x0, x1, 0.0, 0.05, z0, z1, "#4c8a4a", "grass")
    cx, cz, y = (x0 + x1) / 2, (z0 + z1) / 2, (0.05, 0.065)
    t, m = 0.05, 0.9
    for a, b, c, d in ((x0 + m, x1 - m, z0 + m, z0 + m), (x0 + m, x1 - m, z1 - m, z1 - m), (x0 + m, x0 + m, z0 + m, z1 - m), (x1 - m, x1 - m, z0 + m, z1 - m), (cx, cx, z0 + m, z1 - m)):
        o.box(a - t, b + t, *y, c - t, d + t, "#eef0ec")
    for i in range(16):
        a, b = math.tau * i / 16, math.tau * (i + 1) / 16
        k = o.side((cx + 2.2 * math.cos(a), cz + 2.2 * math.sin(a)), (cx + 2.2 * math.cos(b), cz + 2.2 * math.sin(b)))
        k.box(0, 0.87, *y, -t, t, "#eef0ec")
    for x, s in ((x0 + m, 1), (x1 - m, -1)):
        for zz in (cz - 4.0, cz + 4.0):
            o.box(min(x, x + s * 4.0), max(x, x + s * 4.0), *y, zz - t, zz + t, "#eef0ec")
        o.box(x + s * 4.0 - t, x + s * 4.0 + t, *y, cz - 4.0, cz + 4.0, "#eef0ec")
        arco_futbol(o, x, cz, s)


def canchas_doble5(q: Sur) -> None:
    o = Obra(*ALEM, q.bag)
    q.suelo += [{"k": "rubber", "borde": None, "p": o.poly([(-31.4, 0.2), (0.4, 0.2), (0.4, 19.8), (-31.4, 19.8)])},
                {"k": "rubber", "borde": None, "p": o.poly([(-63.6, -2.2), (-33.6, -2.2), (-33.6, 15.6), (-63.6, 15.6)])},
                {"k": "dirt", "borde": None, "p": o.poly([(-49.0, 16.2), (-33.0, 16.2), (-33.0, 24.6), (-49.0, 24.6)])},
                {"k": "dirt", "borde": None, "tras_vereda": True, "p": o.poly([(-46.0, -8.0), (-22.0, -8.0), (-22.0, -4.6), (-46.0, -5.6)])},
                {"k": "green", "borde": None, "tras_vereda": True, "p": o.poly([(-66.0, -8.4), (3.2, -8.4), (8.0, 25.0), (-66.0, 25.0)])}]
    _cancha(o, -31.4, 0.4, 0.2, 19.8)
    _cancha(o, -63.6, -33.6, -2.2, 15.6)
    # perímetro: murete blanco con tejido, redes altas arriba
    av = o.side((3.6, 20.6), (1.0, -0.6))                                # lado de la avenida
    ln = math.dist((3.6, 20.6), (1.0, -0.6))
    av.box(0, ln, 0, 0.55, -0.1, 0.1, "#f0f0ec", "plaster", True); tejido(av, 0, ln, 0, 1.5, y=0.5); red_alta(av, 0, ln, -0.2, 8.2, 2.0)
    al = o.side((1.0, -0.6), (-31.8, -0.6))                              # lado de Alem, primera cancha
    al.box(0, 32.8, 0, 0.18, -0.08, 0.08, "#d8d5cc", "concrete"); tejido(al, 0, 32.8, 0, 1.9); red_alta(al, 0, 32.8, -0.2, 8.2, 1.9)
    a2 = o.side((-33.2, -3.0), (-64.2, -3.0))
    a2.box(0, 31.0, 0, 0.18, -0.08, 0.08, "#d8d5cc", "concrete"); tejido(a2, 0, 31.0, 0, 1.9); red_alta(a2, 0, 31.0, -0.2, 8.2, 1.9)
    for x, z0, z1 in ((-31.8, -0.6, 20.3), (-33.2, -3.0, 16.2)):         # pasillo entre las dos
        k = o.side((x, z0), (x, z1)); w = z1 - z0
        k.box(0, w, 0, 0.45, -0.1, 0.1, "#eceae4", "plaster", True); tejido(k, 0, w, 0, 1.5, y=0.4)
    red_alta(o.side((-32.5, -1.0), (-32.5, 19.5)), 0, 20.5, 0, 8.2, 2.0)
    fo = o.side((-31.8, 20.3), (3.4, 20.3)); fo.box(0, 35.2, 0, 0.45, -0.1, 0.1, "#eceae4", "plaster", True); tejido(fo, 0, 35.2, 0, 1.5, y=0.4)
    f2 = o.side((-64.2, 16.2), (-33.2, 16.2)); f2.box(0, 31.0, 0, 0.45, -0.1, 0.1, "#eceae4", "plaster", True); tejido(f2, 0, 31.0, 0, 1.5, y=0.4)
    f3 = o.side((-64.2, -3.0), (-64.2, 16.2)); tejido(f3, 0, 19.2, 0, 1.9); red_alta(f3, 0, 19.2, 0, 8.2, 1.9)
    f2.box(27.4, 28.6, 0, 0.36, 0.1, 0.75, "#d8d5cc", "concrete"); f2.box(27.6, 28.4, 0, 0.18, 0.75, 1.1, "#d8d5cc", "concrete")
    # puerta y losa de cemento sobre Alem, gabinete del medidor
    p = o.side((-31.8, -1.6), (-33.2, -1.6)); tejido(p, 0, 1.4, 0, 2.1, paso=1.4)
    o.box(-33.7, -31.3, 0, 0.09, -4.4, -2.4, "#cbc6b8", "concrete")
    o.box(-30.6, -29.8, 0, 1.75, -1.5, -0.9, "#e4e2da", "plaster", True); o.box(-30.4, -30.0, 0.95, 1.4, -1.53, -1.5, "#5a6066", "glass")
    # pared blanca con DOBLE 5 y el escudo
    pa = o.side((6.0, 25.0), (-34.0, 25.0))
    pa.box(0, 40.0, 0, 2.3, -0.2, 0.0, "#efefea", "plaster", True); pa.box(0, 40.0, 2.3, 2.38, -0.24, 0.04, "#d6d3ca", "concrete")
    pa.calco(19.0, 1.2, 0.03, "gs_doble5", 6.8, 1.94); pa.calco(28.0, 1.25, 0.03, "gs_escudo_d5", 1.6, 1.75)
    # quincho de lona azul
    k = o.side((-35.4, 18.6), (-47.6, 18.6))
    azul = "#1f4f9c"
    for a, b, z in ((0.0, 5.0, 0.0), (5.25, 12.2, 0.0)):
        k.box(a, b, 0, 0.95, z - 0.04, z + 0.04, azul, "plaster", True); k.box(a, b, 0.95, 2.15, z - 0.02, z + 0.02, "#59687a", "glass", True)
        k.box(a, b, 2.15, 3.0, z - 0.04, z + 0.04, azul, "plaster")
        k.box(a - 0.05, b + 0.05, -0.02, 0.1, z, z + 0.14, "#3a6cb8", "plaster")
        for x in (a, (a + b) / 2, b):
            k.box(x - 0.06, x + 0.06, 0, 3.0, z - 0.07, z + 0.07, "#2a5fae", "plaster")
    for x in (0.0, 12.2):
        s = k.side((x, -5.6), (x, 0.0)) if x == 0.0 else k.side((x, 0.0), (x, -5.6))
        s.box(0, 5.6, 0, 0.95, -0.04, 0.04, azul, "plaster", True); s.box(0, 5.6, 0.95, 2.15, -0.02, 0.02, "#59687a", "glass", True); s.box(0, 5.6, 2.15, 3.0, -0.04, 0.04, azul, "plaster")
    k.box(-0.1, 12.3, 0, 3.0, -5.8, -5.6, "#efefea", "plaster", True)
    k.face([(-0.5, 3.0, 0.6), (12.7, 3.0, 0.6), (12.7, 3.5, -6.0), (-0.5, 3.5, -6.0)], "#7c8389", "corrugated", 1.6)
    k.luz(6.0, 2.7, -2.5, 8, "#ffdca6", 0.8, 0.0, 3.0)
    for x, z, s in ((-30.8, -1.0, 1), (0.6, -1.0, 1), (-31.0, 21.0, -1), (2.6, 21.0, -1), (-63.8, -3.4, 1), (-63.8, 16.8, -1)):
        torre_luz(o, x, z, 9.4, VERDE_POSTE, s)
    q.trees += [(*o.w(-15.8, -6.0), "aguaribay"), (*o.w(-13.0, -5.2), "aguaribay"), (*o.w(-42.0, -6.0), "round"), (*o.w(-45.5, -6.2), "round"),
                (*o.w(-68.0, 4.0), "round"), (*o.w(-55.0, 21.0), "tall"), (*o.w(-20.0, 29.0), "round"), (*o.w(-8.0, 30.0), "round")]
    poste(o, -48.0, -8.0, 8.6, "#8a6a52")


def alem_sur() -> dict:
    """Hueco para la segunda cancha: sólo saca las casas sorteadas; lo demás lo dibuja canchas_doble5."""
    o = Obra(*ALEM)
    return {"aclarar": 0.62, "vereda_min": 3.0, "zona": o.poly([(-66.4, -7.6), (-28.0, -7.6), (-28.0, 27.0), (-66.4, 27.0)]), "veredas_auto": [], "arboles_fijos": True,
            "suelo": [{"k": "rubber", "borde": None, "p": o.poly([(-63.6, -2.2), (-33.6, -2.2), (-33.6, 15.6), (-63.6, 15.6)])},
                      {"k": "dirt", "borde": None, "p": o.poly([(-49.0, 16.2), (-33.0, 16.2), (-33.0, 24.6), (-49.0, 24.6)])},
                      {"k": "green", "borde": None, "tras_vereda": True, "p": o.poly([(-66.4, -7.6), (-28.0, -7.6), (-28.0, 27.0), (-66.4, 27.0)])}],
            "frentes": [], "piezas": []}


def sentiloco(q: Sur) -> None:
    """Esquina NO de Alem: bar pintado de gris oscuro (ene 2026; antes verde) y el edificio negro de dos plantas de al lado."""
    o = Obra((round(ALEM[0][0] - 0.9 * 0.921 - 40.2 * 0.389, 2), round(ALEM[0][1] + 0.9 * 0.389 - 40.2 * 0.921, 2)), ALEM[1], q.bag)      # x = 0 en la esquina, z = 0 en el frente
    G1, G2 = "#55595f", "#44474c"
    q.suelo += [{"k": "dirt", "borde": None, "tras_vereda": True, "p": o.poly([(-28.6, 0.0), (-14.6, 0.0), (-14.6, 5.4), (-28.6, 5.4)])},
                {"k": "concrete", "borde": None, "tras_vereda": True, "p": o.poly([(-7.4, 0.0), (-4.2, 0.0), (-3.0, 5.4), (-6.4, 5.4)])},
                {"k": "green", "borde": None, "tras_vereda": True, "p": o.poly([(-14.6, 0.0), (0.4, 0.0), (0.4, 5.4), (-14.6, 5.4)])}]
    # salón atrás, muros a los costados y el frente que sobresale
    o.box(-14.4, -0.3, 0, 3.0, -13.0, -0.4, G2, "plaster", True)
    o.box(-14.4, -8.2, 0, 2.75, -0.4, 0.0, G2, "plaster", True); o.box(-3.6, 0.0, 0, 2.9, -0.4, 0.0, G2, "plaster", True)
    o.box(-8.2, -3.6, 0, 4.3, -1.2, 0.35, G1, "plaster", True)
    o.box(-8.25, -3.55, 4.25, 4.36, -1.25, 0.4, "#45494f", "plaster")
    o.calco(-5.9, 3.45, 0.38, "gs_sentiloco", 4.3, 0.86, luz=0.75)
    o.box(-7.2, -4.6, 0.0, 2.45, 0.35, 0.39, "#15171a", "metal"); o.box(-7.35, -4.45, 2.45, 2.6, 0.33, 0.5, "#191b1e", "metal")
    bars(o, -7.15, -4.65, 0.05, 2.4, 0.44, "#0f1012", 0.17, 0.035)
    for x in (-7.2, -5.9, -4.6):
        o.box(x - 0.05, x + 0.05, 0, 2.45, 0.38, 0.48, "#0f1012", "metal")
    o.box(-4.25, -4.0, 1.5, 1.9, 0.35, 0.39, "#c8302c")
    o.calco(-1.85, 1.45, 0.03, "gs_mural_boina", 2.7, 2.75); o.calco(-10.6, 1.35, 0.03, "gs_mural_sombrero", 1.9, 2.6)
    o.luz(-5.9, 3.9, 1.4, 9, "#ffdca6", 1.0, 0.0, 4.4); o.box(-6.1, -5.7, 4.36, 4.46, 0.35, 0.8, "#fff0d2", "luz")
    for x0, x1 in ((-7.6, -6.6), (-4.0, -3.0)):                          # barandas de la rampa de lajas
        k = o.side((x0, 0.5), (x1, 5.0)); k.rail(0, math.dist((x0, 0.5), (x1, 5.0)), 0.0, 0.0, "#1d1f22", 0.9, 2.2)
    banano(o, -11.4, 3.6, 4.2, 3); banano(o, -12.2, 3.2, 3.2, 4)
    for x, z, t in ((-14.0, 2.0, "bush"), (-8.6, 1.4, "bush")):
        q.trees.append((*o.w(x, z), t))
    palmita(o, -9.3, 1.5, 5.6, 1); palmita(o, -13.7, 1.4, 5.8, 2)
    # edificio negro: portones abajo, planta alta abierta y techo de cañas a la derecha
    N = "#4c4849"
    o.box(-28.6, -14.6, 0, 2.95, -9.0, 0.0, N, "plaster", True); o.box(-28.6, -14.6, 2.95, 3.3, -9.0, 0.15, "#3a3738", "plaster")
    for a, b in ((-28.2, -24.6), (-24.0, -20.2)):
        o.box(a, b, 0.05, 2.5, 0.0, 0.05, "#201f21", "garage")
    o.box(-19.0, -15.2, 0.05, 2.55, 0.0, 0.06, "#1b1a1c", "corrugated"); o.box(-19.2, -15.0, 2.55, 2.75, 0.0, 0.1, "#403d3e")
    o.calco(-22.6, 1.35, 0.07, "gs_graffiti2", 1.5, 1.1)
    o.box(-28.6, -19.6, 3.3, 4.1, -0.25, 0.0, N, "plaster"); o.box(-28.6, -19.6, 5.75, 6.15, -9.0, 0.2, "#3a3738", "plaster")
    for x in (-28.5, -24.2, -19.8):
        o.box(x - 0.16, x + 0.16, 4.1, 5.75, -0.3, 0.0, "#6b6664", "plaster")
    o.box(-28.6, -19.6, 3.3, 5.75, -9.0, -5.0, "#1e1d1f", "plaster")
    for x in (-19.4, -14.8):
        o.box(x - 0.06, x + 0.06, 3.3, 5.6, -0.2, -0.08, "#5d4a3a", "slats")
    o.face([(-19.6, 5.65, 0.5), (-14.4, 5.65, 0.5), (-14.4, 6.0, -5.0), (-19.6, 6.0, -5.0)], "#d9c49a", "slats", 0.8)
    o.rail(-19.5, -14.7, 3.3, -0.1, "#1d1f22", 1.0, 1.2, False)
    o.box(-16.9, -16.4, 2.0, 2.2, 0.06, 0.1, "#3f9a52"); o.box(-16.0, -15.7, 1.95, 2.3, 0.06, 0.1, "#d8322e")
    poste(o, -14.2, 5.0, 8.4, "#aaa69c")


# ================================================================ CONSTANTINA, LOMITERÍA Y LOCAL BLANCO

def constantina(q: Sur) -> None:
    d = 10.0
    q.suelo_sw(853.0, 890.0, 5.4, 10.4, "concrete")
    # lomitería de la derecha: columna verde, toldo naranja y cartel de lona
    kl = q.lote_sw("lomos", 856.5, 868.5, 9.5, 3.4, "#e9e7e1", [B(11.45, 12.0, 0, 3.4, 0, 0.1, "#e9e7e1"), B(0.0, 0.75, 0, 3.4, 0, 0.12, "#58c23c")], d=d)
    kl.box(0.75, 12.0, 2.45, 3.0, 0.0, 0.5, "#d9692a", "plaster")
    for a, b in ((1.0, 3.8), (4.2, 5.7), (6.2, 11.2)):
        kl.box(a, b, 0.7 if b != 5.7 else 0.05, 2.4, 0.0, 0.04, "#8b979f", "glass"); bars(kl, a, b, 0.7 if b != 5.7 else 0.05, 2.4, 0.09, "#e6e6e2", 0.22, 0.03)
        for y in (0.9, 1.6, 2.35):
            kl.box(a, b, y, y + 0.04, 0.07, 0.11, "#e6e6e2", "metal")
    kl.box(0.3, 9.7, 3.0, 4.75, 0.05, 0.2, "#e9e9e6", "metal"); kl.calco(5.0, 3.88, 0.22, "gs_lomos", 9.1, 1.6, luz=0.6)
    for x in (0.35, 9.65):
        kl.box(x - 0.05, x + 0.05, 3.0, 4.8, 0.02, 0.24, "#7d8388", "metal")
    # Constantina: todo rojo, tres paños de cartel, toldo corrido
    R = "#c9222a"
    kc = q.lote_sw("constantina", 868.5, 878.5, 9.5, 3.4, R, d=d)
    kc.box(0.0, 10.0, 2.95, 4.25, 0.0, 0.18, "#d8232b", "metal"); kc.box(3.45, 6.75, 2.95, 4.65, 0.18, 0.42, "#cf1f28", "metal")
    for x in (1.72, 8.38):
        kc.calco(x, 3.62, 0.2, "gs_coca_magia", 3.2, 1.2, luz=0.7)
    kc.calco(5.1, 3.85, 0.44, "gs_constantina", 3.2, 1.45, luz=0.75)
    kc.face([(-0.15, 2.25, 1.35), (10.15, 2.25, 1.35), (10.15, 2.95, 0.05), (-0.15, 2.95, 0.05)], "#d12a30", "plain")
    kc.box(-0.15, 10.15, 2.05, 2.27, 1.33, 1.36, "#c0222a")
    for a, b, y0 in ((0.5, 3.6, 0.95), (6.7, 9.4, 0.75)):
        kc.box(a, b, y0, 2.3, 0.0, 0.05, "#2a2f35", "glass"); kc.box(a - 0.05, b + 0.05, y0 - 0.06, y0, 0, 0.1, "#8f1a20")
    kc.box(4.3, 5.9, 0.05, 2.35, 0.0, 0.04, "#17181b"); kc.box(4.2, 4.32, 0, 2.4, 0, 0.12, "#a51c23"); kc.box(5.88, 6.0, 0, 2.4, 0, 0.12, "#a51c23")
    kc.calco(1.05, 0.72, 0.06, "gs_coca_afiche", 0.95, 1.15); kc.calco(3.1, 2.12, 0.07, "gs_kiosco", 0.8, 0.24, luz=0.9); kc.calco(9.72, 1.35, 0.06, "gs_coca_botellas", 0.5, 0.75)
    for x in (1.75, 2.3):
        banqueta(kc, x, 0.55, "#c08a52", "#b98048")
    kc.cyl(3.75, 0, 0.7, 0.24, 0.75, "#d9dccf", "plain"); kc.cyl(3.75, 0.75, 0.7, 0.27, 0.12, "#26282b", "plain")
    for x in (6.7, 8.6):                                                  # mesas altas rojas con banquetas
        kc.box(x - 0.3, x + 0.3, 1.02, 1.06, 0.45, 1.05, "#d22f2f"); kc.box(x - 0.04, x + 0.04, 0, 1.02, 0.7, 0.8, "#b5222a", "metal")
        for dx in (-0.55, 0.55):
            silla(kc, x + dx, 0.75, (1 if dx > 0 else -1, 0), 0.0, "#d22f2f", "#b5222a", 0.72)
    for x in (0.4, 5.0, 9.7):
        juego(kc, x, 3.7, somb="#d12a30", logo="gs_coca_blanca")
    kc.cyl(1.9, 4.2, -4.5, 0.85, 1.5, "#eceae4", "plaster"); kc.box(1.0, 2.8, 3.4, 4.2, -5.4, -3.6, "#e2dfd6", "plaster")
    kc.luz(5.0, 3.0, 1.2, 9, "#ffd9b0", 1.1, 0.0, 4.6)
    # local blanco de la izquierda, con alero de chapa
    kb = q.lote_sw("blanco_1975", 878.5, 888.5, 9.5, 3.3, "#eeefec", d=d)
    kb.face([(-0.1, 2.75, 1.3), (10.1, 2.75, 1.3), (10.1, 3.15, 0.0), (-0.1, 3.15, 0.0)], "#dfe3e6", "corrugated", 1.4)
    for a, b, y0 in ((0.6, 4.4, 0.5), (5.0, 7.4, 0.5), (8.0, 9.2, 0.05)):
        kb.box(a, b, y0, 2.5, 0.0, 0.05, "#39424a" if b < 9 else "#1f2327", "glass"); bars(kb, a, b, y0, 2.5, 0.09, "#4a4f55", 0.2)


# ================================================================ TIRA BLANCA: MOTO REPUESTOS, MI GORDA BELLA, BIJOU Y FARMACIA

def tira_gorda_bella(q: Sur) -> None:
    d, H = 13.4, 0.56
    s0, s1 = 938.0, 1005.0
    q.suelo_sw(s0, s1, 5.4, d, "concrete")
    a, b, k = q.eje_sw(s0, s1, d)
    w = math.dist(a, b)
    gris = "#a9aaa6"
    k = q.lote_sw("tira_blanca_2120", s0, s1, 12.5, 6.5, "#eef0ef",
                  [B(0, w, 3.35, 4.05, 0, 0.5, gris, "concrete"), B(w - 14.0, w, 4.05, 6.2, 0, 0.18, "#22262c", "glass"), B(w - 14.0, w, 2.75, 3.35, 0, 0.25, "#c9302c")]
                  + vid(w, "............VPVPVP", 2.7, 0.65) + alto(w - 15.0, 11, 4.55, 5.65, WHITE, 1.5), d=d)
    k.box(0, w, 0, H, 0, 3.0, "#b7b1a2", "concrete", True)
    k.box(0.0, w, H, H + 0.02, 0.0, 3.0, "#bdb8aa", "pavers")
    k.stairs(9.0, 27.5, 3.0 + 4 * 0.38, 3.0, H, 4, "#b0a998")
    k.stairs(w - 13.0, w - 2.0, 3.0 + 4 * 0.38, 3.0, H, 4, "#b0a998")
    for x0, x1 in ((0.0, 8.8), (27.7, w - 13.2)):                         # canteros a los lados de la escalinata
        k.box(x0, x1, 0, H - 0.05, 3.0, 4.2, "#9d9787", "concrete", True); k.box(x0 + 0.12, x1 - 0.12, H - 0.06, H + 0.02, 3.05, 4.08, "#7c8a4a", "grass")
        for i in range(int((x1 - x0) / 1.7)):
            k.ball(x0 + 0.9 + i * 1.7, H + 0.1, 3.6, 0.32, ("#7f8f45", "#a08f56")[i % 2], "grass")
    y0 = H
    neg = "#2b2d30"
    for x in (0.3, 9.0, 18.0, 27.2, 36.4):                               # columnas entre locales
        k.box(x - 0.25, x + 0.25, y0, 3.35, 0, 0.3, "#5a5d60", "plaster")
    # Moto Repuestos
    k.box(0.55, 8.75, 2.75, 3.35, 0, 0.4, "#c4261f"); k.calco(4.65, 3.05, 0.42, "gs_motorep", 8.0, 0.6, luz=0.5)
    for u0, u1, c in ((0.7, 2.9, "#b3231d"), (3.0, 6.6, "#39444d")):
        k.box(u0, u1, y0 + (0.05 if u0 < 1 else 0.35), 2.68, 0, 0.06, c, "glass" if u0 > 1 else "door")
    k.box(6.8, 8.2, y0, 2.4, 0.3, 0.75, "#eef0f0", "metal")
    # Mi Gorda Bella: frente rojo, paño con el logo, vidriera con cuadritos y reja en la puerta
    k.box(9.25, 17.75, 2.75, 3.4, 0, 0.45, "#c6202c"); k.calco(13.5, 3.08, 0.47, "gs_gorda", 8.3, 0.6, luz=0.55)
    k.box(9.4, 17.6, y0, y0 + 0.35, 0, 0.16, "#222428", "plaster")
    k.box(9.5, 12.1, y0 + 0.35, 2.7, 0, 0.08, "#d42a35"); k.calco(10.8, 1.82, 0.1, "gs_gorda_logo", 2.35, 1.72, luz=0.4)
    k.box(12.1, 15.4, y0 + 0.35, 2.7, 0, 0.05, "#4d4238", "glass")
    for i in range(6):
        k.box(12.1 + i * 0.66 - 0.02, 12.1 + i * 0.66 + 0.02, y0 + 0.35, 2.7, 0.05, 0.09, "#5a2a24")
    for y in (1.5, 2.1):
        k.box(12.1, 15.4, y, y + 0.03, 0.05, 0.09, "#5a2a24")
    for i, (x, y, c) in enumerate(((12.6, 2.25, WHITE), (13.0, 1.9, "#f0a03c"), (13.5, 2.3, "#f4e9a0"), (13.9, 1.85, WHITE), (14.6, 1.5, "#d8302c"), (13.2, 1.25, "#c99a62"))):
        k.box(x - 0.17, x + 0.17, y - 0.12, y + 0.12, 0.05, 0.1, c)
    k.box(15.6, 17.4, y0 + 0.02, 2.65, 0, 0.05, "#2f3a40", "glass"); bars(k, 15.6, 17.4, y0 + 0.02, 2.65, 0.12, "#16181a", 0.2, 0.03)
    for x, z in ((10.6, 0.55), (11.6, 0.55)):                             # aires acondicionados sobre el alero
        k.box(x - 0.42, x + 0.42, 4.05, 4.65, 0.1, 0.45, "#e6e8e8", "metal"); k.cyl(x - 0.1, 4.12, 0.46, 0.02, 0.45, "#5a5f63", "metal")
    pts = [(9.0 + i * 0.75, 3.5 + 0.28 * abs(math.sin(i * math.pi / 4))) for i in range(25)]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):                          # guirnalda de lamparitas
        bar(k, xa, ya, xb, yb, 1.1, 0.02, "#1b1c1e"); k.box(xa - 0.035, xa + 0.035, ya - 0.11, ya - 0.02, 1.065, 1.135, "#ffeec2", "luz")
    k.luz(11.5, 3.3, 1.3, 7, "#ffd9a0", 1.0, 0.0, 4.0); k.luz(20.0, 3.3, 1.3, 7, "#ffd9a0", 0.9, 0.0, 4.0)
    # bijou
    k.box(18.25, 26.95, 2.75, 3.35, 0, 0.4, "#17181c"); k.calco(22.6, 3.05, 0.42, "gs_bijou", 8.4, 0.58, luz=0.55)
    k.box(18.4, 26.8, y0, y0 + 0.35, 0, 0.16, "#3a3d41", "plaster")
    for a_, b_ in ((18.5, 19.9), (20.1, 23.2), (23.4, 26.7)):
        k.box(a_, b_, y0 + 0.35, 2.68, 0, 0.05, "#333c42", "glass"); k.box(a_ - 0.04, a_ + 0.04, y0, 2.7, 0, 0.1, neg)
    k.calco(22.0, 2.32, 0.07, "gs_oroplata", 2.0, 0.56); k.box(23.7, 25.0, 1.15, 1.9, 0.05, 0.08, "#e08a2c"); k.box(25.2, 26.4, 1.05, 2.0, 0.05, 0.08, "#3a2b1f")
    # farmacia con la K y persiana de reja blanca
    k.box(27.45, 36.15, 2.75, 3.45, 0, 0.42, "#f2f4f3"); k.calco(30.0, 3.1, 0.44, "gs_farma_k", 0.62, 0.62, luz=0.8); k.calco(33.3, 3.1, 0.44, "gs_farmacia_llano", 3.4, 0.62, luz=0.7)
    k.box(27.7, 35.9, y0 + 0.05, 2.68, 0, 0.05, "#8fa3ad", "glass"); bars(k, 27.7, 31.0, y0 + 0.05, 2.68, 0.12, WHITE, 0.24, 0.035)
    for i in range(9):
        k.box(27.7, 31.0, y0 + 0.15 + i * 0.24, y0 + 0.18 + i * 0.24, 0.1, 0.14, WHITE, "metal")
    # sillas: arriba, en el frente de Gorda Bella hasta el local de la derecha; abajo, mesas con sombrilla en la vereda
    for x in (10.3, 12.4, 14.5, 18.9, 21.0, 23.1, 25.2):
        juego(k, x, 1.75, y0 + 0.02, "#b9202b", "#7a4e34", "#1f2124")
    for x in (10.6, 14.6, 18.6, 22.6, 26.6):
        juego(k, x, 5.75, 0.0, "#b9202b", "#7a4e34", "#e4e4e0", "#c6202c")
    for x in (8.6, 28.0, 46.0):                                           # pindós al pie
        q.trees.append((*k.w(x, 5.0), "pindo"))


# ================================================================ FRENTE OXIDADO CON BANANEROS (2106) Y EL GERA

def oxidado(q: Sur) -> None:
    d = 11.2
    q.suelo_sw(1060.5, 1084.5, 5.4, 8.1, "concrete")
    k = q.eje_sw(1060.5, 1084.5, d)[2]
    GR = "#565b60"
    q.lote_sw("oxidado_2106", 1066.8, 1073.4, 11.0, 4.1, "#5b6065", [B(-0.05, 6.65, 3.95, 4.15, 0, 0.1, "#393c40", "concrete")], d=d)
    # x del frente: 11.1 a 17.7
    k.box(12.1, 16.7, 2.72, 3.72, 0.0, 0.14, "#7a3d22", "metal"); k.calco(14.4, 3.22, 0.16, "gs_oxido", 4.5, 0.95)
    k.box(12.5, 16.3, 0.0, 2.5, 0.0, 0.05, "#5a3222", "metal"); k.calco(14.4, 1.25, 0.07, "gs_puerta_oxido", 3.7, 2.45)
    k.box(11.1, 17.7, 2.5, 2.6, 0, 0.12, "#2a2d30")
    # muro de atrás, canteros de los dos lados y la rampa del medio
    k.box(4.4, 11.1, 0, 2.3, -0.3, -0.1, GR, "plaster", True); k.box(17.7, 21.4, 0, 2.3, -0.3, -0.1, GR, "plaster", True)
    for a, b in ((2.0, 11.9), (16.9, 21.8)):
        k.box(a, b, 0, 0.72, 2.85, 3.05, GR, "plaster", True); k.box(a, a + 0.2, 0, 0.72, 0.0, 3.05, GR, "plaster", True); k.box(b - 0.2, b, 0, 0.72, 0.0, 3.05, GR, "plaster", True)
        k.box(a + 0.2, b - 0.2, 0, 0.5, -0.1, 2.85, "#7d9a52", "grass", True)
        for i in range(int((b - a) / 0.9)):
            k.ball(a + 0.7 + i * 0.9, 0.55, 2.3 - (i % 3) * 0.5, 0.25, ("#7ea94a", "#6b9640", "#8db556")[i % 3], "grass")
    k.ramp(12.1, 16.7, 4.6, 0.0, 0.02, 0.12, "#8e887c")
    for x in (12.7, 14.4, 16.1):
        r = k.side((x, 0.3), (x, 4.4)); r.rail(0, 4.1, 0.08, 0.0, "#1d1f22", 0.95, 2.05)
    for i, (x, z, h) in enumerate(((3.2, 1.3, 3.8), (4.8, 0.8, 4.6), (6.3, 1.8, 4.2), (7.8, 0.9, 5.0), (9.3, 1.7, 4.4), (10.6, 0.9, 4.8),
                                   (17.9, 1.5, 4.5), (19.2, 0.9, 5.0), (20.6, 1.7, 4.2), (21.1, 0.7, 4.7))):
        banano(k, x, z, h, i, 0.5)
    k.cyl(18.9, 0.5, 2.35, 0.04, 0.8, "#24262a", "metal"); k.box(18.7, 19.1, 1.3, 1.5, 2.2, 2.5, "#d9d4c4", "plain"); k.box(18.62, 19.18, 1.5, 1.6, 2.1, 2.6, "#7a4a30", "slats")
    k.luz(18.9, 1.5, 2.9, 4, "#ffd9a0", 0.6, 0.12, 2.0)
    q.arbol_sw(1072.0, 25.0, "round"); q.arbol_sw(1079.0, 27.0, "tall")
    # cercos de palos y pared roja que sigue hacia El Gera
    troncos(k, 21.8, 23.95, 0.1); troncos(k, 1.0, 4.3, 0.0, 2.3)
    k.box(-1.6, 0.9, 0, 2.6, -0.2, 0.05, "#a81f22", "plaster", True)
    # mesa de madera con bancos en la vereda
    k.box(3.2, 4.9, 0.74, 0.79, 3.75, 4.35, "#9a4a2a", "slats"); k.hit(3.2, 4.9, 0, 0.8, 3.75, 4.35)
    for x in (3.35, 4.75):
        k.box(x - 0.03, x + 0.03, 0, 0.74, 3.8, 4.3, "#1f2124", "metal")
    for z in (3.4, 4.7):
        k.box(3.2, 4.9, 0.42, 0.47, z - 0.13, z + 0.13, "#9a4a2a", "slats")
        for x in (3.35, 4.75):
            k.box(x - 0.03, x + 0.03, 0, 0.42, z - 0.1, z + 0.1, "#1f2124", "metal")


def el_gera(q: Sur) -> None:
    d = 10.2
    q.suelo_sw(1084.5, 1101.0, 5.4, 14.0, "concrete")
    k = q.lote_sw("el_gera", 1086.6, 1092.6, 5.5, 2.95, "#b5262a", d=d)
    k.box(1.0, 2.1, 0.05, 2.15, 0, 0.05, "#2b1d1a"); k.box(3.0, 5.2, 1.0, 2.1, 0, 0.06, "#6f7f86", "glass")      # puerta y ventana con reja
    k.box(2.9, 5.3, 0.94, 1.02, 0, 0.14, "#c9ccca", "metal"); bars(k, 3.0, 5.2, 1.0, 2.1, 0.1, "#d8dad8", 0.24, 0.025)
    k.calco(4.1, 0.55, 0.07, "gs_gera_chico", 2.3, 0.78)
    for x, n in ((0.25, "gs_v_lacteos"), (0.72, "gs_v_fiambres"), (2.5, "gs_v_cigarrillo"), (5.6, "gs_v_panchos")):
        k.calco(x, 1.75, 0.07, n, 0.3, 1.6)
    # cartel grande sobre postes blancos y techo hasta el local
    k.box(-0.3, 6.5, 2.55, 4.15, 3.25, 3.42, "#cf2a2c", "metal"); k.calco(3.1, 3.35, 3.44, "gs_gera", 6.7, 1.55, luz=0.75)
    k.box(-0.3, 6.5, 2.75, 2.82, 0.0, 3.25, "#8d9298", "corrugated")
    for x in (-0.1, 3.1, 6.3):
        k.box(x - 0.045, x + 0.045, 0, 2.55, 3.28, 3.37, WHITE, "metal", True)
    for x in (1.5, 5.2):
        k.box(x - 0.03, x + 0.03, 4.15, 5.3, 3.3, 3.36, "#6d7277", "metal"); k.box(x - 0.16, x + 0.16, 5.2, 5.4, 3.3, 3.55, "#3a3d42", "metal")
    k.luz(3.1, 2.4, 1.8, 8, "#ffe2b8", 1.1, 0.0, 4.2)
    # barra negra con banquetas
    k.box(0.0, 6.2, 1.03, 1.09, 3.0, 3.28, "#24262a", "slats"); k.hit(0.0, 6.2, 0, 1.09, 3.05, 3.3)
    for x in (0.7, 1.7, 2.6, 3.8, 4.7, 5.6):
        banqueta(k, x, 3.62)
    for x, z in ((7.6, 2.4), (7.6, 0.6), (5.4, 1.5)):
        juego(k, x, z, 0.0, "#cf2a2c", "#9a4a2a" if z != 0.6 else "#cf2a2c", "#b5222a")
    k.cyl(3.5, 0, 2.6, 0.22, 0.7, "#1c1d1f", "metal")
    # galpón de la izquierda con lona verde y techo gris
    g = q.eje_sw(1093.2, 1100.6, d)[2]
    g.box(0.0, 2.6, 0, 2.35, 1.0, 1.08, "#3f6a50", "plaster", True); g.box(2.6, 2.7, 0, 2.5, 1.0, 1.1, "#5d6266", "metal"); g.box(7.2, 7.3, 0, 2.5, 1.0, 1.1, "#5d6266", "metal")
    g.box(2.7, 5.2, 0.05, 2.3, 1.03, 1.06, "#7a7f82", "reja", True)
    g.face([(-0.2, 2.45, 1.7), (7.4, 2.45, 1.7), (7.4, 2.95, -3.0), (-0.2, 2.95, -3.0)], "#a7aeb0", "corrugated", 1.6)
    g.box(-0.1, 7.3, 0, 2.7, -3.2, -3.0, "#8a5c44", "brick", True); g.box(-0.1, 0.05, 0, 2.6, -3.0, 1.0, "#b8b2a4", "plaster", True)
    g.box(1.2, 2.4, 3.0, 4.1, -2.8, -1.6, "#e4e2da", "plaster")
    g.box(5.6, 6.9, 0.42, 0.47, 2.2, 2.5, "#9a4a2a", "slats"); g.box(5.7, 5.76, 0, 0.42, 2.22, 2.48, "#1f2124"); g.box(6.74, 6.8, 0, 0.42, 2.22, 2.48, "#1f2124")
    q.arbol_sw(1090.0, 19.0, "round")
    poste(k, 6.9, 3.5, 8.6, "#dcdad2"); poste(k, 7.7, 3.6, 7.6, "#a3937f")


def granja_frente(k: Obra) -> None:
    """Lo que se ve del local de techo negro desde 2106: heladera de gaseosas y obra con columnas y baranda arriba."""
    k.box(0.4, 1.5, 0.1, 1.95, 0.32, 0.36, "#f1f1ee"); k.calco(0.95, 1.1, 0.38, "gs_coca_afiche", 0.95, 1.6)
    for y in (6.2, 6.6, 7.0):
        k.box(2.0, 21.0, y, y + 0.04, -4.06, -4.02, "#26282c", "metal")


# ================================================================ EMUN PÁDEL

def palmita(o: Obra, x: float, z: float, h: float = 2.2, sem: int = 0) -> None:
    """Palmera chica de jardín."""
    o.cyl(x, 0, z, 0.10, h * 0.5, "#8a7a5a", "bark")
    for i in range(26):
        a, ln = math.tau * i * 0.382 + sem, h * (0.62 + 0.08 * (i % 3))
        dx, dz, w, e = math.cos(a), math.sin(a), 0.055 + 0.008 * h, 0.55 + 0.9 * i / 26
        pts = [(0.0, 0.0), (0.35, 0.42 * e), (0.70, 0.34 * e), (0.98, -0.18 + 0.25 * e)]
        for j, ((d0, u0), (d1, u1)) in enumerate(zip(pts, pts[1:])):
            k0, k1 = (0.3, 1.2, 1.0)[j] * w, (1.2, 1.0, 0.2)[j] * w
            o.face([(x + dx * ln * d + dz * k, h * 0.5 + ln * u, z + dz * ln * d - dx * k) for d, u, k in ((d0, u0, -k0), (d0, u0, k0), (d1, u1, k1), (d1, u1, -k1))],
                   ("#7fa04a", "#8fae55", "#6d9142")[i % 3], "plain")


def emun(q: Sur, ke: Obra) -> None:
    """s = 919..945 (ene 2026): pilares negros, dos canchas verdes de vidrio, cartel azul de costado y galpón negro. El talud del pasto no se hace: el juego es plano."""
    for i, x in enumerate((3.0, 7.2)):
        ke.box(x - 0.42, x + 0.42, 0.0, 2.0, -0.45, 0.35, "#1d1f22", "piedra", True)
        if i:
            ke.calco(x, 1.75, 0.37, "gs_2013", 0.5, 0.2)
    for x, h in ((11.8, 1.6), (18.0, 1.7), (18.25, 1.5)):                 # palos viejos del cerco
        ke.box(x - 0.08, x + 0.08, 0, h, -0.3, -0.14, "#a59b88", "slats", True)
    ke.box(18.4, 23.5, 0, 0.16, -0.3, -0.14, "#cfcbbf", "concrete")
    for i, (x, z, h) in enumerate(((0.6, -2.4, 3.6), (6.6, -3.4, 3.2), (13.0, -2.6, 2.7), (20.3, -2.7, 3.6))):
        palmita(ke, x, z, h, i)
    r = random.Random(3)                                                  # mata tupida de la derecha
    for i in range(34):
        a, u = r.uniform(0, math.tau), r.random()
        ke.ball(23.9 + 1.5 * math.cos(a) * u ** 0.5, 0.5 + 1.7 * (1 - u) + 0.2 * r.random(), -1.5 + 1.1 * math.sin(a) * u ** 0.5, 0.62, ("#5f8f3c", "#6d9e46", "#4f7e33")[i % 3], "leaves")
    ke.hit(22.6, 25.2, 0, 2.2, -2.6, -0.4)
    c = ke.side((21.7, -6.0), (25.5, -3.0))                               # cartel azul, girado hacia el que viene del centro
    c.box(0, 4.84, 3.1, 5.3, -0.16, 0.0, "#2a6fbe", "metal"); c.calco(2.42, 4.2, 0.02, "gs_emun2", 4.8, 2.15, luz=0.6)
    for a, b, y0, y1 in ((-0.12, 0.02, 0.0, 5.45), (4.82, 4.96, 0.0, 5.45)):
        c.box(a, b, y0, y1, -0.2, 0.06, "#8a7a5c", "slats", True)
    c.box(-0.12, 4.96, 5.3, 5.45, -0.2, 0.06, "#8a7a5c", "slats")
    q.trees.append((*ke.w(25.0, -6.6), "pindo"))
    # galpón negro del fondo
    ke.box(1.0, 25.0, 0.0, 7.2, -44.5, -31.0, "#1e2024", "corrugated", True); ke.box(0.9, 25.1, 7.2, 7.35, -44.6, -30.9, "#2b2e33", "metal")
    ke.box(3.0, 23.0, 2.9, 3.4, -31.0, -30.9, "#2a62b0", "metal")
    # canchas: el eje x entra al lote (d = 12..22 y 26..36), el largo va paralelo a la avenida
    a, b = G_ne(945.0, 6.0), G_ne(945.0, 36.0)
    k = Obra(a, (b[0] - a[0], b[1] - a[1]), q.bag)
    z0, z1, neg = -24.0, -4.0, "#1b1d20"
    for x0 in (6.0, 20.0):
        x1 = x0 + 10.0
        k.box(x0, x1, 0.0, 0.12, z0, z1, "#7fb58a", "concrete")
        for u0, u1, v0, v1 in ((x0 + 4.97, x0 + 5.03, z0 + 3.0, z1 - 3.0), (x0, x1, z0 + 2.97, z0 + 3.03), (x0, x1, z1 - 3.03, z1 - 2.97)):
            k.box(u0, u1, 0.12, 0.135, v0, v1, "#eef0ec")
        zc = (z0 + z1) / 2                                                # red
        k.box(x0, x1, 0.12, 0.95, zc - 0.012, zc + 0.012, "#33383c", "reja", True); k.box(x0, x1, 0.95, 1.02, zc - 0.025, zc + 0.025, WHITE)
        for x in (x0, x1):                                                # largos: vidrio en las puntas, malla al medio y banda negra arriba
            k.hit(x - 0.05, x + 0.05, 0, 3.4, z0, z1)
            for y in (0.12, 2.98):
                k.box(x - 0.03, x + 0.03, y, y + 0.05, z0, z1, "#2f7a68", "metal")
            m = k.side((x, z0), (x, z1)) if x == x0 else k.side((x, z1), (x, z0))
            for u in (1, 5, 8):
                m.calco(1.0 + 2 * u, 1.58, 0.02, "gs_reflejo", 1.9, 2.7)
            for i in range(11):
                v = z0 + 2.0 * i
                k.box(x - 0.045, x + 0.045, 0.0, 3.45, v - 0.045, v + 0.045, neg if i % 2 == 0 else "#2f7a68", "metal")
            for v0, v1 in ((z0, z0 + 5.6), (z1 - 5.6, z1)):
                k.box(x - 0.04, x + 0.04, 3.02, 3.44, v0, v1, neg)
        for v in (z0, z1):
            k.hit(x0, x1, 0, 4.0, v - 0.05, v + 0.05); k.box(x0, x1, 3.0, 4.0, v - 0.02, v + 0.02, "#22252a", "reja"); k.box(x0, x1, 2.98, 3.03, v - 0.03, v + 0.03, "#2f7a68", "metal")
            for i in range(6):
                k.box(x0 + 2 * i - 0.045, x0 + 2 * i + 0.045, 0, 4.0, v - 0.045, v + 0.045, neg, "metal")
        fr = k.side((x0 - 0.05, z0), (x0 - 0.05, z1))
        for x in (1.4, 4.2, 15.8, 18.6):
            fr.calco(x, 3.23, 0.0, "gs_powerade", 2.0, 0.3)
        fr.box(0.0, 20.0, 0, 0.1, 0.0, 0.05, "#c9c6bc", "concrete")
        for x, s in ((0.0, 1), (20.0, -1)):                               # paños altos de red en las esquinas
            for u in (0.0, 1.5):
                fr.box(x + s * u - 0.04, x + s * u + 0.04, 3.4, 6.6, -0.1, -0.02, neg, "metal")
            for bk in (False, True):
                fr.calco(x + s * 0.75, 5.0, -0.06, "gs_tejido", 1.5, 3.1, back=bk)
        for v, zz in ((z0 + 5.0, x0 - 0.2), (z1 - 5.0, x0 - 0.2), (z0 + 5.0, x1 + 0.2), (z1 - 5.0, x1 + 0.2)):       # torres en T
            k.cyl(zz, 0, v, 0.07, 6.6, neg, "metal"); k.box(zz - 0.05, zz + 0.05, 6.5, 6.6, v - 0.65, v + 0.65, neg, "metal")
            for w in (-0.45, 0.45):
                k.box(zz - 0.16, zz + 0.16, 6.6, 6.72, v + w - 0.2, v + w + 0.2, "#2d3035", "metal"); k.box(zz - 0.12, zz + 0.12, 6.55, 6.6, v + w - 0.16, v + w + 0.16, "#fff6df", "luz")
        k.luz((x0 + x1) / 2, 6.0, z0 + 5.0, 13, "#eef3ff", 1.0, 0.25, 3.0); k.luz((x0 + x1) / 2, 6.0, z1 - 5.0, 13, "#eef3ff", 1.0, 0.25, 3.0)


# ================================================================ BARCELÓ: COSTADO DE DEL NIÁGARA

def barcelo_niagara(o: Obra) -> None:
    """Paredón negro de revoque grueso (o = ejes de Barceló; el costado mira a -x). El largo y la altura son los que ya tenía el salón."""
    N, N2 = "#4b4e53", "#45484d"
    k = o.side((3.4, -24.0), (3.4, -2.35))
    k.box(0, 21.65, 0, 6.5, 0.0, 0.14, N, "plaster", True); k.face([(0, 0, 0.15), (21.65, 0, 0.15), (21.65, 6.42, 0.15), (0, 6.42, 0.15)], "#2e4868", "brick", 1.5)      # el tono azulado apaga el rojo de la textura: queda negro; k.box(-0.02, 21.7, 6.42, 6.56, -0.05, 0.2, "#2f3236", "concrete")
    for x in (4.2, 16.6):                                                 # costuras y resaltos del revoque
        k.box(x, x + 0.12, 0.3, 6.3, 0.14, 0.19, "#34373b", "plaster")
    for x0, x1, y in ((11.5, 16.4, 2.55), (6.0, 10.5, 4.1), (12.0, 21.0, 5.2)):
        k.box(x0, x1, y, y + 0.07, 0.14, 0.20, "#34373b", "plaster")
    for i in range(3):                                                    # ventiluces
        x = 7.4 + i * 1.75
        k.box(x, x + 1.5, 4.75, 5.05, 0.13, 0.18, "#5b6266", "glass"); k.box(x - 0.06, x + 1.56, 5.05, 5.13, 0.14, 0.22, "#33363a", "concrete")
    k.calco(14.3, 1.65, 0.19, "gs_graffiti", 3.0, 1.5)
    k.ball(8.6, 4.15, 0.18, 0.16, "#d8c9a4")
    k.box(21.7, 22.5, 0, 2.05, -0.2, 0.5, "#33373b", "plaster", True); k.box(21.6, 22.6, 2.05, 2.15, -0.3, 0.6, "#4a4e52", "concrete")
    # volumen bajo, tanques y tapia hacia el fondo
    k.box(-3.6, 0.0, 0, 2.2, -2.4, 0.9, "#4a423e", "plaster", True); k.box(-3.4, -1.9, 2.2, 3.5, -1.6, 0.3, N2, "plaster"); k.box(-1.7, -0.3, 2.2, 3.4, -1.6, 0.3, N2, "plaster")
    for i in range(5):
        k.box(-7.6 - i * 4.0, -3.62 - i * 4.0, 0, 2.0 - 0.12 * (i % 2), -0.1, 0.12, ("#3a4a5c", "#2e4868")[i % 2], "brick", True)
