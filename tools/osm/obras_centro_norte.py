"""Vereda norte del centro, La Veleta por dentro, Cordiez y la cuadra de Rivadavia (ver obras_centro.py). x corre de Balbín hacia Yrigoyen."""
from __future__ import annotations

import math
import random

from obras import DARK, STEEL, WHITE, Obra
from obras_centro import (BRICK, CREAM, G, N, PIEDRA, TILE, U, YAW, Centro, alto, cajones, casa, cerco, costado, fascia, mesa, pizarra, sombrilla, vid)
from obras_goycochea import maceta, murete, parada, poste, seto, terraza
from obras_hoppiness import _wall
from obras_yrigoyen import B, C, P, awning, bar, bars, glass, hip

NEGRO, YEL = "#1d1e21", "#edcf66"
# pisos distintos del pasto y la vereda común: s0, s1, t0, t1, capa
SUELO = [(405.5, 453.5, -43, N + 0.2, "concrete"), (437.7, 442.2, N - 1, -5, "concrete"), (369.9, 393.2, -52, N + 0.2, "concrete"), (357.6, 370.0, -28, N, "concrete"), (405.5, 407.2, -101, -43, "concrete"), (453, 455, -101, N, "concrete"),
         (229, 244.5, -16, N, "lajas"), (259.5, 264, -30, N, "gravel"), (121, 125, -22, N, "concrete"), (604.6, 616, N - 2, N, "concrete"), (656, 669, -13, N, "concrete"), (17, 31, N - 1, N, "concrete"),
         (725.5, 757, -13, -9.9, "ladrillo"), (731, 734, -20, N, "gravel"), (709, 711, -22, N, "lajas"), (672, 675, -13.5, N, "concrete"), (477, 493.3, -13.5, N, "concrete")]
AUTOS = [[list(G(408, t)), list(G(434, t)), 9, YAW + 90] for t in (-15.5, -24.5)] + [[list(G(408, -33)), list(G(434, -33)), 7, YAW - 90]] + [[list(G(372, t)), list(G(390, t)), 6, YAW + 90] for t in (-16, -33, -48)]


def _balbin(q: Centro) -> None:
    # edificio público blanco, retirado detrás del jardín de la esquina
    k = q.lote("publico", -27.5, -8, N - 7, 9, 5.2, "#f3f2ee", [B(0, 19.5, 4.8, 5.2, 0, 0.25, "#d9d8d3")] + glass(1, 5, 1.2, 2.8, 3, WHITE) + glass(14.8, 18.6, 1.2, 2.8, 3, WHITE) + [P(9.2, 10.8, 0.4, 2.7, "#3a3c40", "door", 2), awning(8.6, 11.4, 3.2, "#b8453a", out=1.0)])
    k.cyl(10, 3.9, 0.02, 0.5, 0.05, "#3a3c40"); terraza(k, 8.4, 11.6, 1.2, 0.4, 3, "#d5cfc3"); k.box(9, 11, 0, 0.05, 2.2, 7, "#d5cfc3", "concrete")
    k.cyl(13.2, 0, 1.5, 0.05, 8.0, "#e9e7e1", "metal"); k.box(13.25, 14.7, 6.9, 7.8, 1.49, 1.51, "#f4f5f6"); k.box(13.25, 14.7, 7.5, 7.8, 1.48, 1.52, "#7fb4e0"); k.box(13.25, 14.7, 6.9, 7.2, 1.48, 1.52, "#7fb4e0")
    for a, b in ((0, 8.4), (11.6, 19.5)):
        cerco(k, a, b, 7.0, 0.5, PIEDRA, "concrete", 1.5, "#3f6a4a")
    for s, t in ((-22, -13.5), (-11, -13.5)):
        q.arbol(s, t, "sauce")
    q.arbol(-25, -25.5, "street")


def _c0(q: Centro) -> None:
    og = "#d9552e"
    k = q.lote("vialibre", 7.5, 19, N, 10, 5.4, og, fascia(11.5, "#f0a81e", 3.2, 5.5, "cen_vialibre", 7.6, 0.3) + [B(a, a + 0.6, 0, 3.2, 0, 0.18, "#e2662f") for a in (0, 5.4, 10.9)] + vid(11.5, "VPV", 2.9, 0.4))
    terraza(k, 0, 11.5, 0.6, 0.3, 2, "#a5563c"); f = costado(k, (0, -10), (0, 0), "#f0a81e", "cen_vialibre", 6.0, (3.3, 5.4), ((5.2, 9.2),)); f.box(0.5, 3.2, 0, 2.6, 0, 0.05, "#b9bcc0", "shutter")
    k = q.lote("uniformes", 19, 25, N, 9, 3.0, "#8a5a48", fascia(6, "#5a4640", 2.5, 3.0, "cen_uniformes", 3.4) + vid(6, "VP", 2.4), material="ladrillo")
    k.box(0, 6, 3.0, 5.8, -9, 0.3, "#f3f1ec", "plaster"); k.box(-0.2, 6.2, 5.8, 5.95, -9.2, 0.6, "#c9876a", "roof_tiles")
    for a in (1.0, 3.8):
        k.box(a, a + 1.3, 3.9, 5.1, 0.3, 0.34, "#8f9ba3", "shutter")
    k = q.lote("ladrillo", 25, 31, N, 9, 3.4, "#b5674c", vid(6, "PVD", 2.5), material="ladrillo")
    k.box(0, 6, 3.4, 4.3, -0.2, 0.05, "#f1efea", "plaster"); k.box(1.0, 5.6, 3.4, 5.9, -8.5, -3.5, "#f3f1ec", "plaster"); k.box(2, 3.4, 4.1, 5.2, -3.5, -3.45, "#7f8f9a", "glass")
    # centro infantil: casa roja con frontis de maderas a la vista
    k = q.lote("infantil", 34, 48, N - 9, 9, 3.2, "#c4473c", glass(1.2, 3.4, 0.9, 2.3, 2, WHITE) + [P(6.3, 7.5, 0.05, 2.3, "#f1efe9", "door")] + glass(9.6, 12.4, 0.9, 2.3, 2, WHITE))
    k.prof([(-0.4, 3.15), (14.4, 3.15), (7, 6.4)], -9.3, -0.05, "#d9d8d2", "plaster")
    for a, b, c, d in ((-0.4, 3.2, 7, 6.45), (14.4, 3.2, 7, 6.45), (7, 3.2, 7, 6.2), (3.6, 3.2, 5.4, 5.6), (10.4, 3.2, 8.6, 5.6)):
        bar(k, a, b, c, d, 0.02, 0.16, "#4a4d52", "slats")
    k.face([[-0.6, 3.1, 0.5], [7, 6.55, 0.5], [7, 6.55, -9.6], [-0.6, 3.1, -9.6]], "#9a9d9f", "slats"); k.face([[7, 6.55, 0.5], [14.6, 3.1, 0.5], [14.6, 3.1, -9.6], [7, 6.55, -9.6]], "#9a9d9f", "slats")
    f = q.eje(31.2, 52, N)[2]
    f.box(0.2, 4.2, 0, 3.0, -3.4, -3.0, "#d9552e", "plaster", True); f.calco(2.2, 1.9, -2.97, "cen_sol", 1.6)
    cerco(f, 0, 20.8, 0, 0.45, "#e9e7e1", "plaster")
    for i in range(70):
        f.box(0.1 + i * 0.295, 0.24 + i * 0.295, 0.5, 1.55, -0.14, -0.08, "#f4f4f1")
    f.hit(0, 20.8, 0, 1.6, -0.2, 0); f.calco(10.5, 1.05, -0.04, "cen_inscr", 2.6); q.arbol(50, N - 6, "palm")
    # casona marrón de dos plantas con balcón blanco
    k = casa(q, "marron", 55, 69, N - 9, 6.0, "#8d6a55", "WWDWW", 10, 2.4, TILE, 4, material="ladrillo")
    k.box(3.5, 10.5, 3.0, 3.2, 0, 2.2, "#f1efea", "concrete"); k.rail(3.5, 10.5, 3.2, 2.1, WHITE, 0.9, 0.5, False)
    for x in (3.7, 7, 10.3):
        k.cyl(x, 0, 2.0, 0.16, 3.0, WHITE, "plaster")
    f = q.eje(52.2, 78, N)[2]
    for i in range(6):
        a = 0.2 + i * 4.3
        cerco(f, a + 0.5, a + 4.3, 0, 0.75, PIEDRA, "piedra", 1.5, "#c9c7c0", 0.3); f.box(a, a + 0.5, 0, 1.7, -0.35, 0.1, "#b9ad98", "piedra", True)
    for s in (56, 62, 74):
        q.arbol(s, N - 3, "jacaranda" if s != 62 else "round")
    f = q.eje(78, 94, N)[2]
    for x in (0.2, 5.2):
        f.box(x, x + 0.8, 0, 2.0, -0.6, 0.1, "#d9d4c8", "piedra", True)
    bars(f, 1.0, 5.2, 0.05, 2.0, -0.2, "#2b2d30", 0.17); f.box(1.0, 5.2, 1.9, 2.0, -0.23, -0.17, "#2b2d30", "metal"); f.hit(1, 5.2, 0, 2, -0.25, -0.15)
    murete(f, 6.0, 15.8, 1.1, 0, PIEDRA, "piedra"); seto(f, 6.2, 15.6, -0.9, 2.0); q.arbol(86, N - 4, "cedro"); q.arbol(91.5, N - 3, "jacaranda"); q.arbol(75, N - 15, "cedro")
    casa(q, "fondo0", 80, 92, N - 9, 3.0, CREAM, "WDW", 8)


