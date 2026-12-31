"""Complejo Barceló por dentro (decisión 94). El exterior y la puerta están en obras_goycoechea_sur._barcelo().

Ejes de la obra, mirando desde la calle: x hacia la derecha (6.4 a 22.8), z hacia la calle (fondo -24, frente -2.2).
La distribución sale del plano del usuario; el aspecto de la cabina y las luces, de un video público. Medidas y escalera: estimadas.
"""
from __future__ import annotations

import math

from obras_vas import _bar
from volumen import letras as corporeas

P = 0.39                      # piso, 1 cm sobre la explanada de la puerta para que no titilen las dos caras
X0, X1, Z0, Z1 = 6.65, 22.55, -23.75, -2.45      # caras de adentro
TECHO = 6.2
V, VB, VZ = 3.30, 3.10, -6.80                    # entrepiso VIP: piso, cara de abajo y borde
PASO = (-8.30, -5.65)                            # pasillo y boca en la pared derecha
ESC = (6.65, 8.05, -11.2)                        # escalera: x0, x1 y z del arranque (llega a VZ)
NEGRO, GRIS, MURO, CANO, MADERA = "#1e2027", "#4a4e59", "#757b8f", "#a3a9b1", "#8a4630"
AZUL, MAGENTA, VERDE, ROJO, BLANCO = "#3f62ff", "#ff35c8", "#2dff7a", "#ff3b30", "#eaf1ff"
BOTELLAS = ("#3f7f4a", "#b5792c", "#d9dde0", "#7a2a2a", "#2f5f9a", "#c9b45a")


CLARO = 1.45                  # cuánto más claros son de día el pasillo y la barra 2; sus luces están bajadas a mano (medido en capturas) para que de noche se vea como antes


def _claro(col: str, k: float = 1.0) -> str:
    """El juego usa el color elevado a 2 × 0,62: con este factor la luz que devuelve sube CLARO veces."""
    return "#" + "".join(f"{min(255, round(int(col[i:i + 2], 16) * CLARO ** (k / 1.24))):02x}" for i in (1, 3, 5))


def _aclarar(o, desde: dict) -> None:
    """Aclara lo dibujado después de `desde` que cae debajo del VIP o en él, y en el pasillo; lo que brilla solo no cambia."""
    for key, b in o.bag.items():
        for v in b["p"][desde.get(key, 0):]:
            if v[0] not in ("caja", "cil") or "luz" in v:
                continue
            if key[1] == round(o.yaw, 3) and v[1][2] + key[2][1] < VZ - 0.1 and v[1][0] + key[2][0] < X1:
                continue                                  # escalera y pista
            v[:] = [_claro(c) if isinstance(c, str) and c[:1] == "#" else c for c in v]


def cascara(o, col: str) -> None:
    """Paredes de 25 cm donde antes había una caja maciza: las caras de afuera quedan en el mismo lugar."""
    o.box(6.4, X0, 0.0, 6.46, -24.0, -2.2, col, "plaster", True)
    o.box(X0, 22.8, 0.0, 6.46, -24.0, Z0, col, "plaster", True)
    o.box(X0, 22.8, 0.0, 6.46, Z1, -2.2, col, "plaster", True)
    o.box(X1, 22.8, 0.0, 6.46, Z0, PASO[0], col, "plaster", True)
    o.box(X1, 22.8, 0.0, 6.46, PASO[1], Z1, col, "plaster", True)
    o.box(X1, 22.8, VB - 0.05, 6.46, *PASO, col, "plaster", True)
    o.box(X0, X1, TECHO, 6.46, Z0, Z1, NEGRO, "plain", True)
    # el piso se aclara de a poco hacia la barra 2, sin una raya que corte la pista
    o.hit(X0, X1, 0.0, P, Z0, Z1); o.box(X0, X1, 0.0, P, Z0, -8.6, "#747887", "concrete")
    for i in range(8):
        o.box(X0, X1, 0.0, P, -8.6 + i * 0.4, -8.2 + i * 0.4 if i < 7 else Z1, _claro("#747887", (i + 1) / 8), "concrete")
    # el salón cae sobre dos celdas del mapa: el piso va anotado también en la otra, si no ahí crecen matas de pasto
    o.side((X1, Z1), (X0, Z1)).hit(0.0, X1 - X0, 0.0, P, 0.0, Z1 - Z0)
    # cuerpo de entrada: macizo salvo el pasillo
    c = "#2d3036"
    o.box(28.3, 33.0, 0.0, 4.15, -16.0, -5.35, c, "plaster", True)
    o.box(22.8, 28.3, 0.0, 4.15, -16.0, PASO[0], c, "plaster", True)
    o.box(22.8, 28.3, 3.2, 4.15, PASO[0], -5.35, c, "plaster", True)
    o.box(22.8, 24.3, 0.0, 3.2, PASO[1], -5.35, c, "plaster", True)
    o.box(27.9, 28.3, 0.0, 3.2, PASO[1], -5.35, c, "plaster", True)
    o.box(24.3, 27.9, 2.86, 3.2, PASO[1], -5.35, c, "plaster", True)
    o.box(X1, 28.3, 0.0, P, PASO[0], -5.12, _claro("#8b90a0"), "concrete", True)


