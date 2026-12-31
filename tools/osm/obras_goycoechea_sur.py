"""Avenida Goycoechea Sur: tramo desde la salida SE de la rotonda de Av. Bodereau (~1267) hasta Barceló (~2160).

Relevado con 74 capturas del usuario (casi todas de ene-2026), trazas viales/nodos de OSM y parcelas catastrales de IDECOR.
Usa las polilíneas exactas de ambas manos de OSM (NB_CS para vereda impar NE, SB_CS para vereda par SW) de modo que ningún
edificio ni cerco pise calzadas ni veredas en los 1,1 km del corredor, incluyendo la curva de Pje. Austral.
Barceló conserva intacto el modelo aprobado sobre su parcela catastral 146-009.
"""
from __future__ import annotations

import math

from shapely.geometry import LineString

from obras import DARK, STEEL, WHITE, Obra
from obras_centro import alto, cerco, fascia, mesa, pizarra, sombrilla, vid
from obras_goycochea import maceta, murete, parada, poste, terraza
from obras_yrigoyen import B, C, P, awning, bar, bars, glass, hip

# Polilíneas OSM de las dos calzadas de Av. Goycoechea (ordenadas de NO Bodereau -> SE Amazonas)
NB_CS = [
    (518.95, 1178.05), (521.3, 1185.52), (527.36, 1194.41), (546.54, 1212.04), (554.9, 1219.72),
    (594.25, 1255.89), (611.22, 1270.49), (625.11, 1281.97), (638.2, 1292.0), (687.51, 1330.87),
    (766.24, 1392.36), (795.91, 1416.77), (805.69, 1424.88), (811.92, 1431.64), (815.13, 1435.13),
    (822.87, 1445.19), (829.88, 1455.7), (864.03, 1508.55), (883.65, 1537.86), (940.26, 1632.02),
    (968.31, 1679.51), (997.29, 1725.65), (1031.52, 1777.56), (1039.45, 1789.75), (1091.28, 1873.98),
    (1112.58, 1908.01), (1115.56, 1912.76), (1160.64, 1984.78), (1168.77, 1997.55), (1240.17, 2112.09),
]
SB_CS = [
    (507.46, 1193.89), (514.45, 1197.44), (519.01, 1200.36), (596.47, 1271.12), (616.93, 1288.4),
    (775.82, 1411.75), (791.09, 1424.2), (801.94, 1434.23), (809.27, 1442.41), (815.72, 1451.43),
    (824.03, 1462.96), (877.62, 1548.32), (902.39, 1587.61), (955.54, 1676.67), (988.58, 1729.09),
    (1022.65, 1782.13), (1029.68, 1793.88), (1094.35, 1898.41), (1152.13, 1988.26), (1162.51, 2005.09),
    (1233.49, 2120.03),
]
NB_LINE = LineString(NB_CS)
SB_LINE = LineString(SB_CS)

BRICK = "#c9856b"
BRICK_LT = "#dfc0a8"
TILE = "#d98b6c"
CREAM = "#ece5d6"
PIEDRA = "#c8bfb0"

# Límites de vereda automática (en metros desde el eje de cada mano hacia afuera)
def d_ne_base(s: float) -> float:
    return 8.3 if s < 518.0 else 6.8


def d_sw_base(s: float) -> float:
    return 8.6 if s < 518.0 else 6.8


def _at_line(line: LineString, s: float, outward_sign: float, d: float) -> tuple[float, float]:
    sc = min(max(s, 0.0), line.length)
    pt = line.interpolate(sc)
    p1 = line.interpolate(max(0.0, sc - 1.5))
    p2 = line.interpolate(min(line.length, sc + 1.5))
    dx, dz = p2.x - p1.x, p2.y - p1.y
    ln = max(1e-6, math.hypot(dx, dz))
    ux, uz = dx / ln, dz / ln
    # vector normal: para SE (+ux, +uz), NE es (+uz, -ux) y SW es (-uz, +ux)
    nx, nz = (uz, -ux) if outward_sign > 0 else (-uz, ux)
    return (round(pt.x + nx * d, 2), round(pt.y + nz * d, 2))


def G_ne(s: float, d: float) -> tuple[float, float]:
    """Punto a s metros sobre la mano NE y d metros hacia adentro de la vereda impar (d=0 es eje calzada NE)."""
    return _at_line(NB_LINE, s, 1.0, d)


def G_sw(s: float, d: float) -> tuple[float, float]:
    """Punto a s metros sobre la mano SW y d metros hacia adentro de la vereda par (d=0 es eje calzada SW)."""
    return _at_line(SB_LINE, s, -1.0, d)


