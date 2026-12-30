"""Obras grandes armadas en metros sobre los ejes del propio edificio: Villa Allende Shopping (VAS) y Vidón Bar.

Huellas y calles de OSM; fachadas, patio e interior mirados en 20 capturas del usuario (2015-2026). Alturas y divisiones estimadas.
Cada función devuelve un sector (mismas claves que rotondas.json, ver sector.py). Las piezas las dibuja game/world/piezas.gd.
Ejes: x = derecha de quien mira el frente, z = hacia afuera (la calle), y = arriba.
"""
from __future__ import annotations

import math

import obras_vas

BRICK, BRICK2 = "#f3e6dc", "#d9c0b0"
DARK, WHITE, STEEL, GLASS = "#1d1f22", "#efeeea", "#9a9ea3", "#7f8f9a"
STONE, MARBLE, MARBLE2 = "#cfc7b8", "#e2d6bd", "#a98c68"


class Obra:
    def __init__(self, o, right, bag=None):
        n = math.hypot(*right)
        self.o, self.r = o, (right[0] / n, right[1] / n)
        self.f = (-self.r[1], self.r[0])
        self.yaw = math.degrees(math.atan2(self.f[1], self.f[0]))
        self.bag = {} if bag is None else bag
        self.id = len(self.bag)

    def w(self, x, z):
        return [round(self.o[0] + self.r[0] * x + self.f[0] * z, 2), round(self.o[1] + self.r[1] * x + self.f[1] * z, 2)]

    def poly(self, pts):
        return [self.w(*p) for p in pts]

    def side(self, a, b):
        """Frente propio entre dos puntos (a = izquierda de quien lo mira)."""
        p, q = self.w(*a), self.w(*b)
        k = Obra(p, (q[0] - p[0], q[1] - p[1]), self.bag)
        k.tag = (a, b)
        return k

    def _put(self, x, z, make):
        c = (math.floor(x / 40.0) * 40.0 + 20.0, math.floor(z / 40.0) * 40.0 + 20.0)
        key = (tuple(self.o), round(self.yaw, 3), c)
        if key not in self.bag:
            self.bag[key] = {"pos": self.w(*c), "yaw": self.yaw, "p": []}
        self.bag[key]["p"].append(make(c[0], c[1]))

    def box(self, x0, x1, y0, y1, z0, z1, col, tex="plain", solid=False, gz=0.0, gx=0.0):
        x, y, z = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
        s = [round(abs(x1 - x0), 3), round(abs(y1 - y0), 3), round(abs(z1 - z0), 3)]
        self._put(x, z, lambda a, b: ["caja", [round(x - a, 3), round(y, 3), round(z - b, 3)], s, col, tex, gz, gx])
        if solid:
            self.hit(x0, x1, y0, y1, z0, z1)

    def hit(self, x0, x1, y0, y1, z0, z1, gx=0.0, gy=0.0):
        x, y, z = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
        s = [round(abs(x1 - x0), 3), round(abs(y1 - y0), 3), round(abs(z1 - z0), 3)]
        self._put(x, z, lambda a, b: ["choca", [round(x - a, 3), round(y, 3), round(z - b, 3)], s, gx, gy])

    def cyl(self, x, y, z, r, h, col, tex="plain"):
        self._put(x, z, lambda a, b: ["cil", [round(x - a, 3), y, round(z - b, 3)], r, h, col, tex])

    def ball(self, x, y, z, r, col, tex="plain"):
        self._put(x, z, lambda a, b: ["bola", [round(x - a, 3), y, round(z - b, 3)], r, col, tex])

    def luz(self, x, y, z, r, col="#ffdfae", k=1.0, halo=0.0, alto=None):
        """Luz de noche: radio, color, fuerza (1 = farol) y tamaño del destello (0 = no se ve el foco); alto = hasta dónde alumbra paredes."""
        self._put(x, z, lambda a, b: ["luz", [round(x - a, 3), round(y, 2), round(z - b, 3)], r, col, k, halo] + ([alto] if alto else []))

    def calco(self, x, y, z, name, w, h=None, luz=0.0, back=False):
        """Calcomanía de carteles.png (tools/textures/carteles.py), centrada; 'luz' = cuánto brilla el cartel de noche."""
        self._put(x, z, lambda a, b: ["calco", [round(x - a, 3), round(y, 3), round(z - b, 3)], name, round(w, 3), round(h or 0, 3), luz, -1 if back else 1])

    def text(self, x, y, z, t, w, col, back=False):
        self._put(x, z, lambda a, b: ["texto", [round(x - a, 3), y, round(z - b, 3)], t, w, col, -1 if back else 1])

    def prof(self, pts, z0, z1, col, tex="plain"):
        m = sum(p[0] for p in pts) / len(pts)
        self._put(m, z0, lambda a, b: ["perfil", [[round(p[0] - a, 3), round(p[1], 3)] for p in pts], round(z0 - b, 3), round(z1 - b, 3), col, tex])

    def face(self, pts, col, tex="plain", scale=2.0):
        m = [sum(p[i] for p in pts) / len(pts) for i in (0, 2)]
        self._put(m[0], m[1], lambda a, b: ["cara", [[round(p[0] - a, 3), round(p[1], 3), round(p[2] - b, 3)] for p in pts], col, tex, scale])

    def slab(self, pts, y0, y1, top, under=None, tex="concrete", scale=3.0):
        """Losa horizontal de contorno [x, z]: cara de arriba y de abajo."""
        m = [sum(p[i] for p in pts) / len(pts) for i in (0, 1)]
        self._put(m[0], m[1], lambda a, b: ["piso", [[round(p[0] - a, 3), round(p[1] - b, 3)] for p in pts], y0, y1, top, under or top, tex, scale])

    def rail(self, x0, x1, y, z, col="#8d9297", h=1.0, step=1.6, solid=True):
        self.box(x0, x1, y + h - 0.06, y + h, z - 0.03, z + 0.03, col, "metal")
        self.box(x0, x1, y + h * 0.5 - 0.03, y + h * 0.5 + 0.03, z - 0.02, z + 0.02, col, "metal")
        n = max(1, round((x1 - x0) / step))
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            self.box(x - 0.03, x + 0.03, y, y + h, z - 0.03, z + 0.03, col, "metal")
        if solid:
            self.hit(x0, x1, y, y + h, z - 0.06, z + 0.06)

    def stairs(self, x0, x1, z0, z1, y1, n, col=STONE):
        """Escalera que sube desde z0 (piso) hasta z1 (alto y1); choca como rampa."""
        for i in range(n):
            a, b = z0 + (z1 - z0) * i / n, z1
            self.box(x0, x1, y1 * i / n, y1 * (i + 1) / n, min(a, b), max(a, b), col, "concrete")
        self.ramp(x0, x1, z0, z1, 0.0, y1)

    def ramp(self, x0, x1, z0, z1, y0, y1, col=None):
        """Plano inclinado entre (z0, y0) y (z1, y1): sólo choque, y dibujo si hay color."""
        ln, up = abs(z1 - z0), y1 - y0
        ang = math.degrees(math.atan2(up, ln)) * (1 if z1 < z0 else -1)
        t, hyp = 0.3, math.hypot(ln, up)
        x, z = (x0 + x1) / 2, (z0 + z1) / 2
        y = (y0 + y1) / 2 - t / 2 / math.cos(math.radians(ang))
        s = [round(x1 - x0, 3), t, round(hyp, 3)]
        self._put(x, z, lambda a, b: ["choca", [round(x - a, 3), round(y, 3), round(z - b, 3)], s, round(ang, 3), 0.0])
        if col:
            self._put(x, z, lambda a, b: ["caja", [round(x - a, 3), round(y, 3), round(z - b, 3)], s, col, "concrete", 0.0, round(ang, 3)])

    def out(self):
        return list(self.bag.values())


def _sign(o, x, z, h, w, hh, col, lines, pole="#8b9096"):
    """Cartel sobre poste: lines = [(texto, alto relativo, ancho, color)], de los dos lados."""
    o.cyl(x, 0, z, 0.28, h, pole, "metal")
    o.box(x - w / 2, x + w / 2, h, h + hh, z - 0.35, z + 0.35, col)
    for t, y, tw, c in lines:
        o.text(x, h + hh * y, z + 0.37, t, tw, c)
        o.text(x, h + hh * y, z - 0.37, t, tw, c, True)
    o.hit(x - 0.3, x + 0.3, 0, h, z - 0.3, z + 0.3)


