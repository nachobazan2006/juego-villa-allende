"""Avenida Goycoechea Sur: tramo desde la salida SE de la rotonda de Av. Bodereau (~1267) hasta Barceló (~2160).

Relevado con 74 capturas del usuario (casi todas de ene-2026), trazas viales/nodos de OSM y parcelas catastrales de IDECOR.
Usa las polilíneas exactas de ambas manos de OSM (NB_CS para vereda impar NE, SB_CS para vereda par SW) de modo que ningún
edificio ni cerco pise calzadas ni veredas en los 1,1 km del corredor, incluyendo la curva de Pje. Austral.
Barceló conserva intacto el modelo aprobado sobre su parcela catastral 146-009.
"""
from __future__ import annotations

import math

from shapely.geometry import LineString, Polygon

from obras import DARK, STEEL, WHITE, Obra
from obras_centro import alto, cerco, fascia, mesa, pizarra, sombrilla, vid
from obras_goycochea import maceta, murete, parada, poste, terraza
from obras_yrigoyen import B, C, P, awning, bars, glass, hip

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
    nx, nz = (uz, -ux) if outward_sign > 0 else (-uz, uz)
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

# Tramos del cantero central entre bocacalles (se recortan automáticamente contra carriles con cordón amarillo)
CANTEROS = (
    (52, 99), (116, 138), (153, 221), (237, 323),
    (442, 507), (528, 619), (635, 674), (690, 729),
    (745, 786), (820, 904), (938, 1034), (1066, 1122),
)


def _med(s: float) -> tuple[float, float, float]:
    """Punto medio perpendicular real entre las dos calzadas de OSM y separación transversal en metros."""
    p_nb = NB_LINE.interpolate(min(max(s, 0.0), NB_LINE.length))
    p_sb = SB_LINE.interpolate(SB_LINE.project(p_nb))
    return (round((p_nb.x + p_sb.x) * 0.5, 2), round((p_nb.y + p_sb.y) * 0.5, 2), p_nb.distance(p_sb))