def _c1(q: Centro) -> None:
    # Laura Posada: caja blanca con banda de madera y murito de esquina con bochas
    k = q.lote("laura", 107.6, 116, N - 2.4, 9, 4.0, "#f4f3ef", fascia(8.4, "#c9a07a", 2.75, 4.0, "cen_laura", 4.6, 0.35, tex="slats") + vid(8.4, "VVPV", 2.7, 0.3, WHITE))
    k.box(0.5, 7.9, 4.0, 5.5, -8.6, -1.6, "#f1f0ec", "plaster"); k.box(0.3, 8.1, 5.3, 5.5, -8.8, -1.4, WHITE, "plaster")
    f = costado(k, (0, -9), (0, 0), None, vano=((4.5, 8.6),)); f.box(4.2, 9, 2.75, 4.0, 0, 0.35, "#c9a07a", "slats")
    f = q.eje(106.2, 121, N)[2]
    for a, b in ((0, 3.6), (4.2, 5.4), (7.4, 10.6), (12.4, 14.8)):
        murete(f, a, b, 0.8, 0.0)
    for x in (0.2, 3.6, 5.4, 7.4, 10.6, 12.4):
        f.box(x - 0.2, x + 0.2, 0, 1.15, -0.4, 0, WHITE, "plaster", True); f.ball(x, 1.32, -0.2, 0.18, WHITE)
    f.box(0.0, 0.7, 0, 2.3, -0.6, 0.05, WHITE, "plaster", True); bars(f, 10.8, 12.2, 0.05, 1.3, -0.1, "#6fa89a", 0.14); seto(f, 1.2, 3.4, -1.1, 0.8); q.arbol(118, N - 5, "round"); q.arbol(119.5, N - 9, "street")
    k = q.eje(121, 125, N)[2]
    k.box(0, 0.5, 0, 2.2, -4.0, 0, BRICK, "brick", True); k.box(0.6, 3.8, 0, 2.2, -4.1, -4.0, "#4a4038", "corrugated", True)
    k = q.lote("loteria", 125, 131, N - 0.6, 9, 3.2, "#c98f74", fascia(6, "#e6d9a0", 2.5, 3.4, "cen_loteria2", 4.2, 0.3, 3.7) + [C(0.85, 2.95, "cen_loteria", 0.78, 0.34)] + vid(6, "PV", 2.4), material="ladrillo")
    pizarra(k, 0.7, 1.2, "cen_piz")
    # indumentaria al frente de una casa de tejas
    k = casa(q, "indu_casa", 131, 139.2, N - 4.5, 4.6, "#b5674c", "WW", 8, 1.9, TILE, material="ladrillo")
    k = q.lote("indu", 131, 136, N - 0.4, 4, 2.9, "#f1efe9", [C(3.4, 2.55, "cen_indu", 2.5, 0.1), B(2.1, 4.7, 0.3, 2.3, 0, 0.12, "#c4242c"), P(2.25, 4.55, 0.45, 2.2, "#7f8f9a", "glass", 1, 0.14), P(0.5, 1.6, 0.05, 2.2, "#e4e1da", "door")])
    k.face([[-0.2, 2.85, 0.5], [5.2, 2.85, 0.5], [5.2, 3.6, -4], [-0.2, 3.6, -4]], TILE, "roof_tiles")
    k = q.eje(136, 139.4, N)[2]
    k.face([[0, 0, 0], [3.4, 0, -4], [3.4, 4.4, -4], [0, 2.9, 0]], "#8f9195", "plaster")
    k = q.lote("zapatos", 139.4, 143.5, N, 8, 3.1, "#a33a34", [B(0, 4.1, 2.5, 3.0, 0, 0.2, "#b8322c")] + vid(4.1, "VP", 2.4))
    k.face([[-0.1, 2.95, 0.7], [4.2, 2.95, 0.7], [4.2, 4.0, -2], [-0.1, 4.0, -2]], TILE, "roof_tiles")
    # Dieguito Tiendas: columnas altas, balcón corrido y vidrieras celestes que avanzan
    cel = "#5fb6c4"
    k = q.lote("dieguito1", 143.6, 154.2, N - 1.6, 11, 6.6, "#d9e2e4", [B(0, 10.6, 3.0, 3.2, 0, 1.0, cel), B(1.0, 9.6, 3.4, 4.2, 0, 0.1, "#e9edee")] + alto(10.6, 4, 3.4, 4.2, WHITE, 1.9) + [P(4.2, 6.4, 0.05, 2.9, "#23262a")])
    for a, b in ((0.5, 4.0), (6.6, 10.1)):
        k.box(a, b, 0, 0.35, 0, 1.4, cel, "plain", True); k.box(a + 0.08, b - 0.08, 0.35, 2.85, 0.05, 1.32, "#8fa9b0", "glass"); k.box(a, b, 2.85, 3.1, 0, 1.4, cel); k.hit(a, b, 0, 3, 0, 1.4)
        for x in (a, (a + b) / 2, b):
            k.box(x - 0.05, x + 0.05, 0.3, 2.9, 1.3, 1.42, cel)
    for x in (0.0, 10.2):
        k.box(x, x + 0.45, 0, 6.6, 0, 1.6, "#9fd0d8", "plaster", True)
    k.box(0.4, 10.2, 4.5, 6.2, 1.2, 1.4, cel); k.calco(5.3, 5.35, 1.43, "cen_dieguito2", 6.3, luz=0.5)
    k = q.lote("vimar", 154.4, 158.6, N, 8, 3.8, "#c4242c", fascia(4.2, "#c4242c", 2.45, 3.85, "cen_vimar", 3.9, 0.25) + vid(4.2, "PV", 2.35, 0.8, "#c4242c"))
    k = q.lote("gris_oscuro", 158.6, 166, N, 9, 4.6, "#4a4c52", [B(0, 7.4, 0, 1.2, 0, 0.05, "#7a4a3c", "brick"), P(1.4, 2.5, 0.05, 2.8, "#2f2823", "door")] + glass(4.4, 6.0, 1.3, 2.5, 2)); bars(k, 4.4, 6.0, 1.3, 2.5, 0.14, DARK, 0.16)
    q.lote("verdoso", 166, 171, N, 9, 4.0, "#8fb0ae", [P(0.6, 1.7, 0.05, 2.6, "#5a4636", "door", 1)] + glass(2.6, 4.2, 0.9, 2.4, 2, WHITE) + [B(0, 5, 3.6, 4.0, 0, 0.15, "#a9c4c2")])
    k = q.lote("rejilla", 171, 176.5, N, 9, 3.6, "#f1efea", vid(5.5, "V", 2.6, 0.2)); bars(k, 0.3, 5.2, 0.2, 2.6, 0.16, "#8f9296", 0.22)
    k = q.lote("outletclub", 176.5, 181.6, N, 9, 3.6, "#2b2c31", fascia(5.1, "#26272b", 2.6, 3.6, "cen_outletclub", 3.4) + vid(5.1, "VPV", 2.5)); pizarra(k, 4.7, 0.6, "cen_piz", 0.5, 0.8)
    # La Doce, esquina 25 de Mayo
    k = q.lote("ladoce", 181.6, 191.6, N, 11, 3.8, "#d9d6cf", fascia(10, "#f1f0ec", 2.7, 3.9, "cen_doce", 6.6, 0.7) + vid(10, "VPVV", 2.5) + [awning(6.4, 9.8, 2.7, "#c4322c", "#2f5fae", 1.0)])
    k.calco(8.9, 3.3, 0.73, "cen_toro", 1.1); f = costado(k, (10, 0), (10, -11), "#f1f0ec", "cen_doce", 6.0, (2.7, 3.9), ((0.6, 4.0), (4.6, 7.4))); f.calco(9.4, 3.3, 0.23, "cen_toro", 1.1)
    for x in (1.0, 3.4, 5.6):
        pizarra(k, x, 0.9, "cen_ofertas", 0.7, 1.0)


def _c2(q: Centro) -> None:
    # casona gris de la esquina: dos cuerpos, balcón con balaustres, jardín con muro de ladrillo y reja
    gr, w = "#b3ada2", 15.0
    k = casa(q, "gris", 209, 224, N - 6, 6.2, gr, "WWDW", 11, 2.0, TILE, 4)
    for x in (0, 5.6, 9.4, w):
        for i in range(8):
            k.box(x - 0.25 + (0.1 if i % 2 else 0), x + 0.25 - (0.1 if i % 2 else 0), i * 0.78, i * 0.78 + 0.6, 0, 0.1, WHITE)
    k.box(5.6, 9.4, 0, 3.0, 0, 1.8, gr, "plaster"); k.box(5.4, 9.6, 3.0, 3.2, 0, 2.0, WHITE, "concrete"); k.box(6.4, 8.6, 0.1, 2.6, 1.8, 1.84, "#5a4636", "door")
    for i in range(14):
        k.cyl(5.6 + i * 0.29, 3.2, 1.85, 0.06, 0.7, WHITE)
    k.box(5.4, 9.6, 3.9, 4.02, 1.7, 2.0, WHITE, "concrete")
    f = q.eje(204, 228.6, N)[2]; cerco(f, 0, 24.6, 0, 0.7, "#a5604a", "brick", 1.7, "#1f2123", 0.17)
    r = f.side((0, -17), (0, 0)); cerco(r, 0, 17, 0, 0.7, "#a5604a", "brick", 1.7, "#1f2123", 0.17)
    for s, t, ty in ((206.5, -13, "pindo"), (207, -17.5, "cedro"), (213, -13, "jacaranda"), (218, -12.8, "bush"), (225.5, -14, "palm"), (221, -13, "bush")):
        q.arbol(s, t, ty)
    # Milano: dos salones negros con patio techado en el medio y vereda con mesas
    for i, (a, b, p) in enumerate(((229, 236, "VPV"), (239.2, 244.6, "VP"))):
        k = q.lote(f"milano{i}", a, b, N - 3.2, 10, 4.2, "#2a2b2e", fascia(b - a, "#232427", 2.9, 4.2, "cen_milano", 3.0, 0.5) + vid(b - a, p, 2.8, 0.2), **{"material": "chapa"} if not i else {})
    k = q.eje(229, 244.6, N)[2]
    for x in (7.1, 10.1):
        for z in (-0.5, -4.5, -9):
            k.box(x - 0.05, x + 0.05, 0, 2.9, z - 0.05, z + 0.05, NEGRO, "metal", True)
    for i in range(9):
        k.box(7.0, 10.2, 2.9, 3.0, -9 + i * 1.05, -8.92 + i * 1.05, NEGRO, "metal"); k.ball(7.4 + (i % 4) * 0.8, 2.8, -8.8 + i * 1.0, 0.05, "#ffe2a0", "luz")
    for x, z in ((1.6, -1.6), (4.2, -1.6), (8.6, -2.2), (8.6, -5.4), (12.0, -1.6), (14.3, -1.6)):
        mesa(k, x, z, 0, "#e9e6df", "#e9e6df", "x")
    k.luz(8.6, 2.8, -3, 9, "#ffdca8", 0.9, 0.0, 3.5); k.rail(0.2, 6.2, 0, 0.6, NEGRO, 0.95, 0.35); k.rail(9.6, 12.4, 0, 0.6, NEGRO, 0.95, 0.35)
    for x in (6.6, 12.9):
        k.box(x - 0.6, x + 0.6, 0, 0.5, 0.2, 0.8, "#6b4a35", "slats", True); k.ball(x, 0.7, 0.5, 0.42, "#8a4a6a" if x > 9 else "#64873f", "grass")
    k = q.lote("violeta", 244.6, 250.2, N, 9, 4.0, "#4a4b50", [B(0, 5.6, 2.8, 4.1, 0, 0.4, "#2a2b2e", "corrugated"), B(0.3, 5.3, 2.5, 2.65, 0, 0.1, "#c4a0d8"), B(0.3, 5.3, 0.15, 0.4, 0, 0.1, "#c4a0d8")] + vid(5.6, "VPV", 2.5, 0.4, "#8a6aa8")); pizarra(k, 1.2, 1.2, "cen_piz")
    k = q.lote("artes", 250.2, 254.4, N - 5, 6, 3.4, "#8c8478", [P(1.4, 2.8, 0.05, 2.3, "#2b2d30", "door", 2)])
    k.box(0, 4.2, 2.9, 4.3, 4.6, 4.8, "#1f2738"); k.calco(2.1, 3.6, 4.83, "cen_artes", 4.1, luz=0.5)
    for x in (0.1, 4.1):
        k.box(x - 0.07, x + 0.07, 0, 3.0, 4.6, 4.75, NEGRO, "metal", True)
    k = q.lote("lupita", 254.4, 259.6, N, 11, 3.4, "#c9ab84", fascia(5.2, "#a02a6a", 2.5, 3.55, "cen_lupita", 4.3, 0.3) + vid(5.2, "VP", 2.4))
    k = q.eje(251.2, 257, -8.7)[2]; parada(k, 0.6, 0.0)
    k = q.lote("pasillo", 259.6, 264, N - 16, 6, 5.0, "#eceae4", glass(2.6, 3.6, 0.9, 2.6, 1, "#5f8a70") + [P(0.6, 1.8, 0.05, 2.3, "#2b2d30", "door"), B(0, 4.4, 4.5, 5.0, 0, 0.15, "#a9c4b0")])
    # La Regina: ladrillo con remate curvo, banda negra y escalinata
    k = q.lote("regina", 264.2, 269.6, N - 0.8, 10, 4.2, "#b5714f", [B(0, 5.4, 2.55, 3.0, 0, 0.35, "#2b2c30"), C(2.7, 2.78, "cen_pastas", 5.0, 0.37), C(2.7, 3.75, "cen_regina", 2.5, 0.05)] + glass(0.5, 1.4, 0.5, 2.3, 1) + glass(2.1, 3.3, 0.55, 2.4, 1) + glass(4.0, 4.9, 0.5, 2.3, 1), material="ladrillo")
    k.prof([(0.6, 4.2), (4.8, 4.2), (4.6, 4.55), (4.0, 4.6), (3.6, 4.95), (2.7, 5.1), (1.8, 4.95), (1.4, 4.6), (0.8, 4.55)], -0.3, 0.06, "#b5714f", "brick")
    k.box(1.9, 5.2, 0, 0.5, 0, 0.8, "#a5604a", "brick", True); k.stairs(2.0, 3.4, 1.8, 0.8, 0.5, 3, "#8d8a84"); k.rail(3.5, 5.2, 0.5, 0.75, NEGRO, 0.9, 0.5, False)
    k = q.lote("galeria_clara", 270, 277, N - 2.4, 9, 3.3, "#e2dcd0", glass(0.6, 3.6, 0.5, 2.4, 3, WHITE) + glass(4.4, 5.6, 0.05, 2.4, 1, WHITE)); k.box(-0.1, 7.1, 2.8, 3.0, 0, 2.4, "#d5cec0", "plaster")
    for x in (0.1, 3.5, 6.9):
        k.box(x - 0.12, x + 0.12, 0, 2.8, 2.15, 2.4, "#ece7dc", "plaster", True)
    k = casa(q, "piedra_baja", 281.5, 292, N - 7, 2.9, "#e4d6ae", "WDW", 8, 1.7, TILE); k.box(5.8, 10.5, 0, 2.75, 0, 0.12, "#d6c69c", "piedra")
    f = q.eje(277.4, 293.4, N)[2]; cerco(f, 0, 16, 0, 0.6, "#a9a49a", "concrete", 1.5, NEGRO, 0.18); q.arbol(279.5, N - 4, "round"); q.arbol(290.5, N - 3, "street")


