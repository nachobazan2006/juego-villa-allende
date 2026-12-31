"""Rivadavia 254, la casa del personaje (decisión 82). Por ahora sólo por fuera.

Medidas estimadas con tres capturas de 2024 y una satelital del usuario: 12,4 m de frente por 38,5 m de fondo.
Ejes: v = metros desde la medianera izquierda de quien mira el frente; u = metros desde la línea municipal hacia el fondo.
No se ve en las fotos y está supuesto: el contrafrente, el pasillo de la derecha y la altura de las medianeras.
"""
from __future__ import annotations

from obras import WHITE
from obras_yrigoyen import B, P, glass

ANCHO, FONDO = 12.4, 38.5
BLANCO, BEIGE, MADERA, NEGRO = "#f0eee8", "#c3a98a", "#6a2f20", "#1f2022"
TEJA, LADRILLO = "#b4b0a6", "#d8b8a8"


def _tejas(o, v0, v1, u0, y0, u1, y1):
    """Faldón entre dos líneas paralelas a la calle, con el canto del alero."""
    o.face([(v0, y0, -u0), (v1, y0, -u0), (v1, y1, -u1), (v0, y1, -u1)], TEJA, "roof_tiles", 1.6)


def _bloques(o, v, u0, u1, h):
    """Pared de bloques a la vista con tres hiladas dobles de ladrillo; mira hacia +v."""
    f = o.side((v, -u0), (v, -u1))
    n = u1 - u0
    f.box(0, n, 0, h, -0.18, 0, "#b9a88c", "concrete", True)
    filas = int(h / 0.2)
    for i in range(filas):
        y = i * 0.2
        if i in (3, 7, 10):
            f.box(0, n, y, y + 0.2, 0, 0.012, "#b5714e", "brick")
            continue
        f.box(0, n, y, y + 0.018, 0, 0.008, "#857a68")
        for j in range(int(n / 0.4) + 1):
            x = j * 0.4 + (0.2 if i % 2 else 0.0)
            if 0 < x < n:
                f.face([(x - 0.009, y, 0.006), (x + 0.009, y, 0.006), (x + 0.009, y + 0.2, 0.006), (x - 0.009, y + 0.2, 0.006)], "#857a68")


def _porton(o, v0, v1, u):
    """Portón de cochera de madera oscura, en tableros."""
    o.box(v0, v1, 0.04, 2.3, -u - 0.08, -u, "#7a3a2e", "door", True)
    hojas = 4
    w = (v1 - v0) / hojas
    for i in range(hojas):
        a = v0 + i * w
        o.box(a - 0.02, a + 0.02, 0.04, 2.3, -u, -u + 0.035, "#56281f")
        for c in (0.0, 0.5):
            for y0, y1 in ((0.14, 0.72), (0.8, 1.38), (1.46, 1.84), (1.92, 2.22)):
                o.box(a + w * c + 0.06, a + w * (c + 0.5) - 0.04, y0, y1, -u, -u + 0.03, "#94503f", "door")
    o.box(v0 + w * 2 - 0.12, v0 + w * 2 - 0.08, 1.0, 1.16, -u, -u + 0.07, "#c9b98a", "metal")