def puerta(o, marco: str, tirador: str) -> None:
    """La puerta de siempre, con las dos hojas del medio abiertas hacia adentro."""
    o.box(24.3, 24.52, P, 2.86, -5.36, -5.12, marco, "metal", True)
    o.box(27.68, 27.9, P, 2.86, -5.36, -5.12, marco, "metal", True)
    o.box(24.3, 27.9, 2.72, 2.86, -5.36, -5.12, marco, "metal")
    for a, b in ((24.52, 25.3), (26.9, 27.68)):
        o.box(a, b, 0.42, 2.72, -5.20, -5.10, "#1c2229", "glass"); o.hit(a, b, P, 2.86, -5.36, -5.10)
        o.box(a + 0.03, b - 0.03, 1.42, 1.50, -5.14, -5.05, tirador, "metal")
    for x, s in ((25.3, -1), (26.9, 1)):
        o.box(x - 0.03, x + 0.03, 0.42, 2.72, -5.16, -5.07, "#3a3e44", "metal")
        o.box(x + s * 0.04 - 0.025, x + s * 0.04 + 0.025, 0.42, 2.70, -5.98, -5.2, "#2a313a", "plain")
        o.box(x - s * 0.03 - 0.02, x - s * 0.03 + 0.02, 1.42, 1.50, -5.9, -5.3, tirador, "metal")


def _aro(k, x, y, r0, r1, a0, a1, z0, z1, col, tex="luz", sy=1.0, n=12):
    """Arco macizo entre dos ángulos (grados)."""
    t = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    k.prof([(x + r1 * math.cos(a), y + r1 * sy * math.sin(a)) for a in t] + [(x + r0 * math.cos(a), y + r0 * sy * math.sin(a)) for a in reversed(t)], z0, z1, col, tex)


def letras(k, x0: float, y0: float, u: float, col: str) -> None:
    """"barceló" corpóreo con las formas del cartel de afuera: u = metros por unidad de ese dibujo."""
    X, Y = lambda v: x0 + (v - 20) * u, lambda v: y0 + (124 - v) * u
    z = (0.05, 0.27)
    def aro(cx, a0=0.0, a1=360.0):
        if a1 - a0 >= 360:
            _aro(k, X(cx), Y(92), 14 * u, 32.5 * u, 0, 180, *z, col); _aro(k, X(cx), Y(92), 14 * u, 32.5 * u, 180, 360, *z, col)
        else:
            _aro(k, X(cx), Y(92), 14 * u, 32.5 * u, a0, a1, *z, col)
    palo = lambda a, b, y1, y2: k.box(X(a), X(b), Y(y2), Y(y1), z[0], z[1] + 0.01, col, "luz")
    palo(20, 40, 36, 124); aro(55)                       # b
    aro(124); palo(139, 158, 60, 124)                    # a
    palo(167, 187, 60, 124); _aro(k, X(200), Y(96), 14 * u, 32.5 * u, 62, 150, *z, col)      # r
    aro(243, 38, 322)                                    # c
    aro(309, 0, 318); palo(298, 340, 85, 98)             # e
    palo(349, 369, 36, 124); aro(409)                    # l, ó
    _bar(k, X(405), Y(52), X(424), Y(38), *z, 15 * u, col, "luz")


def _botellas(k, x0, x1, y, z):
    n = int((x1 - x0) / 0.24)
    for i in range(n):
        if i % 7 != 6:
            x = x0 + 0.12 + i * 0.24
            k.box(x - 0.04, x + 0.04, y, y + 0.24 + 0.05 * (i % 3), z - 0.04, z + 0.04, BOTELLAS[(i * 5) % 6], "glass")