def _table(o, x, z, y, chair="#2447a8", top="#dfe3e6"):
    o.box(x - 0.6, x + 0.6, y + 0.72, y + 0.77, z - 0.38, z + 0.38, top)
    o.box(x - 0.05, x + 0.05, y, y + 0.72, z - 0.05, z + 0.05, "#6b7075", "metal")
    for sx in (-0.32, 0.32):
        for s in (-1, 1):
            o.box(x + sx - 0.21, x + sx + 0.21, y + 0.42, y + 0.47, z + s * 0.68 - 0.2, z + s * 0.68 + 0.2, chair)
            o.box(x + sx - 0.21, x + sx + 0.21, y + 0.47, y + 0.86, z + s * 0.88 - 0.02, z + s * 0.88 + 0.02, chair)
            o.box(x + sx - 0.03, x + sx + 0.03, y, y + 0.42, z + s * 0.68 - 0.03, z + s * 0.68 + 0.03, "#6b7075", "metal")
    o.hit(x - 0.62, x + 0.62, y, y + 0.8, z - 0.85, z + 0.85)


F, TOP = 3.4, 9.8            # piso del shopping y coronamiento del ladrillo


def _windows(o, x0, x1, n, z=0.0, y0=5.0, y1=8.0, w=1.9, glass=(2, 6), tones=("#5d5a58", "#c9beb2", "#8f7f76", "#3b3d45", "#b8a48f")):
    """Ventanas altas con dintel; las que en las fotos tienen gigantografías van con un paño liso, sin marcas."""
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        o.box(x - w / 2 - 0.22, x + w / 2 + 0.22, y1, y1 + 0.35, z, z + 0.12, BRICK2, "brick")
        o.box(x - w / 2 - 0.15, x + w / 2 + 0.15, y0 - 0.18, y0, z, z + 0.14, "#c9b5a2", "concrete")
        if i in glass:
            o.box(x - w / 2, x + w / 2, y0, y1, z, z + 0.05, GLASS, "glass")
            o.box(x - 0.04, x + 0.04, y0, y1, z, z + 0.09, "#2a2c30")
            o.box(x - w / 2, x + w / 2, (y0 + y1) / 2 - 0.04, (y0 + y1) / 2 + 0.04, z, z + 0.09, "#2a2c30")
        else:
            o.box(x - w / 2, x + w / 2, y0, y1, z, z + 0.05, tones[i % len(tones)])


def _bands(o, x0, x1, z=0.0):
    for y, h in ((3.9, 0.28), (8.75, 0.22), (TOP - 0.3, 0.3)):
        o.box(x0, x1, y, y + h, z, z + 0.14, BRICK2, "brick")


def _shop(o, x0, x1, z, s, tone, depth):
    """Local vacío del patio de comidas: s = hacia dónde queda el fondo (-1 norte, 1 sur). Sin marcas."""
    b = z + s * depth
    lo, hi = min(z, b), max(z, b)
    o.box(x0 + 0.25, x1 - 0.25, F, 6.6, b - 0.05, b + 0.05, "#d8d6d0", "plaster")
    for x in (x0, x1):
        o.box(x - 0.25, x + 0.25, F, 6.6, lo, hi, WHITE, "plaster", True)
    o.box(x0, x1, 6.35, 6.6, lo, hi, "#dcdbd6")
    o.box(x0 + 0.25, x1 - 0.25, 5.75, 6.85, z - 0.1, z + 0.1, tone)                 # marquesina lisa
    c0, c1 = x0 + 0.3, x1 - 2.0                                                    # mostrador, con paso a un costado
    o.box(c0, c1, F, F + 1.05, z + s * 0.4 - 0.3, z + s * 0.4 + 0.3, "#e6e4de", "plain", True)
    o.box(c0 - 0.05, c1 + 0.05, F + 1.05, F + 1.12, z + s * 0.4 - 0.38, z + s * 0.4 + 0.38, "#54585d")


