"""Vereda sur del centro (ver obras_centro.py). x corre al revés que en la norte: de Yrigoyen hacia Balbín, izquierda a derecha de quien mira."""
from __future__ import annotations

import math

from obras import STEEL, WHITE
from obras_centro import (G, PIEDRA, S, TILE, YAW, Centro, alto, cajones, casa, cerco, costado, fascia, mesa, pizarra, sombrilla, vid)
from obras_goycochea import maceta, murete, parada, seto
from obras_yrigoyen import B, C, P, awning, bar, bars, glass, hip

NEGRO = "#1d1e21"
SUELO = [(43, 61.8, S - 0.2, 18, "concrete"), (249, 250, S, 24, "concrete"), (344, 356.8, S - 0.2, 14.5, "gravel"), (340, 344, S - 0.2, 26, "gravel"), (605, 620, S - 0.2, 19, "ladrillo"), (645, 660, S - 0.2, 30, "concrete"),
         (660, 691.6, S - 0.2, 24, "concrete"), (521, 541, S - 0.2, 13, "lajas"), (270, 272.5, S, 26, "lajas"), (541, 549, S - 0.2, 14, "concrete"), (82.5, 84.5, S, 17.5, "concrete")]
AUTOS = [[list(G(47, 14.3)), list(G(59.5, 14.3)), 4, YAW + 90], [list(G(649.5, 17)), list(G(649.5, 25)), 1, YAW + 90], [list(G(662.5, 14)), list(G(671, 14)), 3, YAW + 90]]


def _balbin(q: Centro) -> None:
    """Es Fresh: ladrillo con remates curvos, aleros de teja y entrada en la esquina."""
    br, w, d, pi = "#b0684e", 20.6, 13.0, "#8a6a55"
    k = q.lote("fresh", -27.6, -7, S + 0.2, d, 3.9, br, [B(0, w, 0, 0.9, 0, 0.15, pi, "piedra")] + [e for i in range(5) for e in glass(5.6 + i * 3.0, 7.6 + i * 3.0, 0.95, 2.4, 2, "#4a3428")] + [P(1.4, 3.8, 0.05, 2.5, "#2f2320", "door", 2), C(2.6, 4.35, "cen_fresh", 2.6, 0.12), C(4.7, 1.8, "cen_ofertas", 0.9, 0.1)], material="ladrillo")
    f = k.side((0, -d), (0, 0)); f.box(0, d, 0, 0.9, 0, 0.12, pi, "piedra")
    for i in range(3):
        f.box(1.2 + i * 3.1, 3.2 + i * 3.1, 0.95, 2.4, 0, 0.05, "#7f8f9a", "glass")
    f.box(10.4, 12.2, 0.05, 2.5, 0, 0.06, "#2f2320", "door"); f.calco(11.0, 4.35, 0.12, "cen_fresh", 2.6, luz=0.6)
    remate = lambda a: [(a - 2.4, 3.9), (a + 2.4, 3.9), (a + 2.4, 4.4), (a + 1.7, 4.4), (a + 1.6, 4.8), (a + 0.8, 5.15), (a, 5.25), (a - 0.8, 5.15), (a - 1.6, 4.8), (a - 1.7, 4.4), (a - 2.4, 4.4)]
    k.prof(remate(2.6), -0.3, 0.1, br, "brick"); k.prof(remate(16.6), -0.3, 0.1, br, "brick"); f.prof(remate(10.6), -0.3, 0.1, br, "brick")
    for o, ln in ((k, w), (f, d)):                       # almenas bajas y alero de teja
        for i in range(int(ln / 1.7)):
            o.box(i * 1.7, i * 1.7 + 0.85, 3.9, 4.25, -0.3, 0.05, br, "brick")
    k.face([[5.2, 2.6, 1.3], [w, 2.6, 1.3], [w, 3.15, 0], [5.2, 3.15, 0]], TILE, "roof_tiles"); f.face([[0, 2.6, 1.3], [8.4, 2.6, 1.3], [8.4, 3.15, 0], [0, 3.15, 0]], TILE, "roof_tiles")
    for x in (5.4, 10.4, 15.4, 20.3):
        k.box(x - 0.15, x + 0.15, 0, 2.6, 0.95, 1.25, pi, "piedra", True)


def _c0(q: Centro) -> None:
    bl = "#3f7fc0"
    k = q.lote("kiosco0", 7.5, 13, S, 7, 3.0, "#f1f0ec", [B(0, 5.5, 2.6, 3.0, 0, 0.35, "#e4e2dc"), P(0.4, 1.8, 0.05, 2.2, "#9aa3a8", "door")] + glass(2.6, 4.9, 0.05, 2.3, 2)); k.box(3.0, 3.8, 0.4, 1.6, 0.12, 0.3, "#d9467c"); costado(k, (5.5, 0), (5.5, -7), None, vano=((1.0, 3.0),))
    k = q.lote("casa_azulada", 13, 19, S, 9, 3.4, "#e9ebec", glass(3.8, 5.4, 0.8, 2.4, 2, bl) + [P(1.8, 2.8, 0.05, 2.5, bl, "door"), P(0.3, 1.5, 0.05, 2.2, "#2b2d30", "slats")])
    k = q.lote("toldo_azul", 19, 26.5, S, 9, 3.5, "#d9d7d0", vid(7.5, "VPV", 2.4, 0.6, bl)); k.face([[-0.1, 2.75, 2.2], [7.6, 2.75, 2.2], [7.6, 3.4, 0], [-0.1, 3.4, 0]], "#6b6f72", "corrugated"); k.box(-0.1, 7.6, 2.6, 2.8, 2.15, 2.25, "#2f6fc0")
    for x in (0.1, 3.7, 7.4):
        k.box(x - 0.05, x + 0.05, 0, 2.7, 2.1, 2.2, "#2f6fc0", "metal", True)
    k = q.lote("bazar", 26.5, 34.8, S, 10, 3.7, "#2a5f7c", [B(0, 8.3, 2.6, 3.7, 0, 0.3, "#24566f"), C(6.9, 2.1, "cen_super", 1.4, 0.12)] + vid(8.3, "PVPV", 2.5, 0.5, "#2f6f8c"))
    k = q.lote("polo", 34.8, 43.2, S, 10, 3.9, "#f3f3f0", [B(0, 8.4, 2.6, 3.5, 0, 0.1, "#f6f6f3"), C(4.2, 3.05, "cen_polo", 5.6, 0.13)] + vid(8.4, ".VPV.", 2.45, 0.3, STEEL) + [C(5.9, 1.35, "cen_polo_v", 1.05, 0.14)]); k.box(2.6, 5.6, 3.9, 5.4, -4, -2, "#f3f3f0", "plaster"); k.rail(5.4, 7.6, 0, 1.6, "#8d9297", 0.9, 1.1)
    # edificio de ladrillo y vidrio, retirado, con piso alto vidriado oscuro
    w = 17.6
    k = q.lote("ladrillo56", 44, 61.6, S + 7, 13, 4.6, "#b5653f", [B(0, w, 2.9, 4.6, 0, 1.6, "#b5653f", "brick")] + vid(w, "VPVVPVV", 2.8, 0.1) + [C(5.6, 1.5, "cen_odonto", 1.5, 0.14)], material="ladrillo")
    for a, b in ((0.6, w - 0.6),):
        k.box(a, b, 4.6, 7.6, -12, -2.2, "#33383d", "glass"); k.box(a - 0.1, b + 0.1, 7.2, 7.8, -12.2, -2.0, "#2b2d30"); k.rail(0.2, w - 0.2, 4.6, 1.4, "#3a3c40", 0.9, 1.5, False)
        for i in range(9):
            x = a + (b - a) * i / 8
            k.box(x - 0.04, x + 0.04, 4.6, 7.3, -2.2, -2.12, "#1f2123", "metal")
    for i in range(6):
        k.box(0.3 + i * 2.9, 0.36 + i * 2.9, 0.0, 0.03, 1.0, 6.0, "#e9e7e1")
    # valla publicitaria y parada
    k = q.eje(62, 73, S)[2]; k.box(0, 11, 0, 2.6, -0.3, -0.1, "#c4242c", "metal", True)
    for x in (2.8, 8.2):
        k.calco(x, 1.4, -0.07, "cen_valla", 5.2, 2.1)
    k = q.eje(63, 70, 8.1)[2]; parada(k, 1.0, 0.0)
    # casona blanca: tres arcos, balcón de madera y tejas
    k = casa(q, "arcos", 76, 91, S + 6.5, 6.0, "#f3f2ee", "WW", 10, 1.9, TILE)
    k.box(1.5, 10.5, 0, 3.0, 0, 2.4, "#f3f2ee", "plaster", True)
    for x in (2.1, 5.0, 7.9):
        k.prof([(x, 0.05), (x + 2.0, 0.05), (x + 2.0, 1.7)] + [(x + 1 + math.cos(math.pi * i / 8), 1.7 + 0.85 * math.sin(math.pi * i / 8)) for i in range(1, 8)] + [(x, 1.7)], 2.38, 2.43, "#4a4038")
    k.box(3.2, 8.8, 3.0, 3.15, 0, 2.6, "#8a4a3a", "slats"); bars(k, 3.2, 8.8, 3.15, 4.0, 2.5, "#9a4a3a", 0.28, 0.05); k.box(3.2, 8.8, 3.95, 4.05, 2.45, 2.55, "#9a4a3a", "slats")
    for x in (4.0, 6.8, 12.0):
        k.box(x, x + 1.2, 3.3, 5.3, 0, 0.06, "#8a3f34", "door")
    k.prof([(10.5, 0), (14.6, 0), (14.6, 1.2), (13.6, 3.0), (12.6, 3.6), (10.5, 3.6)], 1.8, 2.3, "#f3f2ee", "plaster")
    f = q.eje(73.4, 94, S)[2]; f.box(2.4, 2.9, 0, 0.9, 0.5, 1.0, "#26282b", "metal")
    for s, t in ((78, 14.5), (86, 14.2)):
        q.arbol(s, t, "bush")
    q.arbol(92, 20, "palm"); q.arbol(74.5, 21, "street")


