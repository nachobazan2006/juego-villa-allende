"""Interior del Villa Allende Shopping: galería en L, patio de comidas, hall bajo, escaleras y estacionamiento bajo el edificio.

Posición de los comercios: data/corrections/polideportivo/vas_comercios.json (del usuario; "cartel": true enciende el nombre).
Marcos: o = frente a la colectora (x este, z hacia la calle), wf = frente a Mendoza (x hacia el sur), d = ochava de la escalinata.
La física del juego tiene un piso único en 0: el estacionamiento "subterráneo" es el nivel 0, debajo de la planta alta (F).
Estimado: divisiones, fondos, vidrieras y todo el estacionamiento.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

DATA = Path(__file__).resolve().parents[2] / "data" / "corrections" / "polideportivo" / "vas_comercios.json"
F, SOFFIT, TOPW = 3.4, 3.1, 9.0
WHITE, WALL, DARK, STEEL, GLASS = "#f4f3ef", "#efeeea", "#26282c", "#c6c9cb", "#7f8f9a"
FLOOR, FLOOR2, WOOD = "#e6dfd0", "#cbbfa8", "#a57f58"
TONES = ["#3d434a", "#b9a48c", "#8b2f3a", "#4a6a78", "#d6cdbd", "#6b5a78", "#2f4f46", "#c98f5a", "#50555c", "#a86f7a"]


def _polys(g):
    return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 0.05]


def _slabs(o, g, y0, y1, top, under=None, tex="concrete", scale=3.0):
    for p in _polys(g):
        o.slab([tuple(q) for q in p.exterior.coords[:-1]], y0, y1, top, under, tex, scale)


def _segs(p):
    """Tramos del contorno, con la cara mirando hacia adentro del polígono."""
    c = list(p.exterior.coords)[:-1]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1])) < 0:
        c = c[::-1]
    return [(a, b) for a, b in zip(c, c[1:] + c[:1]) if math.dist(a, b) > 0.05]


def _bar(k, x0, y0, x1, y1, z0, z1, t, col, tex="plain"):
    ln, x, y = math.hypot(x1 - x0, y1 - y0), (x0 + x1) / 2, (y0 + y1) / 2
    k.box(x - ln / 2, x + ln / 2, y - t / 2, y + t / 2, z0, z1, col, tex, gz=math.degrees(math.atan2(y1 - y0, x1 - x0)))


def arches(k, x, y, z, w, h, t, col="#f6c21c"):
    """Los arcos del cartel (pedido expreso del usuario)."""
    for s in (-1, 1):
        q = [(x + s * w / 4 + (w / 4) * u, y + h * (1 - abs(u) ** 2.6)) for u in (i / 7 for i in range(-7, 8))]
        for a, b in zip(q, q[1:]):
            _bar(k, *a, *b, z - 0.16, z + 0.16, t, col, "luz")


# ---------------------------------------------------------------- vidrieras

def _dummy(k, x, z, y, col, col2):
    for s in (-0.09, 0.09):
        k.cyl(x + s, y, z, 0.06, 0.8, col2)
    k.box(x - 0.2, x + 0.2, y + 0.78, y + 1.38, z - 0.12, z + 0.12, col)
    for s in (-0.26, 0.26):
        k.box(x + s - 0.05, x + s + 0.05, y + 0.8, y + 1.36, z - 0.06, z + 0.06, col)
    k.ball(x, y + 1.55, z, 0.12, "#e9e2d6")


def _goods(k, x0, x1, y, kind, i, dep):
    """Lo que se ve en la vidriera, según el rubro."""
    m, w, zb = (x0 + x1) / 2, x1 - x0, -dep
    pal = [TONES[(i + j * 3) % len(TONES)] for j in range(4)] + ["#e8dfd0", "#d9b13a"]

    def shelves(n=4, cell=0.45, hh=0.3):
        for r in range(n):
            yy = y + 0.35 + r * 0.55
            k.box(x0 + 0.2, x1 - 0.2, yy, yy + 0.04, zb + 0.06, zb + 0.42, WOOD, "slats")
            for c in range(int((w - 0.6) / cell)):
                if (c * 7 + r * 3 + i) % 6:
                    xx = x0 + 0.35 + c * cell
                    k.box(xx, xx + cell * 0.66, yy + 0.04, yy + 0.04 + hh * (0.65 + 0.35 * ((c + r) % 2)), zb + 0.1, zb + 0.36, pal[(c + r + i) % 6])
    if kind in ("ropa", "ropa infantil", "lencería", "deportes", "local"):
        for j in range(max(2, int(w / 1.7))):
            x = x0 + 0.8 + j * (w - 1.6) / max(1, int(w / 1.7) - 1)
            if abs(x - m) > 0.75 or kind != "local":
                _dummy(k, x, -0.75, y - (0.0 if kind != "ropa infantil" else 0.25), pal[j % 4], pal[(j + 2) % 6])
        k.box(x0 + 0.3, x1 - 0.3, y + 1.75, y + 1.8, zb + 0.28, zb + 0.32, STEEL, "metal")
        for c in range(int((w - 0.8) / 0.3)):
            k.box(x0 + 0.4 + c * 0.3, x0 + 0.52 + c * 0.3, y + 0.85, y + 1.75, zb + 0.1, zb + 0.5, pal[(c // 2 + i) % 6])
        if kind == "deportes":
            for c in range(5):
                k.ball(x0 + 1 + c * 0.5, y + 0.2, -0.4, 0.16, ("#f1f1ee", "#d9762e", "#d6e04a")[c % 3])
    elif kind in ("peluquería", "barbería"):
        for j in range(max(2, int(w / 2.2))):
            x = x0 + 1.1 + j * 2.0
            if x < x1 - 0.6:
                k.box(x - 0.4, x + 0.4, y + 1.0, y + 2.1, zb + 0.05, zb + 0.09, "#b9cad3"); k.box(x - 0.45, x + 0.45, y + 0.8, y + 0.86, zb + 0.05, zb + 0.4, WHITE)
                k.box(x - 0.28, x + 0.28, y + 0.45, y + 0.58, -0.95, -0.45, DARK); k.box(x - 0.28, x + 0.28, y + 0.58, y + 1.2, -0.5, -0.4, DARK); k.cyl(x, y, -0.7, 0.06, 0.45, STEEL, "metal")
    elif kind in ("óptica", "joyería", "carteras", "marroquinería", "zapatería", "perfumería"):
        shelves(4, 0.5, 0.2 if kind in ("óptica", "joyería") else 0.34)
        for x in (x0 + w * 0.25, x1 - w * 0.25):
            k.box(x - 0.45, x + 0.45, y, y + 0.7, -0.95, -0.4, WHITE)
            for c in range(3):
                k.box(x - 0.35 + c * 0.27, x - 0.17 + c * 0.27, y + 0.7, y + (0.8 if kind == "joyería" else 0.95), -0.8, -0.55, pal[c + 1])
    else:                                            # librería, decoración, juguetes, dietética, etc.
        shelves(4, 0.3 if kind == "librería" else 0.45, 0.36)


def front(k, a, b, c, i, dep=1.6, hh=2.9, y=F, top=3.9):
    """Vidriera entre a y b sobre el marco k (z+ = hacia quien mira). c = comercio."""
    t = TONES[i % len(TONES)]
    a, b = a + 0.12, b - 0.12
    k.box(a, b, y, y + hh, -dep - 0.1, -dep, ("#e6ded0", "#d5dadb", "#e3d6d2", "#d8dccf")[i % 4]); k.box(a, b, y, y + 0.14, -dep, 0, "#8d8478", "concrete")
    for x in (a, b):
        k.box(x - 0.06, x + 0.06, y, y + hh, -dep, 0.03, WALL)
    k.box(a, b, y + hh - 0.05, y + hh, -dep, 0, "#fffaf0")
    for x in (a + (b - a) * 0.25, a + (b - a) * 0.75):
        k.box(x - 0.5, x + 0.5, y + hh - 0.1, y + hh - 0.05, -dep * 0.6, -dep * 0.6 + 0.16, "#ffffff")
    _goods(k, a, b, y + 0.14, c.get("rubro", "local"), i, dep)
    m = (a + b) / 2
    for x in (a + 0.05, m - 0.6, m + 0.6, b - 0.05):  # carpintería y puerta cerrada en el medio
        k.box(x - 0.035, x + 0.035, y, y + hh, -0.06, 0.02, DARK, "metal")
    k.box(m - 0.6, m + 0.6, y + 2.2, y + 2.26, -0.06, 0.02, DARK, "metal"); k.box(m - 0.6, m + 0.6, y + 0.14, y + 0.3, -0.05, 0.0, STEEL, "metal"); k.box(m - 0.5, m - 0.46, y + 0.8, y + 1.5, 0, 0.06, STEEL, "metal")
    k.box(a, b, y + hh, y + top, -0.3, 0.08, t); k.box(a, b, y + hh, y + hh + 0.05, 0.08, 0.12, STEEL, "metal")
    if c.get("cartel"):
        n = c["nombre"].split(" (")[0]
        k.text(m, y + (hh + top) / 2, 0.11, n, min(b - a - 0.5, 0.36 * len(n) + 0.5), "#ffffff" if i % 10 not in (1, 4, 7) else "#26282c")
    k.hit(a, b, y, y + top, -0.3, 0.0)


def shops(o, seg, items, y=F, h=TOPW, hh=2.9, top=3.9, dep=1.6, wide=8.5, cuts=()):
    """Pared blanca del tramo con las vidrieras que le tocan. items = [(u, comercio, i)]; cuts = huecos libres [(u0, u1)]."""
    k = o.side(*seg)
    ln = math.dist(*seg)
    items = sorted(items, key=lambda q: q[0])
    used = [(a, b, None, 0) for a, b in cuts]
    for j, (u, c, i) in enumerate(items):
        lo = (items[j - 1][0] + u) / 2 if j else 0.3
        hi = (u + items[j + 1][0]) / 2 if j + 1 < len(items) else ln - 0.3
        for a, b in cuts:
            if b <= u:
                lo = max(lo, b)
            elif a >= u:
                hi = min(hi, a)
        a, b = max(lo, u - wide / 2), min(hi, u + wide / 2)
        if b - a > 1.8:
            used.append((a, b, c, i))
    x = 0.0
    for a, b, c, i in sorted(used, key=lambda q: q[0]):
        if a > x + 0.02:
            k.box(x, a, y, h, -0.3, 0, WALL, "plain", True)
        if c:
            k.box(a, b, y + top, h, -0.3, 0, WALL, "plain", True); front(k, a, b, c, i, dep, hh, y, top)
        x = max(x, b)
    if x < ln - 0.02:
        k.box(x, ln, y, h, -0.3, 0, WALL, "plain", True)
    k.box(0, ln, h - 0.35, h - 0.2, 0, 0.08, "#ffffff")
    return k


def skylight(k, x0, x1, z0, z1, e, top, step=3.0):
    """Lucernario a dos aguas: paños claros con juntas abiertas (entra sol) y cerchas blancas. Cumbrera a lo largo de x."""
    zm, half, rise = (z0 + z1) / 2, (z1 - z0) / 2, top - e
    ang, hyp = math.degrees(math.atan2(rise, half)), math.hypot(half, rise)
    n = max(1, round((x1 - x0) / step))
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 0.84) / n
        for s in (-1, 1):
            for t0, t1, col in ((0.0, 0.45, "#e4e8e6"), (0.5, 0.97, "#fbfdf4")):
                q = lambda t: (e + rise * t, zm + s * half * (1 - t))
                k.face([(a, *q(t0)), (b, *q(t0)), (b, *q(t1)), (a, *q(t1))], col)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        if i % 2 == 0:
            k.box(x - 0.06, x + 0.06, e - 0.12, e, z0, z1, "#f6f6f4")
            for s in (-1, 1):
                zc = zm + s * half / 2
                k.box(x - 0.06, x + 0.06, e + rise / 2 - 0.18, e + rise / 2 - 0.05, zc - hyp / 2, zc + hyp / 2, "#f6f6f4", gx=s * ang)
    k.box(x0, x1, top - 0.14, top - 0.04, zm - 0.06, zm + 0.06, "#f6f6f4")
    for x, s in ((x0, 1), (x1, -1)):                  # tímpanos
        k.face([(x, e, z0), (x, e, z1), (x, top, zm)], "#eef2ec")


def pot(k, x, z, y, r=0.32):
    k.cyl(x, y, z, r, 0.55, "#e9e6df"); k.hit(x - r, x + r, y, y + 0.9, z - r, z + r)
    for j in range(5):
        k.ball(x + 0.2 * math.cos(j * 1.3), y + 0.75 + 0.17 * j, z + 0.2 * math.sin(j * 1.3), 0.25 - 0.02 * j, "#4f7a3c" if j % 2 else "#6b9450", "leaves")


# ---------------------------------------------------------------- edificio

def interior(o, wf, d) -> list:
    """Dibuja todo y devuelve los asientos del patio de comidas."""
    data = json.loads(DATA.read_text(encoding="utf-8"))
    ox, oz = data["origen_juego"]

    def loc(x, y):                                    # del plano del usuario al marco o
        dx, dz = ox + x - o.o[0], oz - y - o.o[1]
        return dx * o.r[0] + dz * o.r[1], dx * o.f[0] + dz * o.f[1]

    def fr(k, x, z):                                  # de otro marco al marco o
        a, b = k.tag
        n = math.dist(a, b)
        ux, uz = (b[0] - a[0]) / n, (b[1] - a[1]) / n
        return a[0] + ux * x - uz * z, a[1] + uz * x + ux * z
    quad = lambda k, x0, x1, z0, z1: Polygon([fr(k, x0, z0), fr(k, x1, z0), fr(k, x1, z1), fr(k, x0, z1)])
    com = [c for c in data["comercios"] if c["x"] is not None]
    name = lambda s: next(c for c in com if c["nombre"].startswith(s))
    zone_on = {z["nombre"]: z.get("cartel") for z in data["zonas"]}

    # ------------------------------------------------ planta alta: contorno libre
    zc0, zc1 = -19.0, -9.0                            # galería este
    west = quad(wf, 0.4, 46, -16, -6).intersection(box(-60, -80, 60, zc1)).difference(box(-4.5, -19, 60, 60)).difference(box(-60, zc0, 60, 60).difference(box(-60, zc0, 60, zc1)))
    entry = quad(d, 4.5, 16.5, -10.5, 0)
    gal = unary_union([west, box(-9, zc0, 143, zc1).difference(Polygon([fr(wf, -5, -6), fr(wf, 60, -6), fr(wf, 60, 40), fr(wf, -5, 40)])), entry]).buffer(0.02, join_style="mitre").buffer(-0.02, join_style="mitre")
    PX0, PX1, PZ0, PZ1 = 63.4, 105.0, -47.5, -31.0    # patio de comidas
    way = box(63.4, PZ1 - 0.01, 73, zc0 + 0.01)
    court = box(PX0, PZ0, PX1, PZ1)
    games_way, games = box(63.4, -51, 69, PZ0 + 0.01), box(63.4, -57.2, 76.5, -50.99)
    lobby = box(PX1 - 0.01, PZ0, 124, PZ1)
    hole = box(63.0, -41, 66.4, -33.0)                # hueco de la escalera
    level = unary_union([gal, way, court, games_way, games, lobby]).simplify(0.02)
    _slabs(o, level.difference(hole), F, F + 0.03, FLOOR, tex="plain", scale=4.0)
    for x0, x1, z0, z1, n in ((0, 143, zc0, zc1, 4), (69, 105, PZ0, PZ1, 7), (105, 124, PZ0, PZ1, 7)):        # juntas del piso
        for j in range(1, n + 1):
            z = z0 + (z1 - z0) * j / (n + 1)
            o.box(x0, x1, F + 0.03, F + 0.034, z - 0.02, z + 0.02, "#bfb7a6")
        for j in range(int((x1 - x0) / 2)) if x0 else ():
            o.box(x0 + j * 2 - 0.02, x0 + j * 2 + 0.02, F + 0.03, F + 0.034, z0, z1, "#bfb7a6")
    # guardas del piso
    for i in range(24):
        x = 2 + i * 6
        o.box(x - 0.12, x + 0.12, F + 0.03, F + 0.04, zc0 + 0.3, zc1 - 0.3, FLOOR2)
    for i in range(6):
        wf.box(2 + i * 6 - 0.12, 2 + i * 6 + 0.12, F + 0.03, F + 0.04, -15.7, -6.3, FLOOR2)
    # choque del piso: losas finas donde abajo se circula, macizo donde no
    slab = lambda x0, x1, z0, z1: o.hit(x0, x1, SOFFIT, F, z0, z1)
    slab(0, 62.6, -40.3, 0); wf.hit(-22, 37.8, SOFFIT, F, -17, 0); d.hit(0, 21, SOFFIT, F, -18, 0); slab(-24, 9, -50, -20)
    slab(62.5, 63.0, -44, 0); slab(63.0, 156.8, -33, 0); slab(66.4, 105, -57.5, -33); slab(63, 66.4, -57.5, -41); slab(105, 155, -59, -33)

    # ------------------------------------------------ vidrieras de la galería
    segs = _segs(_polys(level)[0])
    todo = {}
    for i, c in enumerate(com):
        if c["zona"] != "galería":
            continue
        p = Point(loc(c["x"], c["y"]))
        if c["nombre"].startswith("Romea"):
            pass
        ok = [s for s in segs if math.dist(*s) > 3 and not court.buffer(0.3).contains(LineString(s)) and not entry.buffer(0.3).contains(LineString(s))]
        s = min(ok, key=lambda q: LineString(q).distance(p))
        todo.setdefault(s, []).append((min(max(LineString(s).project(p), 1.8), math.dist(*s) - 1.8), c, i))
    door = LineString([fr(d, 0, 0), fr(d, 21, 0)]).buffer(0.2)
    vent = LineString([(63.4, -57.2), (63.4, -41.2)]).buffer(0.2)
    for s in segs:
        ls = LineString(s)
        if door.contains(ls):
            continue                                  # frente vidriado de la entrada
        if ls.distance(Point(63.4, -49)) < 0.05 and abs(s[0][0] - s[1][0]) < 0.1:      # escalera y ventanal
            k = o.side(*s); ln = math.dist(*s)
            z_of = lambda u: s[0][1] + (s[1][1] - s[0][1]) * u / ln
            lo, hi = sorted(((-41.2 - s[0][1]) / (s[1][1] - s[0][1]) * ln, ln if s[1][1] < s[0][1] else 0.0))
            k.box(0, lo if lo > 0.1 else 0, F, TOPW, -0.3, 0, WALL, "plain", True)
            if hi < ln - 0.1:
                k.box(hi, ln, F, TOPW, -0.3, 0, WALL, "plain", True)
            k.hit(lo, hi, F, TOPW, -0.35, -0.2)
            k.box(lo, hi, F, F + 0.45, -0.3, 0, WALL, "plain"); k.box(lo, hi, 8.2, TOPW, -0.3, 0, WALL, "plain"); k.box(lo, hi, F + 0.45, F + 0.52, -0.3, 0.12, WHITE)
            continue
        if abs(s[0][1] - PZ0) < 0.1 and abs(s[1][1] - PZ0) < 0.1 and max(s[0][0], s[1][0]) > 100:     # los mostradores hacen de pared
            shops(o, s, [], cuts=[tuple(sorted((abs(69 - s[0][0]), abs(PX1 - s[0][0]))))])
            continue
        shops(o, s, todo.get(s, []))
    # ------------------------------------------------ islas en el medio del paso
    axis = LineString([fr(wf, 0, -11), fr(wf, 40, -11)])
    c = name("PastéLurie")
    q = axis.project(Point(loc(c["x"], c["y"])))
    wi = Obra_at(wf, q, -11)
    for x0, x1, z0, z1 in ((-2.2, 2.2, -1.5, -1.1), (-2.2, 2.2, 1.1, 1.5), (-2.2, -1.8, -1.1, 1.1)):
        wi.box(x0, x1, F, F + 1.05, z0, z1, WOOD, "slats", True); wi.box(x0 - 0.06, x1 + 0.06, F + 1.05, F + 1.12, z0 - 0.06, z1 + 0.06, WHITE)
    wi.hit(1.8, 2.2, F, F + 1.0, -1.1, 1.1); wi.box(1.8, 2.2, F, F + 1.05, -1.1, 1.1, "#d8c9b0")
    wi.box(-0.9, -0.2, F + 1.12, F + 1.6, 1.12, 1.45, "#b9bfc4", "metal"); wi.box(0.4, 1.6, F + 1.12, F + 1.5, 1.12, 1.45, "#dfe8ea", "glass")
    for j in range(4):
        wi.ball(0.55 + j * 0.3, F + 1.2, 1.28, 0.09, ("#c98f5a", "#8a4b2f", "#efd9b0")[j % 3])
    for x in (-2.1, 2.1):
        wi.box(x - 0.05, x + 0.05, F, F + 2.9, -0.05, 0.05, DARK, "metal")
    wi.box(-2.4, 2.4, F + 2.6, F + 3.0, -0.12, 0.12, "#3f5a4a")
    _name(wi, 0, F + 2.8, 0.14, c)
    for s in (-1, 1):
        for zz in (-0.8, 0.8):
            _round(wi, s * 4.0, zz * 1.0, F)
        pot(wi, s * 2.9, 0, F)
    c = name("El Balcón")
    x, _ = loc(c["x"], c["y"])
    zm = (zc0 + zc1) / 2
    bal = o.side((x - 4, zm), (x + 4, zm))
    for s in (-1, 1):                                 # se entra por las puntas; vidrieras de perfumes a los lados
        ring = [(0.9, s * 1.45), (0.35, s * 1.1)]
        bal.box(0.9, 7.1, F, F + 0.7, s * 1.45 - 0.12, s * 1.45 + 0.12, "#e8e1d4", "plain"); bal.box(0.9, 7.1, F + 2.4, F + 3.0, s * 1.5 - 0.14, s * 1.5 + 0.14, "#2b2a30")
        bal.hit(0.7, 7.3, F, F + 3, s * 1.45 - 0.2, s * 1.45 + 0.2)
        for xx, zz in ((0.62, 1.32), (7.38, 1.32), (0.4, 1.08), (7.6, 1.08)):
            bal.cyl(xx, F, s * zz, 0.2, 3.0, "#2b2a30")
        for j in range(7):
            bal.box(0.9 + j * 1.033 - 0.03, 0.9 + j * 1.033 + 0.03, F + 0.7, F + 2.4, s * 1.45 - 0.05, s * 1.45 + 0.05, STEEL, "metal")
        for r in range(3):
            bal.box(0.95, 7.05, F + 0.72 + r * 0.55, F + 0.75 + r * 0.55, s * 1.45 - s * 0.35 - 0.16, s * 1.45 - s * 0.35 + 0.3, "#e6eef0")
            for j in range(14):
                hgt = 0.14 + 0.1 * ((j * 5 + r) % 3)
                bal.box(1.1 + j * 0.42, 1.24 + j * 0.42, F + 0.75 + r * 0.55, F + 0.75 + r * 0.55 + hgt, s * 1.2 - 0.05, s * 1.2 + 0.05, ("#d9a6b4", "#e7c867", "#9cc0d6", "#b78fc4", "#f0ece2")[(j + r) % 5])
        _name(bal, 4, F + 2.7, s * 1.66, c, s < 0)
    bal.box(0.5, 7.5, F + 3.0, F + 3.12, -1.65, 1.65, "#2b2a30"); bal.box(1.2, 6.8, F + 2.94, F + 3.0, -0.3, 0.3, "#fff6df")
    c = name("Sweet Sweet Way")
    sw = o.side((66.2, -23.6), (69.4, -23.6))         # corrida unos metros: en el juego la calle interna es más ancha
    sw.box(0, 3.2, F, F + 1.0, -1.4, 1.4, "#ef9fc0", "plain", True); sw.box(-0.1, 3.3, F + 1.0, F + 1.08, -1.5, 1.5, WHITE)
    for x_ in (0.1, 3.1):
        for z_ in (-1.3, 1.3):
            sw.box(x_ - 0.06, x_ + 0.06, F + 1, F + 2.5, z_ - 0.06, z_ + 0.06, WHITE)
    for j in range(8):
        sw.box(-0.4 + j * 0.5, 0.1 + j * 0.5, F + 2.5, F + 2.95, -1.8, 1.8, "#f7c4d8" if j % 2 else "#e86d9f")
    for j in range(6):
        for s in (-1, 1):
            sw.cyl(0.35 + j * 0.5, F + 1.08, s * 1.1, 0.17, 0.42, ("#e8463c", "#f3c43a", "#58b05c", "#4a8fd0", "#f08a3c", "#a860c0")[j])
    for s in (-1, 1):
        _name(sw, 1.6, F + 2.72, s * 1.84, c, s < 0)

    # ------------------------------------------------ patio de comidas
    k = o.side((69, PZ0), (PX1, PZ0))                 # mostradores a la izquierda de quien entra (norte)
    food = sorted((c for c in com if c["zona"] == "patio de comidas"), key=lambda c: c["x"])
    us = [loc(c["x"], c["y"])[0] - 69 for c in food]
    edges = [0.0] + [(a + b) / 2 for a, b in zip(us, us[1:])] + [36.0]
    edges[-2] = min(edges[-2], 22.0)
    menu = [("#2f7a4a", "#d9482f"), ("#b5342c", "#f2e3c4"), ("#2c3136", "#e0a33a"), ("#7fb241", "#f6f4e6"), ("#e08a2e", "#fff4d8"), ("#a5281f", "#f6c21c")]
    for i, (c, a, b) in enumerate(zip(food, edges, edges[1:])):
        t, t2 = menu[i % len(menu)]
        dep = 3.2 if b < 9.5 else 8.5
        k.box(a, b, F, 6.6, -dep, -dep + 0.1, "#dcd8cf", "plaster")
        for x_ in (a, b):
            k.box(x_ - 0.15, x_ + 0.15, F, 6.6, -dep, 0.02, WHITE, "plaster", True)
        k.box(a, b, 5.9, 6.75, -0.3, 0.12, t); k.box(a, b, 5.82, 5.9, -0.3, 0.16, t2); k.box(a, b, 6.75, 9.0, -0.3, 0, WALL, "plain")
        _name(k, (a + b) / 2, 6.33, 0.15, c, w=b - a - 0.6)
        k.box(a + 0.15, b - 0.15, F, F + 1.0, -0.75, -0.1, ("#e9e4da", "#b98a5a", "#50555b")[i % 3], ("plain", "slats", "plain")[i % 3]); k.box(a + 0.1, b - 0.1, F + 1.0, F + 1.07, -0.8, -0.02, DARK)
        k.hit(a, b, F, F + 2.6, -0.8, -0.1)
        n = max(2, int((b - a) / 1.3))
        for j in range(n):                            # tableros de menú encendidos, sin fotos ni marcas
            x0 = a + 0.25 + (b - a - 0.5) * j / n
            x1 = x0 + (b - a - 0.5) / n - 0.08
            k.box(x0, x1, F + 1.75, F + 2.4, -1.3, -1.24, "#1f2226")
            for r in range(4):
                k.box(x0 + 0.08, x0 + 0.08 + (x1 - x0 - 0.16) * (0.9 - 0.18 * ((j + r) % 3)), F + 2.24 - r * 0.13, F + 2.29 - r * 0.13, -1.24, -1.23, ("#f4e9c8", t2, "#ffffff")[(r + j) % 3])
        for j in range(int((b - a) / 1.8)):
            x0 = a + 0.6 + j * 1.8
            k.box(x0, x0 + 0.35, F + 1.07, F + 1.42, -0.5, -0.44, DARK); k.box(x0 + 0.6, x0 + 1.1, F + 1.07, F + 1.1, -0.45, -0.15, "#c9a07a")
            k.cyl(x0 + 0.72, F + 1.1, -0.3, 0.05, 0.16, t); k.box(x0 + 0.86, x0 + 1.03, F + 1.1, F + 1.19, -0.38, -0.22, "#d99a45")
        k.box(a + 0.3, b - 0.3, F, F + 0.95, -dep + 0.1, -dep + 0.8, "#b9bfc4", "metal"); k.box(a + 0.6, a + 1.7, F + 0.95, F + 1.9, -dep + 0.1, -dep + 0.7, "#8f969c", "metal")
        k.box(a + 0.3, b - 0.3, 5.75, 5.82, -dep + 0.2, -0.4, "#fff8e6", "luz")
    o.box(PX1 - 0.3, PX1, 6.9, TOPW, PZ0, PZ1, WALL, "plain")
    sk = o.side((PX0, PZ1), (PX1, PZ1))
    # techo del patio y de las galerías
    x0, x1, z0, z1, e, top, a, b = PX0 - 0.2, PX1 + 0.2, PZ0 - 0.2, PZ1 + 0.2, TOPW, 12.3, 71.5, 96.8
    _hipped(o, x0, x1, z0, z1, e, top, a, b)
    skylight(o, 4, 143, zc0, zc1, TOPW, 11.0)
    skylight(wf, 0.4, 31.5, -16, -6, TOPW, 11.0)
    covered = level.difference(unary_union([box(4, zc0, 143, zc1), quad(wf, 0.4, 31.5, -16, -6), court, lobby]))
    _slabs(o, covered.difference(unary_union([games, games_way])), 8.4, 8.5, "#b9b6ae", "#f3f1ea", "plain")
    _slabs(o, unary_union([games, games_way]), 6.9, 7.0, "#b9b6ae", "#34304a", "plain")
    for p in _polys(covered):                         # artefactos de luz donde no hay lucernario
        c_ = p.representative_point()
        o.box(c_.x - 1.4, c_.x + 1.4, 8.3, 8.4, c_.y - 0.6, c_.y + 0.6, "#ffffff", "luz")
    # mesas: grupos de cuatro, con canteros y bancos corridos
    seats = []
    pal = ["#d9d2c4", "#7d9a8c", "#c96f4a", "#3e4a55"]
    for ix in range(7):
        for iz in range(4):
            x, z = 72.2 + ix * 4.6, -45.0 + iz * 3.4
            if (ix in (2, 4) and iz in (1, 2)) or x > 102:
                continue
            col = pal[(ix + iz) % 4]
            o.box(x - 0.65, x + 0.65, F + 0.72, F + 0.77, z - 0.42, z + 0.42, "#c79f6e" if (ix + iz) % 2 else "#f1efe9"); o.cyl(x, F, z, 0.05, 0.72, DARK, "metal"); o.cyl(x, F, z, 0.28, 0.04, DARK, "metal")
            for sx in (-0.34, 0.34):
                for s in (-1, 1):
                    o.box(x + sx - 0.2, x + sx + 0.2, F + 0.43, F + 0.47, z + s * 0.78 - 0.2, z + s * 0.78 + 0.2, col); o.box(x + sx - 0.2, x + sx + 0.2, F + 0.47, F + 0.88, z + s * 0.99 - 0.02, z + s * 0.99 + 0.02, col)
                    for lx in (-0.16, 0.16):
                        o.box(x + sx + lx - 0.015, x + sx + lx + 0.015, F, F + 0.43, z + s * 0.78 - 0.17, z + s * 0.78 + 0.17, DARK, "metal")
            o.hit(x - 0.66, x + 0.66, F, F + 0.8, z - 0.9, z + 0.9)
            if (ix * 3 + iz) % 2 == 0:                # bandejas y vasos en las mesas ocupadas
                for s in (-1, 1):
                    o.box(x - 0.5, x - 0.12, F + 0.77, F + 0.79, z + s * 0.24 - 0.13, z + s * 0.24 + 0.13, "#8a4b3a"); o.cyl(x - 0.2, F + 0.79, z + s * 0.24, 0.035, 0.13, "#d8352c"); o.box(x - 0.45, x - 0.3, F + 0.79, F + 0.86, z + s * 0.24 - 0.07, z + s * 0.24 + 0.07, "#dba65a")
                    f = o.w(x - 0.34, z + s * 0.52)
                    g = o.w(x - 0.34, z + s * 1.25)
                    seats.append([*f, round(-s * o.f[0], 3), round(-s * o.f[1], 3), F, 0.47, *g])
    for x in (81.4, 90.6):                            # canteros con asiento corrido
        o.box(x - 0.55, x + 0.55, F, F + 0.75, -41.8, -38.0, WOOD, "slats", True); o.box(x - 0.45, x + 0.45, F + 0.75, F + 0.8, -41.7, -38.1, "#5a4a35", "dirt")
        for j in range(6):
            o.ball(x + 0.15 * (-1) ** j, F + 1.05, -41.4 + j * 0.62, 0.42, "#4f7a3c" if j % 2 else "#6f9a4c", "leaves")
    for x in (76, 86, 96):
        o.box(x - 0.35, x + 0.35, F, F + 1.15, PZ1 - 0.8, PZ1 - 0.25, "#6f7a72", "plain", True); o.box(x - 0.25, x + 0.25, F + 0.85, F + 1.05, PZ1 - 0.83, PZ1 - 0.79, DARK)
    for x in (74.5, 81, 91, 101):
        pot(o, x, PZ1 - 0.6, F)
    # baranda del hueco de la escalera (se llega por el sur)
    r = o.side((66.45, -41.05), (66.45, -33.0)); r.rail(0, 8.05, F, 0, STEEL)
    r = o.side((63.4, -41.05), (66.45, -41.05)); r.rail(0, 3.05, F, 0, STEEL)
    for u in (0.0, 4.0):
        o.box(66.43, 66.47, F + 0.12, F + 0.9, -41 + u, -37.2 + u, "#c3d2d8", "glass")
    # juegos
    for j in range(5):
        x = 64.6 + j * 2.5
        t = ("#d83a6a", "#3f7fe0", "#f0b32e", "#4fbf6a", "#8a4fd0")[j]
        o.box(x - 0.45, x + 0.45, F, F + 1.0, -56.9, -56.0, t, "plain", True); o.box(x - 0.45, x + 0.45, F + 1.0, F + 1.9, -56.9, -56.45, DARK); o.box(x - 0.36, x + 0.36, F + 1.1, F + 1.7, -56.45, -56.42, "#9fe0ff"); o.box(x - 0.45, x + 0.45, F + 1.9, F + 2.15, -56.9, -56.2, t)
        o.hit(x - 0.45, x + 0.45, F, F + 2, -56.9, -56.4)
    for x in (71.6, 74.6):                            # mesa de tejo y básquet
        o.box(x - 0.6, x + 0.6, F + 0.65, F + 0.85, -53.9, -51.9, "#e9f2f6" if x < 73 else "#e06a2e", "plain", True); o.box(x - 0.4, x + 0.4, F, F + 0.65, -53.6, -52.2, "#3a4fa0")
    for j in range(9):
        o.box(63.6 + j * 1.4, 64.3 + j * 1.4, 6.82, 6.88, -53.5, -53.2, ("#ff7fc0", "#7fd0ff", "#ffe27f")[j % 3])
    # Showcase: sólo el frente, al fondo del patio
    s = o.side((124, PZ0), (124, PZ1))
    s.box(0, 16.5, F + 2.75, 6.95, 0, 0.35, "#1f2b57")
    o.slab([(PX1, PZ1), (124, PZ1), (124, PZ0), (PX1, PZ0)], 6.95, 7.05, "#b9b6ae", "#d9cfb8", "plain"); o.box(109, 121, 6.86, 6.94, -44, -34.5, "#fffdf0")
    s.box(1.0, 15.5, F, F + 2.75, 0, 0.05, "#15171b"); s.box(0, 16.5, F + 2.68, F + 2.75, 0, 0.4, "#c1272d")
    for j in range(5):
        x = 1.6 + j * 2.9
        s.box(x, x + 1.7, F + 0.5, F + 2.5, 0.05, 0.1, ("#5b3a6a", "#8a5a2a", "#2a5a6a", "#7a2a2a", "#3a5a3a")[j]); s.box(x - 0.08, x + 1.78, F + 2.5, F + 2.6, 0.05, 0.14, "#f7e6b0")
    if zone_on.get("Showcase cines"):
        s.calco(8.25, F + 3.13, 0.38, "showcase_chico", 3.6, luz=0.7)
    o.box(119, 119.9, F, F + 1.1, -45, -36, "#3a3f4a", "plain", True); o.box(118.9, 120, F + 1.1, F + 1.17, -45.1, -35.9, STEEL, "metal")
    for z in (-34, -46.2):
        for x in (109, 112, 115):
            o.cyl(x, F, z, 0.05, 0.95, STEEL, "metal"); o.ball(x, F + 0.98, z, 0.07, STEEL, "metal")
        o.box(109, 115, F + 0.8, F + 0.85, z - 0.02, z + 0.02, "#8c1f2c")
    # bancos y macetas de la galería
    for i, x in enumerate(range(24, 142, 12)):
        o.box(x - 1, x + 1, F + 0.38, F + 0.46, zm - 0.28, zm + 0.28, WOOD, "slats"); o.box(x - 0.8, x + 0.8, F, F + 0.38, zm - 0.15, zm + 0.15, "#d8d4ca"); o.hit(x - 1, x + 1, F, F + 0.46, zm - 0.28, zm + 0.28)
        for s_ in (-1.7, 1.7):
            pot(o, x + s_, zm, F)
    for x in (4, 9.5, 27, 33):
        pot(wf, x, -11, F)

    # ------------------------------------------------ techos opacos, alrededor de los lucernarios
    sky = unary_union([box(4, zc0, 143, zc1), quad(wf, 0.4, 31.5, -16, -6), box(PX0 - 0.2, PZ0 - 0.2, PX1 + 0.2, PZ1 + 0.2)])
    roof = unary_union([box(0, -30.4, 156.8, -0.2), box(0, -40.3, 63, -0.2), box(63, -57.5, 105, -0.2), box(105, -59, 155, -0.2), Polygon([(0, 0), (-18, -10.9), (-35.3, -44.5), (-33.8, -49.1), (0, -50), (9, -41), (0, -40.3)])]).difference(sky)
    # en fajas, para no pasarle agujeros a la triangulación
    cuts = [-60, -48, -40.3, -31, -19, -9, 1]
    for a, b in zip(cuts, cuts[1:]):
        _slabs(o, roof.intersection(box(-60, a, 200, b)), 9.0, 9.1, "#b9b6ae", "#e9e7e1", "roof_flat")

    _ground(o, wf, d, fr, loc, com, quad)
    return seats


def Obra_at(k, x, z):
    """Marco paralelo a k, con el origen corrido."""
    n = type(k)(k.w(x, z), k.r, k.bag)
    return n


def _name(k, x, y, z, c, back=False, w=None):
    if c.get("cartel"):
        n = c["nombre"].split(" (")[0]
        k.text(x, y, z, n, min(w or 9, 0.3 * len(n) + 0.3), "#ffffff", back)


def _round(k, x, z, y):
    k.cyl(x, y + 0.7, z, 0.36, 0.04, WHITE); k.cyl(x, y, z, 0.04, 0.7, DARK, "metal"); k.hit(x - 0.3, x + 0.3, y, y + 0.74, z - 0.3, z + 0.3)
    for s in (-0.62, 0.62):
        k.box(x + s - 0.18, x + s + 0.18, y + 0.42, y + 0.47, z - 0.18, z + 0.18, "#7d9a8c"); k.box(x + s * 1.28 - 0.02, x + s * 1.28 + 0.02, y + 0.47, y + 0.85, z - 0.18, z + 0.18, "#7d9a8c")
        k.box(x + s - 0.02, x + s + 0.02, y, y + 0.42, z - 0.15, z + 0.15, DARK, "metal")


def _hipped(o, x0, x1, z0, z1, e, top, a, b):
    """Techo claro del patio de comidas, a cuatro aguas, con juntas abiertas para que entre luz."""
    zm, n = (z0 + z1) / 2, 14
    for i in range(n):
        u, v = i / n, (i + 0.8) / n
        for zz in (z0, z1):
            for t0, t1, col in ((0.0, 0.44, "#e4e8e6"), (0.48, 0.96, "#fbfdf4")):
                q = lambda k, t: ((x0 + (x1 - x0) * k) * (1 - t) + (a + (b - a) * k) * t, e + (top - e) * t, zz * (1 - t) + zm * t)
                o.face([q(u, t0), q(v, t0), q(v, t1), q(u, t1)], col)
    for xe, xr in ((x0, a), (x1, b)):
        for i in range(6):
            u, v = i / 6, (i + 0.8) / 6
            q = lambda k, t: (xe * (1 - t) + xr * t, e + (top - e) * t, (z0 + (z1 - z0) * k) * (1 - t) + zm * t)
            o.face([q(u, 0), q(v, 0), q(v, 0.97), q(u, 0.97)], "#eef2ec")
    half, rise = (z1 - z0) / 2, top - e
    ang, hyp = math.degrees(math.atan2(rise, half)), math.hypot(half, rise)
    for i in range(6):
        x = a + (b - a) * i / 5
        o.box(x - 0.07, x + 0.07, e - 0.15, e - 0.01, z0, z1, "#f6f6f4"); o.box(x - 0.06, x + 0.06, e, top - 0.1, zm - 0.06, zm + 0.06, "#f6f6f4")
        for s in (-1, 1):
            zc = zm + s * half / 2
            o.box(x - 0.07, x + 0.07, e + rise / 2 - 0.2, e + rise / 2 - 0.06, zc - hyp / 2, zc + hyp / 2, "#f6f6f4", "plain", gx=s * ang)
        if i < 5:
            o.box(x, x + (b - a) / 5, top - 0.2, top - 0.08, zm - 0.06, zm + 0.06, "#f6f6f4")
            for s in (-1, 1):
                o.box(x, x + (b - a) / 5, e + rise / 2 - 0.12, e + rise / 2 - 0.02, zm + s * half / 2 - 0.05, zm + s * half / 2 + 0.05, "#f6f6f4")


# ---------------------------------------------------------------- planta baja

def _ground(o, wf, d, fr, loc, com, quad) -> None:
    name = lambda s: next(c for c in com if c["nombre"].startswith(s))
    solid = lambda x0, x1, z0, z1: o.hit(x0, x1, 0, F, z0, z1)
    gw = lambda k, a, b, col="#d2cfc7", y1=SOFFIT, t=0.25: k.box(a, b, 0, y1, -t, 0, col, "plain" if col == WALL else "concrete", True)
    # ---- hall bajo, pasillo y escaleras del ingreso interno
    stair = box(63.4, -40.01, 66.4, -33)
    void = unary_union([box(63.0, -44, 76, -40), box(72, -40.01, 76, -23.99), box(72, -24, 112, -0.6)]).simplify(0.01)
    solid(62.6, 72, -33, -0.4); solid(66.4, 72, -40, -33); solid(62.6, 63.4, -40, -33); solid(76, 105, -57.5, -24); solid(62.6, 76, -57.5, -44)
    solid(112, 156.8, -30.4, 0); solid(105, 155, -59, -24)
    _slabs(o, unary_union([void, stair]), 0.0, 0.03, FLOOR, tex="plain", scale=4.0)
    _slabs(o, void, SOFFIT - 0.05, SOFFIT, "#b9b6ae", "#f0eee8", "plain")
    for s in _segs(_polys(void)[0]):
        k, ln = o.side(*s), math.dist(*s)
        cut = []
        if abs(s[0][0] - 63) < 0.05 and abs(s[1][0] - 63) < 0.05:           # puerta a la calle interna
            cut = [(0.4, 3.6)]
        elif abs(s[0][1] + 0.6) < 0.05 and abs(s[1][1] + 0.6) < 0.05:       # puerta sur
            u = lambda x: abs(x - s[0][0])
            cut = [tuple(sorted((u(103), u(108.2))))]
        elif abs(s[0][1] + 40) < 0.05 and abs(s[1][1] + 40) < 0.05 and min(s[0][0], s[1][0]) < 64:      # arranque de la escalera
            u = lambda x: abs(x - s[0][0])
            cut = [tuple(sorted((u(63.4), u(66.4))))]
        x = 0.0
        for a, b in cut:
            if a > x + 0.02:
                gw(k, x, a, WALL)
            x = b
        if x < ln - 0.02:
            gw(k, x, ln, WALL)
    o.stairs(63.4, 66.4, -40, -33, F, 20, "#cfc8ba")
    for x, s in ((63.4, 1), (66.4, -1)):
        k = o.side((x, -33), (x, -41)) if s > 0 else o.side((x, -41), (x, -33))
        k.box(0, 8, 0, SOFFIT, -0.05, 0.0, WALL, "plain")
        _bar(o.side((x + s * 0.08, -40), (x + s * 0.08, -33)), 0, 0.95, 7, F + 0.95, -0.03, 0.03, 0.06, STEEL)
    for x, z in ((66, -42), (71, -42), (74, -36), (74, -29)):
        o.box(x - 0.7, x + 0.7, 2.99, 3.05, z - 0.2, z + 0.2, "#ffffff")
    for x in range(77, 112, 7):
        for z in (-19, -12, -5):
            o.box(x - 1.0, x + 1.0, 2.99, 3.05, z - 0.15, z + 0.15, "#ffffff")
        o.box(x - 0.3, x + 0.3, 0, SOFFIT, -13.3, -12.7, WHITE, "plain", True)
        if x < 104:                                  # bancos entre columnas
            o.box(x + 1.6, x + 5.4, 0.38, 0.46, -13.3, -12.7, WOOD, "slats"); o.box(x + 1.9, x + 5.1, 0, 0.38, -13.15, -12.85, "#d8d4ca"); o.hit(x + 1.6, x + 5.4, 0, 0.46, -13.3, -12.7); pot(o, x + 1.0, -13, 0)
    c = o.side((112, -24), (112, -0.6)) if False else o.side((112, -0.6), (112, -24))
    c = o.side((112, -24), (112, -0.6))
    c.box(1, 22.4, 0.1, 2.5, 0.0, 0.06, "#cfd8dc", "glass"); c.box(0, 23.4, 2.5, 3.05, 0, 0.3, "#1f4fa3")      # Carrefour: sólo el frente
    for j in range(6):
        z = -21.5 + j * 3.4                          # línea de cajas
        o.box(107.2, 109.8, 0, 0.9, z - 0.35, z + 0.35, "#dfe3e6", "plain", True); o.box(107.3, 109.2, 0.9, 0.94, z - 0.25, z + 0.25, "#2a2c30"); o.box(109.4, 109.7, 0.9, 1.35, z - 0.2, z + 0.2, "#1f4fa3")
        o.cyl(107.3, 0.9, z + 0.3, 0.03, 1.3, STEEL, "metal"); o.box(107.1, 107.5, 2.1, 2.35, z + 0.1, z + 0.5, "#f2f2f0")
    for j in range(5):                               # changuitos
        o.box(80 + j * 0.35, 80.7 + j * 0.35, 0.45, 0.95, -23.4, -22.9, "#a9b0b5", "metal")
    o.hit(80, 82.2, 0, 1, -23.5, -22.8)
    for x, z in ((74, -2), (88, -2), (96, -22.8)):
        pot(o, x, z, 0)

    # ---- calle interna: cubierta en todo el fondo del edificio
    o.box(51.5, 62.5, SOFFIT, F - 0.02, -40.3, -1.6, "#cfccc4", "concrete")
    k = o.side((51.5, -1.7), (62.5, -1.7))            # frente del puente sobre la calle
    k.box(-2.2, 13.2, SOFFIT, 9.0, -0.3, 0, "#ecd3c6", "brick"); k.hit(0, 11, SOFFIT, 9.0, -0.3, 0); k.box(11, 13.2, 0, SOFFIT, -0.3, 0, "#ecd3c6", "brick")
    for i in range(4):
        k.box(0.5 + i * 2.6, 2.7 + i * 2.6, 4.4, 8.0, 0, 0.05, GLASS, "glass")
    items = []
    for i, c in enumerate(com):
        if c["nivel"] == 0 and 128 < c["x"] < 134:
            items.append((-loc(c["x"], c["y"])[1] - 1.6, c, i))
    seg = ((62.5, -1.6), (62.5, -40.3))               # mira hacia la calle (oeste)
    k = o.side(seg[1], seg[0])
    seg = seg if k.f[0] * o.r[0] + k.f[1] * o.r[1] > 0 else (seg[1], seg[0])
    ln = 38.7
    k = o.side(*seg)
    if k.f[0] * o.r[0] + k.f[1] * o.r[1] > 0:
        seg = (seg[1], seg[0]); k = o.side(*seg)
    flip = seg[0][1] < seg[1][1]
    shops(o, seg, [(ln - u if flip else u, c, i) for u, c, i in items], y=0.0, h=SOFFIT, hh=2.3, top=2.95, dep=1.2, wide=5.5)
    # lado oeste: paredón con la salida del estacionamiento
    for a, b in ((-40.3, -27), (-20.5, -1.6)):
        o.box(51.25, 51.5, 0, SOFFIT, a, b, "#d2cfc7", "concrete", True); o.box(51.5, 51.56, 0.0, 0.9, a, b, "#8d9296")
    o.box(51.2, 51.6, 2.75, SOFFIT, -27, -20.5, "#e3b52e"); o.text(51.62, 2.92, -23.7, "", 1, "#26282b")
    for z in range(-38, -2, 6):
        o.box(56.4, 57.6, SOFFIT - 0.08, SOFFIT, z - 0.12, z + 0.12, "#ffffff")

    # ---- estacionamiento bajo el edificio y bajo el cubo negro
    park = unary_union([quad(wf, 0.3, 40, -15, -0.5), Polygon([(-24, -16), fr(d, 0, -0.6), fr(d, 21, -0.6), (0, -28), (-14, -28)]), box(-9.9, -28, 51.2, -0.7)]).buffer(0.05, join_style="mitre").buffer(-0.05, join_style="mitre")
    park = park.difference(Polygon([fr(wf, -5, -0.5), fr(wf, 60, -0.5), fr(wf, 60, 40), fr(wf, -5, 40)])).difference(Polygon([fr(d, -20, -0.6), fr(d, 40, -0.6), fr(d, 40, 30), fr(d, -20, 30)]))
    park = max(_polys(park), key=lambda p: p.area).simplify(0.05)
    solid(0, 51.2, -40.3, -28.2)
    wf.hit(0.3, 25, 0, F, -17, -15.2)
    _slabs(o, park, 0.0, 0.02, "#8f9092", tex="concrete", scale=5.0)
    _slabs(o, park, SOFFIT - 0.04, SOFFIT, "#b9b6ae", "#b4b3ae", "plain")
    openf = LineString([fr(wf, 0, -0.5), fr(wf, 60, -0.5)]).buffer(0.2)
    north = LineString([fr(wf, 0.3, 0), fr(wf, 0.3, -15)]).buffer(0.2)
    for s in _segs(park):
        ls, k, ln = LineString(s), o.side(*s), math.dist(*s)
        if openf.contains(ls):                        # frente a Mendoza: antepecho y pilares, abierto arriba
            k.box(0, ln, 0, 0.85, -0.25, 0, "#c9c3b6", "concrete", True); k.hit(0, ln, 0.8, 1.6, -0.25, 0)
            for j in range(int(ln / 4.5) + 1):
                k.box(j * 4.5, j * 4.5 + 0.45, 0.85, SOFFIT, -0.3, 0.05, "#c9c3b6", "concrete", True)
        elif north.contains(ls):                      # paso hacia el cubo negro, que es la entrada
            a, b = 3.2, ln - 3.2
            gw(k, 0, a); gw(k, b, ln)
            k.box(a, b, 2.7, SOFFIT, -0.3, 0.05, "#e3b52e")
        elif abs(s[0][0] - 51.2) < 0.1 and abs(s[1][0] - 51.2) < 0.1:       # salida a la calle interna
            u = lambda z: abs(z - s[0][1])
            a, b = sorted((u(-27), u(-20.5)))
            gw(k, 0, a); gw(k, b, ln)
        else:
            gw(k, 0, ln); k.box(0, ln, 0.0, 0.9, 0, 0.02, "#5d6d78"); k.box(0, ln, 0.9, 1.0, 0, 0.025, "#e3b52e")
    for x in range(-2, 50, 8):
        for z in (-19.6, -8.6):
            if park.buffer(-0.6).contains(Point(x, z)):
                o.box(x - 0.3, x + 0.3, 0, SOFFIT, z - 0.3, z + 0.3, "#bfbcb4", "concrete", True); o.box(x - 0.32, x + 0.32, 0.2, 1.1, z - 0.32, z + 0.32, "#e3b52e")
        o.box(x + 3, x + 5, SOFFIT - 0.12, SOFFIT - 0.04, -14.3, -14.1, "#ffffff")
    for z0, z1 in ((-27.6, -22.6), (-6.2, -1.2)):     # cocheras pintadas
        for j in range(17):
            x = 5.5 + j * 2.7
            if x < (46 if z0 < -20 else 51):
                o.box(x - 0.05, x + 0.05, 0.02, 0.03, z0, z1, "#f0efe8")
    for j in range(8):
        wf.box(3 + j * 4, 5 + j * 4, SOFFIT - 0.12, SOFFIT - 0.04, -7.6, -7.4, "#ffffff")
    for j in range(9):
        wf.box(1.8 + j * 2.7 - 0.05, 1.8 + j * 2.7 + 0.05, 0.02, 0.03, -14.8, -10, "#f0efe8")
    # contrafrentes de ladrillo del ala que da a Mendoza
    for p, q in (((9, -40.7), (0, -50)), ((0, -50), (-33.8, -49.4))):
        k = o.side(p, q)
        if k.f[0] * o.f[0] + k.f[1] * o.f[1] > 0:
            k = o.side(q, p)
        ln = math.dist(p, q)
        k.box(0, ln, 0, 9.8, -0.3, 0, "#f3e6dc", "brick"); k.hit(0, ln, F, 9.8, -0.3, 0); k.hit(0, ln if ln < 20 else ln - 13, 0, F, -0.3, 0)
        for j in range(int(ln / 5)):
            k.box(1.6 + j * 5, 3.8 + j * 5, 5, 8, 0, 0.05, GLASS, "glass")
    # cubo negro: arriba cerrado, abajo entrada de autos
    b0 = o.side((-42.7, -65.6), (-33.8, -49.1))
    b0.box(0, 18.7, SOFFIT, 7.6, -14, 0, "#2b2d31", "corrugated"); b0.hit(0, 18.7, SOFFIT, 7.6, -14, 0)
    wf.box(-3.8, 0.0, SOFFIT, 7.6, -17, -3.6, "#2b2d31", "corrugated")
    b0.box(0, 18.7, 2.7, SOFFIT, -0.2, 0.06, "#1f2124"); b0.box(5.2, 13.6, 2.7, SOFFIT, 0.06, 0.1, "#e3b52e"); b0.text(9.4, 2.9, 0.12, "ESTACIONAMIENTO", 4.2, "#26282b")
    b0.box(0, 18.7, 0.0, 0.02, -14, 0, "#8f9092", "concrete")
    for a, b in ((0, 5.0), (13.8, 18.7)):
        b0.box(a, b, 0, 2.7, -0.3, 0, "#2b2d31", "corrugated", True)
    b0.box(0, 18.7, 0, SOFFIT, -14, -13.75, "#d2cfc7", "concrete", True); b0.box(0, 0.25, 0, SOFFIT, -14, 0, "#d2cfc7", "concrete", True)
    for x in (4.9, 13.7):
        b0.box(x - 0.2, x + 0.2, 0, 1.0, 0.1, 0.5, "#e3b52e", "plain", True)
    for x in (4, 9.4, 15):
        b0.box(x - 1, x + 1, SOFFIT - 0.1, SOFFIT - 0.03, -7.1, -6.9, "#ffffff")
    wf.box(0, 0.3, SOFFIT, 9.8, -17, 0, "#ecd3c6", "brick"); wf.hit(0, 0.3, SOFFIT, 9.8, -17, 0); wf.box(0, 3.6, SOFFIT, 9.8, -17, -16.7, "#ecd3c6", "brick")          # testero norte del ala
    # laterales del hueco entre el cubo y el ala
    for z in (-3.6, -15.4):
        wf.box(-3.8, 0.3, 0, SOFFIT, z - 0.12, z + 0.12, "#d2cfc7", "concrete", True)
    # gimnasio: ingreso sobre el contrafrente del ala
    c = name("Evo Training")
    x, _ = loc(c["x"], c["y"])
    k = o.side((0, -50), (-33.8, -49.4))
    if k.f[1] * o.f[1] + k.f[0] * o.f[0] > 0:
        k = o.side((-33.8, -49.4), (0, -50)); x = 33.8 + x
    else:
        x = -x
    k.box(x - 3.2, x + 3.2, 0.1, 2.7, 0.0, 0.08, "#5e6d77", "glass"); k.box(x - 3.4, x + 3.4, 2.75, 3.55, 0, 0.3, "#26282c"); _name(k, x, 3.15, 0.32, c)
    for u in (-3.2, -0.7, 0.7, 3.2):
        k.box(x + u - 0.05, x + u + 0.05, 0.1, 2.7, 0.08, 0.12, DARK, "metal")
    # lubricentro del fondo de la playa: galpón simple, sólo la ubicación es dato
    c = name("Cafri")
    x, z = loc(c["x"], c["y"])
    k = o.side((x - 6, z + 3), (x + 6, z + 3))
    k.box(0, 12, 0, 4.6, -7, 0, "#dcd9d1", "plain", True); k.box(-0.2, 12.2, 4.6, 4.75, -7.2, 0.3, "#a4a9ac", "corrugated"); k.box(0, 12, 3.6, 4.5, 0, 0.1, "#50555c")
    for u in (0.6, 6.3):
        k.box(u, u + 5.1, 0, 3.4, 0, 0.05, "#8f979d", "corrugated")
    _name(k, 6, 4.05, 0.12, c)
    # gimnasio y gastronomía de planta baja, sobre el patio abierto
    for nm, k, u in (("Somos", o.side((51.5, -40.3), (9, -40.3)), None),):
        i, c = next((i, c) for i, c in enumerate(com) if c["nombre"].startswith(nm))
        u = 51.5 - loc(c["x"], c["y"])[0]
        k.box(u - 3, u + 3, 2.75, 3.6, 0.36, 0.55, "#5a4636", "slats"); _name(k, u, 3.17, 0.57, c)
        for s in (-1.8, 0, 1.8):
            _round(k, u + s, 2.4, 0.0)
