"""Hipólito Yrigoyen de la rotonda del Mercadito a la RP54: comercios, plazoleta, salón de piedra, costanera, puentes y Maluf.

Huellas y calles de OSM; aspecto mirado en 33 capturas del usuario (la mayoría de 2026; las de 2013 sólo para la forma) y 5 fotos del salón.
Largos, alturas y repartos de los frentes son estimados. Mismas claves que obras.py ("base": True = va en la zona original).
De noche (decisión 66) el salón lleva luces azules alrededor, reflectores cálidos en la piedra, esferas y guirnaldas prendidas.
"""
from __future__ import annotations

import math

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from obras import Obra, _table

STONE, STONE2, SLATE = "#d8cfbd", "#c7bca6", "#c9c0ae"
DARK, WHITE, GLASS = "#26282b", "#f0efea", "#7f8f9a"

ROAD = [(152, 523.3), (161.6, 537.6), (170.6, 551.1), (242.3, 638), (248.8, 646.9), (253.9, 654.9), (259.5, 665.1), (264.4, 675.8), (268.4, 686.6), (270.8, 694.9),
        (273.3, 713.9), (272.8, 724.4), (270.1, 746.3), (263.5, 765.5), (259.2, 773.5), (211.9, 850.7), (201.8, 867.2)]
RIVER = [(171.1, 489.8), (181.3, 503), (201.7, 536.7), (230.3, 580.5), (239.5, 607.6), (269, 644.7), (283.5, 667.5), (291.4, 690.6), (294.5, 714), (292.5, 740.5),
         (292.5, 762), (283.3, 785.4), (262.9, 820.1), (254.7, 842.5), (237.4, 857.8), (215.9, 879.1)]
FOOTWAY = [(259.2, 773.5), (270.6, 778.8), (290.2, 785.9), (295, 788.4), (294.7, 795.1)]


# ---------------------------------------------------------------- herramientas

def P(u0, u1, y0, y1, c, tex="plain", rep=1, d=0.04):
    return {"k": "panel", "u": [u0, u1], "y": [y0, y1], "d": d, "tex": tex, "c": c, "rep": rep}


def B(u0, u1, y0, y1, d0, d1, c, tex="plain"):
    return {"k": "caja", "u": [u0, u1], "y": [y0, y1], "d": [d0, d1], "c": c, "tex": tex}


def T(u, y, t, w, c="#ffffff", d=0.06):
    return {"k": "texto", "u": [u], "y": y, "d": d, "t": t, "ancho": w, "c": c}


def glass(u0, u1, y0, y1, n=2, frame=DARK, c=GLASS):
    out = [P(u0, u1, y0, y1, c, "glass", max(1, n))]
    out += [B(u0 + (u1 - u0) * i / n - 0.04, u0 + (u1 - u0) * i / n + 0.04, y0, y1, 0, 0.1, frame) for i in range(n + 1)]
    return out + [B(u0 - 0.04, u1 + 0.04, y1 - 0.04, y1 + 0.05, 0, 0.11, frame)]


def awning(u0, u1, y, c, c2=None, out=1.2):
    return {"k": "toldo", "u": [u0, u1], "y": y, "sale": out, "cae": 0.55, "c": c, "c2": c2 or c}


def front(i, a, b, fondo, h, col, det, **k):
    return {"id": "yri-" + i, "a": [round(v, 2) for v in a], "b": [round(v, 2) for v in b], "fondo": fondo, "h": h, "pared": col,
            "locales": [{"w": 1, "frente": "pared"}], "detalles": det, **k}


def _ccw(pts):
    """Orden con el que Obra.side mira hacia afuera."""
    s = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
    return pts if s < 0 else pts[::-1]


def walls(o, pts, y0, y1, col, tex="plaster", t=0.3, solid=True, out=0.0, skip=()):
    """Paredes verticales por el contorno (x, z), hacia adentro; 'out' las saca para cornisas y zócalos."""
    if out:
        pts = list(Polygon(pts).buffer(out, join_style="mitre").exterior.coords)[:-1]
    pts = _ccw([tuple(p) for p in pts])
    for k, (a, b) in enumerate(zip(pts, pts[1:] + pts[:1])):
        ln = math.dist(a, b)
        if ln > 0.02 and k not in skip:
            o.side(a, b).box(-0.01, ln + 0.01, y0, y1, -t, 0, col, tex, solid and ln > 0.4)


def arc(cx, cz, rx, rz, a0, a1, n=7):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def bar(o, x0, y0, x1, y1, z, t, col, tex="plain"):
    """Barra inclinada en el plano x-y."""
    ln = math.hypot(x1 - x0, y1 - y0)
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    o.box(x - ln / 2, x + ln / 2, y - t / 2, y + t / 2, z - t / 2, z + t / 2, col, tex, gz=math.degrees(math.atan2(y1 - y0, x1 - x0)))


def bars(o, x0, x1, y0, y1, z, col, step=0.16, t=0.025):
    n = max(1, round((x1 - x0) / step))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        o.box(x - t / 2, x + t / 2, y0, y1, z - t / 2, z + t / 2, col, "metal")


def hip(o, x0, x1, z0, z1, y0, y1, inset, col="#f0c3a6", tex="roof_tiles"):
    """Techo de tejas a cuatro aguas, trunco si inset no llega al medio."""
    A = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
    i = inset
    C = [(x0 + i, z1 - i), (x1 - i, z1 - i), (x1 - i, z0 + i), (x0 + i, z0 + i)]
    for k in range(4):
        j = (k + 1) % 4
        o.face([(A[k][0], y0, A[k][1]), (A[j][0], y0, A[j][1]), (C[j][0], y1, C[j][1]), (C[k][0], y1, C[k][1])], col, tex, 2.0)


def strips(lines, h, w, col, capa="piedra"):
    """Muritos en tramos cortos, para que cada uno quede en su celda."""
    out = []
    for g in getattr(lines, "geoms", [lines]):
        if g.geom_type != "LineString" or g.length < 1.2:
            continue
        cs = [[round(v, 2) for v in q] for q in g.simplify(0.06).segmentize(12.0).coords]
        out += [[cs[k:k + 4], h, w, col, capa] for k in range(0, len(cs) - 1, 3)]
    return out


def soil(k, geom, **extra):
    parts = [g for g in getattr(geom, "geoms", [geom]) if g.geom_type == "Polygon" and g.area > 3.0]
    return [dict({"k": k, "tras_vereda": True, "p": [[round(x, 2), round(z, 2)] for x, z in g.exterior.coords[:-1]], "borde": None}, **extra) for g in parts]


def railing(style: str, a, b) -> list:
    """Baranda de puente entre dos puntos; el choque lo pone el murete invisible del arroyo."""
    o = Obra(a, (b[0] - a[0], b[1] - a[1]))
    ln = math.dist(a, b)
    if style == "balaustrada":                       # hormigón blanco
        o.box(0, ln, 0.1, 0.28, -0.14, 0.14, WHITE, "plaster"); o.box(0, ln, 0.9, 1.05, -0.15, 0.15, WHITE, "plaster")
        n = max(1, round(ln / 2.4))
        for i in range(n + 1):
            x = ln * i / n
            o.box(x - 0.15, x + 0.15, 0, 1.15, -0.17, 0.17, WHITE, "plaster")
        for i in range(int(ln / 0.3)):
            o.box(i * 0.3 + 0.1, i * 0.3 + 0.21, 0.28, 0.9, -0.055, 0.055, "#e4e2da", "plaster")
        for y in (0.75, 1.2):
            o.box(0, ln, y, y + 0.06, -0.42, -0.36, "#4f8a45", "metal")
    elif style == "cano_verde":
        for y in (0.42, 0.74, 1.08):
            o.box(0, ln, y - 0.035, y + 0.035, -0.035, 0.035, "#4f8f45", "metal")
        n = max(1, round(ln / 1.7))
        for i in range(n + 1):
            o.box(ln * i / n - 0.045, ln * i / n + 0.045, 0, 1.1, -0.045, 0.045, "#4f8f45", "metal")
    elif style == "panel_verde":                     # RP54: paños de chapa entre parantes, puntas redondeadas
        g, g2 = "#6f9a55", "#93b37c"
        o.box(0.3, ln - 0.3, 1.02, 1.12, -0.05, 0.05, g, "metal"); o.box(0.3, ln - 0.3, 0.2, 0.28, -0.05, 0.05, g, "metal")
        n = max(1, round(ln / 2.3))
        for i in range(n):
            x0, x1 = 0.3 + (ln - 0.6) * i / n, 0.3 + (ln - 0.6) * (i + 1) / n
            o.box(x0 - 0.05, x0 + 0.05, 0, 1.12, -0.06, 0.06, g, "metal")
            o.box(x0 + 0.18, x1 - 0.18, 0.36, 0.92, -0.02, 0.02, g2, "metal")
        o.box(ln - 0.35, ln - 0.25, 0, 1.12, -0.06, 0.06, g, "metal")
        for x, s in ((0.3, -1), (ln - 0.3, 1)):
            q = [(x + s * 0.45 * math.sin(math.pi * k / 6), 0.66 - 0.42 * math.cos(math.pi * k / 6)) for k in range(7)]
            for p0, p1 in zip(q, q[1:]):
                bar(o, *p0, *p1, 0, 0.08, g, "metal")
    return o.out()


# ---------------------------------------------------------------- Yrigoyen, de la rotonda a Tablada (zona original)

