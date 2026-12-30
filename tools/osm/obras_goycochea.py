"""Avenida Goycoechea entre el puente de Hipólito Yrigoyen y las rotondas (decisión 70), con LTO by littio por dentro.

Ejes de la avenida: s = metros hacia las rotondas desde Ricardo Rojas; t = hacia el sudoeste (vereda de numeración par). El orden de los
locales, los cruces y las alturas ancla salen de 49 fotos (enero de 2026) y de OSM; los anchos de cada frente son estimados.
"""
from __future__ import annotations

import math
import random

from shapely.geometry import Polygon

from obras import DARK, STEEL, WHITE, Obra
from obras_hoppiness import _wall
from obras_yrigoyen import B, C, P, awning, bar, bars, glass, hip, walls

U = (0.6898, 0.7241)
N, S = -7.6, 20.2                                   # línea de edificación de cada vereda
BRICK, TILE, CREAM = "#e6c3ae", "#f0c3a6", "#ece6d9"
YEL = "#edcf66"


def G(s, t):
    return (round(262 + U[0] * s - U[1] * t, 2), round(923 + U[1] * s + U[0] * t, 2))


def quad(s0, s1, t0, t1):
    return [G(s0, t0), G(s1, t0), G(s1, t1), G(s0, t1)]


class Cuadra:
    """Junta frentes y piezas. lote() devuelve los ejes del frente: x desde la izquierda de quien lo mira."""

    def __init__(self):
        self.fr, self.bag, self.trees = [], {}, []
        self.o = Obra((0, 0), (1, 0), self.bag)

    def eje(self, s0, s1, t):
        a, b = (G(s0, t), G(s1, t)) if t < 5 else (G(s1, t), G(s0, t))
        return a, b, Obra(a, (b[0] - a[0], b[1] - a[1]), self.bag)

    def lote(self, i, s0, s1, t, fondo, h, col, det=(), **k):
        a, b, o = self.eje(s0, s1, t)
        self.fr.append({"id": "goy-" + i, "a": list(a), "b": list(b), "fondo": fondo, "h": h, "pared": col, "locales": [{"w": 1, "frente": "pared"}], "detalles": list(det), **k})
        return o

    def arbol(self, s, t, ty):
        x, z = G(s, t)
        self.trees.append((x, z, ty))


def cartel(u0, u1, y0, y1, col, name, w=None, d=0.16, tex="plain"):
    return [B(u0, u1, y0, y1, 0, d, col, tex), C((u0 + u1) / 2, (y0 + y1) / 2, name, w or (u1 - u0), d + 0.02)]


def cortina(u0, u1, y0, y1, col="#b9bcc0"):
    return [P(u0, u1, y0, y1, col, "shutter", max(1, round((u1 - u0) / 1.5)))]


def terraza(k, x0, x1, z, h, n, col="#cfc9bd"):
    """Plataforma delante del frente con escalones corridos hacia la calle."""
    k.box(x0, x1, 0, h, 0, z, col, "concrete", True); k.stairs(x0, x1, z + 0.34 * n, z, h, n, col)


def poste(k, x, z, h=8.4, col="#a3937f"):
    k.cyl(x, 0, z, 0.13, h, col); k.hit(x - 0.13, x + 0.13, 0, 3, z - 0.13, z + 0.13); k.box(x - 0.08, x + 0.08, h - 0.9, h - 0.78, z - 0.9, z + 0.9, col, "slats")


def pilar(k, x, z, h=1.5, col=WHITE):
    k.box(x - 0.3, x + 0.3, 0, h, z - 0.22, z + 0.22, col, "plaster", True); k.box(x - 0.17, x + 0.17, h - 0.65, h - 0.2, z + 0.22, z + 0.24, "#8f9498", "metal")


def murete(k, x0, x1, h, z=0.0, col=WHITE, tex="plaster", t=0.22):
    k.box(x0, x1, 0, h, z - t, z, col, tex, True); k.box(x0, x1, h, h + 0.07, z - t - 0.04, z + 0.04, "#d9d3c8", "concrete")


def seto(k, x0, x1, z, h=1.7):
    n = max(2, round((x1 - x0) / 0.8))
    for i in range(n):
        k.ball(x0 + (x1 - x0) * (i + 0.5) / n, h * 0.55, z, h * 0.5, ("#5f7f42", "#6d8d4b", "#567539")[i % 3], "grass")
    k.box(x0, x1, 0, h * 0.8, z - 0.35, z + 0.35, "#5a7a3f", "grass", True)


def maceta(k, x, z, col="#e9e6de", h=0.5, y=0.0):
    k.box(x - 0.25, x + 0.25, y, y + h, z - 0.25, z + 0.25, col, "plaster", True); k.ball(x, y + h + 0.22, z, 0.32, "#64873f", "grass")


def parada(k, x, z):
    """Refugio de colectivo de la avenida: caño gris, techo curvo y paneles municipales."""
    c = "#7d8287"
    for a in (0, 1.35, 2.7, 4.05):
        k.box(x + a - 0.05, x + a + 0.05, 0.1, 2.35, z - 0.05, z + 0.05, c, "metal")
    k.box(x - 0.15, x + 4.2, 2.35, 2.45, z - 0.3, z + 1.5, "#8f9499", "metal", False, 0.0, 6.0)
    for i, n in enumerate(("goy_parada", "goy_parada2", "goy_parada")):
        k.box(x + 0.05 + i * 1.35, x + 1.3 + i * 1.35, 1.85, 2.3, z - 0.03, z + 0.03, "#e6ae22" if i != 1 else "#2b84ac")
        k.calco(x + 0.675 + i * 1.35, 2.08 if i != 1 else 1.5, z + 0.05, n, 1.15 if i != 1 else 0.95)
    k.box(x + 0.2, x + 3.9, 0.52, 0.6, z + 0.15, z + 0.6, c, "metal"); k.hit(x - 0.05, x + 4.1, 0, 2.3, z - 0.08, z + 0.08); k.hit(x + 0.2, x + 3.9, 0, 0.6, z + 0.15, z + 0.6)
    k.cyl(x + 4.7, 0.1, z + 0.3, 0.2, 0.8, "#6b5f4c", "metal")


def pared_ciega(det, w, h):
    return det + [B(0, w, h - 0.18, h, 0, 0.12, "#d9d3c8", "concrete")]


# ---------------------------------------------------------------- vereda impar (noreste)