def _barra(k, x0, x1, z0, z1, luz):
    """Mostrador de z0 (atrás) a z1 (adelante, del lado del público)."""
    k.box(x0, x1, P, P + 1.05, z0, z1, NEGRO, "plaster", True); k.box(x0, x1, P + 1.05, P + 1.12, z0 - 0.04, z1 + 0.08, "#3b3e46", "metal")
    k.hit(x0, x1, P, P + 1.15, z0, z1)
    k.box(x0 + 0.05, x1 - 0.05, P + 0.96, P + 1.01, z1, z1 + 0.03, luz, "luz"); k.box(x0 + 0.05, x1 - 0.05, P + 0.05, P + 0.09, z1, z1 + 0.03, luz, "luz")


def _cabezal(o, x, y, z, col):
    """Cabezal móvil colgado."""
    o.box(x - 0.16, x + 0.16, y - 0.1, y, z - 0.12, z + 0.12, NEGRO); o.ball(x, y - 0.26, z, 0.17, "#17181c"); o.box(x - 0.09, x + 0.09, y - 0.46, y - 0.38, z - 0.09, z + 0.09, col, "luz")


def _cabriada(k, x0, x1, y0, y1, n, col=CANO):
    """Viga reticulada: dos cordones y diagonales, en el plano del marco."""
    for y in (y0, y1):
        k.box(x0, x1, y - 0.035, y + 0.035, -0.035, 0.035, col, "metal")
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        _bar(k, a, y0 if i % 2 else y1, b, y1 if i % 2 else y0, -0.02, 0.02, 0.035, col, "metal")


def interior(o) -> None:
    antes = {k: len(b["p"]) for k, b in o.bag.items()}
    _pasillo(o); _barra_2(o); _vip(o)
    # paredes de esa zona, un centímetro por delante del revestimiento general
    o.box(X0 + 0.04, X0 + 0.05, P, TECHO, VZ, Z1, MURO, "plaster"); o.box(X0, X1, P, TECHO, Z1 - 0.05, Z1 - 0.04, MURO, "plaster")
    o.box(X1 - 0.05, X1 - 0.04, P, TECHO, PASO[1], Z1, MURO, "plaster"); o.box(X1 - 0.05, X1 - 0.04, VB - 0.05, TECHO, VZ, PASO[1], MURO, "plaster")
    _aclarar(o, antes)
    # revestimiento oscuro de las paredes
    o.box(X0, X0 + 0.04, P, TECHO, Z0, Z1, MURO, "plaster"); o.box(X0, X1, P, TECHO, Z0, Z0 + 0.04, MURO, "plaster"); o.box(X0, X1, P, TECHO, Z1 - 0.04, Z1, MURO, "plaster")
    for a, b, y in ((Z0, PASO[0], P), (PASO[1], Z1, P), (*PASO, VB - 0.05)):
        o.box(X1 - 0.04, X1, y, TECHO, a, b, MURO, "plaster")
    _escenario(o); _banos(o); _barra_1(o); _pared_letras(o); _techo(o)
    for x in (11.4, 18.4):                                # columnas finas negras
        for z in (-9.6, -19.0):
            o.cyl(x, P, z, 0.08, TECHO - P, NEGRO, "metal"); o.hit(x - 0.09, x + 0.09, P, TECHO, z - 0.09, z + 0.09)
    # luz pintada: los radios terminan antes de las paredes que dan a la calle
    for x, z, r, c, k in ((14.6, -14.0, 9.6, "#5f7dff", 2.0), (11.6, -11.0, 5.2, MAGENTA, 0.9), (18.2, -17.0, 4.6, VERDE, 0.4), (18.6, -11.0, 4.6, ROJO, 0.5),
                          (8.6, -15.7, 5.2, "#c86bff", 1.7), (21.4, -14.8, 5.6, "#6f8cff", 1.8), (8.8, -20.0, 3.9, "#8ea0ff", 1.7), (8.0, -9.4, 4.4, "#7f95ff", 1.6),
                          (13.6, -20.4, 3.5, BLANCO, 1.6), (17.0, -20.4, 3.5, BLANCO, 1.6), (20.4, -20.4, 3.5, BLANCO, 1.6),
                          (8.6, -5.6, 3.5, "#ffd9b0", 0.2), (12.2, -5.6, 3.5, "#cfd6ff", 0.2), (15.8, -5.6, 3.5, "#ffd9b0", 0.2), (19.4, -5.6, 3.5, "#cfd6ff", 0.2),
                          (20.8, -8.8, 3.0, "#c86bff", 0.7), (25.4, -7.6, 3.0, "#ffc7a0", 0.2)):
        o.luz(x, 4.6, z, r, c, round(k, 2), 0.0, 6.5)


