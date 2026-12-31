"""Parroquia Nuestra Señora del Carmen (Av. Del Carmen 175), frente a la plaza Belgrano: el hito de la zona (decisión 81).

Planta de OSM (way/1302627428); forma, colores y proporciones mirados en 13 fotos del usuario. La torre mide 28 m (dato de prensa);
el resto de las alturas se estimó por proporción. Sin interior: no hay referencias.
Ejes: x = derecha de quien mira el frente (hacia Mariano Moreno), z = hacia la plaza (0 = línea del frente), y = arriba. Eje de la nave: x = 9.
- Hito: todas las piezas van a una sola malla propia, con su distancia de dibujo (Detalle.hito en el juego).
- lejos(): la misma silueta con pocas caras; la dibuja game/world/landmark.gd cuando la completa ya no se ve.
"""
from __future__ import annotations

import math

from obras import Obra

O, R = (-473.5, 437.7), (0.339, -0.941)
P0 = (-488.0, 421.0)                                      # todas las piezas cuelgan de este punto: una celda, una malla
LADR, LADR2, LV = "#e2d6d0", "#cdbab2", "ladrillo_viejo"
PIEDRA, GRIS, REVOQUE = "#b9a78c", "#a39a8b", "#cfc6b4"
ROJO, OCRE = "#9c5a4c", "#c3a05a"
CHAPA, OSCURO, VIDRIO = "#c9b7a0", "#2a2423", "#4f6273"
CX = 9.0


class Hito(Obra):
    def side(self, a, b):
        p, q = self.w(*a), self.w(*b)
        return Hito(p, (q[0] - p[0], q[1] - p[1]), self.bag)

    def _put(self, x, z, make):
        dx, dz = P0[0] - self.o[0], P0[1] - self.o[1]
        key = round(self.yaw, 2)
        if key not in self.bag:
            self.bag[key] = {"pos": list(P0), "yaw": self.yaw, "p": [], "hito": 1}
        self.bag[key]["p"].append(make(dx * self.r[0] + dz * self.r[1], dx * self.f[0] + dz * self.f[1]))

    def cono(self, x, y, z, r0, r1, h, col, tex="plain", n=4, giro=45.0):
        """Pirámide o cono de n lados; r = distancia del centro a la esquina."""
        self._put(x, z, lambda a, b: ["cono", [round(x - a, 3), round(y, 3), round(z - b, 3)], r0, r1, h, n, giro, col, tex])


# ---------------------------------------------------------------- formas góticas

def ogiva(cx, hw, y0, ys, ya, n=5):
    """Contorno de un arco apuntado: sube por la izquierda y baja por la derecha."""
    h = ya - ys
    r = (hw * hw + h * h) / (2 * hw)
    end = math.acos(max(-1.0, min(1.0, (r - hw) / r)))
    left = [(cx - hw + r - r * math.cos(end * i / n), ys + r * math.sin(end * i / n)) for i in range(n + 1)]
    return [(cx - hw, y0)] + left + [(2 * cx - x, y) for x, y in reversed(left[:-1])] + [(cx + hw, y0)]


def aro_ojival(k, cx, y0, ys, a, b, z0, z1, col, tex="plaster", n=5):
    """Arquivolta entre dos ogivas: a = (medio ancho, clave) de afuera, b = de adentro."""
    k.prof(ogiva(cx, a[0], y0, ys, a[1], n) + ogiva(cx, b[0], y0, ys, b[1], n)[::-1], z0, z1, col, tex)