def _impar(q: Cuadra) -> None:
    # entrada de autos con portón, muro bajo de piedra y Rincón Holístico
    k = q.eje(-53.5, -47, N)[2]
    k.box(0.2, 3.6, 0, 2.1, -0.1, 0, "#9ea2a5", "corrugated", True); murete(k, 3.7, 6.4, 0.7, 0, "#cfc6b6", "piedra"); pilar(k, 6.1, 0.35)
    k = q.lote("rincon", -46.5, -39, N, 7, 3.3, BRICK, cartel(0.2, 7.3, 2.62, 3.3, "#f6f3ee", "goy_rincon", 3.5, 0.5) + [B(0, 7.5, 2.52, 2.62, 0, 0.6, "#c22f2c"), B(0, 7.5, 3.3, 3.4, 0, 0.6, "#c22f2c")]
               + glass(0.5, 2.7, 0.5, 2.4, 2) + glass(3.0, 4.3, 0.05, 2.4, 1) + glass(4.6, 7.0, 0.5, 2.4, 2), material="ladrillo")
    k.cyl(5.6, 3.3, -3.4, 0.62, 1.3, "#8f7a66"); k.box(5.0, 6.2, 3.3, 3.42, -4, -2.8, "#a9a59b", "concrete")
    k.box(1.4, 2.0, 0.12, 1.0, 1.0, 1.06, "#8a5b3c", "slats", False, 0.0, -12.0)
    det = [B(0, 11.4, 3.1, 3.4, 0, 0.55, "#f1efe9", "concrete"), B(0, 11.4, 6.35, 6.65, 0, 0.3, "#f1efe9", "concrete"), C(9.0, 2.3, "goy_alquilo", 1.2, 0.14)]
    for a in (0.8, 4.4, 8.0):
        det += glass(a, a + 2.3, 4.0, 5.6, 2, "#f1efe9") + glass(a, a + 2.3, 0.7, 2.6, 2)
    k = q.lote("dos_plantas", -38.8, -27.4, N, 10, 6.6, "#c9977c", det, material="ladrillo")
    for a in (0.8, 4.4, 8.0):
        bars(k, a, a + 2.3, 0.7, 2.6, 0.14, "#e3b62c", 0.2, 0.035); bars(k, a, a + 2.3, 4.0, 5.6, 0.14, "#2a2b2e", 0.2)
    pilar(k, 0.5, 0.5); murete(k, 1.0, 5.2, 0.5, 0.9)
    # galería: gradas corridas, pilares claros al ras de las vidrieras y parapeto gris con los carteles (fotos 06 y 07)
    w, h0, anchos = 17.4, 0.75, (2.6, 2.6, 2.9, 2.9, 3.0, 3.4)
    us = [round(sum(anchos[:i]), 2) for i in range(7)]
    det = []
    for i in range(6):
        a, b = us[i] + 0.22, us[i + 1] - 0.22
        m = a + 0.85 if i in (2, 5) else b - 0.85          # en Gabo y Fat Mark la puerta va a la izquierda
        det += glass(a, m, h0 + 0.05, 3.25, 1 if m - a < 1 else 2) + glass(m, b, h0 + 0.05, 3.25, 1 if b - m < 1 else 2)
    det += [B(0.3, 1.8, 2.85, 3.18, 0, 0.12, "#e8b821"), C(1.05, 1.12, "goy_oro", 1.5, 0.13), C(2.0, 2.2, "goy_oro_p", 0.62, 0.13), C(3.55, 2.3, "goy_alquila", 1.2, 0.13), C(7.0, 2.0, "goy_gabo_v", 1.5, 0.13), C(6.65, 3.05, "goy_barbero", 2.4, 0.13),
            C(us[5] + 0.65, 1.95, "goy_tattoo", 0.34, 0.13), C(16.15, 2.0, "goy_fat93", 1.9, 0.13)]
    k = q.lote("galeria", -26.8, -9.4, -10.8, 8, 5.0, "#e4e0d8", det)
    terraza(k, 0, w, 1.7, h0, 5, "#9a8d84")
    for i in range(5):                                      # canto de ladrillo gastado de cada escalón
        k.box(0, w, h0 * (i + 1) / 5 - 0.05, h0 * (i + 1) / 5 + 0.006, 1.7 + 0.34 * (4 - i) - 0.07, 1.7 + 0.34 * (4 - i) + 0.012, "#a5695a", "concrete")
    for i, x in enumerate(us):
        x = min(max(x, 0.2), w - 0.2); k.box(x - 0.2, x + 0.2, h0, 3.4, 0, 0.16, "#ddd2c4", "plaster")
    k.box(0, w, 3.4, 3.52, 0, 0.5, "#8a4a3c", "slats"); k.box(-0.05, w + 0.05, 3.52, 5.0, 0, 0.5, "#cfccc6", "concrete")
    for i, n in enumerate((None, None, "goy_gabo", "goy_zapas", "goy_meissa", "goy_fatmark")):
        if n:
            k.box(us[i] + 0.03, us[i + 1] - 0.03, 3.5, 4.32, 0.5, 0.62, "#17181b" if i != 3 else "#c9c7c2"); k.calco((us[i] + us[i + 1]) / 2, 3.91, 0.64, n, anchos[i] - 0.1, luz=0.5)
    for a in (11.6, 12.45):                             # maniquíes de Meissa
        k.cyl(a, h0 + 0.05, 0.35, 0.03, 0.75, STEEL, "metal"); k.box(a - 0.17, a + 0.17, h0 + 0.75, h0 + 1.4, 0.25, 0.45, "#efe9dd"); k.box(a - 0.16, a + 0.16, h0 + 0.12, h0 + 0.75, 0.27, 0.43, "#a08a70" if a < 12 else "#d9d8c4"); k.ball(a, h0 + 1.57, 0.35, 0.11, "#c99f83")
    maceta(k, 6.55, 0.5, YEL, 0.3, h0); k.cyl(11.0, 0.12, 5.2, 0.27, 0.95, "#4a4d51", "metal")
    for x in (-23.5, -17.6, -13.4):
        q.arbol(x, -3.6, "street")
    # Radio Nexo y Colorín: techo empinado de tejuela marrón
    det = cartel(0.1, 6.9, 2.75, 3.55, "#f5f4f0", "goy_nexo", 4.0, 0.3) + cartel(7.2, 16.4, 2.75, 3.55, "#20386f", "goy_colorin", 5.4, 0.3) + [B(0, 16.5, 0, 0.55, 0, 0.1, BRICK, "brick")]
    det += glass(0.5, 3.0, 0.55, 2.6, 2) + glass(3.3, 4.6, 0.05, 2.6, 1) + glass(4.9, 6.7, 0.55, 2.6, 1) + glass(7.6, 10.6, 0.55, 2.6, 2) + glass(11.0, 12.5, 0.05, 2.6, 1) + glass(12.9, 16.1, 0.55, 2.6, 2)
    k = q.lote("nexo", 7.6, 24.1, N, 10, 3.7, "#e7a9b4", det)
    k.box(0.3, 16.2, 3.7, 7.0, -9.5, -2.0, "#e6cfc6", "plaster"); k.face([[0, 3.5, 0.55], [16.5, 3.5, 0.55], [16.2, 7.1, -2.1], [0.3, 7.1, -2.1]], "#8a6f58", "slats")
    k.box(0.2, 16.3, 7.0, 7.15, -9.6, -2.0, "#6e5646", "roof_flat")
    for x in (0, 16.5):
        k.prof([(x - 0.12, 3.5), (x + 0.12, 3.5), (x + 0.12, 7.3), (x - 0.12, 7.3)], -2.2, 0.6, "#e7a9b4", "plaster")
    for i, x in enumerate((1.2, 4.2, 8.2, 12.2)):       # ventanas del altillo con los afiches de la radio
        k.box(x, x + 2.2, 4.3, 5.9, -1.4, 0.35, "#e7d9d0", "plaster"); k.box(x + 0.12, x + 2.08, 4.42, 5.78, 0.35, 0.38, "#7f8f9a", "glass")
        if i < 2:
            k.calco(x + 1.1, 5.1, 0.4, "goy_aire", 1.9, luz=0.3)
    q.arbol(26.8, -12.5, "pine")
    # 915: fachada de ladrillo y fascia blanca, con el volumen blanco atrás
    det = [B(0, 12, 2.75, 3.6, 0, 0.35, "#f4f2ed", "plaster"), P(8.2, 10.1, 0.05, 2.4, "#6b4630", "door", 2)] + [B(a, a + 0.5, 0, 2.75, 0, 0.18, BRICK, "brick") for a in (0, 3.6, 7.4, 11.5)]
    for a in (0.8, 4.4):
        det += glass(a, a + 2.4, 0.8, 2.3, 2) + [awning(a - 0.1, a + 2.5, 2.6, "#3a2c28", out=0.6)]
    k = q.lote("915", 29.2, 41.2, N, 10, 3.6, "#e9e4da", det)
    k.box(0.2, 5.6, 3.6, 6.6, -9.8, -3.2, "#f4f2ed", "plaster"); k.box(1.6, 4.0, 4.4, 5.8, -3.2, -3.14, "#6d7b85", "glass"); maceta(k, 6.8, 0.6)
    k.cyl(11.0, 0.12, 2.2, 0.03, 1.0, STEEL, "metal"); k.box(10.7, 11.3, 1.0, 1.35, 1.95, 2.45, "#6b7075", "reja")
    # lote verde, pared pintada y casas blancas
    k = q.eje(41.6, 62, N)[2]
    murete(k, 0, 6.5, 1.0, 0, "#e8e3d8"); k.box(6.5, 20.2, 0, 2.5, -0.25, 0, "#d9cdb4", "plaster", True); k.calco(13.35, 1.25, 0.02, "goy_mural", 12.0, 2.4)
    q.arbol(45.5, -13.5, "pine"); q.arbol(51, -16, "round"); q.arbol(58, -13, "tipa")
    for i, (a, b, c) in enumerate(((62.6, 73.0, "#f3f1ec"), (73.4, 84.0, "#f0ebe0"))):
        w = b - a
        k = q.lote(f"casa_blanca{i}", a, b, N - 4.5, 9, 3.1, c, glass(1.0, 3.2, 0.9, 2.4, 2, "#6b4a35") + [P(w / 2 - 0.5, w / 2 + 0.5, 0.05, 2.3, "#6b4630", "door")] + glass(w - 3.4, w - 1.0, 0.9, 2.4, 2, "#6b4a35"))
        hip(k, -0.4, w + 0.4, -9.4, 0.7, 3.05, 5.0, 3.6); murete(k, 0, w / 2 - 0.8, 0.8, 4.5); murete(k, w / 2 + 0.8, w, 0.8, 4.5); bars(k, 0, w / 2 - 0.8, 0.87, 1.6, 4.4, "#2a2b2e", 0.2)
        k.box(w / 2 - 0.7, w / 2 + 0.7, 0, 0.04, 0, 4.4, "#d5cabb", "pavers"); q.arbol(a + 2.2, N - 2.2, "bush"); q.arbol(b - 2.4, N - 2.2, "street")
    # 965: Rivadavia, Mundo Celular, Federico
    q.lote("rivadavia", 84.4, 91.0, N, 9, 4.0, "#eceae4", cartel(0.1, 6.5, 2.8, 3.9, "#1f4f9e", "goy_rivadavia", 5.2, 0.2) + glass(0.4, 3.9, 0.3, 2.6, 3) + glass(4.2, 5.8, 0.05, 2.6, 1))
    q.lote("rojo", 91.2, 95.6, N, 8, 3.5, "#efe9df", glass(0.3, 2.6, 0.4, 2.5, 2, "#c4322c") + glass(2.8, 4.1, 0.05, 2.5, 1, "#c4322c") + [B(0, 4.4, 2.7, 3.3, 0, 0.15, "#f6f4ef")])
    k = q.lote("mundo", 95.8, 102.8, N - 1.6, 8, 4.0, "#e8b821", cartel(0.3, 4.6, 3.0, 3.95, "#f4f3ee", "goy_mundo", 3.7, 0.2) + glass(0.4, 3.4, 0.5, 2.6, 2, "#17181b") + glass(3.7, 5.0, 0.05, 2.6, 1, "#17181b") + glass(5.2, 6.7, 0.5, 2.6, 1, "#17181b"))
    k.face([[0, 2.95, 0], [7, 2.95, 0], [7, 2.45, 1.9], [0, 2.45, 1.9]], "#a9aeb3", "corrugated")
    for x in (0.1, 3.5, 6.9):
        k.box(x - 0.05, x + 0.05, 0, 2.5, 1.75, 1.85, "#c4322c", "metal", True)
    k = q.lote("federico", 103, 113, N, 14, 6.0, "#d9552e", [B(0, 10, 3.2, 3.4, 0, 0.35, "#f0c4a8"), C(5.0, 4.6, "goy_federico", 8.6, 0.04)] + glass(0.5, 4.4, 0.2, 3.0, 3) + glass(4.7, 6.3, 0.05, 3.0, 2) + glass(6.6, 9.5, 0.2, 3.0, 2))
    f = k.side((0, -13), (0, 0)); f.calco(6.5, 4.6, 0.03, "goy_federico", 9.5, luz=0.3); k.cyl(7.6, 6.0, -4, 0.75, 1.5, "#2f6fb4")
    k = q.lote("carpa", 113.2, 118.4, N, 9, 3.4, "#f1efea", glass(0.4, 4.8, 0.3, 2.6, 3) + [B(0, 5.2, 2.7, 3.4, 0, 0.12, "#e4e1da")])
    k.face([[0, 3.4, 0.5], [5.2, 3.4, 0.5], [2.6, 5.0, -3.5]], "#f6f5f1"); k.face([[5.2, 3.4, 0.5], [5.2, 3.4, -8], [2.6, 5.0, -3.5]], "#e9e7e1"); k.face([[0, 3.4, -8], [0, 3.4, 0.5], [2.6, 5.0, -3.5]], "#e9e7e1")
    # 977 Neck's
    k = q.eje(118.6, 121.4, N)[2]
    k.box(0, 2.8, 0, 2.3, -0.1, 0, "#6b4a35", "slats", True); k.calco(1.4, 1.5, 0.03, "goy_vende", 1.05)
    k = q.lote("necks", 121.6, 130.4, N - 2.2, 9, 3.9, "#f4f2ee", [B(0, 8.8, 2.8, 3.9, 0, 0.3, "#f6f5f1"), C(4.4, 3.35, "goy_necks", 6.2, 0.32)] + glass(0.5, 5.4, 0.3, 2.7, 4) + glass(5.7, 7.0, 0.05, 2.7, 1) + glass(7.3, 8.4, 0.3, 2.7, 1))
    bars(k, 0.5, 5.4, 0.3, 2.7, 0.14, "#17181b", 0.35); murete(k, 0.2, 5.2, 0.6, 2.1); k.box(5.4, 7.2, 0, 0.05, 0, 2.2, "#8f9296", "concrete")
    q.arbol(130.7, -6.9, "jacaranda")
    # 999 Avícola, garaje y Danal
    k = q.lote("avicola", 131.6, 138.8, N, 9, 4.2, "#d9cdbf", [B(0, 7.2, 2.7, 4.2, 0, 0.25, "#6e2a26", "slats"), C(3.6, 3.45, "goy_avicola", 2.7, 0.28)] + glass(0.4, 4.6, 0.3, 2.6, 3) + glass(4.9, 6.7, 0.05, 2.6, 2))
    k.box(0, 7.2, 0.02, 0.05, 0, 2.4, "#c4785a", "pavers")
    for x, n in ((1.0, "goy_oferta1"), (6.6, "goy_oferta2")):
        k.box(x - 0.42, x + 0.42, 0.12, 1.15, 1.3, 1.35, "#8a5b3c", "slats"); k.calco(x, 0.65, 1.37, n, 0.8)
    q.lote("garaje", 139, 144, N, 8, 3.3, "#b9b4ab", cortina(0.3, 3.3, 0.05, 2.6, "#9a9da1") + [P(3.7, 4.6, 0.05, 2.3, "#5f3f2c", "door")])
    det = [P(0, 10, 3.0, 5.6, "#b3202f", "plaster"), B(1.0, 7.4, 3.05, 5.05, 0, 0.55, "#8d5136"), C(4.2, 4.05, "goy_danal", 6.2, 0.58, 1.9), C(2.4, 2.75, "goy_marcas", 4.2, 0.05), C(6.2, 1.4, "goy_oferta1", 0.8, 0.12), C(9.6, 1.4, "goy_oferta2", 0.8, 0.12)]
    k = q.lote("danal", 144.2, 154.2, N, 11, 5.6, "#f3f0ea", det + glass(0.6, 4.4, 0.3, 2.5, 3) + glass(4.7, 5.7, 0.05, 2.5, 1) + glass(6.8, 9.1, 0.3, 2.5, 2))
    f = k.side((9.4, 0), (9.4, 1.0))
    f.box(0, 0.9, 2.6, 5.4, -0.06, 0.06, "#bf1f31")
    for z, bk in ((0.08, False), (-0.08, True)):
        f.calco(0.45, 4.0, z, "goy_danal_v", 0.52, 2.7, 0.5, bk)
    q.arbol(156.6, -10.4, "sauce")
    # bloques, chapa y la casa del fondo
    k = q.eje(154.4, 166.2, N)[2]
    k.box(1.0, 3.8, 0, 1.9, -0.2, 0, "#b3b1ac", "concrete", True); k.box(3.8, 5.2, 0, 1.9, -0.08, 0, "#9ea2a5", "corrugated", True); murete(k, 8.4, 11.6, 0.75, 0, "#c4453a"); k.box(8.4, 11.6, 0.75, 1.1, -0.2, 0, WHITE, "plaster")
    k = q.lote("casa_azul", 155.7, 165.8, N - 9, 8, 3.0, "#dfe2e4", glass(1.0, 3.4, 0.9, 2.3, 2) + [P(4.6, 5.6, 0.05, 2.2, "#6b4630", "door")] + glass(6.6, 9.0, 0.9, 2.3, 2))
    hip(k, -0.4, 10.5, -8.4, 0.6, 2.95, 5.0, 3.5, "#93a3b0", "slats")
    # 1027 La Pescadería, pérgola oscura y La Nueva Bodega
    k = q.lote("pescaderia", 166.4, 173.4, N - 1.2, 9, 4.2, "#f5f4f0", cartel(0.2, 6.8, 2.95, 4.0, "#8fcbe6", "goy_pescaderia", 6.2, 0.18) + glass(0.4, 4.2, 0.6, 2.7, 3, "#f5f4f0") + glass(4.6, 6.2, 0.35, 2.7, 1, "#f5f4f0"))
    terraza(k, 3.6, 7.0, 1.0, 0.34, 2, "#e4e1da"); k.rail(3.6, 4.4, 0.34, 0.98, WHITE, 0.95, 0.8, False)
    k = q.eje(173.7, 176.3, N)[2]
    for x in (0.1, 2.5):
        for z in (-0.1, -3.4):
            k.box(x - 0.08, x + 0.08, 0, 2.7, z - 0.08, z + 0.08, "#3f2d24", "slats", True)
    for i in range(8):
        k.box(0, 2.6, 2.7, 2.82, -3.4 + i * 0.47, -3.3 + i * 0.47, "#3f2d24", "slats")
    _bodega(q)
    # 1071: galería de ladrillo con techito de chapa
    w = 13.6
    det = [B(0, w, 2.85, 3.05, 0, 2.3, "#4a4d51", "metal")]
    for a, b, d in ((0.2, 3.1, 0), (3.6, 6.5, 1), (7.0, 10.0, 1), (10.5, 13.3, 0)):
        det += glass(a, b, 0.25, 2.75, 3)
    det += [C(5.1, 4.0, "goy_mazapan", 3.3, 0.1), C(8.6, 3.95, "goy_renault", 2.9, 0.1), C(11.9, 3.95, "goy_sabor", 2.9, 0.1), C(6.75, 1.7, "goy_mazapan_v", 0.3, 0.1), P(3.8, 4.7, 0.3, 2.6, "#c4552f", "plain", 1, 0.05), P(7.1, 7.6, 0.3, 2.7, "#e3bd2c", "plain", 1, 0.05)]
    k = q.lote("mazapan", 191.4, 205, N - 2.4, 10, 5.0, "#e2b79c", det, material="ladrillo")
    k.box(0, w, 0, 0.16, 0, 3.3, "#c98b6d", "pavers", True)
    for x in (0.4, 3.35, 6.8, 10.2, 13.2):
        k.box(x - 0.06, x + 0.06, 0.16, 2.85, 2.1, 2.22, "#34363a", "metal", True)
    k.box(9.0, 12.4, 5.0, 6.1, -7, -4.5, "#f4f2ee", "plaster"); k.box(5.6, 6.2, 0.16, 1.1, 1.4, 1.45, "#23292a"); k.box(1.0, 1.6, 0.16, 1.2, 1.4, 1.45, "#f1efe9")
    for x in (11.0, 11.9, 12.8):
        maceta(k, x, 0.4, "#b9775c", 0.35, 0.16)
    # 1083 Maxikiosco Cardozo
    k = q.lote("cardozo", 205.2, 211.0, N, 8, 4.5, "#2f6fc0", [B(0, 5.8, 3.0, 4.5, 0, 0.35, "#2b2c2f", "slats"), C(2.9, 3.75, "goy_cardozo", 5.4, 0.38), awning(-0.2, 5.6, 2.95, "#c8282f", "#d8343a", 1.7), P(0.5, 1.6, 0.05, 2.3, "#22252a", "door"), B(0, 5.8, 0, 0.35, 0, 0.08, "#4a4d51")]
               + glass(2.6, 5.2, 0.6, 2.2, 3, "#17181b"))
    k.box(0.6, 5.2, 4.5, 6.4, -7.6, -3.0, "#f0ede6", "plaster"); hip(k, 0.2, 5.6, -8, -2.6, 6.4, 7.6, 2.4, "#e39a74"); k.box(4.2, 5.4, 4.5, 8.4, -4.4, -3.6, "#f6f5f1", "plaster")
    for i in range(7):
        k.ball(0.3 + i * 0.85, 2.9, 0.5, 0.05, "#ffe7a0", "luz")
    k = q.lote("garaje_madera", 211.2, 214.2, N - 3, 6, 3.1, "#f1efe9", [P(0.2, 2.8, 0.05, 2.4, "#b0703c", "door", 3)]); k.box(0.2, 1.0, 0, 0.04, 0, 4.4, "#b9664c", "pavers"); k.box(2.0, 2.8, 0, 0.04, 0, 4.4, "#b9664c", "pavers")
    k = q.lote("huella", 214.4, 217.2, N, 9, 3.6, "#f4f3ef", [C(1.4, 3.0, "goy_huella", 0.8, 0.03), P(0.8, 1.9, 0.05, 2.2, "#e9e7e1", "door")]); bars(k, 0.7, 2.0, 0.05, 2.3, 0.1, "#2a2b2e", 0.15)
    # Annie Locuras, esquina del pasaje Córdoba
    og, blk = "#e2702a", "#1d1a19"
    det = [B(0, 10.4, 2.65, 4.15, 0, 0.3, blk), B(0, 10.4, 0, 0.75, 0, 0.12, og, "plaster"), P(0, 10.4, 0.75, 2.65, og), C(2.6, 3.4, "goy_annie2", 4.6, 0.33), C(8.0, 3.4, "goy_annie", 4.6, 0.33), P(0.3, 1.4, 0.05, 2.5, "#7a4a2c", "door", 1, 0.14)]
    det += glass(1.7, 4.6, 0.75, 2.55, 2, blk) + glass(5.0, 7.2, 0.75, 2.55, 2, blk) + glass(7.6, 10.1, 0.75, 2.55, 2, blk) + [C(3.1, 1.6, "goy_annie_v", 2.0, 0.13), C(8.8, 1.6, "goy_annie_v", 2.0, 0.13)]
    k = q.lote("annie", 217.4, 227.8, N, 8, 4.0, og, det)
    f = k.side((10.4, 0), (10.4, -8)); f.box(0, 8, 2.65, 4.15, 0, 0.3, blk); f.box(0, 8, 0, 0.75, 0, 0.1, og, "plaster"); f.calco(2.1, 3.4, 0.33, "goy_annie", 3.6, luz=0.5)
    f.box(0.5, 3.4, 0.8, 2.5, 0, 0.05, "#7f8f9a", "glass"); f.box(4.6, 6.0, 0, 2.3, 0, 0.06, "#3a3c40", "shutter"); k.cyl(5.2, 4.0, -4.5, 0.6, 1.2, "#cfc9bd")
    for i, c in enumerate(("#d94f8a", "#3f9a4c", "#e8b821", "#58a94a")):
        k.cyl(5.2 + i * 0.5, 0.12, 0.7, 0.2, 0.42, c)