def yrigoyen() -> dict:
    A0, u = (92.9, 321.4), (-0.3661, 0.9306)
    W = lambda d, k=6.75: (A0[0] + u[0] * d - u[1] * k, A0[1] + u[1] * d + u[0] * k)
    E = lambda d, k=6.75: (A0[0] + u[0] * d + u[1] * k, A0[1] + u[1] * d - u[0] * k)
    M = lambda d, k: (112.5 - 0.4016 * d + 0.9158 * k, 276.7 + 0.9158 * d + 0.4016 * k)
    west = lambda i, d0, d1, fondo, h, c, det, k=6.75, **e: front(i, W(d1, k), W(d0, k), fondo, h, c, det, **e)       # izquierda = sur
    east = lambda i, d0, d1, fondo, h, c, det, k=6.75, **e: front(i, E(d0, k), E(d1, k), fondo, h, c, det, **e)       # izquierda = norte
    stripes = [awning(4.6 + i * 0.5, 5.1 + i * 0.5, 2.75, "#2f7d4d" if i % 2 else "#f2f2ee") for i in range(10)]
    fr = [
        # vereda oeste, de norte a sur
        west("gripp", 3, 11.5, 10, 4.4, "#e9e6df", [B(0.6, 7.9, 3.0, 4.0, 0, 0.16, "#f4f4f2"), T(3.4, 3.5, "GRIPP", 3.0, "#d13a2c", 0.18), B(5.8, 6.8, 3.15, 3.85, 0.16, 0.2, "#2f6db5"), B(6.9, 7.6, 3.15, 3.85, 0.16, 0.2, "#e6b52e"),
                                                P(0.6, 3.9, 0.1, 2.8, "#b9bcc0", "shutter", 2), P(4.3, 7.9, 0.1, 2.8, "#b9bcc0", "shutter", 2)]),
        west("gimnasio", 11.7, 23, 12, 7.2, "#8d8a86", [P(0, 11.3, 0, 3.4, "#ecd3c6", "brick", 4), B(0, 11.3, 3.4, 4.7, 0, 0.3, "#24262a"), T(5.6, 4.05, "GIMNASIO", 6.4, "#f1f1ee", 0.32)]
             + glass(0.7, 4.6, 0.3, 2.9, 3) + glass(5.2, 7.0, 0.05, 2.9, 2) + [P(7.6, 10.7, 0.1, 2.9, "#8a8d91", "shutter", 2)] + glass(0.8, 10.5, 5.1, 6.5, 6)),
        west("lavasec", 23.2, 33.5, 11, 4.9, "#d8d3c8", [B(0, 10.3, 3.2, 4.9, 0, 0.35, "#34373c", "corrugated"), T(6.9, 4.05, "LAVASEC", 4.4, "#eef0ee", 0.38), B(0.1, 2.6, 0, 7.4, -2.2, 0.15, "#ecd3c6", "brick"),
                                                    B(0.5, 2.1, 7.4, 8.9, -1.8, -0.3, "#9fb3c0", "metal")] + stripes + glass(3.2, 6.2, 0.4, 2.7, 3) + glass(6.6, 9.8, 0.05, 2.7, 3)),
        west("parrilla", 33.7, 42, 7, 3.9, "#b23a2c", [B(0, 8.3, 2.7, 3.5, 0, 0.18, "#7d2219"), T(4.1, 3.1, "PARRILLA", 3.6, "#f6e3b5", 0.2), awning(0.4, 7.9, 2.65, "#8e2a1f", out=2.0)] + glass(0.8, 3.6, 0.6, 2.3, 2) + glass(4.6, 7.4, 0.05, 2.3, 2), k=11.2),
        west("cercos", 42.2, 51, 11, 4.6, "#a7a9ab", [B(0, 4.4, 3.1, 4.2, 0, 0.18, "#e9e9e6"), T(2.2, 3.65, "REVEMAR", 3.2, "#23528f", 0.2), B(4.7, 8.6, 3.1, 4.2, 0, 0.18, "#4a4d51"), T(6.65, 3.65, "CERCOS", 2.7, "#f0f0ec", 0.2),
                                                  P(0.4, 4.1, 0.1, 2.8, "#c4c7ca", "shutter", 2)] + glass(4.9, 8.3, 0.1, 2.8, 3)),
        west("zetta", 51.2, 59.5, 10, 5.0, "#f0efea", [B(3.4, 8.3, 3.2, 4.5, 0, 0.2, "#c8242a"), T(5.85, 3.85, "ZETTA", 3.3, "#ffffff", 0.22), B(0, 0.45, 0, 3.4, 0, 2.2, "#ecd3c6", "brick"), B(0, 3.1, 3.1, 3.4, 0, 2.2, "#ecd3c6", "brick"),
                                                   B(0.5, 3.0, 0, 0.8, 1.9, 2.15, "#ecd3c6", "brick")] + glass(3.7, 8.0, 0.1, 2.9, 4)),
        west("lila", 59.7, 66, 8, 4.2, "#d9b7cf", [B(0, 6.3, 3.1, 3.9, 0, 0.12, "#b98fc0"), P(3.4, 5.6, 0.05, 2.6, "#f3f0ee", "door")] + glass(0.6, 2.9, 0.7, 2.6, 2, "#f3f0ee")),
        # vereda este, de norte a sur
        front("mixtura", M(21, 9.4), M(39, 9.4), 8, 4.6, "#a9654a", [B(0, 11, 3.1, 4.5, 0, 0.5, "#232427"), {"k": "disco", "u": [5.4], "y": 3.85, "r": 1.0, "d": 0.56, "c": "#efe9dc"}, {"k": "disco", "u": [5.4], "y": 3.85, "r": 0.9, "d": 0.6, "c": "#2a2b2e"},
                                                       T(5.4, 3.85, "Mixtura", 1.55, "#f3ecdd", 0.64), awning(12.0, 14.3, 2.9, "#1f2023"), awning(15.0, 17.3, 2.9, "#1f2023")]
              + glass(0.6, 10.4, 0.1, 3.0, 7) + glass(12.2, 14.1, 0.9, 2.4, 2) + glass(15.2, 17.1, 0.9, 2.4, 2), material="ladrillo"),
        east("disensa", 1.2, 13, 11, 7.0, "#e8bf3e", [B(0, 11.8, 3.2, 4.4, 0, 0.3, "#d9532b"), T(4.0, 3.8, "DISENSA", 5.0, "#ffffff", 0.32), T(9.2, 3.8, "La Villa", 3.0, "#ffe9a8", 0.32), P(6.4, 11.3, 0.1, 2.9, "#c4c7ca", "shutter", 3)]
             + glass(0.6, 5.8, 0.2, 2.9, 4) + glass(0.8, 5.2, 4.9, 6.3, 3) + glass(6.6, 11.0, 4.9, 6.3, 3)),
        east("echo", 13.2, 21.2, 11, 4.8, "#33353a", [T(2.2, 3.7, "ECHO", 2.2, "#f0f0ec"), T(5.9, 3.7, "ASPERO", 2.7, "#d9c9a4"), B(3.95, 4.05, 0, 4.8, 0, 0.12, "#17181a")] + glass(0.4, 3.6, 0.1, 2.8, 2) + glass(4.4, 7.6, 0.1, 2.8, 2)),
        east("celeste", 21.4, 29.4, 11, 4.4, "#eef0f1", [B(0, 8, 3.0, 4.0, 0, 0.15, "#2f6fb4"), P(0.5, 3.6, 0.1, 2.7, "#c4c7ca", "shutter", 2)] + glass(4.2, 7.5, 0.1, 2.7, 3)),
        east("gris", 29.6, 36, 11, 5.4, "#bdb8ae", [B(0, 6.4, 3.0, 3.25, 0, 0.35, "#8f8a80")] + glass(0.5, 3.0, 0.1, 2.7, 2) + glass(3.6, 5.9, 0.8, 2.5, 2)),
        east("puntova", 41.2, 62, 10, 7.0, "#d8c7a6", [B(0, 20.8, 3.25, 3.5, 0, 0.3, "#c4b18c"), B(0, 20.8, 6.75, 7.05, -0.1, 0.2, "#c4b18c"), awning(0.4, 5.4, 2.95, "#2f6b45"), T(2.9, 3.95, "Claudia Salamanca", 4.2, "#2f4a37", 0.05),
                                                    B(6.2, 11.0, 3.55, 4.35, 0, 0.15, "#eef0f2"), T(8.6, 3.95, "PUNTOVA INFORMÁTICA", 4.2, "#1d5fa8", 0.17), B(11.8, 16.0, 3.55, 4.5, 0, 0.18, "#8a5b3c", "slats"), T(13.9, 4.0, "KUNTUY", 3.0, "#f2e4c4", 0.2),
                                                    P(16.6, 20.6, 0, 3.2, "#1d1e21"), B(17.4, 19.8, 3.5, 4.4, 0, 0.15, "#1d1e21"), T(18.6, 3.95, "PG", 1.1, "#ffffff", 0.17)]
             + [x for a in (0.6, 6.4, 12.0, 17.0) for x in glass(a, a + 3.4, 0.1, 2.75, 3)] + [x for a in (1.2, 5.4, 9.6, 13.8, 17.6) for x in glass(a, a + 1.9, 4.75, 6.2, 2, "#efe9da")]),
        # curva y Mariani
        front("barber", (60.2, 437.4), (56.3, 430.1), 7, 3.7, "#4a4d52", [B(0, 8.2, 2.9, 3.6, 0, 0.35, "#e6e5e1"), T(4.2, 3.25, "BARBER", 3.0, "#26282b", 0.37), P(1.4, 2.7, 0.05, 2.4, "#8a9298", "glass", 1), P(3.2, 6.6, 0.6, 2.4, "#8a9298", "glass", 2), *[B(x / 10, x / 10 + 0.07, 0.6 if x > 30 else 0.05, 2.4, 0.03, 0.09, "#f4f4f1") for x in (14, 17, 20, 23, 26, *range(32, 67, 3))],
                                                                   B(3.1, 6.7, 0, 0.55, 0, 0.12, "#8a5b3c", "slats")]),
        front("historico", (59.9, 474.2), (65.5, 458.6), 9, 5.4, "#e3dccb", [B(0, 16.5, 5.0, 5.4, 0, 0.35, "#efe9da", "plaster"), B(0, 16.5, 0, 0.7, 0, 0.08, "#b9ad97", "plaster"), B(0, 16.5, 3.9, 4.1, 0, 0.2, "#efe9da", "plaster")]
              + [x for i in range(4) for x in ([B(0.9 + i * 4, 1.15 + i * 4, 0.7, 5, 0, 0.18, "#efe9da", "plaster"), P(1.9 + i * 4, 3.9 + i * 4, 0.05 if i % 2 else 0.9, 3.0, "#6a5a4a" if i % 2 else GLASS, "door" if i % 2 else "glass", 1),
                                               B(1.7 + i * 4, 4.1 + i * 4, 3.05, 3.3, 0, 0.22, "#efe9da", "plaster")])]),
        # triángulo entre Mariani, Yrigoyen y Tablada
        front("naranja", (100.7, 480.7), (92.0, 473.9), 8, 6.6, "#b9693f", [B(0, 11, 3.2, 3.45, 0, 0.4, "#efeae0"), P(5.6, 10.6, 0, 6.6, "#d98a4a", "plaster")] + glass(0.7, 4.8, 0.1, 2.8, 3) + glass(6.2, 10.0, 0.1, 2.8, 3) + glass(0.9, 4.4, 4.0, 5.6, 2) + glass(6.4, 9.8, 4.0, 5.6, 2),
              material="ladrillo"),
        front("bajo", (87.4, 470.2), (82.2, 464.7), 5, 3.8, "#d6cfc1", glass(0.6, 3.4, 0.5, 2.6, 2) + [P(4.4, 5.6, 0.05, 2.3, "#6a5a4a", "door"), B(0, 7.5, 2.9, 3.1, 0, 0.5, "#b9ad97")]),
    ]
    o = Obra((0, 0), (1, 0))                         # en coordenadas del mapa
    bag = o.bag
    # muro gris con portón, entre los locales del este
    g = Obra(E(36.2), (E(41)[0] - E(36.2)[0], E(41)[1] - E(36.2)[1]), bag)
    g.box(0, 4.8, 0, 2.6, -0.3, 0, "#9a9c9e", "plaster", True); g.box(0.6, 4.2, 0, 2.3, 0, 0.06, "#6f7276", "slats")
    # paredón blanco hasta el puente (oeste)
    g = Obra(W(69.2), (W(66)[0] - W(69.2)[0], W(66)[1] - W(69.2)[1]), bag)
    g.box(0, 3.2, 0, 2.4, -0.25, 0, WHITE, "plaster", True)
    # escalera negra de hierro en la punta sur de Kuntuy
    k = Obra(E(62.2), (0.9306, 0.3661), bag)
    for i in range(14):
        k.box(1.2 + i * 0.42, 1.62 + i * 0.42, 0.25 + i * 0.25, 0.3 + i * 0.25, 0.1, 1.2, "#1b1c1f", "metal")
    for z in (0.12, 1.2):
        bar(k, 1.2, 0.3, 7.1, 3.8, z, 0.07, "#1b1c1f", "metal"); bar(k, 1.2, 1.25, 7.1, 4.75, z, 0.05, "#1b1c1f", "metal")
    k.box(7.1, 8.9, 3.5, 3.6, 0.0, 1.3, "#1b1c1f", "metal"); k.rail(7.1, 8.9, 3.6, 1.25, "#1b1c1f", 1.0, 0.6, False)
    for x in (7.2, 8.8):
        k.cyl(x, 0, 1.15, 0.05, 3.5, "#1b1c1f", "metal")
    k.hit(3.2, 9, 0, 3.5, 0.05, 1.3)
    # kiosco de la esquina: ochava redondeada, zócalo y cornisa rojos
    kio = [(60.9, 438.3), (66.0, 445.8), (66.9, 447.6), (67.0, 449.6), (66.5, 451.6), (64.7, 457.6), (56.6, 454.6), (54.6, 442.6)]
    cream, red = "#e2d3bd", "#c0392f"
    walls(o, kio, 0, 4.3, cream); walls(o, kio, 0, 0.55, red, "plain", 0.1, False, 0.05); walls(o, kio, 4.1, 4.5, red, "plain", 0.3, False, 0.14)
    o.slab(_ccw(kio), 4.1, 4.2, "#a8a49a", tex="roof_flat")
    c = o.side((66.0, 445.8), (60.9, 438.3))
    for x0, w, y0, y1, col in ((0.8, 1.7, 0.95, 2.6, GLASS), (4.3, 1.3, 0.6, 2.6, "#8c2f2a")):
        c.box(x0 - 0.12, x0 + w + 0.12, y0 - 0.1, y1 + 0.12, 0, 0.05, "#f0ebe0"); c.box(x0, x0 + w, y0, y1, 0.05, 0.08, col, "glass")
        bars(c, x0, x0 + w, y0, y1, 0.12, "#efefec", 0.22)
    for x, w in ((1.65, 2.3), (4.95, 1.9)):
        c.prof([(x + w / 2 * math.cos(math.tau * i / 16), 3.35 + 0.42 * math.sin(math.tau * i / 16)) for i in range(16)], 0.02, 0.1, "#cf2230")
    c.text(1.65, 3.42, 0.12, "Kiosco Marelli", 1.9, "#ffffff"); c.text(4.95, 3.35, 0.12, "Coca-Cola", 1.45, "#ffffff")
    c.box(6.6, 9.0, 2.7, 3.5, 0.0, 0.16, "#1f3f86"); c.text(7.8, 3.1, 0.18, "GNOSIS", 1.9, "#f0f0ec")
    c = o.side((64.7, 457.6), (66.5, 451.6))
    c.box(3.4, 5.0, 0.05, 2.4, 0, 0.06, "#7d2a25", "glass"); c.box(0.8, 2.6, 0.9, 2.4, 0, 0.06, GLASS, "glass")
    c.box(2.9, 5.6, 2.55, 2.65, 0, 1.3, red); c.box(2.9, 5.6, 2.25, 2.6, 1.27, 1.32, red); c.text(4.25, 2.42, 1.34, "Coca-Cola", 1.2, "#ffffff")
    # frontis del edificio antiguo
    h = Obra((59.9, 474.2), (5.6, -15.6), bag)
    h.prof([(4.2, 5.4), (12.4, 5.4), (12.4, 6.1), (11.6, 6.3), (11.2, 7.0), (10.2, 7.2)] + [(8.3 + 1.7 * math.cos(math.pi * i / 8), 7.3 + 1.1 * math.sin(math.pi * i / 8)) for i in range(9)] + [(6.4, 7.2), (5.4, 7.0), (5.0, 6.3), (4.2, 6.1)], -0.35, 0.05, "#efe9da", "plaster")
    h.prof([(8.3 + 0.75 * math.cos(math.tau * i / 14), 6.9 + 0.75 * math.sin(math.tau * i / 14)) for i in range(14)], 0.05, 0.1, "#c9bda4", "plaster")
    for x in (0.3, 4.2, 12.4, 16.3):
        h.box(x - 0.25, x + 0.25, 5.4, 6.3, -0.35, 0.1, "#efe9da", "plaster"); h.ball(x, 6.5, -0.12, 0.22, "#efe9da", "plaster")
    # paredón rosa pintado, con pasto adelante
    p = Obra((53.6, 428.6), (51.2 - 53.6, 409.5 - 428.6), bag)
    p.box(0, 19.2, 0, 3.0, -0.3, 0, "#d98aa9", "plaster", True)
    for i, (x, y, r, cc) in enumerate(((1.8, 1.4, 0.9, "#b0446f"), (4.2, 1.8, 1.0, "#e9c3d4"), (7, 1.2, 0.9, "#8a4aa0"), (10, 1.7, 1.1, "#b0446f"), (13.2, 1.3, 0.95, "#e9c3d4"), (16.4, 1.7, 1.0, "#6a5fb0"))):
        p.prof([(x + r * math.cos(math.tau * j / 9 + i), y + r * 0.95 * math.sin(math.tau * j / 9 + i)) for j in range(9)], 0, 0.02 + 0.004 * i, cc)
    p.box(1, 8, 3.1, 4.3, -0.4, -0.25, "#eef0f2"); p.text(4.5, 3.95, -0.22, "TOTAL", 2.4, "#c8242a"); p.text(4.5, 3.4, -0.22, "DISTRIBUIDORA", 4.2, "#26282b")
    # isleta del Mercadito: tótem y mástil con caja oxidada
    o.box(98.6, 99.1, 0.1, 2.3, 288.6, 289.1, "#9b7a58", "slats", True); o.ball(98.85, 2.5, 288.85, 0.34, "#8a6848", "bark"); o.box(98.45, 99.25, 1.3, 1.6, 288.7, 289.0, "#8a6848", "slats")
    for dx, dz in ((-0.7, -0.4), (0.7, -0.4), (0, 0.7)):
        t = Obra((99 + dx, 285.6 + dz), (-dx, -dz), bag); bar(t, 0, 0, math.hypot(dx, dz), 5.2, 0, 0.09, "#6b7075", "metal")
    o.box(98.6, 99.4, 4.4, 5.3, 285.2, 286.0, "#8c5434", "corrugated")
    # Dirección de Ambiente
    d = Obra((114.7, 463.4), (14.2, 13.1), bag)
    ring = [(0, 0), (19.3, 0), (19.3, -8.3), (0, -8.3)]
    walls(d, ring, 0, 3.6, "#eeece6"); walls(d, ring, 0, 0.8, STONE, "piedra", 0.1, False, 0.08); walls(d, ring, 3.4, 3.9, "#f6f5f1", "plaster", 0.4, False, 0.35)
    d.slab(ring, 3.55, 3.65, "#b9b6ae", tex="roof_flat")
    for x in (1.4, 4.4, 13.2, 16.2):
        d.box(x, x + 1.8, 1.2, 2.6, 0, 0.08, "#5a6a72", "glass"); bars(d, x, x + 1.8, 1.2, 2.6, 0.12, "#f2f2ee", 0.3)
    d.box(8.6, 10.6, 0.05, 2.6, 0, 0.08, "#6f8088", "glass"); d.box(8.0, 11.2, 2.75, 2.9, 0, 1.4, "#e2e0da"); d.text(9.6, 3.2, 0.06, "DIRECCIÓN DE AMBIENTE", 6.4, "#2f5f45")
    # plazoleta
    pz = [(122.5, 481), (133, 474.2), (150, 489), (148.5, 495), (139, 497)]
    for x, z, r in ((130.5, 481.5, 1.5), (137.5, 486.5, 1.6), (143.5, 491, 1.3)):
        pts = [(x + r * math.cos(math.tau * i / 8), z + r * math.sin(math.tau * i / 8)) for i in range(8)]
        walls(o, pts, 0, 0.5, STONE, "piedra", 0.3)
    o.box(133.3, 134.3, 0, 1.9, 489.9, 490.5, STONE2, "piedra", True); o.box(133.45, 134.15, 0.9, 1.5, 490.5, 490.54, "#5f5a50")
    for x, z in ((127.5, 484), (141.5, 494)):
        o.box(x - 0.9, x + 0.9, 0.38, 0.48, z - 0.25, z + 0.25, "#8a6a4c", "slats", True)
        for s in (-0.7, 0.7):
            o.box(x + s - 0.08, x + s + 0.08, 0, 0.38, z - 0.2, z + 0.2, "#a9a59b", "concrete")
    # Fusión Coworking: cuña gris de dos plantas
    fu = [(97, 493.7), (110.2, 498.6), (111.6, 495.9), (108.6, 488.5), (102, 482), (95.6, 488)]
    walls(o, fu, 0, 6.6, "#4b4e54"); walls(o, fu, 6.4, 6.75, "#f0c3a6", "roof_tiles", 0.5, False, 0.3); o.slab(_ccw(fu), 6.5, 6.55, "#8a8780", tex="roof_flat")
    walls(o, fu, 3.2, 3.4, "#34363a", "plain", 0.2, False, 0.1)
    for a, b in (((97, 493.7), (110.2, 498.6)), ((111.6, 495.9), (108.6, 488.5)), ((108.6, 488.5), (102, 482))):
        s = o.side(a, b)
        n = int(math.dist(a, b) // 3)
        for i in range(n):
            x = (i + 0.5) * math.dist(a, b) / n
            s.box(x - 0.95, x + 0.95, 0.4, 2.7, 0, 0.06, "#8fa0aa", "glass"); s.box(x - 0.8, x + 0.8, 4.2, 5.7, 0, 0.06, "#8fa0aa", "glass"); s.box(x - 0.04, x + 0.04, 0.4, 2.7, 0.06, 0.1, DARK)
    s = o.side((110.2, 498.6), (111.6, 495.9)); s.box(0.5, 2.5, 0.05, 2.6, 0, 0.06, "#9fb0ba", "glass"); s.box(0.4, 2.6, 3.7, 5.4, 0, 0.1, "#e9c22e"); s.text(1.5, 4.8, 0.12, "FUSIÓN", 1.8, "#26282b"); s.text(1.5, 4.2, 0.12, "coworking", 1.6, "#26282b")
    # verde entre la calle y el arroyo
    lane = LineString([(60.4, 404.4), (60.3, 410.1), (65.8, 418.7), (68.2, 423.2), (71.6, 429.3), (75, 433.8), (83.1, 444.2), (99.2, 463.6), (101, 470.4), (115.3, 484.8), (118.6, 492.4), (125.1, 500)])
    river = LineString([(63.6, 396), (95.7, 420.5), (120.7, 437.3), (155.9, 473.5), (171.1, 489.8)])
    area = Polygon(list(lane.coords) + [(150, 500)] + list(river.coords)[::-1])
    free = area.difference(unary_union([lane.buffer(6.4), river.buffer(7.0), Polygon(d.poly(ring)).buffer(0.3)]))
    lot = Polygon([(88, 441), (97, 433), (113, 450), (105.5, 458.5)]).intersection(free)
    pave = Polygon(pz).union(Polygon(d.poly([(-1, 0), (20.3, 0), (20.3, 2.6), (-1, 2.6)]))).intersection(free)
    lawn = free.difference(unary_union([lot, pave]))
    zona = [M(20, 6), M(20, 18), E(-1, 20), E(76, 20), (95.7, 420.5), (120.7, 437.3), (155.9, 473.5), (171.1, 489.8), (178, 500), (109, 500), (94, 499.8), (62, 488), (57, 486), (44, 478), (42, 440), (42, 408), W(70, 24), W(2, 20), W(2, 0), M(38, 0)]
    back = [soil("concrete", Polygon([W(2, 6.3), W(69, 6.3), W(69, 9), W(2, 9)])), soil("concrete", Polygon([W(33.6, 9), W(42.1, 9), W(42.1, 11.4), W(33.6, 11.4)])), soil("concrete", Polygon([M(21, 6), M(39, 6), M(39, 9.6), M(21, 9.6)])),
            soil("lajas", pave), soil("gravel", lot), soil("green", lawn), soil("green", Polygon([(44, 402), (55.5, 402), (56.5, 428), (53, 429), (44, 420)]).difference(river.buffer(7)))]
    low = lane.buffer(7.6).boundary.intersection(lawn.buffer(0.3)).difference(unary_union([Point(q).buffer(2.4) for q in ((86, 434), (107, 463), (74, 420))] + [box(100, 470, 180, 520)]))
    trees = [(94, 425, "tipa"), (84.5, 426, "round"), (76.5, 417.5, "palm"), (103, 438, "tipa"), (118.5, 452, "sauce"), (126, 456, "tall"), (112.5, 459.5, "palm"), (136.5, 466.5, "eucalipto"), (143.5, 474, "eucalipto"), (150.5, 482.5, "tipa"), (111, 441.5, "sauce"),
             (130.5, 481.5, "jacaranda"), (137.5, 486.5, "jacaranda"), (143.5, 491, "jacaranda"), (*W(37, 9.6), "tipa"), (*M(17.5, 9), "palm"), (47.5, 414, "tipa"), (47, 422, "round"), (*E(67, 11), "palm"), (*E(69, 16), "round")]
    return {"base": True, "aclarar": 0.62, "vereda_min": 3.0, "zona": [[round(v, 2) for v in q] for q in zona], "veredas_auto": ["street", "lamp"], "quitar_edificios": ["way/1458954583"], "suelo": [e for b in back for e in b],
            "frentes": fr, "piezas": o.out(), "arboles": [(round(x, 2), round(z, 2), t) for x, z, t in trees], "arboles_fijos": True, "muritos": strips(low, 0.42, 0.42, STONE),
            "barandas": [{"p": [57.3, 392.7], "estilo": "balaustrada"}, {"p": [69.9, 399.3], "estilo": "cano_verde"}, {"p": [167.5, 486.2], "estilo": "cano_verde"}, {"p": [175.5, 497], "estilo": "cano_verde"}],
            "pastos": [[*M(22, 8), *M(30, 8), 16, 0.8]], "estacionados": [[[95, 439.5], [104.5, 449.5], 4, 133]]}


def lubricentro() -> dict:
    """Esquina de Tablada y Maipú: playón, muro bajo naranja con reja negra y galpón rojo."""
    det = [B(0, 26, 3.6, 5.0, 0, 0.3, "#c4302b"), T(8, 4.3, "LUBRICENTRO", 7.4, "#ffffff", 0.32), B(13.4, 17.6, 3.75, 4.85, 0.3, 0.36, "#1f1f22"), T(15.5, 4.3, "PUMA", 3.0, "#ffffff", 0.38), B(20.5, 25.4, 3.75, 4.85, 0.3, 0.36, "#e9c22e"),
           T(22.95, 4.3, "+CAMBIO", 3.9, "#26282b", 0.38)] + [P(1 + i * 5, 5 + i * 5, 0.05, 3.3, "#3a3c40" if i % 2 else "#b9bcc0", "shutter", 2) for i in range(5)]
    fr = [front("lubri", (134.6, 546.8), (118.3, 526.6), 7.5, 5.2, "#b5443a", det)]
    o = Obra((0, 0), (1, 0))
    for a, b in (((141.3, 538.2), (136.6, 531.2)), ((132.4, 525), (128.2, 518.8)), ((127.4, 518.2), (121.8, 517.9))):
        s = o.side(a, b); ln = math.dist(a, b)
        s.box(0, ln, 0, 0.75, -0.2, 0, "#d9622f", "plaster", True); s.box(0, ln, 1.65, 1.72, -0.12, -0.08, "#1b1c1f"); bars(s, 0, ln, 0.75, 1.72, -0.1, "#1b1c1f", 0.2)
        s.hit(0, ln, 0.7, 1.8, -0.15, -0.05)
    z = [[106, 513.4], [121, 517.5], [128, 517.8], [142, 538], [138.5, 549], [120, 546]]
    return {"aclarar": 0.62, "vereda_min": 3.0, "zona": z, "suelo": soil("concrete", Polygon(z)), "frentes": fr, "piezas": o.out(), "arboles": [(110, 517.6, "round")], "arboles_fijos": True, "estacionados": [[[127, 531], [127, 531], 1, 40]]}


# ---------------------------------------------------------------- salón de fiestas: la casa de piedra

def salon() -> dict:
    """Esquina noroeste de Yrigoyen y Alsina. Frente a Alsina; el jardín queda del lado de Yrigoyen (x > -7). Se puede entrar."""
    o = Obra((252.8, 764.8), (0.9394, 0.3429))
    F, H, wood = 0.75, 3.85, "#5a3a28"
    X0, X1, Z0, ZF, ZG = -25.0, -7.0, -25.0, -12.5, -9.6          # cuerpo y galería
    st = lambda *a, **k: o.box(*a, STONE, "piedra", **k)
    # piso elevado: choque macizo, y losa de baldosas
    o.hit(X0, X1, 0, F, Z0, ZG)
    o.box(X0, X1, 0, F - 0.06, ZG - 0.3, ZG, STONE2, "piedra"); o.box(X0 - 0.1, X1 + 0.1, F - 0.14, F, ZG - 0.35, ZG + 0.1, WHITE, "plaster")
    for x in (X0, X1):
        o.box(x - 0.05, x + 0.05, 0, F, Z0, ZG, STONE2, "piedra")
    o.slab([(X0, ZG), (X1, ZG), (X1, ZF), (X0, ZF)], F, F + 0.01, "#b9866a", tex="pavers")
    o.slab([(X0, ZF), (X1, ZF), (X1, Z0), (X0, Z0)], F, F + 0.01, "#d9cdb8", tex="concrete")
    # paredes: fondo, costados con ventanas y frente con puerta en arco
    o.box(X0, X1, F, H, Z0, Z0 + 0.35, STONE, "piedra", True)

    def pierced(k, ln, holes, y1=H):
        """Pared del largo ln con ventanas (x0, x1, alto de abajo, alto de arriba)."""
        x = 0.0
        for a, b, s, t in holes:
            k.box(x, a, 0, y1, -0.35, 0, STONE, "piedra", True)
            k.box(a, b, 0, s, -0.35, 0, STONE, "piedra", True); k.box(a, b, t, y1, -0.35, 0, STONE, "piedra", True)
            k.hit(a, b, s, t, -0.25, -0.15)
            for z in (0.0, -0.4):
                k.box(a - 0.22, a, s - 0.2, t + 0.22, z, z + 0.06, WHITE, "plaster"); k.box(b, b + 0.22, s - 0.2, t + 0.22, z, z + 0.06, WHITE, "plaster")
                k.box(a, b, t, t + 0.22, z, z + 0.06, WHITE, "plaster"); k.box(a - 0.1, b + 0.1, s - 0.2, s, z - 0.05, z + 0.12, WHITE, "plaster")
            k.box(a, b, s, t, -0.2, -0.17, "#7d8790", "glass")
            for i in range(3):
                xx = a + (b - a) * i / 2
                k.box(xx - 0.06, xx + 0.06, s, t, -0.25, -0.1, wood)
            for i in range(4):
                yy = s + (t - s) * i / 3
                k.box(a, b, yy - 0.04, yy + 0.04, -0.24, -0.12, wood)
            x = b
        k.box(x, ln, 0, y1, -0.35, 0, STONE, "piedra", True)
    pierced(o.side((X1, ZF), (X1, Z0)), 12.5, [(2.2, 3.7, 1.7, 3.4), (5.6, 7.1, 1.7, 3.4), (9.0, 10.5, 1.7, 3.4)])
    pierced(o.side((X0, Z0), (X0, ZF)), 12.5, [(2.4, 3.9, 1.7, 3.4), (8.6, 10.1, 1.7, 3.4)])
    d0, d1 = -13.7, -11.3                            # puerta
    fw = o.side((X0, ZF), (X1, ZF))                  # x' = x + 25
    a, b = d0 - X0, d1 - X0
    for q0, holes, q1 in ((0, [(2.0, 3.8, 1.5, 3.35)], a), (b, [(3.4 - 0.0, 5.0, 1.2, 3.35)], 18 - b)):
        s = o.side((X0 + q0, ZF), (X0 + (a if q0 == 0 else 18), ZF)); pierced(s, q1, holes)
    fw.prof([(a, H), (a, 2.7)] + [((a + b) / 2 - 1.2 * math.cos(math.pi * i / 10), 2.7 + 0.75 * math.sin(math.pi * i / 10)) for i in range(11)] + [(b, 2.7), (b, H)], -0.35, 0, STONE, "piedra")
    fw.hit(a, b, 3.3, H, -0.35, 0)
    for x in (a, b - 0.1):
        fw.box(x, x + 0.1, F, 2.75, -0.3, 0.05, wood)
    for x0_, x1_ in ((a - 0.9, a - 0.02), (b + 0.02, b + 0.9)):    # hojas abiertas contra la pared
        fw.box(x0_, x1_, F, 2.95, 0.03, 0.1, "#8a5a35", "door")
    # galería: pilares de piedra, viga blanca con canes y balaustrada
    px = [X0 + 0.4, -19.6, -15.6, -9.4, X1 - 0.4]
    for x in px:
        o.box(x - 0.38, x + 0.38, F, H - 0.35, ZG - 0.8, ZG - 0.05, STONE, "piedra", True); o.box(x - 0.45, x + 0.45, H - 0.5, H - 0.3, ZG - 0.86, ZG + 0.02, WHITE, "plaster")
    o.box(X0, X1, H - 0.3, H, ZG - 0.7, ZG - 0.1, "#e3dac8", "piedra")
    o.box(X0, X1, H - 0.02, H + 0.02, ZF, ZG, "#efe9da", "plaster")
    for i in range(20):
        o.box(X0 + 0.4 + i * 0.9, X0 + 0.55 + i * 0.9, H - 0.18, H, ZG - 0.1, ZG + 0.75, wood)

    def balusters(k, x0, x1):
        k.box(x0, x1, F + 0.75, F + 0.9, -0.12, 0.12, WHITE, "plaster"); k.box(x0, x1, F, F + 0.12, -0.12, 0.12, WHITE, "plaster")
        for i in range(int((x1 - x0) / 0.28)):
            k.cyl(x0 + 0.16 + i * 0.28, F + 0.1, 0, 0.06, 0.66, WHITE, "plaster")
        k.hit(x0, x1, F, F + 0.95, -0.12, 0.12)
    g = o.side((X0, ZG - 0.4), (X1, ZG - 0.4))
    for p0, p1 in ((px[0], px[1]), (px[1], px[2]), (px[3], px[4])):
        balusters(g, p0 + 0.38 - X0, p1 - 0.38 - X0)
    for p, q in (((X1 - 0.4, ZG - 0.8), (X1 - 0.4, ZF)), ((X0 + 0.4, ZF), (X0 + 0.4, ZG - 0.8))):
        balusters(o.side(p, q), 0, 2.1)
    # escalinata con alas bajas y macetones
    o.stairs(px[2] + 0.5, px[3] - 0.5, ZG + 2.0, ZG, F, 5, STONE)
    for x, s in ((px[2] + 0.2, 1), (px[3] - 0.2, -1)):
        k = o.side((x, ZG + 0.1), (x, ZG + 2.3)) if s > 0 else o.side((x, ZG + 2.3), (x, ZG + 0.1))
        q = [(0, 0), (2.2, 0), (2.2, 0.4), (1.2, 0.62), (0, 1.05)] if s > 0 else [(0, 0), (2.2, 0), (2.2, 1.05), (1.0, 0.62), (0, 0.4)]
        k.prof(q, -0.18, 0.18, STONE, "piedra"); k.prof([(p[0], p[1]) for p in q[2:]] + [(p[0], p[1] + 0.1) for p in q[2:][::-1]], -0.22, 0.22, WHITE, "plaster")
        k.hit(0, 2.2, 0, 0.8, -0.18, 0.18)
        o.box(x - 0.42, x + 0.42, 0, 0.6, ZG + 2.3, ZG + 3.1, STONE, "piedra", True); o.box(x - 0.5, x + 0.5, 0.6, 0.72, ZG + 2.22, ZG + 3.18, WHITE, "plaster")
        o.cyl(x, 0.72, ZG + 2.7, 0.3, 0.5, WHITE, "plaster")
        for i in range(7):                           # planta del macetón
            t = math.tau * i / 7
            o.face([(x, 1.2, ZG + 2.7), (x + 0.5 * math.cos(t), 2.0, ZG + 2.7 + 0.5 * math.sin(t)), (x + 0.75 * math.cos(t + 0.3), 1.75, ZG + 2.7 + 0.75 * math.sin(t + 0.3))], "#5d7f45", "leaves", 1.0)
    # techos de teja: faldón bajo con alero, hastiales curvos y cuerpo alto
    hip(o, X0 - 1.0, X1 + 1.0, Z0 - 1.0, ZG + 1.0, H, 5.35, 3.6)
    o.slab([(X0 - 1, ZG + 1), (X1 + 1, ZG + 1), (X1 + 1, Z0 - 1), (X0 - 1, Z0 - 1)], H - 0.03, H, "#8a5a3c", "#efe3cf", "plain")
    for p, q in (((X0 - 1, ZG + 1), (X1 + 1, ZG + 1)), ((X1 + 1, ZG + 1), (X1 + 1, Z0 - 1)), ((X0 - 1, Z0 - 1), (X0 - 1, ZG + 1))):
        k = o.side(p, q); k.box(0, math.dist(p, q), H - 0.1, H + 0.08, -0.05, 0.08, "#a5452f", "metal")
    ax0, ax1, az0, az1 = X0 + 2.9, X1 - 2.9, Z0 + 2.9, ZG - 3.0

    def gable(k, ln, win=True):
        """Muro de piedra con hombros curvos en las puntas y ventanita en el medio."""
        s = [(0, 4.6), (0, 5.5), (0.5, 5.75), (0.9, 6.3), (1.5, 6.75), (2.3, 6.9), (3.0, 6.75), (3.5, 6.45), (4.0, 6.3)]
        k.prof(s + [(ln - x, y) for x, y in s[::-1]], -0.35, 0, STONE, "piedra")
        cap = s[1:] + [(ln - x, y) for x, y in s[::-1][:-1]]
        for p, q in zip(cap, cap[1:]):
            bar(k, *p, *q, -0.17, 0.12, "#8f7f68", "piedra")
        if win:
            m = ln / 2
            k.box(m - 0.95, m + 0.95, 5.3, 6.2, 0, 0.04, "#ecd3c6", "brick"); k.box(m - 0.7, m + 0.7, 5.35, 6.05, 0.04, 0.07, "#7d3a34", "glass"); k.box(m - 0.04, m + 0.04, 5.35, 6.05, 0.07, 0.1, wood)
    gable(o.side((ax0, az1), (ax1, az1)), ax1 - ax0); gable(o.side((ax1, az1), (ax1, az0)), az1 - az0); gable(o.side((ax0, az0), (ax0, az1)), az1 - az0); gable(o.side((ax1, az0), (ax0, az0)), ax1 - ax0, False)
    hip(o, ax0 + 2.2, ax1 - 2.2, az0 - 0.3, az1 + 0.45, 6.25, 7.9, 3.9)
    # adentro: vigas, cortinado, pared de piedra, mesas redondas con mantel y sillas transparentes
    for i in range(7):
        o.box(X0 + 0.4, X1 - 0.4, H - 0.28, H - 0.04, Z0 + 1.2 + i * 1.8, Z0 + 1.42 + i * 1.8, wood, "slats")
    n = 26
    for i in range(n):                               # cortinas azul-violeta plisadas
        x = -20.5 + 9.0 * i / n
        o.box(x, x + 9.0 / n, F, 3.6, Z0 + 0.35, Z0 + (0.5 if i % 2 else 0.42), "#5a4fc0" if i % 2 else "#463ca6")
    o.box(-20.8, -11.2, 3.45, 3.8, Z0 + 0.35, Z0 + 0.6, WHITE, "plaster"); o.box(-20.5, -11.5, F, F + 0.25, Z0 + 0.5, Z0 + 2.2, "#efece6", "slats", True)
    o.box(-17.2, -14.8, F + 0.25, F + 1.05, Z0 + 1.0, Z0 + 1.7, "#f6f4f0", "plain", True); o.cyl(-16, F + 0.25, Z0 + 0.75, 0.5, 1.7, "#f2efe8")
    for x in (-19.6, -12.4):
        o.cyl(x, F + 0.25, Z0 + 1.2, 0.16, 1.0, WHITE); o.ball(x, F + 1.45, Z0 + 1.2, 0.33, "#f2f4ee", "leaves")
    o.box(X0 + 0.4, X0 + 0.5, 2.3, 3.2, -20.6, -19.0, "#15161a")   # televisor
    tables = [(-22.4, -19.8), (-22.4, -15.4), (-18.2, -20.0), (-18.4, -15.8), (-9.6, -19.8), (-9.6, -15.4)]
    chairs = []
    for tx, tz in tables:
        o.cyl(tx, F, tz, 0.86, 0.76, "#f4f3f0"); o.cyl(tx, F + 0.76, tz, 0.9, 0.02, "#fbfaf7"); o.hit(tx - 0.7, tx + 0.7, F, F + 0.8, tz - 0.7, tz + 0.7)
        o.cyl(tx, F + 0.78, tz, 0.07, 0.35, "#dfe6ea", "glass"); o.ball(tx, F + 1.25, tz, 0.17, "#f4f6ec", "leaves")
        for i in range(6):
            t = math.tau * i / 6 + 0.35
            cx, cz = tx + 1.32 * math.cos(t), tz + 1.32 * math.sin(t)
            k = o.side((cx + 0.22 * math.sin(t), cz - 0.22 * math.cos(t)), (cx - 0.22 * math.sin(t), cz + 0.22 * math.cos(t)))
            s = 1 if (o.w(cx, cz)[0] - k.o[0]) is not None else 1
            k.box(0, 0.44, F + 0.42, F + 0.48, -0.22, 0.22, "#2a2b30")
            for xx in (0.02, 0.42):
                for zz in (-0.2, 0.2):
                    k.box(xx - 0.02, xx + 0.02, F, F + 0.42, zz - 0.02, zz + 0.02, "#e9edf6")
            chairs.append((tx, tz, cx, cz, t))
            bx, bz = tx + 1.54 * math.cos(t), tz + 1.54 * math.sin(t)
            k = o.side((bx + 0.22 * math.sin(t), bz - 0.22 * math.cos(t)), (bx - 0.22 * math.sin(t), bz + 0.22 * math.cos(t)))
            for xx in (0.02, 0.15, 0.29, 0.42):
                k.box(xx - 0.018, xx + 0.018, F + 0.45, F + 0.98, -0.02, 0.02, "#f1f4fb")
            k.box(0, 0.44, F + 0.94, F + 1.0, -0.025, 0.025, "#f1f4fb")
    # jardín: juego de sillones, cubos, arco de ceremonia, esferas y guirnaldas
    sofa = lambda k, w: (k.box(0, w, 0.18, 0.45, 0, 0.75, "#f1ede4", "plaster", True), k.box(0, w, 0.45, 0.95, 0, 0.16, "#f1ede4", "plaster"), k.box(-0.1, 0, 0, 0.68, 0, 0.75, wood), k.box(w, w + 0.1, 0, 0.68, 0, 0.75, wood), k.box(0, w, 0.95, 1.02, 0, 0.12, wood))
    seats = []
    for p, q, w, n in (((-1.0, -13.0), (-1.0, -15.2), 2.2, 2), ((-1.0, -16.4), (-1.0, -17.4), 1.0, 1), ((-1.0, -18.4), (-1.0, -20.4), 2.0, 2)):
        k = o.side(q, p); sofa(k, w)                   # de espaldas a Yrigoyen
        for i in range(n):
            seats.append((k, w * (i + 0.5) / n))
    for z in (-13.6, -15.2, -16.9, -19.2):
        o.box(-3.4, -2.9, 0, 0.45, z - 0.25, z + 0.25, "#f6f4ee", "plaster", True)
    for s in (-1, 1):
        k = o.side((-4.2, -26), (-1.8, -26)); bar(k, 1.2 + s * 1.1, 0, 1.2 + s * 0.7, 2.4, 0, 0.09, "#a9794f"); bar(k, 1.2 + s * 0.7, 2.4, 1.2, 2.75, 0, 0.09, "#a9794f")
    k.face([(0.5, 2.45, 0.05), (2.0, 2.45, 0.05), (2.1, 0.5, 0.12), (1.75, 1.7, 0.1)], "#f2f0ee")
    for i in range(6):
        o.ball(-16.8 + 0.2 * i, 0.12, -7.0 + i * 1.15, 0.24, "#fbf8ee", "luz"); o.luz(-16.8 + 0.2 * i, 0.3, -7.0 + i * 1.15, 3, "#fff0c8", 0.3, 0.7, 1)
    trees = [(-2.2, -9.8, "pindo"), (-4.6, -22.8, "palm"), (1.6, -11.5, "palm"), (3.0, -22.5, "pindo"), (0.2, -28.2, "tipa"), (-20.5, -5.6, "palm"), (-28.5, -8, "tipa"), (-29, -21, "tall"), (0.8, -4.6, "bush"), (-0.9, -3.2, "bush"), (1.9, -7.6, "bush"), (-22.6, -7.6, "bush"), (-24.4, -7.4, "bush"),
             (-5.8, -14.4, "bush"), (-5.8, -18, "bush"), (-5.8, -21.6, "bush"), (2.6, -15.5, "bush"), (3.4, -18.6, "bush"), (-31.5, -3, "tipa")]
    pts = [(-2.2, -9.8, 5.0), (1.6, -11.5, 4.6), (3.0, -22.5, 5.0), (-4.6, -22.8, 4.7), (-2.2, -9.8, 5.0)]
    for (xa, za, ya), (xb, zb, yb) in zip(pts, pts[1:]):
        n = max(3, int(math.hypot(xb - xa, zb - za) / 1.1))
        for i in range(1, n):
            t = i / n
            o.ball(xa + (xb - xa) * t, ya + (yb - ya) * t - 3.2 * t * (1 - t), za + (zb - za) * t, 0.07, "#ffe9a8", "luz"); o.luz(xa + (xb - xa) * t, ya + (yb - ya) * t - 3.2 * t * (1 - t), za + (zb - za) * t, 5, "#ffcf7a", 0.16, 0.34)
    # noche: reflectores cálidos contra la piedra, salón y galería prendidos y azul alrededor de todo
    for x in (-23.5, -17.6, -12.5, -8.4):
        o.luz(x, 3.5, ZG - 1.6, 5.0, "#ffb45e", 0.9, 0.5)
    for x, z in ((-22, -20), (-22, -15.5), (-16, -20), (-16, -15.5), (-10, -20), (-10, -15.5)):
        o.luz(x, 3.4, z, 7, "#ffd9a0", 0.6, 0.4, 4)
    for x, z in ((X1 + 0.7, -13.4), (X1 + 0.7, -17.2), (X1 + 0.7, -20.9), (X1 + 0.7, -24.4), (-24, ZG + 0.7), (-20, ZG + 0.7), (-9, ZG + 0.7), (X0 - 0.7, -12), (X0 - 0.7, -17), (X0 - 0.7, -23),
                 (-20, Z0 - 0.7), (-13, Z0 - 0.7), (-3, -8), (0.6, -14), (0.8, -20), (-3.4, -25.4), ((-9.6) - 1.6, -1.4), ((-4.4) + 1.6, -1.4), (-27, -4), (-18, -3)):
        o.luz(x, 0.25, z, 7.0, "#1c3cff", 3.4, 0.8, 4.4)
    # cierre: pilares de piedra con remate blanco, portón de hierro sobre Alsina y reja oscura
    G0, G1 = -9.6, -4.4
    for x in (G0 - 0.5, G1 + 0.5):
        o.box(x - 0.5, x + 0.5, 0, 2.35, -0.9, 0.0, STONE, "piedra", True); o.box(x - 0.62, x + 0.62, 2.35, 2.55, -1.02, 0.12, WHITE, "plaster")
    o.cyl(G1 + 0.5, 2.55, -0.45, 0.07, 0.35, "#6b675e"); o.box(G1 + 0.3, G1 + 0.7, 2.9, 3.4, -0.65, -0.25, "#ffe7b0", "luz"); o.luz(G1 + 0.5, 3.15, -0.45, 9, "#ffd08a", 0.8, 0.9); o.box(G1 + 0.22, G1 + 0.78, 3.4, 3.5, -0.73, -0.17, "#8f8a80")
    q = [(G1 + 1.0, 0), (G1 + 2.7, 0), (G1 + 2.7, 1.0), (G1 + 2.1, 1.15), (G1 + 1.5, 1.5), (G1 + 1.0, 2.2)]
    o.prof(q, -0.65, -0.25, STONE, "piedra"); o.hit(G1 + 1, G1 + 2.7, 0, 1.6, -0.65, -0.25)
    for x, s in ((G0, 1), (G1, -1)):                 # hojas abiertas hacia adentro
        k = o.side((x, -3.0), (x, -0.6)) if s > 0 else o.side((x, -0.6), (x, -3.0))
        k.box(0, 2.4, 0.1, 0.62, -0.03, 0.03, "#4d4640", "metal"); k.box(0, 2.4, 1.85, 1.92, -0.03, 0.03, "#3f3a36", "metal"); bars(k, 0.05, 2.35, 0.6, 2.1, 0, "#3f3a36", 0.17, 0.035); k.hit(0, 2.4, 0, 2, -0.05, 0.05)
    a = lambda x, z: (((x - o.o[0]) * o.r[0] + (z - o.o[1]) * o.r[1]), ((x - o.o[0]) * o.f[0] + (z - o.o[1]) * o.f[1]))
    yr = [a(*p) for p in LineString(ROAD).buffer(7.1).exterior.coords]
    side_ = LineString(ROAD).buffer(7.1).boundary.intersection(box(240, 733, 268, 763.4))
    side_ = max(getattr(side_, "geoms", [side_]), key=lambda s: s.length if s.centroid.x < 266.5 else 0)
    run = [a(*p) for p in side_.simplify(0.15).coords]
    if run[0][1] < run[-1][1]:
        run = run[::-1]                              # del frente hacia el fondo
    fence = [(G1 + 2.7, -0.45), (run[0][0] - 1.0, -0.6)] + run
    for p, q in zip(fence, fence[1:]):
        ln = math.dist(p, q)
        if ln < 0.05:
            continue
        k = o.side(p, q)
        k.box(0, ln, 0, 0.4, -0.15, 0.1, "#ecd3c6", "brick"); k.box(0, ln, 0.55, 0.62, -0.03, 0.03, "#2e2b29", "metal"); k.box(0, ln, 1.85, 1.92, -0.03, 0.03, "#2e2b29", "metal"); bars(k, 0.05, ln, 0.4, 2.15, 0.0, "#2e2b29", 0.17, 0.035); k.hit(0, ln, 0, 2.1, -0.12, 0.05)
    k = o.side((-35, -0.3), (G0 - 1, -0.3)); k.box(0, G0 + 34, 0, 1.7, -0.3, 0, STONE2, "piedra", True); k.box(0, G0 + 34, 1.7, 1.8, -0.36, 0.06, WHITE, "plaster")
    end = run[-1]
    k = o.side(end, (-35, end[1])); k.box(0, end[0] + 35, 0, 2.2, -0.25, 0, "#d3ccbd", "plaster", True)
    k = o.side((-35, end[1]), (-35, -0.3)); k.box(0, -0.3 - end[1], 0, 2.2, -0.25, 0, "#d3ccbd", "plaster", True)
    # suelos
    lot = Polygon(o.poly([(-35.2, 0), (run[0][0] - 1.2, 0)] + [(x + 0.1, z) for x, z in run] + [(-35.2, end[1])])).buffer(0)
    drive = Polygon(o.poly([(G0, 0.3), (G1, 0.3), (G1 + 0.4, -4), (px[3] + 0.4, ZG + 1.9), (px[2] - 0.6, ZG + 1.9), (G0 - 0.6, -4)]))
    # invitados: [x, z de los pies, mira hacia x, z, alto del piso, alto del asiento, x, z por donde llegan]
    guests, gate = [], o.w((G0 + G1) / 2, -4.2)
    for k, xx in seats:
        foot, look = k.w(xx, 1.05), k.f
        guests.append([*foot, round(look[0], 3), round(look[1], 3), 0.0, 0.47, *gate])
    door = o.w((d0 + d1) / 2, ZG + 2.6)
    for tx, tz, cx, cz, t in chairs:
        if (tx, tz) in (tables[2], tables[3], tables[5]) and round((t - 0.35) / (math.tau / 6)) % 2 == 0:
            fx, fz = tx + 0.98 * math.cos(t), tz + 0.98 * math.sin(t)
            look = [o.r[i] * -math.cos(t) + o.f[i] * -math.sin(t) for i in (0, 1)]
            guests.append([*o.w(fx, fz), round(look[0], 3), round(look[1], 3), F, 0.45, *door])
    return {"aclarar": 0.62, "vereda_min": 3.0, "zona": [[round(v, 2) for v in q] for q in lot.exterior.coords[:-1]], "piezas": o.out(), "arboles": [(*o.w(x, z), t) for x, z, t in trees], "arboles_fijos": True,
            "suelo": soil("concrete", Polygon(o.poly([(X0, ZG), (X1, ZG), (X1, Z0), (X0, Z0)]))) + soil("lajas", drive) + soil("green", lot), "asientos": guests,
            "sin_arboles": [o.poly([(G0 - 1, -3), (G1 + 1, -3), (G1 + 1, 7), (G0 - 1, 7)])]}


# ---------------------------------------------------------------- comercios y casas de la costanera (vereda oeste)

def _west(d):
    """Marco sobre la vereda oeste entre Alsina y Goycoechea: d metros al sur de Alsina; x = derecha (norte) de quien mira la fachada."""
    u = (-0.5224, 0.8527)
    return Obra((259.2 + u[0] * d - u[1] * 6.9, 773.5 + u[1] * d + u[0] * 6.9), (-u[0], -u[1]))


def restaurante() -> dict:
    o = _west(36)
    br, wh = "#e6c8b8", "#efe9dd"
    for x0, x1, h in ((1, 9, 5.0), (9, 16, 4.4), (16, 23, 5.0)):             # casa vieja de ladrillo y revoque blanco
        o.box(x0, x1, 0, h, -14, -6 if x0 != 9 else -7, br, "brick", True)
        z = -6 if x0 != 9 else -7
        m = (x0 + x1) / 2
        o.box(x0 - 0.1, x1 + 0.1, h - 0.7, h, z - 0.3, z + 0.12, wh, "plaster"); o.box(x0, x1, 0, 0.7, z, z + 0.08, wh, "plaster")
        if x0 != 9:
            o.prof([(x0 + 0.6, h), (x1 - 0.6, h), (x1 - 0.6, h + 0.5), (m + 1.8, h + 0.5), (m + 1.8, h + 1.0), (m + 0.8, h + 1.0), (m + 0.8, h + 1.4), (m - 0.8, h + 1.4), (m - 0.8, h + 1.0), (m - 1.8, h + 1.0), (m - 1.8, h + 0.5), (x0 + 0.6, h + 0.5)], z - 0.3, z + 0.1, wh, "plaster")
            for s in (-0.5, 0, 0.5):
                o.box(m + s - 0.08, m + s + 0.08, h + 0.1, h + 0.9, z + 0.1, z + 0.15, br)
        for x in ((m - 2.4, m + 0.6) if x0 != 9 else (m - 0.9,)):
            o.box(x - 0.15, x + 1.95, 0.7 if x0 != 9 else 0, 3.1, z, z + 0.07, wh, "plaster"); o.box(x, x + 1.8, 0.95 if x0 != 9 else 0.05, 2.9, z + 0.07, z + 0.1, "#5f5148" if x0 == 9 else GLASS, "door" if x0 == 9 else "glass")
    for x in (0.4, 4.6, 8.8, 14.8, 19, 23.2):                                # muro bajo con pilares y baranda
        o.box(x - 0.3, x + 0.3, 0, 1.5, -0.7, -0.1, br, "brick", True); o.box(x - 0.4, x + 0.4, 1.5, 1.65, -0.8, 0, wh, "plaster")
    for x0, x1 in ((0.7, 4.3), (4.9, 8.5), (15.1, 18.7), (19.3, 22.9)):
        o.box(x0, x1, 0, 0.6, -0.55, -0.25, br, "brick", True); bars(o, x0, x1, 0.6, 1.3, -0.4, "#26282b", 0.2); o.box(x0, x1, 1.3, 1.36, -0.43, -0.37, "#26282b"); o.hit(x0, x1, 0.6, 1.4, -0.45, -0.35)
    for x in (24.2, 27.6, 31):                                               # pérgola y cerco de madera
        o.box(x - 0.1, x + 0.1, 0, 2.9, -0.5, -0.3, "#7a5636", "slats", True); o.box(x - 0.1, x + 0.1, 0, 2.9, -5.5, -5.3, "#7a5636", "slats", True); o.box(x - 0.08, x + 0.08, 2.9, 3.05, -5.8, 0, "#7a5636", "slats")
    for i in range(12):
        o.box(23.9, 31.3, 3.05, 3.12, -5.6 + i * 0.48, -5.5 + i * 0.48, "#8d6845", "slats")
    o.box(24.3, 30.9, 0, 1.7, -0.45, -0.36, "#8d6845", "slats", True); o.box(25, 30.2, 1.8, 2.5, -0.42, -0.34, "#3a2a20"); o.text(27.6, 2.15, -0.32, "CARNES A LA ESTACA", 4.6, "#f2e2bd")
    for x in (26, 29):
        _table(o, x, -3, 0, "#7a5636", "#a37a52")
    for x in (10.2, 13.6):                                                   # pizarras
        o.box(x - 0.35, x + 0.35, 0.1, 1.1, -1.4, -1.34, "#22262a", gx=-10); o.box(x - 0.4, x + 0.4, 0.05, 0.12, -1.6, -1.2, "#8d6845")
    lot = Polygon(o.poly([(0, 0), (31.4, 0), (31.4, -15), (0, -15)]))
    return {"aclarar": 0.62, "vereda_min": 3.0, "zona": o.poly([(-0.2, 0), (31.6, 0), (31.6, -15), (-0.2, -15)]), "piezas": o.out(), "suelo": soil("lajas", Polygon(o.poly([(9, 0), (14.6, 0), (14.6, -7), (9, -7)]))) + soil("concrete", Polygon(o.poly([(23.6, 0), (31.4, 0), (31.4, -6), (23.6, -6)]))) + soil("green", lot),
            "arboles": [(*o.w(x, z), t) for x, z, t in ((3, -3, "palm"), (20.6, -3, "palm"), (7.4, -3.4, "bush"), (17, -3.2, "bush"), (26, -9.5, "tipa"))], "arboles_fijos": True}


def muro_gris() -> dict:
    """Muro con pilares de piedra, entrada retirada en ángulo con portones grises y galpón blanco detrás."""
    o = _west(68)
    gr = "#9b9d9f"
    for x0, x1 in ((0, 7), (15, 26)):
        o.box(x0, x1, 0, 2.8, -0.3, 0, gr, "plaster", True); o.box(x0, x1, 0, 0.7, 0, 0.1, STONE, "piedra"); o.box(x0, x1, 2.8, 2.9, -0.36, 0.06, "#c9c9c6")
        for i in range(int((x1 - x0) / 3.5) + 1):
            x = x0 + (x1 - x0) * i / int((x1 - x0) / 3.5)
            o.box(x - 0.3, x + 0.3, 0, 3.1, -0.42, 0.16, STONE, "piedra", True)
    for p, q in (((7, 0), (8.4, -3.4)), ((13.6, -3.4), (15, 0))):
        k = o.side(p, q); k.box(0, math.dist(p, q), 0, 2.8, -0.3, 0, gr, "plaster", True)
    o.box(8.4, 13.6, 0, 2.9, -3.55, -3.4, "#7b7f84", "metal", True)
    for i in range(5):
        o.box(8.4 + i * 1.3 - 0.05, 8.4 + i * 1.3 + 0.05, 0, 2.95, -3.4, -3.34, "#5c6065")
    o.box(3, 21, 0, 4.4, -15.5, -6.5, "#eeece6", "plaster", True); o.prof([(3, 4.4), (21, 4.4), (12, 6.8)], -6.8, -6.5, "#eeece6", "plaster")
    for s in (-1, 1):
        o.face([(12 + s * 9.4, 4.3, -6.2), (12, 6.85, -6.2), (12, 6.85, -15.8), (12 + s * 9.4, 4.3, -15.8)], "#c9ccce", "corrugated", 2.0)
    z = o.poly([(-0.3, 0), (26.4, 0), (26.4, -16), (-0.3, -16)])
    return {"aclarar": 0.62, "vereda_min": 3.0, "zona": z, "piezas": o.out(), "suelo": soil("concrete", Polygon(z)), "arboles": [(*o.w(24, -9), "tall"), (*o.w(1, -10), "round")], "arboles_fijos": True}


def amarilla() -> dict:
    """Fachada ocre de la esquina noroeste de Yrigoyen y Goycoechea, con muro oscuro a continuación."""
    a, b = (181.6, 850.7), (197.4, 856.9)
    oc, wh = "#d9a63c", "#f2efe4"
    det = [B(0, 17, 4.5, 4.9, 0, 0.3, wh, "plaster"), B(0, 17, 0, 0.6, 0, 0.1, "#a97c2c", "plaster")]
    for i in range(5):
        x = 0.7 + i * 3.3
        det += [B(x - 0.35, x - 0.1, 0.6, 4.5, 0, 0.12, "#e6b85a", "plaster"), P(x + 0.1, x + 2.5, 0.8, 4.2, "#c9932f", "plaster")]
        det += [B(x + 0.5, x + 2.1, 0.05, 2.7, 0.04, 0.1, "#efece2", "door")] if i == 2 else [B(x + 0.5, x + 2.1, 1.1, 2.9, 0.04, 0.1, wh, "shutter"), B(x + 0.4, x + 2.2, 0.95, 1.1, 0, 0.18, wh)]
    fr = [front("amarilla", a, b, 9, 4.9, oc, det), front("amarilla-muro", (171.4, 846.7), (181.4, 850.6), 8, 3.4, "#4a4642", [P(3, 7, 0.05, 2.7, "#6b6660", "shutter", 2)])]
    e = Obra((198.2, 857.2), (0.5224, -0.8527))                              # el costado sobre Yrigoyen, mismo tratamiento
    e.box(0, 8.6, 0, 4.9, -1.2, 0, oc, "plaster", True); e.box(0, 8.6, 4.5, 4.9, 0, 0.25, wh, "plaster")
    for x in (1.2, 5.2):
        e.box(x, x + 1.8, 1.1, 2.9, 0, 0.08, wh, "shutter")
    z = [[171, 846.4], [198.4, 857.4], [203.6, 848.9], [196, 842], [176, 835]]
    return {"aclarar": 0.62, "vereda_min": 3.0, "zona": z, "frentes": fr, "piezas": e.out(), "suelo": soil("concrete", Polygon(z)), "arboles": [(192, 844.6, "round")], "arboles_fijos": True}


# ---------------------------------------------------------------- costanera

def costanera() -> dict:
    road, river = LineString(ROAD), LineString(RIVER)
    rdj = LineString([(214.8, 476.2), (240.6, 534.8), (277.8, 618.7), (301.7, 675), (327.8, 734.2)])
    goy = LineString([(190, 857.5), (201.8, 867.2), (215.9, 879.1), (225.5, 888.3), (258, 921)])
    z = Polygon(ROAD + RIVER[::-1] + [(181, 500), (150, 500)]).buffer(0).union(river.buffer(11.5)).intersection(box(148, 500.0, 330, 880)).difference(unary_union([rdj.buffer(6.3), goy.buffer(6.0, cap_style="flat")]))
    z = max(getattr(z, "geoms", [z]), key=lambda g: g.area).simplify(0.1)
    bed, way = river.buffer(7.0), LineString(FOOTWAY).buffer(1.15, cap_style="flat")
    u = lambda s: road.interpolate(s)

    def cross(s, w):
        p, q = u(s - 0.5), u(s + 0.5)
        tx, tz = q.x - p.x, q.y - p.y
        n = math.hypot(tx, tz)
        return LineString([(u(s).x - tz / n * 1, u(s).y + tx / n), (u(s).x + tz / n * 13, u(s).y - tx / n * 13)]).buffer(w / 2, cap_style="flat"), (tz / n, -tx / n)
    plz, plz_r = Point(253.6, 806.2), 4.7                                    # plazoleta del algarrobo
    mir_n = cross(236, 1)[1]                                                 # mirador semicircular de piedra (captura 38)
    mir = Point(u(236).x + mir_n[0] * 7.6, u(236).y + mir_n[1] * 7.6)
    layby = Point(184, 556).buffer(9.5).intersection(road.buffer(13.0))
    off = unary_union([bed, way, road.buffer(6.4)])
    disc = unary_union([plz.buffer(plz_r, 10), mir.buffer(5.2, 12)]).difference(off)
    grav = layby.intersection(z).difference(off)
    slate = road.buffer(9.0).intersection(z).difference(unary_union([off, disc, grav]))
    lawn = z.difference(unary_union([off, slate, disc, grav]))
    # bordes bajos de piedra entre lajas y césped, con pasos cada tanto
    gaps = [cross(s, 3.0)[0] for s in range(24, int(road.length) - 12, 30)]
    ends = [Point(ROAD[0]).buffer(15), Point(ROAD[-1]).buffer(17)]
    keep = z.buffer(-0.6).difference(unary_union(gaps + ends + [bed.buffer(0.7), way.buffer(1.6), disc.buffer(0.4), grav.buffer(0.3)]))
    low = strips(road.buffer(9.15).boundary.intersection(keep), 0.5, 0.4, STONE)
    ring = plz.buffer(plz_r + 0.1, 10).boundary.difference(unary_union([road.buffer(9.4), bed.buffer(0.4)]))
    low += strips(ring, 0.55, 0.45, STONE)
    low += strips(mir.buffer(5.3, 12).boundary.difference(unary_union([road.buffer(9.4), bed.buffer(0.4)])), 0.75, 0.45, STONE)
    # arbolado maduro
    o = Obra((0, 0), (1, 0))
    clear = unary_union([Point(188.6, 551.8).buffer(4), disc, way.buffer(1.4), grav.buffer(0.6)] + [Point(*FOOTWAY[1]).buffer(1)])
    ok = lawn.difference(clear).buffer(-0.8)
    trees, used = [], []
    kinds = ["eucalipto", "tipa", "eucalipto", "eucalipto", "tipa", "eucalipto", "sauce"]

    def plant(p, t, gap):
        if ok.contains(p) and all(p.distance(q) > gap for q in used):
            used.append(p); trees.append((round(p.x, 2), round(p.y, 2), t)); return True
        return False
    for q in ((268.4, 782.4), (272.2, 774.0)):                               # los dos troncos enormes que enmarcan el puente
        plant(Point(q), "eucalipto", 1.0)
    for i, s in enumerate(range(8, int(road.length) - 6, 10)):
        n = cross(s, 1)[1]
        for k in (11.4, 10.6, 10.1, 12.4):
            if plant(Point(u(s).x + n[0] * k, u(s).y + n[1] * k), kinds[i % 7] if s < 290 else "eucalipto", 6.5):
                break
        for k in (18.5, 17.2):                                               # segunda hilera donde hay lugar
            if plant(Point(u(s + 5).x + n[0] * k, u(s + 5).y + n[1] * k), kinds[(i + 3) % 7], 7.5):
                break
    for i, s in enumerate(range(6, int(river.length) - 6, 12)):              # orilla de enfrente
        if 56 < s < 186:                                                     # ahí van el mural, el edificio oscuro y la terraza (obras_costanera.py)
            continue
        p, q = river.interpolate(s), river.interpolate(s + 0.5)
        n = math.dist((p.x, p.y), (q.x, q.y))
        for k in (9.0, 9.8):
            if plant(Point(p.x + (q.y - p.y) / n * k, p.y - (q.x - p.x) / n * k), ("tipa", "tall", "sauce", "round")[i % 4], 6.0):
                break
    trees.append((round(plz.x + 0.6, 2), round(plz.y - 0.4, 2), "tipa"))
    bag = o.bag
    # estatua de piedra sobre pedestal, mirando a la calle
    s = Obra((188.6, 551.8), (0.636, 0.771), bag)
    cr, cr2 = "#e0d6bd", "#cdc2a6"
    s.box(-0.75, 0.75, 0, 0.25, -0.65, 0.65, "#a9a497", "concrete"); s.box(-0.55, 0.55, 0.25, 1.35, -0.45, 0.45, "#b9b3a4", "concrete", True); s.box(-0.65, 0.65, 1.35, 1.47, -0.55, 0.55, "#a9a497", "concrete")
    for x, y, zz, r, c in ((0.0, 1.75, 0, 0.42, cr), (0.13, 2.15, 0.05, 0.47, cr), (0.05, 2.6, 0.02, 0.38, cr2), (-0.12, 3.0, 0, 0.42, cr), (-0.05, 3.4, 0.08, 0.36, cr), (0.1, 3.86, 0.06, 0.27, cr), (0.3, 2.9, 0.3, 0.2, cr2), (0.1, 2.72, 0.42, 0.2, cr2), (-0.4, 2.8, 0.2, 0.2, cr2), (-0.28, 2.5, 0.36, 0.19, cr2), (0.02, 4.1, -0.06, 0.2, cr2)):
        s.ball(x, y, zz, r, c, "concrete")
    # paredón de piedra al pie de la plazoleta y bancos
    for ps in (150, 214, 262, 331):
        n = cross(ps, 1)[1]
        c = (u(ps).x + n[0] * 8.0, u(ps).y + n[1] * 8.0)
        b = Obra(c, (n[1], -n[0]), bag)
        b.box(-0.9, 0.9, 0.36, 0.46, -0.22, 0.22, "#8a6a4c", "slats", True); b.box(-0.75, -0.55, 0, 0.36, -0.2, 0.2, STONE, "piedra"); b.box(0.55, 0.75, 0, 0.36, -0.2, 0.2, STONE, "piedra")
    _alsina(bag)
    brush = [[*q, 9, 0.9] for q in ((268.6, 775.2, 270.6, 776.4), (266.6, 779.6, 268.8, 781.0))]
    return {"aclarar": 0.62, "vereda_min": 3.0, "zona": [[round(v, 2) for v in q] for q in z.exterior.coords[:-1]], "veredas_auto": ["lamp"], "piezas": o.out(), "arboles": trees, "arboles_fijos": True, "muritos": low, "pastos": brush,
            "suelo": soil("lajas", slate) + soil("lajas", disc) + soil("gravel", grav) + soil("green", lawn),
            "barandas": [{"p": [279, 780.5], "estilo": "nada"}, {"p": [222.4, 870], "estilo": "panel_verde"}, {"p": [207.5, 893.7], "estilo": "panel_verde"}]}


def _alsina(bag) -> None:
    """Puente peatonal colgante: dos pares de torres blancas, cables, barandas de caño y estribos de piedra. Se cruza a nivel."""
    o = Obra((270.6, 778.8), (19.6, 7.1), bag)
    wh, met = "#eceef0", "#7d8489"
    T0, T1, S = 6.9, 22.3, 1.28
    for i in range(38):                              # tablero de tablas
        x = T0 - 0.6 + i * 0.44
        o.box(x, x + 0.41, 0.0, 0.05, -1.02, 1.02, "#a9a59b" if i % 3 else "#9c978c", "concrete")
    for z in (-1.06, 1.06):
        o.box(T0 - 0.6, T1 + 0.6, -0.22, 0.06, z - 0.05, z + 0.05, met, "metal")
        o.rail(T0 - 3.2, T1 + 2.4, 0.03, z, met, 1.05, 1.5)
        n = 40
        for i in range(n):                           # barrotes finos
            x = T0 + (T1 - T0) * (i + 0.5) / n
            o.box(x - 0.012, x + 0.012, 0.1, 1.0, z - 0.012, z + 0.012, met, "metal")
    top, dip, m = 5.0, 1.55, (T0 + T1) / 2
    y = lambda x: dip + (top - dip) * ((x - m) / (T1 - m)) ** 2
    for z in (-S, S):
        for x in (T0, T1):
            o.cyl(x, 0, z, 0.17, 5.5, wh); o.cyl(x, 5.5, z, 0.2, 0.08, "#c9ccd0")
            o.box(x - 0.45, x + 0.45, 0, 0.35, z - 0.3, z + 0.3, STONE, "piedra"); o.hit(x - 0.2, x + 0.2, 0, 3, z - 0.18, z + 0.18)
            o.luz(x, 5.75, z, 10, "#ffe2b0", 0.6, 0.8)
            for yy in (4.35, 5.2):
                o.cyl(x, yy, z, 0.2, 0.14, "#4a5a6a", "metal")
        xs = [T0 + (T1 - T0) * i / 12 for i in range(13)]
        for p, q in zip(xs, xs[1:]):
            bar(o, p, y(p), q, y(q), z, 0.045, "#5b6268", "metal")
        for x in xs[1:-1]:                           # péndolas
            o.box(x - 0.012, x + 0.012, 0.05, y(x), z - 0.012, z + 0.012, "#5b6268", "metal")
        bar(o, T0, top, T0 - 5.2, 0.1, z, 0.045, "#5b6268", "metal"); bar(o, T1, top, T1 + 3.6, 0.1, z, 0.045, "#5b6268", "metal")
    for z0, z1 in ((-2.6, -1.35), (1.35, 2.6)):      # estribos
        o.box(T0 - 1.2, T0 + 0.6, 0, 0.7, z0, z1, STONE, "piedra", True); o.box(T1 - 0.5, T1 + 1.0, 0, 0.7, z0, z1, STONE, "piedra", True)
    for x, name in ((T0, True), (T1, False)):
        k = o.side((x, -S + 0.17), (x, S - 0.17))
        w = 2 * S - 0.34
        k.box(0, w, 4.3, 5.4, -0.05, 0.05, "#5f7486" if name else "#c3cad0", "metal")
        for yy in (4.26, 5.38):
            k.box(0, w, yy, yy + 0.08, -0.08, 0.08, "#3f4d5a", "metal")
        for bk, zz in ((False, 0.06), (True, -0.06)):
            if name:
                for yy, t, tw in ((5.15, "PUENTE", 1.05), (4.86, "PEATONAL", 1.4), (4.52, "ALSINA", 1.35)):
                    k.text(w / 2, yy, zz, t, tw, "#f3f5f6", bk)
            else:
                bar(k, 0.05, 4.36, w - 0.05, 5.36, zz, 0.06, "#4a5a6a"); bar(k, 0.05, 5.36, w - 0.05, 4.36, zz, 0.06, "#4a5a6a")


# ---------------------------------------------------------------- Maluf

def maluf() -> dict:
    """Edificio racionalista restaurado (blanco, aberturas tapiadas). Frente a Goycoechea, a la izquierda queda el arroyo."""
    o = Obra((193.4, 880.6), (-0.9196, -0.3929))
    w0, w1, sh = "#f3f0ea", "#e9e5dd", "#d9d4ca"
    H = 7.4
    body = [(0, -21), (13.4, -21), (13.4, -20)] + arc(25.4, -22, 2.0, 2.0, 90, 0) + [(27.4, -23.2)] + arc(32.6, -25.2, 2.0, 2.0, 90, 0) + [(34.6, -26.4)] + arc(37.4, -28.4, 2.0, 2.0, 90, 0) + [(39.4, -37), (0, -37)]
    walls(o, body, 0, H, w0, "plain"); o.slab(_ccw(body), H - 0.25, H - 0.15, "#d6d2c9", tex="roof_flat")
    # cuerpo bajo de la izquierda con punta redonda, y torre recta detrás del tambor
    low = [(-4.5, -16.8), (2.6, -16.8)] + arc(2.6, -18.6, 1.8, 1.8, 90, 0) + [(4.4, -21.2), (-4.5, -21.2)]
    walls(o, low, 0, 3.3, w0, "plain"); o.slab(_ccw(low), 3.1, 3.2, "#d6d2c9", tex="roof_flat"); walls(o, low, 3.2, 3.38, w1, "plain", 0.2, False, 0.06)
    walls(o, [(0, -20.6), (5.6, -20.6), (5.6, -27), (0, -27)], 3.2, H + 0.7, w0, "plain", 0.3, False); o.slab([(0, -20.6), (5.6, -20.6), (5.6, -27), (0, -27)], H + 0.6, H + 0.7, "#e4e0d7", tex="roof_flat")
    tower = [(6.2, -22), (12.4, -22), (12.4, -28), (6.2, -28)]
    walls(o, tower, H - 0.3, H + 1.3, w0, "plain", 0.3, False); o.slab(_ccw(tower), H + 1.2, H + 1.3, "#e4e0d7", tex="roof_flat")
    drum = arc(9.4, -21, 3.7, 2.3, 180, 0, 14)
    walls(o, drum + [(9.4, -22)], 3.1, H + 0.35, w0, "plain", 0.25, False); o.slab(_ccw(drum), H + 0.2, H + 0.35, "#e4e0d7", tex="roof_flat")
    walls(o, arc(9.4, -21, 2.6, 2.75, 150, 30, 8) + [(9.4, -21)], 4.0, 4.5, sh, "plain", 0.5, False)                     # antepecho curvo del tambor
    k = o.side((7.9, -18.95), (10.9, -18.95)); k.box(0.2, 2.8, 4.6, 5.9, 0.0, 0.04, sh, "plain"); k.box(0.35, 2.65, 4.7, 5.78, 0.04, 0.06, w0, "plain")
    # marquesina delgada y curva
    can = [(4.4, -21), (4.4, -18.4)] + arc(9.6, -18.4, 5.2, 1.9, 180, 0, 14) + [(14.8, -20), (13.4, -21)]
    o.slab(_ccw(can), 2.98, 3.14, "#efece4", "#e2ded4", "plain"); walls(o, can, 2.96, 3.16, w1, "plain", 0.12, False, 0.02)
    # entrada: puerta doble con ranuras horizontales y rendijas verticales a los lados
    k = o.side((4.4, -21), (13.4, -21))
    k.box(3.5, 5.9, 0, 2.45, 0, 0.08, "#f7f6f3"); k.box(4.66, 4.74, 0, 2.4, 0.08, 0.12, "#bdb9b0")
    for dx in (3.72, 4.9):
        for i in range(6):
            k.box(dx, dx + 0.78, 0.45 + i * 0.31, 0.65 + i * 0.31, 0.08, 0.1, "#25272a", "glass")
    for x in (1.7, 2.15, 2.6, 6.5, 6.95, 7.4):
        k.box(x, x + 0.18, 1.1, 2.4, 0, 0.03, "#15161a"); k.box(x + 0.18, x + 0.24, 1.05, 2.45, 0, 0.08, w1)

    def blind(q, x0, x1, y0, y1):
        """Ventana tapiada: paño apenas marcado, dintel y antepecho saliente."""
        q.box(x0, x1, y0, y1, 0, 0.03, w1, "plain"); q.box(x0 - 0.1, x1 + 0.1, y1, y1 + 0.09, 0, 0.14, w0, "plain"); q.box(x0 - 0.2, x1 + 0.2, y0 - 0.5, y0, 0, 0.42, sh, "plain"); q.box(x0 - 0.24, x1 + 0.24, y0, y0 + 0.07, 0, 0.48, w0, "plain")
    f1 = o.side((13.4, -20), (25.4, -20))
    for y in (1.35, 4.75):
        blind(f1, 1.6, 3.7, y, y + 1.15)
    f1.box(5.6, 6.5, 6.05, 6.45, 0, 0.03, "#15161a"); f1.box(0.0, 0.8, 5.5, 5.6, 0, 0.12, w0, "plain")
    for cx, cz in ((25.4, -22), (32.6, -25.2), (37.4, -28.4)):                                                       # antepechos que doblan la esquina
        for y in ((1.35, 4.75) if cx != 32.6 else ()):
            r = arc(cx, cz, 2.4, 2.4, 90, 4, 8)
            x = cx - 1.5
            q = [(x, cz + 2.0), (x, cz + 2.4)] + r + [(cx + 2.0, cz + 0.17), (cx + 0.4, cz)]
            walls(o, q, y - 0.5, y, sh, "plain", 0.4, False); o.slab(_ccw(q), y - 0.5, y + 0.04, w0, sh, "plain")
            q2 = [(x, cz + 2.0), (x, cz + 2.14)] + arc(cx, cz, 2.14, 2.14, 90, 4, 8) + [(cx, cz)]
            walls(o, q2, y + 1.15, y + 1.24, w1, "plain", 0.14, False)
    band = [(27.4, -23.2), (27.4, -22.8)] + arc(32.6, -25.2, 2.4, 2.4, 90, 0, 8) + [(34.6, -25.2), (32.6, -25.2)]
    walls(o, band, 4.15, 4.45, w1, "plain", 0.4, False); o.slab(_ccw(band), 4.15, 4.45, w0, sh, "plain")
    o.side((34.6, -26.4), (37.4, -26.4)).box(0.4, 1.3, 5.9, 6.3, 0, 0.03, "#15161a")
    # muro bajo del frente con pilar en la entrada, y senda de lajas
    for x0, x1 in ((-4, 6.4), (13.2, 25)):
        o.box(x0, x1, 0, 0.6, -0.95, -0.65, w1, "plain", True)
    o.box(12.4, 13.2, 0, 1.5, -1.2, -0.4, w0, "plain", True); o.box(12.3, 13.3, 1.5, 1.6, -1.3, -0.3, w1, "plain"); o.box(5.9, 6.4, 0, 0.9, -1.05, -0.55, w0, "plain", True)
    # gomería y locales a la derecha
    a, b = o.w(37, -6), o.w(49, -6)
    fr = [front("gomeria", a, b, 11, 4.4, "#c9a14a", [B(0, 12, 3.1, 4.2, 0, 0.3, "#d9a63c"), T(6, 3.65, "GOMERÍA", 4.6, "#26282b", 0.32), P(0.6, 5.4, 0.05, 2.9, "#3b3d41", "shutter", 2), P(6.4, 11.4, 0.05, 2.9, "#8a4a3a", "shutter", 2)])]
    for i in range(3):
        for j in range(4 - i):
            o.cyl(36.2, 0.22 * j, -5.4 + i * 0.7, 0.32, 0.2, "#222326", "rubber")
    pts = [(-6, -0.2), (50, -0.2), (50, -18), (41, -18), (41, -39), (-6, -39)]
    river = LineString([(215.9, 879.1), (211.8, 887.2), (200.7, 908.7), (193.6, 927.1), (180.3, 940.3)]).buffer(7.0)
    zone = Polygon(o.poly(pts)).difference(river)
    zone = max(getattr(zone, "geoms", [zone]), key=lambda g: g.area)
    path = Polygon(o.poly([(7.2, 0.2), (11.8, 0.2), (11.2, -17), (6.2, -17)])).union(Polygon(o.poly([(5, -16.6), (40, -18), (40, -20), (27, -20), (13.4, -19.9), (13.4, -21), (4.5, -21)])))
    ground = soil("concrete", Polygon(o.poly(body)).union(Polygon(o.poly(low)))) + soil("lajas", path) + soil("concrete", Polygon(o.poly([(36, 0), (50, 0), (50, -7), (36, -7)]))) + soil("gravel", Polygon(o.poly([(25.6, 0), (35.6, 0), (35.6, -9), (25.6, -9)]))) + soil("green", zone)
    trees = [(16.5, -7.5, "cedro"), (33.5, -12.5, "tipa"), (-2.6, -8.5, "tipa"), (4, -38.2, "cedro"), (30, -38.4, "cedro"), (19, -38.4, "tipa"), (22.5, -14, "bush"), (40, -20.5, "bush")]
    cars = [[o.w(28.4, -4.4), o.w(33, -4.4), 2, 90 - o.yaw]]
    return {"aclarar": 0.62, "vereda_min": 3.0, "zona": [[round(v, 2) for v in q] for q in zone.exterior.coords[:-1]], "frentes": fr, "piezas": o.out(), "suelo": ground, "arboles": [(*o.w(x, z), t) for x, z, t in trees], "arboles_fijos": True, "estacionados": cars,
            "sin_arboles": [o.poly([(6, 5.5), (13, 5.5), (13, -1), (6, -1)])]}


TODAS = {"yrigoyen": yrigoyen, "lubricentro": lubricentro, "salon": salon, "restaurante": restaurante, "muro_gris": muro_gris, "amarilla": amarilla, "costanera": costanera, "maluf": maluf}