def _tan(line: LineString, s: float) -> tuple[float, float]:
    sc = min(max(s, 0.0), line.length)
    p1 = line.interpolate(max(0.0, sc - 1.5))
    p2 = line.interpolate(min(line.length, sc + 1.5))
    dx, dz = p2.x - p1.x, p2.y - p1.y
    ln = max(1e-6, math.hypot(dx, dz))
    return (dx / ln, dz / ln)


class Sur:
    """Acumulador de frentes, piezas, suelos, árboles y autos estacionados de Goycoechea Sur."""

    def __init__(self):
        self.fr: list = []
        self.bag: dict = {}
        self.trees: list = []
        self.suelo: list = []
        self.autos: list = []
        self.o = Obra((0, 0), (1, 0), self.bag)

    def eje_ne(self, s0: float, s1: float, d: float | None = None):
        """Mirando a la vereda NE: izquierda = s0 (NO), derecha = s1 (SE); +z de Obra apunta a la calle."""
        dd = d_ne_base((s0 + s1) * 0.5) if d is None else d
        a, b = G_ne(s0, dd), G_ne(s1, dd)
        return a, b, Obra(a, (b[0] - a[0], b[1] - a[1]), self.bag)

    def eje_sw(self, s0: float, s1: float, d: float | None = None):
        """Mirando a la vereda SW: izquierda = s1 (SE), derecha = s0 (NO); +z de Obra apunta a la calle."""
        dd = d_sw_base((s0 + s1) * 0.5) if d is None else d
        a, b = G_sw(s1, dd), G_sw(s0, dd)
        return a, b, Obra(a, (b[0] - a[0], b[1] - a[1]), self.bag)

    def lote_ne(self, i: str, s0: float, s1: float, fondo: float, h: float, col: str, det=(), d: float | None = None, **k) -> Obra:
        a, b, o = self.eje_ne(s0, s1, d)
        self.fr.append({"id": "gs-" + i, "a": list(a), "b": list(b), "fondo": fondo, "h": h, "pared": col,
                        "locales": [{"w": 1, "frente": "pared"}], "detalles": list(det), **k})
        return o

    def lote_sw(self, i: str, s0: float, s1: float, fondo: float, h: float, col: str, det=(), d: float | None = None, **k) -> Obra:
        a, b, o = self.eje_sw(s0, s1, d)
        self.fr.append({"id": "gs-" + i, "a": list(a), "b": list(b), "fondo": fondo, "h": h, "pared": col,
                        "locales": [{"w": 1, "frente": "pared"}], "detalles": list(det), **k})
        return o

    def casa_ne(self, i: str, s0: float, s1: float, h: float, col: str, pat: str, fondo: float = 9.0,
                techo: float = 1.9, tcol: str = TILE, arriba: int = 0, d: float | None = None, **k) -> Obra:
        a, b, _ = self.eje_ne(s0, s1, d)
        w = math.dist(a, b)
        o = self.lote_ne(i, s0, s1, fondo, h, col, vid(w, pat, 2.35, 0.85, WHITE, 0.5) + (alto(w, arriba) if arriba else []), d=d, **k)
        if techo:
            hip(o, -0.35, w + 0.35, -fondo - 0.35, 0.55, h - 0.05, h + techo, min(w, fondo) * 0.4, tcol)
        return o

    def casa_sw(self, i: str, s0: float, s1: float, h: float, col: str, pat: str, fondo: float = 9.0,
                techo: float = 1.9, tcol: str = TILE, arriba: int = 0, d: float | None = None, **k) -> Obra:
        a, b, _ = self.eje_sw(s0, s1, d)
        w = math.dist(a, b)
        o = self.lote_sw(i, s0, s1, fondo, h, col, vid(w, pat, 2.35, 0.85, WHITE, 0.5) + (alto(w, arriba) if arriba else []), d=d, **k)
        if techo:
            hip(o, -0.35, w + 0.35, -fondo - 0.35, 0.55, h - 0.05, h + techo, min(w, fondo) * 0.4, tcol)
        return o

    def suelo_ne(self, s0: float, s1: float, d0: float, d1: float, k: str = "concrete", tras: bool = True, borde=None) -> None:
        pts = [G_ne(s, d0) for s in _steps(s0, s1)] + [G_ne(s, d1) for s in reversed(_steps(s0, s1))]
        self.suelo.append({"k": k, "tras_vereda": tras, "borde": borde, "p": [list(p) for p in pts]})

    def suelo_sw(self, s0: float, s1: float, d0: float, d1: float, k: str = "concrete", tras: bool = True, borde=None) -> None:
        pts = [G_sw(s, d0) for s in _steps(s0, s1)] + [G_sw(s, d1) for s in reversed(_steps(s0, s1))]
        self.suelo.append({"k": k, "tras_vereda": tras, "borde": borde, "p": [list(p) for p in pts]})

    def arbol_ne(self, s: float, d: float, ty: str) -> None:
        self.trees.append((*G_ne(s, d), ty))

    def arbol_sw(self, s: float, d: float, ty: str) -> None:
        self.trees.append((*G_sw(s, d), ty))