def _bodega(q: Cuadra) -> None:
    """La Nueva Bodega: playón de autos, portón rojo al fondo, salón vidriado con techo de chapa y la pared larga hasta la vereda (fotos 24 y 26)."""
    r, w, g = "#a8332c", "#f4f0e8", "#7f8a90"
    k = q.eje(176.5, 191.2, N)[2]
    pts = [(0.3, -10), (3.7, -10), (3.7, -12.4), (6.0, -12.4), (6.0, -10.6), (11.5, -10.6), (11.5, -18), (0.3, -18)]
    ala = [(11.5, -0.4), (14.7, -0.4), (14.7, -18), (11.5, -18)]
    for p, h in ((pts, 5.2), (ala, 5.9)):
        walls(k, p, 0, h, w, "plaster"); k.slab(p[::-1], h - 0.25, h - 0.15, "#a8a49a", tex="roof_flat"); walls(k, p, 0, 0.7, r, "plain", 0.1, False, 0.05); walls(k, p, h - 0.5, h - 0.25, r, "plain", 0.3, False, 0.12)
    k.box(4.4, 5.3, 5.0, 6.7, -15, -14, w, "plaster"); k.box(4.35, 5.35, 6.4, 6.6, -15.05, -13.95, r)
    # portón rojo de dos hojas
    f = k.side((0.3, -10), (3.7, -10)); f.box(0.35, 3.05, 0.05, 3.0, 0, 0.07, r); f.calco(1.7, 3.95, 0.04, "goy_bodega2", 2.6, luz=0.4)
    for i in range(4):
        for y in (0.25, 1.65):
            f.box(0.45 + i * 0.65, 1.0 + i * 0.65, y, y + 1.2, 0.07, 0.1, "#b8433a")
    f.box(1.68, 1.72, 0.05, 3.0, 0.07, 0.11, "#6d1f1b")
    f = k.side((3.7, -12.4), (6.0, -12.4)); f.calco(1.15, 3.9, 0.04, "goy_bodega_txt", 2.1, luz=0.3); f.box(0.2, 2.1, 0.9, 2.6, 0, 0.06, g, "glass")
    k.face([[3.7, 3.1, -12.3], [6.0, 3.1, -12.3], [6.0, 2.4, -10.8], [3.7, 2.4, -10.8]], "#f8f6f0"); maceta(k, 4.3, -10.4, "#b9775c", 0.45)
    # salón vidriado sobre zócalo, techo de chapa gris a tres aguas y toldos bajados
    x0, x1, z0, z1, h0 = 5.6, 11.4, -10.5, -6.6, 0.6
    k.box(x0, x1, 0, h0, z0, z1, r, "plain", True); k.box(x0 + 0.1, x1, h0, 3.2, z0, z1 - 0.1, w, "plaster", True)
    k.face([[x0 - 0.5, 3.1, z1 + 0.6], [x1 + 0.1, 3.1, z1 + 0.6], [x1 + 0.1, 4.0, z0], [x0 + 1.4, 4.0, z0]], "#a9aca8", "corrugated"); k.face([[x0 - 0.5, 3.1, z0], [x0 - 0.5, 3.1, z1 + 0.6], [x0 + 1.4, 4.0, z0]], "#a9aca8", "corrugated")
    k.box(x0 - 0.5, x1 + 0.1, 2.98, 3.12, z1 + 0.5, z1 + 0.62, "#efe9dd"); k.box(x0 - 0.5, x0 - 0.4, 2.98, 3.12, z0, z1 + 0.6, "#efe9dd"); k.slab([(x0 - 0.45, z0), (x1, z0), (x1, z1 + 0.55), (x0 - 0.45, z1 + 0.55)], 2.94, 3.0, "#e9e3d8", "#e9e3d8")
    f = k.side((x0 + 0.1, z1 - 0.1), (x1, z1 - 0.1))
    for a, b, y0 in ((0.25, 1.25, 1.0), (1.55, 2.75, h0 + 0.02), (3.15, 5.5, 1.1)):
        f.box(a - 0.1, b + 0.1, y0 - 0.1 * (y0 > 0.9), 2.85, 0, 0.05, r); f.box(a, b, y0, 2.75, 0.04, 0.08, g if y0 > 0.9 else "#4a4246", "glass"); f.box((a + b) / 2 - 0.03, (a + b) / 2 + 0.03, y0, 2.75, 0.06, 0.1, w)
    f.calco(4.3, 1.55, 0.12, "goy_bodega2", 1.0)
    f = k.side((x0 + 0.1, z0), (x0 + 0.1, z1 - 0.1)); f.box(0.4, 3.4, 1.0, 2.8, 0, 0.05, r); f.box(0.5, 3.3, 1.1, 2.7, 0.04, 0.08, g, "glass")
    for a, b, y, z in ((5.7, 7.1, 2.25, 1.5), (7.2, 8.6, 2.45, 1.2), (8.8, 9.6, 2.0, 0.9), (9.7, 11.3, 1.9, 0.8)):
        k.face([[a, 2.96, z1 + 0.5], [b, 2.96, z1 + 0.5], [b, y - 0.3, z1 + z], [a, y - 0.3, z1 + z]] if z < 1 else [[a, 2.9, z1], [b, 2.9, z1], [b, y, z1 + z], [a, y, z1 + z]], "#f8f4ea")
    k.box(6.9, 11.4, 0, h0, z1, z1 + 1.3, "#d9cbbd", "concrete", True); k.stairs(7.0, 8.6, z1 + 2.8, z1 + 1.3, h0, 4, "#b9574a"); k.rail(8.7, 11.4, h0, z1 + 1.25, "#8a7d72", 0.85, 0.6); k.calco(9.5, 1.0, z1 + 1.32, "goy_horario", 0.9)
    for x in (6.95, 8.65):
        k.cyl(x, 0, z1 + 2.7, 0.03, 0.95, "#8a7d72", "metal")
    f = k.side((6.0, -10.6), (11.5, -10.6)); f.calco(1.9, 4.42, 0.04, "goy_bodega", 3.4, luz=0.4); f.calco(4.5, 4.42, 0.04, "goy_bodega2", 1.4, luz=0.4)
    # pared larga: mural y logo; al frente, el edificio con balcón
    f = k.side((11.5, -10.6), (11.5, -0.4)); f.box(4.6, 8.8, 0.9, 3.3, 0, 0.05, "#8a6048"); f.calco(6.7, 2.1, 0.07, "goy_vino", 3.9, 2.3); f.calco(6.9, 4.4, 0.04, "goy_bodega2", 2.8, luz=0.5)
    k.box(11.4, 14.8, 5.9, 7.2, -5, -0.4, w, "plaster"); k.box(11.3, 14.8, 3.9, 4.1, -0.4, 0.75, "#c9c3b6", "concrete"); k.rail(11.4, 14.7, 4.1, 0.68, "#b5a67e", 0.8, 0.8, False); k.box(12.4, 13.8, 4.1, 6.0, -0.4, -0.34, g, "glass")
    f = k.side((11.5, -0.4), (14.7, -0.4)); f.box(0.2, 0.75, 0.2, 1.5, 0, 0.3, w, "plaster", True); f.box(1.4, 1.95, 1.1, 1.6, 0, 0.03, "#8f9498", "metal"); f.box(2.4, 3.0, 0.5, 1.2, 0, 0.03, "#8f9498", "metal")
    # cerco de tablas del vecino y cartel redondo
    for i in range(9):
        k.box(0.1, 0.16, 0.2 + i * 0.22, 0.34 + i * 0.22, -9.6, -0.2, "#cbb79c", "slats")
    k.hit(0.08, 0.18, 0, 2, -9.6, -0.2); k.cyl(0.5, 0, -0.5, 0.06, 3.7, "#d8d4c8", "metal"); k.box(0.5, 1.7, 3.55, 3.62, -0.53, -0.47, "#d8d4c8", "metal"); k.box(0.72, 1.62, 2.55, 3.4, -0.53, -0.47, "#5f5a52")
    k.calco(1.17, 2.98, -0.45, "goy_bodega_r", 0.86); k.calco(1.17, 2.98, -0.55, "goy_bodega_r", 0.86, back=True)


# ---------------------------------------------------------------- vereda par (sudoeste): x corre de las rotondas hacia Yrigoyen