def _c3(q: Centro) -> None:
    # propiedad con torre de ladrillo y portón bajo arco
    k = casa(q, "ruz", 307.5, 320, N - 7.5, 4.0, "#eceae4", "WDW", 9, 2.6, TILE); k.box(7.6, 11.6, 0, 6.6, -4.4, -0.2, "#9a5f49", "brick"); hip(k, 7.1, 12.1, -4.9, 0.3, 6.6, 7.8, 2.3)
    for x in (8.1, 9.7):
        k.box(x, x + 1.2, 4.9, 5.9, -0.2, -0.15, WHITE); k.box(x + 0.12, x + 1.08, 5.0, 5.8, -0.15, -0.11, "#7f8f9a", "glass")
    f = q.eje(305.6, 327.4, N)[2]
    seto(f, 0.2, 15.2, -0.6, 1.7); r = f.side((0.3, -14), (0.3, -0.6)); seto(r, 0, 13, -0.3, 1.6); seto(f, 19.6, 21.6, -0.6, 1.5)
    for x in (15.4, 18.6):
        f.box(x, x + 0.7, 0, 2.3, -1.0, 0, "#a5604a", "brick", True); f.box(x + (0.7 if x < 16 else -0.18), x + (0.88 if x < 16 else 0), 0, 1.9, -0.9, -0.1, WHITE, "plaster")
    f.box(15.4, 19.3, 2.3, 3.1, -1.0, 0, "#a5604a", "brick"); f.prof([(16.1, 2.3), (16.1, 1.9), (16.5, 2.15), (17.35, 2.25), (18.2, 2.15), (18.6, 1.9), (18.6, 2.3)], -0.95, 0.02, WHITE, "plaster")
    f.face([[15.1, 3.05, 0.3], [19.6, 3.05, 0.3], [19.6, 3.6, -0.5], [15.1, 3.6, -0.5]], TILE, "roof_tiles"); f.face([[19.6, 3.05, -1.3], [15.1, 3.05, -1.3], [15.1, 3.6, -0.5], [19.6, 3.6, -0.5]], TILE, "roof_tiles")
    for a, b in ((16.2, 17.3), (17.4, 18.5)):
        bars(f, a, b, 0.1, 1.7, -0.5, "#4a3428", 0.22, 0.05); f.box(a, b, 0.6, 0.72, -0.53, -0.47, "#4a3428", "slats"); bar(f, a, 0.1, b, 0.65, -0.5, 0.07, "#4a3428")
    f.hit(16.1, 18.6, 0, 1.8, -0.6, -0.4)
    for s, t, ty in ((309, -15, "street"), (317, -15, "round"), (325, -20, "tipa")):
        q.arbol(s, t, ty)
    br = "#4a342a"
    k = q.lote("florencia", 327.5, 334, N - 3, 9, 3.6, "#6b4a3a", fascia(6.5, br, 2.7, 3.7, "cen_florencia", 4.2, 3.0) + vid(6.5, "VPV", 2.5, 0.5, br))
    for x in (0.15, 6.35):
        k.box(x - 0.1, x + 0.1, 0, 2.7, 2.8, 3.0, br, "slats", True)
    for x in (1.6, 4.6):
        mesa(k, x, 1.5)
    for a, b in ((0.2, 2.4), (4.0, 6.3)):               # vallita de madera sobre la vereda
        for i in range(3):
            k.box(a, b, 0.3 + i * 0.3, 0.4 + i * 0.3, 4.2, 4.26, "#5a4030", "slats")
        k.hit(a, b, 0, 1, 4.15, 4.3); bar(k, a, 0.3, b, 0.95, 4.27, 0.05, "#5a4030")
    k.luz(3.2, 2.5, 1.4, 6, "#ffcf90", 0.7, 0.0, 3)
    k = q.lote("panpan", 334, 339, N - 1, 9, 4.1, "#3a4a42", fascia(5, "#33453c", 2.55, 4.3, "cen_panpan", 4.6, 1.0) + vid(5, "VPV", 2.4, 0.3)); pizarra(k, 1.0, 1.4, "cen_piz", 0.7, 1.05); maceta(k, 0.4, 2.0, "#e9e6de", 0.4); k.ball(0.4, 1.7, 2.0, 0.42, "#5f7f42", "grass"); k.cyl(0.4, 0.5, 2.0, 0.04, 1.0, "#6b4a35")
    k = q.lote("loteria2", 339, 344.6, N, 9, 3.5, "#c4242c", fascia(5.6, "#c2478c", 2.5, 3.6, "cen_maxi", 3.3, 0.8, 3.5) + [C(0.95, 2.6, "cen_loteria", 1.25, 0.86)] + vid(5.6, "VPV", 2.4, 0.9, "#c4242c"))
    k = q.lote("amarillo", 344.6, 348.2, N - 1.4, 8, 3.2, "#e0a83a", [B(0, 3.6, 2.6, 3.2, 0, 1.2, "#e0b04a"), P(1.8, 3.3, 0.05, 2.4, "#3f7a5c", "shutter", 1), P(0.3, 1.4, 0.7, 2.2, "#5a4636")])
    mesa(k, 0.9, 1.3, 0, "#5fa8d0", "#5fa8d0", "x")
    k = q.lote("pinpollo", 348.2, 352.6, N, 9, 3.7, "#d9cf9a", fascia(4.4, "#d6d08e", 2.4, 3.8, "cen_pollo", 4.2, 0.4) + vid(4.4, "PV", 2.3, 0.7)); pizarra(k, 0.8, 1.5, "cen_piz_pollo", 0.85, 1.4)
    k = q.lote("verduleria", 352.6, 357.6, N, 9, 4.2, "#b9b4a8", fascia(5, "#3c4a34", 2.55, 4.15, "cen_verduleria", 5.0, 0.9) + [P(0.2, 4.8, 0.05, 2.5, "#1f2320")]); cajones(k, 0.4, 3.2, 1.3); cajones(k, 0.4, 2.6, 0.5, 0.9); pizarra(k, 4.5, 1.3, "cen_piz_verdu", 0.95, 1.65)