def _steps(s0: float, s1: float, step: float = 25.0) -> list[float]:
    n = max(1, math.ceil(abs(s1 - s0) / step))
    return [s0 + (s1 - s0) * i / n for i in range(n + 1)]


# ================================================================ BARCELÓ (parcela 146-009, aprobado intacto)

A = (1178.3, 1994.9)
B_END = (1211.3, 2047.1)

CHARCOAL = "#3b3e44"
CHARCOAL_DK = "#15171b"
CORTEN = "#7d432d"
WOOD = "#785c47"
WOOD_DK = "#574131"
CONC = "#d2cec5"
PAVER = "#c5c1b8"


def _queue_rail(o: Obra, x: float, z_low: float, z_hi: float, y_low: float, y_hi: float) -> None:
    col = "#222428"
    h = 0.90
    for t in (0.0, 0.5, 1.0):
        z = z_low + (z_hi - z_low) * t
        y = y_low + (y_hi - y_low) * t
        o.box(x - 0.025, x + 0.025, y, y + h, z - 0.025, z + 0.025, col, "metal")
    n = 4
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        z0, z1 = z_low + (z_hi - z_low) * t0, z_low + (z_hi - z_low) * t1
        ym = (y_low + y_hi) * 0.5 + (y_hi - y_low) * ((t0 + t1) * 0.5 - 0.5)
        for dy in (h - 0.04, h * 0.52):
            o.box(x - 0.025, x + 0.025, ym + dy - 0.025, ym + dy + 0.025, min(z0, z1), max(z0, z1), col, "metal")
    o.hit(x - 0.06, x + 0.06, y_low, y_hi + h, min(z_low, z_hi), max(z_low, z_hi))