def _par(q: Cuadra) -> None:
    # 850 Rodamax, portón y cerco
    w = 18.0
    det = [B(0, w, 3.35, 4.45, 0, 0.35, "#1e4c9c"), C(9, 3.9, "goy_rodamax", 17.6, 0.38, 1.05), B(0, w, 0, 1.0, 0, 0.05, "#9a9da1"), B(0, w, 1.0, 1.1, 0, 0.06, "#e8c22e")]
    k = q.lote("rodamax", -50, -32, S, 9, 5.2, "#eceae5", det)
    for i in range(3):
        a = 0.7 + i * 5.8
        k.box(a, a + 5.0, 0, 3.25, 0.02, 0.08, "#202225"); k.box(a, a + 5.0, 2.95, 3.25, 0.08, 0.16, "#8f9296", "shutter")
        for j in range(3):
            for m in range(3 - j % 2):
                k.cyl(a + 0.5 + j * 0.7, 0.1 + 0.24 * m, 0.55, 0.33, 0.22, "#17181b", "rubber")
        k.box(a + 3.2, a + 3.6, 0.1, 2.6, 0.1, 0.4, "#c4322c", "metal"); k.box(a + 3.7, a + 4.7, 0.1, 1.0, 0.1, 0.45, "#2f5fae", "metal")
    k = q.eje(-31.8, -17.4, S)[2]
    seto(k, 0.2, 8.6, -0.4, 1.9); pilar(k, 9.2, 0); k.box(9.6, 13.9, 0, 2.0, -0.05, 0, "#34363a", "reja", True); bars(k, 9.6, 13.9, 0, 2.0, 0.02, "#2a2b2e", 0.16)
    q.arbol(-28, S + 5, "tipa"); q.arbol(-22, S + 8, "round")
    # esquina baja de Evaristo Carriego: fascia de chapa gris, escalones, rampa y césped
    k = q.lote("carriego", -17, -3.6, S + 5, 10, 3.9, "#f3f1ec", [B(0, 13.4, 2.8, 3.9, 0, 0.35, "#a9adb1", "corrugated"), P(9.0, 10.0, 0.6, 2.6, "#e9e7e1", "door")] + glass(1.6, 4.4, 1.2, 2.5, 2) + glass(11.0, 12.8, 1.2, 2.5, 1))
    bars(k, 1.6, 4.4, 1.2, 2.5, 0.14, "#2a2b2e", 0.16); terraza(k, 8.2, 10.8, 1.2, 0.55, 3, "#d5cfc3"); murete(k, 6.6, 8.1, 0.9, 1.6, BRICK, "brick"); murete(k, 10.9, 13.4, 0.7, 2.4); seto(k, 0.2, 5.5, 3.6, 0.9)
    q.arbol(-6.5, S + 2.2, "sauce")
    # 900 Garin, con ochava
    k = q.eje(11.4, 24, S)[2]
    H, bl = 5.0, "#1c55a5"
    ring = [(0, 0), (9.6, 0), (12.6, -3), (12.6, -12), (0, -12)]
    walls(k, ring, 0, H, "#e8e8e6", "plaster"); k.slab(ring[::-1], H - 0.2, H - 0.1, "#a8a49a", tex="roof_flat"); walls(k, ring, 3.0, H + 0.1, bl, "corrugated", 0.2, False, 0.16); walls(k, ring, 0, 0.5, "#26272a", "piedra", 0.1, False, 0.08)
    for a, b, n, door in (((0, 0), (9.6, 0), 5, ()), ((9.6, 0), (12.6, -3), 2, (1,)), ((12.6, -3), (12.6, -12), 4, ())):
        f, ln = k.side(a, b), math.dist(a, b)
        f.box(0.15, ln - 0.15, 0.5 if not door else 0.05, 2.9, 0, 0.06, "#7f8f9a", "glass")
        for i in range(n + 1):
            x = 0.15 + (ln - 0.3) * i / n
            f.box(x - 0.05, x + 0.05, 0.05, 2.9, 0, 0.12, "#e8e8e6")
    f = k.side((0, 0), (9.6, 0)); f.calco(4.6, 4.05, 0.2, "goy_garin", 8.4, luz=0.6)
    f = k.side((9.6, 0), (12.6, -3)); f.calco(2.1, 4.05, 0.2, "goy_tersuave", 2.6, luz=0.6)
    for i, c in enumerate(("#e8c22e", "#c4322c")):
        f.box(0.8, 3.4, 0, 0.14 * (2 - i), 0, 0.45 * (i + 1), c, "concrete")
    f = k.side((12.6, -3), (12.6, -12)); f.calco(4.5, 4.05, 0.2, "goy_garin", 7.0, luz=0.6)
    for x in (1.5, 4.8, 8.0):
        maceta(k, x, 0.55, "#26272a", 0.4)
    # 916 Plena, vivero y Rapipago
    w = 12.7
    det = [P(0, w, 0, 3.2, "#5a5d62", "corrugated", 4), B(0, w, 3.2, 3.4, 0, 1.2, "#d9d7d1", "concrete"), C(3.4, 5.9, "goy_plena", 4.2, 0.05), *cartel(0.3, 3.2, 2.45, 3.1, "#2f6b3c", "goy_vivero", 2.4), *cartel(8.6, 12.4, 2.35, 3.15, "#22306b", "goy_rapipago", 3.2),
           {"k": "disco", "u": [6.9], "y": 2.75, "r": 0.36, "d": 0.14, "c": "#ef7a22"}]
    det += glass(0.4, 3.1, 0.3, 2.3, 2) + glass(4.0, 5.0, 0.05, 2.3, 1) + glass(5.4, 8.2, 0.3, 2.3, 2) + glass(8.8, 12.2, 0.05, 2.3, 3) + glass(1.0, 5.6, 3.5, 5.2, 3, "#f2f2ee") + glass(6.6, 11.4, 3.5, 5.6, 3, "#f2f2ee")
    k = q.lote("plena", 24.2, 36.9, S, 11, 6.8, "#43464b", det)
    k.rail(0, w, 3.4, 1.15, "#f2f2ee", 0.95, 1.2, False); bars(k, 0.4, 3.1, 0.3, 2.3, 0.14, "#2a2b2e", 0.2)
    k.box(-0.05, 0.05, 3.6, 6.0, 0.05, 1.05, "#efeee9"); f = k.side((-0.06, 0.05), (-0.06, 1.05)); f.calco(0.5, 4.8, 0.01, "goy_pilates", 1.0)
    k.box(9.3, 10.1, 0.12, 1.5, 0.5, 0.55, "#c4322c"); k.cyl(12.3, 0.12, 0.8, 0.03, 2.3, STEEL, "metal"); k.box(11.7, 12.3, 0.7, 2.3, 0.78, 0.82, "#6a3f9a")
    # lote verde, muro, y entrada de autos con techo de chapa
    k = q.eje(37.1, 53.8, S)[2]
    k.box(0, 5.6, 2.75, 2.85, -7, -1.0, "#9ea2a5", "corrugated", False, 0.0, 3.0)
    for x in (0.2, 5.4):
        for z in (-1.2, -6.8):
            k.box(x - 0.06, x + 0.06, 0, 2.8, z - 0.06, z + 0.06, STEEL, "metal", True)
    k.box(5.7, 8.2, 0, 2.3, -0.25, 0, BRICK, "brick", True); murete(k, 8.2, 12.6, 0.5, 0, "#cfc6b6", "piedra"); k.box(12.6, 16.7, 0, 2.2, -0.2, 0, "#f3f1ec", "plaster", True)
    for s, t, ty in ((41.5, 25, "pine"), (45, 28, "tipa"), (39, 30, "round"), (53.4, 22.4, "bush")):
        q.arbol(s, t, ty)
    # 934 Cima
    w = 10.4
    bl, og = "#2b3f86", "#c9703a"
    det = [B(-0.05, w + 0.05, 5.0, 7.5, 0, 0.45, "#1b1c1f"), B(0, w, 4.65, 5.0, 0, 0.35, bl), C(4.9, 6.25, "goy_cima", 4.3, 0.48), B(0, w, 2.75, 3.0, 0, 0.14, bl)]
    det += glass(0.9, 6.6, 3.0, 4.65, 4) + glass(6.9, 10.1, 3.45, 4.65, 2) + [P(7.0, 8.4, 3.02, 3.38, og, "glass", 1, 0.06), P(8.6, 10.0, 3.02, 3.38, og, "glass", 1, 0.06)]
    det += glass(0.9, 2.6, 0.35, 2.75, 1) + glass(2.8, 4.2, 0.05, 2.75, 2) + glass(4.4, 6.6, 0.35, 2.75, 2) + [B(a, a + 0.24, 0, 4.65, 0, 0.2, bl) for a in (0, 0.62, 6.65, 10.16)]
    det += [B(6.95, 10.1, 0.02, 2.72, 0, 0.08, "#3a3d42", "metal")] + [B(a, a + 0.04, 0.05, 2.7, 0.08, 0.11, "#26282b") for a in (7.95, 9.05)]
    k = q.lote("cima", 54.2, 64.6, S + 3, 11, 7.3, "#24262a", det)
    for x0, x1 in ((0.2, 2.5), (3.7, 6.7)):             # tarimas con pérgola y telas blancas
        k.box(x0, x1, 0, 0.3, 0.5, 2.9, "#a9603f", "slats", True)
        for x in (x0 + 0.08, x1 - 0.08):
            for z in (0.6, 2.8):
                k.box(x - 0.05, x + 0.05, 0.3, 2.75, z - 0.05, z + 0.05, "#7a4a30", "slats", z > 1)
            k.box(x - 0.05, x + 0.05, 2.7, 2.8, 0.55, 2.85, "#7a4a30", "slats")
        k.box(x0, x1, 2.7, 2.8, 2.76, 2.86, "#7a4a30", "slats"); k.box(x0, x1, 2.7, 2.8, 0.55, 0.65, "#7a4a30", "slats")
        k.stairs(x0 + 0.15, x1 - 0.4, 3.5, 2.9, 0.3, 2, "#a9603f")
        x = x1 - 0.2; k.box(x - 0.13, x + 0.13, 0.1, 2.75, 2.86, 2.95, "#f7f5ef"); m = (x0 + x1) / 2
        k.face([[x0 + 0.2, 2.8, 2.9], [m, 2.3, 2.95], [m, 2.08, 2.95], [x0 + 0.2, 2.62, 2.9]], "#f7f5ef"); k.face([[m, 2.3, 2.95], [x, 2.8, 2.9], [x, 2.62, 2.9], [m, 2.08, 2.95]], "#f7f5ef")
    k.cyl(5.2, 0.3, 1.6, 0.04, 0.72, DARK, "metal"); k.cyl(5.2, 1.02, 1.6, 0.36, 0.04, "#8a5f3c", "slats"); k.hit(4.84, 5.56, 0.3, 1.04, 1.24, 1.96)
    for s in (-0.62, 0.62):
        k.box(5.2 + s - 0.18, 5.2 + s + 0.18, 0.7, 0.75, 1.42, 1.78, DARK); k.box(5.2 + s * 1.28 - 0.02, 5.2 + s * 1.28 + 0.02, 0.3, 1.12, 1.42, 1.78, DARK)
    k.box(10.5, 11.1, 0, 1.6, 1.6, 2.1, BRICK, "brick", True)
    # Pittsburgh, ferretería, peluquería y Hard Computación
    w = 10.0
    det = [B(0, w, 2.9, 4.4, 0, 0.3, "#6d1f2c"), C(6.1, 3.65, "goy_pittsburgh", 6.6, 0.32), B(0.3, 2.3, 2.95, 4.3, 0.3, 0.4, WHITE), C(1.3, 3.62, "goy_ppg", 1.9, 0.43)] + [B(a, a + 0.4, 0, 2.9, 0, 0.3, "#f3f1ec", "plaster") for a in (0, 3.2, 6.4, 9.6)]
    q.lote("pittsburgh", 65, 75, S, 10, 4.6, "#efece6", det + glass(0.5, 3.1, 0.3, 2.8, 2) + glass(3.7, 6.3, 0.05, 2.8, 2) + glass(6.9, 9.5, 0.3, 2.8, 2))
    q.lote("ferreteria", 75.2, 84.6, S, 9, 4.0, "#e9ddd2", cartel(0.1, 5.8, 2.8, 3.7, "#f6f0f2", "goy_ferreteria", 5.4) + cartel(6.0, 9.2, 2.85, 3.6, "#f4f3ee", "goy_peluq", 2.5) + glass(0.3, 3.4, 0.3, 2.6, 2) + glass(3.7, 5.6, 0.05, 2.6, 2) + glass(6.2, 7.9, 0.4, 2.6, 1) + glass(8.0, 9.0, 0.05, 2.6, 1))
    q.lote("hc", 84.8, 94, S, 10, 5.0, "#1d1e21", [P(0, 9.2, 2.8, 5.0, "#1d1e21", "corrugated", 4), C(4.6, 3.95, "goy_hc", 7.2, 0.08)] + glass(0.5, 5.6, 0.3, 2.6, 4) + glass(5.9, 7.5, 0.05, 2.6, 2) + cortina(7.8, 8.9, 0.05, 2.6, "#4a4d51"))
    _arcos(q)
    # B&B y Vagoneta, casa blanca de tejas, en alto
    w, y = 12.2, 0.6
    det = [P(0.4, 5.6, y + 2.5, y + 2.6, "#d5cabb"), C(3.0, y + 3.0, "goy_vagoneta", 2.6, 0.1), C(9.0, y + 3.0, "goy_bb", 2.1, 0.1)] + glass(0.7, 2.9, y + 0.5, y + 2.3, 2) + glass(3.4, 4.6, y + 0.02, y + 2.3, 1) + glass(6.4, 7.6, y + 0.02, y + 2.3, 1) + glass(8.2, 11.4, y + 0.4, y + 2.3, 3)
    k = q.lote("vagoneta", 108.6, 120.8, S + 4.2, 10, 4.3, "#f4f2ee", det)
    hip(k, -0.4, w + 0.4, -10.4, 0.8, 4.25, 6.6, 4.0); k.box(0, w, 0, y, 0, 2.2, "#d5cfc3", "concrete", True); k.stairs(6.0, 8.2, 3.5, 2.2, y, 4, "#d5cfc3"); k.ramp(1.0, 3.0, 4.6, 2.2, 0, y, "#a9794f")
    k.rail(3.1, 5.9, y, 2.15, "#2a2b2e", 0.9, 0.9); k.rail(8.3, 12.1, y, 2.15, "#2a2b2e", 0.9, 0.9); murete(k, 3.2, 5.8, 0.5, 4.2); pilar(k, 9.4, 4.1); murete(k, 9.8, 12.1, 0.5, 4.2)
    # Colazione, Maxikiosco-Bar y Becerra
    k = q.lote("colazione", 121, 128.2, S + 1.2, 10, 4.2, "#e4ddd0", cartel(0, 7.2, 2.9, 3.7, "#2a2526", "goy_colazione", 6.6, 0.25) + glass(0.4, 4.4, 0.4, 2.7, 3, "#2a2526", "#cfd8da") + glass(4.8, 6.2, 0.3, 2.7, 1, "#2a2526", "#cfd8da"))
    k.ramp(4.6, 6.4, 2.0, 0.5, 0, 0.3, "#c9c3b7"); k.box(4.6, 6.4, 0, 0.3, 0, 0.5, "#c9c3b7", "concrete", True); murete(k, 0.3, 4.2, 0.55, 1.1)
    k = q.lote("maxi", 128.4, 135.8, S + 2.2, 9, 4.1, "#f2efe8", cartel(0, 7.4, 2.95, 3.85, "#f5f4ef", "goy_maxi", 6.8, 0.2) + glass(0.4, 4.6, 0.3, 2.6, 3) + glass(4.9, 6.6, 0.05, 2.6, 2) + [C(6.9, 1.7, "goy_foto", 0.8, 0.05)])
    k.face([[0, 2.9, 0], [7.4, 2.9, 0], [7.4, 2.5, 2.1], [0, 2.5, 2.1]], "#f2f2ee", "corrugated")
    for x in (0.1, 3.7, 7.3):
        k.box(x - 0.04, x + 0.04, 0, 2.55, 2.0, 2.08, "#d9d9d5", "metal", True)
    for x0, x1 in ((0.1, 4.4), (6.4, 7.3)):
        k.box(x0, x1, 0.1, 1.0, 1.95, 2.0, "#9a6b45", "slats", True)
    for x in (1.0, 2.9):
        k.box(x - 0.45, x + 0.45, 0.2, 1.15, 2.01, 2.04, "#23292a"); k.calco(x, 0.68, 2.06, "coca_ovalo", 0.8)
    k.prof([(5.2, 0.1), (5.6, 0.1), (5.62, 1.0), (5.72, 1.35), (5.55, 1.5), (5.52, 1.75), (5.28, 1.75), (5.25, 1.5), (5.05, 1.35), (5.18, 1.0)], 2.3, 2.34, "#3f9a4c")
    mar = "#6f1d28"
    k = q.lote("becerra", 136, 143.8, S, 11, 4.6, "#e6dfd3", cartel(-0.02, 7.8, 3.0, 4.1, mar, "goy_becerra", 7.0, 0.25) + cortina(0.9, 3.7, 0.05, 2.8, "#8a2c38") + cortina(4.4, 7.2, 0.05, 2.8, "#8a2c38") + [B(a, a + 0.6, 0, 3.0, 0, 0.15, "#cfc6b6", "piedra") for a in (0.1, 3.75, 7.2)])
    f = k.side((0, -11), (0, 0)); f.box(0, 11, 3.0, 4.1, 0, 0.25, mar); f.calco(7.0, 3.55, 0.28, "goy_becerra", 6.4, luz=0.5)
    for a in (1.0, 5.2):
        f.box(a, a + 3.2, 0.05, 2.8, 0, 0.05, "#8a2c38", "shutter")
    # lote verde de Hugo Wast: muro bajo de ladrillo con pilares de sombrero de tejas
    k = q.eje(156.8, 208.4, S + 0.4)[2]
    for a, b in ((0, 21.4), (21.4, 26.8), (26.8, 51.6)):
        k.box(a, b, 0, 0.95 if a != 21.4 else 1.1, -0.28, 0, "#d9ab92", "brick", True); k.box(a, b, 0.95 if a != 21.4 else 1.1, 1.05 if a != 21.4 else 1.2, -0.33, 0.05, "#c08d74", "brick")
    for x in (0.4, 12.5, 21.4, 26.8, 39, 51.2):
        k.box(x - 0.35, x + 0.35, 0, 1.55, -0.5, 0.2, "#c99a80", "brick", True); hip(k, x - 0.55, x + 0.55, -0.7, 0.4, 1.55, 2.0, 0.35, "#e39a74")
    k.calco(15.5, 0.55, 0.02, "goy_graf", 5.2, 0.95); k.calco(32.5, 0.55, 0.02, "goy_graf", 4.6, 0.85)
    side = q.o.side(G(156.6, 118), G(156.8, S + 0.4)); side.box(0, 97, 0, 0.95, -0.28, 0, "#d9ab92", "brick", True)
    for s, t, ty in ((205, 31, "tipa"), (199, 45, "round"), (186, 52, "tipa"), (172, 56, "eucalipto"), (163, 48, "round"), (206, 52, "tall"), (178, 40, "bush"), (192, 34, "bush"), (166, 78, "tipa"), (183, 84, "round"), (201, 76, "tipa"), (204, 98, "eucalipto"), (163, 104, "round"), (181, 112, "tipa"), (197, 116, "tall")):
        q.arbol(s, t, ty)
    _villa_norte(q)
    _mueblerias(q)