def _veleta(q: Centro) -> None:
    """La Veleta 1992 / Comité Bar: se entra por la terraza y por la puerta que da al estacionamiento. Afuera sale de las fotos 48 y 50; adentro
    sólo se conoce la vista hacia la puerta (foto 49): ladrillo, madera, sillas negras y lámparas cálidas; barra, baños y reparto son supuestos."""
    o = q.eje(357.8, 369.8, N)[2]
    X, ZF, ZB, CE, H = 10.9, -2.7, -16.0, 3.05, 3.7
    ink, wood, brick = "#24262b", "#4a3328", "#dcb28a"
    # pantalla de chapa negra escalonada con los dos logos, sobre la terraza techada
    for a, b, y0, y1 in ((-0.1, 3.9, 2.95, 5.55), (3.9, 7.4, 2.95, 5.4), (7.4, 12.0, 2.95, 5.15)):
        o.box(a, b, y0, y1, -0.15, 0.1, ink, "corrugated"); o.box(a, b, y1, y1 + 0.05, -0.2, 0.15, NEGRO, "metal")
    o.box(-0.1, 0.05, 2.95, 5.5, ZF, 0, ink, "corrugated"); o.box(11.85, 12.0, 2.95, 5.15, ZF, 0, ink, "corrugated")
    o.slab([(0, 0), (12, 0), (12, ZF), (0, ZF)], 2.95, 3.05, ink, "#3a2c24", "plain")
    o.calco(5.4, 4.3, 0.13, "cen_veleta", 1.95, luz=0.6); o.calco(9.4, 4.2, 0.13, "cen_comite", 1.8, luz=0.6)
    for x, d in ((0.1, 0.12), (4.2, 0.09), (6.9, 0.09), (11.75, 0.25)):
        o.box(x - d, x + d, 0, 2.95, -0.25, 0.0, ink, "plain", True)
    # marquesina de la entrada y baranda de vidrio con logos
    o.box(4.2, 6.9, 2.35, 2.9, -0.4, 0.35, NEGRO); o.box(4.2, 6.9, 2.28, 2.35, -0.4, 0.38, "#3a3c42", "metal")
    for a, b in ((0.2, 4.1), (7.0, 11.5)):
        o.box(a, b, 0, 0.3, -0.2, -0.05, wood, "slats"); o.box(a, b, 0.3, 1.0, -0.14, -0.11, "#5a6066", "glass"); o.box(a, b, 1.0, 1.05, -0.17, -0.08, "#8d9297", "metal"); o.hit(a, b, 0, 1.05, -0.2, -0.05)
        o.calco(a + 1.0, 0.66, -0.09, "cen_comite", 0.72); o.calco(b - 1.0, 0.66, -0.09, "cen_veleta", 0.72)
    o.box(0.05, 11.9, 0, 0.03, ZF, 0, "#8a7a6c", "pavers")
    # cáscara: madera oscura al frente, ladrillo por dentro; las puertas quedan abiertas
    dark, inn, blk = (wood, "slats"), (brick, "brick"), ("#cfcac0", "plaster")
    _wall(o, (0, ZF), (X, ZF), 0, H, [(0.7, 3.7, 0.95, 2.6), (4.5, 6.6, 0, 2.5), (7.6, 10.2, 0.95, 2.6)], dark, inn)
    _wall(o, (X, ZF), (X, ZB), 0, H, [(3.6, 5.2, 0, 2.4)], blk, inn); _wall(o, (X, ZB), (0, ZB), 0, H, [], blk, inn); _wall(o, (0, ZB), (0, ZF), 0, H, [], blk, inn)
    o.slab([(0, ZF), (X, ZF), (X, ZB), (0, ZB)], H - 0.12, H, "#8f8c85", tex="roof_flat"); o.box(0.3, X - 0.3, CE, CE + 0.1, ZB + 0.3, ZF - 0.3, "#8a7460", "slats"); o.box(0.05, X - 0.05, 0, 0.04, ZB + 0.05, ZF, "#cf9c74", "slats")
    for z in (-5.5, -8.5, -11.5, -14.2):
        o.box(0.3, X - 0.3, CE - 0.16, CE, z - 0.09, z + 0.09, "#6b4c3a", "slats")
    f = o.side((0, ZF), (X, ZF))
    for a, b in ((0.7, 3.7), (7.6, 10.2)):               # ventanas con reja de ramas, como en la foto de adentro
        for y in (0.95, 2.52):
            f.box(a, b, y, y + 0.08, -0.25, -0.05, "#d9d6cc" if a < 1 else "#7a3f2c")
        for i in range(4):
            x = a + (b - a) * i / 3
            f.box(x - 0.04, x + 0.04, 0.95, 2.6, -0.25, -0.05, "#d9d6cc" if a < 1 else "#7a3f2c")
        f.hit(a, b, 0.9, 2.6, -0.2, -0.1)
    rnd = random.Random(1992)
    for i in range(9):
        x = 7.7 + rnd.random() * 2.2
        bar(f, x, 1.0, x + rnd.uniform(-0.5, 0.5), 2.5, -0.28, 0.03, NEGRO, "metal")
    for x, s in ((4.5, 1), (6.6, -1)):                   # hojas vidriadas abiertas hacia adentro
        for a, b, y0, y1 in ((-1.35, -1.27, 0.05, 2.45), (-0.4, -0.32, 0.05, 2.45), (-1.35, -0.32, 0.05, 0.5), (-1.35, -0.32, 2.35, 2.45), (-1.35, -0.32, 1.4, 1.46)):
            o.box(x + s * 0.06 - 0.03, x + s * 0.06 + 0.03, y0, y1, ZF + a, ZF + b, "#7a3f2c", "slats")
    e = o.side((X, ZF), (X, ZB))                          # segunda entrada, hacia el estacionamiento
    e.box(3.5, 3.62, 0, 2.5, -0.32, 0.04, wood, "slats"); e.box(5.18, 5.3, 0, 2.5, -0.32, 0.04, wood, "slats"); e.box(3.5, 5.3, 2.4, 2.55, -0.32, 0.04, wood, "slats"); e.box(3.2, 5.6, 2.75, 2.85, 0, 0.9, ink, "corrugated"); e.calco(4.4, 3.2, 0.03, "cen_veleta", 0.8, luz=0.5)
    # barra al fondo a la izquierda, estantes con botellas y pizarra
    o.box(0.5, 5.6, 0.04, 1.05, -13.0, -12.4, wood, "slats", True); o.box(0.4, 5.75, 1.05, 1.12, -13.1, -12.25, "#7a4e34", "slats"); b = o.side((0.3, ZB + 0.31), (X - 0.3, ZB + 0.31))
    for y in (1.3, 1.8, 2.3):
        b.box(0.4, 5.2, y, y + 0.05, 0, 0.3, "#5a3a28", "slats")
        for i in range(24):
            b.cyl(0.55 + i * 0.195, y + 0.05, 0.15, 0.04, 0.2 + 0.1 * rnd.random(), rnd.choice(("#3f5f3a", "#6b2a2a", "#c9a24a", "#2b2d33", "#8fa9b0")))
    b.box(0.4, 5.2, 0.04, 0.95, 0, 0.45, "#3a2c24", "slats", True); b.box(6.2, 7.6, 1.2, 2.3, 0, 0.05, "#22252a"); b.calco(6.9, 1.75, 0.07, "cen_piz", 1.0, 1.0); b.calco(9.0, 1.9, 0.03, "cen_veleta", 1.6)
    o.box(1.6, 2.4, 1.12, 1.6, -12.9, -12.5, "#b9bec4", "metal")
    for x in (1.2, 2.4, 3.6, 4.8):
        o.cyl(x, 0.04, -11.7, 0.03, 0.72, STEEL, "metal"); o.cyl(x, 0.74, -11.7, 0.17, 0.05, "#5a3a28")
    # mesas con pasillo libre desde las dos puertas
    for x, z in ((1.6, -4.6), (3.0, -7.2), (1.4, -9.4), (8.9, -4.6), (8.4, -9.9), (6.4, -10.6), (9.4, -12.8), (7.0, -14.0), (3.4, -4.6)):
        mesa(o, x, z, 0.04, "#4a4c52", "#a56a48")
    for x, z in ((1.4, -1.4), (3.0, -1.4), (8.1, -1.4), (10.2, -1.4)):
        mesa(o, x, z, 0.03, "#4a4c52", "#a56a48", "x")
    # lámparas de alambre con foco cálido
    for x, z in ((2.2, -5.4), (8.6, -5.4), (2.4, -8.6), (5.6, -7.4), (8.6, -9.6), (3.0, -12.4), (8.2, -13.4)):
        o.cyl(x, 2.45, z, 0.012, CE - 2.45, NEGRO); o.ball(x, 2.36, z, 0.075, "#ffd890", "luz")
        for i in range(4):
            a = math.pi * i / 4
            o.box(x - 0.2 * abs(math.cos(a)) - 0.008, x + 0.2 * abs(math.cos(a)) + 0.008, 2.16 + 0.05 * i, 2.175 + 0.05 * i, z - 0.2 * abs(math.sin(a)) - 0.008, z + 0.2 * abs(math.sin(a)) + 0.008, "#c98f4c", "metal")
    for z in (-5.6, -9.6, -13.6):
        o.luz(X / 2, 2.6, z, 8, "#ffc98a", 1.7, 0.0, 3.4)
    o.luz(6, 2.6, -1.2, 7, "#ffc98a", 0.8, 0.0, 3.4)
    # cartel de motos y macetero en la punta
    o.cyl(11.2, 0.12, 2.6, 0.04, 2.6, "#e0a82c", "metal"); o.box(10.9, 11.5, 1.9, 2.8, 2.62, 2.65, "#eef0f2"); o.calco(11.2, 2.35, 2.67, "cen_motos", 0.58); maceta(o, 11.6, -0.9, "#5a4636", 0.4)