def vas() -> dict:
    o = Obra((1491.4, 1201.6), (156.4, 10.7))
    d = o.side((-18, -10.9), (0, 0))                 # ochava de la entrada
    wf = o.side((-35.3, -44.5), (-18, -10.9))        # frente a Mendoza
    seats = obras_vas.interior(o, wf, d)             # los dos niveles por dentro, techos y estacionamiento
    o.box(72, 74.4, 9, 17, -31.6, -30, "#eeece6", "plaster")                          # torre blanca VAS
    for z, bk in ((-29.98, False), (-31.62, True)):
        o.text(73.2, 15.6, z, "VAS", 1.8, "#26282b", bk)
        o.box(72.4, 74, 12.4, 14.4, z - 0.01, z + 0.01, "#7a7d80", "slats")
    # ---------------------------------------------------------------- frente a la colectora
    def brick(x0, x1, y0=0.0, y1=TOP, z=0.0):
        o.box(x0, x1, y0, y1, z - 0.4, z, BRICK, "brick")
        o.hit(x0, x1, 0, y1, z - 0.4, z)
    brick(0, 39.7); brick(74.3, 95); brick(116, 137)
    for a_, b_ in ((0, 39.7), (74.3, 95), (116, 137)):
        _bands(o, a_, b_)
    _windows(o, 0.5, 39.2, 10, glass=(4, 5))
    _windows(o, 74.8, 94.5, 5, glass=(2,))
    _windows(o, 116.5, 136.5, 5, glass=(2,))
    for i in range(6):                               # ventanas bajas del semisubsuelo
        x = 1.6 + i * 3.4
        o.box(x, x + 2.5, 1.5, 2.5, 0, 0.06, "#25282b", "glass")
        o.box(x - 0.1, x + 2.6, 2.5, 2.75, 0, 0.12, BRICK2, "brick")
    for x, w, c, t in ((22.4, 7.4, "#2b3f7d", "HOSPITAL PRIVADO"), (31, 7.8, "#1d62b8", "FARMACIA")):
        o.box(x, x + w, 0.15, 2.7, 0, 0.06, GLASS, "glass")
        o.box(x, x + w, 2.7, 3.5, 0, 0.25, c)
        o.text(x + w / 2, 3.1, 0.27, t, w * 0.72, "#ffffff")
    for a_, b_ in ((74.3, 95), (116, 137)):          # vidrieras de planta baja
        for i in range(5):
            x = a_ + 0.6 + i * (b_ - a_ - 0.8) / 5
            o.box(x, x + 3.3, 0.2, 3.1, 0, 0.06, "#c6ccd0" if i % 2 else GLASS, "glass" if i % 2 == 0 else "plain")
            o.box(x - 0.1, x + 3.4, 3.1, 3.4, 0, 0.12, BRICK2, "brick")
    for a_ in (39.7, 66.8):                          # paños vidriados con cruces
        o.box(a_, a_ + 7.5, 3.4, 9.2, -0.7, -0.6, "#66747e", "glass")
        o.box(a_, a_ + 7.5, 9.2, 9.6, -0.8, -0.4, "#3a3d42")
        o.box(a_, a_ + 7.5, 0.1, 2.7, -0.7, -0.6, GLASS, "glass")
        o.box(a_, a_ + 7.5, 2.7, 3.5, -0.7, -0.3, "#1d62b8" if a_ < 50 else "#2c2e33")
        o.hit(a_, a_ + 7.5, F, 9.6, -0.8, -0.5)
        for i in range(3):
            c = a_ + 1.25 + i * 2.5
            o.box(c - 1.25, c - 1.17, 3.5, 9.2, -0.6, -0.5, "#3a3d42")
            for s in (-1, 1):
                o.box(c - 0.05, c + 0.05, 6.35 - 3.05, 6.35 + 3.05, -0.6, -0.52, "#3a3d42", gz=s * 23.5)
    o.box(47.4, 49.8, 3.8, 3.86, 0, 0.1, "#ffffff")
    for a_ in (47.2, 64):                            # pilares del arco
        o.box(a_, a_ + 2.8, 0, 10.5, -1.6, 0.35, BRICK, "brick", True)
        o.box(a_ - 0.1, a_ + 2.9, 10.1, 10.6, -1.7, 0.45, BRICK2, "brick")
        for y0_, y1_ in ((0.9, 3.6), (4.6, 8.6)):
            o.box(a_ + 0.5, a_ + 2.3, y0_, y1_, 0.35, 0.4, "#d9d4cc" if a_ < 50 else "#cfc3b6")
    o.box(47.75, 49.45, 1.6, 3.3, 0.4, 0.44, "#c8262c"); o.box(48.45, 48.75, 1.85, 3.05, 0.44, 0.47, "#ffffff"); o.box(48, 49.2, 2.3, 2.6, 0.44, 0.47, "#ffffff")
    arc = [(57 + 5.6 * math.cos(math.pi * k / 16), 5.3 + 3.5 * math.sin(math.pi * k / 16)) for k in range(17)]
    o.prof([(64, 10), (64, 5.3)] + arc + [(50, 5.3), (50, 10)], -0.9, -0.1, BRICK, "brick")
    o.prof(arc, -0.75, -0.65, "#75858f", "glass")
    for k in range(1, 6):
        x = 57 + 5.6 * (k / 3 - 1)
        y = 5.3 + 3.5 * math.sqrt(max(0.0, 1 - ((x - 57) / 5.6) ** 2))
        if y > 5.4:
            o.box(x - 0.05, x + 0.05, 5.3, y, -0.65, -0.55, "#2a2c30")
    o.box(50, 64, 4.1, 5.3, -1.0, -0.2, "#23201e")
    o.box(50, 64, 9.3, 10, -0.1, 0.05, BRICK2, "brick")
    # pasaje cubierto: paredes con vidrieras
    o.box(51.5, 62.5, F, TOP, -40.3, -39.95, BRICK, "brick"); o.hit(51.5, 62.5, F, TOP, -40.3, -39.9)   # contrafrente sobre la calle
    for i in range(3):
        o.box(52.6 + i * 3.4, 54.9 + i * 3.4, 4.6, 8.4, -40.36, -40.3, "#4a535a", "glass")
    # Carrefour y punta clara
    for a_, b_ in ((95, 116), (137, 156.8)):
        for x0, x1, y0 in (((a_, 103, 0), (103, 108.2, 3.0), (108.2, b_, 0)) if a_ == 95 else ((a_, b_, 0),)):       # hueco: puerta sur
            o.box(x0, x1, y0, 9.6, -0.5, -0.1, "#d3d5cf", "plaster"); o.hit(x0, x1, y0, 9.6, -0.5, -0.1)
        for y in (3.4, 5.5, 7.6):
            o.box(a_, b_, y, y + 0.05, -0.1, -0.07, "#a9aca6")
        for i in range(1, 6):
            x = a_ + (b_ - a_) * i / 6
            o.box(x - 0.025, x + 0.025, 0, 9.6, -0.1, -0.07, "#a9aca6")
    o.text(105.5, 7.4, 0.0, "CARREFOUR", 12.5, "#1f3f94")
    for x0, x1, y0 in ((100.4, 103, 0.1), (103, 108.2, 3.0), (108.2, 110.8, 0.1)):
        o.box(x0, x1, y0, 4.6, -0.1, 0.0, "#5e6d77", "glass")
    for x in (100.4, 103, 108.2, 110.8):
        o.box(x - 0.06, x + 0.06, 0, 4.6, 0.0, 0.08, "#c6c9cb", "metal")
    o.box(100.2, 111, 4.6, 5.0, -0.1, 1.4, "#c6c9cb", "metal")
    # ---------------------------------------------------------------- lateral este
    ea = o.side((156.8, 0), (155, -59))
    ea.box(0, 59, 0, 9.6, -0.4, 0, "#d3d5cf", "plaster"); ea.hit(0, 59, 0, 9.6, -0.4, 0)
    ea.box(5, 26, 0.2, 3.6, 0, 0.06, GLASS, "glass"); ea.box(5, 26, 3.6, 4.6, 0, 0.3, "#2c3c50")
    ea.box(12, 18, 0.1, 5.6, 0.0, 0.4, "#3a3d42"); ea.text(15, 4.9, 0.42, "VAS", 3.6, "#ffffff")
    ea.text(24, 7.8, 0.05, "CARREFOUR", 8, "#1f3f94")
    # fondos
    o.box(105, 155, 0, 9.6, -59.2, -58.8, "#c9cbc5", "plaster")
    o.hit(105, 155, F, 9.6, -59.2, -58.8)
    for i in range(4):
        o.box(112 + i * 10, 118 + i * 10, 0.1, 4.2, -59.26, -59.2, "#8d9296", "shutter")
    o.box(63, 105, 0, 9.2, -57.7, -57.3, BRICK, "brick"); o.hit(63, 105, F, 9.2, -57.7, -57.3)
    # ---------------------------------------------------------------- ochava: VAS, escalinata y rampa
    for a_, b_ in ((0, 4.3), (16.7, 21)):
        d.box(a_, b_, 0, TOP, -0.4, 0, BRICK, "brick"); d.hit(a_, b_, F, TOP, -0.4, 0)
        _bands(d, a_, b_)
        d.box((a_ + b_) / 2 - 0.9, (a_ + b_) / 2 + 0.9, 5, 8, 0, 0.06, GLASS, "glass")
    d.box(4.3, 16.7, 6.3, 9.9, -0.5, 0.35, "#25262b")
    d.text(10.5, 7.9, 0.38, "VAS", 7.4, "#f4f4f4")
    for a_, b_ in ((4.3, 8.3), (12.7, 16.7)):
        d.box(a_, b_, F, 6.3, -0.3, -0.2, "#7d8b95", "glass"); d.hit(a_, b_, F, 6.3, -0.35, -0.15)
    for x in (4.4, 6.3, 8.3, 12.7, 14.7, 16.6):
        d.box(x - 0.06, x + 0.06, F, 6.3, -0.35, -0.1, "#c6c9cb", "metal")
    d.box(4.3, 16.7, F + 2.5, F + 2.6, -0.35, -0.1, "#c6c9cb", "metal")
    d.box(0, 21, 0, F, 0, 4.2, STONE, "concrete", True)                               # terraza
    d.slab([(0, 0), (21, 0), (21, 4.2), (0, 4.2)], F, F + 0.03, "#d8d0c0")
    d.stairs(4.6, 16.4, 10.6, 4.2, F, 20)
    for a_, b_ in ((0, 4.4), (16.6, 21)):            # canteros de piedra a los lados
        d.box(a_, b_, 0, 2.1, 4.2, 8.4, "#c4b9a6", "concrete", True)
        d.box(a_ + 0.2, b_ - 0.2, 2.1, 3.0, 4.4, 8.2, "#56733f", "leaves")
        d.rail(a_, b_, F, 4.1)
    for x in (4.5, 10.5, 16.5):                      # pasamanos
        for i in range(5):
            z = 10.4 - i * 1.5
            y = F * (10.6 - z) / 6.4
            d.box(x - 0.03, x + 0.03, y, y + 0.95, z - 0.03, z + 0.03, "#a9adb0", "metal")
        d._put(x, 7.4, lambda a, b, x=x: ["caja", [round(x - a, 3), F / 2 + 0.95, round(7.4 - b, 3)], [0.06, 0.06, 7.2], "#a9adb0", "metal", 0.0, 28.0])
    # frente a Mendoza: ladrillo, planta baja en sombra y rampa que baja hacia el norte
    wf.box(0, 37.8, 3.1, TOP, -0.4, 0, BRICK, "brick"); wf.hit(0, 37.8, F, TOP, -0.4, 0)
    _bands(wf, 0, 37.8)
    _windows(wf, 0.8, 37, 9, glass=(8,))
    ln, wid = 34.0, 2.6
    up = wf.side((37.8, 0), (37.8, -10))             # marco girado: la rampa corre a lo largo del frente
    # en ese marco x va hacia adentro del edificio y z hacia el sur del frente
    up.ramp(-wid - 0.1, -0.1, -ln, 0.0, 0.0, F, "#cbc3b4")
    ang = math.degrees(math.atan2(F, ln))
    for x in (-wid - 0.1,):
        up._put(x, -ln / 2, lambda a, b, x=x: ["caja", [round(x - a, 3), F / 2 + 1.0, round(-ln / 2 - b, 3)], [0.07, 0.07, ln], "#a9adb0", "metal", 0.0, -ang])
        for i in range(12):
            z = -ln + 1.5 + i * 2.85
            y = F * (z + ln) / ln
            up.box(x - 0.03, x + 0.03, y, y + 1.0, z - 0.03, z + 0.03, "#a9adb0", "metal")
            if y > 1.0:
                up.box(x + 0.2, x + 0.5, 0, y - 0.25, z - 0.15, z + 0.15, "#b7ae9f", "concrete")
    m = Obra(d.w(0, 0), (d.r[0] + wf.r[0], d.r[1] + wf.r[1]), o.bag)                  # cuña entre la rampa y la terraza
    for i in range(8):
        k = 0.4 * (i + 1) * 0.29
        m.box(-k, k, 0, F, 0.4 * i, 0.4 * (i + 1), STONE, "concrete", True)
    up._put(-wid - 0.1, -ln / 2, lambda a, b: ["choca", [round(-wid - 0.1 - a, 3), F / 2 + 0.5, round(-ln / 2 - b, 3)], [0.1, 1.0, ln], round(-ang, 3), 0.0])
    # ---------------------------------------------------------------- patio interior, entre el shopping y el hospital
    pa = o.side((51.5, -40.3), (9, -40.3))
    pa.box(0, 42.5, 0, TOP, -0.4, 0, BRICK, "brick"); pa.hit(0, 42.5, F, TOP, -0.4, 0)
    _bands(pa, 0, 42.5)
    for i in range(6):
        x = 1.2 + i * 7
        pa.box(x, x + 4.6, 0.1, 3.7, 0, 0.07, "#3b3430", "glass"); pa.box(x + 0.4, x + 4.2, 4.6, 8.4, 0, 0.06, "#4a535a", "glass")
        pa.box(x - 1.2, x - 0.2, 0, TOP, 0, 0.35, BRICK, "brick", True)
        pa.box(x + 2.25, x + 2.35, 0.1, 8.4, 0.07, 0.12, "#2a2c30")
    vw = o.side((63, -57.5), (63, -40.3))            # frente negro VAS del bloque de comidas
    vw.box(0, 13.5, 0, 3.9, -0.3, 0, "#24262a"); vw.box(13.5, 17.2, 3.0, 3.9, -0.3, 0, "#24262a"); vw.box(16.9, 17.2, 0, 3.0, -0.3, 0, "#24262a")
    vw.box(0, 17.2, 8.2, 9.4, -0.3, 0, "#24262a"); vw.hit(0, 17.2, F, 9.4, -0.3, 0); vw.hit(0, 13.5, 0, F, -0.3, 0)
    for x in (0.2, 3.6, 6.95, 10.3, 13.65, 17.0):    # ventanal del patio de comidas: se ve hacia los dos lados
        vw.box(x - 0.2, x + 0.2, 3.9, 8.2, -0.3, 0, "#24262a")
    vw.box(0, 17.2, 6.0, 6.08, -0.2, -0.1, "#3a3d42", "metal")
    for i in range(4):
        vw.box(0.4 + i * 3.35, 3.4 + i * 3.35, 0.2, 3.1, 0, 0.05, GLASS, "glass")
    vw.box(13.4, 17.0, 3.0, 3.3, 0, 1.2, "#3a3d42", "metal")                                        # alero del ingreso interno
    vw.text(8.6, 5.9, 0.12, "VAS", 9.5, "#f4f4f4"); vw.box(0, 17.2, 3.9, 4.0, -0.3, 0.1, "#3a3d42")
    for x in (41.5, 45, 48.5, 52):                   # pérgola negra (deja libre la salida de la calle interna)
        for z in (-43, -49.5):
            o.box(x - 0.08, x + 0.08, 0, 3.0, z - 0.08, z + 0.08, DARK, "metal", True)
        o.box(x - 0.06, x + 0.06, 2.9, 3.1, -49.8, -42.6, DARK, "metal")
    for i in range(9):
        o.box(41.1, 52.4, 3.1, 3.18, -49.6 + i * 0.8, -49.35 + i * 0.8, DARK, "metal")
    o.box(41.1, 52.4, 2.5, 3.3, -49.9, -49.75, "#2b2320")
    for x, z in ((20, -45.5), (41, -46), (27, -55)):   # canteros octogonales de chapa oxidada
        o.cyl(x, 0, z, 1.9, 0.75, "#6b4a35", "concrete"); o.cyl(x, 0.75, z, 1.75, 0.06, "#5a4a35", "dirt")
        o.hit(x - 1.5, x + 1.5, 0, 0.8, z - 1.5, z + 1.5)
        for k in range(7):
            o.ball(x + 1.1 * math.cos(k * 0.9), 1.0 + 0.12 * (k % 3), z + 1.1 * math.sin(k * 0.9), 0.55, "#c8b52e" if k % 2 else "#7f9440", "leaves")
    for k, (x, z) in enumerate(((13, -49), (15.2, -49.4), (17.4, -49.4), (19.6, -49.2), (31, -47), (33.2, -47))):
        o.box(x - 0.95, x + 0.95, 0.38, 0.5, z - 0.35, z + 0.35, "#e4dfd2", "concrete", True)
        o.box(x - 0.95, x + 0.95, 0.5, 1.0, z - 0.42, z - 0.3, "#e4dfd2", "concrete", gx=-14)
        o.box(x - 0.9, x + 0.9, 0, 0.4, z - 0.12, z + 0.2, "#d6d0c2", "concrete")
    for x, z in ((24, -48.5), (37, -52), (12, -55), (50, -56)):  # faroles dobles
        o.cyl(x, 0, z, 0.09, 3.6, DARK, "metal"); o.hit(x - 0.12, x + 0.12, 0, 3.6, z - 0.12, z + 0.12)
        o.box(x - 0.45, x + 0.45, 3.35, 3.42, z - 0.03, z + 0.03, DARK, "metal")
        for s in (-0.42, 0.42):
            o.box(x + s - 0.13, x + s + 0.13, 3.42, 3.85, z - 0.13, z + 0.13, "#f3e2b0"); o.box(x + s - 0.18, x + s + 0.18, 3.85, 3.95, z - 0.18, z + 0.18, DARK)
    for x, z in ((30, -51.5), (34, -56), (39, -56.5), (47, -53.5), (52, -53)):  # sombrillas verdes y mesas altas
        o.cyl(x, 0, z, 0.04, 2.6, "#6b7075", "metal")
        for k in range(8):
            a0, a1 = math.tau * k / 8, math.tau * (k + 1) / 8
            o.face([(x, 2.9, z), (x + 1.6 * math.cos(a0), 2.35, z + 1.6 * math.sin(a0)), (x + 1.6 * math.cos(a1), 2.35, z + 1.6 * math.sin(a1))], "#2f8f78")
        o.box(x - 0.6, x + 0.6, 1.0, 1.06, z - 0.6, z + 0.6, "#4a3a30", "slats", False)
        o.hit(x - 0.5, x + 0.5, 0, 1.05, z - 0.5, z + 0.5)
        for sx, sz in ((-0.95, 0), (0.95, 0), (0, -0.95), (0, 0.95)):
            o.box(x + sx - 0.17, x + sx + 0.17, 0.68, 0.73, z + sz - 0.17, z + sz + 0.17, DARK); o.box(x + sx - 0.03, x + sx + 0.03, 0, 0.68, z + sz - 0.03, z + sz + 0.03, DARK)
    # ---------------------------------------------------------------- borde, portones y carteles
    def fence(p, q, piers=12.0, mesh=True):
        g = o.side(p, q); ln_ = math.dist(o.w(*p), o.w(*q))
        g.box(0, ln_, 0, 0.55, -0.15, 0.15, BRICK, "brick")
        g.hit(0, ln_, 0, 1.6, -0.15, 0.15)
        m_ = max(1, round(ln_ / piers))
        for i in range(m_ + 1):
            x = ln_ * i / m_
            g.box(x - 0.35, x + 0.35, 0, 2.3, -0.35, 0.35, BRICK, "brick"); g.box(x - 0.42, x + 0.42, 2.3, 2.45, -0.42, 0.42, BRICK2, "brick")
        if mesh:
            for y in (0.9, 1.25, 1.6):
                g.box(0, ln_, y - 0.02, y + 0.02, -0.02, 0.02, "#9aa0a4", "metal")
            for i in range(int(ln_ / 3)):
                g.box(i * 3 + 1.47, i * 3 + 1.53, 0.55, 1.65, -0.03, 0.03, "#9aa0a4", "metal")
    south = 17.2
    fence((22, south), (49.5, south)); fence((64.5, south), (157, south)); fence((168, south), (196, south))
    fence((-23, 3.2), (-18.6, 5.6)); fence((-14.2, 8.0), (-9.5, 10.6));          # portón peatonal de la escalinata
    fence((-9.5, 10.6), (22, south))
    fence((-60.5, -44), (-44.5, -3.5)); fence((-44.5, -3.5), (-23, 3.2)); fence((-90, -107), (-66.5, -58))
    for a_, b_ in ((44, 49.5), (64.5, 70), (152, 157), (168, 173)):                     # muros altos de ladrillo en los accesos
        o.box(a_, b_, 0, 2.6, south - 0.3, south + 0.3, BRICK, "brick", True); o.box(a_ - 0.1, b_ + 0.1, 2.6, 2.8, south - 0.4, south + 0.4, BRICK2, "brick")
    _sign(o, 43, 15.6, 7.0, 7.5, 2.6, "#efeee8", [("SHOWCASE", 0.62, 6.2, "#2b2d33"), ("CINEMAS", 0.25, 2.6, "#2b62b0")])
    _sign(o, 73, 15.6, 11.0, 4.2, 1.3, "#c1272d", [("McDonald's", 0.5, 3.5, "#ffffff")], "#7d7468")
    obras_vas.arches(o, 73, 12.35, 15.6, 3.8, 3.0, 0.42)
    # tótem de la esquina de la playa: prisma azul sobre pilares de ladrillo
    tx, tz = 170.6, 15.2
    o.cyl(tx, 0, tz, 0.4, 9.0, "#1f4fa3", "metal"); o.hit(tx - 0.4, tx + 0.4, 0, 6, tz - 0.4, tz + 0.4)
    tri = [(tx + 2.9 * math.cos(math.radians(a)), tz + 2.9 * math.sin(math.radians(a))) for a in (90, 210, 330)]
    for p, q in ((tri[1], tri[0]), (tri[2], tri[1]), (tri[0], tri[2])):
        k = o.side(p, q); ln_ = math.dist(p, q)
        if (k.o[0] + (k.r[0] * ln_) / 2 + k.f[0] - o.w(tx, tz)[0]) ** 2 + (k.o[1] + (k.r[1] * ln_) / 2 + k.f[1] - o.w(tx, tz)[1]) ** 2 < 2.2 ** 2:
            k = o.side(q, p)
        k.box(0, ln_, 9.0, 12.4, -0.12, 0.1, "#1f4fa3"); k.text(ln_ / 2, 10.6, 0.13, "Carrefour", ln_ * 0.8, "#ffffff")
    for x0, h_ in ((168.0, 3.1), (171.8, 2.8)):
        o.box(x0, x0 + 1.5, 0, h_, 16.6, 18.0, BRICK, "brick", True); o.box(x0 - 0.1, x0 + 1.6, h_, h_ + 0.18, 16.5, 18.1, BRICK2, "brick")
    o.box(169.4, 172.4, 0.12, 2.3, 10.6, 12.6, "#3f9a4c", "corrugated", True); o.box(169.3, 172.5, 2.3, 2.4, 10.5, 12.7, "#e9efe6"); o.text(170.9, 1.3, 12.63, "RECICLEMOS", 2.4, "#ffffff")
    # playa del costado: cocheras con techo de chapa en el medio y columnas de luz
    for x0, x1 in ((169.6, 174.6), (175.4, 180.4)):
        s = 1 if x0 < 172 else -1
        xp = x1 if s > 0 else x0
        for i in range(12):
            z = 5 - i * 5.4
            o.box(xp - 0.07, xp + 0.07, 0, 2.6, z - 0.07, z + 0.07, "#5d6368", "metal", True); o.box(x0, x1, 2.5, 2.6, z - 0.05, z + 0.05, "#5d6368", "metal")
        o.box(x0 - 0.2, x1 + 0.2, 2.62, 2.68, -55, 6, "#a4a9ac", "corrugated")
    for x0, x1, n_ in ((169.4, 174.6, 23), (175.4, 180.6, 23), (191, 196, 21)):
        for i in range(n_):
            z = 5.6 - i * 2.7
            o.box(x0, x1, 0.02, 0.03, z - 0.05, z + 0.05, "#e9e7dc")
    for z in (0, -11, -22, -33, -44, -53):           # noche: playa, frentes e interior
        o.luz(175, 2.55, z, 15, "#fff1d6", 0.9, 0.7, 5)
    for x in range(8, 156, 13):
        o.luz(x, 5.2, 1.4, 14, "#ffe6b8", 1.4, 0.0, 9)
    for z in (-6, -18, -30, -42, -54):
        o.luz(193, 8, z, 17, "#fff1d6", 0.8, 0.0)
    for x in range(8, 143, 10):
        o.luz(x, 8.2, -14, 10, "#fff4e0", 0.75, 0.0, 11)
    for x in (68, 78, 88, 98, 112):
        for z in (-43, -35):
            o.luz(x, 8.6, z, 10, "#fff4e0", 0.75, 0.0, 12)
    for x in (4, 12, 20, 28):
        wf.luz(x, 8.2, -11, 10, "#fff4e0", 0.75, 0.0, 11); wf.luz(x, 5.0, 1.5, 13, "#ffe6b8", 1.3, 0.0, 9)
    for x in (30, 60, 90):
        o.luz(x, 4.0, -68, 12, "#e6f0ff", 0.8, 0.0, 8)
    c = o.side((-30, -1.5), (-14, 6.5))
    _sign(c, 5, 0.6, 8.5, 5.2, 4.6, "#e9eef2", [("HOSPITAL", 0.72, 4.0, "#3b7fc0"), ("PRIVADO", 0.5, 3.6, "#3b7fc0"), ("GUARDIA 24 HS", 0.15, 4.0, "#c8262c")])
    o.box(26, 36, 3.1, 9.4, 5.6, 6.0, "#33363b"); o.box(26, 36, 9.4, 10.1, 5.5, 6.1, "#c1272d")       # pantalla publicitaria, sin aviso
    for x in (27.5, 34.5):
        o.box(x - 0.2, x + 0.2, 0, 3.1, 5.6, 6.0, "#3a3d42", "metal", True)
    o.box(14, 20.5, 0.15, 2.7, 3.2, 5.6, "#d9a425", "corrugated", True)                # grupo electrógeno
    cars = [([75.5, 3.4], [99.5, 3.4], 8), ([112, 3.4], [155, 3.4], 14), ([77, 14], [146, 14], 21), ([39, 3.6], [46.5, 3.6], 2)]
    park = [[o.w(*a_), o.w(*b_), n_, 90 - o.yaw] for a_, b_, n_ in cars]
    park += [[o.w(-56, -46), o.w(-42.5, -13), 9, 90 - wf.yaw], [wf.w(3, 6.2), wf.w(33, 6.2), 9, 90 - wf.yaw], [o.w(115, -66), o.w(150, -67), 9, 90 - o.yaw]]
    side = 180 - o.yaw                               # playa: de punta a los pasillos
    park += [[o.w(172, 3.8), o.w(172, -23), 7, side], [o.w(172, -28), o.w(172, -54), 6, side], [o.w(178, 3), o.w(178, -30), 8, side + 180], [o.w(178, -36), o.w(178, -55), 4, side + 180], [o.w(193.5, 2), o.w(193.5, -46), 9, side + 180]]
    park += [[o.w(9.5, -25), o.w(41, -25), 6, 90 - o.yaw], [o.w(12, -3.8), o.w(46, -3.8), 7, 90 - o.yaw], [wf.w(3.2, -12.3), wf.w(22, -12.3), 5, 90 - wf.yaw]]      # bajo el edificio
    park.append([o.w(5, 10.6), o.w(20.5, 13.8), 5, 90 - o.yaw - 11.8])
    zona = [[1404.5, 1091.5], [1700, 1117.5], [1694.5, 1236], [1515.9, 1222.6], [1480, 1212.6], [1465, 1203.2], [1449.8, 1198.2]]
    green = [[(10, -57), (22, -57.5), (24, -59.8), (10, -59.8)], [(29, -59.6), (60, -59.6), (60, -57.8), (29, -57.6)], [(-31, -0.6), (-24, 1.6), (-19.6, 3.8), (-20.4, 4.9), (-30, 1.4)],
             [(-60, -100), (-28, -98), (-28, -92), (-58, -93)], [(22, south - 1.6), (43, south - 1.6), (43, south - 0.4), (22, south - 0.4)],
             [(158.2, 6), (159.8, 6), (159.8, -30), (158.2, -30)]]
    soil = [{"k": "green", "p": o.poly(g), "borde": "#d8d2c4"} for g in green]
    soil += [{"k": "plaza", "p": o.poly([(9, -40.3), (63, -40.3), (63, -60), (9, -60), (2.3, -53.7)])},
             {"k": "concrete", "tras_vereda": True, "p": zona}]
    trees = [(*o.w(x, 16.2), "pindo") for x in (71.5, 84, 96, 108, 120, 132, 144)] + [(*o.w(x, 15.8), "palm") for x in (24, 31)]
    trees += [(*o.w(x, z), t) for x, z, t in ((13, -58.4, "round"), (19, -58.5, "tall"), (34, -58.6, "round"), (43, -58.6, "tall"), (52, -58.6, "round"), (-21.6, 3.2, "palm"), (-28.4, 0.4, "palm"),
                                            (-50, -96, "tall"), (-38, -95, "round"), (159, -4, "jacaranda"), (159, -13, "jacaranda"))]
    lawn = [[*o.w(a_, z), *o.w(b_, z), n_, 1.0] for a_, b_, z, n_ in ((10.5, 23.5, -58.8, 14), (30, 59, -58.8, 30), (23, 42, south - 1, 12))]
    hosp = {"id": "vas-hospital", "a": o.w(22.5, -70.3), "b": o.w(89, -71.8), "fondo": 21, "h": 10.8, "pared": "#9c5b42", "material": "ladrillo", "locales": [{"w": 1, "frente": "pared"}],
            "detalles": [{"k": "panel", "u": [2 + 9.1 * i, 9 + 9.1 * i], "y": [y, y + 1.7], "d": 0.05, "tex": "glass", "c": "#46525c", "rep": 3} for i in range(7) for y in (1.0, 4.4, 7.8) if not (i == 3 and y < 2)]
            + [{"k": "panel", "u": [29.5, 36.5], "y": [0.05, 2.9], "d": 0.05, "tex": "glass", "c": "#8fa0aa", "rep": 4}, {"k": "caja", "u": [28.5, 37.5], "y": [2.95, 4.0], "d": [0, 1.6], "c": "#2b4f8f"},
               {"k": "texto", "u": [33], "y": 3.48, "d": 1.62, "t": "HOSPITAL PRIVADO", "ancho": 6.4, "c": "#ffffff"}]}
    q = lambda t: [round(1436.4 - 0.419 * t, 2), round(1204.6 - 0.908 * t, 2)]            # comercios de enfrente, sobre Mendoza
    ctx = [{"id": "vas-alfatay", "a": q(0), "b": q(14), "fondo": 9, "h": 4.1, "pared": "#c4472f", "locales": [{"w": 1, "frente": "pared"}],
            "detalles": [{"k": "panel", "u": [2.6, 5.2], "y": [0.5, 3.1], "d": 0.05, "tex": "glass", "c": "#b9c0c0", "rep": 2}, {"k": "texto", "u": [1.3], "y": 3.3, "d": 0.05, "t": "AL FATAY", "ancho": 2.2, "c": "#ffffff"},
                         {"k": "caja", "u": [6.6, 9.8], "y": [2.0, 3.5], "d": [0, 0.15], "c": "#2c2826"}, {"k": "texto", "u": [8.2], "y": 2.75, "d": 0.16, "t": "COMIDA ÁRABE", "ancho": 2.7, "c": "#f2e6cf"}]},
           {"id": "vas-ctx2", "a": q(14.4), "b": q(23), "fondo": 9, "h": 5.2, "pared": "#2a2a2c", "locales": [{"w": 1, "frente": "vidriera_oscura"}]},
           {"id": "vas-ctx3", "a": q(23.2), "b": q(33), "fondo": 9, "h": 4.8, "pared": "#d9d8d3", "locales": [{"w": 5, "frente": "vidriera_oscura"}, {"w": 5, "frente": "cortina"}]},
           {"id": "vas-ctx4", "a": q(33.2), "b": q(42), "fondo": 9, "h": 5.0, "pared": "#2f7d4d", "locales": [{"w": 1, "frente": "vidriera_oscura"}]}]
    return {"aclarar": 0.62, "zona": zona, "quitar_edificios": ["way/409557807", "way/333214448", "way/1216317601"], "suelo": soil, "frentes": [hosp] + ctx, "piezas": o.out(), "arboles": trees,
            "sin_arboles": [o.poly([(50, 15), (64, 15), (64, 24), (50, 24)]), d.poly([(2, 10), (19, 10), (19, 34), (2, 34)])],
            "faroles": [o.w(x, z) for x, z in ((66, 16.2), (90, 16.3), (126, 16.3), (22.5, 16.2), (-52.7, -29.6), (-58, -62), (100, -64), (140, -64), (-20, -84), (184.5, -8), (184.5, -40))], "pastos": lawn, "estacionados": park, "asientos": seats}