def _arcos(q: Cuadra) -> None:
    """952: casa blanca de ladrillo pintado con tres arcos oscuros, frontón al medio y jardín en alto."""
    w = 13.6
    k = q.lote("arcos", 94.4, 108.0, S + 6, 10, 3.7, "#f3f1ec")
    k.box(0, w, 0, 3.7, 0, 0.1, "#f6f4ef", "plain")
    for x, r in ((2.4, 1.35), (6.8, 1.6), (11.2, 1.35)):
        arch = [(x - r, 0.5), (x + r, 0.5)] + [(x + r * math.cos(math.pi * i / 10), 2.0 + r * 0.9 * math.sin(math.pi * i / 10)) for i in range(11)]
        k.prof(arch, 0.1, 0.14, "#2a2d31", "glass"); k.box(x - 0.04, x + 0.04, 0.5, 2.0 + r * 0.88, 0.14, 0.18, "#15161a"); k.box(x - r, x + r, 1.98, 2.06, 0.14, 0.18, "#15161a")
    k.prof([(3.6, 3.7), (10.0, 3.7), (6.8, 5.5)], -0.3, 0.12, "#f6f4ef", "plain")
    k.face([[3.3, 3.6, 0.35], [6.8, 5.6, 0.35], [6.8, 5.6, -8], [3.3, 3.6, -8]], "#8f8a84", "slats"); k.face([[6.8, 5.6, 0.35], [10.3, 3.6, 0.35], [10.3, 3.6, -8], [6.8, 5.6, -8]], "#8f8a84", "slats")
    for x0, x1 in ((0.1, 5.6), (8.0, 13.5)):
        k.box(x0, x1, 0, 0.45, 0.1, 5.2, "#7fa05a", "grass", True); k.box(x0, x1, 0, 0.75, 5.2, 5.45, "#f3f1ec", "plaster", True)
    k.ramp(5.6, 8.0, 5.4, 0.9, 0, 0.45, "#efece6"); k.box(5.6, 8.0, 0, 0.45, 0.1, 0.9, "#efece6", "concrete", True); k.rail(5.7, 7.9, 0.45, 0.95, WHITE, 0.0, 9, False)
    for x in (5.55, 8.05):
        for z in (1.4, 3.0, 4.6):
            k.cyl(x, 0.45, z, 0.03, 0.85, "#8f9498", "metal")
        k.box(x - 0.03, x + 0.03, 1.27, 1.33, 1.3, 5.2, "#8f9498", "metal")
    for x in (4.7, 9.0):
        k.cyl(x, 0.45, 1.0, 0.24, 0.42, "#c4402f"); k.ball(x, 1.05, 1.0, 0.3, "#64873f", "grass")
    pilar(k, 13.0, 5.75); q.arbol(105.5, S + 3.6, "bush"); q.arbol(97, S + 3.4, "palm")


def _villa_norte(q: Cuadra) -> None:
    """1068: galería de ladrillo con pilares, rejas de volutas, gradas largas y el pasaje al complejo."""
    w, h0, br, iron = 22.0, 0.45, "#d49d84", "#2a2b2e"
    bay = w / 6
    det = [P(0, w, 0, 5.2, br, "brick", 7), B(0, w, 5.0, 5.35, 0, 0.35, "#e4dccf", "concrete")]
    k = q.lote("villa_norte", 209, 231, S + 4.6, 11, 5.2, br, det, material="ladrillo")
    k.box(8.0, 13.5, 5.2, 6.1, -7, -4, "#f1efe9", "plaster")
    # de izquierda a derecha: Odalia, el pasaje, Kinleiner, uno sin nombre legible, la dietética y otro tapado por el árbol
    signs = (("#2f7f8c", "goy_odalia"), None, ("#df5f92", "goy_kinleiner"), ("#d9e3a0", None), ("#eef0e2", "goy_dietetica"), ("#d5d9d2", None))
    for i in range(7):
        x = i * bay
        k.box(max(0, x - 0.33), min(w, x + 0.33), 0, 5.0, 0, 0.55, br, "brick", True)
    for i, sg in enumerate(signs):
        a, b = i * bay + 0.36, (i + 1) * bay - 0.36
        m = (a + b) / 2
        k.box(a, b, 4.0, 4.9, 0.02, 0.06, "#e9e3d6", "plaster")
        for j in range(3):                              # volutas de hierro
            c = a + (b - a) * (j + 0.5) / 3
            for r in (0.36, 0.2):
                p = [(c + r * math.cos(math.tau * v / 10), 4.42 + r * math.sin(math.tau * v / 10)) for v in range(11)]
                for (x0, y0), (x1, y1) in zip(p, p[1:]):
                    bar(k, x0, y0, x1, y1, 0.3, 0.045, iron, "metal")
        k.box(a, b, 4.84, 4.9, 0.27, 0.33, iron, "metal"); k.box(a, b, 3.96, 4.02, 0.27, 0.33, iron, "metal")
        if sg is None:                                  # pasaje: paños blancos y reja oscura al fondo
            k.box(a, b, 2.9, 3.95, 0.05, 0.12, "#f1efe9", "plaster"); k.calco(m, 3.4, 0.14, "goy_villanorte", 2.4, luz=0.4)
            k.box(a, b, 0, 2.9, 0.03, 0.06, "#4a4d4a"); k.box(a + 0.5, b - 0.5, 0, 2.3, 0.06, 0.1, "#1f2123", "slats")
            continue
        k.box(a, b, 2.75, 3.95, 0.05, 0.22, sg[0])
        if sg[1]:
            k.calco(m, 3.35, 0.24, sg[1], b - a - 0.1, 1.15, 0.6)
        k.box(a, b, h0, 2.7, 0.02, 0.07, "#8f9da6", "glass")
        for x in (a, b - 0.95, b):
            k.box(x - 0.04, x + 0.04, h0, 2.7, 0.07, 0.13, iron)
    k.box(2 * bay + 0.36, 3 * bay - 0.36, h0, h0 + 0.35, 0.08, 0.1, "#df6a2c")
    for i in (4, 5):
        k.face([[i * bay + 0.36, 2.85, 0.2], [(i + 1) * bay - 0.36, 2.85, 0.2], [(i + 1) * bay - 0.36, 2.4, 1.2], [i * bay + 0.36, 2.4, 1.2]], "#3f8a94" if i == 4 else "#8f96a6")
    for a, b in ((0, bay - 0.1), (2 * bay + 0.1, w)):   # el pasaje de autos corta las gradas
        terraza(k, a, b, 2.9, h0, 3, "#c2b8aa")
    k.box(bay - 0.1, 2 * bay + 0.1, 0, 0.03, 0.1, 4.2, "#b9b2a6", "concrete")
    k.box(w - 0.25, w, 0, 1.35, 0.6, 4.3, WHITE, "plaster", True); maceta(k, w - 0.7, 2.4, "#e4e1da", 0.55, h0); maceta(k, 19.0, 0.9, "#e4e1da", 0.4, h0)
    q.arbol(214.5, S - 0.6, "round"); q.arbol(220.5, S - 0.6, "round")
    # 1094: kiosco, Borja, local celeste y La Calandria
    w = 13.6
    det = [P(0, 3.6, 2.75, 3.9, "#dfe6e8"), *cartel(3.7, 7.4, 2.75, 3.85, "#1a1b1e", "goy_borja", 3.7), B(7.5, 11.0, 2.75, 3.8, 0, 0.16, "#eef2f4"), P(7.6, 10.9, 3.35, 3.75, "#4a9ad0", "plain", 1, 0.18), C(12.3, 3.2, "goy_calandria", 1.7, 0.05), awning(0.2, 3.5, 2.7, "#2f7a46", out=1.0),
           B(0, w, 3.95, 4.15, 0, 0.5, "#e4e0d8", "concrete"), P(11.4, 13.3, 0.05, 2.6, "#4a4d4a")]
    det += glass(0.3, 3.4, 0.35, 2.4, 3) + glass(3.9, 7.2, 0.35, 2.65, 3) + glass(7.7, 10.9, 0.35, 2.65, 2) + [x for a in (1.2, 4.0, 6.8, 9.6) for x in glass(a, a + 1.9, 4.6, 5.9, 2)]
    k = q.lote("borja", 231.4, 245.0, S + 4.6, 10, 6.4, "#e9e4da", det)
    k.box(0, 11.2, 0, 0.3, 0, 2.6, "#c9c3b7", "concrete", True); k.stairs(0, 11.2, 3.3, 2.6, 0.3, 2, "#c9c3b7")
    for x in (2.2, 4.4):                                # tambores pintados
        k.cyl(x, 0, 3.8, 0.29, 0.88, "#c4322c"); k.cyl(x, 0.3, 3.8, 0.3, 0.28, "#27509a"); k.hit(x - 0.29, x + 0.29, 0, 0.9, 3.5, 4.1)
    k.box(9.4, 10.6, 0, 0.85, 3.4, 4.1, "#b9a08a", "piedra", True); k.box(9.6, 10.4, 0.15, 0.7, 4.1, 4.13, "#b83a30", "metal"); k.box(0.2, 0.9, 0.3, 1.5, 0.3, 0.9, "#eef0f0", "plain", True)
    murete(k, 13.4, 13.6, 1.3, 3.0, WHITE, "plaster", 2.8)