def _cordiez(q: Centro) -> None:
    bl, gris, og = "#b3aa98", "#c9cbcc", "#e8622c"
    # playa chica junto a La Veleta: muro de bloques y cartel de la esquina
    k = q.eje(370, 393.2, N)[2]
    murete(k, 0.2, 23.0, 1.0, 0, bl, "concrete"); f = k.side((23.0, 0), (23.0, -41)); murete(f, 0, 31, 1.0, 0, bl, "concrete"); murete(f, 36.5, 41, 1.0, 0, bl, "concrete"); k.box(0, 23, 0, 2.4, -41.8, -41.6, "#efeee9", "plaster", True)
    k.box(18.6, 22.9, 1.0, 1.5, -0.35, -0.3, "#8d9297", "metal"); k.box(18.6, 22.9, 1.5, 4.9, -0.4, -0.25, "#cfcfca"); k.calco(20.75, 3.2, -0.22, "cen_cordiez_est", 4.3, luz=0.3)
    # playa grande: muro bajo, entrada por el pasillo del lado de Cordial
    k = q.eje(405.6, 437.7, N)[2]
    murete(k, 0, 32.0, 0.8, 0, bl, "concrete"); f = k.side((0, -25), (0, 0)); murete(f, 0, 25, 0.8, 0, bl, "concrete")
    for x in (32.2, 36.4):
        k.cyl(x, 0, 0.2, 0.1, 1.1, "#e0a82c", "metal"); k.hit(x - 0.1, x + 0.1, 0, 1.1, 0.1, 0.3)
    for t in (-15.5, -24.5, -33):
        for i in range(10):
            a = Obra(G(406.6 + i * 2.89, t), U, q.bag); a.box(-0.06, 0.06, 0.0, 0.03, -2.4, 2.4, "#e9e7e1")
    for s, t in ((411, -12.6), (421, -12.6), (430, -12.6), (408, -20), (421, -29), (435, -29)):
        q.arbol(s, t, "tipa" if t > -20 else "street")
    # supermercado: frente blanco con banda gris, alero sobre el playón y el logo de costado
    k = q.lote("cordiez", 407, 453, -43, 56, 7.2, "#efeeea", [B(0, 46, 4.6, 7.2, 0, 0.25, gris)] + glass(9, 17, 0.1, 3.2, 5, og) + glass(20, 30, 0.1, 3.2, 6, og) + glass(33, 44, 0.8, 3.0, 5))
    k.calco(17, 5.9, 0.28, "cen_cordiez", 9.5, luz=0.7); k.box(7, 46, 3.6, 3.9, 0, 5.4, "#e4e2dc", "concrete"); k.box(7, 46, 3.45, 3.95, 5.3, 5.42, WHITE); k.box(0, 46, 0, 0.12, 0, 5.4, "#c9c6be", "pavers")
    for x in (8, 17, 26, 35, 45):
        k.box(x - 0.12, x + 0.12, 0, 3.6, 5.0, 5.24, WHITE, "plaster", True)
    k.rail(1.0, 6.4, 0.1, 5.2, og, 0.9, 1.2); k.luz(20, 3.3, 3, 14, "#fff3d8", 1.0, 0.0, 4.5); k.luz(36, 3.3, 3, 12, "#fff3d8", 1.0, 0.0, 4.5)
    f = k.side((0, -56), (0, 0)); f.box(0, 56, 4.6, 7.2, 0, 0.25, gris); f.calco(49.5, 5.9, 0.28, "cen_cordiez", 7.6, luz=0.7)
    for x in (44, 47.5, 51):
        f.box(x, x + 1.5, 1.4, 2.6, 0, 0.05, "#8f9ba3", "glass")
    f.rail(50, 55.4, 0, 0.9, og, 0.9, 1.0)
    # Cordial y el ala que une con el súper
    k = q.lote("cordial", 442.4, 453.4, N - 0.4, 32, 3.3, "#d9d6cd", vid(11, "VPVV", 2.5, 0.6)); k.box(0.2, 10.8, 3.3, 7.2, -14, -3.4, "#f1f0ec", "plaster")
    for a in (1.6, 6.2):
        k.box(a, a + 2.6, 4.4, 6.0, -3.4, -3.35, "#5f6f7a", "glass")
    k.box(-1.6, 11.2, 2.75, 3.0, 1.7, 1.95, "#b9853f", "slats"); k.face([[-1.6, 3.0, 2.0], [11.2, 3.0, 2.0], [11.2, 3.35, 0], [-1.6, 3.35, 0]], "#8d9297", "corrugated"); f = k.side((0, -30), (0, 0)); f.face([[0, 3.35, 0], [30, 3.35, 0], [30, 3.0, 1.6], [0, 3.0, 1.6]], "#8d9297", "corrugated"); f.box(0, 30, 2.75, 3.0, 1.4, 1.6, "#b9853f", "slats")
    for x in (-1.45, 3, 7, 11.0):
        k.box(x - 0.06, x + 0.06, 0, 2.75, 1.75, 1.87, "#6b7075", "metal", True)
    for i in range(6):
        f.box(3 + i * 4.6, 5.6 + i * 4.6, 0.6, 2.5, 0, 0.05, "#7f8f9a", "glass")
    k.box(-1.5, 2.0, 2.9, 3.75, 2.0, 2.1, "#c9b892"); k.calco(0.25, 3.32, 2.12, "cen_cordial", 3.3, luz=0.4)


def _c4(q: Centro) -> None:
    k = q.lote("grises", 455, 460.4, N - 1, 9, 3.4, "#b9c4ba", [B(0, 5.4, 2.6, 3.4, 0, 0.3, "#a9b4aa")] + vid(5.4, "CPV", 2.4))
    te = "#1f6a66"
    k = q.lote("fanaticos", 460.4, 464.2, N - 0.4, 8, 3.7, te, fascia(3.8, "#17191d", 2.6, 3.8, "cen_fanatic", 2.7, 0.3) + vid(3.8, "VP", 2.4, 0.5, te))
    k = q.lote("ponte", 464.2, 469, N, 9, 3.8, "#c9202c", fascia(4.8, "#c9202c", 2.5, 3.95, "cen_ponte", 4.6, 0.4) + vid(4.8, "VPV", 2.4)); pizarra(k, 0.7, 1.2, "cen_piz", 0.7, 1.1); maceta(k, 4.3, 0.7)
    k = q.lote("libertador", 469, 476.8, N, 10, 3.3, "#a9aaa6", fascia(7.8, "#e6e4de", 2.5, 3.3, "cen_huevos", 2.8, 0.4, 5.0) + [P(0.3, 3.4, 0.05, 2.45, "#2b2c2f")])
    for x in (4.2, 5.4, 6.6):
        k.box(x - 0.5, x + 0.5, 0.2, 1.9, 0.02, 0.08, "#8a5b3c"); k.calco(x, 1.05, 0.1, "cen_ofertas", 0.95, 1.6)
    k.box(0.8, 7.0, 3.6, 4.9, -0.3, -0.1, "#4a4d50"); k.calco(3.9, 4.25, -0.08, "cen_libertador", 6.0, luz=0.5)
    for x in (1.4, 6.4):
        k.box(x - 0.05, x + 0.05, 3.3, 3.7, -0.25, -0.15, STEEL, "metal")
    # parrilla de la B: negro y magenta, arcos y terraza sobreelevada
    mg, w = "#8a1f56", 16.2
    k = q.lote("parrilla", 477, 493.2, N - 3, 9, 3.6, NEGRO, [e for x in (1.6, 5.0, 11.2, 14.4) for e in (P(x - 0.75, x + 0.75, 0.55, 2.2, mg), P(x - 0.6, x + 0.6, 0.6, 2.1, "#2b2326", "glass", 1, 0.06))] + [P(7.4, 8.8, 0.5, 2.6, "#3a2620", "door", 2), C(8.1, 4.0, "cen_b", 1.0, 0.1)])
    for x in (1.6, 5.0, 11.2, 14.4):
        k.prof([(x + 0.75 * math.cos(math.pi * i / 8), 2.2 + 0.6 * math.sin(math.pi * i / 8)) for i in range(9)], 0, 0.05, mg)
    k.prof([(6.6, 3.6), (9.6, 3.6), (9.4, 4.3), (8.8, 4.7), (7.4, 4.7), (6.8, 4.3)], -0.2, 0.06, NEGRO, "plaster"); k.box(0.3, w - 0.3, 3.6, 4.4, -8.6, -1.5, mg, "corrugated")
    k.box(0, w, 0, 0.5, 0, 2.9, "#6b625a", "concrete", True); k.box(0, w, 0, 0.95, 2.8, 3.0, NEGRO, "plaster"); k.box(0, w, 0.95, 1.0, 2.78, 3.02, WHITE); k.hit(0, 7.2, 0, 1.4, 2.8, 3.0); k.hit(9.0, w, 0, 1.4, 2.8, 3.0)
    k.box(7.2, 9.0, 0.0, 1.05, 2.7, 3.05, "#6b625a", "concrete"); k.stairs(7.2, 9.0, 4.0, 3.0, 0.5, 3, "#8d8a84")
    f = k.side((w, 3.0), (w, -9)); f.box(0, 3.0, 0, 0.95, 0, 0.05, NEGRO); f.box(0.2, 4.4, 2.2, 3.1, 0.02, 0.06, "#f3f1ec"); f.calco(2.3, 2.65, 0.08, "cen_parrillada", 3.6, luz=0.4)
    for x in (0.1, 5.4, 10.8, w - 0.1):
        k.box(x - 0.05, x + 0.05, 0.5, 3.1, 2.8, 2.9, NEGRO, "metal")
    k.box(0, w, 3.05, 3.12, 0, 3.0, "#2f2a2c", "corrugated")
    for x in (2.2, 4.8, 11.4, 14.2):
        mesa(k, x, 1.5, 0.5, "#a5683c", "#3a2620", "x")
    pizarra(k, 6.2, 3.7, "cen_piz", 0.75, 1.2); k.luz(8, 2.8, 1.5, 9, "#ffcf98", 0.8, 0.0, 3.6)


