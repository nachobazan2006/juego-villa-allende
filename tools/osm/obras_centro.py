"""Centro de Villa Allende (decisión 71): Avenida Goycoechea de Hipólito Yrigoyen a Ricardo Balbín y primera cuadra de Rivadavia.

Ejes de la avenida: s = metros hacia las rotondas desde Ricardo Balbín (coincide casi con la numeración); t = hacia el sudoeste (vereda par).
Orden de los locales, esquinas y carteles salen de 100 capturas del usuario (la mayoría de enero de 2026) y de OSM; anchos, alturas y fondos son
estimados. Lo tapado o ilegible va sin cartel. La plaza Manuel Belgrano queda para otra etapa: la cuadra de Rivadavia termina en Alsina.
"""
from __future__ import annotations

import math

import obras_goycochea as goy
from obras import DARK, WHITE, Obra
from obras_yrigoyen import B, C, P, bars, glass, hip

U = (0.9386, 0.3450)
N, S = -10.5, 10.5                                   # línea de edificación de cada vereda
BRICK, TILE, CREAM, PIEDRA = "#e6c3ae", "#f0c3a6", "#ece6d9", "#cfc6b6"
YAW = math.degrees(math.atan2(U[1], U[0]))
RIV_E, RIV_O = 106.2, 93.6                          # líneas de edificación de Rivadavia


def G(s, t):
    return (round(-513.1 + U[0] * s - U[1] * t, 2), round(607.8 + U[1] * s + U[0] * t, 2))


def quad(s0, s1, t0, t1):
    return [G(s0, t0), G(s1, t0), G(s1, t1), G(s0, t1)]


class Centro(goy.Cuadra):
    """Cuadra con los ejes del centro. eje() y lote() valen para la avenida; ejer() y lotr() para Rivadavia (t0 < t1)."""

    def eje(self, s0, s1, t):
        a, b = (G(s0, t), G(s1, t)) if t < 0 else (G(s1, t), G(s0, t))
        return a, b, Obra(a, (b[0] - a[0], b[1] - a[1]), self.bag)

    def ejer(self, lado, t0, t1, atras=0.0):
        a, b = (G(RIV_E + atras, t0), G(RIV_E + atras, t1)) if lado == "E" else (G(RIV_O - atras, t1), G(RIV_O - atras, t0))
        return a, b, Obra(a, (b[0] - a[0], b[1] - a[1]), self.bag)

    def _frente(self, i, a, b, o, fondo, h, col, det, k):
        self.fr.append({"id": "cen-" + i, "a": list(a), "b": list(b), "fondo": fondo, "h": h, "pared": col, "locales": [{"w": 1, "frente": "pared"}], "detalles": list(det), **k})
        return o

    def lote(self, i, s0, s1, t, fondo, h, col, det=(), **k):
        return self._frente(i, *self.eje(s0, s1, t), fondo, h, col, det, k)

    def lotr(self, i, lado, t0, t1, fondo, h, col, det=(), atras=0.0, **k):
        return self._frente(i, *self.ejer(lado, t0, t1, atras), fondo, h, col, det, k)

    def arbol(self, s, t, ty):
        self.trees.append((*G(s, t), ty))


ANCHO = {"V": 2.2, "P": 1.1, "D": 1.0, "C": 2.6, "G": 2.6, "W": 1.5, ".": 0.5}