def _frente(q, o0, x0):
    """Volumen de adelante: puerta de madera, ventana con postigones y puerta blanca de la inmobiliaria."""
    det = [B(3.2, 6.8, 0, 2.6, 0, 0.02, BLANCO, "plaster")]                                    # paño blanco; el resto, beige
    det += [P(3.4, 4.3, 0.05, 2.1, MADERA, "door", 1, 0.08)] + [B(3.5 + 0.4 * i, 3.8 + 0.4 * i, a, b, 0.09, 0.12, "#80402c", "door") for i in (0, 1) for a, b in ((0.2, 0.9), (1.0, 1.35), (1.45, 1.95))]
    det += [B(4.2, 4.25, 1.0, 1.12, 0.1, 0.16, "#cbbd92", "metal"), B(3.34, 3.4, 0, 2.16, 0.05, 0.12, "#4b2218"), B(4.3, 4.36, 0, 2.16, 0.05, 0.12, "#4b2218"), B(3.34, 4.36, 2.1, 2.16, 0.05, 0.12, "#4b2218")]
    det += glass(5.1, 6.35, 0.65, 2.12, 2, NEGRO, "#3d4a52") + [B(5.1 + 1.25 * i / 8 - 0.012, 5.1 + 1.25 * i / 8 + 0.012, 0.65, 2.12, 0.13, 0.155, NEGRO, "metal") for i in range(9)]
    det += [B(4.42, 5.08, 0.6, 2.15, 0.06, 0.11, NEGRO, "slats"), B(6.37, 6.43, 0.6, 2.15, 0.06, 0.5, NEGRO, "slats")]              # postigón abierto contra la pared y el otro a medio cerrar
    det += [B(5.0, 6.45, 0.55, 0.62, 0.05, 0.16, "#dcd8ce", "concrete")]
    det += [B(7.42, 8.78, 0, 2.18, 0, 0.07, "#f6f5f1", "plaster"), B(7.52, 8.68, 0.05, 2.1, 0, 0.1, "#dfe1e1")] + [B(7.62, 7.82, 0.36 + 0.35 * i, 0.62 + 0.35 * i, 0.1, 0.13, "#2b3236", "glass") for i in range(5)]
    det += [B(7.95, 8.6, 0.42 + 0.33 * i, 0.435 + 0.33 * i, 0.1, 0.115, "#b9bcbc") for i in range(5)] + [B(7.88, 7.92, 0.85, 1.25, 0.12, 0.17, "#a9adb0", "metal")]
    det += [B(7.2, 9.05, 2.22, 2.55, 0.02, 0.1, "#e9e6df", "plaster"), {"k": "texto", "u": [8.12], "y": 2.4, "d": 0.12, "t": "INMOBILIARIA", "ancho": 1.6, "c": "#39322d"}]
    k = q.casa("rivadavia-254", o0, x0 + 0.2, x0 + 9.4, 4.6, 5.4, 2.6, BEIGE, det)
    for x in (7.15, 9.0):                                                                          # apliques a los lados de la puerta
        k.box(x - 0.06, x + 0.06, 1.32, 1.5, 0, 0.1, "#f4f1e8", "luz"); k.luz(x, 1.5, 0.5, 4, "#ffe2b0", 0.7, 0.12)


def _cuerpo(q, o0, x0, o):
    """Volumen de atrás, con la pared retirada de la derecha y el contrafrente al patio."""
    q.casa("rivadavia-254-fondo", o0, x0 + 0.2, x0 + 11.3, 9.8, 12.2, 2.95, BEIGE)
    o.box(9.4, 11.3, 2.9, 3.6, -9.95, -9.8, BEIGE, "plaster"); o.box(9.4, 11.45, 3.42, 3.62, -9.95, -9.6, "#b89d7e", "plaster")
    o.box(9.75, 10.85, 1.15, 2.4, -9.8, -9.74, "#26282a", "slats")                                  # celosía negra
    for y in (1.1, 2.4):
        o.box(9.68, 10.92, y, y + 0.06, -9.8, -9.7, "#a98f72")
    s = o.side((11.3, -9.8), (11.3, -22.0))                                                        # lateral del pasillo hasta el faldón
    s.face([(0, 2.9, 0), (0, 3.55, 0), (6.0, 5.1, 0), (12.2, 2.9, 0)], BEIGE, "plaster")
    s = o.side((0.2, -22.0), (0.2, -9.8)); s.face([(0, 2.9, 0), (6.2, 5.1, 0), (12.2, 3.55, 0), (12.2, 2.9, 0)], BEIGE, "plaster")
    b = o.side((11.3, -22.0), (0.2, -22.0))                                                        # contrafrente: supuesto
    for x0_, x1_, y0, y1, n in ((1.2, 2.6, 0.95, 2.1, 2), (4.4, 7.4, 0.08, 2.15, 3)):
        b.box(x0_, x1_, y0, y1, 0, 0.04, "#4d5a62", "glass"); b.box(x0_ - 0.04, x1_ + 0.04, y1 - 0.04, y1 + 0.05, 0, 0.11, WHITE)
        for i in range(n + 1):
            x = x0_ + (x1_ - x0_) * i / n
            b.box(x - 0.04, x + 0.04, y0, y1, 0, 0.1, WHITE)
    b.box(9.2, 10.1, 0.05, 2.1, 0, 0.05, MADERA, "door")
    b.box(1.1, 2.7, 0.88, 0.95, 0, 0.14, "#dcd8ce", "concrete")
    for x in (3.6, 8.3):
        b.box(x - 0.07, x + 0.07, 1.9, 2.1, 0, 0.12, "#f4f1e8", "luz"); b.luz(x, 2.0, 0.8, 7, "#ffe2b0", 0.9, 0.18)