def _pasillo(o) -> None:
    a, b = PASO
    o.box(X1, 28.3, 3.12, 3.2, a, b, NEGRO, "plain")
    o.box(X1, 28.3, P, 3.12, a, a + 0.04, MURO, "plaster"); o.box(28.26, 28.3, P, 3.12, a, b, MURO, "plaster")
    for y in (P + 0.08, 2.9):
        o.box(22.9, 28.2, y, y + 0.05, a + 0.04, a + 0.07, MAGENTA if y < 1 else AZUL, "luz")
    for x in (24.0, 26.1):
        o.box(x - 0.3, x + 0.3, 3.08, 3.12, -7.1, -6.9, "#ffe1c4", "luz")


def _escenario(o) -> None:
    """Contra la pared izquierda, hacia el medio: tarima, mesa de madera rojiza con frente negro, parlantes en trípode y LED geométricos."""
    S, w = P + 0.8, 5.0
    k = o.side((X0, -13.2), (X0, -13.2 - w))
    k.box(0, w, P, S, 0, 3.4, NEGRO, "plaster", True); k.box(0, w, S - 0.02, S + 0.01, 0, 3.42, GRIS, "concrete")
    k.box(0.05, w - 0.05, S - 0.1, S - 0.05, 3.4, 3.44, AZUL, "luz"); k.box(0.05, w - 0.05, P + 0.06, P + 0.1, 3.4, 3.44, MAGENTA, "luz")
    k.box(0.75, 4.25, S, S + 0.92, 1.95, 2.6, "#101114", "plaster", True); k.box(0.65, 4.35, S + 0.92, S + 0.99, 1.85, 2.7, MADERA, "slats")
    t = S + 0.99
    for x in (1.55, 3.45):                                # bandejas, mezclador y notebooks en atril
        k.box(x - 0.2, x + 0.2, t, t + 0.09, 2.05, 2.45, "#1d1f24", "metal"); k.cyl(x, t + 0.09, 2.27, 0.12, 0.02, "#aeb4bb", "metal")
    k.box(2.25, 2.75, t, t + 0.1, 2.05, 2.45, "#1d1f24", "metal")
    for i in range(4):
        k.box(2.3 + i * 0.12, 2.34 + i * 0.12, t + 0.1, t + 0.12, 2.12, 2.36, (VERDE, AZUL, MAGENTA, ROJO)[i], "luz")
    for x in (1.0, 4.0):
        k.box(x - 0.19, x + 0.19, t + 0.22, t + 0.24, 2.1, 2.36, "#2a2c31", "metal"); k.box(x - 0.19, x + 0.19, t + 0.24, t + 0.48, 2.36, 2.38, "#2a2c31", "metal"); k.box(x - 0.17, x + 0.17, t + 0.26, t + 0.46, 2.345, 2.36, "#9fc0ff", "luz"); k.box(x - 0.02, x + 0.02, t, t + 0.22, 2.2, 2.24, CANO, "metal")
    for x in (0.28, 4.72):
        k.cyl(x, S, 2.7, 0.03, 1.15, NEGRO, "metal"); k.box(x - 0.2, x + 0.2, S + 1.1, S + 1.8, 2.52, 2.88, "#15161a"); k.cyl(x, S + 0.02, 2.7, 0.2, 0.03, NEGRO, "metal")
        for y, r in ((1.32, 0.14), (1.62, 0.07)):
            k.box(x - r, x + r, S + y - r, S + y + r, 2.88, 2.89, "#3a3d44")
    k.box(0, w, S, 5.4, 0.04, 0.09, "#6d717d", "plaster")
    def figura(cx, cy, r, n, giro, col):
        q = [(cx + r * math.cos(giro + math.tau * i / n), cy + r * math.sin(giro + math.tau * i / n)) for i in range(n)]
        for p, s in zip(q, q[1:] + q[:1]):
            _bar(k, *p, *s, 0.1, 0.15, 0.06, col, "luz")
    figura(2.5, 3.75, 1.15, 6, 0.0, AZUL); figura(2.5, 3.75, 0.7, 3, math.pi / 2, MAGENTA)
    for x in (0.75, 4.25):
        figura(x, 3.75, 0.62, 4, 0.0, BLANCO); figura(x, 3.75, 0.34, 4, 0.0, AZUL)