def vid(w, pat, y1=2.5, y0=0.4, marco=DARK, m=0.25):
    """Reparte aberturas a lo ancho: V vidriera, P puerta de vidrio, D puerta, C cortina, G portón, W ventana, . pared."""
    k = (w - 2 * m) / (sum(ANCHO[c] for c in pat) + 0.18 * (len(pat) - 1))
    x, out = m, []
    for c in pat:
        b = x + ANCHO[c] * k
        if c == "V":
            out += glass(x, b, y0, y1, max(1, round((b - x) / 1.4)), marco)
        elif c == "P":
            out += glass(x, b, 0.05, y1, 1 if b - x < 1.5 else 2, marco)
        elif c == "D":
            out.append(P(x, b, 0.05, min(y1, 2.35), "#7a5138", "door", 1 if b - x < 1.6 else 2))
        elif c == "C":
            out += goy.cortina(x, b, 0.05, y1)
        elif c == "G":
            out.append(P(x, b, 0.05, y1, "#c9ccd0", "garage", 1))
        elif c == "W":
            out += glass(x, b, 0.95, 2.2, 2, marco)
        x = b + 0.18 * k
    return out


def alto(w, n, y0=3.9, y1=5.3, marco=WHITE, ancho=1.4):
    """Fila de ventanas del piso de arriba."""
    return [e for i in range(n) for c in [w * (i + 0.5) / n] for e in glass(c - ancho / 2, c + ancho / 2, y0, y1, 2, marco)]


def fascia(w, col, y0, y1, name=None, sw=None, d=0.2, x=None, tex="plain"):
    out = [B(0, w, y0, y1, 0, d, col, tex)]
    return out + ([C(w / 2 if x is None else x, (y0 + y1) / 2, name, sw or w * 0.9, d + 0.02)] if name else [])


def costado(k, a, b, col, name=None, sw=2.0, y=(2.7, 3.6), vano=(), h1=2.5):
    """Cara lateral de una esquina: banda, cartel y vidrieras [x0, x1]."""
    f, ln = k.side(a, b), math.dist(a, b)
    if col:
        f.box(0, ln, y[0], y[1], 0, 0.2, col)
    if name:
        f.calco(ln / 2, (y[0] + y[1]) / 2, 0.22, name, sw, luz=0.5)
    for p, q in vano:
        f.box(p - 0.06, q + 0.06, 0.34, h1 + 0.06, 0, 0.04, DARK); f.box(p, q, 0.4, h1, 0.03, 0.07, "#7f8f9a", "glass")
    return f


def cerco(k, x0, x1, z=0.0, h=0.7, col=WHITE, tex="plaster", reja=0.0, rc="#2a2b2e", paso=0.2):
    goy.murete(k, x0, x1, h, z, col, tex)
    if reja:
        bars(k, x0, x1, h + 0.07, h + reja, z - 0.11, rc, paso); k.box(x0, x1, h + reja - 0.04, h + reja, z - 0.13, z - 0.09, rc, "metal"); k.hit(x0, x1, h, h + reja, z - 0.15, z - 0.07)


def casa(q, i, s0, s1, t, h, col, pat, fondo=9.0, techo=2.0, tcol=TILE, arriba=0, **k):
    """Casa de tejas a cuatro aguas."""
    w = s1 - s0
    o = q.lote(i, s0, s1, t, fondo, h, col, vid(w, pat, 2.4, 0.9, WHITE, 0.6) + (alto(w, arriba) if arriba else []), **k)
    if techo:
        hip(o, -0.4, w + 0.4, -fondo - 0.4, 0.6, h - 0.05, h + techo, min(w, fondo) * 0.42, tcol)
    return o


def mesa(k, x, z, y=0.0, silla="#5a3a28", tapa="#7a4e34", lado="z"):
    """Mesa con dos sillas."""
    k.box(x - 0.36, x + 0.36, y + 0.72, y + 0.76, z - 0.36, z + 0.36, tapa, "slats"); k.box(x - 0.04, x + 0.04, y, y + 0.72, z - 0.04, z + 0.04, DARK, "metal"); k.hit(x - 0.36, x + 0.36, y, y + 0.76, z - 0.36, z + 0.36)
    for d in (-0.66, 0.66):
        a, b = (x, z + d) if lado == "z" else (x + d, z)
        e = 0.18 if d > 0 else -0.18
        k.box(a - 0.19, a + 0.19, y + 0.42, y + 0.46, b - 0.19, b + 0.19, silla, "slats"); k.box(a - 0.15, a + 0.15, y, y + 0.42, b - 0.15, b + 0.15, "#33241c", "metal")
        if lado == "z":
            k.box(a - 0.19, a + 0.19, y + 0.46, y + 0.9, b + e - 0.02, b + e + 0.02, silla, "slats")
        else:
            k.box(a + e - 0.02, a + e + 0.02, y + 0.46, y + 0.9, b - 0.19, b + 0.19, silla, "slats")