def _barcelo(q: Sur) -> Obra:
    o = Obra(A, (B_END[0] - A[0], B_END[1] - A[1]), q.bag)
    q.suelo.append({"k": "green", "tras_vereda": True, "borde": None,
                    "p": o.poly([(3.2, -26.0), (60.5, -26.0), (60.5, 3.4), (3.2, 3.4)])})
    q.suelo.append({"k": "concrete", "borde": None,
                    "p": o.poly([(17.6, 5.85), (30.8, 5.85), (29.6, -2.2), (19.6, -2.2)])})

    o.box(3.4, 6.4, 0.0, 6.35, -24.0, -2.35, CORTEN, "corrugated", True)
    o.box(6.4, 22.8, 0.0, 6.60, -24.0, -2.20, CHARCOAL, "plaster", True)
    o.box(3.35, 22.85, 6.46, 6.62, -24.05, -2.16, "#454950", "plaster")
    o.box(4.0, 22.2, 6.20, 6.36, -23.4, -2.8, "#aeb3b8", "corrugated")
    for xg in (10.8, 14.2, 19.4):
        o.box(xg - 0.08, xg + 0.08, 6.22, 6.36, -2.22, -1.94, CHARCOAL_DK, "metal")

    o.box(10.0, 12.3, 4.42, 5.28, -2.22, -2.11, CHARCOAL_DK, "metal")
    o.box(10.10, 12.20, 4.50, 5.20, -2.15, -2.09, "#243240", "glass")
    o.box(19.7, 21.3, 1.66, 1.82, -2.22, -2.11, CHARCOAL_DK, "metal")
    o.calco(16.8, 5.15, -2.12, "gs_barcelo", 4.5, 1.48, luz=0.78)

    o.box(22.2, 30.2, 0.0, 0.38, -5.5, -2.0, PAVER, "pavers", True)
    o.ramp(21.6, 29.8, 2.9, -2.0, 0.10, 0.38, CONC)
    for i in range(4):
        z0, z1 = -2.0 + i * 1.15, -2.0 + (i + 1) * 1.15
        yh = 0.40 - i * 0.065
        o.box(21.42, 21.62, 0.0, yh, z0, z1, "#9e9a92", "concrete")
        o.box(29.78, 29.98, 0.0, yh, z0, z1, "#9e9a92", "concrete")

    o.box(22.8, 33.0, 0.0, 4.15, -16.0, -5.35, "#2d3036", "plaster", True)
    o.box(28.8, 33.2, 0.0, 3.05, -5.35, -2.35, "#33363d", "plaster", True)
    o.box(32.5, 33.2, 0.0, 3.02, -2.35, -1.75, "#3e424a", "plaster", True)
    o.prof([(33.2, 0.0), (34.1, 0.0), (33.2, 2.95)], -3.8, -2.2, "#373a41", "plaster")

    o.box(24.3, 27.9, 0.38, 2.86, -5.36, -5.12, "#85898e", "metal")
    o.box(24.52, 27.68, 0.42, 2.72, -5.20, -5.10, "#1c2229", "glass")
    for xm in (25.3, 26.1, 26.9):
        o.box(xm - 0.03, xm + 0.03, 0.42, 2.72, -5.16, -5.07, "#3a3e44", "metal")
    o.box(24.55, 27.65, 1.42, 1.50, -5.14, -5.05, STEEL, "metal")
    o.box(23.85, 24.12, 1.85, 2.15, -5.35, -5.28, "#bfc3c7", "plain")

    o.box(22.8, 33.4, 2.96, 3.06, -5.4, -1.55, CHARCOAL_DK, "plain")
    o.box(22.8, 33.4, 3.04, 4.56, -5.4, -1.58, WOOD, "slats", True)
    n_solid = 46
    for i in range(n_solid + 1):
        xl = 22.84 + (33.32 - 22.84) * i / n_solid
        o.box(xl - 0.03, xl + 0.03, 3.00, 4.54, -1.60, -1.51, WOOD_DK if i % 2 else "#876952", "slats")
    for yb in (2.98, 3.76, 4.52):
        o.box(33.35, 35.85, yb - 0.035, yb + 0.035, -1.62, -1.53, "#25282c", "metal")
    for i in range(12):
        xl = 33.52 + i * 0.205
        o.box(xl - 0.032, xl + 0.032, 3.00, 4.52, -1.60, -1.52, WOOD, "slats")
    o.box(35.74, 35.85, 0.0, 2.98, -1.62, -1.52, "#26292e", "metal", True)
    o.box(22.78, 35.86, 4.54, 4.60, -1.64, -1.49, "#22252a", "metal")
    for xf in (24.6, 28.5, 32.4):
        o.box(xf - 0.09, xf + 0.09, 4.38, 4.52, -1.51, -1.34, CHARCOAL_DK, "metal")

    o.box(30.0, 33.3, 3.30, 3.92, -1.53, -1.44, "#15233c", "plain")
    o.box(31.05, 32.25, 3.92, 4.28, -1.53, -1.44, "#15233c", "plain")
    o.calco(31.65, 3.78, -1.41, "gs_corona", 3.5, 1.28, luz=0.72)

    for xr in (22.3, 25.1, 26.6, 29.3):
        _queue_rail(o, xr, 1.7, -2.0, 0.17, 0.38)
    o.rail(19.2, 25.2, 0.12, 5.42, col="#23262b", h=0.92, step=2.0, solid=True)

    for xp in (4.2, 7.6, 11.0, 14.4, 17.8, 20.8):
        o.box(xp - 0.03, xp + 0.03, 0.0, 0.86, 2.55, 2.61, "#202226", "metal")
    o.box(4.2, 20.8, 0.74, 0.77, 2.57, 2.59, "#2a2d32", "metal")

    for i in range(8):
        xp = 36.8 + i * 3.1
        o.box(xp - 0.07, xp + 0.07, 0.0, 1.45, 2.35, 2.49, "#bebbb2", "concrete")
    for zd in (-1.0, -4.2, -7.4):
        o.box(36.7, 36.84, 0.0, 1.45, 2.4 + zd - 0.07, 2.4 + zd + 0.07, "#bebbb2", "concrete")

    poste(o, 7.4, 4.95, h=8.2)
    q.trees.append((*o.w(9.8, 5.05), "street"))
    for xb, zb in ((30.7, -0.8), (32.4, 0.2), (34.0, -1.2)):
        q.trees.append((*o.w(xb, zb), "bush"))
    for xb, zb, ty in ((39.5, 1.2, "bush"), (43.0, 0.6, "street"), (47.5, 1.3, "bush"), (52.0, 0.4, "round"), (56.5, 1.1, "bush")):
        q.trees.append((*o.w(xb, zb), ty))

    o.luz(26.1, 2.85, -3.6, 14, "#ffd7a3", 1.2, 0.25, 3.0)
    o.luz(16.8, 5.1, -0.7, 12, "#eef2ff", 0.7, 0.0, 6.5)
    o.luz(31.6, 3.8, -0.4, 11, "#ffe0aa", 0.75, 0.0, 4.8)
    return o


# ================================================================ CANTERO CENTRAL, ALUMBRADO, SEMÁFOROS Y PÓRTICOS