def _c1(q: Centro) -> None:
    vi = "#5a3470"
    k = q.lote("roberts", 106.3, 116, S, 10, 3.7, vi, [B(0, 9.7, 0, 0.7, 0, 0.12, "#8a7a68", "piedra")] + vid(9.7, "VVP", 2.6, 0.75, "#7a4a94")); k.box(5.0, 9.75, 3.3, 5.1, -0.2, 0.12, "#26262b"); k.calco(7.4, 4.2, 0.14, "cen_roberts", 4.4, luz=0.4)
    f = costado(k, (9.7, 0), (9.7, -10), None, vano=((2.6, 5.4),)); f.box(0, 10, 0, 0.7, 0, 0.1, "#8a7a68", "piedra"); f.box(0, 4.4, 3.3, 5.1, -0.1, 0.12, "#26262b"); f.calco(2.2, 4.2, 0.14, "cen_roberts", 4.2, luz=0.4)
    for i, (a, b, c, p) in enumerate(((116, 120.4, "#3a3634", "DV"), (120.4, 125.2, "#e9e7e2", "VP"))):
        k = q.lote(f"tejitas{i}", a, b, S, 9, 3.2, c, vid(b - a, p, 2.4)); k.face([[-0.05, 3.0, 0.7], [b - a + 0.05, 3.0, 0.7], [b - a + 0.05, 3.7, -1.2], [-0.05, 3.7, -1.2]], TILE, "roof_tiles"); pizarra(k, 1.0, 0.9, "cen_piz", 0.6, 0.95)
    q.lote("comida_am", 125.2, 129, S, 9, 3.2, "#e0a82c", fascia(3.8, "#e8c65a", 2.4, 3.3, "cen_comidas2", 3.5, 0.3) + vid(3.8, "PV", 2.3, 0.8, "#c98a1c"))
    k = q.lote("goyco", 129, 134, S, 9, 3.4, "#c4242c", fascia(5, "#c4242c", 2.4, 3.6, "cen_goyco", 4.3, 0.35) + [awning(0.2, 4.8, 2.4, "#d8505a", out=0.8)] + vid(5, "PV", 2.2, 0.8, "#c4242c")); k.box(0.4, 1.8, 0.3, 0.5, 2.0, 2.6, "#c4242c"); k.box(0.4, 1.8, 0.5, 1.1, 2.0, 2.06, "#c4242c", "slats")
    # escuela: frente amarillo largo con molduras blancas y ventanas con rejas
    am, w = "#ead58a", 29.0
    det = [B(0, w, 5.2, 5.5, 0, 0.35, "#f1ead2", "plaster"), B(0, w, 4.4, 4.55, 0, 0.12, "#f1ead2"), B(0, w, 0, 0.7, 0, 0.08, "#d9c27a")]
    for i in range(10):
        x = 1.6 + i * 2.87
        if i == 5:
            det += [P(x - 0.65, x + 0.65, 0.05, 2.9, "#4a3428", "door", 2), B(x - 0.95, x + 0.95, 3.0, 3.2, 0, 0.15, WHITE)]
        else:
            det += [B(x - 0.85, x - 0.65, 1.0, 3.9, 0, 0.12, WHITE), B(x + 0.65, x + 0.85, 1.0, 3.9, 0, 0.12, WHITE), B(x - 0.95, x + 0.95, 3.9, 4.1, 0, 0.18, WHITE), B(x - 0.9, x + 0.9, 0.95, 1.1, 0, 0.18, WHITE), P(x - 0.65, x + 0.65, 1.1, 2.9, "#7f9a98", "glass", 1), P(x - 0.65, x + 0.65, 2.5, 2.9, "#d98a3c", "slats", 1, 0.06)]
    k = q.lote("escuela", 134, 163, S, 12, 5.5, am, det)
    for i in range(10):
        if i != 5:
            bars(k, 0.95 + i * 2.87, 2.25 + i * 2.87, 1.1, 2.9, 0.16, "#e9e7e1", 0.19)
    for a, b in ((1.5, 12.5), (17.5, 27.5)):
        k.rail(a, b, 0, 4.0, "#e0b02c", 0.95, 0.5)
    q.lote("muffins", 163, 170, S, 9, 3.9, "#d9cfc4", [B(0, 7, 2.6, 3.2, 0, 0.3, "#b7ab9c"), C(3.5, 2.9, "cen_muffins", 3.2, 0.33), B(0, 7, 2.5, 2.6, 0, 0.35, "#c4623c"), C(1.7, 1.7, "cen_muffins2", 1.4, 0.13), C(5.4, 1.7, "cen_muffins2", 1.4, 0.13)] + vid(7, "VPV", 2.4, 0.5, "#a5684c"))
    k = q.eje(163, 170, 8.4)[2]; k.box(3.2, 5.2, 0.42, 0.52, -0.2, 0.2, "#c9c3b6", "concrete", True); k.box(3.5, 3.7, 0, 0.42, -0.15, 0.15, "#b9b3a6", "concrete"); k.box(4.7, 4.9, 0, 0.42, -0.15, 0.15, "#b9b3a6", "concrete")
    mo = "#33296e"
    k = q.lote("sarmiento2", 171, 186, S + 2.4, 11, 5.6, "#f1f1ee", [B(0, 15, 4.4, 4.6, 0, 0.1, "#e1e1dc"), P(1, 14, 3.9, 5.0, "#9ab0bd", "glass", 6)] + vid(15, "VVPVV", 2.6, 0.4))
    k.box(0, 15, 2.7, 3.95, 0, 1.8, mo); k.calco(7.5, 3.35, 1.83, "cen_sarmiento2", 14.8, luz=0.6); q.lote("tapia1", 170, 171, S, 6, 3.2, "#c9bfb2")
    for x in (0.2, 14.8):
        k.box(x - 0.2, x + 0.2, 0, 5.6, 0, 1.6, "#f1f1ee", "plaster", True)
    k = q.lote("panaderia", 186, 191.6, S + 1.4, 10, 4.4, "#ece9e2", vid(5.6, "VP", 2.5, 0.5)); k.box(0, 5.6, 2.7, 3.5, 0, 1.2, "#33343a"); k.calco(2.8, 3.1, 1.23, "cen_panaderia", 3.1, luz=0.5); k.box(0, 5.6, 3.5, 4.4, 0, 1.0, "#ece9e2", "plaster")
    f = k.side((0, -10), (0, 0)); f.box(0.6, 9, 0.3, 3.4, 0, 0.05, "#a9aeb0", "slats"); k.box(0.05, 0.45, 0, 2.7, 0.8, 1.2, "#ece9e2", "plaster", True)