def sombrilla(k, x, z, col, y=0.0, r=1.2):
    k.cyl(x, y, z, 0.03, 2.4, "#d9d6cc", "metal"); p = [(x - r, z - r), (x + r, z - r), (x + r, z + r), (x - r, z + r)]
    for a, b in zip(p, p[1:] + p[:1]):
        k.face([[b[0], y + 2.05, b[1]], [a[0], y + 2.05, a[1]], [x, y + 2.6, z]], col)


def pizarra(k, x, z, name, w=0.65, h=1.0):
    k.box(x - w / 2, x + w / 2, 0.12, 0.12 + h, z - 0.03, z + 0.03, "#8a5b3c", "slats"); k.calco(x, 0.12 + h / 2, z + 0.05, name, w, h)


def cajones(k, x0, x1, z, y=0.12):
    """Cajones de fruta en dos escalones."""
    c = ("#d8432c", "#f08a24", "#6fae3a", "#f3d52a", "#8c2f5e", "#c9a46a", "#4f8c33")
    n = max(1, round((x1 - x0) / 0.55))
    for i in range(n):
        for j in range(2):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            k.box(x - 0.25, x + 0.25, y, y + 0.45 + 0.35 * j, z - 0.45 * j - 0.4, z - 0.45 * j, "#b98a58", "slats"); k.box(x - 0.22, x + 0.22, y + 0.45 + 0.35 * j, y + 0.53 + 0.35 * j, z - 0.45 * j - 0.37, z - 0.45 * j - 0.03, c[(i * 3 + j * 2) % 7])
    k.hit(x0, x1, 0, 0.95, z - 0.85, z)


def semaforo(q, s, t, giro=1):
    """Semáforo de columna con brazo hacia la calzada. Las luces las prende el juego (game/vehicles/traffic_lights.gd)."""
    k = Obra(G(s, t), (U[0] * giro, U[1] * giro), q.bag)
    k.cyl(0, 0, 0, 0.09, 5.6, "#8d9297", "metal"); k.hit(-0.1, 0.1, 0, 3, -0.1, 0.1); z = 3.0
    k.box(-0.05, 0.05, 5.5, 5.6, 0, z, "#8d9297", "metal")
    for a, b in ((0.0, 2.6), (z, 4.6)):
        k.box(-0.16, 0.16, b, b + 0.95, a - 0.16, a + 0.16, "#1c1d1f")


# ---------------------------------------------------------------- calle, veredas y arbolado

NB = ((7, 94), (106, 192), (203.4, 293.6), (305.4, 393.5), (405.4, 493.5), (505.2, 592.7), (604.4, 691.9), (703.7, 757))
SB = ((7, 94), (106, 192), (203.4, 249.4), (261, 293.6), (305.4, 393.6), (405.4, 493.5), (505.2, 592.7), (604.4, 691.6))


# eje y medio ancho de la calzada de OSM en (s): el eje real se corre hasta 0,8 m y desde la 651 hay dos manos separadas
EJE_N = ((0, 6.3), (100, 5.6), (198, 5.7), (299, 4.9), (399, 5.1), (440, 5.4), (499, 6.1), (598, 6.3), (651, 6.3), (652, 4.35), (697, 7.9), (761, 6.7))
EJE_S = ((0, 4.7), (100, 5.4), (198, 5.3), (299, 6.1), (399, 5.9), (440, 5.6), (499, 4.9), (598, 4.7), (651, 4.7), (697, 6.2), (761, 6.2))


