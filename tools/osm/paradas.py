"""Refugios de colectivo del mapa ya armado: dónde se espera parado y dónde sentado.

Se buscan en las celdas por el panel "goy_parada2" que pone obras_goycochea.parada(); así no hay que anotarlos aparte.
"""
from __future__ import annotations

import math

PANEL = (2.025, 0.05)                                                    # del panel al origen del refugio
STAND = [(0.5, 1.25), (1.7, 1.4), (2.9, 1.2), (4.0, 1.45), (-0.7, 0.7)]  # x = a lo largo, z = hacia la calle
BENCH = [(1.1, 0.95), (2.9, 0.95)]                                       # pies de los sentados
BENCH_H = 0.5


def buscar(cells: list, net: dict) -> tuple[list, list]:
    """(paradas, asientos). Parada: {"p": [[x, z], ...], "dir": [hacia la calle], "n": punto de la red}; asientos como los de punta_norte.seats."""
    knots = [(net["p"][i], net["p"][i + 1]) for i in range(0, len(net["p"]), 2)]
    stops, seats = [], []
    for c in cells:
        for q in c["props"]:
            if q["type"] != "piezas":
                continue
            f = (math.cos(q["yaw"]), math.sin(q["yaw"]))
            r = (f[1], -f[0])
            for p in q["p"]:
                if p[0] != "calco" or p[2] != "goy_parada2":
                    continue
                ox, oz = p[1][0] - PANEL[0], p[1][2] - PANEL[1]

                def w(x, z):
                    return [round(c["center"][k] + q["pos"][k] + r[k] * (ox + x) + f[k] * (oz + z), 2) for k in (0, 1)]

                mid = w(2.0, 1.6)
                near = min(range(len(knots)), key=lambda i: (knots[i][0] - mid[0]) ** 2 + (knots[i][1] - mid[1]) ** 2)
                if math.dist(knots[near], mid) > 12.0:
                    continue                                              # sin vereda por donde llegar
                d = [round(f[0], 3), round(f[1], 3)]
                stops.append({"p": [w(*s) for s in STAND], "dir": d, "n": near})
                for s in BENCH:
                    seats.append([*w(*s), 0.1, BENCH_H, *w(s[0], s[1] + 0.7), near, *d])
    return stops, seats