def _c5(q: Centro) -> None:
    # galería de la esquina: base de ladrillo y armazón verde con cúpula
    gr, w, d = "#2f6a52", 14.4, 11.0
    det = [B(0, w, 0, 0.7, 0, 0.12, "#a5604a", "brick"), B(0, w, 2.6, 3.6, 0, 0.15, "#4a4038"), B(0, w, 3.5, 3.7, 0, 0.35, "#a5604a", "brick"), C(3.4, 3.05, "cen_angry", 2.5, 0.18), C(11.6, 3.05, "cen_dega", 2.5, 0.18)] + vid(w, "VDVVPV", 2.5, 0.7, gr) + [awning(a, a + 4.4, 2.62, "#8fb8d8", "#7fa9cc", 0.8) for a in (0.2, 5.0, 9.8)]
    k = q.lote("galeria", 505.8, 520.2, N, d, 3.6, "#8a6a56", det)
    f = costado(k, (0, -d), (0, 0), "#4a4038", "cen_angry", 2.4, (2.6, 3.6), ((1.0, 4.6), (5.4, 9.6))); f.box(0, d, 0, 0.7, 0, 0.1, "#a5604a", "brick")
    for x in (0.2, 3.7, 7.2, 10.7, 14.2):
        for z in (-0.2, -5.2, -10.4):
            k.box(x - 0.06, x + 0.06, 3.6, 5.9, z - 0.06, z + 0.06, gr, "metal")
    for z in (-0.2, -5.2, -10.4):
        for y in (4.6, 5.9):
            k.box(0.2, 14.2, y - 0.05, y + 0.05, z - 0.05, z + 0.05, gr, "metal")
    for x in (0.2, 7.2, 14.2):
        k.box(x - 0.05, x + 0.05, 5.85, 5.95, -10.4, -0.2, gr, "metal")
    for i in range(5):                                   # torrecita con la chapa curva en la punta
        a0, a1 = math.pi * i / 5, math.pi * (i + 1) / 5
        p, r = (1.95 - 1.75 * math.cos(a0), 7.4 + 1.0 * math.sin(a0)), (1.95 - 1.75 * math.cos(a1), 7.4 + 1.0 * math.sin(a1))
        for u, v in ((p, r), (r, p)):
            k.face([[u[0], u[1], -0.2], [v[0], v[1], -0.2], [v[0], v[1], -3.4], [u[0], u[1], -3.4]], "#a9c4c8", "metal")
    for x in (0.2, 3.7):
        for z in (-0.2, -3.4):
            k.box(x - 0.06, x + 0.06, 5.9, 7.4, z - 0.06, z + 0.06, gr, "metal")
    for a in (4.4, 8.0, 11.2):                           # techitos a dos aguas de atrás
        k.prof([(a, 3.6), (a + 3, 3.6), (a + 1.5, 5.3)], -10, -6, "#5f7a70", "corrugated")
    q.arbol(504.2, -22, "palm"); pizarra(k, 4.4, 1.3, "cen_piz")
    k = q.lote("pagofacil", 522, 533.4, N - 0.6, 10, 4.4, "#4a4d50", [B(0, 5.7, 3.0, 4.2, 0, 0.3, "#f0b41e"), B(5.7, 11.4, 3.0, 4.2, 0, 0.3, "#26272b"), C(2.85, 3.6, "cen_pf", 5.0, 0.33), C(8.55, 3.6, "cen_wu", 5.0, 0.33), P(0.2, 3.4, 0.05, 2.9, "#f0b41e"), C(1.8, 1.6, "cen_pf2", 1.9, 0.06), P(7.8, 11.2, 0.05, 2.9, "#2b2c30"), C(9.6, 1.6, "cen_wu2", 1.9, 0.06)] + glass(3.7, 7.5, 0.05, 2.7, 3, STEEL))
    k.rail(1.0, 3.2, 0, 1.2, "#8d9297", 0.9, 1.1); k.rail(8.4, 10.8, 0, 1.2, "#8d9297", 0.9, 1.1); q.lote("tapia5", 520.2, 522, N - 2, 5, 3.0, "#d9d6cd")
    q.lote("holacasa", 533.4, 540, N, 9, 3.9, "#f1efe9", fascia(6.6, "#6b1a2f", 2.7, 3.9, "cen_hola", 4.6, 0.35) + vid(6.6, "VPV", 2.6, 0.5, WHITE))
    k = q.lote("charote", 540, 547, N - 0.8, 9, 3.2, "#26272b", [B(0, 7, 2.6, 3.0, 0, 0.9, "#1f231b")] + vid(7, "VPV", 2.5, 0.8)); k.box(1.0, 6.0, 3.0, 5.5, 0.4, 0.7, "#20241c"); k.calco(3.5, 4.25, 0.73, "cen_charote", 4.8, luz=0.7)
    for x in (0.6, 6.4):
        maceta(k, x, 1.1)
    k = q.lote("terraza_lad", 547, 551, N - 2.4, 8, 3.1, "#b5674c", [awning(0.1, 3.9, 2.7, "#3a5a80", out=1.6)] + vid(4, "VP", 2.4), material="ladrillo"); mesa(k, 1.2, 1.4)
    k = q.lote("vigfarma", 551, 559, N, 10, 3.6, "#9a5f49", fascia(8, "#d9512b", 2.6, 3.6, "cen_vig", 2.6, 0.35, 6.5) + [C(2.5, 3.1, "cen_vig", 2.6, 0.37), P(6.3, 7.8, 0.05, 2.5, "#e2662f"), P(6.5, 7.6, 0.5, 2.3, "#7f8f9a", "glass", 1, 0.06)] + glass(0.4, 4.2, 0.6, 2.5, 3, "#d9512b") + glass(4.5, 6.0, 0.05, 2.5, 1, "#d9512b"), material="ladrillo")
    f = k.side((-0.05, 0.3), (-0.05, 1.4)); f.calco(0.5, 3.0, 0.03, "cen_cruz", 0.8, luz=0.9); f.calco(0.5, 3.0, -0.03, "cen_cruz", 0.8, luz=0.9, back=True); k.rail(5.0, 7.2, 0, 1.3, "#e0a82c", 0.9, 1.0)
    k = q.eje(559, 561.6, N)[2]; bars(k, 0.05, 2.55, 0.05, 2.5, -0.1, NEGRO, 0.16); k.box(0, 2.6, 2.4, 2.5, -0.13, -0.07, NEGRO, "metal"); k.hit(0, 2.6, 0, 2.5, -0.15, -0.05); q.arbol(560.3, N - 7, "palm")
    q.lote("dieguito_a", 561.6, 566, N, 9, 3.3, "#b9a68e", vid(4.4, "VV", 2.5, 0.3) + [B(0, 0.4, 0, 3.3, 0, 0.15, PIEDRA, "piedra"), B(0, 4.4, 2.7, 3.3, 0, 0.2, "#2f6f9c")])
    k = q.lote("dieguito_b", 566, 571.6, N - 0.8, 9, 3.4, "#e4e0d6", fascia(5.6, "#2f82bd", 2.6, 3.8, "cen_dieguito", 3.4, 0.9, 3.4) + [P(0.5, 1.6, 0.05, 2.3, "#5a4636", "door"), P(2.4, 5.0, 0.05, 2.4, NEGRO, "garage", 1)]); k.box(0.6, 5.2, 3.4, 5.8, -8, -2, "#efece4", "plaster"); k.box(1.4, 4.2, 4.3, 5.4, -2, -1.95, "#8a5b3c", "slats")
    k = q.lote("optica", 571.6, 576, N, 9, 3.6, "#d0cdc6", fascia(4.4, "#d9dcdf", 2.6, 3.7, "cen_optica", 4.3, 0.4) + vid(4.4, "PV", 2.4, 0.4, WHITE))
    k = q.lote("piojo", 576, 580.6, N, 9, 3.4, "#e0c23a", [B(0, 4.6, 2.6, 3.7, 0, 0.4, "#2b2d33"), C(0.75, 3.15, "cen_takos", 1.4, 0.43), C(2.4, 3.15, "cen_ab", 1.8, 0.43), P(1.9, 4.4, 0.05, 2.4, "#26231c"), P(0.2, 1.7, 0.05, 2.4, "#33353a", "door")]); k.box(1.6, 5.2, 3.5, 4.9, 0.1, 0.3, "#ecdf6a"); k.calco(3.4, 4.2, 0.33, "cen_piojo", 3.5, luz=0.5)
    cajones(k, 2.4, 3.6, 0.9)
    k = q.lote("vidriado", 580.6, 592.4, N, 11, 3.7, "#efeeea", [B(0, 11.8, 2.9, 3.7, 0, 0.3, "#e4e3de", "concrete")] + vid(11.8, "VVPVV", 2.8, 0.3) + [B(0.3, 11.5, 1.2, 1.4, 0.05, 0.07, "#6fb4dc")]); costado(k, (11.8, 0), (11.8, -11), "#e4e3de", vano=((0.6, 4.4), (5.2, 9.0)))


def _c6(q: Centro) -> None:
    # farmacia de la esquina de Maipú: losa blanca, columna azul y base de piedra
    k = q.lote("ergueta", 606.2, 616, N - 1.6, 11, 4.4, "#f1f0ec", [B(0, 9.8, 0, 0.8, 0, 0.15, PIEDRA, "piedra")] + vid(9.8, "VPVV", 2.7, 0.8))
    k.box(-1.6, 9.8, 2.95, 4.5, -11, 1.6, "#f1f0ec", "plaster"); k.box(-1.65, 9.85, 4.35, 4.5, -11.05, 1.65, "#3a6fb4"); k.box(-1.5, -0.9, 0, 2.95, 0.9, 1.5, "#2f6fc0", "plain", True)
    k.calco(5.4, 3.7, 1.63, "cen_farmacia", 5.0, luz=0.6); k.calco(1.0, 3.6, 1.63, "cen_1977", 1.1); f = k.side((-1.6, -11), (-1.6, 1.6)); f.calco(6.4, 3.7, 0.03, "cen_farmacia", 5.0, luz=0.6); f.calco(2.0, 3.7, 0.03, "cen_ergueta", 2.3); f.calco(11.0, 3.6, 0.03, "cen_1977", 1.1)
    f = k.side((0, -11), (0, 0)); f.box(0, 11, 0, 0.8, 0, 0.12, PIEDRA, "piedra"); f.box(1, 9.8, 0.8, 2.7, 0, 0.05, "#7f8f9a", "glass"); k.calco(-1.0, 2.5, 1.7, "cen_cruz", 0.7, luz=0.9)
    q.lote("gris6", 616, 618.4, N, 9, 4.0, "#b9b8b3", vid(2.4, "D", 2.4))
    q.lote("simple", 618.4, 622, N, 9, 3.9, "#33302e", fascia(3.6, "#2b3442", 2.7, 3.8, "cen_simple", 1.9) + [B(0, 3.6, 2.2, 2.65, 0, 0.25, "#d98a3c", "slats")] + vid(3.6, "VP", 2.2))
    k = q.lote("redondo", 622, 625, N, 9, 3.9, "#e0a848", vid(3.0, "C", 2.4)); k.cyl(1.5, 3.15, 0.0, 0.02, 0.02, NEGRO); k.prof([(1.5 + 0.5 * math.cos(math.tau * i / 16), 3.2 + 0.5 * math.sin(math.tau * i / 16)) for i in range(16)], 0, 0.06, "#2b2c30")
    rj = "#b3222c"
    k = q.lote("rojo6", 625, 632, N, 9, 4.6, rj, [B(0, 7, 3.9, 4.1, 0, 0.18, rj), B(0, 7, 4.4, 4.6, 0, 0.25, rj), P(4.9, 6.2, 0.05, 3.0, "#3a2620", "door")] + glass(1.0, 4.0, 0.7, 2.6, 3)); k.box(1, 4, 2.6, 3.0, 0, 0.12, "#b9bcc0", "shutter"); k.box(4.0, 5.2, 3.3, 4.0, 0, 0.4, "#e9e9e6", "metal")
    k = q.lote("libreria", 632, 639.6, N, 9, 4.8, "#cfcac0", [B(0, 7.6, 3.5, 3.7, 0, 0.2, "#d9d4ca"), B(0, 7.6, 4.6, 4.8, 0, 0.25, "#d9d4ca"), P(0.4, 1.5, 0.05, 2.8, "#4a4d50", "door")] + glass(2.4, 6.9, 0.4, 3.0, 1, "#f1efec") + [C(4.3, 2.55, "cen_libreria", 3.2, 0.12), C(5.9, 1.35, "cen_libreria_v", 0.32, 0.12), C(6.5, 1.35, "cen_libreria_v", 0.32, 0.12)]); bars(k, 2.4, 6.9, 0.1, 0.9, 0.2, "#3a3c40", 0.2)
    k = q.lote("dosniveles", 639.6, 643.4, N, 9, 3.0, "#efeeea", [P(0.4, 3.4, 0.05, 2.4, "#8a8d90", "garage", 1), B(0, 3.8, 2.6, 3.0, 0, 0.15, "#a9a49a", "brick")]); k.box(0.2, 3.6, 3.0, 5.8, -8, -2, "#f3f2ee", "plaster")
    k = q.lote("lavilla", 643.4, 649.2, N, 10, 4.4, "#2b2c30", fascia(5.8, "#e9b23a", 2.7, 3.95, "cen_lavilla", 5.7, 0.4) + [P(0.2, 5.6, 0.05, 2.6, "#1f2320")]); cajones(k, 0.4, 2.2, 1.0); cajones(k, 3.8, 5.4, 1.0); cajones(k, 0.4, 2.0, 0.2, 0.9)
    k = q.lote("buengusto", 649.2, 656, N, 10, 4.7, "#a5714f", [B(0, 6.8, 2.8, 3.8, 0, 0.15, "#1b1c1f"), C(3.4, 3.3, "cen_buen", 4.8, 0.18), awning(0.1, 6.7, 2.7, "#d9d4c6", "#e9e4d6", 1.4), P(0.5, 5.0, 0.05, 2.4, "#4a342a", "slats", 3)], material="ladrillo"); k.calco(5.9, 1.3, 0.07, "cen_panch", 1.3); k.box(3.6, 4.0, 4.7, 5.9, -0.5, 0.0, "#4a6f9c")
    # edificio gris moderno retirado, con sombrillas y rampa
    k = q.lote("moderno", 656.4, 669, N - 3.4, 9, 3.6, "#b9b8b8", [B(0, 12.6, 3.0, 3.6, 0, 0.3, "#c9c8c6", "concrete"), B(5.6, 7.4, 0, 3.6, 0, 0.5, "#a9a8a8", "plaster")] + glass(1, 5, 0.6, 2.7, 3) + [P(5.9, 7.1, 0.05, 2.5, "#5a5d62", "door")] + glass(8, 12, 0.6, 2.7, 3)); k.box(6, 12.2, 3.6, 6.4, -8.6, -2, "#c9c8c8", "plaster")
    for x in (3.4, 9.6):
        sombrilla(k, x, 2.6, "#e4c48a", r=1.4); mesa(k, x, 2.6, 0, "#5a4636", "#8a6a4c", "x")
    k.box(0.4, 1.8, 0, 0.9, 1.6, 3.0, "#b5674c", "brick", True)
    # EPEC: ladrillo blanco y tejas, muro bajo y rampa en la esquina
    k = q.lote("epec", 670, 690, -13.4, 14, 3.1, "#f1f0ec", glass(0.6, 7.6, 0.9, 2.5, 5, WHITE) + glass(8.6, 14.0, 0.1, 2.6, 4, WHITE) + [B(14.6, 16.0, 0, 3.0, 0, 0.1, BRICK, "brick")] + glass(16.4, 19.4, 0.9, 2.5, 2, WHITE), material="ladrillo")
    hip(k, -0.8, 20.8, -14.8, 1.0, 3.05, 5.6, 6.2); f = k.side((20, 0), (20, -14)); f.box(1, 12.6, 0.9, 2.5, 0, 0.05, "#9aa3a8", "shutter")
    murete(k, 0, 8.2, 0.55, 4.0); murete(k, 14.4, 20.4, 0.55, 4.0); r = k.side((20.4, 4.0), (20.4, -13)); murete(r, 0, 5, 0.7); murete(r, 7.2, 17, 0.7); terraza(k, 8.4, 14.2, 1.4, 0.3, 2, "#e4e1da")
    for x in (2, 6, 16, 19):
        k.ball(x, 0.45, 2.2, 0.45, "#6d8d4b", "grass")
    k.cyl(3.2, 0.12, 5.6, 0.04, 2.6, "#8d9297", "metal"); k.box(2.75, 3.65, 1.9, 2.8, 5.58, 5.62, "#2a6fae"); k.calco(3.2, 2.35, 5.64, "cen_taxi", 0.88)