def _banos(o) -> None:
    """Fondo a la izquierda: hombres en la esquina y mujeres al lado; cerrados."""
    o.box(X0, 12.1, P, 3.3, Z0, -21.3, "#666b7c", "plaster", True); o.box(X0, 12.15, 3.3, 3.38, Z0, -21.25, NEGRO, "plain")
    for x, t, c in ((8.0, "HOMBRES", "#3a6fd8"), (10.7, "MUJERES", "#c43f8c")):
        o.box(x - 0.55, x + 0.55, P, 2.62, -21.3, -21.25, NEGRO, "metal"); o.box(x - 0.47, x + 0.47, P + 0.02, 2.54, -21.26, -21.22, "#4d3a30", "door")
        o.box(x + 0.3, x + 0.36, 1.35, 1.5, -21.22, -21.16, CANO, "metal"); o.box(x - 0.62, x + 0.62, 2.72, 3.06, -21.3, -21.22, c, "luz"); o.text(x, 2.89, -21.2, t, 1.0, "#ffffff")
    # salida
    o.box(9.0, 9.7, 3.42, 3.72, -21.4, -21.32, "#12a34a", "luz"); o.text(9.35, 3.57, -21.3, "SALIDA", 0.56, "#ffffff")


def _barra_1(o) -> None:
    """Fondo hasta la esquina derecha: barra larga con luz blanca y cenefa oscura; al final, el panel de listones."""
    a, b = 12.1, 21.1
    _barra(o, a, b, -21.4, -20.8, BLANCO)
    o.box(a, b, 3.0, 3.8, -21.5, -21.3, "#121318", "plain"); o.box(a, b, 2.95, 3.0, -21.5, -21.3, BLANCO, "luz"); o.calco((a + b) / 2, 3.4, -21.28, "gs_barcelo", 2.1, luz=0.9)
    o.box(a, b, 3.8, 3.88, Z0, -21.28, NEGRO, "plain")
    o.box(a, b, P, 2.95, Z0 + 0.04, Z0 + 0.1, "#5a5e69", "plaster")
    for y in (1.35, 1.9, 2.45):
        o.box(a + 0.3, b - 0.3, y, y + 0.04, Z0 + 0.1, Z0 + 0.42, "#1b1d22", "metal"); o.box(a + 0.3, b - 0.3, y - 0.03, y, Z0 + 0.38, Z0 + 0.42, BLANCO, "luz"); _botellas(o, a + 0.4, b - 0.4, y + 0.04, Z0 + 0.26)
    o.box(a + 0.3, b - 0.3, P, 1.22, Z0 + 0.1, Z0 + 0.55, "#2f3239", "metal")
    o.box(b, X1, P, 4.9, Z0, -20.95, "#1a1411", "plain", True)
    for i in range(12):
        x = b + 0.03 + i * 0.12
        o.box(x, x + 0.075, P, 4.9, -20.95, -20.88, "#8a5a3a", "slats")


def _barra_2(o) -> None:
    """Contra la pared de la calle, casi a todo el ancho, debajo del VIP."""
    a, b = 7.2, 21.2
    k = o.side((X1, Z1), (X0, Z1))                        # mirando hacia la calle
    xa, xb = X1 - b, X1 - a
    _barra(k, xa, xb, 1.65, 2.3, AZUL)
    for x in (xa, xb):
        k.box(x - 0.05, x + 0.05, P, P + 1.05, 0.04, 1.65, NEGRO, "plaster", True)
    k.box(xa, xb, P, 2.95, 0.04, 0.1, "#6d717d", "plaster")
    for y in (1.55, 2.15):
        k.box(xa + 0.3, xb - 0.3, y, y + 0.04, 0.1, 0.4, "#1b1d22", "metal"); k.box(xa + 0.3, xb - 0.3, y - 0.03, y, 0.36, 0.4, "#ffd9b0", "luz"); _botellas(k, xa + 0.4, xb - 0.4, y + 0.04, 0.25)
    k.box(xa + 0.3, xb - 0.3, P, 1.2, 0.1, 0.5, "#2f3239", "metal")
    for i in range(6):
        x = xa + 1.4 + i * 2.25
        k.box(x - 0.25, x + 0.25, VB - 0.03, VB, 2.7, 2.9, "#ffe1c4", "luz")