def _c2(q: Centro) -> None:
    k = q.eje(203.6, 206.4, 8.2)[2]                      # kiosco verde de la vereda
    k.box(0.2, 2.4, 0.1, 2.5, -1.4, 0, "#2f5a45", "metal", True); k.box(0, 2.6, 2.5, 2.7, -1.6, 0.4, "#24483a"); k.box(0.4, 2.2, 1.0, 2.1, 0, 0.04, "#d9d6cc"); k.calco(1.3, 2.32, 0.05, "cen_revistas", 1.9)
    q.lote("mascotas", 204.2, 211.2, S, 9, 3.9, "#3a2a5c", fascia(7, "#4a2a80", 2.5, 4.6, "cen_mascotas", 4.1, 0.3) + vid(7, "VPV", 2.4, 0.4))
    k = q.lote("ofertas1001", 211.2, 219, S, 9, 3.2, "#f1efe9", [B(3.0, 7.0, 2.2, 3.1, 0.05, 0.15, "#2a5fae"), C(5.0, 2.65, "cen_1001", 3.9, 0.18), B(0, 7.8, 0, 0.6, 0, 0.1, PIEDRA, "piedra"), P(0.9, 2.0, 0.05, 2.3, "#8a8d90", "door")] + glass(3.2, 6.8, 0.6, 2.15, 3)); k.face([[-0.2, 3.1, 0.8], [8, 3.1, 0.8], [8, 4.8, -3.6], [-0.2, 4.8, -3.6]], "#c98a70", "roof_tiles"); k.face([[8, 3.1, -8.4], [-0.2, 3.1, -8.4], [-0.2, 4.8, -3.6], [8, 4.8, -3.6]], "#c98a70", "roof_tiles")
    k = q.lote("animales", 219, 228, S, 9, 3.4, "#d9d6cc", [B(0, 9, 2.4, 2.6, 0, 1.4, "#8d9297", "corrugated")] + vid(9, "VPVV", 2.3, 0.5)); k.box(0.2, 8.8, 2.7, 4.5, 0.1, 0.3, "#e6e3d8"); k.calco(4.5, 3.6, 0.33, "cen_animales", 8.5, luz=0.3); pizarra(k, 1.2, 1.4, "cen_ofertas", 0.8, 1.1)
    k = q.lote("kimetsu", 228, 236.4, S, 9, 3.6, "#1f1c1f", fascia(8.4, "#1f1c1f", 2.7, 4.2, "cen_kimetsu", 6.1, 0.35) + vid(8.4, "PVV", 2.6, 0.6)); k.face([[0, 2.55, 1.4], [8.4, 2.55, 1.4], [8.4, 2.75, 0.3], [0, 2.75, 0.3]], "#a9aeb0", "corrugated")
    k = q.lote("jugueteria", 236.4, 242.6, S, 9, 3.6, "#d9582c", [B(0, 3.1, 2.6, 3.9, 0, 0.3, "#d8432c"), B(3.1, 6.2, 2.6, 3.9, 0, 0.3, "#e0562c"), C(1.55, 3.25, "cen_jugue", 2.95, 0.33), C(4.65, 3.25, "cen_precios", 2.95, 0.33)] + vid(6.2, "VPV", 2.5, 0.4, "#c4242c"))
    for i, c in enumerate(("#d94f8a", "#2f6fc0", "#4fb848", "#f39a1f", "#7a4bb0")):
        k.ball(0.6 + i * 1.2, 1.9, 0.35, 0.2, c)
    k = q.lote("celular", 242.6, 249, S + 1.6, 8, 3.3, "#c9886c", [C(3.2, 3.1, "cen_celular", 4.1, 0.2), B(1.1, 5.3, 2.55, 3.65, 0, 0.17, "#26282c")] + vid(6.4, "VPV", 2.3, 0.5))
    k.face([[-0.1, 2.6, 1.7], [6.5, 2.6, 1.7], [6.5, 3.5, -1.5], [-0.1, 3.5, -1.5]], TILE, "roof_tiles")
    k.box(1.1, 5.3, 2.7, 3.85, 1.55, 1.7, "#26282c"); k.calco(3.2, 3.28, 1.73, "cen_celular", 4.1, luz=0.4)
    for x in (0.0, 3.0, 6.0):
        k.box(x, x + 0.4, 0, 2.6, 1.2, 1.6, PIEDRA, "piedra", True)
    pizarra(k, 1.6, 2.4, "cen_piz", 0.7, 1.0)
    # segundo acceso del predio de piedra: portón verde abierto a la calle sin nombre
    k = q.eje(249.2, 261.2, S)[2]
    for x in (0.4, 10.6):
        k.box(x, x + 1.2, 0, 1.7, -0.9, 0, PIEDRA, "piedra", True)
    for a, b in ((0.4, 0.5), (11.7, 11.8)):
        r = k.side((a, -4.4), (a, -0.9)) if a < 2 else k.side((b, -0.9), (b, -4.4)); bars(r, 0, 3.4, 0.1, 1.9, 0, "#2f6a4a", 0.17); r.box(0, 3.4, 1.85, 1.92, -0.03, 0.03, "#2f6a4a", "metal"); r.hit(0, 3.4, 0, 1.9, -0.06, 0.06)