def _techo(o):
    # adelante: faldón principal y, contra el vecino, otro más bajo; atrás, el techo grande a dos aguas
    _tejas(o, 3.0, 9.95, 3.95, 2.52, 10.0, 4.6); _tejas(o, 3.0, 9.95, 12.7, 4.3, 10.0, 4.6)
    _tejas(o, -0.05, 3.0, 3.95, 2.52, 8.3, 4.01); _tejas(o, -0.05, 3.0, 9.9, 3.62, 8.3, 4.01)
    _tejas(o, 0.0, 11.6, 9.35, 3.52, 15.8, 5.2); _tejas(o, 0.0, 11.6, 22.6, 2.8, 15.8, 5.2)
    o.box(-0.05, 9.95, 2.4, 2.54, -4.02, -3.93, "#a8765e", "plaster"); o.box(9.4, 11.6, 3.42, 3.54, -9.42, -9.33, "#a8765e", "plaster"); o.box(0.0, 11.6, 2.68, 2.82, -22.65, -22.55, "#a8765e", "plaster")
    o.box(3.2, 6.8, 2.36, 2.52, -4.6, -4.05, BLANCO, "plaster"); o.box(6.8, 9.6, 2.36, 2.52, -4.6, -4.05, BEIGE, "plaster")     # cielorraso del alero
    for v0, v1, u, y in ((3.0, 9.95, 10.0, 4.6), (-0.05, 3.0, 8.3, 4.01), (0.0, 11.6, 15.8, 5.2)):                              # cumbreras
        o.box(v0, v1, y - 0.03, y + 0.09, -u - 0.13, -u + 0.13, "#b9806a", "roof_tiles")
    s = o.side((9.4, -4.6), (9.4, -10.0)); s.face([(0, 2.55, 0), (0, 2.72, 0), (5.4, 4.56, 0), (5.4, 2.55, 0)], BEIGE, "plaster")  # tímpano derecho
    s = o.side((3.0, -4.0), (3.0, -12.0)); s.face([(4.3, 3.95, 0), (6.0, 4.56, 0), (8.0, 4.35, 0), (8.0, 3.3, 0), (5.9, 3.55, 0)], BEIGE, "plaster")
    # chimenea ancha de ladrillo, detrás de la cumbrera
    o.box(6.25, 8.45, 3.9, 6.75, -13.7, -12.6, LADRILLO, "ladrillo_viejo"); o.box(6.2, 8.5, 6.75, 6.83, -13.75, -12.55, "#a99c8c", "concrete")
    o.cyl(2.2, 4.0, -13.4, 0.025, 2.4, "#8b8f92", "metal"); o.box(1.75, 2.65, 6.2, 6.23, -13.42, -13.38, "#8b8f92", "metal")      # antena