def _vip(o) -> None:
    """Entrepiso sobre la barra 2, con baranda hacia la pista, y la escalera contra la pared izquierda."""
    o.box(X0, X1, VB, V, VZ, Z1, "#686c79", "concrete", True); o.box(X0, X1, VB - 0.02, V + 0.02, VZ - 0.06, VZ, NEGRO, "metal"); o.box(8.1, X1, VB + 0.06, VB + 0.11, VZ - 0.09, VZ - 0.06, AZUL, "luz")
    for x in (13.0, 18.0):
        o.cyl(x, P, VZ + 0.15, 0.08, VB - P, NEGRO, "metal"); o.hit(x - 0.09, x + 0.09, P, VB, VZ + 0.06, VZ + 0.24)
    e0, e1, za = ESC
    # baranda: el choque es más alto que un salto
    o.box(e1, X1, V + 1.05, V + 1.11, VZ + 0.0, VZ + 0.07, CANO, "metal"); o.hit(e1, X1, V, V + 1.35, VZ - 0.02, VZ + 0.09)
    for y in (0.3, 0.55, 0.8):
        o.box(e1, X1, V + y, V + y + 0.03, VZ + 0.02, VZ + 0.05, CANO, "metal")
    n = 12
    for i in range(n + 1):
        x = e1 + 0.03 + (X1 - e1 - 0.06) * i / n
        o.box(x - 0.03, x + 0.03, V, V + 1.05, VZ, VZ + 0.07, NEGRO, "metal")
    # escalera: se dibuja con cajas y choca como rampa. Escalones de más de 30 cm de fondo y tiras de luz partidas en dos:
    # más finos o más largos, el juego los toma por barandas (CellBuilder.maybe_solid) y frenan
    n, run = 14, VZ - za
    for i in range(n):
        z, y = za + run * i / n, P + (V - P) * i / n
        o.box(e0, e1, P if i < 4 else y - 0.3, y + (V - P) / n - 0.02, z, z + run / n + 0.02, GRIS, "concrete")
        for a, b in ((e0 + 0.05, e0 + 0.68), (e0 + 0.72, e1 - 0.05)):
            o.box(a, b, y + (V - P) / n - 0.05, y + (V - P) / n - 0.02, z - 0.015, z, AZUL, "luz")
    o.ramp(e0, e1, za, VZ, P, V); o.hit(e0, e1, P, 2.2, -8.35, VZ - 0.05)
    subida = lambda z: P + (V - P) * (z - za) / run
    o.face([(e1 + 0.05, P, za), (e1 + 0.05, P, VZ), (e1 + 0.05, V, VZ), (e1 + 0.05, P + 0.1, za)], NEGRO)
    o.face([(e1 + 0.05, subida(za) + 0.95, za), (e1 + 0.05, V + 0.95, VZ), (e1 + 0.05, V + 1.05, VZ), (e1 + 0.05, subida(za) + 1.05, za)], CANO, "metal")
    for i in range(9):
        a, b = za + run * i / 9, za + run * (i + 1) / 9
        o.hit(e1, e1 + 0.1, P, subida(b) + 1.0, a, b); o.box(e1 + 0.03, e1 + 0.07, subida(a), subida(a) + 0.98, a, a + 0.04, NEGRO, "metal")
    # sillones contra la pared de la calle y mesas; chocan más alto que lo dibujado para que no sirvan de trampolín a la baranda
    k = o.side((X1, Z1), (X0, Z1))
    for a, b in ((0.8, 4.3), (5.3, 8.8), (9.8, 13.3)):
        k.box(a, b, V, V + 0.42, 0.06, 0.8, "#6e2238", "plain"); k.box(a, b, V + 0.42, V + 0.95, 0.06, 0.26, "#842c44", "plain"); k.hit(a, b, V, V + 1.35, 0.06, 0.8)
        for x in (a + 0.8, b - 0.8):
            k.cyl(x, V, 1.55, 0.05, 0.7, CANO, "metal"); k.cyl(x, V + 0.7, 1.55, 0.36, 0.04, NEGRO, "plain"); k.box(x - 0.05, x + 0.05, V + 0.74, V + 0.84, 1.5, 1.6, "#ffcf8a", "luz"); k.hit(x - 0.3, x + 0.3, V, V + 1.35, 1.25, 1.85)
    # neón azul "VIP", alto, del lado de la calle
    x, y, h = 6.6, 4.75, 0.85
    for p in ((x, y + h, x + 0.35, y), (x + 0.35, y, x + 0.7, y + h), (x + 1.0, y, x + 1.0, y + h), (x + 1.4, y, x + 1.4, y + h), (x + 1.4, y + h, x + 1.95, y + h), (x + 1.95, y + h, x + 1.95, y + h / 2), (x + 1.95, y + h / 2, x + 1.4, y + h / 2)):
        _bar(k, *p, 0.08, 0.14, 0.07, AZUL, "luz")