def _predio(q: Centro) -> None:
    """Predio de piedra (sin nombre comprobado): muro con reja, arco, torres y torreón blanco."""
    pd, ver = PIEDRA, "#2f5a45"
    f = q.eje(261.4, 293.4, S)[2]                        # x = 293.4 - s
    for a, b in ((0, 14.4), (23.2, 32)):
        cerco(f, a, b, 0, 0.85, pd, "piedra", 1.9, ver, 0.18); f.box(a, b, 0.92, 1.02, -0.3, 0.05, "#a5604a", "brick")
    r = f.side((0.1, -20), (0.1, 0)); cerco(r, 0, 20, 0, 0.85, pd, "piedra", 1.9, ver, 0.2)
    # arco: dos machones y un anillo de dovelas
    for a, b in ((14.4, 16.6), (21.0, 23.2)):
        f.box(a, b, 0, 1.7, -0.7, 0.1, pd, "piedra", True)
    n = 9
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        pt = lambda a, rr: (18.8 - rr * math.cos(a), 1.2 + rr * 0.95 * math.sin(a))
        f.prof([pt(a0, 2.2), pt(a0, 3.1), pt(a1, 3.1), pt(a1, 2.2)], -0.65, 0.05, pd, "piedra")
    for x, s in ((16.6, 1), (21.0, -1)):
        g = f.side((x, -2.3), (x, -0.4)) if s > 0 else f.side((x, -0.4), (x, -2.3)); bars(g, 0, 1.9, 0.1, 1.9, 0, "#26352c", 0.16); g.hit(0, 1.9, 0, 1.9, -0.05, 0.05)
    # torres de piedra con sombrero de teja y torreón blanco
    for x, z, h in ((6.0, -8, 7.2), (13.6, -5.5, 6.0), (24.6, -9, 7.6)):
        f.box(x - 0.8, x + 0.8, 0, h, z - 0.8, z + 0.8, pd, "piedra", True); hip(f, x - 1, x + 1, z - 1, z + 1, h, h + 0.6, 0.9)
    f.cyl(9.6, 0, -15.5, 1.7, 4.4, "#f1efe9", "plaster"); f.cyl(9.6, 4.4, -15.5, 2.0, 0.35, TILE, "roof_tiles"); f.cyl(9.6, 4.75, -15.5, 1.5, 1.0, "#f1efe9", "plaster"); f.cyl(9.6, 5.75, -15.5, 1.8, 0.35, TILE, "roof_tiles"); f.hit(8.2, 11.0, 0, 4, -16.9, -14.1)
    k = q.lote("predio_casa", 263, 279, S + 13, 5, 2.9, "#e4d9c8", vid(16, "WWDWW", 2.4, 0.9, WHITE, 0.8)); hip(k, -0.4, 16.4, -5.4, 0.6, 2.85, 4.4, 2.6)
    # cartel institucional de la esquina, sin texto legible
    for x in (1.6, 4.4):
        f.box(x - 0.05, x + 0.05, 0, 3.0, -1.6, -1.5, STEEL, "metal")
    f.box(1.4, 4.6, 1.6, 3.3, -1.55, -1.45, "#eef0ee"); f.box(1.6, 4.4, 2.9, 3.15, -1.45, -1.43, "#6fa8c8")
    for i in range(3):
        f.box(1.7, 4.2 - i * 0.4, 2.6 - i * 0.28, 2.68 - i * 0.28, -1.45, -1.43, "#8a9296")
    for s, t, ty in ((290, 15, "cedro"), (286, 18, "palm"), (282, 14, "round"), (269.5, 14, "round"), (268, 21.5, "palm"), (264.5, 16, "pine"), (263.2, 20, "pine"), (290.5, 23, "tipa"), (274, 13, "bush"), (281, 12.6, "bush")):
        q.arbol(s, t, ty)


def _c3(q: Centro) -> None:
    w = 8.0
    k = q.lote("gabos", 305.6, 313.6, S, 9, 3.0, "#cfc0a4", [B(0, w, 0, 0.6, 0, 0.1, PIEDRA, "piedra")] + glass(0.6, 3.6, 0.6, 2.4, 2, "#7fae5a") + [P(3.9, 4.8, 0.05, 2.4, "#8a8d90", "slats")] + glass(5.1, 7.6, 0.6, 2.4, 2, "#7fae5a"), material="piedra")
    k.face([[-0.3, 2.8, 0.7], [w + 0.3, 2.8, 0.7], [w + 0.3, 4.6, -4], [-0.3, 4.6, -4]], TILE, "roof_tiles"); k.face([[w + 0.3, 2.8, -9.3], [-0.3, 2.8, -9.3], [-0.3, 4.6, -4], [w + 0.3, 4.6, -4]], TILE, "roof_tiles")
    k.box(0.4, 3.3, 2.55, 3.95, 0.7, 0.85, "#e4e2ae"); k.calco(1.85, 3.25, 0.88, "cen_gabos", 2.85, luz=0.4)
    for i, c in enumerate(("#d8322c", "#2b2c30", "#4fb848", "#e9e6de", "#d8322c")):
        x = 1.0 + (i % 3) * 1.0 + (3.6 if i > 2 else 0)
        k.box(x, x + 0.45, 1.1, 1.8, 0.1, 0.13, c)
    k = q.lote("outlet", 313.6, 320, S, 9, 3.3, "#4a3a34", fascia(6.4, "#e8681e", 2.5, 3.24, "cen_outlet", 6.3, 0.35) + vid(6.4, "PVV", 2.4, 0.4)); k.box(5.7, 6.35, 0.2, 2.3, 0.3, 0.5, "#e8681e"); k.calco(6.02, 1.7, 0.52, "cen_outlet_v", 0.6); k.face([[0, 3.2, 0.3], [6.4, 3.2, 0.3], [6.4, 4.2, -3], [0, 4.2, -3]], TILE, "roof_tiles")
    k = q.lote("comidas", 320, 326, S, 9, 3.2, "#e0dcd2", vid(6, "VPV", 2.4, 0.5)); k.box(0.2, 5.0, 2.7, 4.8, 0.2, 0.4, "#ecebe6"); k.calco(2.6, 3.75, 0.43, "cen_comidas", 4.4, 2.0, 0.3)
    k = q.eje(319.6, 326, 8.0)[2]; parada(k, 0.8, 0.0)
    k = q.lote("blancos3", 326, 335.4, S, 9, 3.6, "#e9ebec", [B(0, 9.4, 2.6, 3.3, 0, 0.9, "#dfe3e6")] + vid(9.4, "VPVVPV", 2.5, 0.3, WHITE))
    for x in (0.1, 4.7, 9.2):
        bar(k, x, 0, x + 0.3, 2.6, 0.85, 0.09, "#8d9297", "metal")
    k = q.lote("credito", 335.4, 340, S, 9, 3.4, "#2a3a68", fascia(4.6, "#1f2a52", 2.5, 4.0, "cen_credito", 3.6, 0.3) + vid(4.6, "VP", 2.4, 0.4)); murete(k, 0.2, 3.4, 0.4, 2.2, "#8a6a4c", "slats"); seto(k, 0.3, 3.3, 1.8, 0.8)
    k = q.eje(340, 344, S)[2]; k.box(0, 0.5, 0, 1.5, -0.4, 0, PIEDRA, "piedra", True)
    rj = "#e02a3a"
    k = q.lote("supervielle", 344.2, 356.8, S + 4.2, 10, 3.3, "#2b2c30", [B(0, 12.6, 2.6, 3.6, 0, 0.6, rj), B(3.3, 9.2, 2.6, 3.6, 0, 0.63, "#eef0f1"), C(6.25, 3.1, "cen_supervielle", 5.6, 0.66)] + vid(12.6, "VVPVV", 2.5, 0.4) + [e for x in (1.6, 3.9, 8.8, 11.0) for e in (P(x - 0.5, x + 0.5, 0.8, 2.0, "#e8743c", "plain", 1, 0.12), P(x - 0.4, x + 0.4, 1.4, 1.9, "#e24a8a", "plain", 1, 0.14))])
    k.box(5.4, 7.2, 0, 0.03, 0, 4.2, "#8f9296", "concrete"); q.arbol(352, 22, "palm"); q.arbol(349.5, 27, "palm"); q.arbol(343, 18, "tipa")
    k = casa(q, "teja360", 357.4, 368.6, S + 4.4, 3.2, "#e9e0c4", "WWDW", 9, 2.0, TILE); f = q.eje(357, 369, S)[2]; cerco(f, 0, 12, 0, 0.4, PIEDRA, "piedra", 0.75, WHITE, 0.25); q.arbol(364, 13, "jacaranda"); q.arbol(359, 13, "bush")
    k = q.lote("chic", 369, 373.6, S, 9, 3.3, "#c4242c", fascia(4.6, "#d94a86", 2.5, 3.5, "cen_chic", 2.7, 0.3) + [C(1.6, 2.2, "cen_todolindo", 1.4, 0.14)] + vid(4.6, "VP", 2.4, 0.3, "#c4242c"))
    # edificio blanco de dos plantas de la esquina Balcarce
    w = 19.4
    det = [e for x in (2.5, 7.4, 12.0, 16.8) for e in glass(x - 1.5, x + 1.5, 4.0, 5.6, 3, WHITE)] + [P(0.6, 4.4, 0.05, 2.5, "#22201f"), P(5.6, 9.2, 0.05, 2.5, "#3a6f60", "glass", 3), P(10.4, 13.4, 0.05, 2.5, "#33353a", "glass", 2), P(15.0, 18.6, 0.05, 2.5, "#d5d9db", "shutter", 2)]
    det += [B(0.2, 4.8, 2.7, 4.25, 0, 0.3, "#8c1f27"), C(2.5, 3.48, "cen_delicious", 3.1, 0.33), B(5.4, 9.4, 2.7, 4.0, 0, 0.3, "#2f8f62"), C(7.4, 3.35, "cen_garabatos", 3.4, 0.33), awning(5.5, 9.3, 2.75, "#e4d9b8", out=0.9), B(10.2, 13.8, 2.7, 3.7, 0, 0.3, "#f3f3f1"), C(12.0, 4.9, "cen_hl", 1.75, 0.16), B(14.6, 19.2, 2.7, 3.6, 0, 0.3, "#2a4f9c")]
    k = q.lote("balcarce", 374, 393.4, S, 12, 6.2, "#f3f3f1", det)
    for a, b in ((0, 5.0), (14.4, 19.4)):
        k.box(a, b, 6.2, 7.0, -5, 0.05, "#f3f3f1", "plaster"); hip(k, a - 0.2, b + 0.2, -5.2, 0.3, 7.0, 7.7, 2.4, "#8d9297", "slats")
    costado(k, (0, -12), (0, 0), None, vano=((4, 7),))
    pizarra(k, 1.2, 0.9, "cen_piz", 0.7, 1.2)