# Cantero central relevado en satélite y fotos (decisión 91): sólo se corta en Argentina/Lisandro, Alem y Del Niágara.
# (s0, s1): tramo a todo el ancho que dejan libre los carriles.
CANTEROS = ((22.0, 468.0), (575.0, 795.0), (825.0, 1039.0), (1068.0, 1121.0))
# Puntas angostas: (s, ancho en m) desde el borde de la mano NE (468-498: la mano SO suma el carril de giro) o centradas (540-575).
ANGOSTO_ARGENTINA = ((467.8, 2.4), (476.0, 1.0), (498.0, 0.65))
CUNA_LISANDRO = ((540.0, 0.8), (556.0, 1.7), (575.2, 3.2))
ISLETAS = ((509.0, 517.0, 1.7), (1051.0, 1060.0, 2.0))
# Bocacalles y puntas donde el resto entre las dos manos es asfalto y no vereda
CORTES = ((497.0, 577.0), (794.0, 826.0), (1038.0, 1069.0))
CORDON = "#e2c988"          # amarillo desteñido

# Árboles del cantero medidos en satélite (s sobre la mano NE, ±2 m); los jóvenes van aparte
ARBOLES = (40, 53, 60, 73, 87, 95, 117, 184, 200, 217, 226, 234, 250, 268, 282, 293, 302, 312, 322, 334, 345, 352, 360, 378, 386,
           396, 400, 416, 431, 446, 462, 577, 584, 594, 605, 618, 641, 650, 660, 675, 688, 697, 709, 718, 758, 774, 789,
           1071, 1080, 1092, 1100, 1110)
ARBOLITOS = (145, 165)


# Postes de la vereda SO (s de su mano), lejos de bocacalles y entradas
POSTES_SO = (46, 79, 111, 136, 160, 184, 213, 247, 279, 309, 336, 362, 390, 432, 463, 497, 527, 556, 588, 622, 656, 690, 722, 752,
             777, 818, 850, 884, 912, 944, 976, 1008, 1036, 1070)


def d_eje(s: float) -> float:
    """Del eje de cada mano al borde del cantero: lo que dejan libre los autos (ver sector.vias)."""
    return 3.75 if s < 518.0 else 2.75


def _med(s: float) -> tuple[float, float, float]:
    """Punto medio perpendicular real entre las dos calzadas de OSM y separación transversal en metros."""
    p_nb = NB_LINE.interpolate(min(max(s, 0.0), NB_LINE.length))
    p_sb = SB_LINE.interpolate(SB_LINE.project(p_nb))
    return (round((p_nb.x + p_sb.x) * 0.5, 2), round((p_nb.y + p_sb.y) * 0.5, 2), p_nb.distance(p_sb))


def _sb(s: float) -> float:
    return SB_LINE.project(NB_LINE.interpolate(s))


def _franja(s0: float, s1: float, d: float = 2.4) -> list:
    """Contorno entre las dos manos, de s0 a s1, hasta d metros de cada eje."""
    return [list(G_ne(s, -d)) for s in _steps(s0, s1, 6.0)] + [list(G_sw(s, -d)) for s in reversed(_steps(_sb(s0), _sb(s1), 6.0))]


def _cuna(pts, centrada: bool) -> list:
    """Cantero de ancho variable: pts = (s, ancho)."""
    a, b = [], []
    for s, w in pts:
        p, q = G_ne(s, -d_eje(s) - 0.05), G_sw(_sb(s), -d_eje(s) - 0.05)
        ln = max(0.1, math.dist(p, q))
        u = ((q[0] - p[0]) / ln, (q[1] - p[1]) / ln)
        k = max(0.0, (ln - w) / 2) if centrada else 0.0
        w = min(w, ln)
        a.append([round(p[0] + u[0] * k, 2), round(p[1] + u[1] * k, 2)])
        b.append([round(p[0] + u[0] * (k + w), 2), round(p[1] + u[1] * (k + w), 2)])
    return a + b[::-1]


def _farola(q: Sur, s: float) -> None:
    """Columna fina gris con dos brazos curvos en Y y luminaria plana."""
    mx, mz, _ = _med(s)
    ux, uz = _tan(NB_LINE, s)
    k = Obra((mx, mz), (ux, uz), q.bag)
    k.cyl(0, 0, 0, 0.09, 7.4, "#8d9297", "metal")
    k.hit(-0.12, 0.12, 0, 3.0, -0.12, 0.12)
    f = Obra((mx, mz), (-uz, ux), q.bag)         # x cruza la avenida
    for sg in (-1, 1):
        for (x0, y0), (x1, y1) in zip(((0, 7.3), (0.45, 8.1), (1.15, 8.5)), ((0.45, 8.1), (1.15, 8.5), (2.0, 8.55))):
            bar(f, sg * x0, y0, sg * x1, y1, 0.0, 0.07, "#8d9297", "metal")
        f.box(sg * 2.2 - 0.32, sg * 2.2 + 0.32, 8.48, 8.58, -0.13, 0.13, "#7a7f85", "metal")
        f.box(sg * 2.2 - 0.26, sg * 2.2 + 0.26, 8.44, 8.48, -0.10, 0.10, "#fff4dc", "luz")
    k.luz(0, 6.8, 0.0, 24, "#ffdca6", 1.5, 0.55)