def _calle(q, o0, x0, o):
    """Cochera de chapa, pilares, muretes, jardín y senda."""
    o.face([(-0.05, 2.42, 0.25), (4.95, 2.42, 0.25), (5.2, 2.78, -4.7), (-0.05, 2.78, -4.7)], "#d3d8da", "corrugated", 1.4)
    o.box(-0.05, 4.95, 2.32, 2.43, 0.2, 0.26, "#aab0b3", "metal")
    for u in (1.6, 3.2):
        o.box(0.1, 4.9, 2.3 + u * 0.07, 2.4 + u * 0.07, -u - 0.04, -u + 0.04, "#6f7477", "metal")
    _porton(o, 0.62, 2.98, 0.3); _bloques(o, 3.3, 0.55, 4.6, 2.4)
    s = o.side((3.3, -0.55), (3.3, -4.6)); s.box(0.5, 2.3, 1.95, 2.25, 0.012, 0.03, "#2b3034", "glass")
    for v, h, w in ((0.35, 2.4, 0.5), (3.26, 2.4, 0.5), (4.68, 2.42, 0.5), (7.64, 1.95, 0.46), (9.24, 1.95, 0.46), (12.1, 1.95, 0.34)):
        o.box(v - w / 2, v + w / 2, 0, h, -0.42, 0.02, BLANCO, "plaster", True)
        if h < 2:
            o.box(v - w / 2 + 0.03, v + w / 2 - 0.03, h, h + 0.035, -0.39, -0.01, "#a08d78", "concrete")
        o.box(v - w / 2 - 0.004, v + w / 2 + 0.004, 0, 0.16, -0.424, 0.024, "#c9c1b2", "plaster")
    for a, b in ((4.9, 7.41), (9.47, 11.93)):
        o.box(a, b, 0, 0.8, -0.24, 0, BLANCO, "plaster", True); o.box(a, b, 0.8, 0.83, -0.26, 0.02, "#d8d2c5", "concrete"); o.box(a, b, 0, 0.14, 0, 0.006, "#c9c1b2", "plaster")
    for dx, dy, gz, ln in ((-0.1, 0.06, -28, 0.24), (0.09, 0.07, 32, 0.22), (0.0, 0.0, 0, 0.16), (0.12, -0.05, -35, 0.12)):            # golondrina de adorno
        o.box(4.68 + dx - ln / 2, 4.68 + dx + ln / 2, 1.95 + dy - 0.022, 1.95 + dy + 0.022, 0.02, 0.05, "#a39a8c", "plain", gz=gz)
    for v0, v1, u0, u1 in ((6.62, 7.28, 3.75, 4.4), (6.62, 7.4, 2.85, 3.55)):                                                       # dos macetones escalonados
        o.box(v0, v1, 0, 0.38, -u1, -u0, "#b7a48c", "concrete", True); o.box(v0 + 0.08, v1 - 0.08, 0.38, 0.4, -u1 + 0.08, -u0 - 0.08, "#4b3a2c")
        c, d = (v0 + v1) / 2, (u0 + u1) / 2
        for i, (a, b, r) in enumerate(((0, 0, 0.2), (-0.15, 0.09, 0.15), (0.15, -0.08, 0.16), (0.08, 0.13, 0.13), (-0.1, -0.13, 0.14))):
            o.ball(c + a, 0.52 + 0.03 * (i % 3), -d + b, r, ("#5f8f3c", "#74a548", "#4f7d33")[i % 3], "grass")
    # pared blanca en pendiente del vecino y la enredadera de flores amarillas
    s = o.side((12.38, -0.9), (12.38, -5.0)); s.face([(0, 0, 0), (0, 1.0, 0), (4.1, 3.4, 0), (4.1, 0, 0)], "#f3f2ee", "plaster")
    for i, (v, y, u, r) in enumerate(((11.85, 0.5, 0.95, 0.5), (12.0, 1.05, 1.2, 0.52), (11.8, 0.55, 1.9, 0.5), (12.0, 1.35, 1.8, 0.42), (11.9, 0.45, 2.7, 0.42))):
        o.ball(v, y, -u, r, ("#6f9440", "#7ea34a", "#648838")[i % 3], "grass")
        for j in range(7):
            o.ball(v - r * (0.55 + 0.4 * ((j * 7) % 5) / 5), y + r * (0.85 - 0.25 * j), -u + r * (((j * 5) % 7) / 3.5 - 1) * 0.6, 0.045, "#e8cf3a")
    s = o.side((12.56, -5.0), (12.56, -14.0)); s.box(0, 9.0, 0, 5.62, -0.03, 0, "#f3f2ee", "plaster"); s.face([(0, 5.6, 0), (4.5, 6.9, 0), (9.0, 5.6, 0)], "#f3f2ee", "plaster")   # medianera blanca del vecino
    q.piso("concrete", o0, x0, x0 + 9.1, -4.6, 0); o.box(7.87, 9.02, 0, 0.035, -4.6, 0, "#f2ecdc", "pavers")
    q.piso("green", o0, x0 + 9.1, x0 + 12.4, -9.8, -0.24); q.piso("concrete", o0, x0 + 11.3, x0 + 12.4, -22.0, -9.8)
    q.arbol(o0, x0 + 11.2, 1.2, "street")