def _c4(q: Centro) -> None:
    ng = "#26272b"
    k = q.lote("mu", 405.6, 417.8, S + 1.4, 11, 4.6, ng, [B(0, 12.2, 3.0, 4.8, 0, 1.3, ng), C(6.1, 3.9, "cen_mu", 9.8, 1.33)] + vid(12.2, "VVPVV", 2.9, 0.2, STEEL)); costado(k, (12.2, 1.3), (12.2, -11), ng, vano=((2, 6), (6.6, 10.6)), y=(3.0, 4.8), h1=2.9)
    for a, b in ((0.3, 5.2), (7.2, 11.9)):
        k.rail(a, b, 0, 1.2, "#c4322c", 0.95, 1.2); k.box(a, b, 0.6, 0.68, 1.17, 1.23, WHITE)
    pizarra(k, 11.6, 2.2, "cen_ofertas", 0.9, 1.6)
    for i, (a, b, c, p) in enumerate(((417.8, 423.6, "#5a463a", "VPV"), (423.6, 430, "#a5402c", "VPV"))):
        k = q.lote(f"comida{i}", a, b, S, 9, 3.3, c, [B(0, b - a, 2.5, 3.3, 0, 0.3, c)] + vid(b - a, p, 2.4, 0.6)); k.face([[0, 2.5, 2.2], [b - a, 2.5, 2.2], [b - a, 2.8, 0], [0, 2.8, 0]], "#a9aca8", "corrugated"); mesa(k, 1.2, 1.2, 0, "#c4322c", "#d9d6cc", "x"); mesa(k, 4.4, 1.2, 0, "#c4322c", "#d9d6cc", "x")
        for x in (0.1, b - a - 0.1):
            k.box(x - 0.04, x + 0.04, 0, 2.55, 2.1, 2.2, "#5a5d62", "metal", True)
    k = q.lote("horno", 430, 436.8, S, 9, 3.4, "#6b5a50", fascia(6.8, "#3d302a", 2.6, 3.3, "cen_horno", 3.4, 0.3) + vid(6.8, "VPV", 2.4, 0.6, "#5a3a28")); k.box(0.2, 6.6, 2.35, 2.5, 0, 1.8, "#5a4030", "slats"); mesa(k, 1.4, 1.2); mesa(k, 5.4, 1.2); pizarra(k, 3.2, 2.0, "cen_piz")
    for x in (0.3, 6.5):
        k.box(x - 0.08, x + 0.08, 0, 2.4, 1.6, 1.76, "#5a4030", "slats", True)
    az = "#2a35a8"
    k = q.lote("sarmiento", 436.8, 447.4, S + 0.8, 10, 4.6, "#f1f1ee", vid(10.6, "VPVV", 2.6, 0.3, STEEL)); k.box(0, 10.6, 2.75, 3.95, 0, 1.4, az); k.calco(5.3, 3.35, 1.43, "cen_sarmiento", 9.6, luz=0.6)
    for x in (0.2, 10.4):
        k.box(x - 0.1, x + 0.1, 0, 2.8, 1.1, 1.3, az, "metal", True)
    k = q.lote("calerfrut", 447.4, 455.8, S, 10, 6.0, "#efeeea", fascia(8.4, "#2f6a35", 2.7, 3.7, "cen_caler", 4.6, 0.6) + alto(8.4, 2, 4.2, 5.3, "#7a4a3a", 1.5) + [P(0.4, 8.0, 0.05, 2.6, "#1f2320")], material="ladrillo"); cajones(k, 0.6, 3.6, 1.1); cajones(k, 5.0, 7.8, 1.1); k.face([[0, 2.55, 1.9], [8.4, 2.55, 1.9], [8.4, 2.75, 0.3], [0, 2.75, 0.3]], "#6b5a30", "corrugated")
    q.lote("everr", 455.8, 462.4, S, 9, 5.4, "#b9a48c", [P(0, 6.6, 0, 3.6, "#5a4a42"), C(3.3, 3.0, "cen_everr", 3.8, 0.1)] + vid(6.6, "VPV", 2.4, 0.3) + alto(6.6, 2, 4.0, 5.0, "#e9e2d4", 1.6))
    k = q.lote("hiltex", 462.4, 476.4, S + 1.2, 12, 4.4, "#eceae6", [B(0, 14, 3.0, 4.5, 0, 0.5, "#4a4442"), C(7, 3.75, "cen_hiltex", 5.6, 0.53)] + vid(14, "VVPVV", 2.9, 0.3, WHITE) + [B(0.4, 13.6, 1.1, 1.4, 0.1, 0.13, "#f1efec"), C(3.4, 1.25, "cen_telas", 5.0, 0.15), C(10.6, 1.25, "cen_telas", 5.0, 0.15)]); q.arbol(468.5, S - 0.2, "tuft")
    # Bar Oviedo / Life Music: dos plantas, ventanal corrido y terraza techada
    w = 15.0
    det = [B(0, w, 3.0, 3.9, 0, 0.5, "#efefec", "plaster"), B(1.6, 13.4, 5.6, 5.9, 0, 0.3, "#efefec", "plaster")] + glass(1.8, 13.2, 4.2, 5.5, 8, WHITE) + [P(3.0, 14.6, 0.05, 2.8, "#2b2623"), P(0.3, 2.2, 0.05, 2.6, "#e0b02c", "door", 1), B(0.1, 2.5, 2.3, 3.0, 0, 0.3, "#d8432c"), C(1.3, 2.65, "cen_life", 1.4, 0.33)]
    k = q.lote("oviedo", 478.2, 493.2, S + 0.2, 11, 6.6, "#ecebe7", det); q.lote("medianera4", 476.4, 478.2, S + 1.2, 8, 3.0, "#d9d6cd")
    k.box(-0.1, 2.0, 3.9, 6.9, -4, 0.7, "#efefec", "plaster"); k.box(0.4, 1.5, 4.5, 6.2, 0.7, 0.74, "#7f8f9a", "glass"); k.calco(1.0, 4.1, 0.78, "cen_sevende", 1.7)
    k.face([[2.8, 2.6, 4.0], [w, 2.6, 4.0], [w, 3.2, 0], [2.8, 3.2, 0]], "#b9b4a4", "corrugated"); k.face([[w, 2.55, 4.0], [2.8, 2.55, 4.0], [2.8, 3.15, 0], [w, 3.15, 0]], "#8f8a7c", "corrugated")
    for x in (2.9, 5.9, 8.9, 11.9, 14.9):
        k.box(x - 0.05, x + 0.05, 0, 2.6, 3.85, 3.95, "#8d9297", "metal", True)
    for x in (4.4, 7.4, 10.4, 13.2):
        mesa(k, x, 1.9, 0, "#e0b02c", "#5a4030", "x")
    k.luz(9, 2.4, 2, 9, "#ffd9a0", 0.9, 0.0, 3.4); costado(k, (0, -11), (0, 0), None, vano=((2, 5), (6, 9)))