def _pared_letras(o) -> None:
    k = o.side((X1 - 0.04, -20.8), (X1 - 0.04, PASO[0]))
    letras(k, 1.6, 2.35, 0.0215, "#8fa8ff")
    corporeas(k, "complejo", 6.1, 4.72, 0.05, 0.475, "#dfe6ff", 0.18, "luz")


def _techo(o) -> None:
    """Cabriadas a la vista, un reticulado curvo y uno en forma de cubo sobre la pista, cabezales y parlantes."""
    for z in (-4.4, -9.0, -12.6, -16.2, -19.8):
        _cabriada(o.side((X0, z), (X1, z)), 0.0, X1 - X0, 5.72, 6.12, 14)
    q = [(14.6 + 5.3 * math.cos(math.radians(a)), -14.2 - 5.3 * math.sin(math.radians(a))) for a in range(200, 341, 14)]
    for a, b in zip(q, q[1:]):
        _cabriada(o.side(a, b), 0.0, math.dist(a, b), 5.05, 5.4, 2, "#b9bec5")
    for i in (0, 5, 10):
        o.cyl(q[i][0], 5.4, q[i][1], 0.015, 0.8, CANO, "metal")
    x0, x1, z0, z1, y0, y1 = 13.3, 15.9, -15.5, -12.9, 3.9, 5.5
    for a in (0, 1):
        for b in (0, 1):
            x, z, y = (x0, x1)[a], (z0, z1)[b], (y0, y1)[b]
            o.box(x - 0.05, x + 0.05, y0, y1, z - 0.05, z + 0.05, "#b9bec5", "metal"); o.cyl(x, y1, z, 0.015, TECHO - y1, CANO, "metal")
            o.box(x0, x1, (y0, y1)[a] - 0.05, (y0, y1)[a] + 0.05, z - 0.05, z + 0.05, "#b9bec5", "metal"); o.box(x - 0.05, x + 0.05, y - 0.05, y + 0.05, z0, z1, "#b9bec5", "metal")
            o.box(x0 + 0.1, x1 - 0.1, y0 - 0.08, y0 - 0.05, z - 0.02, z + 0.02, AZUL, "luz")
    for i, (x, y, z) in enumerate(((9.6, 5.7, -9.0), (13.0, 5.7, -9.0), (16.4, 5.7, -9.0), (19.8, 5.7, -9.0), (10.0, 5.7, -19.8), (16.2, 5.7, -19.8), (19.9, 5.7, -16.2), (13.3, 3.85, -12.9), (15.9, 3.85, -12.9), (13.3, 3.85, -15.5), (15.9, 3.85, -15.5))):
        _cabezal(o, x, y, z, (AZUL, MAGENTA, AZUL, VERDE, AZUL, ROJO)[i % 6])
    for x, z in ((12.0, -12.6), (17.4, -12.6), (12.0, -16.2), (17.4, -16.2)):
        o.box(x - 0.14, x + 0.14, 5.45, 5.68, z - 0.14, z + 0.14, NEGRO); o.box(x - 0.1, x + 0.1, 5.42, 5.45, z - 0.1, z + 0.1, "#ffdcae", "luz")
    for x, z in ((7.3, -12.3), (7.3, -19.2), (21.9, -9.2), (21.9, -20.1)):
        o.box(x - 0.35, x + 0.35, 4.6, 5.6, z - 0.3, z + 0.3, "#15161a"); o.box(x - 0.02, x + 0.02, 5.6, TECHO, z - 0.02, z + 0.02, CANO, "metal")