def _tendido(q: Sur, pts: list, h: float = 8.2, maximo: float = 52.0) -> None:
    """Postes con cruceta y tres cables; no une vanos más largos que el máximo."""
    for i, pa in enumerate(pts):
        pb = pts[i + 1] if i + 1 < len(pts) else None
        ref = pb or (2 * pa[0] - pts[i - 1][0], 2 * pa[1] - pts[i - 1][1])
        dist = max(0.1, math.dist(pa, ref))
        k = Obra(pa, ((ref[0] - pa[0]) / dist, (ref[1] - pa[1]) / dist), q.bag)
        poste(k, 0, 0, h=h, col="#a3937f" if i % 3 else "#b5b1a8")
        if pb and dist < maximo:
            for zc in (-0.6, 0.0, 0.6):
                k.box(0, dist, h - 0.75, h - 0.725, zc - 0.012, zc + 0.012, "#26282c")


def _transformador(q: Sur, s: float, d: float) -> None:
    """Subestación aérea: dos postes con travesaños y el transformador entre los dos."""
    ux, uz = _tan(NB_LINE, s)
    k = Obra(G_ne(s, d), (ux, uz), q.bag)
    for x, h in ((-1.3, 9.6), (1.3, 8.4)):
        k.cyl(x, 0, 0, 0.16, h, "#b5ab9c", "concrete")
        k.hit(x - 0.16, x + 0.16, 0, 3.0, -0.16, 0.16)
        k.box(x - 0.75, x + 0.75, h - 0.5, h - 0.38, -0.06, 0.06, "#7d6a55", "slats")
        for xa in (-0.6, 0.0, 0.6):
            k.cyl(x + xa, h - 0.38, 0, 0.05, 0.22, "#6a4a3a")
    k.box(-1.6, 1.6, 7.0, 7.14, -0.07, 0.07, "#7d6a55", "slats")
    k.box(-1.6, 1.6, 4.3, 4.42, -0.42, 0.42, "#7d6a55", "slats")
    k.box(-0.62, 0.62, 4.42, 5.55, -0.38, 0.38, "#aab0b2", "metal")
    for i in range(5):
        k.box(-0.5 + i * 0.25 - 0.03, -0.5 + i * 0.25 + 0.03, 4.55, 5.4, 0.38, 0.48, "#8f9698", "metal")
    for xa in (-0.35, 0.0, 0.35):
        k.cyl(xa, 5.55, 0, 0.05, 0.3, "#6a4a3a")
    k.box(0.9, 1.25, 1.1, 1.8, 0.16, 0.34, "#c9ccca", "metal")


def _semaforo(q: Sur, p, eje, giro: int, cabezas) -> list:
    """Columna gris con cabezales gris claro; cabezas = [(z hacia la calzada, y de abajo)]. Las luces las prende el juego (traffic_lights.gd)."""
    k = Obra(p, (eje[0] * giro, eje[1] * giro), q.bag)
    alto = max(b for _, b in cabezas) + 1.05
    brazo = max(a for a, _ in cabezas)
    k.cyl(0, 0, 0, 0.09, alto, "#8d9297", "metal")
    k.hit(-0.1, 0.1, 0, 3.0, -0.1, 0.1)
    if brazo > 0:
        k.box(-0.05, 0.05, alto - 0.1, alto, 0, brazo, "#8d9297", "metal")
    for a, b in cabezas:
        k.box(-0.16, 0.16, b, b + 0.95, a - 0.16, a + 0.16, "#b7bcbf")
    return [round(p[0], 2), round(p[1], 2), giro, [list(c) for c in cabezas]]


def _semaforos(q: Sur) -> list:
    """Argentina / Lisandro de la Torre y Alem (decisión 92): columna de dos brazos en el cantero y postes en las veredas."""
    cruces = []
    # centro: a menos de 17 m del final de todos los carriles que llegan (TrafficLights.REACH). La columna de Alem va
    # en la punta del cantero (s 793,5): en la 800 de la foto la pisa el carril de giro de la red.
    for centro, s, desfase, otros in (
            ((877.0, 1538.0), 514.0, 0.0, ((_med(510.0)[:2], 1), (G_sw(506.7, 5.2), -1), (G_ne(528.5, 4.2), 1))),
            ((1026.6, 1791.87), 793.5, 26.4, ((G_ne(800.0, 4.4), 1),))):
        eje = tuple(round(v, 4) for v in _tan(NB_LINE, s))
        p = _med(s)[:2]
        postes = [_semaforo(q, p, eje, 1, ((0.0, 2.6), (3.9, 4.7))), _semaforo(q, p, eje, -1, ((2.4, 4.7), (4.2, 4.7)))]
        postes += [_semaforo(q, o, eje, giro, ((0.0, 2.6),)) for o, giro in otros]
        cruces.append({"centro": list(centro), "eje": list(eje), "desfase": desfase, "postes": postes})
    _farola(q, 512.0)
    return cruces


