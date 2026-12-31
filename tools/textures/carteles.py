"""Calcomanías de carteles, logos y murales (decisión 67): dibujos propios hechos mirando las fotos, sin copiar ni un píxel de ellas.

Salida: game/textures/carteles.png (lámina única, con transparencia) y carteles.json {nombre: [x, y, ancho, alto]}.
Se pegan con la pieza "calco" (Obra.calco en tools/osm/obras.py, game/world/piezas.gd). Letras: tipografías de Windows, ya rasterizadas.
Uso: python tools/textures/carteles.py
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

S = 3                                       # se dibuja al triple y se achica: bordes suaves
FONTS = "C:/Windows/Fonts/"
OUT = Path(__file__).resolve().parents[2] / "game" / "textures"
WIDTH, PAD = 4096, 4                         # ancho de la lámina (el alto sale solo) y margen de cada dibujo


def curve(p, closed=True, n=10):
    """Curva suave (Catmull-Rom) que pasa por los puntos."""
    q = [p[-1], *p, p[0], p[1]] if closed else [p[0], *p, p[-1]]
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out if closed else out + [q[-2]]


class Hoja:
    """Dibujo de w × h con coordenadas propias (cw × ch)."""

    def __init__(self, w, h, cw, ch, bg=(0, 0, 0, 0)):
        self.w, self.h, self.k = w, h, (w * S / cw, h * S / ch)
        self.im = Image.new("RGBA", (w * S, h * S), bg)
        self.d = ImageDraw.Draw(self.im)

    def t(self, pts):
        return [(x * self.k[0], y * self.k[1]) for x, y in pts]

    def poly(self, pts, fill, line=None, lw=0, smooth=True):
        q = self.t(curve(pts) if smooth else pts)
        if fill:
            self.d.polygon(q, fill=fill)
        if line:
            self.stroke(q, line, lw, True)

    def stroke(self, q, col, lw, closed=False):
        r = lw * self.k[0] / 2
        q = q + [q[0]] if closed else q
        self.d.line(q, fill=col, width=max(1, round(2 * r)), joint="curve")
        for x, y in q:
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=col)

    def line(self, pts, col, lw, smooth=True):
        self.stroke(self.t(curve(pts, False) if smooth and len(pts) > 2 else pts), col, lw)

    def oval(self, x, y, rx, ry, fill, line=None, lw=0, rot=0.0):
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        p = [(x + rx * math.cos(a) * c - ry * math.sin(a) * s, y + rx * math.cos(a) * s + ry * math.sin(a) * c) for a in (math.tau * i / 48 for i in range(48))]
        self.poly(p, fill, line, lw, False)

    def text(self, x, y, s, font, w, h, col, inline=None, track=0.0):
        """Texto centrado en x, y que ocupa exactamente w × h (de borde a borde de las mayúsculas). 'inline' = filete por dentro."""
        f = ImageFont.truetype(FONTS + font, 300)
        widths = [f.getlength(c) + track * 300 for c in s]
        m = Image.new("L", (int(sum(widths)) + 200, 620), 0)
        d, cx = ImageDraw.Draw(m), 100.0
        for c, a in zip(s, widths):
            d.text((cx, 120), c, font=f, fill=255)
            cx += a
        b = f.getbbox("H")
        box = m.getbbox()
        top, bot = 120 + b[1], 120 + b[3]
        W, H = w * self.k[0], h * self.k[1]
        ky = H / (bot - top)
        m = m.crop((box[0], 0, box[2], 620)).resize((max(1, int(W)), max(1, int(620 * ky))), Image.LANCZOS)
        pos = (int(x * self.k[0] - W / 2), int(y * self.k[1] - H / 2 - top * ky))
        self.im.paste(Image.new("RGBA", m.size, col), pos, m)
        if inline:
            e = max(1, int(H * 0.055))
            a = m.filter(ImageFilter.MinFilter(e * 2 + 1))
            z = a.filter(ImageFilter.MinFilter(max(3, e | 1)))
            self.im.paste(Image.new("RGBA", m.size, inline), pos, ImageChops.subtract(a, z))
        self.d = ImageDraw.Draw(self.im)

    def shade(self, x, y, rx, ry, col, a):
        """Mancha difusa sólo sobre lo ya pintado (aerógrafo)."""
        g = Image.new("L", self.im.size, 0)
        X, Y, RX, RY = x * self.k[0], y * self.k[1], rx * self.k[0], ry * self.k[1]
        ImageDraw.Draw(g).ellipse((X - RX, Y - RY, X + RX, Y + RY), fill=int(255 * a))
        g = ImageChops.multiply(g.filter(ImageFilter.GaussianBlur(min(RX, RY) * 0.5)), self.im.getchannel("A"))
        al = self.im.getchannel("A")
        self.im.paste(Image.new("RGBA", self.im.size, col), (0, 0), g)
        self.im.putalpha(al)
        self.d = ImageDraw.Draw(self.im)

    def out(self):
        return self.im.resize((self.w, self.h), Image.LANCZOS)


def vp():
    """Medallón de Panificación Victoria: gris claro, letras V y P encimadas."""
    h = Hoja(384, 384, 200, 200)
    ink, bg = "#33383e", "#c9cdcb"
    h.oval(100, 100, 99, 99, "#9da3a2"); h.oval(100, 100, 96, 96, "#eceeeb"); h.oval(100, 100, 91, 91, bg)
    h.oval(100, 100, 87, 87, None, ink, 1.5); h.oval(100, 100, 83.5, 83.5, None, ink, 0.6)
    h.text(82, 86, "V", "timesbd.ttf", 76, 80, ink)
    # la P va más abajo y con filete claro donde pisa a la V
    for dx, c in ((-3, bg), (3, bg), (0, ink)):
        h.text(122 + dx, 97, "P", "timesbd.ttf", 42, 64, c)
    h.text(112, 53, "·", "timesbd.ttf", 4, 9, ink)
    h.text(100, 138, "PANIFICACIÓN", "GOTHICB.TTF", 92, 8.5, ink, track=0.08)
    h.line([(55, 149), (145, 149)], ink, 1.8); h.line([(70, 154), (94, 154)], ink, 0.8); h.line([(106, 154), (130, 154)], ink, 0.8)
    h.oval(100, 154, 2, 2, ink)
    for x in (-9, 0, 9):
        h.oval(100 + x, 163, 2.6, 1.2, ink, rot=0)
    for s in (-1, 1):                        # hojitas a los costados
        for a in (-34, -17, 0, 17, 34):
            b = math.radians(a)
            h.oval(100 + s * 69 * math.cos(b), 100 + 69 * math.sin(b), 6.2, 2.0, ink, rot=s * (62 + a * 0.6))
    return h.out()


def victoria():
    """Frente largo: marco dorado, VICTORIA, PANIFICACIÓN y la foto de espigas y panes redibujada."""
    w, H = 760, 124
    h = Hoja(1216, 200, w, H, "#2c2f37")
    # marco antiguo a la izquierda, con fondo dorado
    fr = [(18, 52), (32, 36), (62, 38), (84, 30), (106, 38), (136, 36), (150, 52), (146, 66), (150, 80), (136, 96), (106, 94), (84, 102), (62, 94), (32, 96), (18, 80), (22, 66)]
    h.poly(fr, "#a98d4c", "#15161a", 5); h.poly([(84 + (x - 84) * 0.9, 66 + (y - 66) * 0.86) for x, y in fr], "#c2a65e", "#e2cf94", 1.6)
    rnd = random.Random(4)
    for i in range(26):
        x = 34 + i * 4
        h.line([(x, 50 + rnd.random() * 8), (x + 3, 84 - rnd.random() * 8)], "#8e7238" if i % 2 else "#dcc684", 1.5)
    h.text(362, 50, "VICTORIA", "PERTILI.TTF", 384, 56, "#f4f2ea", track=0.05)
    h.text(362, 50, "VICTORIA", "PERTILI.TTF", 386, 57, "#f4f2ea", track=0.05)
    h.text(362, 101, "PANIFICACIÓN", "GOTHICB.TTF", 250, 19, "#e6e4dc", track=0.12)
    # espigas y panes sobre madera
    x0 = 585
    h.d.rectangle((*h.t([(x0, 0)])[0], *h.t([(w, H)])[0]), fill="#a9874a")
    for i in range(20):
        x = x0 + i * 9
        h.line([(x, 0), (x, H)], "#94733a" if i % 2 else "#b9975a", 1.6)
    for i in range(19):                      # haz de trigo: tallo y granos, abierto hacia abajo a la izquierda
        a = math.radians(172 - i * 3.1 + rnd.random() * 3)
        ox, oy = 716 - i * 0.6, 6 + i * 1.4
        L = 100 + rnd.random() * 20
        tip = (ox + math.cos(a) * L, oy + math.sin(a) * L)
        h.line([(ox, oy), tip], "#d8bd7a", 1.7)
        for j in range(8):
            t = 0.5 + j * 0.068
            px, py = ox + (tip[0] - ox) * t, oy + (tip[1] - oy) * t
            for s in (-1, 1):
                h.oval(px + s * 1.6 * math.sin(a), py - s * 2.2 * math.cos(a), 4.0, 1.7, "#f0dcA0" if (i + j) % 3 else "#c99f4e", rot=math.degrees(a) + s * 24)
    h.poly([(640, 74), (676, 92), (706, 124), (670, 124)], "#efe6d0", "#cdbf9c", 1, False)
    for (ax, ay), (bx, by), r in (((762, 2), (690, 66), 17), ((772, 44), (704, 112), 18)):   # dos panes largos
        n, L = math.degrees(math.atan2(by - ay, bx - ax)), math.hypot(bx - ax, by - ay) / 2
        cx, cy = (ax + bx) / 2, (ay + by) / 2
        h.oval(cx, cy + 2, L + 4, r + 1, "#7d5524", rot=n); h.oval(cx, cy, L + 3, r, "#d79a4b", rot=n); h.oval(cx - 3, cy - 4, L - 3, r * 0.62, "#ecc07a", rot=n)
        for k in (-0.6, -0.2, 0.2, 0.6):     # cortes
            c, s = math.cos(math.radians(n)), math.sin(math.radians(n))
            px, py = cx + c * L * k, cy + s * L * k
            h.line([(px - 7, py - 9), (px + 1, py - 1), (px + 5, py + 8)], "#fbe7bd", 3.2)
    h.line([(x0, 0), (x0, H)], "#1d1f24", 2, False)
    return h.out()


def gallo(h, x, y, k):
    """Gallito del cartel, centrado abajo en x, y."""
    p = lambda q: [(x + a * k, y + b * k) for a, b in q]
    red, lin = "#d8322c", "#6a6f78"
    h.poly(p([(-14, -88), (-23, -100), (-17, -112), (-8, -108), (-5, -122), (7, -116), (13, -125), (20, -112), (29, -112), (28, -99), (32, -90), (20, -82), (0, -80)]), red, "#9a1f1c", 1.0 * k)     # cresta
    h.poly(p([(-46, 0), (-50, -22), (-36, -42), (-18, -50), (-19, -72), (-9, -90), (8, -95), (22, -88), (27, -72), (24, -56), (30, -48), (46, -36), (50, -14), (47, 0)]), "#fbfbf8", lin, 1.5 * k)   # cuerpo
    for q in ([(-40, -10), (-30, -22), (-24, -12)], [(-30, -22), (-20, -30), (-14, -20)], [(-14, -12), (-4, -22), (4, -12)], [(30, -14), (36, -26), (44, -16)], [(10, -8), (18, -18), (27, -8)]):
        h.line(p(q), "#9aa3b0", 1.5 * k)
    h.poly(p([(14, -54), (23, -55), (26, -42), (20, -31), (12, -36), (9, -46)]), red, "#9a1f1c", 0.9 * k)                                                             # barbilla
    h.poly(p([(16, -76), (30, -72), (40, -62), (31, -57), (17, -56), (12, -65)]), "#f0a02a", "#a86410", 1.0 * k); h.line(p([(17, -65), (28, -64), (38, -62)]), "#a86410", 1.2 * k)   # pico
    h.oval(x + 7 * k, y - 78 * k, 5.2 * k, 6.4 * k, "#ffffff", "#2b2b2e", 1.0 * k); h.oval(x + 9 * k, y - 77 * k, 2.6 * k, 3.6 * k, "#1c1c1f")
    h.line(p([(-1, -88), (6, -90), (14, -87)]), "#2b2b2e", 1.8 * k)


def pollo():
    """Cartel de ¡Qué Pollo!: ola roja sobre amarillo, gallito en su arco, letras con filete."""
    w, H = 760, 182
    yel, red = "#f3dc2a", "#da2a2c"
    h = Hoja(1024, 245, w, H, yel)
    wave = curve([(118, -6), (166, 10), (196, 44), (222, 82), (262, 108), (330, 124), (420, 131), (540, 134), (660, 136), (770, 137)], False)
    h.d.polygon(h.t(wave + [(770, -10), (118, -10)]), fill=red)
    arc = lambda r, b: [(130 + r * math.cos(math.radians(a)), 104 - r * 0.92 * math.sin(math.radians(a))) for a in range(180, -1, -6)][::1] + [(130 + r, b), (130 - r, b)]
    h.poly(arc(98, 164), "#d2262a", None, 0, False); h.poly(arc(83, 151), yel, None, 0, False)
    gallo(h, 130, 151, 1.03)
    for k in range(3):                       # rayitas sueltas
        h.line([(56, 94 + k * 9), (61, 91 + k * 9), (66, 94 + k * 9), (71, 91 + k * 9)], "#7d7420", 1.3)
        h.line([(268, 134 + k * 8), (276, 130 + k * 8), (284, 134 + k * 8), (292, 130 + k * 8), (300, 134 + k * 8)], "#7d7420", 1.5)
    h.text(502, 50, "¡QUÉ POLLO!", "BRLNSDB.TTF", 400, 42, "#f8e23a", "#da2a2c", track=0.03)
    h.text(502, 98, "POLLERÍA LA COSTANERA", "GOTHICB.TTF", 404, 18, "#ffffff", track=0.09)
    h.text(420, 157, "PEDIDOS AL", "GOTHICB.TTF", 134, 12, "#3b3a1c", track=0.12)
    h.oval(505, 157, 9, 9, None, "#3b3a1c", 1.8); h.line([(501, 153), (503, 159), (509, 161)], "#3b3a1c", 2)
    h.text(616, 157, "351 232 24 27", "GOTHICB.TTF", 190, 17, "#3b3a1c", track=0.06)
    return h.out()


def pirata():
    """El pirata del mural (coordenadas tomadas a ojo de la foto ampliada, 760 × 740)."""
    h = Hoja(512, 498, 760, 740)
    k, skin, hi, wh = "#17181b", "#a8702c", "#c08a40", "#e9e9e6"
    O = 5
    # barba y pelo
    h.poly([(262, 330), (258, 440), (252, 520), (240, 610), (262, 690), (280, 745), (612, 745), (606, 640), (612, 560), (596, 500), (560, 470), (420, 440), (320, 400)], k)
    # cara
    h.poly([(282, 245), (330, 205), (450, 196), (560, 192), (574, 230), (572, 330), (574, 375), (556, 440), (552, 520), (558, 580), (540, 650), (496, 684), (438, 676), (392, 630), (352, 560), (330, 480), (304, 420), (278, 350)], skin, k, O)
    h.shade(330, 260, 40, 60, hi, 0.6); h.shade(480, 640, 60, 26, "#7d5018", 0.7); h.shade(310, 380, 22, 60, "#7d5018", 0.6)
    # oreja y aro
    h.poly([(196, 380), (218, 366), (248, 376), (260, 420), (250, 470), (232, 484), (212, 460), (200, 424)], skin, k, O); h.line([(216, 396), (238, 400), (240, 440), (226, 452)], "#6b4312", 5)
    h.oval(224, 500, 31, 42, None, k, 11); h.oval(224, 500, 31, 42, None, wh, 5)
    # sombrero
    h.poly([(48, 170), (62, 120), (92, 78), (98, 28), (116, 4), (300, -20), (560, -20), (640, 4), (650, 50), (662, 74), (690, 6), (706, 34), (698, 120), (668, 186), (616, 206), (560, 188), (430, 200), (330, 218), (280, 240), (214, 214), (150, 196), (90, 200)], k)
    h.poly([(116, 24), (138, 18), (142, 50), (128, 94), (110, 112), (102, 84)], "#5d86b4"); h.poly([(640, 6), (664, 2), (664, 52), (654, 66), (644, 40)], "#5d86b4")
    # calavera y tibias
    for a, b in (((306, 78), (432, 164)), ((432, 56), (336, 178))):
        h.line([a, b], wh, 15, False)
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy)
        for (x, y) in (a, b):
            for s in (-1, 1):
                h.oval(x - dy / n * 9 * s, y + dx / n * 9 * s, 10, 10, wh)
    h.oval(362, 46, 46, 42, wh, k, 4); h.poly([(338, 74), (386, 74), (384, 106), (362, 112), (340, 106)], wh, k, 3); h.oval(362, 66, 38, 24, wh)
    h.oval(345, 46, 11, 13, k); h.oval(381, 44, 11, 13, k); h.poly([(362, 60), (369, 74), (355, 74)], k, None, 0, False)
    for x in (350, 362, 374):
        h.line([(x, 88), (x, 106)], k, 3, False)
    # hueso (fémur) apoyado en el sombrero, con la mano que lo agarra
    h.poly([(158, 366), (194, 374), (168, 512), (128, 500)], wh, k, O, False)
    h.poly([(74, 280), (68, 232), (92, 196), (130, 196), (166, 226), (190, 266), (234, 252), (276, 276), (284, 318), (260, 362), (214, 368), (168, 346), (118, 338), (88, 316)], wh, k, O + 1)
    h.shade(128, 296, 40, 16, "#6e6e70", 0.7); h.shade(222, 330, 36, 18, "#6e6e70", 0.7); h.shade(158, 262, 22, 14, "#8a8a8c", 0.5)
    h.poly([(64, 570), (104, 560), (148, 588), (136, 626), (96, 650), (52, 682), (54, 640), (66, 612)], wh, k, O)
    for x, y, rx, ry, r in ((112, 566, 48, 24, 18), (128, 530, 52, 25, 20), (146, 494, 36, 21, 14)):
        h.oval(x, y, rx, ry, wh, k, O, r); h.shade(x + 6, y + 9, rx * 0.6, 6, "#8a8a8c", 0.6)
    # ojo, ceja y parche
    h.oval(380, 320, 38, 58, wh, k, O, 8); h.oval(394, 328, 20, 36, "#1f4a4a", None, 0, 6); h.oval(397, 332, 11, 23, k, None, 0, 6); h.oval(389, 308, 6, 9, "#ffffff")
    h.poly([(306, 296), (322, 250), (362, 226), (404, 230), (434, 256), (426, 270), (388, 254), (350, 262), (326, 286)], k)
    h.line([(440, 196), (458, 230), (482, 262)], k, 7); h.line([(500, 232), (528, 218), (562, 226)], k, 9)
    h.poly([(464, 268), (482, 250), (530, 248), (574, 252), (577, 372), (548, 372), (502, 350), (470, 312)], k)
    # nariz
    h.poly([(412, 392), (416, 368), (452, 352), (500, 354), (546, 372), (590, 394), (612, 424), (600, 456), (570, 462), (534, 446), (492, 424), (450, 424), (424, 414)], skin)
    h.line([(502, 352), (546, 370), (592, 394), (613, 424), (600, 456), (570, 462)], k, O); h.shade(576, 420, 24, 14, "#d3a05a", 0.9); h.line([(414, 372), (408, 396), (424, 414), (440, 412)], k, 5)
    # bigote
    h.poly([(330, 412), (352, 448), (388, 458), (430, 438), (478, 420), (520, 440), (566, 462), (612, 458), (640, 436), (657, 402), (654, 460), (632, 504), (590, 524), (540, 510), (478, 496), (430, 516), (388, 518), (352, 484)], k)
    # boca: dientes y lengua
    h.poly([(408, 508), (470, 500), (532, 502), (544, 560), (532, 624), (492, 656), (450, 636), (422, 584)], k)
    h.poly([(420, 508), (474, 502), (522, 502), (520, 538), (470, 546), (430, 542)], "#f4f3ec", None, 0, False)
    for x in (446, 472, 498):
        h.line([(x, 504), (x + 1, 542)], "#b9b8b0", 2, False)
    h.poly([(430, 556), (470, 562), (524, 552), (526, 600), (508, 636), (484, 644), (456, 620), (436, 588)], "#cf4a48"); h.line([(478, 566), (482, 590), (480, 610)], "#7e1f22", 6); h.shade(504, 588, 12, 24, "#ec8a84", 0.8)
    # punta de hueso detrás de la oreja derecha
    h.poly([(577, 240), (602, 248), (636, 230), (630, 284), (604, 300), (580, 316)], wh, k, O); h.shade(598, 276, 14, 16, "#8a8a8c", 0.5)
    return h.out()


def belgrano():
    """Emblema redondo del mural: aros claros y C A B entrelazadas. En la foto está gastado: el monograma es lo que se adivina."""
    h = Hoja(256, 256, 200, 200)
    sky, k, wh = "#6fa6cf", "#17181b", "#eef1f2"
    h.oval(100, 100, 98, 98, k); h.oval(100, 100, 94, 94, wh); h.oval(100, 100, 84, 84, k); h.oval(100, 100, 80, 80, sky)
    h.d.arc((*h.t([(42, 40)])[0], *h.t([(162, 160)])[0]), 48, 312, fill=wh, width=int(15 * h.k[0]))
    h.text(92, 101, "A", "ROCKB.TTF", 74, 92, k); h.text(122, 101, "B", "ROCKB.TTF", 46, 66, wh)
    h.line([(46, 160), (100, 176), (154, 160)], wh, 4)
    return h.out()


def main(out: Path = OUT):
    import carteles_barrio  # noqa: F401  (cada módulo registra sus carteles)
    import carteles_carmen  # noqa: F401
    import carteles_centro  # noqa: F401
    import carteles_goycochea  # noqa: F401
    import carteles_goycoechea_sur  # noqa: F401
    import carteles_rio  # noqa: F401
    import carteles_saenz  # noqa: F401
    from carteles_base import SIGNS
    ims = {"victoria": victoria(), "pollo": pollo(), "vp": vp(), "pirata": pirata(), "belgrano": belgrano(), **{n: f() for n, f in SIGNS.items()}}
    x = y = row = 0
    place = []
    for name, im in sorted(ims.items(), key=lambda t: (-t[1].height, t[0])):         # estantes, del más alto al más bajo
        w, h = im.width + 2 * PAD, im.height + 2 * PAD
        if x + w > WIDTH:
            x, y, row = 0, y + row, 0
        place.append((name, im, x, y)); x += w; row = max(row, h)
    size = (WIDTH, math.ceil((y + row) / 256) * 256)
    sheet, rect = Image.new("RGBA", size, (0, 0, 0, 0)), {}
    for name, im, x, y in place:
        # el color se estira hacia lo transparente para que no aparezcan bordes negros al achicar
        big = im.resize((im.width + 2 * PAD, im.height + 2 * PAD)).convert("RGBA")
        solid = im.getchannel("A").getextrema()[0] > 250
        a = big.getchannel("A") if solid else Image.new("L", big.size, 0)
        rgb = bleed(im)
        base = rgb.resize(big.size); base.paste(rgb, (PAD, PAD)); a.paste(im.getchannel("A"), (PAD, PAD))
        base.putalpha(a)
        sheet.paste(base, (x, y)); rect[name] = [x + PAD, y + PAD, im.width, im.height]
    sheet.save(out / "carteles.png", optimize=True)
    (out / "carteles.json").write_text(json.dumps({"size": size, "rects": dict(sorted(rect.items()))}, separators=(",", ":")).replace("],", "],\n") + "\n", encoding="utf-8")
    print(len(rect), "carteles,", size)


def bleed(im):
    """RGB con el color de las letras corrido hacia lo transparente."""
    src = Image.new("RGBA", im.size, (0, 0, 0, 0)); src.alpha_composite(im)
    acc = im.convert("RGBa")
    for r in (2, 6, 24):
        low = acc.filter(ImageFilter.GaussianBlur(r)).convert("RGBA")
        solid = Image.new("RGBA", im.size); solid.paste(low); base = solid.convert("RGB")
        m = src.getchannel("A").point(lambda v: 255 if v > 3 else 0)
        n = low.getchannel("A").point(lambda v: 255 if v > 3 else 0)
        new = Image.new("RGBA", im.size, (0, 0, 0, 0)); new.paste(base, (0, 0), n); new.paste(src.convert("RGB"), (0, 0), m)
        new.putalpha(ImageChops.lighter(m, n)); src = new
    return src.convert("RGB")


if __name__ == "__main__":
    import sys
    sys.modules["carteles"] = sys.modules["__main__"]
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT)