def _c7(q: Centro) -> None:
    # vivienda retirada con entrada curva, cerco blanco y ciprés
    casa(q, "jardin", 704.5, 715.5, -24, 3.0, "#d9c6b4", "WDWW", 9, 1.8, TILE)
    f = q.eje(703.9, 716, N)[2]
    for a, b in ((0, 4.2), (8.0, 12.0)):
        murete(f, a, b, 0.55, 0, "#b5674c", "brick"); bars(f, a, b, 0.6, 1.45, -0.1, "#f1f0ec", 0.17); f.box(a, b, 1.2, 1.25, -0.13, -0.07, "#f1f0ec", "metal"); f.hit(a, b, 0, 1.4, -0.2, 0)
    for sgn, x0 in ((1, 4.2), (-1, 8.0)):                # muretes curvos con asiento
        for i in range(5):
            a0, a1 = math.pi / 2 * i / 5, math.pi / 2 * (i + 1) / 5
            p = f.side(*((x0 + sgn * 1.3 * math.sin(a), -1.6 * (1 - math.cos(a))) for a in ((a0, a1) if sgn > 0 else (a1, a0)))); ln = 0.45
            p.box(-0.02, ln, 0, 0.5, -0.25, 0.05, "#b5674c", "brick", True); bars(p, 0, ln, 0.5, 1.4, -0.1, "#f1f0ec", 0.17)
    q.arbol(713.4, N - 3, "pine"); q.arbol(706, N - 5, "round"); q.arbol(705.5, N - 10, "street"); q.arbol(708, N - 2, "bush"); q.arbol(714.5, N - 1.4, "bush")
    # Avitue Estilistas (foto de 2024) y pared beige
    k = q.lote("avitue", 716.4, 723.2, N - 0.6, 8, 4.0, "#a85f45", [C(3.4, 3.2, "cen_avitue", 3.6, 0.12), B(1.55, 5.25, 2.6, 3.85, 0, 0.1, "#e4dcc8")] + glass(1.9, 5.6, 0.4, 2.25, 1, "#8a3a2c") + [P(0.6, 1.7, 0.05, 2.25, "#2b2623")], material="ladrillo")
    k.box(5.9, 6.8, 0, 4.0, 0, 0.7, "#a85f45", "brick", True); k = q.eje(723.2, 725.4, N)[2]; k.box(0, 2.2, 0, 1.5, -0.4, 0, "#a85f45", "brick", True); k.box(0, 0.25, 0, 3.4, -14, -0.4, "#d9c6a4", "plaster", True)
    # Galería Casona: casa amarilla con columnata, muro de piedra, pilares amarillos y tres portones
    am, w = "#e0b03c", 25.0
    k = q.lote("casona", 729, 754, -22, 10, 4.4, am, [B(0, w, 4.0, 4.5, 0, 0.3, "#e6bd52", "plaster"), B(0, w, 0, 0.3, 0, 0.15, "#b98f34")] + [P(x, x + 1.2, 0.3, 2.9, "#4a3428", "door", 2) for x in (3.4, 9.6, 15.0, 20.6)] + glass(6.2, 7.6, 1.0, 2.6, 2, "#6b4a35") + glass(12.2, 13.6, 1.0, 2.6, 2, "#6b4a35") + glass(17.8, 19.0, 1.0, 2.6, 2, "#6b4a35"))
    k.box(1.6, 23.4, 3.35, 3.8, 0, 3.4, am, "plaster"); k.box(1.4, 23.6, 3.8, 3.95, 0, 3.6, "#e6bd52", "plaster"); k.box(1.6, 23.4, 0, 0.25, 0, 3.4, "#b9785a", "pavers", True)
    for i in range(8):
        k.box(1.8 + i * 3.05, 2.15 + i * 3.05, 0.25, 3.35, 3.0, 3.35, am, "plaster", True)
    f = q.eje(725.6, 757, N)[2]; pil = lambda x, h=1.7: f.box(x - 0.3, x + 0.3, 0, h, -0.6, 0.05, am, "plaster", True)
    for a, b in ((0.3, 5.0), (10.6, 15.0), (18.2, 28.2)):
        cerco(f, a, b, 0, 0.6, PIEDRA, "piedra", 1.4, NEGRO, 0.17)
    for a, b in ((5.3, 10.3), (15.6, 17.6)):
        bars(f, a, b, 0.08, 1.5, -0.25, NEGRO, 0.16); f.box(a, b, 1.45, 1.52, -0.28, -0.22, NEGRO, "metal")
        if a < 9:
            f.hit(a, b, 0, 1.5, -0.3, -0.2)
    for x in (0, 5.0, 10.6, 15.3, 17.9):
        pil(x, 2.0 if x in (15.3, 17.9) else 1.7)
    c = f.side((28.2, 0), (31.2, -3.0)); bars(c, 0.6, 3.6, 0.08, 1.5, -0.25, NEGRO, 0.16); c.hit(0.3, 3.9, 0, 1.5, -0.3, -0.2)      # ochava con portón
    for x in (0.2, 4.0):
        c.box(x - 0.35, x + 0.35, 0, 1.9, -0.6, 0.05, am, "plaster", True)
    r = f.side((31.2, -3.3), (31.2, -24)); cerco(r, 0, 20, 0, 0.6, PIEDRA, "piedra", 1.4, NEGRO, 0.2)
    for s, t, ty in ((736, -13.5, "tipa"), (748, -13.2, "tipa"), (752, -16, "palm"), (740.5, -16, "bush"), (729, -14, "round"), (745, -15, "bush")):
        q.arbol(s, t, ty)