def _bulevar(q: Sur) -> None:
    for s0, s1 in CANTEROS:
        q.suelo.append({"k": "green", "borde": CORDON, "p": _franja(s0, s1)})
    for pts, centrada in ((ANGOSTO_ARGENTINA, False), (CUNA_LISANDRO, True)):
        q.suelo.append({"k": "concrete", "borde": "#edcf66", "borde_w": 0.2, "p": _cuna(pts, centrada)})
    for s0, s1, w in ISLETAS:
        q.suelo.append({"k": "green", "borde": "#edcf66", "p": _cuna(((s0, w * 0.6), (s0 + 1.5, w), (s1 - 1.5, w), (s1, w * 0.6)), True)})
    for s0, s1 in CORTES:
        q.suelo.append({"k": "parking", "p": _franja(s0, s1)})

    # Arbolado en los lugares relevados y farolas repartidas en los tramos anchos, sin tapar troncos
    for s in ARBOLES + ARBOLITOS:
        mx, mz, _ = _med(s)
        q.trees.append((mx, mz, "street" if s in ARBOLITOS else "sombrilla"))
    for s0, s1 in CANTEROS:
        n_lamps = max(1, round((s1 - s0) / 42.0))
        for i in range(n_lamps):
            s = s0 + (s1 - s0) * (i + 0.5) / n_lamps
            s = min((s + ds for ds in range(-9, 10)), key=lambda c: (min(abs(c - a) for a in ARBOLES) < 3.5, abs(c - s)))
            _farola(q, s)

    # Ceda el paso en la punta de la rotonda, cubo de hormigón y cilindro sueltos en el cantero
    ux, uz = _tan(NB_LINE, 25.0)
    kc = Obra(_med(25.0)[:2], (uz, -ux), q.bag)
    kc.cyl(0, 0, 0, 0.04, 2.1, "#8d9297", "metal")
    for m, col, z in ((0.46, "#cf2a2a", 0.05), (0.29, "#f4f4f0", 0.065)):
        for zz in (z, -z - 0.01):
            kc.prof([(-m, 2.35 + m * 0.58), (m, 2.35 + m * 0.58), (0.0, 2.35 - m * 1.15)], zz, zz + 0.01, col)
    ko = Obra(_med(211.5)[:2], _tan(NB_LINE, 211.5), q.bag)
    ko.box(-0.5, 0.5, 0.0, 1.0, -0.4, 0.4, "#c2b8a6", "concrete", True)
    kz = Obra(_med(670.0)[:2], _tan(NB_LINE, 670.0), q.bag)
    kz.cyl(0, 0, 0, 0.4, 0.95, "#8f8a80", "concrete")
    kz.hit(-0.38, 0.38, 0, 0.95, -0.38, 0.38)

    # Tendido eléctrico de postes de hormigón/madera por la vereda NE impar
    postes_s = [s for s in range(55, 1035, 34) if all(abs(s - c) > 8 for c in (109, 166, 229, 329, 361, 390, 518, 628, 683, 737, 807, 913))]
    _tendido(q, [G_ne(s, 6.9 if s < 518 else 5.4) for s in postes_s], maximo=70.0)
    # Tendido de la vereda SO, pegado al cordón, y tres subestaciones aéreas de la NE
    _tendido(q, [G_sw(s, 4.95 if s < 518 else 3.95) for s in POSTES_SO], 8.6)
    for s, d in ((32.0, 5.4), (382.0, 6.6), (577.0, 4.3)):
        _transformador(q, s, d)

    # Cartel vial verde elevado en Del Niágara -> Cementerio Parque (#004)
    pn, ps = G_ne(1032.0, -4.5), G_sw(1032.0, -4.5)
    ux, uz = _tan(NB_LINE, 1032.0)
    kv = Obra(((pn[0] + ps[0]) * 0.5, (pn[1] + ps[1]) * 0.5), (-uz, ux), q.bag)  # mira hacia el SE
    kv.cyl(0, 0, 0, 0.12, 5.6, "#d8dad6", "metal")
    kv.hit(-0.14, 0.14, 0, 3.0, -0.14, 0.14)
    kv.box(0, 4.2, 5.35, 5.50, -0.06, 0.06, "#d8dad6", "metal")
    kv.box(1.1, 4.5, 4.35, 5.95, -0.05, 0.05, "#3e6448", "metal")
    kv.calco(2.8, 5.15, 0.07, "gs_vial_cementerio", 3.4, 1.58, luz=0.25)

    # Cartel vial verde elevado llegando a la rotonda de Bodereau (#069)
    ux2, uz2 = _tan(NB_LINE, 72.0)
    kv2 = Obra(G_ne(72.0, 5.4), (uz2, -ux2), q.bag)  # brazo sobre la mano NE mirando al SE
    kv2.cyl(0, 0, 0, 0.13, 5.8, "#8c9196", "metal")
    kv2.hit(-0.15, 0.15, 0, 3.0, -0.15, 0.15)
    kv2.box(-4.6, 0.1, 5.55, 5.70, -0.06, 0.06, "#8c9196", "metal")
    kv2.box(-4.5, -0.9, 4.45, 6.10, -0.05, 0.05, "#2f6a46", "metal")
    kv2.calco(-2.7, 5.28, 0.07, "gs_vial_rotonda", 3.6, 1.64, luz=0.25)