def _mueblerias(q: Cuadra) -> None:
    # 1112: mueblería con frontón curvo, lonas y la bajada del garaje
    w, c, og = 15.4, "#b9bdb2", "#d98a4a"
    det = [B(0, w, 5.0, 6.3, 0, 0.35, "#aeb5aa", "plaster"), B(0, 11.2, 2.75, 3.0, 0, 0.5, "#c9c6bc", "concrete"), P(0, 11.4, 3.0, 5.0, og)]
    for a, b, n in ((0.6, 5.3, "goy_muebles1"), (5.6, 7.5, "goy_muebles2"), (7.8, 10.9, "goy_muebles3"), (11.6, 14.8, "goy_muebles4")):
        det += [B(a, b, 3.1, 4.95, 0, 0.1, "#ecebe6"), C((a + b) / 2, 4.02, n, b - a, 0.12, 1.8)]
    det += glass(0.6, 5.3, 0.4, 2.7, 3) + [C(2.95, 2.45, "goy_estufas", 4.4, 0.14)] + glass(5.7, 7.4, 0.05, 2.7, 2) + glass(7.8, 10.9, 0.4, 2.7, 2) + [P(11.8, 14.6, 0, 2.5, "#1d1e21", "door", 2)]
    k = q.lote("muebleria", 246, 261.4, S + 1.4, 14, 5.6, c, det)
    k.prof([(3.6, 6.3), (11.0, 6.3), (10.6, 6.7), (9.6, 6.8)] + [(7.3 + 2.0 * math.cos(math.pi * i / 10), 6.8 + 1.0 * math.sin(math.pi * i / 10)) for i in range(11)] + [(5.0, 6.8), (4.0, 6.7)], -0.2, 0.3, "#aeb5aa", "plaster")
    for x in (0.3, 5.45, 7.65, 11.2):
        k.box(x - 0.2, x + 0.2, 0, 5.0, 0, 0.3, "#c2c5ba", "plaster")
    k.rail(11.3, 11.35, 0, 2.0, "#2a2b2e", 0.9, 1, False); f = k.side((0, -9), (0, 0)); f.calco(5.6, 4.3, 0.03, "goy_cec", 2.6, luz=0.4); f.box(1.0, 8.5, 0.4, 2.7, 0, 0.04, "#7f8f9a", "glass")
    # 1130: casa rosa con galería de arcos, verja baja y la parada
    pk, tj = "#ecc9b6", "#e8ac8c"
    k = q.eje(262, 276, S + 8)[2]
    q.lote("casa_rosa", 262, 270.2, S + 8, 9, 3.6, pk, glass(5.4, 7.0, 0.9, 2.5, 2, "#f0ede6") + [P(0.85, 1.85, 0.4, 2.5, "#6b4630", "door")] + glass(3.0, 4.2, 0.9, 2.3, 1, "#f0ede6"))
    hip(k, 5.4, 14.4, -9.4, 0.5, 3.55, 6.0, 4.0, tj); k.box(5.9, 10.6, 0, 0.4, 0, 2.2, "#c98b6d", "pavers", True); k.stairs(6.4, 7.95, 3.2, 2.2, 0.4, 3, "#c98b6d")
    k.box(5.9, 10.6, 3.1, 3.6, 1.9, 2.2, pk, "plaster"); k.face([[5.7, 3.55, 2.5], [10.8, 3.55, 2.5], [10.8, 4.3, 0], [5.7, 4.3, 0]], tj, "roof_tiles")
    for i in range(3):                                      # galería de dos arcos
        x = 6.05 + i * 2.2
        k.box(x - 0.17, x + 0.17, 0.4, 3.1, 1.9, 2.2, pk, "plaster", True)
        if i < 2:
            m, r = x + 1.1, 0.93
            k.prof([(x + 0.1, 3.12), (x + 0.1, 2.1)] + [(m - r * math.cos(math.pi * j / 8), 2.1 + 0.85 * math.sin(math.pi * j / 8)) for j in range(5)] + [(m, 3.12)], 1.95, 2.15, pk, "plaster")
            k.prof([(m, 3.12)] + [(m - r * math.cos(math.pi * j / 8), 2.1 + 0.85 * math.sin(math.pi * j / 8)) for j in range(4, 9)] + [(x + 2.1, 2.1), (x + 2.1, 3.12)], 1.95, 2.15, pk, "plaster")
    k.rail(8.45, 10.2, 0.4, 2.05, "#efe6da", 0.75, 0.3); k.prof([(10.7, 3.5), (14.1, 3.5), (12.4, 5.2)], -0.2, 0.55, pk, "plaster"); k.box(12.15, 12.65, 3.8, 4.4, 0.55, 0.58, "#6b5a50")
    # cochera pasante con frontón, a la izquierda, y su portón corredizo
    k.box(0.1, 0.35, 0, 3.2, -7, 3.0, pk, "plaster", True); k.box(5.3, 5.6, 0, 3.2, 2.6, 3.0, pk, "plaster", True); k.box(5.3, 5.55, 0, 3.2, -7, -0.05, pk, "plaster", True); k.box(0.1, 0.55, 0, 3.4, 2.6, 3.0, pk, "plaster", True)
    k.box(0.1, 5.6, 2.75, 3.3, 2.7, 3.0, pk, "plaster"); k.prof([(0.1, 3.3), (5.6, 3.3), (3.3, 4.9), (2.4, 4.9)], 2.7, 3.0, pk, "plaster"); k.box(2.2, 3.5, 4.85, 5.1, 2.6, 3.1, pk, "plaster"); k.box(2.4, 3.3, 3.6, 4.4, 3.0, 3.03, "#2b2623")
    k.face([[-0.1, 3.25, 2.9], [2.85, 4.85, 2.9], [2.85, 4.85, -7.2], [-0.1, 3.25, -7.2]], tj, "roof_tiles"); k.face([[2.85, 4.85, 2.9], [5.8, 3.25, 2.9], [5.8, 3.25, -7.2], [2.85, 4.85, -7.2]], tj, "roof_tiles")
    k.box(0.1, 5.6, 3.1, 3.18, -7, 2.7, "#6b4a38", "slats"); k.box(0.3, 5.6, 0, 0.03, -7, 7.2, "#d8b7a4", "pavers"); k.box(0.1, 5.8, 0, 0.03, 7.4, 10.3, "#cf9a84", "pavers"); k.box(0.1, 5.5, 0, 2.2, -7.2, -7.0, pk, "plaster", True)
    for x in (0.15, 5.75):
        k.box(x - 0.3, x + 0.3, 0, 2.0, 6.9, 7.4, pk, "plaster", True); k.box(x - 0.36, x + 0.36, 2.0, 2.1, 6.84, 7.46, "#d9a892", "concrete")
    c = "#a9adb0"; k.hit(0.45, 5.45, 0, 1.8, 7.1, 7.2)
    for y in (0.12, 1.0, 1.75):
        k.box(0.5, 5.4, y, y + 0.06, 7.12, 7.18, c, "metal")
    for x in (0.5, 2.1, 3.7, 5.34):
        k.box(x, x + 0.06, 0.12, 1.8, 7.12, 7.18, c, "metal")
    bars(k, 0.55, 5.35, 0.15, 1.78, 7.15, c, 0.14, 0.014); k.face([[0.6, 1.0, 7.16], [5.35, 1.72, 7.16], [5.35, 1.76, 7.16], [0.6, 1.04, 7.16]], c, "metal")
    # muro bajo con reja, puertita y pilares
    for a, b in ((8.0, 14),):
        murete(k, a, b, 0.6, 7.2, pk); k.rail(a, b, 0.6, 7.1, c, 0.7, 0.5, False); k.box(a, b, 0.95, 0.99, 7.08, 7.12, c, "metal")
    for x in (6.25, 8.0, 11.0):
        k.box(x - 0.17, x + 0.17, 0, 1.35, 6.93, 7.27, pk, "plaster", True)
    k.box(6.4, 7.9, 0, 0.04, 3.2, 7.2, "#d8b7a4", "pavers"); parada(k, 9.1, 8.7)
    q.arbol(267.8, S - 0.9, "street"); q.arbol(263.4, S + 4.6, "palm"); q.arbol(266, S + 4.0, "bush")
    # 1148: Don Natal, garaje de madera y la vieja casa baja
    k = q.lote("don_natal", 276.4, 285.2, S + 0.8, 9, 3.4, "#e0b9a8", [B(0.6, 7.6, 3.4, 4.35, 0, 0.2, "#232222"), C(4.1, 3.88, "goy_donnatal", 6.6, 0.22), P(4.4, 5.9, 0.3, 2.5, "#23292a", "plain", 1, 0.1), C(5.15, 1.45, "goy_pollo", 1.4, 0.13)] + glass(0.4, 2.6, 0.5, 2.4, 2, "#7a4a2c") + glass(2.9, 4.2, 0.05, 2.4, 2, "#17181b") + glass(6.1, 8.3, 0.5, 2.4, 2, "#7a4a2c"))
    k.face([[-0.1, 3.0, 0.05], [8.9, 3.0, 0.05], [8.9, 2.5, 2.3], [-0.1, 2.5, 2.3]], "#efe6d6"); k.box(-0.1, 8.9, 2.35, 2.52, 2.27, 2.32, "#efe6d6"); hip(k, 0.5, 8.5, -8.6, -1.5, 3.4, 5.2, 3.0, "#e8ac8c")
    for x in (0.1, 4.4, 8.7):
        k.box(x - 0.04, x + 0.04, 0, 2.5, 2.15, 2.23, "#2a2b2e", "metal", True)
    k = q.lote("garaje_negro", 285.4, 289.4, S + 0.8, 7, 2.9, "#7a4a2c", [P(0.2, 3.8, 0.02, 2.5, "#1d1e21", "slats", 3)])
    k.prof([(-0.3, 2.9), (4.3, 2.9), (2.0, 4.5)], -0.2, 0.06, "#a8623a", "slats"); k.box(0.9, 1.6, 2.9, 5.6, -3, -2.3, "#a8735a", "brick")
    k.face([[-0.5, 2.8, 0.4], [2.0, 4.6, 0.4], [2.0, 4.6, -7], [-0.5, 2.8, -7]], "#5a5450", "slats"); k.face([[2.0, 4.6, 0.4], [4.5, 2.8, 0.4], [4.5, 2.8, -7], [2.0, 4.6, -7]], "#5a5450", "slats")
    k = q.lote("casa_baja", 289.6, 297.8, S + 0.8, 8, 3.2, "#d5cdbf", [B(0, 8.2, 2.8, 3.2, 0, 0.14, "#7fae9f", "plaster"), P(0.8, 2.9, 0.6, 2.4, "#cfd8da"), P(1.0, 1.8, 0.8, 2.2, "#8fb0c4", "plain", 1, 0.06), P(5.4, 6.4, 0.05, 2.3, "#5f8a90", "door")] + glass(3.4, 5.0, 0.7, 2.4, 1, "#7fae9f") + glass(6.7, 7.9, 0.9, 2.3, 1, "#7fae9f"))
    # 1168: Farmacias Red
    w, bl = 11.0, "#1658a6"
    det = [B(0, w, 3.0, 4.3, 0, 0.25, bl), B(0, w, 4.3, 4.45, 0, 0.27, "#8fd12e"), C(1.75, 3.65, "goy_farmasalud", 2.9, 0.28), B(3.5, 6.4, 2.7, 5.4, 0, 0.5, bl), C(4.95, 4.05, "goy_farmared", 2.5, 0.53), C(8.7, 3.65, "goy_farmaesp", 4.0, 0.28)] + [P(a, a + 0.9, 4.9, 5.7, "#5f6a72", "glass") for a in (1.0, 7.2, 8.8)]
    k = q.lote("farmacia_red", 298, 309, S + 0.8, 12, 6.2, "#d9d5cc", det + glass(3.7, 6.2, 0.1, 2.6, 2) + glass(6.9, 10.2, 0.1, 2.8, 3) + [P(0.4, 3.1, 0, 2.7, "#6f7276"), P(8.2, 9.4, 0.3, 1.9, "#e2702a", "plain", 1, 0.06)])
    poste(k, 9.6, 3.6)
    q.lote("gris", 309.2, 315.6, S + 2.6, 17, 5.0, "#a9abae", [B(0, 6.4, 4.8, 5.0, 0, 0.1, "#8f9195")] + cortina(1.2, 4.8, 0.05, 2.8, "#8f9296"))


# ---------------------------------------------------------------- después del pasaje Córdoba, hasta YPF