def vidon() -> dict:
    """Esquina de Av. Argentina, Guadalupe y Río de Janeiro. Frente = Guadalupe; Av. Argentina queda a la izquierda (x = 0)."""
    o = Obra((999.8, 1188.4), (0.875, -0.483))
    g, teal, wood = "#1f4a3a", "#1f8576", "#7b5a3c"
    # entrada verde sobre Av. Argentina
    e = o.side((1.6, -16.6), (1.6, -9.4))
    for a, b in ((0, 1.25), (5.95, 7.2)):
        e.box(a, b, 0, 3.4, -1.1, 0, g, "plain", True)
        e.text((a + b) / 2, 2.55, 0.03, "Vidón", 0.7, "#cfe3d2"); e.box(a + 0.2, b - 0.2, 0.5, 0.95, 0, 0.03, "#2c6a50")
    e.box(0, 7.2, 3.4, 5.0, -1.1, 0, g, "plain", True)
    for x in (1.2, 6.0):
        e.text(x, 4.3, 0.03, "Quilmes", 1.5, "#dfe9dc")
    for z, r, c in ((0.0, 1.05, "#e7efe4"), (0.1, 0.93, "#17382c")):
        e.prof([(3.6 + r * math.cos(math.tau * k / 24), 4.35 + r * math.sin(math.tau * k / 24)) for k in range(24)], z, z + 0.1, c)
    e.text(3.6, 4.4, 0.22, "Vidón", 1.4, "#f3f6ee"); e.text(3.6, 3.85, 0.22, "BAR", 0.45, "#f3f6ee")
    # cartel circular de la esquina
    s = o.side((1.2, -5.6), (6.2, -1.2))
    s.cyl(3.3, 0, 0, 0.16, 5.2, "#4a5a50", "metal"); s.hit(3.1, 3.5, 0, 5, -0.2, 0.2)
    for r, z0, z1, c in ((2.0, -0.2, 0.2, "#8f9b94"), (1.85, -0.24, 0.24, "#5e6f66")):
        s.prof([(3.3 + r * math.cos(math.tau * k / 28), 6.6 + 0.82 * r * math.sin(math.tau * k / 28)) for k in range(28)], z0, z1, c)
    for bk, z in ((False, 0.27), (True, -0.27)):
        s.text(3.3, 6.7, z, "Vidón", 2.7, "#e9efe9", bk); s.text(3.3, 5.8, z, "BAR", 0.8, "#e9efe9", bk)
    p = o.side((1.4, -9.0), (1.4, -4.6))             # cerco de madera turquesa
    for i in range(5):
        p.box(0, 4.4, 0.1 + i * 0.27, 0.32 + i * 0.27, -0.08, 0, teal, "slats")
    p.hit(0, 4.4, 0, 1.5, -0.1, 0.05)
    # cerramiento verde con terraza arriba
    X0, X1, Z0, Z1, H = 10.0, 22.0, -13.0, -5.0, 3.2
    o.box(X0, X1, H - 0.2, H, Z0, Z1, "#5a4a3a", "slats", True)
    o.slab([(X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)], H, H + 0.02, "#8d7355", tex="slats")
    for a, b, z in ((X0, X1, Z1), (X0, X1, Z0)):
        o.box(a, b, 2.45, H, z - 0.06, z + 0.06, "#1d5a4a")
        o.box(a, b, 0, 0.55, z - 0.06, z + 0.06, "#1d5a4a")
        for i in range(7):
            x = a + (b - a) * i / 6
            o.box(x - 0.14, x + 0.14, 0, H, z - 0.08, z + 0.08, "#1d5a4a", "plain", True)
        if z == Z1:
            o.hit(a, b, 0, H, z - 0.06, z + 0.06)
    for z in (-11, -9, -7):
        o.box(X1 - 0.08, X1 + 0.08, 0, H, z - 0.12, z + 0.12, "#1d5a4a", "plain", True)
    o.box(X0 - 0.06, X0 + 0.06, 2.6, H, Z0, Z1, "#1d5a4a")
    o.rail(X0, X1, H, Z1, "#24443a", 1.05); o.rail(X0, X1, H, Z0, "#24443a", 1.05)
    k = o.side((X0, Z0), (X0, Z1)); k.rail(0, 8, H, 0, "#24443a", 1.05)
    k = o.side((X1, -5.0), (X1, -9.6)); k.rail(0, 4.6, H, 0, "#24443a", 1.05)
    for x in (11.6, 14.2, 16.8, 19.4):
        _table(o, x, -7.2, H, "#2c3b36", "#3d4a45"); _table(o, x, -7.9, 0, "#2f7d5c", "#d8d5cc")
    for x in (12.6, 16.6):
        _table(o, x, -11.2, H, "#2c3b36", "#3d4a45")
    for i in range(13):                              # guirnalda de luces
        o.ball(X0 + i, H + 2.3 - 0.35 * math.sin(math.pi * ((i % 4) / 4)), Z1, 0.07, "#ffe9a8")
    for x in (X0, X0 + 4, X0 + 8, X1):
        o.cyl(x, H, Z1, 0.035, 2.4, "#24443a", "metal")
    # escalera a la terraza
    o.stairs(22.3, 23.9, -3.6, -9.6, H, 16, "#4a4f4c")
    o.box(X1, 23.9, H - 0.2, H, -12.6, -9.6, "#5a4a3a", "slats", True)
    o.rail(X1, 23.9, H, -12.6, "#24443a", 1.05)
    k = o.side((23.9, -9.6), (23.9, -12.6)); k.rail(0, 3, H, 0, "#24443a", 1.05)
    # fondo de ladrillo y chapas con toldo
    o.box(23.9, 31, 0, 3.6, -16.4, -16, BRICK, "brick", True); o.box(27.6, 31, 0, 3.8, -15.98, -15.9, "#8b4b38", "corrugated")
    for x, y, r, c in ((24.8, 2.6, 0.4, "#b32d2d"), (26, 2.2, 0.35, "#e4e0d2"), (26.9, 2.9, 0.3, "#2f7d5c"), (25.4, 1.6, 0.3, "#274b7a")):
        o.prof([(x + r * math.cos(math.tau * j / 16), y + r * math.sin(math.tau * j / 16)) for j in range(16)], -16, -15.93, c)
    o.box(24, 30, 2.65, 2.73, -16, -13.4, "#6fc0ac", "corrugated", gx=8)
    for x in (26.7, 29.4):
        o.box(x - 1.1, x + 1.1, 0.75, 0.95, -12.6, -11.4, "#2f6f55"); o.box(x - 1.15, x + 1.15, 0.4, 0.75, -12.7, -11.3, wood, "slats", True)
    # edificio del mural
    A, B = 31.0, 45.0
    o.box(A, B, 0, 4.0, -17, -4.4, "#d9d7d0", "plaster", True)
    o.box(A - 0.2, B + 0.2, 4.0, 8.4, -17.2, -4.0, teal, "corrugated", True)
    o.box(A + 0.4, A + 0.9, 0, 4, -4.5, -4.2, "#1d5a4a"); o.box(A + 1.2, B - 2.6, 3.5, 4.0, -4.4, -2.9, "#23463a", "corrugated")
    for x, w in ((32.6, 2.2), (36.2, 1.1), (38.6, 2.0), (42, 1.6)):
        door = w < 1.2
        o.box(x, x + w, 0.05 if door else 1.1, 2.4, -4.4, -4.33, "#2a2f2d", "glass"); o.box(x - 0.1, x + w + 0.1, 2.4, 2.55, -4.4, -4.28, "#b8b3a6")
    # costado turquesa con dibujos claros
    sd = o.side((A - 0.2, -17.2), (A - 0.2, -4.0))
    for i, (x, y) in enumerate(((1.4, 6.6), (3.2, 5.4), (5, 7.2), (6.8, 5.9), (8.6, 7.3), (10.2, 5.6), (11.8, 6.8))):
        r = 0.3 + 0.12 * (i % 3)
        sd.prof([(x + r * math.cos(math.tau * j / 12), y + r * math.sin(math.tau * j / 12)) for j in range(12)], 0, 0.05, "#e6ece4" if i % 2 else "#d7c25c")
    _mural(o, A - 0.1, B + 0.1, 4.15, 8.3, -4.0)
    # patio: mesas, rueda, bar de afuera
    for x, z in ((6, -20), (10, -19), (14, -20.5), (18, -19), (7, -25), (12, -26), (17, -25), (22, -22)):
        _table(o, x, z, 0, "#2f7d5c", "#cfd8cf")
    for x, z, c in ((4.4, -19, "#b32d2d"), (4.6, -23.4, "#2b3f3a"), (9, -16.4, "#b32d2d")):
        o.cyl(x, 0, z, 0.3, 0.9, c, "metal"); o.hit(x - 0.28, x + 0.28, 0, 0.9, z - 0.28, z + 0.28)
    for x, y0, y1, c in ((24.4, 0, 1.9, "#2f5fa0"), (25.6, 0, 1.5, "#c0463e")):      # heladeras viejas
        o.box(x, x + 0.8, y0, y1, -2.4, -1.7, c, "plain", True)
    for j in range(16):                              # vuelta al mundo de adorno
        a0, a1 = math.tau * j / 16, math.tau * (j + 1) / 16
        rr = lambda r, t: (27.5 + r * math.cos(t), 5.6 + r * math.sin(t))
        o.prof([rr(1.35, a0), rr(1.35, a1), rr(1.25, a1), rr(1.25, a0)], -16.3, -16.2, "#e8d9a8")
        if j % 2 == 0:
            o.prof([rr(0.1, a0 - 0.3), rr(1.3, a0 - 0.02), rr(1.3, a0 + 0.02), rr(0.1, a0 + 0.3)], -16.28, -16.22, "#d8d4c8")
            o.ball(*rr(1.35, a0), -16.25, 0.13, "#d0552f")
    o.box(27.4, 27.6, 3.6, 5.6, -16.3, -16.2, "#d8d4c8")
    # alambrado sobre Guadalupe, con media sombra frente al edificio
    for a, b in ((7, 21.5), (24.6, 46)):
        o.hit(a, b, 0, 1.8, -0.35, -0.25)
        for i in range(int((b - a) / 2.4) + 1):
            o.box(a + i * 2.4 - 0.06, a + i * 2.4 + 0.06, 0, 1.95, -0.36, -0.24, "#b9b5aa", "concrete")
        for y in (0.15, 0.65, 1.15, 1.7):
            o.box(a, b, y - 0.012, y + 0.012, -0.31, -0.29, "#8f9498", "metal")
    o.box(31.4, 45.6, 0.1, 1.7, -0.29, -0.27, "#4d5451", "slats")
    n = o.side((46.4, -34), (1.2, -34)); n.box(0, 45.2, 0, 2.0, -0.15, 0, wood, "slats", True)
    n = o.side((46.4, 0), (46.4, -34)); n.box(0, 34, 0, 2.2, -0.2, 0, BRICK, "brick", True)
    n = o.side((1.2, -34), (1.6, -17)); n.rail(0, 17, 0, 0, "#6b7075", 1.1, 2.4)
    for x, z in ((12, -9), (20, -9), (30, -7), (40, -7), (14, -22), (22, -22), (6, -2.4), (32, -20), (42, -18), (3.4, -13), (-1.6, -13)):
        o.luz(x, 3.6, z, 11, "#ffd08a", 0.8, 0.6 if z > -10 else 0.0, 6)
    zona = o.poly([(-0.6, 0.6), (47, 0.6), (47, -34.6), (-0.6, -34.6)])
    path = {"k": "ladrillo", "tras_vereda": True, "p": o.poly([(-3, -11), (-3, -15), (9.6, -15), (24, -15.4), (24, -13.4), (9.6, -13.2), (9.6, -11.6)])}
    soil = [path, {"k": "gravel", "tras_vereda": True, "p": o.poly([(9.6, -13.2), (46, -13), (46, -1.2), (22, -1.2), (22, -4.6), (9.6, -4.6)])},
            {"k": "gravel", "tras_vereda": True, "p": o.poly([(4, -17.4), (25, -17.4), (25, -28), (4, -28)])},
            {"k": "green", "tras_vereda": True, "borde_w": 0.05, "borde": "#7d8a5a", "p": zona}]
    trees = [(*o.w(x, z), t) for x, z, t in ((3.2, -21.5, "tipa"), (2.8, -29.5, "tipa"), (7.6, -2.6, "bush"), (28, -30, "tall"), (36, -29, "tall"), (43, -28, "round"), (20, -31, "round"), (12, -31, "tall"))]
    car = [[o.w(12.6, -14.4), o.w(12.6, -14.4), 1, o.yaw + 90]]
    return {"aclarar": 0.62, "zona": zona, "suelo": soil, "piezas": o.out(), "arboles": trees, "faroles": [], "sin_arboles": [o.poly([(30, 0), (47, 0), (47, 6), (30, 6)]), o.poly([(-7, 4), (6, 4), (6, -17), (-7, -17)])],
            "pastos": [[*o.w(8, -1), *o.w(21, -1), 14, 0.7], [*o.w(25, -1), *o.w(45, -1), 18, 0.7]], "estacionados": car}