def cordon(s, lado):
    """t del cordón con signo (lado -1 norte, 1 sur)."""
    e = EJE_N if lado < 0 else EJE_S
    s = min(max(s, 0), 761)
    a, b = next((a, b) for a, b in zip(e, e[1:]) if s <= b[0])
    return lado * (a[1] + (b[1] - a[1]) * (s - a[0]) / (b[0] - a[0]))


def _tendido(q: Centro) -> None:
    """Postes de madera con cables por la vereda norte y columnas de luz por la sur."""
    ss = [10, 38, 66, 91, 109, 138, 166, 189, 206, 233, 262, 291, 308, 336, 357, 391, 408, 436, 463, 491, 508, 536, 563, 590, 607, 634, 662, 689, 706, 735]
    for a, b in zip(ss, ss[1:] + [None]):
        p = G(a, cordon(a, -1) - 0.5)
        e = G(b, cordon(b, -1) - 0.5) if b else G(a + 9, cordon(a, -1) - 0.5)
        k = Obra(p, ((e[0] - p[0]) / math.dist(p, e), (e[1] - p[1]) / math.dist(p, e)), q.bag); goy.poste(k, 0, 0)
        if b:
            for z in (-0.8, 0.0, 0.8):
                k.box(0, b - a, 7.6, 7.625, z - 0.012, z + 0.012, "#26272a")
    for s in (22, 52, 84, 120, 150, 180, 215, 245, 275, 318, 348, 380, 420, 450, 480, 520, 552, 584, 618, 650, 682):
        k = Obra(G(s, cordon(s, 1) + 0.5), (-U[0], -U[1]), q.bag)
        k.cyl(0, 0, 0, 0.09, 8.2, "#8f9498", "metal"); k.hit(-0.1, 0.1, 0, 3, -0.1, 0.1); k.box(-0.04, 0.04, 8.1, 8.18, 0, 2.2, "#8f9498", "metal"); k.box(-0.14, 0.14, 8.0, 8.14, 1.7, 2.4, "#8f9498", "metal")
        k.box(-0.1, 0.1, 7.97, 8.0, 1.75, 2.35, "#fff3d8", "luz"); k.luz(0, 6.5, 3.0, 20, "#ffd9a0", 1.5, 0.6)


def _arboles(q: Centro) -> None:
    for s, ty in ((11, "jacaranda"), (15.5, "jacaranda"), (29, "street"), (56, "jacaranda"), (64, "jacaranda"), (72, "jacaranda"), (134, "street"), (171, "street"), (212, "street"), (225, "street"), (247, "street"), (272, "street"), (285, "street"),
                  (314, "street"), (343, "street"), (372, "tipa"), (384, "tipa"), (412, "tipa"), (422, "street"), (432, "tipa"), (458, "street"), (479, "street"), (526, "street"), (556, "street"), (580, "street"), (627, "street"), (660, "street"), (676, "street"), (721, "tipa")):
        q.arbol(s, cordon(s, -1) - 0.6, ty)
    for s, ty in ((19, "street"), (46, "street"), (58, "street"), (76, "jacaranda"), (89, "street"), (126, "street"), (142, "street"), (160, "street"), (176, "street"), (222, "street"), (268, "street"), (286, "street"), (331, "street"), (341, "tipa"), (362, "street"),
                  (376, "street"), (428, "street"), (458, "street"), (474, "street"), (509, "ramificado"), (517, "ramificado"), (531, "ramificado"), (537, "ramificado"), (558, "street"), (577, "street"), (633, "street"), (668, "street")):
        q.arbol(s, cordon(s, 1) + 0.6, ty)