def _c5(q: Centro) -> None:
    ng = "#232529"
    k = q.lote("riling", 505.6, 515.2, S, 10, 4.2, "#33363c", fascia(9.6, ng, 2.8, 4.2, "cen_riling", 3.0, 0.4, 7.0) + vid(9.6, "VVPV", 2.6, 0.4)); costado(k, (9.6, 0), (9.6, -10), ng, "cen_riling", 2.6, (2.8, 4.2), ((0.8, 4.2), (5, 9)))
    k = q.lote("mark", 515.2, 521.4, S, 9, 4.0, "#4a4d52", [B(0, 6.2, 2.7, 4.2, 0, 0.4, "#54575c", "corrugated"), C(3.1, 3.45, "cen_mark", 6.0, 0.45)] + vid(6.2, "VPV", 2.5, 0.4)); pizarra(k, 1.0, 1.6, "cen_ofertas", 0.8, 1.2); pizarra(k, 5.2, 1.6, "cen_ofertas", 0.8, 1.2); maceta(k, 2.6, 1.0, "#b9775c"); maceta(k, 4.0, 1.0, "#b9775c")
    # Grido: frente y pérgola azules con mesas
    az = "#1a2fae"
    k = q.lote("grido", 521.4, 530.4, S + 1.6, 9, 4.0, "#eceae6", [B(0, 9, 2.9, 4.2, 0, 0.3, az), C(4.5, 3.55, "cen_grido", 2.05, 0.33)] + vid(9, "VPVV", 2.7, 0.2, az))
    for x in (0.1, 4.5, 8.9):
        k.box(x - 0.06, x + 0.06, 0, 2.7, 3.2, 3.32, az, "metal", True)
    k.box(0, 9, 2.65, 2.77, 3.2, 3.32, az, "metal")
    for i in range(10):
        k.box(0.1 + i * 0.97, 0.18 + i * 0.97, 2.68, 2.76, 0, 3.3, az, "metal")
    for x in (1.4, 4.4, 7.4):
        mesa(k, x, 1.6, 0, az, "#eceae6", "x")
    murete(k, 0.2, 3.4, 0.45, 4.0, WHITE); k.luz(4.5, 2.4, 2, 8, "#cfdcff", 0.8, 0.0, 3.6)
    for i, (a, b, c) in enumerate(((530.4, 535.6, "#2b2c30"), (535.6, 541, "#8c2f2a"))):
        w = b - a
        k = q.lote(f"paneles{i}", a, b, S, 9, 3.5, c, [B(0, w, 2.6, 3.5, 0, 0.3, "#33353a")] + vid(w, "VPV", 2.5, 0.4) + [P(0.3, 1.5, 0.3, 2.3, ("#e0b02c", "#d8432c")[i], "plain", 1, 0.12), P(w - 1.5, w - 0.4, 0.3, 2.3, ("#4fa85a", "#e9e6de")[i], "plain", 1, 0.12)])
    # El Almacén Natural: pórtico negro de listones
    k = q.lote("almacen", 541, 545, S + 0.8, 9, 4.6, ng, [B(0, 4, 2.7, 3.5, 0, 0.3, ng), C(2.0, 3.1, "cen_almacen", 3.3, 0.33)] + vid(4, "VP", 2.5, 0.4)); k = q.eje(541, 548.8, S)[2]
    k.box(-0.0, 7.8, 4.6, 5.5, -0.5, -0.1, ng, "slats"); k.box(0, 0.35, 0, 4.6, -0.5, -0.1, ng, "slats", True); k.box(7.45, 7.8, 0, 5.5, -0.5, -0.1, ng, "slats", True); bars(k, 0.5, 3.6, 0.05, 2.2, -3.2, ng, 0.18); k.hit(0.4, 3.7, 0, 2.2, -3.25, -3.15); k.box(0, 7.8, 5.4, 5.5, -9, -0.1, ng, "metal")
    # Credicoop: tejas a la vista, banda gris con tira de colores
    w = 17.0
    k = q.lote("credicoop", 549.2, 566.2, S + 3.0, 10, 3.2, "#8f9194", vid(w, "VVVPV", 2.4, 0.5, "#6b6e73") + [B(0, w, 2.55, 3.1, 0, 0.5, "#6b6e73"), B(9.0, 14.2, 2.4, 3.2, 0, 0.65, "#3b3f45"), C(11.6, 2.8, "cen_credicoop", 5.0, 0.68)]); hip(k, -0.3, w + 0.3, -10.3, 0.7, 3.15, 5.0, 4.2, "#e08a6a")
    for x in (4.2, 9.6):
        k.prof([(x, 3.9), (x + 2.6, 3.9), (x + 1.3, 5.3)], -4.5, -1.6, "#e08a6a", "roof_tiles")
    k.box(0, w, 0, 0.35, 0, 1.0, "#6b6e73", "concrete", True); k.stairs(11.4, 13.4, 1.7, 1.0, 0.35, 2, "#a9a9a6"); q.arbol(561, S + 1.2, "round")
    # Municipalidad: paredón con el nombre, ala de tejas, jardín en la esquina con escultura y banderas
    be = "#d9c9b0"
    k = q.lote("muni", 568, 585, S + 10, 10, 5.2, be, alto(17, 5, 3.6, 4.6, "#8a4a3a", 1.9) + vid(17, "WWPPWW", 2.6, 0.5, "#6b4a3a", 0.8)); hip(k, -0.4, 17.4, -10.4, 0.7, 5.15, 6.8, 4.2, "#e08a6a"); k.box(5.6, 11.4, 2.75, 3.0, 0, 2.4, "#c9b89c", "concrete"); k.box(5.8, 6.1, 0, 2.75, 2.0, 2.3, be, "plaster", True); k.box(10.9, 11.2, 0, 2.75, 2.0, 2.3, be, "plaster", True)
    f = q.eje(585, 592.6, S)[2]
    f.box(3.6, 4.1, 0, 4.4, -12, -4.4, be, "plaster", True); g = f.side((4.12, -4.4), (4.12, -12)); g.calco(3.8, 2.6, 0.03, "cen_muni", 4.2, luz=0.4); f.box(0.2, 3.6, 0, 4.4, -12, -10.2, be, "plaster", True)
    f.box(-0.0, 0.3, 0, 0.5, -16, -10, "#a5604a", "brick")
    c = f.side((0, -20), (0, -12)); c.box(0, 8, 0, 4.6, -5, 0, be, "plaster", True)
    for i in range(3):
        c.box(0.8 + i * 2.5, 2.2 + i * 2.5, 0.9, 2.1, 0, 0.05, "#5a4636", "glass"); c.box(0.7 + i * 2.5, 2.3 + i * 2.5, 0, 0.9, 0, 0.07, "#a5604a", "brick")
    p = q.eje(566.4, 592.6, S)[2]                        # jardín: 0 = Jujuy
    for i, x in enumerate((10.0, 11.0, 12.0)):
        p.cyl(x, 0, -5.4, 0.04, 6.4, "#e9e7e1", "metal"); p.box(x + 0.04, x + 1.0, 5.4, 6.2, -5.41, -5.39, ("#7fb4e0", "#c4322c", "#f1efe9")[i])
    for i in range(12):                                  # escultura de aros
        a = math.tau * i / 12
        p.box(4.6 + 0.8 * math.cos(a) - 0.06, 4.6 + 0.8 * math.cos(a) + 0.06, 1.5 + 1.2 * math.sin(a) - 0.33, 1.5 + 1.2 * math.sin(a) + 0.33, -3.6, -3.45, "#8a9a5c", "metal", False, math.degrees(math.atan2(1.2 * math.cos(a), -0.8 * math.sin(a))) - 90)
    p.box(4.2, 5.0, 0, 0.3, -3.9, -3.2, PIEDRA, "piedra", True)
    for s, t, ty in ((589.5, 16, "bush"), (586.5, 13.5, "bush"), (580, 13, "round"), (573, 13, "jacaranda"), (583, 12.6, "jacaranda"), (570, 16, "bush"), (577, 17.5, "bush")):
        q.arbol(s, t, ty)