# Contorno del sector, fijo a propósito (decisión 91): si cambia se vuelven a sortear las casas y los árboles de los alrededores.
ZONA = [
    [521.22, 1235.93], [558.42, 1290.57], [603.06, 1323.38], [733.4, 1424.57], [772.13, 1463.23], [798.1, 1513.89],
    [827.35, 1560.47], [856.68, 1606.98], [884.72, 1654.51], [912.91, 1701.73], [942.5, 1747.89], [972.28, 1794.07],
    [1001.06, 1841.07], [1030, 1887.84], [1059.21, 1934.34], [1089.08, 1980.48], [1118.35, 2027.2], [1148.96, 2072.29],
    [1205.91, 2049.61], [1234.56, 2031.5], [1203.46, 1982.3], [1196.62, 1940.49], [1138.25, 1847.25], [1109.63, 1800.77],
    [1079.9, 1752.9], [1049.47, 1706.68], [1020.62, 1661.27], [964.66, 1567.8], [936.32, 1520.66], [905.4, 1473.08],
    [875.42, 1426.69], [828.33, 1373.52], [784.49, 1338.09], [741.14, 1304.24], [683.7, 1259.17], [684.98, 1257.55],
    [637.5, 1219.22], [636.49, 1220.44], [616.48, 1202.98], [580.37, 1186.09], [561.46, 1200.71], [560.2, 1202.29],
    [557.65, 1203.65], [552.28, 1207.8], [533.23, 1223.93],
]


def goycoechea_sur() -> dict:
    import obras_goycoechea_sur_este as este
    import obras_goycoechea_sur_oeste as oeste

    q = Sur()
    _bulevar(q)
    este.armar(q)
    oeste.armar(q)
    _barcelo(q)

    # Monolito: parada con refugio en OSM, al lado de Barceló (forma: la del resto de la avenida)
    parada(q.eje_ne(1099.0, 1107.0, 7.0)[2], 2.0, 0.2)
    cruces = _semaforos(q)
    # Alem no tiene vereda entre las dos manos: su cartel de esquina va en la vereda NE
    esquina = [{"pos": [round(v, 2) for v in G_ne(804.0, 5.0)],
                "blades": [{"text": "Avenida Goycoechea", "angle": 0.9921}, {"text": "Leandro N. Alem", "angle": -0.4241}]}]

    return {
        "aclarar": 0.62,
        "vereda_min": 3.0,
        "zona": [list(p) for p in ZONA],
        "veredas_auto": [],
        "quitar_edificios": QUITAR,
        "suelo": q.suelo,
        "frentes": q.fr,
        "piezas": q.o.out(),
        "arboles": [(round(x, 2), round(z, 2), t) for x, z, t in q.trees],
        "arboles_fijos": True,
        "estacionados": q.autos,
        "sendas": [],
        "semaforos": cruces,
        "sin_carteles": [_franja(s0, s1, 1.0) for s0, s1 in CORTES],
        "carteles": esquina,
        # bocas laterales con semáforo: un estacionado en la línea de detención traba al que dobla hacia adentro
        "sin_estacionar": [[872.9, 1553.7, 26.0], [1013.6, 1801.1, 26.0]],
    }


# Huellas OSM dentro de la zona que se reemplazan por sus modelos detallados a mano (GNC, Disco, tira Buenos Días y Alto Village)
QUITAR = ["way/1020726217", "way/1571491385", "way/1571491386", "way/1571491387"]
TODAS = {"goycoechea_sur": goycoechea_sur}