def _patio(q, o0, x0, o):
    """Pileta con solado claro, césped y medianeras; muebles donde la satelital muestra bultos, junto a la casa."""
    med = "#e3ddd0"
    for a, b, v, w in ((11.2, FONDO, 0.0, 0.16), (14.2, FONDO, ANCHO - 0.16, 0.16)):
        o.box(v, v + w, 0, 2.2, -b, -a, med, "plaster", True); o.box(v - 0.03, v + w + 0.03, 2.2, 2.27, -b, -a, "#b9b1a3", "concrete")
    o.box(0, ANCHO, 0, 2.2, -FONDO, -FONDO + 0.16, med, "plaster", True); o.box(0, ANCHO, 2.2, 2.27, -FONDO - 0.03, -FONDO + 0.19, "#b9b1a3", "concrete")
    q.piso("green", o0, x0 + 0.1, x0 + ANCHO - 0.1, -FONDO + 0.1, -24.4); q.piso("lajas", o0, x0 + 0.1, x0 + ANCHO - 0.1, -24.4, -22.0)
    # solado en cuatro tiras alrededor del vaso, borde atérmico, paredes con venecitas y agua más baja que el borde
    v0, v1, u0, u1, h = 2.4, 5.3, 29.9, 36.1, 0.3
    for a, b, c, d in ((1.1, v0, 28.3, 37.8), (v1, 6.6, 28.3, 37.8), (v0, v1, 28.3, u0), (v0, v1, u1, 37.8)):
        o.box(a, b, 0, h, -d, -c, "#ebe5d8", "concrete"); o.hit(a, b, 0, h, -d, -c)
    for a, b, c, d in ((v0 - 0.3, v0 + 0.04, u0 - 0.3, u1 + 0.3), (v1 - 0.04, v1 + 0.3, u0 - 0.3, u1 + 0.3), (v0, v1, u0 - 0.3, u0 + 0.04), (v0, v1, u1 - 0.04, u1 + 0.3)):
        o.box(a, b, h, h + 0.045, -d, -c, "#f3efe6", "concrete")
    for a, b, c, d in ((v0, v0 + 0.03, u0, u1), (v1 - 0.03, v1, u0, u1), (v0, v1, u0, u0 + 0.03), (v0, v1, u1 - 0.03, u1)):
        o.box(a, b, 0.02, h, -d, -c, "#5fb0c4")
    o.slab([(v0, -u1), (v1, -u1), (v1, -u0), (v0, -u0)], 0.04, 0.12, "#a5d6c4", None, "water", 3.0)
    for i in range(3):                                   # escalones claros que se adivinan bajo el agua
        o.box(v0 + 0.05, v0 + 1.3 - 0.3 * i, 0.12, 0.123 + 0.002 * (2 - i), -u0 - 0.35 * (i + 1), -u0 - 0.35 * i, ("#a9dfe2", "#98d5da", "#8accd4")[i])
    o.hit(v0, v1, 0, 1.9, -u1, -u0)                      # no se puede entrar al agua
    for u in (34.6, 35.1):                               # escalerita
        o.cyl(v1 + 0.12, h, -u, 0.022, 0.75, "#cfd4d6", "metal"); o.cyl(v1 - 0.12, 0.1, -u, 0.022, 0.95, "#cfd4d6", "metal"); o.box(v1 - 0.14, v1 + 0.14, h + 0.72, h + 0.765, -u - 0.022, -u + 0.022, "#cfd4d6", "metal")
    o.luz((v0 + v1) / 2, 0.4, -(u0 + u1) / 2, 6, "#7fe0f0", 1.0, 0.0)
    # mesa redonda con cuatro sillas sobre las lajas
    mv, mu = 9.3, 23.6
    o.cyl(mv, 0, -mu, 0.05, 0.72, "#8b8f92", "metal"); o.cyl(mv, 0.72, -mu, 0.55, 0.04, "#efece4"); o.hit(mv - 0.5, mv + 0.5, 0, 0.8, -mu - 0.5, -mu + 0.5)
    for a, b in ((0.95, 0), (-0.95, 0), (0, 0.85), (0, -0.85)):
        o.box(mv + a - 0.22, mv + a + 0.22, 0.4, 0.45, -mu + b - 0.22, -mu + b + 0.22, "#efece4")
        o.box(mv + a * 1.22 - (0.02 if a else 0.22), mv + a * 1.22 + (0.02 if a else 0.22), 0.45, 0.88, -mu + b * 1.24 - (0.02 if b else 0.22), -mu + b * 1.24 + (0.02 if b else 0.22), "#efece4")
        for c in (-0.19, 0.19):
            for d in (-0.19, 0.19):
                o.box(mv + a + c - 0.018, mv + a + c + 0.018, 0, 0.4, -mu + b + d - 0.018, -mu + b + d + 0.018, "#efece4")
    for v, u, t in ((11.2, 36.8, "ligustro"), (10.9, 27.2, "santarita"), (0.9, 26.4, "bush")):
        q.arbol(o0, x0 + v, -u, t)


def casa(q, o0, x0):
    o = o0.side((x0, 0), (x0 + ANCHO, 0))
    _frente(q, o0, x0); _cuerpo(q, o0, x0, o); _techo(o); _calle(q, o0, x0, o); _patio(q, o0, x0, o)