def muro(k, x0, x1, y0, y1, z0, z1, col, tex, vanos=(), n=5):
    """Pared con vanos ojivales que arrancan de su base: (centro, medio ancho, arranque, clave)."""
    pts = [(x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    for cx, hw, ys, ya in vanos:
        pts += ogiva(cx, hw, y0, ys, ya, n)
    k.prof(pts, z0, z1, col, tex)


def aro(k, cx, cy, r1, r0, z0, z1, col, tex="plaster", n=16):
    c = lambda r, i: (cx + r * math.cos(math.tau * i / n + 0.02), cy + r * math.sin(math.tau * i / n + 0.02))
    k.prof([c(r1, i * (n - 0.02) / n) for i in range(n + 1)] + [c(r0, i * (n - 0.02) / n) for i in range(n, -1, -1)], z0, z1, col, tex)


def disco(k, cx, cy, r, z0, z1, col, tex="plain", n=14):
    k.prof([(cx + r * math.cos(math.tau * i / n), cy + r * math.sin(math.tau * i / n)) for i in range(n)], z0, z1, col, tex)


def trebol(k, cx, cy, r, z, col, fondo=OSCURO):
    """Cuadrifolio calado: cuatro lóbulos y su aro."""
    for a, b in ((r * 0.42, 0), (-r * 0.42, 0), (0, r * 0.42), (0, -r * 0.42)):
        disco(k, cx + a, cy + b, r * 0.4, z, z + 0.04, fondo, n=8)
    aro(k, cx, cy, r * 1.12, r * 0.84, z, z + 0.1, col, n=12)


def barra(k, x0, y0, x1, y1, t, z0, z1, col, tex="plaster"):
    """Moldura inclinada entre dos puntos del plano del frente."""
    ln = math.hypot(x1 - x0, y1 - y0)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    k.box(mx - ln / 2, mx + ln / 2, my - t / 2, my + t / 2, z0, z1, col, tex, False, math.degrees(math.atan2(y1 - y0, x1 - x0)))


def balaustrada(k, x0, x1, y, z, h=0.95, col=ROJO, paso=0.34, t=0.2):
    k.box(x0, x1, y, y + 0.14, z - t / 2, z + t / 2, col, "plaster")
    k.box(x0, x1, y + h - 0.16, y + h, z - t / 2 - 0.03, z + t / 2 + 0.03, col, "plaster")
    n = max(1, round((x1 - x0) / paso))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        k.box(x - 0.07, x + 0.07, y + 0.14, y + h - 0.16, z - 0.07, z + 0.07, col, "plaster")


def canes(k, x0, x1, y, z, col=LADR2, paso=0.42, h=0.34, sale=0.2):
    """Hilera de arquitos ciegos bajo una cornisa (de lejos: dientes)."""
    n = max(1, round((x1 - x0) / paso))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        k.box(x - 0.07, x + 0.07, y - h, y, z, z + sale, col, LV)
    k.box(x0, x1, y - 0.08, y, z, z + sale, col, LV)


def cruz(k, x, y, z, h=0.6, col=ROJO):
    k.box(x - 0.045, x + 0.045, y, y + h, z - 0.045, z + 0.045, col); k.box(x - h * 0.3, x + h * 0.3, y + h * 0.55, y + h * 0.55 + 0.09, z - 0.045, z + 0.045, col)


def pinaculo(k, x, y, z, w, base, alto, col=GRIS, bcol=LADR, btex=LV, remate=True):
    """Dado con cornisa y aguja de piedra."""
    k.box(x - w / 2, x + w / 2, y, y + base, z - w / 2, z + w / 2, bcol, btex)
    k.box(x - w / 2 - 0.09, x + w / 2 + 0.09, y + base, y + base + 0.16, z - w / 2 - 0.09, z + w / 2 + 0.09, PIEDRA, "plaster")
    k.cono(x, y + base + 0.16, z, w * 0.62, 0.05, alto, col, "concrete")
    if remate:
        cruz(k, x, y + base + 0.1 + alto, z)


def torrecilla(k, x, y, z, w, col_h, aguja, col=GRIS):
    """Pináculo abierto: cuatro columnitas rojas, arquitrabe y aguja."""
    k.box(x - w / 2, x + w / 2, y, y + 0.35, z - w / 2, z + w / 2, LADR, LV)
    d = w / 2 - 0.09
    for a in (-d, d):
        for b in (-d, d):
            k.box(x + a - 0.08, x + a + 0.08, y + 0.35, y + 0.35 + col_h, z + b - 0.08, z + b + 0.08, ROJO, "plaster")
    t = y + 0.35 + col_h
    k.box(x - w / 2, x + w / 2, t, t + 0.3, z - w / 2, z + w / 2, LADR, LV); k.box(x - w / 2 - 0.08, x + w / 2 + 0.08, t + 0.3, t + 0.44, z - w / 2 - 0.08, z + w / 2 + 0.08, PIEDRA, "plaster")
    k.cono(x, t + 0.44, z, w * 0.66, 0.04, aguja, col, "concrete", 8, 22.5)


def santo(k, x, y, z, h=1.7, col="#d8d2c6"):
    k.cono(x, y, z, h * 0.2, h * 0.13, h * 0.62, col, "plaster", 8); k.cono(x, y + h * 0.62, z, h * 0.15, h * 0.07, h * 0.2, col, "plaster", 8)
    k.ball(x, y + h * 0.9, z, h * 0.085, col, "plaster"); k.box(x - h * 0.13, x + h * 0.13, y + h * 0.5, y + h * 0.6, z, z + h * 0.16, col, "plaster")


def contrafuerte(k, x0, x1, escalones, col=LADR, tex=LV):
    """Contrafuerte de frente: [(altura, cuánto sale)], cada salto con su chaflán de piedra."""
    y = 0.0
    for i, (h, d) in enumerate(escalones):
        k.box(x0, x1, y, h, 0, d, col, tex)
        nxt = escalones[i + 1][1] if i + 1 < len(escalones) else 0.0
        s = (d - nxt) * 1.5
        k.face([(x0 - 0.05, h, d + 0.06), (x1 + 0.05, h, d + 0.06), (x1 + 0.05, h + s, nxt), (x0 - 0.05, h + s, nxt)], PIEDRA, "plaster")
        for x in (x0, x1):
            k.face([(x, h, d), (x, h + s, nxt), (x, h, nxt)], PIEDRA, "plaster")
        k.box(x0 - 0.06, x1 + 0.06, h - 0.12, h + 0.02, max(0.0, d - 0.3), d + 0.08, PIEDRA, "plaster")
        y = h


def caras(k, x0, x1, z0, z1):
    """Los cuatro lados de un prisma, cada uno con su x desde la izquierda de quien lo mira: frente, derecha, fondo, izquierda."""
    return [(k.side((x0, z1), (x1, z1)), x1 - x0), (k.side((x1, z1), (x1, z0)), z1 - z0), (k.side((x1, z0), (x0, z0)), x1 - x0), (k.side((x0, z0), (x0, z1)), z1 - z0)]


def dos_aguas(k, x0, x1, z0, z1, y0, y1, col=CHAPA, tex="corrugated", alero=0.3):
    """Techo con la cumbrera a lo largo de z."""
    m, b = (x0 + x1) / 2, alero * (y1 - y0) / ((x1 - x0) / 2)
    k.face([(x0 - alero, y0 - b, z0), (x0 - alero, y0 - b, z1), (m, y1, z1), (m, y1, z0)], col, tex); k.face([(x1 + alero, y0 - b, z1), (x1 + alero, y0 - b, z0), (m, y1, z0), (m, y1, z1)], col, tex)


# ---------------------------------------------------------------- frente

def _portal(k, cx, hw, ya, ys, puerta, z=0.0, fondo=1.15):
    """Portal abocinado: cuatro arquivoltas que se van metiendo, columnitas en las jambas y puerta oscura al fondo. puerta = (medio ancho, clave)."""
    n = 5
    pasos = [(hw + (puerta[0] - hw) * i / n, ya + (puerta[1] - ya) * i / n) for i in range(n + 1)]
    cols = (PIEDRA, ROJO, OCRE, ROJO, PIEDRA)
    for i in range(n):
        d = fondo * i / n
        aro_ojival(k, cx, 0.5, ys, pasos[i], pasos[i + 1], z - d - fondo / n, z + (0.16 if i == 0 else -d), cols[i])
        w = (pasos[i][0] + pasos[i + 1][0]) / 2
        for s in (-1, 1):
            if i:
                k.cyl(cx + s * w, 0.55, z - d + 0.05, 0.085, ys - 0.75, (ROJO, OCRE)[i % 2], "plaster")
    for s in (-1, 1):
        a, b = sorted((cx + s * hw, cx + s * puerta[0]))
        k.box(a, b, ys - 0.2, ys + 0.06, z - fondo, z + 0.08, PIEDRA, "plaster"); k.box(a, b, 0, 0.55, z - fondo, z + 0.12, ROJO, "plaster")
    k.prof(ogiva(cx, puerta[0] + 0.05, 0, ys, puerta[1] + 0.05), z - fondo - 0.1, z - fondo, "#5a3f31", "slats")
    k.box(cx - 0.03, cx + 0.03, 0, puerta[1] - 0.2, z - fondo, z - fondo + 0.05, OSCURO)
    for s in (-1, 1):                                    # herrajes
        for y in (0.9, 2.3):
            k.box(cx + min(s * 0.08, s * (puerta[0] - 0.08)), cx + max(s * 0.08, s * (puerta[0] - 0.08)), y, y + 0.09, z - fondo, z - fondo + 0.04, OSCURO, "metal")


def _roseton(k, cy, z, r=1.25):
    disco(k, CX, cy, r, z, z + 0.05, "#2f3238", n=18); aro(k, CX, cy, r + 0.3, r + 0.08, z, z + 0.26, ROJO, n=22); aro(k, CX, cy, r + 0.08, r - 0.08, z, z + 0.17, PIEDRA, n=22)
    aro(k, CX, cy, 0.3, 0.13, z, z + 0.16, PIEDRA, n=10)
    for i in range(12):
        a = math.tau * i / 12
        barra(k, CX + 0.26 * math.cos(a), cy + 0.26 * math.sin(a), CX + (r - 0.3) * math.cos(a), cy + (r - 0.3) * math.sin(a), 0.08, z, z + 0.13, PIEDRA)
        b = a + math.tau / 24
        aro(k, CX + (r - 0.27) * math.cos(b), cy + (r - 0.27) * math.sin(b), 0.27, 0.18, z, z + 0.12, PIEDRA, n=7)


def _frente(k):
    # naves laterales: pared con el portal calado, óculo, cornisa y baranda
    for lado in (-1, 1):
        cx = CX + lado * 5.95
        x0, x1 = sorted((CX + lado * 3.8, CX + lado * 8.7))
        muro(k, x0, x1, 0, 9.6, -1.2, 0, LADR, LV, [(cx, 1.6, 3.2, 6.1)])
        _portal(k, cx, 1.6, 6.1, 3.2, (0.68, 4.8))
        k.box(x0, x1, 9.2, 9.6, 0, 0.22, PIEDRA, "plaster"); k.box(x0, x1, 9.6, 9.72, -1.2, 0.32, PIEDRA, "plaster"); canes(k, x0 + 0.7, x1 - 0.2, 9.2, 0)
        balaustrada(k, min(x0, x1) + 0.1, max(x0, x1) - 0.1, 9.72, 0.05)
        o = cx - lado * 0.55
        disco(k, o, 7.35, 0.5, 0, 0.05, OSCURO); aro(k, o, 7.35, 0.76, 0.5, 0, 0.2, ROJO, n=14); trebol(k, o, 7.35, 0.36, 0.04, PIEDRA)
        k.box(cx - 0.42, cx + 0.42, 5.95, 6.3, 0, 0.5, PIEDRA, "plaster"); k.cono(cx, 6.3, 0.25, 0.42, 0.05, 2.1, GRIS, "concrete"); k.box(cx - 0.2, cx + 0.2, 6.95, 7.03, 0.05, 0.45, PIEDRA); cruz(k, cx, 8.35, 0.25, 0.75)
        # machón de la esquina y su aguja
        e = CX + lado * 8.35
        contrafuerte(k, e - 0.6, e + 0.6, [(4.9, 0.95), (8.3, 0.5)])
        g = k.side((0.05, -1.3), (0.05, 0)) if lado < 0 else k.side((17.95, 0), (17.95, -1.3))
        contrafuerte(g, 0.1, 1.25, [(4.9, 0.9), (8.3, 0.45)])
        pinaculo(k, e, 9.72, -0.45, 0.95, 1.1, 2.9)
        # zócalo rojo y beige
        for a, b in ((x0, cx - 1.6), (cx + 1.6, x1)):
            if b - a > 0.1:
                k.box(a, b, 0, 0.5, 0, 0.12, ROJO, "plaster"); k.box(a, b, 0.5, 0.62, 0, 0.16, PIEDRA, "plaster")
    # cuerpo central: portal, balconcito con la Virgen, ventanal y arquitos
    muro(k, 5.2, 12.8, 0, 9.72, -1.2, 0.25, LADR, LV, [(CX, 1.62, 3.2, 6.1)])
    _portal(k, CX, 1.62, 6.1, 3.2, (0.85, 4.7), 0.25, 1.4)
    muro(k, 5.2, 12.8, 9.72, 13.9, -0.9, 0.0, LADR, LV, [(CX, 1.35, 10.9, 12.75)])
    for i, (a, b, c) in enumerate(((1.5, 1.25, ROJO), (1.25, 1.02, LADR2), (1.02, 0.85, ROJO))):
        aro_ojival(k, CX, 9.72, 10.9, (a, 12.9 - i * 0.24), (b, 12.66 - i * 0.24), -0.25 - 0.25 * i, 0.14 - 0.2 * i, c)
    k.prof(ogiva(CX, 0.88, 9.72, 10.9, 12.2), -0.9, -0.8, "#3f6d78", "glass")
    for s in (-0.42, 0.42):                             # parteluces: dos lancetas y un rombo
        aro_ojival(k, CX + s, 9.72, 10.7, (0.43, 11.5), (0.33, 11.35), -0.8, -0.62, PIEDRA, n=4)
    aro(k, CX, 11.72, 0.28, 0.17, -0.8, -0.62, PIEDRA, n=8)
    balaustrada(k, 7.2, 10.8, 9.72, 0.32, 0.75)
    # gablete del portal: piedra y rojo, con el rosetón chico, y la Virgen arriba
    for z0, z1, d, c in ((0.25, 0.5, 0.0, PIEDRA),):
        k.prof([(CX - 1.62 + d, 5.0), (CX, 9.75 - d * 2), (CX + 1.62 - d, 5.0), (CX + 1.1, 5.55), (CX, 6.35), (CX - 1.1, 5.55)], z0, z1, c, "plaster")
    for s in (-1, 1):
        barra(k, CX + s * 1.72, 4.9, CX, 9.95, 0.17, 0.25, 0.66, ROJO); barra(k, CX + s * 0.42, 7.75, CX, 8.95, 0.1, 0.5, 0.57, OCRE)
    disco(k, CX, 6.95, 0.62, 0.5, 0.56, OSCURO); aro(k, CX, 6.95, 0.84, 0.6, 0.5, 0.72, ROJO, n=16); trebol(k, CX, 6.95, 0.46, 0.55, ROJO)
    k.box(CX - 0.32, CX + 0.32, 9.6, 9.95, 0.15, 0.8, PIEDRA, "plaster"); santo(k, CX, 9.95, 0.48, 1.75)
    # machones centrales con hornacina, santo y aguja
    for s in (-1, 1):
        x = CX + s * 2.85
        contrafuerte(k, x - 0.62, x + 0.62, [(5.0, 1.35), (6.1, 1.05)])
        k.box(x - 0.62, x + 0.62, 0, 0.5, 1.3, 1.47, ROJO, "plaster")
        k.box(x - 0.68, x + 0.68, 6.1, 6.35, 0.2, 1.3, PIEDRA, "plaster"); k.box(x - 0.5, x + 0.5, 6.35, 9.4, 0.25, 0.4, OSCURO, LV)
        for a in (-0.52, 0.52):
            for z in (0.55, 1.05):
                k.cyl(x + a, 6.35, z, 0.075, 2.0, ROJO, "plaster")
        aro_ojival(k, x, 8.3, 8.4, (0.64, 9.35), (0.4, 9.0), 0.35, 1.18, ROJO, n=4); k.box(x - 0.66, x + 0.66, 9.3, 9.6, 0.2, 1.24, LADR, LV)
        trebol(k, x, 9.75, 0.3, 1.12, ROJO, ROJO); santo(k, x, 6.35, 0.8, 1.75)
        k.box(x - 0.7, x + 0.7, 9.6, 9.8, 0.1, 1.3, PIEDRA, "plaster"); k.box(x - 0.42, x + 0.42, 9.8, 10.5, 0.25, 1.1, GRIS, "concrete")
        k.cono(x, 10.5, 0.67, 0.6, 0.05, 4.4, GRIS, "concrete"); k.box(x - 0.2, x + 0.2, 14.45, 14.6, 0.47, 0.87, ROJO); cruz(k, x, 14.85, 0.67, 0.5)
        e = CX + s * 3.5                                 # canto del cuerpo de la torre
        k.box(e - 0.32, e + 0.32, 6.3, 13.4, 0, 0.36, LADR, LV); k.box(e - 0.38, e + 0.38, 12.0, 12.2, 0, 0.44, PIEDRA, "plaster")
    canes(k, 5.9, 12.1, 13.55, 0.0, paso=0.36, h=0.6); k.box(5.1, 12.9, 13.55, 13.75, -0.2, 0.36, PIEDRA, "plaster"); k.box(4.95, 13.05, 13.75, 13.95, -0.2, 0.5, ROJO, "plaster")


# ---------------------------------------------------------------- torre

def _torre(k):
    # cuerpo bajo: costados con arquitos y cornisa
    for f, w in (caras(k, 5.2, 12.8, -7.0, 0.0)[i] for i in (1, 3)):
        f.box(0, w, 0, 13.55, -0.6, 0, LADR, LV); canes(f, 0.2, w - 0.2, 13.55, 0, paso=0.4, h=0.55)
        f.box(-0.1, w + 0.1, 13.55, 13.75, -0.2, 0.36, PIEDRA, "plaster"); f.box(-0.1, w + 0.1, 13.75, 13.95, -0.2, 0.5, ROJO, "plaster")
        f.prof(ogiva(w / 2, 0.55, 10.4, 11.9, 12.7), 0, 0.03, VIDRIO, "glass"); aro_ojival(f, w / 2, 10.4, 11.9, (0.74, 12.95), (0.52, 12.65), 0, 0.12, ROJO, n=4)
    k.box(5.2, 12.8, 13.6, 13.94, -7.0, -0.1, PIEDRA, "concrete"); k.box(5.2, 12.8, 9.0, 13.6, -7.0, -6.4, LADR, LV)
    # hastial del rosetón
    k.prof([(5.1, 13.95), (12.9, 13.95), (CX, 18.15)], -0.75, 0.1, LADR, LV)
    for s in (-1, 1):
        barra(k, CX + s * 4.15, 13.95, CX - s * 0.05, 18.45, 0.34, -0.8, 0.42, ROJO); barra(k, CX + s * 3.6, 14.02, CX, 17.9, 0.12, 0.1, 0.26, PIEDRA)
        trebol(k, CX + s * 2.35, 14.6, 0.34, 0.1, PIEDRA)
    _roseton(k, 15.35, 0.1); trebol(k, CX, 17.35, 0.27, 0.1, ROJO)
    for x in (5.75, 12.25):
        for z in (-0.65, -6.4):
            torrecilla(k, x, 13.95, z, 1.0, 1.35, 3.2); cruz(k, x, 19.25, z, 0.5)
    # caña: abierta, dos ojivas por cara, columnitas rojas y balaustrada
    x0, x1, z0, z1 = 6.55, 11.45, -5.95, -1.05
    for i, (f, w) in enumerate(caras(k, x0, x1, z0, z1)):
        m = w / 2
        f.box(0, w, 13.95, 18.9, -0.45, 0, LADR, LV)
        muro(f, 0, w, 18.9, 23.6, -0.45, 0, LADR, LV, [(m - 0.78, 0.56, 21.3, 22.6), (m + 0.78, 0.56, 21.3, 22.6)])
        for s in (-0.78, 0.78):
            aro_ojival(f, m + s, 18.9, 21.3, (0.74, 22.85), (0.55, 22.58), 0, 0.16, ROJO, n=4); aro_ojival(f, m + s, 18.9, 21.3, (0.56, 22.6), (0.44, 22.42), -0.3, -0.16, PIEDRA, n=4)
        aro_ojival(f, m, 21.2, 21.4, (1.62, 23.5), (1.44, 23.28), 0, 0.2, PIEDRA, n=5); disco(f, m, 22.85, 0.17, 0, 0.05, OSCURO, n=8)
        for s in (-1.46, 0.0, 1.46):
            f.box(m + s - 0.09, m + s + 0.09, 18.9, 21.3, 0, 0.2, ROJO, "plaster"); f.box(m + s - 0.14, m + s + 0.14, 21.2, 21.38, 0, 0.26, PIEDRA, "plaster")
        balaustrada(f, m - 1.45, m + 1.45, 18.0, 0.22, 0.95, ROJO if i % 2 else PIEDRA, 0.3)
        f.box(0.4, w - 0.4, 17.75, 18.0, 0, 0.34, PIEDRA, "plaster")
        if i:                                            # en los otros tres lados, cruz de ladrillo en relieve
            f.box(m - 0.1, m + 0.1, 15.2, 16.7, 0, 0.09, ROJO, "plaster"); f.box(m - 0.45, m + 0.45, 16.0, 16.2, 0, 0.09, ROJO, "plaster")
        # campanario
        f.box(0.12, w - 0.12, 24.3, 27.0, -0.4, -0.1, LADR, LV); canes(f, 0.05, w - 0.05, 23.95, 0.0, LADR2, 0.3, 0.42, 0.24)
        f.box(-0.32, w + 0.32, 23.95, 24.14, -0.3, 0.34, PIEDRA, "plaster"); f.box(-0.2, w + 0.2, 24.14, 24.3, -0.3, 0.2, PIEDRA, "plaster")
        f.box(0.5, w - 0.5, 24.62, 24.74, -0.1, 0.03, PIEDRA, "plaster")
        for j in range(4):
            c = m + (j - 1.5) * 0.78
            f.prof(ogiva(c, 0.23, 24.74, 25.95, 26.5, 3), -0.1, -0.07, "#5c7f97", "glass"); aro_ojival(f, c, 24.74, 25.95, (0.37, 26.72), (0.22, 26.46), -0.1, 0.03, ROJO, n=3)
        f.box(-0.28, w + 0.28, 27.0, 27.22, -0.3, 0.3, PIEDRA, "plaster"); balaustrada(f, 0.6, w - 0.6, 27.22, 0.04, 0.78, PIEDRA, 0.27)
        f.box(-0.12, 0.6, 27.22, 28.0, -0.45, 0.14, LADR, LV); f.box(-0.16, 0.64, 27.92, 28.02, -0.5, 0.18, PIEDRA, "plaster"); f.box(w - 0.6, w + 0.12, 27.22, 28.0, -0.45, 0.14, LADR, LV); f.box(w - 0.64, w + 0.16, 27.92, 28.02, -0.5, 0.18, PIEDRA, "plaster")
    k.box(x0, x1, 18.7, 18.9, z0, z1, GRIS, "concrete"); k.box(x0, x1, 23.6, 23.95, z0, z1, LADR, LV); k.box(x0 + 0.2, x1 - 0.2, 26.9, 27.05, z0 + 0.2, z1 - 0.2, GRIS, "roof_flat")
    # torrecillas de los cuatro cantos, adosadas a la caña
    for x in (x0 - 0.12, x1 + 0.12):
        for z in (z0 - 0.12, z1 + 0.12):
            k.box(x - 0.52, x + 0.52, 13.95, 19.6, z - 0.52, z + 0.52, LADR, LV); k.box(x - 0.6, x + 0.6, 17.75, 17.95, z - 0.6, z + 0.6, PIEDRA, "plaster"); k.box(x - 0.6, x + 0.6, 19.5, 19.68, z - 0.6, z + 0.6, PIEDRA, "plaster")
            torrecilla(k, x, 19.68, z, 0.98, 1.45, 2.3)


# ---------------------------------------------------------------- nave, crucero, ábside y anexo

def _nave(k):
    k.box(5.2, 12.8, 0, 12.9, -26.2, -6.9, LADR, LV); dos_aguas(k, 5.2, 12.8, -26.2, -6.9, 13.1, 16.3)
    for lado in (-1, 1):
        x = CX + lado * 3.8
        f = k.side((x, -26.2), (x, -7.0)) if lado < 0 else k.side((x, -7.0), (x, -26.2))
        canes(f, 0.2, 19.0, 12.95, 0, h=0.45); f.box(0, 19.2, 12.95, 13.15, 0, 0.3, PIEDRA, "plaster")
        for i in range(5):
            c = 1.9 + i * 3.84
            f.prof(ogiva(c, 0.42, 10.2, 11.4, 12.1, 4), 0, 0.03, VIDRIO, "glass"); aro_ojival(f, c, 10.2, 11.4, (0.6, 12.35), (0.4, 12.08), 0, 0.1, ROJO, n=4)
            # buhardilla triangular en la chapa
            z = -7.0 - c if lado > 0 else -26.2 + c
            xa, ya, xb, yb = CX + lado * 2.5, 14.2, CX + lado * 1.75, 14.95
            k.face([(xa, ya, z - 0.4), (xa, ya, z + 0.4), (xa, ya + 0.75, z)], OSCURO); k.face([(xa, ya, z - 0.42), (xa, ya + 0.8, z), (xb, yb, z)], CHAPA, "corrugated"); k.face([(xa, ya, z + 0.42), (xa, ya + 0.8, z), (xb, yb, z)], CHAPA, "corrugated")
    # nave lateral izquierda: ladrillo, techo a un agua y contrafuertes escalonados
    k.box(0.5, 5.2, 0, 7.4, -26.2, -1.2, LADR, LV); k.face([(0.2, 7.3, -1.2), (0.2, 7.3, -26.2), (5.2, 9.7, -26.2), (5.2, 9.7, -1.2)], CHAPA, "corrugated")
    f = k.side((0.5, -26.2), (0.5, -1.2))
    canes(f, 0.3, 24.6, 7.3, 0); f.box(0, 25, 0, 0.6, 0, 0.1, PIEDRA, "plaster")
    for i in range(7):
        c = 1.0 + i * 3.75
        contrafuerte(f, c - 0.36, c + 0.36, [(4.2, 1.15), (6.6, 0.7)])
        if i < 6:
            f.prof(ogiva(c + 1.87, 0.42, 2.0, 4.6, 5.4, 4), 0, 0.03, "#39424b", "glass"); aro_ojival(f, c + 1.87, 2.0, 4.6, (0.6, 5.7), (0.4, 5.36), 0, 0.12, LADR2, LV, 4)
        if 0 < i < 6:
            z = -26.2 + c                                # arbotante hacia la nave
            k.face([(1.0, 7.9, z), (1.0, 8.5, z), (5.2, 12.0, z), (5.2, 11.2, z)], LADR, LV); k.face([(1.0, 8.5, z - 0.14), (1.0, 8.5, z + 0.14), (5.2, 12.0, z + 0.14), (5.2, 12.0, z - 0.14)], PIEDRA, "plaster")
    # nave lateral derecha: revocada, terraza con balaustrada, arbotantes y capillas poligonales
    k.box(12.8, 17.5, 0, 8.2, -26.2, -1.2, REVOQUE, "plaster"); k.box(12.8, 17.6, 8.2, 8.35, -26.2, -1.2, PIEDRA, "concrete")
    f = k.side((17.5, -1.2), (17.5, -26.2))
    f.box(0, 25, 7.9, 8.35, 0, 0.22, PIEDRA, "plaster"); balaustrada(f, 0.3, 24.8, 8.35, -0.05, 0.9, PIEDRA, 0.36)
    contrafuerte(f, 2.4, 3.4, [(5.2, 1.0), (7.6, 0.55)], REVOQUE, "plaster")
    f.prof(ogiva(1.3, 0.36, 2.0, 5.2, 6.2, 4), 0, 0.03, "#39424b", "glass")
    for i in range(5):
        z = -4.4 - i * 4.2
        k.face([(16.9, 8.4, z), (16.9, 9.0, z), (12.8, 12.2, z), (12.8, 11.4, z)], PIEDRA, "plaster"); k.face([(16.9, 9.0, z - 0.14), (16.9, 9.0, z + 0.14), (12.8, 12.2, z + 0.14), (12.8, 12.2, z - 0.14)], PIEDRA, "plaster")
        pinaculo(k, 17.2, 8.35, z, 0.5, 0.95, 1.5, bcol=PIEDRA, btex="plaster", remate=False)
    for z, r, h, techo in ((-6.6, 1.75, 5.9, 0.9), (-10.4, 1.75, 5.9, 0.9), (-14.6, 2.15, 5.3, 2.6)):
        k.cono(17.6, 0, z, r, r, h, REVOQUE, "plaster", 8, 22.5); k.cono(17.6, h, z, r + 0.2, r + 0.2, 0.2, PIEDRA, "plaster", 8, 22.5); k.cono(17.6, h + 0.2, z, r + 0.12, 0.1, techo, GRIS, "concrete", 8, 22.5)
        g = k.side((17.6 + r * 0.92, z + 0.6), (17.6 + r * 0.92, z - 0.6)); g.prof(ogiva(0.6, 0.26, 1.7, 3.7, 4.3, 3), 0.01, 0.05, "#39424b", "glass")
    k.cono(17.6, 8.0, -14.6, 0.3, 0.03, 1.5, GRIS, "concrete", 8)


def _crucero(k):
    z0, z1 = -33.7, -26.2
    m = (z0 + z1) / 2
    k.box(-2.6, 20.6, 0, 12.9, z0, z1, LADR, LV)
    b = 0.3 * 3.2 / 3.75
    for za, zb in ((z0 - 0.3, m), (z1 + 0.3, m)):
        k.face([(-2.4, 13.1 - b, za), (20.4, 13.1 - b, za), (20.4, 16.3, zb), (-2.4, 16.3, zb)], CHAPA, "corrugated")
    for lado in (-1, 1):
        f = k.side((-2.6, z0), (-2.6, z1)) if lado < 0 else k.side((20.6, z1), (20.6, z0))
        w = z1 - z0
        f.prof([(-0.15, 12.9), (w + 0.15, 12.9), (w / 2, 16.7)], -0.45, 0.05, LADR, LV)
        for a, c in ((0.0, w / 2), (w, w / 2)):
            barra(f, a, 12.9, c, 16.9, 0.26, -0.5, 0.25, PIEDRA)
        canes(f, 0.3, w - 0.3, 12.9, 0); aro(f, w / 2, 14.2, 0.75, 0.5, 0.05, 0.25, ROJO, n=14); disco(f, w / 2, 14.2, 0.52, 0.05, 0.1, OSCURO); trebol(f, w / 2, 14.2, 0.36, 0.1, PIEDRA)
        for s in (-1.05, 1.05):
            f.prof(ogiva(w / 2 + s, 0.5, 5.5, 9.6, 10.6, 4), 0, 0.03, VIDRIO, "glass"); aro_ojival(f, w / 2 + s, 5.5, 9.6, (0.7, 10.9), (0.48, 10.56), 0, 0.14, ROJO, n=4)
        for x in (0.45, w - 0.45):
            contrafuerte(f, x - 0.45, x + 0.45, [(5.4, 0.9), (10.6, 0.5)])
        for z in (z0 + 0.4, z1 - 0.4):
            pinaculo(k, -2.2 if lado < 0 else 20.2, 13.0, z, 0.7, 0.9, 1.7, remate=False)
    # aguja de chapa sobre el cruce
    k.cono(CX, 15.6, m, 0.85, 0.85, 1.4, "#6f6a66", "metal", 8, 22.5); k.cono(CX, 17.0, m, 0.6, 0.55, 1.7, "#5d5955", "metal", 8, 22.5); k.cono(CX, 18.7, m, 0.95, 0.03, 5.2, "#7b736c", "metal", 8, 22.5); cruz(k, CX, 23.8, m, 0.8, "#4a4744")
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        k.cono(CX + 0.85 * math.cos(a), 17.0, m + 0.85 * math.sin(a), 0.16, 0.02, 1.5, "#7b736c", "metal")
    # presbiterio, ábside y girola baja
    k.box(5.2, 12.8, 0, 11.6, -41.0, z0, LADR, LV); dos_aguas(k, 5.2, 12.8, -41.0, z0, 11.8, 14.8)
    k.cono(CX, 0, -41.0, 4.1, 4.1, 11.6, LADR, LV, 12, 15); k.cono(CX, 11.6, -41.0, 4.35, 4.35, 0.25, PIEDRA, "plaster", 12, 15); k.cono(CX, 11.85, -41.0, 4.3, 0.1, 2.9, CHAPA, "corrugated", 12, 15)
    k.cono(CX, 0, -40.6, 7.7, 7.7, 5.8, LADR2, LV, 16, 11.25); k.cono(CX, 5.8, -40.6, 7.95, 7.95, 0.25, PIEDRA, "plaster", 16, 11.25); k.cono(CX, 6.05, -40.6, 7.9, 3.9, 1.9, "#7f8a86", "metal", 16, 11.25)


def _anexo(k):
    """Dos plantas blancas con balaustradas ocre, hacia Mariano Moreno, y el cuerpo largo que sigue."""
    ocre = "#cfae78"
    k.box(17.5, 23.4, 0, 4.0, -26.2, -17.6, "#d6cfbf", "plaster"); k.box(17.5, 21.8, 4.0, 7.6, -26.2, -18.8, "#d6cfbf", "plaster")
    k.box(20.6, 23.4, 0, 7.6, -34.0, -26.2, "#d8c7a4", "plaster"); k.box(20.6, 23.4, 7.6, 7.7, -34, -26.2, GRIS, "roof_flat")
    for f, w in caras(k, 17.5, 23.4, -26.2, -17.6)[:2]:
        f.box(-0.1, w + 0.1, 3.75, 4.05, 0, 0.25, ocre, "plaster"); balaustrada(f, 0.1, w - 0.1, 4.05, 0.05, 0.85, ocre, 0.32)
    for f, w in caras(k, 17.5, 21.8, -26.2, -18.8)[:2]:
        f.box(-0.1, w + 0.1, 7.35, 7.62, 0, 0.25, ocre, "plaster"); balaustrada(f, 0.1, w - 0.1, 7.62, 0.05, 0.85, ocre, 0.32)
        for i in range(3):
            c = w * (i + 0.5) / 3
            f.prof(ogiva(c, 0.3, 5.0, 6.0, 6.6, 3), 0, 0.03, "#3b3836", "glass"); aro_ojival(f, c, 5.0, 6.0, (0.4, 6.75), (0.29, 6.58), 0, 0.07, "#9a5a42", n=3)
    f = k.side((17.6, -17.6), (23.3, -17.6))
    f.box(1.2, 4.4, 0.05, 2.9, 0.0, 0.05, "#33413c"); f.box(1.0, 4.6, 2.9, 3.1, 0, 0.12, ocre, "plaster")
    f = k.side((23.4, -17.6), (23.4, -34.0))
    for i in range(7):
        c = 1.4 + i * 2.25
        f.prof(ogiva(c, 0.34, 1.2, 2.3, 2.9, 3), 0, 0.03, "#3b3836", "glass"); aro_ojival(f, c, 1.2, 2.3, (0.45, 3.05), (0.33, 2.88), 0, 0.07, "#9a5a42", n=3)
        if i > 3:
            f.box(c - 0.4, c + 0.4, 5.0, 6.3, 0, 0.04, "#5f6d74", "glass")


def _choques(k):
    k.hit(0.0, 18.0, 0, 9, -26, -1.25); k.hit(-2.7, 20.7, 0, 12, -33.8, -26); k.hit(2.2, 15.8, 0, 8, -48, -33.8); k.hit(17.5, 23.4, 0, 7, -34, -17.6); k.hit(17.5, 19.7, 0, 5, -16.8, -4.8)
    # frente: entre portal y portal
    for a, b, z in ((-0.1, 1.45, 0.9), (4.65, 7.4, 1.4), (10.6, 13.35, 1.4), (16.55, 18.1, 0.9)):
        k.hit(a, b, 0, 9, -1.3, z)
    k.hit(-0.9, 0.5, 0, 6, -26, -1)


def iglesia(bag=None):
    k = Hito(O, R, bag)
    for parte in (_frente, _torre, _nave, _crucero, _anexo, _choques):
        parte(k)
    k.luz(CX, 5.0, 5.5, 17, "#ffd59a", 1.3, 0.0, 14.0)
    for x, y, z in ((2.2, 1.2, 3.2), (15.8, 1.2, 3.2)):
        k.luz(x, y, z, 9, "#ffcf90", 1.0, 0.5, 11.0)
    k.luz(CX, 20.4, -3.5, 5, "#ffc67a", 0.6, 1.6)
    return k.out()


LEJOS = "#a98f84"                                           # la bruma lava los colores: de lejos el ladrillo va más oscuro


def lejos():
    """Silueta de lejos: las mismas masas, sin molduras. Un poco más chica, para quedar adentro de la completa donde conviven."""
    k = Hito(O, R)
    k.box(0.3, 17.7, 0, 9.6, -26, -0.4, LEJOS, LV); k.box(5.3, 12.7, 9, 13.8, -7, -0.3, LEJOS, LV); k.box(5.1, 12.9, 13.6, 13.9, -7, -0.1, ROJO); k.box(5.3, 12.7, 0, 12.8, -40, -7, LEJOS, LV)
    k.prof([(5.3, 13.9), (12.7, 13.9), (CX, 18.0)], -0.8, -0.1, LEJOS, LV)
    for s in (-1, 1):
        barra(k, CX + s * 4.0, 13.95, CX, 18.25, 0.3, -0.7, 0.1, ROJO); k.cono(CX + s * 2.85, 9.6, 0.4, 0.6, 0.05, 5.2, GRIS); k.cono(CX + s * 8.3, 9.7, -0.5, 0.6, 0.05, 4.0, GRIS)
        barra(k, CX + s * 8.0, 9.9, CX + s * 3.8, 12.6, 0.3, -0.8, -0.5, PIEDRA)
    disco(k, CX, 15.35, 1.25, -0.1, 0.0, OSCURO, n=10); k.prof(ogiva(CX, 0.9, 9.9, 10.9, 12.3, 3), -0.3, -0.2, "#33424a")
    for c in (CX, CX - 5.95, CX + 5.95):
        k.prof(ogiva(c, 0.9, 0, 3.2, 5.2, 3), -0.4, -0.3, OSCURO)
    for x in (5.75, 12.25):
        for z in (-0.75, -6.4):
            k.box(x - 0.4, x + 0.4, 13.9, 15.9, z - 0.4, z + 0.4, ROJO); k.cono(x, 15.9, z, 0.6, 0.04, 3.2, GRIS)
    k.box(6.7, 11.3, 13.9, 23.9, -5.8, -1.2, LEJOS, LV); k.box(6.35, 11.65, 23.95, 24.25, -6.2, -0.8, PIEDRA); k.box(6.75, 11.25, 24.2, 27.0, -5.75, -1.25, LEJOS, LV); k.box(6.4, 11.6, 27.0, 27.25, -6.15, -0.85, PIEDRA); k.box(6.55, 11.45, 27.2, 27.95, -5.95, -1.05, LEJOS)
    for x in (6.45, 11.55):
        for z in (-6.05, -0.95):
            k.box(x - 0.45, x + 0.45, 13.9, 21.4, z - 0.45, z + 0.45, LEJOS, LV); k.cono(x, 21.4, z, 0.6, 0.04, 2.4, GRIS)
    for f, w in caras(k, 6.7, 11.3, -5.8, -1.2):
        for s in (-0.72, 0.72):
            f.prof(ogiva(w / 2 + s, 0.5, 18.9, 21.3, 22.5, 2), 0, 0.04, OSCURO)
        for j in range(4):
            f.box(w / 2 + (j - 1.5) * 0.76 - 0.2, w / 2 + (j - 1.5) * 0.76 + 0.2, 24.8, 26.4, 0, 0.04, "#46606f")
    dos_aguas(k, 5.3, 12.7, -40, -7, 13.0, 16.2, CHAPA, "plain", 0.1); k.box(-2.4, 20.4, 0, 12.8, -33.5, -26.4, LEJOS, LV)
    m = -29.95
    for za in (-33.8, -26.1):
        k.face([(-2.4, 12.9, za), (20.4, 12.9, za), (20.4, 16.2, m), (-2.4, 16.2, m)], CHAPA)
    for x in (-2.35, 20.35):
        k.face([(x, 12.8, -33.7), (x, 12.8, -26.2), (x, 16.5, m)], LEJOS, LV)
    k.cono(CX, 15.6, m, 0.8, 0.55, 3.1, "#5d5955", n=6); k.cono(CX, 18.7, m, 0.9, 0.03, 5.2, "#7b736c", n=6)
    k.box(17.5, 23.2, 0, 7.6, -33.8, -17.8, "#d6cfbf", "plaster")
    return k.out()


if __name__ == "__main__":
    n = {}
    for o in iglesia():
        for v in o["p"]:
            n[v[0]] = n.get(v[0], 0) + 1
    print(n)