def _mural(o: Obra, x0, x1, y0, y1, z) -> None:
    """Mural de Maradona en figuras planas: busto a la izquierda, jugadores en el pasto y pelota arriba."""
    lay = [0]

    def draw(pts, col):
        lay[0] += 1
        d = z + 0.02 + lay[0] * 0.004
        o.prof(pts, d - 0.003, d, col)

    def disc(cx, cy, rx, ry, col, n=18):
        draw([(cx + rx * math.cos(math.tau * k / n), cy + ry * math.sin(math.tau * k / n)) for k in range(n)], col)
    draw([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "#3f4744")
    draw([(x0, y0), (x1, y0), (x1, y0 + 1.15), (x0, y0 + 1.15)], "#2f6b47")
    draw([(x0 + 4.4, y0 + 1.15), (x1, y0 + 1.15), (x1, y0 + 2.6), (x0 + 4.4, y0 + 2.3)], "#59615e")
    disc(x0 + 2.3, y0 + 3.55, 0.85, 0.52, "#dfe3df")
    for a in range(5):
        disc(x0 + 2.3 + 0.5 * math.cos(a * 1.257), y0 + 3.55 + 0.3 * math.sin(a * 1.257), 0.13, 0.1, "#6d7572", 6)
    c = x0 + 2.5
    draw([(c - 1.9, y0), (c - 1.6, y0 + 0.75), (c - 0.6, y0 + 1.15), (c + 0.7, y0 + 1.15), (c + 1.5, y0 + 0.8), (c + 1.9, y0)], "#1f3f8a")          # camiseta
    draw([(c - 0.55, y0 + 1.15), (c, y0 + 0.65), (c + 0.6, y0 + 1.15), (c + 0.4, y0 + 1.25), (c - 0.35, y0 + 1.25)], "#e7e9ea")
    draw([(c - 0.38, y0 + 1.0), (c + 0.42, y0 + 1.0), (c + 0.45, y0 + 1.7), (c - 0.4, y0 + 1.7)], "#a97a5c")                                       # cuello
    for dx, dy, r in ((0.1, 2.55, 0.62), (0.62, 2.35, 0.5), (0.85, 1.95, 0.45), (0.85, 1.6, 0.36), (-0.35, 2.6, 0.45), (0.45, 2.75, 0.42)):         # rulos
        disc(c + dx, y0 + dy, r, r * 0.86, "#15161a", 14)
    draw([(c - 0.72, y0 + 2.42), (c - 0.1, y0 + 2.55), (c + 0.42, y0 + 2.35), (c + 0.5, y0 + 1.85), (c + 0.28, y0 + 1.45), (c - 0.25, y0 + 1.3), (c - 0.62, y0 + 1.5),
          (c - 0.72, y0 + 1.82), (c - 0.9, y0 + 1.98), (c - 0.74, y0 + 2.12)], "#c4916e")                                                          # cara, mirando arriba a la izquierda
    draw([(c - 0.62, y0 + 2.26), (c - 0.3, y0 + 2.3), (c - 0.3, y0 + 2.22), (c - 0.6, y0 + 2.18)], "#1b1a1c")
    draw([(c + 0.02, y0 + 2.28), (c + 0.28, y0 + 2.2), (c + 0.26, y0 + 2.12), (c + 0.02, y0 + 2.19)], "#1b1a1c")
    draw([(c - 0.56, y0 + 1.68), (c - 0.15, y0 + 1.74), (c + 0.02, y0 + 1.66), (c - 0.2, y0 + 1.56), (c - 0.46, y0 + 1.58)], "#f0e8e2")
    for px, lean, shirt, k in ((5.6, 0.25, "#24479a", 1.0), (6.7, -0.5, "#e8e8e8", 0.8), (8.5, 0.15, "#24479a", 1.0), (10.9, 0.6, "#e8e8e8", 0.85), (12.0, -0.3, "#e8e8e8", 0.95), (13.3, 0.05, "#e8e8e8", 1.05)):
        bx, by = x0 + px, y0 + 0.5
        draw([(bx - 0.28, by), (bx - 0.14, by), (bx + 0.05, by + 0.7 * k), (bx - 0.18, by + 0.7 * k)], "#b98563")
        draw([(bx + 0.3 + lean * 0.4, by + 0.12), (bx + 0.44 + lean * 0.4, by + 0.16), (bx + 0.22, by + 0.75 * k), (bx, by + 0.7 * k)], "#b98563")
        draw([(bx - 0.22, by + 0.62 * k), (bx + 0.26, by + 0.62 * k), (bx + 0.24, by + 0.98 * k), (bx - 0.2, by + 0.98 * k)], "#1c2a55" if shirt == "#24479a" else "#d9d9d9")
        draw([(bx - 0.22, by + 0.95 * k), (bx + 0.24, by + 0.95 * k), (bx + 0.3 + lean * 0.4, by + 1.65 * k), (bx - 0.16 + lean * 0.4, by + 1.65 * k)], shirt)
        draw([(bx + 0.24 + lean * 0.4, by + 1.6 * k), (bx + 0.62 + lean * 0.4, by + 1.2 * k), (bx + 0.54 + lean * 0.4, by + 1.12 * k), (bx + 0.2 + lean * 0.3, by + 1.4 * k)], "#b98563")
        disc(bx + 0.08 + lean * 0.5, by + 1.84 * k, 0.15, 0.17, "#3a2a22", 10)
    disc(x0 + 9.6, y0 + 1.0, 0.16, 0.16, "#f0f0ec", 10)


TODAS = {"vas": vas, "vidon": vidon}