def centro() -> dict:
    import obras_centro_norte as norte
    import obras_centro_sur as sur
    q = Centro()
    pave = lambda s0, s1, t0, t1, k="concrete": {"k": k, "tras_vereda": True, "borde": None, "p": quad(s0, s1, t0, t1)}
    suelo = [pave(*e) for e in norte.SUELO + sur.SUELO]
    suelo += [pave(a, b, N - 0.4, -5) for a, b in NB] + [pave(a, b, 5, S + 0.4) for a, b in SB] + [pave(-28, -6, N - 0.4, -5), pave(-28, -6, 5, S + 0.4)]
    suelo += [pave(a, b, -31, N, "green") for a, b in NB] + [pave(a, b, S, 31, "green") for a, b in SB] + [pave(-28, -6, -31, N, "green"), pave(-28, -6, S, 31, "green"), pave(82, 94.2, -104.5, -30, "green"), pave(105, 118, -104.5, -30, "green")]
    norte.armar(q); sur.armar(q); norte.rivadavia(q); _tendido(q); _arboles(q)
    cruces = []
    for s in (0.0, 499.3, 598.5):
        postes = [(s - 5.6, 6.6, 1), (s + 5.7, -6.6, -1)]
        for p in postes:
            semaforo(q, *p)
        # desfase: a unos 40 km/h por la avenida se agarran en verde
        cruces.append({"centro": [round(v, 2) for v in G(s, 0)], "eje": list(U), "desfase": round(s / 11.0, 1), "postes": [[round(v, 2) for v in G(a, t)] + [g] for a, t, g in postes]})
    # separador amarillo angosto donde la avenida se desdobla (sólo dibujo)
    k = Obra(G(705, 0), U, q.bag); k.box(0, 40, 0.0, 0.12, -0.12, 0.12, "#edcf66", "concrete")
    zona = [(-28, -30), (-28, 30), (692.4, 30), (692.4, 1), (757, 1), (757, -36), (704, -36), (704, -30), (455, -30), (455, -101), (405.2, -101), (405.2, -30), (393.8, -30), (393.8, -53), (369.5, -53), (369.5, -30), (118, -30), (118, -104.5), (82, -104.5), (82, -30)]
    sendas = [[list(G(s, -5.2)), list(G(s, 5.2)), 2.6] for s in (-7.5, 7.5, 92, 108, 190, 205.5, 292, 307, 392, 407, 491.5, 507, 590.8, 606.2, 690)]
    calle = [(20, 48, 5, -1), (112, 132, 3, -1), (140, 164, 4, -1), (208, 244, 5, -1), (262, 288, 4, -1), (310, 354, 6, -1), (442, 488, 6, -1), (512, 548, 5, -1), (566, 588, 3, -1), (610, 646, 5, -1),
             (12, 40, 4, 1), (112, 160, 7, 1), (208, 244, 5, 1), (264, 288, 3, 1), (326, 356, 4, 1), (364, 388, 4, 1), (410, 440, 4, 1), (450, 488, 5, 1), (512, 560, 6, 1), (608, 645, 5, 1)]
    autos = [[list(G(a, cordon(a, l) - 1.1 * l)), list(G(b, cordon(b, l) - 1.1 * l)), n, YAW + (180 if l < 0 else 0)] for a, b, n, l in calle] + norte.AUTOS + sur.AUTOS
    return {"aclarar": 0.62, "vereda_min": 3.0, "zona": [list(G(*p)) for p in zona], "veredas_auto": [], "quitar_edificios": QUITAR, "suelo": suelo, "frentes": q.fr, "piezas": q.o.out(),
            "arboles": [(round(x, 2), round(z, 2), t) for x, z, t in q.trees], "arboles_fijos": True, "estacionados": autos, "sendas": sendas, "semaforos": cruces}


QUITAR = ["way/1303167053", "way/1303167054", "way/1303167055"]   # Cordiez y dos volúmenes de OSM: van modelados a mano
TODAS = {"centro": centro}