def _humo(q: Cuadra) -> None:
    det = [P(0, 14.2, 3.2, 5.6, "#a9a294", "concrete", 4), B(0, 14.2, 3.0, 3.25, 0, 0.9, "#f0eee8", "plaster"), *cartel(7.4, 12.8, 2.35, 3.2, "#f4f2ed", "goy_artesano", 3.0, 0.12)]
    det += [P(a, a + 1.7, 3.9, 5.0, c, "slats", 1) for a, c in ((1.6, "#e0c9a8"), (5.4, "#b9633c"), (10.6, "#c4673c"))] + glass(0.4, 3.2, 0.1, 2.5, 2) + glass(3.7, 6.6, 0.1, 2.5, 2) + [P(7.6, 12.6, 0, 2.35, "#2f2823")]
    k = q.lote("artesano", 241.2, 255.4, N, 10, 5.8, "#efece5", det)
    bars(k, 0.4, 6.6, 0.1, 2.6, 0.14, WHITE, 0.17); k.box(5.0, 8.6, 5.8, 7.0, -8, -5, "#c4623e", "brick")
    k.box(5.0, 5.7, 0.12, 1.2, 0.9, 0.95, "#8a5b3c"); k.calco(5.35, 0.68, 0.97, "goy_pizarra", 0.66)
    rnd = random.Random(8)
    for i in range(16):                                  # muebles de pino y canastos a la vista
        x, y = 8.0 + (i % 8) * 0.56, 0.12 + (i // 8) * 0.85
        k.box(x, x + 0.45, y, y + 0.5 + 0.3 * rnd.random(), 0.08, 0.45, ("#d9a562", "#c98f4c", "#e2b87a")[i % 3], "slats")
    for x in (10.8, 11.5, 12.2):
        k.cyl(x, 0.12, 0.8, 0.22, 0.3, "#b9775c"); k.ball(x, 0.6, 0.8, 0.26, "#c98f8a", "grass")
    # Humo y MacFrutas
    w = 13.0
    det = [B(0, w, 4.2, 5.6, 0, 0.45, "#18191b"), C(w / 2, 4.9, "goy_humo", 12.6, 0.48), B(0, w, 3.7, 4.2, 0, 0.6, "#f4f2ed", "plaster")] + [B(0.2 + i * 0.5, 0.42 + i * 0.5, 3.5, 3.72, 0, 0.5, "#e9e6df") for i in range(26)]
    det += [P(0.6, 4.0, 0.2, 2.9, "#2b2623"), B(0.4, 4.2, 3.0, 3.3, 0, 0.15, "#c4322c"), C(2.3, 2.3, "goy_frutas", 3.2, 0.1), B(5.0, 8.2, 3.0, 3.3, 0, 0.15, "#c4322c"), B(8.9, 12.6, 2.6, 2.75, 0, 0.12, "#c4322c")] + glass(5.2, 8.0, 0.35, 2.9, 3) + glass(9.1, 12.4, 0.8, 2.5, 3)
    k = q.lote("humo", 255.8, 268.8, N - 1.6, 11, 4.4, "#f2efe9", det)
    k.box(0.4, 4.4, 0, 0.04, 0, 1.7, "#e4e1da", "concrete"); murete(k, 4.6, 5.0, 0.35, 1.5, "#6b5a50"); k.ramp(5.2, 8.2, 1.7, 0.4, 0, 0.3, "#a8735a"); k.box(5.2, 8.2, 0, 0.3, 0, 0.4, "#a8735a", "pavers", True); murete(k, 8.6, 12.8, 0.35, 1.5, "#6b5a50")
    for i, (x, h) in enumerate(((0.9, 1.5), (1.7, 1.9), (2.6, 1.6), (3.4, 1.8))):
        k.box(x - 0.35, x + 0.35, 0.05, h, 0.3 + 0.1 * i, 0.36 + 0.1 * i, "#3a3d42", "metal")
    k = q.eje(268.9, 281, N - 1.0)[2]
    k.box(0, 12.1, 0, 2.6, -0.25, 0, "#f4f2ee", "plaster", True); k.box(0, 6, 2.6, 2.8, -0.3, 0.05, "#c4322c")
    # parada bajo el árbol grande, al borde del césped de YPF
    k = q.eje(281, 292, N + 0.8)[2]
    parada(k, 1.0, 0.0); k.box(-0.6, 0.3, 0.1, 1.9, -0.2, 0.5, "#8f9498", "metal", True); poste(k, 7.4, 1.6)
    q.arbol(284.8, -11.6, "tipa")


def _full(q: Cuadra) -> None:
    """Terraza, baranda y rampa del FULL: x = a lo largo del frente (0 = punta de la avenida), z = hacia los surtidores."""
    k = Obra((477, 1121), (21, -26.5), q.bag)
    g, H = "#7a7f86", 0.36
    k.box(-6.4, 0, 0, H, -9, 0, "#b9b6ae", "pavers", True)
    f = k.side((0, -9), (0, 0))                          # costado que mira a la avenida, con el otro cartel
    f.box(0, 9, 3.0, 4.4, 0, 0.35, "#c9cbce"); f.calco(4.5, 3.7, 0.37, "goy_ypfful", 8.8, 1.3, 0.3); f.calco(5.6, 3.72, 0.4, "goy_full", 2.3, luz=0.3)
    f.box(0.8, 8.4, 0.5, 2.95, 0, 0.05, "#7f8f9a", "glass")
    for x in (0.8, 3.3, 5.8, 8.4):
        f.box(x - 0.08, x + 0.08, 0.36, 2.95, 0, 0.12, "#565a61")
    for x in (-6.0, -3.0, -0.3):                         # pérgola gris
        for z in (-8.7, -0.4):
            k.box(x - 0.07, x + 0.07, H, 2.9, z - 0.07, z + 0.07, "#565a61", "metal", True)
    k.box(-6.3, 0.1, 2.9, 3.1, -9, -0.1, "#6b7078", "metal")
    k.rail(-6.3, -2.2, H, -0.1, g, 0.95, 1.3); k.rail(-6.3, -0.1, H, -8.95, g, 0.95, 1.3)
    r = k.side((-6.35, -9), (-6.35, 0)); r.rail(0, 7.2, H, 0, g, 0.95, 1.2)
    for i, x in enumerate((-5.0, -2.2)):
        for z in (-6.8, -4.2):
            k.box(x - 0.6, x + 0.6, H + 0.72, H + 0.77, z - 0.35, z + 0.35, "#c98f4c", "slats"); k.box(x - 0.05, x + 0.05, H, H + 0.72, z - 0.05, z + 0.05, DARK, "metal"); k.hit(x - 0.6, x + 0.6, H, H + 0.8, z - 0.75, z + 0.75)
            for s in (-0.6, 0.6):
                k.box(x - 0.5, x + 0.5, H + 0.42, H + 0.46, z + s - 0.16, z + s + 0.16, "#c98f4c", "slats")
    # rampa desde la vereda, junto al estacionamiento; se dibuja en ejes girados para que suba a lo largo
    m = k.side((-12.6, -1.6), (-12.6, 0.0))
    m.ramp(0, 1.6, 0.0, -6.25, 0, H, "#c2bfb7"); m.box(0, 1.6, 0, 0.02, 0, 0.6, "#c2bfb7", "concrete")
    for z in (-1.62, 0.02):
        for i in range(6):
            x = -12.4 + i * 1.2
            k.cyl(x, H * i / 5.4, z, 0.03, 0.95, g, "metal")
        for h in (0.95, 0.5):
            bar(k, -12.4, h, -6.4, h + H, z, 0.06, g, "metal")
        k.hit(-12.4, -6.4, 0, 1.2, z - 0.04, z + 0.04)
    k.box(-6.2, -0.4, 0, 0.55, 0.05, 0.4, "#8f9296", "concrete", True)
    for x in (-5.6, -3.4, -1.2):
        k.ball(x, 0.75, 0.22, 0.34, "#c99a2c" if x == -3.4 else "#64873f", "grass")
    for i in range(4):                                   # antena de caños del fondo
        k.cyl(-8.6 + (i % 2) * 0.35, 0, -12.5 + (i // 2) * 0.35, 0.05, 7.0 + i * 0.5, "#4a4d51", "metal")
    k.box(-8.8, -8.1, 3.4, 3.5, -12.7, -12.0, "#4a4d51", "metal")


# ---------------------------------------------------------------- LTO by littio (1186), donde estaba Menzi Almada

def _prenda(o, x, z, y, c, h, ancho, along):
    """Prenda colgada: percha fina y paño con hombros; 'along' = eje de la barra."""
    a, b = (0.022, ancho / 2) if along == "x" else (ancho / 2, 0.022)
    o.box(x - a, x + a, y - h, y - 0.05, z - b, z + b, c); o.box(x - a * (0.4 if along == "z" else 1), x + a * (0.4 if along == "z" else 1), y - 0.05, y, z - b * (0.4 if along == "x" else 1), z + b * (0.4 if along == "x" else 1), c)


def _lto(q: Cuadra) -> None:
    A, D = (466.17, 1180.52), (-0.6410, -0.7676)
    o = Obra(A, D, q.bag)
    W, Z, H, CE = 10.7, -15.0, 6.3, 3.7
    ink, frame = "#1b1c1f", "#0f1012"
    neutral = ("#e9e6de", "#1f2023", "#c9bda6", "#f4f3ef", "#8f8a80", "#3a3b3f", "#d9cfbd", "#5f5a52", "#b9a98f")
    denim = ("#3f5878", "#5f7fa6", "#2b3a52", "#86a3c4", "#33475f")
    # cáscara: chapa negra acanalada afuera, revoque adentro
    out, inn = (ink, "corrugated"), ("#d9d2c4", "plaster")
    f = _wall(o, (0, 0), (W, 0), 0, H, [(0.5, 3.6, 0.3, 2.75), (4.1, 6.6, 0, 2.75), (7.1, 10.2, 0.3, 2.75)], out, inn)
    _wall(o, (W, 0), (W, Z), 0, H, [], ("#8f9195", "plaster"), inn); _wall(o, (W, Z), (0, Z), 0, H, [], ("#a9abae", "plaster"), inn); _wall(o, (0, Z), (0, 0), 0, H, [], ("#8f9195", "plaster"), inn)
    o.slab([(0, 0), (0, Z), (W, Z), (W, 0)][::-1], H - 0.25, H - 0.15, "#8f8c85", tex="roof_flat")
    o.box(0.3, W - 0.3, CE, CE + 0.12, Z + 0.3, -0.3, "#a39d94", "concrete"); o.box(0.3, W - 0.3, 0, 0.04, Z + 0.3, 0.02, "#d9cdb8", "plain")
    # letras, banda translúcida encendida y número
    for i in range(9):
        f.box(0.7 + i * 1.08, 1.35 + i * 1.08, 5.1, 5.32, 0.02, 0.05, "#ffcf8a", "luz")
    f.box(0.3, W - 0.3, 5.0, 5.05, 0, 0.08, frame); f.box(0.3, W - 0.3, 5.37, 5.42, 0, 0.08, frame); f.calco(W / 2, 4.6, 0.12, "goy_lto", 2.6, 3.15, 1.0)
    f.box(3.9, 6.8, 2.75, 3.0, -0.3, 0.14, frame); f.calco(W / 2, 2.88, 0.16, "goy_1186", 0.62, luz=0.8)
    for x in (0.5, 3.6, 7.1, 10.2):
        f.box(x - 0.06, x + 0.06, 0.25, 2.8, -0.3, 0.06, frame)
    for a, b in ((0.5, 3.6), (7.1, 10.2)):
        f.box(a, b, 0.2, 0.32, -0.32, 0.08, frame); f.box(a, b, 2.72, 2.8, -0.3, 0.06, frame); f.hit(a, b, 0.3, 2.75, -0.18, -0.12)
        o.box(a, b, 0.04, 0.3, -1.3, -0.3, "#cfc6b6", "plain", True)
    for x, s in ((4.1, 1), (6.6, -1)):                   # puertas dobles de vidrio, abiertas hacia adentro
        f.box(x - 0.08, x + 0.08, 0, 2.75, -0.3, 0.12, frame)
        for z0, z1, y0, y1 in ((-1.5, -1.42, 0.05, 2.6), (-0.4, -0.32, 0.05, 2.6), (-1.5, -0.32, 0.05, 0.13), (-1.5, -0.32, 2.52, 2.6)):
            o.box(x + s * 0.09 - 0.025, x + s * 0.09 + 0.025, y0, y1, z0, z1, "#c9ccd0", "metal")
        o.box(x + s * 0.16 - 0.015, x + s * 0.16 + 0.015, 0.8, 1.9, -1.32, -1.28, "#e9ebec", "metal")
    # maniquíes de las vidrieras
    for x, top, bot, low in ((1.3, "#1f2023", "#86a3c4", 0.35), (2.7, "#e9e6de", "#c9bda6", 0.35), (8.0, "#f4f3ef", "#5f5a52", 0.75), (9.3, "#33475f", "#33475f", 0.35)):
        for d in (-0.09, 0.09):
            o.box(x + d - 0.07, x + d + 0.07, low, 1.22, -0.88, -0.72, bot)
        o.box(x - 0.2, x + 0.2, 1.2, 1.78, -0.92, -0.68, top); o.cyl(x, 1.78, -0.8, 0.045, 0.1, "#e6ddd0"); o.ball(x, 1.97, -0.8, 0.105, "#e6ddd0")
        for d in (-0.25, 0.25):
            o.box(x + d - 0.05, x + d + 0.05, 1.15, 1.75, -0.86, -0.74, top)
    # pared izquierda: paneles de metal satinado con luz cálida entre medio; pared derecha: revoque rugoso cálido
    lf, rg = o.side((0.31, -0.4), (0.31, Z + 0.3)), o.side((W - 0.31, Z + 0.3), (W - 0.31, -0.4))
    ln = -Z - 0.7
    rnd = random.Random(1186)
    for i in range(9):
        a = 1.4 + i * 1.42
        lf.box(a, a + 1.34, 0.05, 3.5, 0, 0.05, ("#c9c5ba", "#b8b4a9")[i % 2], "plain"); lf.box(a + 1.34, a + 1.42, 0.3, 3.5, 0, 0.03, "#ffd9a0", "luz")
    rg.box(0.2, ln - 1.3, 0.05, 3.5, 0, 0.05, "#dccab0", "plaster")
    for i in range(8):
        rg.box(0.6 + i * 1.5, 0.66 + i * 1.5, 0.3, 3.5, 0.05, 0.08, "#ffd9a0", "luz")
    for k, a0, a1 in ((lf, 1.5, ln - 0.5), (rg, 0.4, ln - 1.5)):       # dos barras corridas por lado
        for y in (2.45, 1.25):
            k.box(a0, a1, y, y + 0.035, 0.34, 0.375, "#d5d8da", "metal")
            n = int((a1 - a0) / 0.13)
            for i in range(n):
                if i % 24 in (22, 23):
                    continue
                jean = y < 2 and (i // 24) % 2 == 0
                c = rnd.choice(denim if jean else neutral) if rnd.random() > 0.06 else "#b3262c"
                hgt = (0.95 if jean else 0.72) if y < 2 else rnd.choice((0.62, 0.68, 0.82))
                _prenda(k, a0 + 0.08 + i * 0.13, 0.36, y, c, hgt, 0.4, "x")
        for i in range(int((a1 - a0) / 1.5) + 1):
            k.box(a0 + i * 1.5 - 0.015, a0 + i * 1.5 + 0.015, 1.25, 1.28, 0.05, 0.36, "#d5d8da", "metal"); k.box(a0 + i * 1.5 - 0.015, a0 + i * 1.5 + 0.015, 2.45, 2.48, 0.05, 0.36, "#d5d8da", "metal")
        k.hit(a0, a1, 0, 2.5, 0, 0.6)
    for i, x in enumerate((2.2, 4.9, 7.8, 10.6)):        # looks colgados arriba, remera y carteras
        for k in (lf, rg):
            k.box(x - 0.24, x + 0.24, 2.72, 3.35, 0.08, 0.13, neutral[(i * 3 + (k is rg)) % 9])
    lf.calco(4.9, 3.05, 0.15, "goy_remera", 0.62); rg.calco(7.8, 3.05, 0.15, "goy_remera", 0.62)
    for x in (3.5, 6.4, 9.2):
        lf.box(x - 0.17, x + 0.17, 2.7, 2.92, 0.08, 0.2, "#17181b"); lf.box(x - 0.1, x - 0.08, 2.9, 3.2, 0.13, 0.15, "#17181b"); lf.box(x + 0.08, x + 0.1, 2.9, 3.2, 0.13, 0.15, "#17181b")
    # percheros centrales de caño, con pasillo libre al medio
    for x in (3.1, 7.6):
        for z in (-3.2, -6.4, -9.6):
            for a in (-0.22, 0.22):
                for b in (-1.0, 1.0):
                    o.box(x + a - 0.018, x + a + 0.018, 0.04, 1.4, z + b - 0.018, z + b + 0.018, "#a9aeb3", "metal")
            for b in (-1.0, 1.0):
                o.box(x - 0.22, x + 0.22, 1.37, 1.4, z + b - 0.018, z + b + 0.018, "#a9aeb3", "metal")
            o.box(x - 0.018, x + 0.018, 1.36, 1.4, z - 1.0, z + 1.0, "#a9aeb3", "metal"); o.box(x - 0.22, x + 0.22, 0.12, 0.15, z - 1.0, z + 1.0, "#a9aeb3", "metal")
            pal = denim if z == -6.4 else neutral
            for i in range(14):
                _prenda(o, x, z - 0.9 + i * 0.135, 1.36, pal[(i * 5 + int(x)) % len(pal)], 0.5 if pal is denim else 0.7, 0.42, "z")
            o.hit(x - 0.3, x + 0.3, 0, 1.4, z - 1.02, z + 1.02)
    # fondo: mostrador con el nombre, espejo y grilla de luces
    o.box(3.6, 7.2, 0.04, 1.05, -13.2, -12.6, "#c9c3b6", "metal", True); o.box(3.5, 7.3, 1.05, 1.1, -13.25, -12.52, "#e9e3d6"); o.calco(5.4, 0.6, -12.58, "goy_lto_ch", 1.0, luz=0.9)
    b = o.side((0.3, Z + 0.31), (W - 0.3, Z + 0.31)); b.box(0.9, 9.2, 0.05, 3.5, 0, 0.04, "#d6c0a2", "plaster"); b.box(4.1, 6.0, 1.5, 2.9, 0.04, 0.08, ink); b.calco(5.05, 2.2, 0.1, "goy_lto_ch", 1.6, luz=1.0)
    b.box(8.0, 9.0, 0.2, 2.3, 0.04, 0.1, "#dfe8ee", "metal"); b.box(7.94, 9.06, 0.14, 0.2, 0.04, 0.12, ink); b.box(7.94, 9.06, 2.3, 2.36, 0.04, 0.12, ink)
    for i in range(4):
        for j in range(3):
            o.box(2.5 + i * 1.5, 3.4 + i * 1.5, CE - 0.04, CE, -13.6 + j * 1.3, -12.9 + j * 1.3, "#fff1d6", "luz")
    for x in (2.2, 8.5):                                 # rieles con spots
        o.box(x - 0.02, x + 0.02, CE - 0.1, CE - 0.06, -9.6, -1.2, "#e9e7e1", "metal")
        for i in range(6):
            o.cyl(x, CE - 0.3, -1.8 - i * 1.45, 0.055, 0.2, "#f1efe9"); o.box(x - 0.04, x + 0.04, CE - 0.31, CE - 0.3, -1.84 - i * 1.45, -1.76 - i * 1.45, "#fff1d6", "luz")
    for z in (-3.6, -8.0, -12.2):
        o.luz(W / 2, 3.1, z, 6.5, "#ffe2b8", 1.0, 0.0, 3.6)
    o.luz(W / 2, 3.4, 1.4, 7, "#fff0dc", 0.7, 0.0, 6.0)


# ---------------------------------------------------------------- calle, canteros, veredas y arbolado

def _cantero(q: Cuadra) -> list:
    """Cantero central de tierra con cordón amarillo; se corta en Ricardo Rojas-Carriego, Hugo Wast y el pasaje Córdoba."""
    out, rnd = [], random.Random(54)
    # centro real del cantero, medido entre las dos calzadas de OSM
    eje = ((-48, 6.64), (-16, 6.24), (14, 6.09), (44, 6.3), (104, 6.48), (134, 6.58), (164, 6.43), (194, 6.05), (224, 5.68), (244, 5.45), (252, 5.36), (272, 5.13))
    med = lambda s: next(a[1] + (b[1] - a[1]) * (s - a[0]) / (b[0] - a[0]) for a, b in zip(eje, eje[1:]) if s <= b[0])
    for a, b in ((-48, -4.5), (11.5, 143.5), (157, 228), (241, 300)):
        out.append({"k": "dirt", "borde": YEL, "p": [G(a, 4.2), G(b, 4.2), G(b, 8.6), G(a, 8.6)]})
        s, i = a + 3.5, 0
        while s < min(b, 260) - 2:
            if i % 4 != 2:
                q.arbol(s, med(s), "street")
            else:                                       # columna alta con dos brazos
                k = Obra(G(s, med(s)), (-U[1], U[0]), q.bag)
                k.cyl(0, 0, 0, 0.09, 8.6, "#a9aeb3", "metal"); k.hit(-0.09, 0.09, 0, 3, -0.09, 0.09); k.box(-1.7, 1.7, 8.5, 8.58, -0.04, 0.04, "#a9aeb3", "metal")
                for x in (-1.7, 1.7):
                    k.box(x - 0.35, x + 0.35, 8.42, 8.54, -0.12, 0.12, "#8f9498", "metal"); k.box(x - 0.28, x + 0.28, 8.39, 8.42, -0.09, 0.09, "#fff3d8", "luz")
                k.luz(0, 6.5, 0, 19, "#ffe2b0", 1.7, 0.7)
            s += 7.6 + 2.4 * rnd.random(); i += 1
    return out


def _cordon_lto(q: Cuadra) -> None:
    """Esquina de LTO y Pintecord sin cantero: cordón amarillo y bajada rayada."""
    v = [(469.3, 1158.0), (475.6, 1164.3), (482.9, 1177.6), (483.3, 1181.6), (485.0, 1187.3)]
    for i, (a, b) in enumerate(zip(v, v[1:])):
        k, n = q.o.side(b, a), math.dist(a, b)
        k.box(0, n, 0.03, 0.15, -0.2, 0.03, YEL, "concrete")
        if i == 0:
            for j in range(int(n / 0.75) - 1):
                x = 0.3 + j * 0.75
                k.slab([(x, -0.25), (x + 0.32, -0.25), (x + 1.22, -1.9), (x + 0.9, -1.9)], 0.11, 0.137, YEL)


def _tendido(q: Cuadra) -> None:
    """Postes de madera y cables a lo largo de las dos veredas."""
    for t, ss in ((17.3, (-46, -14, 26, 52, 80, 110, 141, 168, 200, 232, 259)), (-4.6, (-44, -12, 27, 60, 92, 122, 155, 186, 212, 245, 272))):
        for i, s in enumerate(ss):
            t1 = t if t < 0 or s < 235 else t - (s - 235) * 0.05
            k = Obra(G(s, t1), U, q.bag); poste(k, 0, 0)
            if i + 1 < len(ss):
                n = ss[i + 1] - s
                for z in (-0.8, 0.0, 0.8):
                    k.box(0, n, 7.6, 7.625, z - 0.012, z + 0.012, "#26272a")


def avenida() -> dict:
    q = Cuadra()
    green = lambda s0, s1, t0, t1, **e: dict({"k": "green", "tras_vereda": True, "borde": None, "p": quad(s0, s1, t0, t1)}, **e)
    pave = lambda s0, s1, t0, t1, k="concrete": {"k": k, "tras_vereda": True, "borde": None, "p": quad(s0, s1, t0, t1)}
    suelo = _cantero(q)
    # franjas de pasto contra el cordón (fotos 14, 16, 24 y 29)
    for s0, s1, t0, t1 in ((38, 52, 15.4, 16.35), (66, 84, 15.4, 16.35), (97, 107, 15.4, 16.35), (160, 207, 15.4, 16.35), (42, 60, -3.65, -2.7), (157, 168, -3.65, -2.7)):
        suelo.append({"k": "green", "borde": None, "p": quad(s0, s1, t0, t1)})
        suelo.append({"k": "lajas", "borde": None, "p": quad(s0, s1, *((t1, S) if t0 > 0 else (N, t0)))})      # lo que queda de vereda
    suelo += [green(-31.5, -22, S - 0.2, S + 14), green(-17, -4, S + 0.2, S + 4.9), green(41.8, 62.4, N - 0.2, -21), green(62.6, 84, N - 4.4, N - 0.1), green(25, 29, N, -20), green(37.2, 48, S, 34), green(94.4, 108, S, S + 6),
              green(156.8, 208.6, S + 0.2, 121), green(205, 208.8, 18, 25), green(262, 270.3, S + 0.8, S + 8), green(154.3, 155.6, N, -20), green(281.2, 290.5, N - 0.4, -18), pave(29, 41.6, -5, N, "ladrillo"), pave(155.6, 166.2, N, N - 9, "gravel"), pave(176.4, 188.4, -4.5, N - 12.6, "lajas"), pave(255.6, 269, N - 1.8, -5, "gravel")]
    suelo += [pave(-54, 0, -4.5, -11.6), pave(6, 229, -4.5, -10.2), pave(240, 292, -4.5, -9.4), pave(191, 206, -9, -11), pave(210.8, 214.5, -9, -11),
              pave(-52, -1, 16, S + 0.4), pave(11, 146, 16, S + 0.4), pave(47.8, 54.2, S, S + 8), pave(54, 65, S, S + 3.2), pave(108.4, 136, S, S + 4.4), pave(156.6, 262, 16, S + 0.6), pave(208.8, 246, S, S + 4.8), pave(245.8, 262, S, S + 1.6), pave(262, 322, 10, S + 0.9), pave(309, 322, S, 30.5)]
    _impar(q); _par(q); _humo(q); _full(q); _lto(q); _tendido(q); _cordon_lto(q)
    zona = [G(*p) for p in ((-54, 34), (-54, -20), (-10, -20), (6, -20), (172, -20), (172, -27), (210, -27), (210, -20), (228, -20), (241, -20), (281, -20), (281, -18.2), (291.6, -18.2), (293.6, -8), (296, 2), (318, 5), (318, 32), (309, 36), (246, 37), (209, 37), (209, 122), (156.5, 122), (156.5, 36))]
    return {"aclarar": 0.62, "vereda_min": 3.0, "zona": [list(p) for p in zona], "veredas_auto": [], "suelo": suelo, "frentes": q.fr, "piezas": q.o.out(), "arboles": [(round(x, 2), round(z, 2), t) for x, z, t in q.trees], "arboles_fijos": True,
            "estacionados": [[list(G(-46, 18.6)), list(G(-36, 18.6)), 2, 45], [list(G(186.3, -9.3)), list(G(186.3, -9.3)), 1, -30]]}


TODAS = {"goycochea": avenida}