def _torre(q: Centro) -> None:
    """Galería La Torre: recova blanca de arcos, torre con techo de tejas, fuente y mesas en la esquina de Jujuy."""
    bl, tj = "#f3f1ec", "#e5946f"
    # ala de la avenida, dos plantas con arcos
    w = 11.0
    det = [e for i in range(4) for x in [1.4 + i * 2.7] for e in (P(x - 0.95, x + 0.95, 0.05, 2.0, "#2b3a36", "glass", 2), P(x - 0.8, x + 0.8, 3.9, 4.7, "#6f8a94", "glass", 2))]
    k = q.lote("torre_ala", 617.6, 628.6, S, 12, 5.8, bl, det)
    for i in range(4):
        x = 1.4 + i * 2.7
        for r, y, c in ((0.95, 2.0, "#2b3a36"), (0.8, 4.7, "#6f8a94")):
            k.prof([(x + r * math.cos(math.pi * j / 8), y + r * 0.75 * math.sin(math.pi * j / 8)) for j in range(9)], 0.0, 0.045, c)
    k.face([[-0.1, 2.8, 1.3], [w + 0.1, 2.8, 1.3], [w + 0.1, 3.5, 0], [-0.1, 3.5, 0]], tj, "roof_tiles"); k.face([[-0.2, 5.6, 0.8], [w + 0.2, 5.6, 0.8], [w + 0.2, 6.5, -2.4], [-0.2, 6.5, -2.4]], tj, "roof_tiles")
    f = k.side((w, 0), (w, -12))                          # costado al patio
    for i in range(3):
        f.prof([(1.0 + i * 3.4, 0.05), (3.0 + i * 3.4, 0.05), (3.0 + i * 3.4, 2.0)] + [(2.0 + i * 3.4 + math.cos(math.pi * j / 8), 2.0 + 0.7 * math.sin(math.pi * j / 8)) for j in range(1, 8)] + [(1.0 + i * 3.4, 2.0)], 0, 0.05, "#2b3a36")
    f.face([[0, 2.9, 1.2], [12, 2.9, 1.2], [12, 3.5, 0], [0, 3.5, 0]], tj, "roof_tiles")
    # cuerpo del fondo con la galería alta y la torre
    k = q.lote("torre_fondo", 606, 617.6, S + 9.5, 9, 5.4, bl, vid(11.6, "VPVV", 2.4, 0.3)); k.face([[-0.1, 2.7, 1.6], [11.7, 2.7, 1.6], [11.7, 3.4, 0], [-0.1, 3.4, 0]], tj, "roof_tiles"); k.face([[-0.2, 5.3, 0.6], [11.8, 5.3, 0.6], [11.8, 6.2, -3], [-0.2, 6.2, -3]], tj, "roof_tiles")
    for x in (2.2, 5.0):
        k.prof([(x - 0.9, 3.6), (x + 0.9, 3.6), (x + 0.9, 4.3)] + [(x + 0.9 * math.cos(math.pi * j / 8), 4.3 + 0.6 * math.sin(math.pi * j / 8)) for j in range(1, 8)] + [(x - 0.9, 4.3)], 0, 0.05, "#5a5048")
    k.box(7.0, 11.4, 0, 8.6, -4.2, 0.4, bl, "plaster", True); hip(k, 6.5, 11.9, -4.7, 0.9, 5.6, 6.5, 1.0, tj); k.box(7.4, 11.0, 6.0, 9.2, -3.8, 0.0, bl, "plaster"); hip(k, 6.8, 11.6, -4.4, 0.6, 9.2, 10.7, 2.3, tj)
    for g, ln in ((k.side((7.4, 0.0), (11.0, 0.0)), 3.6), (k.side((11.0, 0.0), (11.0, -3.8)), 3.8), (k.side((7.4, -3.8), (7.4, 0)), 3.8)):
        m = ln / 2
        g.prof([(m - 0.7, 7.0), (m + 0.7, 7.0), (m + 0.7, 7.9)] + [(m + 0.7 * math.cos(math.pi * j / 8), 7.9 + 0.55 * math.sin(math.pi * j / 8)) for j in range(1, 8)] + [(m - 0.7, 7.9)], 0, 0.05, "#4a453f")
    k.cyl(9.2, 10.6, -1.9, 0.03, 1.1, NEGRO, "metal"); k.box(8.9, 9.6, 11.3, 11.6, -1.92, -1.88, NEGRO)
    k.box(5.2, 8.0, 3.7, 4.95, 1.1, 1.3, "#1a1b1d"); k.calco(6.6, 4.32, 1.33, "cen_drug", 2.7, luz=0.8)
    # fuente y mesas con sombrillas rosadas
    k = q.eje(605, 617.6, S)[2]
    k.cyl(2.6, 0, -3.6, 1.6, 0.5, "#e4dccb", "concrete"); k.cyl(2.6, 0.5, -3.6, 1.35, 0.02, "#7fa9b8", "water"); k.cyl(2.6, 0.5, -3.6, 0.18, 0.9, "#d9cfba", "concrete"); k.cyl(2.6, 1.4, -3.6, 0.75, 0.12, "#d9cfba", "concrete"); k.cyl(2.6, 1.5, -3.6, 0.1, 0.5, "#d9cfba", "concrete"); k.cyl(2.6, 2.0, -3.6, 0.35, 0.1, "#d9cfba", "concrete"); k.hit(1.2, 4.0, 0, 1.0, -5.0, -2.2)
    for i, (x, z) in enumerate(((6.0, -1.6), (9.4, -1.8), (6.4, -5.0), (9.8, -5.4))):
        mesa(k, x, z, 0, "#8c2f2a", "#6b2a26", "x"); sombrilla(k, x, z, ("#e8a8a4", "#d9c9b0")[i % 2], 0, 1.25)
    k.luz(7, 2.8, -4, 10, "#ffdca8", 1.0, 0.0, 5.0)
    for s, t in ((606.2, 8.6), (612, 8.9), (617.2, 9.0), (606.4, 15.5), (623, 8.9)):
        q.arbol(s, t, "jacaranda")