def rivadavia(q: Centro) -> None:
    """Primera cuadra de Rivadavia: fotos 83 y 97 a 100. Lo que no aparece en fotos va con casas neutras."""
    # Laura Posada y la esquina este siguen con tapia y una casa neutra
    k = q.lotr("riv_e0", "E", -34, -22.5, 9, 3.1, "#e4dfd4", vid(11.5, "WDW", 2.4, 0.9, WHITE, 0.8), 1.5); hip(k, -0.4, 11.9, -9.4, 0.6, 3.05, 4.9, 3.6)
    k = q.lotr("riv_e1", "E", -44.6, -34.4, 9, 3.2, "#c9a88e", vid(10.2, "GDW", 2.4, 0.9, WHITE, 0.6), 1.0, material="ladrillo")
    # viviendas blancas de dos plantas, en espejo
    w, h = 17.0, 6.4
    det = [e for x in (1.6, 15.4) for e in glass(x - 0.8, x + 0.8, 3.7, 5.7, 1, "#2b2d4a") + glass(x - 0.8, x + 0.8, 0.9, 2.3, 1, "#2b2d4a")] + [e for x in (6.6, 10.4) for e in glass(x - 0.6, x + 0.6, 3.9, 5.0, 1, "#2b2d4a")]
    k = q.lotr("riv_blancas", "E", -62, -45, 9, h, "#f1f0ed", det, 4.0)
    for x in (1.6, 15.4):
        k.box(x - 1.1, x + 1.1, 3.5, 3.6, 0, 0.6, WHITE, "concrete"); bars(k, x - 1.1, x + 1.1, 3.6, 4.5, 0.58, NEGRO, 0.13); k.box(x - 1.1, x + 1.1, 4.46, 4.52, 0.55, 0.61, NEGRO, "metal")
    for a, b in ((0, 3.6), (13.4, w)):
        k.box(a, b, 6.4, 6.9, -0.6, 0.15, "#f1f0ed", "plaster")
    k.face([[3.6, 5.6, 0.7], [13.4, 5.6, 0.7], [13.4, 6.6, -2], [3.6, 6.6, -2]], TILE, "roof_tiles")
    for x in (3.7, 8.35, 13.0):                          # porche con dos arcos
        k.box(x, x + 0.4, 0, 2.9, 0, 1.6, "#f1f0ed", "plaster", True)
    for a in (4.1, 8.75):
        n = 8; k.prof([(a, 3.3), (a, 2.0)] + [(a + 2.12 - 2.12 * math.cos(math.pi * i / n), 2.0 + 0.8 * math.sin(math.pi * i / n)) for i in range(1, n)] + [(a + 4.25, 2.0), (a + 4.25, 3.3)], 1.3, 1.6, "#f1f0ed", "plaster")
        k.box(a + 0.4, a + 1.5, 0.05, 2.2, 0, 0.06, "#4a3428", "door")
    k.box(3.7, 13.4, 3.3, 3.5, 0, 1.7, "#f1f0ed", "plaster")
    f = q.ejer("E", -62, -45)[2]
    for a, b in ((0, 4.6), (12.4, 17)):
        murete(f, a, b, 0.9)
    seto(f, 12.6, 16.8, -0.5, 1.6); bars(f, 4.8, 12.2, 0.05, 1.6, -0.1, NEGRO, 0.16); f.box(4.6, 12.4, 1.55, 1.62, -0.13, -0.07, NEGRO, "metal"); f.hit(4.6, 12.4, 0, 1.6, -0.15, -0.05); f.box(8.1, 8.9, 0, 1.5, -0.4, 0, WHITE, "plaster", True)
    k = q.lotr("riv_e2", "E", -74, -62.6, 9, 3.2, "#d9d4c8", vid(11.4, "WDWG", 2.4, 0.9, WHITE, 0.5), 1.4); hip(k, -0.4, 11.8, -9.4, 0.6, 3.15, 5.0, 3.6)
    k = q.lotr("riv_e3", "E", -84.4, -74.4, 9, 3.1, "#e9e4d8", vid(10, "WDW", 2.4, 0.9, WHITE, 0.6), 2.0); hip(k, -0.4, 10.4, -9.4, 0.6, 3.05, 4.8, 3.6)
    # local rosa, Prevención Salud y el de carbón y leña (t más chico = más cerca de Alsina, a la izquierda)
    rs = "#e8b4b0"
    k = q.lotr("riv_rosa", "E", -104, -99.6, 9, 5.4, rs, [P(0.5, 3.9, 3.0, 4.9, "#d9a49c", "glass", 2)] + vid(4.4, "VP", 2.6, 0.3, rs))
    k = q.lotr("riv_salud", "E", -99.6, -92.4, 10, 5.8, "#e4e7ea", [C(4.6, 4.3, "cen_prevencion", 4.4, 0.06, 2.6)] + vid(7.2, "VPV", 2.6, 0.3, "#c9ccd0"))
    k = q.lotr("riv_lena", "E", -92.4, -84.6, 10, 3.6, "#d9d7d0", fascia(7.8, "#dcdad2", 2.6, 3.6, "cen_lena", 4.4, 1.2) + [P(0.4, 3.4, 0.05, 2.4, "#4a4d50", "glass", 2), P(4.2, 7.4, 0.05, 2.5, "#e0b02c")])
    q.arbol(104.0, -97, "jacaranda"); q.arbol(104.0, -101.5, "jacaranda"); q.arbol(104.1, -70, "street"); q.arbol(104.1, -38, "street")
    # vereda oeste: x corre de la avenida hacia Alsina
    f = q.ejer("O", -46, -21)[2]                         # Casona Majó
    for a, b in ((0.2, 8.6), (15.8, 25)):
        cerco(f, a, b, 0, 1.1, PIEDRA, "piedra", 2.0, "#4a4d50", 0.18)
    for x in (9.0, 14.9):
        f.box(x - 0.5, x + 0.5, 0, 1.4, -0.7, 0.05, PIEDRA, "piedra", True); f.box(x - 0.42, x + 0.42, 1.4, 2.4, -0.6, -0.05, "#33353a")
    bars(f, 9.6, 14.4, 0.08, 2.1, -0.3, "#5a5d62", 0.18); f.box(9.6, 14.4, 1.8, 1.86, -0.33, -0.27, "#5a5d62", "metal"); f.hit(9.5, 14.4, 0, 2.1, -0.35, -0.25)
    f.box(6.4, 6.6, 0, 2.2, -0.9, -0.7, "#33353a", "metal"); f.calco(6.6, 3.4, -0.65, "cen_majo", 2.8, luz=0.5); f.calco(6.6, 3.4, -0.7, "cen_majo", 2.8, back=True)
    k = q.lotr("majo", "O", -44, -26, 10, 3.4, "#f1efea", glass(1, 4, 0.8, 2.5, 3, "#6b4a35") + [P(7.6, 9.4, 0.05, 2.5, "#6b4a35", "door", 2)] + glass(11.5, 16.5, 0.8, 2.5, 4, "#6b4a35"), 11.0)
    k.face([[-0.4, 2.9, 2.8], [18.4, 2.9, 2.8], [17.4, 4.6, -3], [0.6, 4.6, -3]], TILE, "roof_tiles"); k.box(4, 12, 3.4, 6.2, -9, -2.4, "#f1efea", "plaster"); hip(k, 3.5, 12.5, -9.5, -1.9, 6.2, 7.6, 3.0); k.box(5.2, 6.4, 4.8, 5.8, -2.4, -2.35, "#7f8f9a", "glass"); k.box(9.2, 10.4, 4.8, 5.8, -2.4, -2.35, "#7f8f9a", "glass")
    for x in (0.2, 4.6, 9.8, 13.6, 17.8):
        k.box(x - 0.18, x + 0.18, 0, 2.95, 2.3, 2.66, WHITE, "plaster", True)
    for s, t in ((90, -28), (89.5, -32), (89.5, -39), (90.5, -43.5)):
        q.arbol(s, t, "pindo")
    q.arbol(87, -24, "cedro")
    k = q.lotr("grafica", "O", -63, -47, 9, 3.4, "#f3f2ee", [B(0, 16, 3.3, 3.5, 0, 0.35, "#b3322c"), B(3.3, 3.45, 0.4, 3.3, 0, 0.1, "#b3322c", "metal"), B(6.0, 10.2, 2.1, 3.8, 0.05, 0.12, "#1b1c1f"), C(8.1, 2.95, "cen_grafica", 4.1, 0.15)] + glass(0.8, 3.0, 1.1, 2.1, 2, WHITE) + glass(3.8, 7.0, 1.1, 2.1, 3, WHITE) + [P(7.6, 8.7, 0.05, 2.05, "#d9d8d2", "door")] + glass(9.2, 12.4, 1.1, 2.1, 3, WHITE), 3.4)
    f = q.ejer("O", -63.4, -46.4)[2]; cerco(f, 0, 7.6, 0, 0.8, PIEDRA, "piedra", 1.8, "#8f9296", 0.17); cerco(f, 9.4, 17, 0, 0.8, PIEDRA, "piedra", 1.8, "#8f9296", 0.17); q.arbol(91.5, -62, "cedro")
    k = q.lotr("riv_o2", "O", -75, -64, 9, 3.2, "#e4dccb", vid(11, "WDW", 2.4, 0.9, WHITE, 0.8), 2.0); hip(k, -0.4, 11.4, -9.4, 0.6, 3.15, 5.0, 3.6)
    k = q.lotr("riv_o3", "O", -87, -76, 9, 3.2, "#cfd6d2", vid(11, "GDW", 2.4, 0.9, WHITE, 0.6), 1.4); hip(k, -0.4, 11.4, -9.4, 0.6, 3.15, 4.9, 3.6)
    # última referencia: vivienda baja blanca con tejas, en la esquina de Alsina
    k = q.lotr("riv_final", "O", -102, -89.5, 8, 2.9, "#f3f2ee", glass(1, 4.4, 0.7, 2.3, 3, WHITE) + [P(5.6, 6.6, 0.05, 2.2, "#6b4a35", "door")] + glass(8, 11.4, 0.7, 2.3, 3, WHITE), 3.6)
    k.face([[-0.5, 2.7, 1.3], [13, 2.7, 1.3], [13, 3.8, -3], [-0.5, 3.8, -3]], TILE, "roof_tiles"); k.box(5.5, 10.5, 2.9, 5.2, -7, -3, "#f3f2ee", "plaster"); k.box(8.5, 9.6, 5.2, 6.1, -6, -5, "#b5674c", "brick")
    f = q.ejer("O", -103.4, -88.5)[2]; murete(f, 0, 9.4, 0.7); bars(f, 9.8, 14.9, 0.05, 1.8, -0.1, NEGRO, 0.2); f.box(9.6, 14.9, 1.75, 1.82, -0.13, -0.07, NEGRO, "metal"); f.hit(9.6, 14.9, 0, 1.8, -0.15, -0.05)
    for s, t, ty in ((92, -91, "bush"), (91.8, -94.5, "jacaranda"), (91.5, -100, "round"), (92, -102.6, "bush"), (95.6, -80, "street"), (95.6, -52, "street")):
        q.arbol(s, t, ty)
    ss = [-24, -50, -77, -103]
    for a, b in zip(ss, ss[1:] + [None]):
        o = Obra(G(104.6, a), (U[1], -U[0]), q.bag)
        poste(o, 0, 0)
        if b:
            for z in (-0.8, 0.0, 0.8):
                o.box(0, a - b, 7.6, 7.625, z - 0.012, z + 0.012, "#26272a")
        o.luz(4, 6.5, -3, 18, "#ffd9a0", 1.4, 0.0)
    o = q.ejer("O", -20, -17, -0.9)[2]; o.cyl(1, 0, 0.6, 0.05, 2.6, "#e0a82c", "metal"); o.calco(1, 2.6, 0.67, "cen_noentre", 0.7)


def armar(q: Centro) -> None:
    for f in (_balbin, _c0, _c1, _c2, _c3, _veleta, _cordiez, _c4, _c5, _c6, _c7):
        f(q)