def _bulevar(q: Sur) -> None:
    for s0, s1 in CANTEROS:
        s_sb0 = SB_LINE.project(NB_LINE.interpolate(s0))
        s_sb1 = SB_LINE.project(NB_LINE.interpolate(s1))
        pts = [G_ne(s, -2.5) for s in _steps(s0, s1, 18.0)] + [G_sw(s, -2.5) for s in reversed(_steps(s_sb0, s_sb1, 18.0))]
        q.suelo.append({"k": "green", "p": [list(p) for p in pts]})

    # Columnas metálicas de doble brazo curvo en el cantero central + arbolado del bulevar (tipas y árboles de calle)
    for s0, s1 in CANTEROS:
        ln = s1 - s0
        n_lamps = max(1, round(ln / 42.0))
        for i in range(n_lamps):
            s = s0 + ln * (i + 0.5) / n_lamps
            mx, mz, gap = _med(s)
            if gap < (9.4 if s < 518 else 7.5):
                continue
            ux, uz = _tan(NB_LINE, s)
            k = Obra((mx, mz), (ux, uz), q.bag)
            k.cyl(0, 0, 0, 0.09, 8.4, "#8d9297", "metal")
            k.hit(-0.12, 0.12, 0, 3.0, -0.12, 0.12)
            k.box(-0.04, 0.04, 8.3, 8.38, -2.2, 2.2, "#8d9297", "metal")
            for zarm in (-2.0, 2.0):
                k.box(-0.14, 0.14, 8.18, 8.30, zarm - 0.3, zarm + 0.3, "#7a7f85", "metal")
                k.box(-0.10, 0.10, 8.14, 8.18, zarm - 0.25, zarm + 0.25, "#fff4dc", "luz")
            k.luz(0, 6.8, 0.0, 24, "#ffdca6", 1.5, 0.55)
        for s in range(int(s0 + 8), int(s1 - 6), 19):
            mx, mz, gap = _med(s)
            if gap < (9.4 if s < 518 else 7.5):
                continue
            ty = "tipa" if (s // 19) % 2 == 0 else "street"
            q.trees.append((mx, mz, ty))

    # Tendido eléctrico de postes de hormigón/madera por la vereda NE impar
    postes_s = [s for s in range(55, 1035, 34) if all(abs(s - c) > 8 for c in (109, 166, 229, 329, 385, 518, 628, 683, 737, 807, 913))]
    for a, b in zip(postes_s, postes_s[1:] + [None]):
        da = 6.9 if a < 518 else 5.4
        pa = G_ne(a, da)
        pb = G_ne(b, 6.9 if b < 518 else 5.4) if b else G_ne(a + 10, da)
        dist = max(0.1, math.dist(pa, pb))
        k = Obra(pa, ((pb[0] - pa[0]) / dist, (pb[1] - pa[1]) / dist), q.bag)
        poste(k, 0, 0, h=8.2)
        if b and dist < 48.0:
            for zc in (-0.6, 0.0, 0.6):
                k.box(0, dist, 7.45, 7.475, zc - 0.012, zc + 0.012, "#26282c")

    # Semáforos en los dos cruces principales (Lisandro de la Torre / Av. Argentina y Leandro N. Alem)
    for s_sem, side in ((509.0, 1), (526.0, -1), (788.0, 1), (818.0, -1)):
        pn, ps = G_ne(s_sem, -4.6), G_sw(s_sem, -4.6)
        mx, mz = round((pn[0] + ps[0]) * 0.5, 2), round((pn[1] + ps[1]) * 0.5, 2)
        ux, uz = _tan(NB_LINE, s_sem)
        k = Obra((mx, mz), (ux * side, uz * side), q.bag)
        k.cyl(0, 0, 0, 0.10, 5.7, "#585d63", "metal")
        k.hit(-0.12, 0.12, 0, 3.0, -0.12, 0.12)
        k.box(-0.05, 0.05, 5.55, 5.66, 0, 3.1, "#585d63", "metal")
        for z_head, y_head in ((0.0, 2.5), (3.1, 4.65)):
            k.box(-0.17, 0.17, y_head, y_head + 0.96, z_head - 0.17, z_head + 0.17, "#1b1d20")
            for idx, c in enumerate(("#4cbf58", "#5a491c", "#5c1f1c")):
                k.box(-0.20, 0.20, y_head + 0.10 + idx * 0.29, y_head + 0.28 + idx * 0.29,
                      z_head - 0.09, z_head + 0.09, c, "luz" if idx == 0 else "plain")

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


def _zona_poly(o_barcelo: Obra) -> list:
    """Polígono de zona del sector: cubre s=45..1125 sin superponerse con rotondas.json."""
    ne_outer = [G_ne(46.0, 7.0), G_ne(52.0, 42.0)] + [G_ne(s, 54.0) for s in range(90, 1040, 55)] + [o_barcelo.w(2.8, -28.0), o_barcelo.w(61.0, -28.0), o_barcelo.w(61.0, 5.9)]
    sw_outer = [G_sw(1095.0, 40.0)] + [G_sw(s, 42.0) for s in range(1040, 50, -55)] + [G_sw(40.0, 26.0), G_sw(40.0, 8.2)]
    poly = Polygon(ne_outer + sw_outer).buffer(0)
    rot_zona = [
        [488, 1036], [520, 1030], [555, 1024], [585, 1050], [634, 1052], [634, 1150], [606, 1144],
        [589, 1165], [560, 1202], [545, 1210], [530, 1212], [528, 1226], [508, 1226], [507, 1203],
        [482, 1204], [440, 1170], [440, 1122], [462, 1139], [475, 1120], [463, 1076], [470, 1040],
    ]
    clean_poly = poly.difference(Polygon(rot_zona).buffer(0.35))
    if hasattr(clean_poly, "geoms"):
        clean_poly = max(clean_poly.geoms, key=lambda g: g.area)
    return [[round(x, 2), round(z, 2)] for x, z in list(clean_poly.exterior.coords)[:-1]]


def goycoechea_sur() -> dict:
    import obras_goycoechea_sur_este as este
    import obras_goycoechea_sur_oeste as oeste

    q = Sur()
    _bulevar(q)
    este.armar(q)
    oeste.armar(q)
    o_bar = _barcelo(q)

    sendas = []
    for s_z in (510.0, 525.0, 789.0, 816.0, 1036.0):
        sendas.append([list(G_ne(s_z, 3.0)), list(G_ne(s_z, -3.0)), 2.5])
        sendas.append([list(G_sw(s_z, -3.0)), list(G_sw(s_z, 3.0)), 2.5])

    return {
        "aclarar": 0.62,
        "vereda_min": 3.0,
        "zona": _zona_poly(o_bar),
        "veredas_auto": [],
        "quitar_edificios": QUITAR,
        "suelo": q.suelo,
        "frentes": q.fr,
        "piezas": q.o.out(),
        "arboles": [(round(x, 2), round(z, 2), t) for x, z, t in q.trees],
        "arboles_fijos": True,
        "estacionados": q.autos,
        "sendas": sendas,
    }


# Huellas OSM dentro de la zona que se reemplazan por sus modelos detallados a mano (GNC, Disco, tira Buenos Días y Alto Village)
QUITAR = ["way/1020726217", "way/1571491385", "way/1571491386", "way/1571491387"]
TODAS = {"goycoechea_sur": goycoechea_sur}