def _c6(q: Centro) -> None:
    _torre(q)
    # bloque de dos plantas con ventanas oscuras
    w = 16.4
    det = [P(0, w, 3.6, 6.4, "#e0dfdb"), P(0, w, 4.0, 5.4, "#5f6f7a", "glass", 9), B(0, w, 5.4, 6.4, 0, 0.1, "#6b6e73")] + [B(x - 0.2, x + 0.2, 0, 6.4, 0, 0.3, "#eceae6", "plaster") for x in (0.2, 4.2, 8.2, 12.2, 16.2)]
    for i, (c, y) in enumerate((("#5a2f7c", 3.4), ("#1f2023", 3.6), ("#1f2023", 3.6), ("#e08a2c", 3.6))):
        a = 0.4 + i * 4.0
        det += [B(a, a + 3.6, 2.6, y, 0, 0.35, c)] + glass(a + 0.1, a + 2.3, 0.3, 2.5, 2) + glass(a + 2.4, a + 3.5, 0.05, 2.5, 1)
    k = q.lote("dosplantas6", 628.6, 645, S + 0.6, 12, 6.6, "#d9d8d4", det)
    for i, c in enumerate(("#d94f8a", "#e9e6de", "#2b2c30", "#c9bda6")):
        k.box(1.0 + i * 0.5, 1.35 + i * 0.5, 0.9, 1.6, 0.13, 0.16, c)
    am = "#e8b820"
    k = q.lote("amarillo6", 645, 649, S, 10, 3.6, am, [P(0.7, 1.7, 0.9, 1.9, "#8a6a2c", "slats")]); k.box(1.2, 4.2, 2.4, 5.0, -0.2, 0.15, "#1d1e21")
    k = q.eje(649, 660, S)[2]                            # playa: x 0..4.6 oficina, 4.6..11 acceso
    k.box(0, 4.6, 0, 0.9, -5, 0, am, "plaster", True); k.box(0.1, 4.5, 0.9, 2.5, -4.9, -0.1, "#3a3c40", "glass", True); bars(k, 0.1, 4.5, 0.9, 2.5, -0.05, am, 0.3, 0.05); k.box(-0.1, 4.7, 2.5, 2.65, -5.1, 0.6, "#d9d6cc", "metal"); k.box(0.2, 3.6, 2.65, 3.15, 0.0, 0.15, "#f3ecb8"); k.calco(1.9, 2.9, 0.17, "cen_playa", 3.3, luz=0.4)
    k.box(5.0, 10.8, 2.5, 2.62, -18, -8, "#a9aeb0", "corrugated")
    for x in (5.1, 10.7):
        for z in (-8.2, -17.8):
            k.box(x - 0.06, x + 0.06, 0, 2.5, z - 0.06, z + 0.06, "#8d9297", "metal", True)
    # Import.cba: planta baja vidriada, balcón de balaustres y planta alta blanca
    w = 13.4
    k = q.lote("import", 660, 673.4, S + 5.2, 12, 3.9, "#f1f1ef", vid(w, "VVPVV", 2.6, 0.2, WHITE) + [B(0, w, 2.7, 4.2, 0, 0.5, "#f4f5f6"), C(6.7, 3.4, "cen_import", 10.4, 0.53), C(0.75, 1.5, "cen_import_v", 0.85, 0.14), C(3.0, 1.5, "cen_import_v3", 0.36, 0.14), C(12.6, 1.5, "cen_import_v2", 0.85, 0.14)])
    for i in range(24):
        k.cyl(0.4 + i * 0.55, 4.2, 0.3, 0.07, 0.6, WHITE)
    k.box(0, w, 4.8, 4.92, 0.15, 0.45, WHITE, "concrete"); k.box(0.6, w - 0.6, 3.9, 6.5, -11, -2.2, "#f1f1ef", "plaster"); k.box(0.3, w - 0.3, 6.5, 6.65, -11.2, -1.4, "#e4e2dc", "concrete"); k.box(9.4, 11.7, 4.7, 5.9, 0.35, 0.45, "#f4f5f6"); k.calco(10.55, 5.3, 0.48, "cen_vende", 2.2)
    for x in (2.0, 5.2, 8.0):
        k.box(x, x + 1.3, 4.3, 5.9, -2.2, -2.15, "#8a5b3c", "door")
    k.cyl(3, 6.6, -6, 0.55, 1.2, "#efe9da"); k.cyl(8, 6.6, -8, 0.55, 1.2, "#d9c6b4"); k.box(12.2, 14.2, 0, 0.7, 1.4, 4.4, WHITE, "plaster", True); k.ball(13.2, 0.9, 2.9, 0.7, "#8aa05a", "grass"); k.box(-0.6, 1.0, 0, 0.7, 1.4, 4.0, WHITE, "plaster", True); k.ball(0.2, 0.9, 2.7, 0.6, "#8aa05a", "grass")
    # Seguridad Ciudadana: gran losa sobre columnas, oficinas con franja amarilla
    k = q.eje(674.4, 691.6, S)[2]
    k.box(0.2, 17.0, 4.4, 5.9, -15.5, 0.2, "#e4e2dc", "plaster"); k.box(0.1, 17.1, 4.4, 5.9, 0.2, 0.3, "#f1f3f4"); k.box(0.1, 3.6, 4.4, 5.9, 0.3, 0.34, "#3f93d2"); k.calco(1.95, 5.15, 0.36, "cen_103", 3.9, 1.2, 0.5); k.calco(9.8, 5.15, 0.33, "cen_seguridad", 9.6, luz=0.5)
    r = k.side((0.2, -15.5), (0.2, 0.2)); r.box(0, 15.7, 4.4, 5.9, 0, 0.08, "#f1f3f4"); r.calco(13.4, 5.15, 0.1, "cen_103", 3.9, 1.2, 0.5); r.calco(6.0, 5.15, 0.1, "cen_seguridad", 9.4, luz=0.5)
    for x in (1.6, 8.6, 15.6):
        for z in (-1.4, -8.0):
            k.box(x - 0.3, x + 0.3, 0, 4.4, z - 0.3, z + 0.3, "#cfccc4", "concrete", True)
    k = q.lote("monitoreo", 675, 691, S + 9, 6.4, 4.4, "#6b5a50", [B(0, 16, 2.7, 3.2, 0, 0.2, "#e8b820")] + vid(16, "VVPVVV", 2.6, 0.8, "#e8b820")); k.box(3, 5, 0.42, 0.5, 0.5, 0.95, "#8d9297", "metal", True); k.luz(8, 3.8, 4, 13, "#eef2ff", 0.9, 0.0, 4.5)


def armar(q: Centro) -> None:
    for f in (_balbin, _c0, _c1, _c2, _predio, _c3, _c4, _c5, _c6):
        f(q)
