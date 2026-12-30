"""Carteles de Río de Janeiro, Hipólito Yrigoyen, las rotondas y el VAS, dibujados mirando las fotos del usuario."""
from __future__ import annotations

import math
import random

from PIL import Image, ImageChops, ImageDraw

from carteles import curve
from carteles_base import F, K, WH, Cartel, coca, hp, insta, pepsi, sign, whats

# ---------------------------------------------------------------- Río de Janeiro


@sign("newfly", 740, 95, "#da4438")
def _(h):
    h.tx(70, 47, "newfly", "round", 22, "#f0b6ae", w=88); h.tx(300, 45, "newfly", "round", 42, WH, w=236); h.line([(432, 18), (432, 76)], WH, 2, False); h.tx(446, 34, "LIFESTYLE", "lato", 14, WH, al="l", w=120); h.tx(446, 58, "JOURNEY", "lato", 14, WH, al="l", w=104)


@sign("dejate_volar", 320, 175)
def _(h):
    h.oval(84, 84, 82, 82, "#1b62b4")
    for i in range(9):
        a = math.radians(196 + i * 20)
        h.pl([(84 + 78 * math.cos(a), 84 + 78 * math.sin(a), 2), (84 + 52 * math.cos(a + 0.3), 78 + 46 * math.sin(a + 0.3), 9), (84 + 26 * math.cos(a + 0.7), 70 + 20 * math.sin(a + 0.7), 3)], ("#5fa4e0", "#cfe6f6", "#2f7ccb")[i % 3])
    h.pl([(44, 96, 5), (72, 104, 9), (104, 100, 10), (136, 88, 4)], "#141a26"); h.oval(94, 84, 8, 9, "#c98a62"); h.pl([(92, 92, 9), (78, 102, 7), (60, 98, 4)], "#c98a62")
    h.rect(74, 112, 318, 168, "#e0503c", 28); h.tx(202, 140, "DEJATE VOLAR", "lato", 17, WH, w=182)


@sign("kalma_poster", 180, 220, "#f3dcdc")
def _(h): h.tx(90, 78, "KALMA", "pertl", 36, "#d2463c", w=140); h.tx(90, 136, "INNATA", "pertl", 36, "#d2463c", w=140)


@sign("kalma", 270, 36)
def _(h): h.tx(135, 18, "KALMA  INNATA", "pertl", 28, "#d2463c", w=262)


@sign("alma_pueblo", 270, 50)
def _(h): h.tx(135, 25, "ALMA DE PUEBLO", "slab", 24, WH, w=262)


@sign("sietesentidos", 460, 110)
def _(h): h.tx(272, 58, "sentidos", "geobi", 62, "#e8e9ea", w=366, ln="#e8e9ea", lw=4.4); h.tx(272, 58, "sentidos", "geobi", 62, "#43474b", w=362); h.tx(56, 56, "7", "geobi", 98, "#43474b", w=84, ln="#e8e9ea", lw=3)


@sign("dimanche", 440, 110)
def _(h): h.tx(220, 55, "Dimanche", "round", 58, WH, w=420)


@sign("panaderia", 400, 110)
def _(h):
    h.tx(150, 55, "Panadería", "tre", 50, WH, w=280)
    h.stroke(h.t([(352 + r * math.cos(a), 52 + r * math.sin(a)) for a, r in ((0.3 * i, 30 - i * 1.2) for i in range(22))]), WH, 5); h.line([(326, 82), (372, 84), (390, 66), (386, 50)], WH, 5); h.oval(388, 46, 4, 4, WH)


@sign("pelu", 160, 60)
def _(h): h.tx(80, 30, "PELU", "blk", 40, "#3a3c40", w=150)


@sign("bertoldi", 320, 84)
def _(h): h.tx(160, 46, "bertoldi", "bau", 58, "#3b3d40", w=310)


@sign("formaggio", 420, 84)
def _(h):
    r = "#d8303a"; h.line([(8, 78), (44, 10), (82, 76)], r, 9, False); h.line([(30, 60), (56, 46), (60, 76), (38, 76)], r, 7, False)
    h.tx(262, 32, "FORMAGGIO", "slabx", 38, r, w=300); h.tx(272, 68, "PASTAS ARTESANALES", "arial", 11, "#55585b", w=200)


@sign("dorada", 200, 40)
def _(h): h.tx(100, 20, "DORADA", "slab", 28, "#4a423a", w=190, tr=0.1)


@sign("inmobiliaria", 480, 90, "#1d1d1f")
def _(h): h.tx(240, 27, "Inmobiliaria", "slab", 27, WH, w=330, tr=0.1); h.tx(240, 66, "Estudio Jurídico", "slab", 26, WH, w=390)


@sign("atrio", 170, 90)
def _(h):
    h.tx(110, 62, "ATRIO", "pertl", 24, WH, w=104); h.poly([(10, 40), (30, 26), (50, 40)], WH, smooth=False); h.rect(8, 74, 52, 79, WH)
    for x in (14, 26, 38):
        h.rect(x, 44, x + 7, 71, WH)


@sign("odontologico", 420, 74)
def _(h):
    for y, t, w in ((20, "CONSULTORIO", 330), (54, "ODONTOLÓGICO", 380)):
        h.tx(210, y, t, "goth", 24, "#f0f0ee", w=w, ln="#55595d", lw=2.6)


@sign("maggma", 150, 30)
def _(h): h.tx(75, 15, "MAGGMA", "copl", 20, "#3b3d40", w=142, ln="#3b3d40", lw=0.5)


@sign("led_movil", 780, 160, "#c73a63")
def _(h):
    h.tx(200, 40, "PUBLICIDAD", "blk", 26, WH, w=230); h.tx(200, 78, "LED MÓVIL", "blk", 26, WH, w=200); h.line([(90, 104), (300, 104)], "#f0a6bd", 3)
    h.poly([(430, 160), (520, 50), (690, 30), (760, 60), (780, 160)], "#9c2349"); h.poly([(470, 140), (490, 84), (650, 58), (720, 74), (742, 132)], "#24305e", smooth=False); h.poly([(496, 122), (508, 92), (640, 72), (654, 104)], "#4f9fe0", smooth=False)
    for x in (520, 690):
        h.oval(x, 138, 20, 20, K); h.oval(x, 138, 9, 9, "#8c9096")


@sign("led_pantallas", 620, 160, "#c73a63")
def _(h):
    h.tx(210, 38, "CIRCUITO DE", "blk", 22, WH, w=220); h.tx(210, 70, "PANTALLAS LED", "blk", 22, WH, w=250); h.tx(200, 122, "PUBLICITÁ ACÁ", "blk", 14, "#f5c3d2", w=190)
    h.rect(400, 34, 580, 124, "#24305e", 5); h.rect(410, 44, 570, 114, "#4f9fe0"); h.poly([(410, 114), (470, 70), (510, 96), (540, 80), (570, 114)], "#e05a8a", smooth=False); h.rect(484, 124, 496, 160, "#24305e")


def hoja_(h, x, y, k, col, rot, tipo=0):
    m = h.map(x, y, k, 0, 0, rot)
    h.line(m([(0, 40), (0, -34)]), col, 2 * k)
    for i in range(6):
        t = 28 - i * 11
        for s in (-1, 1):
            if tipo:
                h.poly(m([(0, t), (s * (26 - i * 2), t - 14), (s * (22 - i * 2), t - 22), (0, t - 8)]), col)
            else:
                h.pl(m([(0, t, 2), (s * (14 - i), t - 10, 5), (s * (26 - i * 2.4), t - 22, 1.5)]), col)


@sign("teppan_panel", 300, 250, "#1c2024")
def _(h):
    g, v, o = "#8f9592", "#5f7f6a", "#e0913a"
    for x, y, k, c, r, t in ((50, 34, 0.8, g, 24, 0), (116, 26, 0.7, v, -20, 1), (200, 38, 1.0, o, 14, 1), (270, 60, 0.9, v, -34, 0), (34, 206, 1.0, g, 30, 1), (104, 220, 0.9, v, -16, 0), (176, 214, 0.9, g, 14, 1), (250, 206, 1.0, "#c8452e", -22, 1)):
        hoja_(h, x, y, k, c, r, t)
    h.tx(92, 122, "TEPPANYAKI", "lato", 14, WH, w=108); h.tx(92, 144, "-SUSHI-", "lator", 9, WH); h.line([(160, 98), (160, 156)], "#6c7072", 1.2, False)
    h.oval(214, 126, 31, 31, WH); h.oval(214, 126, 27, 27, None, "#1c2024", 1); h.tx(214, 127, "10", "lato", 22, "#1c2024"); h.tx(214, 107, "RESTO", "lato", 4.5, "#1c2024"); h.tx(214, 146, "AÑOS", "lato", 4.5, "#1c2024")


@sign("teppanyaki", 480, 50)
def _(h): h.tx(240, 25, "TEPPANYAKI SUSHI", "lato", 32, WH, w=468, tr=0.05)


@sign("sexshop", 480, 100, "#2b2c30")
def _(h): h.tx(240, 50, "SEX SHOP", "stencil", 46, "#d5303c", w=360)


@sign("formas", 260, 260)
def _(h):
    h.oval(130, 130, 128, 128, "#d8b83a"); h.oval(129, 127, 127, 126, "#3fa365"); h.tx(92, 92, "for", "frankc", 58, K, w=92); h.tx(166, 122, "mas", "frankc", 58, WH, w=116); h.tx(134, 168, "equipamiento", "frankc", 21, "#cfe9d6", w=196)


@sign("odonto_allende", 450, 90)
def _(h):
    for y, t, c, w in ((26, "ODONTOLOGÍA ALLENDE", 34, 440), (68, "3543-689999", 25, 220)):
        h.tx(227, y + 2, t, "tre", c, "#7f8f98", w=w); h.tx(225, y, t, "tre", c, "#4e6e80", w=w)


@sign("odonto_poster", 280, 160, "#4c2f72")
def _(h):
    h.poly([(20, 16), (34, 12), (48, 16), (50, 32), (42, 52), (36, 38), (30, 52), (20, 34)], WH); h.tx(162, 28, "ODONTOLOGÍA SONIA PELLEGRINI", "gill", 11, WH, w=206)
    for i, w in enumerate((92, 104, 76, 112)):
        h.oval(18, 66 + i * 13, 2, 2, WH); h.line([(26, 66 + i * 13), (26 + w, 66 + i * 13)], "#cfc2e6", 3)
    whats(h, 24, 138, 9); h.tx(40, 138, "3543 689 999", "gill", 13, WH, al="l", w=100)
    for x, y, r, hair, sk in ((204, 96, 21, "#3a261d", "#dba182"), (244, 84, 22, "#6b4427", "#e3b090"), (226, 128, 18, "#5a3a24", "#e3b090")):
        h.oval(x, y - 5, r * 1.12, r * 1.15, hair); h.oval(x, y + 2, r * 0.82, r, sk); h.line([(x - r * 0.4, y + r * 0.4), (x, y + r * 0.58), (x + r * 0.4, y + r * 0.4)], WH, 3); h.oval(x - r * 0.3, y - 2, 1.6, 2, K); h.oval(x + r * 0.3, y - 2, 1.6, 2, K)


@sign("proplan", 320, 170)
def _(h):
    w = "#e9e9e6"; h.pl([(14, 66, 1), (90, 34, 5), (160, 8, 7), (230, 34, 5), (306, 66, 1)], w); h.rect(76, 70, 108, 100, w)
    for i in range(16):
        h.rect(78 + (i % 4) * 7.4, 72 + i // 4 * 7, 81.6 + (i % 4) * 7.4, 75 + i // 4 * 7, "#2b2c30")
    h.tx(178, 85, "PURINA", "pert", 24, w, w=128); h.tx(160, 136, "PRO PLAN", "pert", 40, w, w=300)


@sign("vete_unidog", 470, 190)
def _(h):
    w = "#d9dcda"; h.tx(130, 20, "VETERINARIA", "gill", 24, w, w=230)
    h.poly([(118 + (62 if i % 2 else 44) * math.cos(math.tau * i / 26), 104 + (62 if i % 2 else 44) * math.sin(math.tau * i / 26)) for i in range(26)], w, smooth=False)
    h.tx(112, 168, "unidog", "round", 34, w, w=170, ln="#2f3236", lw=4); h.rect(218, 126, 276, 180, "#e0704a"); h.oval(247, 154, 12, 10, "#a8462a")
    for x, y in ((233, 140), (242, 135), (252, 135), (261, 140)):
        h.oval(x, y, 4, 5, "#a8462a")
    # perro sentado
    m = h.map(400, 100, 1.0)
    h.poly(m([(-30, 88), (-34, 30), (-24, -6), (14, -8), (30, 30), (34, 88)]), "#c9cbc6"); h.poly(m([(-28, -14), (-30, -52), (-8, -74), (16, -68), (28, -44), (24, -14), (0, 6)]), "#e4e5e0"); h.poly(m([(-28, -56), (-44, -40), (-44, -8), (-30, -10)]), "#8f918c"); h.poly(m([(24, -58), (42, -40), (42, -10), (26, -12)]), "#8f918c")
    h.oval(*m([(-11, -40)])[0], 4, 4.6, K); h.oval(*m([(12, -40)])[0], 4, 4.6, K); h.oval(*m([(0, -20)])[0], 7, 5, K); h.line(m([(-10, -8), (0, -12), (10, -8)]), K, 2); h.line(m([(-10, 88), (-8, 46)]), "#8f918c", 3); h.line(m([(12, 88), (10, 46)]), "#8f918c", 3)


@sign("vete_servicios", 310, 85, "#232427")
def _(h):
    for i, t in enumerate(("Consultorio Veterinario · Cirugías", "Peluquería Canina · Accesorios", "Medicamentos · Alimentos Balanceados")):
        h.tx(155, 16 + i * 18, t, "gillr", 10, "#dfe0dc", w=min(280, len(t) * 7.4))
    h.line([(20, 64), (290, 64)], "#8a8c8a", 0.8, False)


@sign("inmigrantes", 350, 90, "#2f2b27")
def _(h): h.tx(175, 45, "INMIGRANTES", "tw", 38, "#e3dcc8", w=300, tr=0.04)


def gula(h, x, y, w, seed=3, bg=K):
    """Letras gordas de GULAMBRE, una por una, con contorno negro."""
    s, k = "GULAMBRE", w / 100
    ws, H = (16, 13, 10, 13, 17, 12, 12, 12), (29, 26, 25, 26, 25, 24, 23, 22)
    dy = (0, 0, 1, -2, 1, 2, 3, 3)
    for ln, col, ex in ((bg, bg, 4.0 * k), (None, "#f3a323", 0)):
        cx = x - w * 0.5
        for c, a, hh, b in zip(s, ws, H, dy):
            h.tx(cx + a * k * 0.5, y + b * k, c, "blk" if c == "E" else "berlb", hh * k * 0.86, col, w=a * k * 0.86, rot=(b * -1.5), ln=ln or "#f3a323", lw=ex or 0.7 * k)
            cx += a * k * 0.955
    if bg:
        cx = x - w * 0.5
        for c, a, hh, b in zip(s, ws, H, dy):
            h.pl([(cx + a * k * 0.22, y + (b - hh * 0.2) * k, 1.0 * k), (cx + a * k * 0.3, y + (b - hh * 0.33) * k, 1.6 * k)], "#ffe08a"); cx += a * k * 0.955


@sign("gulambre", 420, 120, "#1b1b1c")
def _(h): gula(h, 210, 58, 392)


@sign("gulambre_mural", 700, 330, "#2f6fb8", ppm=78)
def _(h):
    g = random.Random(2)
    h.poly([(0, 0), (250, 0), (190, 330), (0, 330)], "#7a2a5a"); h.poly([(520, 0), (700, 0), (700, 330), (600, 330)], "#24509a")
    for i in range(26):
        h.pl([(g.uniform(0, 700), g.uniform(0, 330), 2), (g.uniform(0, 700), g.uniform(0, 330), 14)], g.choice(["#8d3568", "#3a82cc", "#2a5fa8", "#93406e"])) if i < 8 else h.oval(g.uniform(0, 700), g.uniform(0, 330), 3, 3, "#dfe8f0")
    # papas y paquete rojo
    for i in range(9):
        m = h.map(26 + i * 11, 92 - abs(4 - i) * 5, 1, 0, 0, (i - 4) * 7)
        h.poly(m([(-7, 50), (-7, -56), (7, -56), (7, 50)]), "#f2c43c" if i % 2 else "#f8dc72", K, 2, False)
    h.poly([(4, 128), (134, 128), (118, 282), (18, 282)], "#c8242c", K, 4, False); h.rect(18, 168, 118, 226, K, 8); h.tx(68, 197, "McCain", "forte", 24, WH, w=84)
    # anteojos
    for x in (244, 330):
        h.oval(x, 66, 48, 38, "#46b04a", K, 5); h.oval(x, 68, 34, 25, "#6a3f9a", K, 3); h.pl([(x - 18, 60, 4), (x - 6, 52, 7)], "#c9a6e6")
    # hamburguesa
    h.poly([(130, 232), (146, 190), (220, 168), (330, 168), (404, 192), (424, 234), (280, 244)], "#d9893a", K, 5); h.pl([(170, 204, 4), (230, 186, 9), (300, 184, 4)], "#f0b866")
    for i in range(16):
        h.oval(g.uniform(180, 380), g.uniform(178, 216), 4, 2.6, "#fbe3ae", rot=g.uniform(-40, 40))
    h.poly([(120, 246), (150, 236), (400, 236), (436, 250), (410, 270), (376, 256), (340, 276), (300, 256), (260, 278), (220, 256), (180, 274), (150, 258)], "#58a83c", K, 4); h.rect(134, 262, 424, 290, "#5b2c18", 13, K, 4)
    h.poly([(150, 262), (240, 262), (200, 296)], "#f4bf2e", K, 3, False); h.poly([(270, 262), (370, 262), (322, 298)], "#f4bf2e", K, 3, False); h.rect(142, 292, 416, 324, "#d9893a", 14, K, 4)
    gula(h, 290, 126, 340)
    # rana de gorra con anteojos
    h.poly([(470, 330), (462, 280), (486, 240), (540, 222), (606, 232), (650, 268), (662, 330)], "#3f9a3e", K, 5); h.poly([(474, 226), (486, 178), (530, 156), (584, 168), (606, 210), (600, 232), (540, 214)], "#ee7a2c", K, 5); h.poly([(590, 218), (650, 214), (676, 236), (604, 240)], "#d95f1c", K, 4)
    h.rect(478, 240, 548, 274, "#2356a8", 10, K, 4); h.rect(560, 244, 628, 278, "#2356a8", 10, K, 4); h.line([(546, 254), (562, 256)], K, 6); h.pl([(488, 262, 3), (506, 248, 6)], "#b8d4f2"); h.pl([(572, 266, 3), (588, 252, 6)], "#b8d4f2"); h.line([(490, 304), (550, 318), (630, 300)], K, 5)
    # Pepsi viejo en su escudo
    pep(h, 590, 74, 200)


def pep(h, x, y, w):
    m = h.map(x, y, w / 200)
    sh = [(-96, -70), (0, -78), (96, -70), (92, 0), (70, 52), (0, 92), (-70, 52), (-92, 0)]
    h.poly(m(sh), "#f4f4f2", "#1b3f86", 5 * w / 200)
    h.poly(m([(-90, -66), (0, -73), (90, -66), (88, -26)] + curve([(88, -26), (40, -40), (0, -28), (-40, -18), (-88, -28)], False)), "#d8232e", smooth=False); h.poly(m(curve([(-76, 28), (-36, 38), (0, 28), (38, 18), (78, 28)], False) + [(64, 50), (0, 86), (-64, 50)]), "#1d4b9e", smooth=False)
    h.tx(x, y, "PEPSI", "blk", 34 * w / 200, "#1b3f86", w=w * 0.76)


@sign("pepsi_escudo", 130, 116)
def _(h): pep(h, 65, 53, 120)


@sign("estacionamiento", 250, 116, "#33667a")
def _(h): h.tx(125, 28, "ESTACIONAMIENTO", "erasd", 19, "#f0c33a", w=222); h.tx(125, 60, "PROPIO", "erasd", 19, "#f0c33a", w=92); h.tx(125, 92, "(A LA VUELTA, POR V. RODRÍGUEZ)", "erasd", 10.5, WH, w=218)


@sign("vinoteca", 260, 148, "#4a382c")
def _(h): h.tx(52, 58, "Buenos", "mistral", 17, "#d9c9ae", w=54, rot=5); h.tx(56, 84, "Juntos", "mistral", 17, "#d9c9ae", w=54, rot=5); h.tx(170, 72, "VINOTECA", "erasm", 26, "#d9c9ae", w=150, rot=4)


@sign("drinks", 560, 120)
def _(h):
    h.tx(180, 48, "DRINK'S", "imp", 80, "#8d9194", w=330); h.tx(177, 45, "DRINK'S", "imp", 80, WH, w=330); h.rect(12, 100, 346, 110, "#d8232e"); h.poly([(360, 8), (424, 8), (392, 44)], "#d8232e", smooth=False); h.poly([(374, 14), (410, 14), (392, 34)], "#2b2c30", smooth=False); h.line([(380, 22), (404, 22)], "#d8232e", 3, False)


@sign("cosecha", 470, 290, "#d3d3d6")
def _(h):
    h.tx(200, 42, "Cosecha", "timesi", 36, "#3a3a3d", w=190); h.tx(236, 92, "Especial", "timesi", 36, "#3a3a3d", w=190); h.pl([(100, 66, 1), (150, 74, 3), (210, 68, 1)], "#3a3a3d")
    h.poly([(214, 124), (242, 124), (242, 164), (258, 186), (260, 262), (196, 262), (198, 186), (214, 164)], "#eceded", smooth=False); h.rect(214, 120, 242, 134, "#b9babd"); h.rect(202, 204, 254, 240, "#c6c7ca"); h.tx(228, 222, "CHANDON", "times", 7, "#4a4a4d", w=44); h.line([(60, 276), (400, 276)], "#8c8c90", 3)


@sign("te_vas", 510, 290, "#5fb0ac")
def _(h):
    h.oval(110, 58, 52, 52, "#a8336b"); h.tx(110, 46, "PROMO", "blk", 13, WH); h.tx(110, 70, "2x1", "blk", 20, WH)
    for y, t, w in ((130, "Te Vas", 170), (196, "Sí o Sí!", 200)):
        h.tx(300, y, t, "script", 46, "#eef4f2", w=w, ln="#eef4f2", lw=1.6)
    h.pl([(210, 244, 1), (300, 236, 6), (400, 244, 1)], "#eef4f2")


@sign("colegio_ing", 1560, 66, "#f1f1ee", ppm=60)
def _(h):
    b = "#23589c"; h.stroke(h.t([(40, 52), (24, 50), (28, 22), (62, 16), (80, 18)]), "#7f8589", 10); h.line([(40, 52), (70, 50)], "#7f8589", 10, False); h.line([(94, 30), (88, 54)], b, 12, False); h.oval(98, 14, 7, 6, b)
    h.tx(842, 33, "COLEGIO DE INGENIEROS CIVILES DE CORDOBA-REGIONAL 11-SIERRAS CHICAS", "bahn", 38, b, w=1420)


@sign("glups", 160, 90)
def _(h): h.oval(80, 45, 79, 44, "#d8283a"); h.oval(80, 45, 74, 40, None, "#f1a0a8", 1.4); h.tx(80, 42, "glup's", "round", 32, WH, w=112)


@sign("barberia", 480, 100, "#27292c")
def _(h): h.tx(240, 50, "BARBERÍA", "goth", 34, WH, w=330, tr=0.1); [h.oval(x, y, 2, 2, "#8a8c8e") for x in (14, 466) for y in (14, 86)]


@sign("travel", 480, 105, "#d8332e")
def _(h):
    h.oval(62, 52, 25, 25, None, WH, 6); h.pl([(44, 56, 4), (62, 48, 7), (90, 44, 3)], WH); h.tx(100, 50, "travel services", "tre", 36, WH, al="l", w=346)


@sign("greed", 520, 105, "#1c1d1f")
def _(h):
    x, w = 90, "#eeeeec"
    for c in "GREED":
        q = {"G": [[(58, 0), (18, 0), (0, 18), (0, 42), (18, 60), (58, 60), (58, 30), (30, 30)]], "R": [[(0, 60), (0, 0), (44, 0), (56, 12), (56, 24), (44, 34), (18, 34)], [(30, 34), (58, 60)]], "E": [[(58, 0), (18, 0), (0, 16), (0, 44), (18, 60), (58, 60)], [(14, 30), (54, 30)]], "D": [[(0, 0), (38, 0), (58, 18), (58, 42), (38, 60), (0, 60), (0, 22)]]}[c]
        for p in q:
            h.stroke(h.t([(x + a, 14 + b) for a, b in p]), w, 11)
            h.stroke(h.t([(x + a, 14 + b) for a, b in p]), "#1c1d1f", 1.6)
        x += 72
    h.tx(262, 92, "INDUMENTARIA MASCULINA", "gothr", 8, w, w=220, tr=0.15)


def lata(h, x, y, k, rot):
    m = h.map(x, y, k, 0, 0, rot)
    h.poly(m([(-26, -56), (26, -56), (32, -46), (32, 48), (26, 56), (-26, 56), (-32, 48), (-32, -46)]), "#141a33", "#aab0b8", 2 * k, False); h.poly(m([(-26, -56), (26, -56), (32, -46), (-32, -46)]), "#c2c7cd", smooth=False)
    pepsi(h, *m([(0, -14)])[0], 22 * k, rot - 28); h.tx(*m([(0, 28)])[0], "pepsi", "round", 12 * k, WH, w=42 * k, rot=-rot); h.pl(m([(24, -40, 2), (25, 0, 3), (24, 44, 2)]), "#4a5a8c")


def monio(h, x, y, H, col=WH):
    h.poly(h.map(x, y, H / 86, 401, 1625)([(343, 1582), (343, 1668), (375, 1652), (375, 1622), (428, 1652), (460, 1668), (460, 1582), (428, 1598), (428, 1630), (375, 1600)]), col, smooth=False)


@sign("nahuel", 900, 105, "#222326", ppm=72)
def _(h):
    lata(h, 96, 58, 0.92, -14); monio(h, 270, 52, 62); h.tx(462, 40, "NAH", "eras", 36, WH, w=108); h.tx(536, 40, "U", "eras", 36, "#e2b04c", w=32); h.tx(588, 40, "EL", "eras", 36, WH, w=60); h.tx(530, 78, "DRUGSTORE", "eras", 16, "#e2b04c", w=176); pepsi(h, 716, 42, 20); h.tx(746, 42, "pepsi", "round", 24, WH, al="l", w=84); insta(h, 700, 84, 6); h.tx(714, 84, "nahuel.drugstore", "gillr", 10, WH, al="l")


@sign("encantados", 700, 105, "#ecebe9")
def _(h):
    h.tx(370, 48, "Encantados", "harl", 36, "#e06a9c", w=250, ln=WH, lw=3); h.pl([(250, 80, 1), (360, 74, 5), (490, 80, 1)], "#f0a6c4"); h.oval(236, 30, 9, 9, "#f0a6c4"); h.tx(370, 94, "@encantados.regaleria", "gillr", 6, "#8a7a80")


@sign("pepsi_lata", 560, 105, "#1d1e24")
def _(h): h.rect(0, 0, 90, 105, "#efeeec"); lata(h, 190, 54, 0.92, -38); pepsi(h, 340, 52, 26); h.tx(380, 52, "pepsi", "round", 32, WH, al="l", w=116)


@sign("sexshop_yuxa", 520, 96, "#2c2f36")
def _(h):
    h.oval(60, 48, 46, 46, "#e6e2e4"); h.oval(60, 48, 41, 41, "#d23a6e"); h.pl([(36, 40, 2), (50, 34, 9), (60, 38, 7), (70, 34, 9), (84, 40, 2)], WH); h.pl([(38, 42, 2), (60, 52, 10), (82, 42, 2)], WH); h.tx(60, 70, "YUXA", "blk", 10, WH); h.tx(306, 46, "SEXSHOP", "bahn", 44, "#d23a6e", w=360, tr=0.1, ln="#d23a6e", lw=1.4)


@sign("barber_pixis", 520, 170, "#22252c")
def _(h):
    h.tx(80, 14, "OPEN", "arial", 10, "#d8323a"); h.tx(240, 56, "BARBER", "eras", 46, WH, w=380); h.rect(14, 92, 506, 94, "#5a5f68"); h.tx(228, 130, "BARBER PIXIS", "slabc", 44, "#d9dbe0", w=344, ln="#22252c", lw=0); h.pl([(430, 122, 3), (466, 108, 5), (490, 112, 2)], "#d9dbe0"); h.pl([(430, 140, 3), (464, 146, 5), (492, 138, 2)], "#d9dbe0")


@sign("tattoo", 500, 90, "#25345c")
def _(h): h.tx(250, 45, "TATTOO", "slab", 38, WH, w=290, tr=0.05)


@sign("monte", 540, 290, "#efe9dc")
def _(h):
    d = "#1f4f3a"; h.tx(262, 116, "MONTE", "twcb", 118, d, w=400, ln=d, lw=2.4); h.rect(66, 92, 460, 97, "#efe9dc"); h.tx(270, 226, "GROW SHOP", "tw", 28, d, w=256, tr=0.12)
    for x in (12, 528):
        h.oval(x, 12, 4, 4, "#a9a498")


@sign("monte_franja", 380, 100, "#2c7a48")
def _(h): h.tx(140, 50, "MONTE", "twcb", 56, WH, w=210, ln=WH, lw=1); h.tx(304, 50, "CENTRO DE CULTIVO", "goth", 8, WH, w=110)


@sign("growshop", 340, 80)
def _(h): h.oval(40, 40, 34, 34, "#1f5a44"); h.tx(40, 40, "M", "twcb", 38, WH, w=30, ln=WH, lw=1); h.tx(212, 40, "GROW SHOP", "eras", 26, "#e0c878", w=240, sl=8)


@sign("cabritos", 460, 130)
def _(h):
    h.tx(108, 58, "Los", "edw", 66, WH, w=180, ln=WH, lw=2.2); h.tx(316, 66, "Cabritos", "edw", 66, WH, w=280, ln=WH, lw=2.2)


@sign("cabritos_vidrio", 340, 255)
def _(h):
    g = "#b99a45"; h.oval(170, 46, 150, 43, None, WH, 2.4); h.tx(118, 44, "Los", "edw", 24, WH, w=64, ln=WH, lw=0.9); h.tx(206, 47, "Cabritos", "edw", 24, WH, w=118, ln=WH, lw=0.9)
    h.poly([(36, 78), (62, 74), (62, 100), (36, 104), (48, 91)], WH, smooth=False); h.poly([(304, 78), (278, 74), (278, 100), (304, 104), (292, 91)], WH, smooth=False); h.rect(56, 72, 284, 96, WH); h.tx(170, 84, "MIS RECETAS", "blk", 12, "#55595c", w=126)
    h.tx(170, 122, "NOSOTROS HACEMOS", "blk", 14, WH, w=246); h.rect(44, 134, 296, 190, g); h.tx(170, 149, "LAS MEJORES", "blk", 14, WH, w=190); h.tx(170, 173, "PASTAS,", "blk", 24, WH, w=176); h.tx(170, 204, "VOS LAS HACES", "blk", 14, WH, w=220); h.rect(44, 216, 296, 255, g); h.tx(170, 236, "ÚNICAS", "blk", 26, WH, w=184)


@sign("vete_talab", 350, 110, "#232427")
def _(h): h.tx(175, 34, "VETERINARIA", "slabc", 36, WH, w=300); h.tx(175, 74, "TALABARTERÍA", "slabc", 25, WH, w=250)


@sign("zarpas", 190, 200, "#232427")
def _(h):
    w = "#e6e6e4"; h.oval(95, 100, 74, 92, None, "#9a90b8", 5); h.oval(95, 100, 66, 84, None, w, 2)
    h.line([(70, 84), (76, 52), (94, 34), (104, 40), (120, 62), (132, 78), (124, 90), (108, 84), (104, 104)], w, 4); h.line([(94, 34), (98, 22), (106, 40)], w, 4); h.oval(106, 58, 3, 3, w); h.line([(76, 52), (62, 70), (60, 96)], w, 4)
    h.tx(95, 124, "Zarpas", "forte", 34, w, w=122, rot=8, ln="#232427", lw=3); h.oval(120, 160, 9, 8, w); [h.oval(x, y, 3.4, 4.6, w) for x, y in ((108, 150), (116, 145), (125, 145), (133, 150))]


@sign("vete_lista", 150, 200, "#232427")
def _(h):
    for t, y in (("CLÍNICA DE PEQUEÑOS", 16), ("Y GRANDES ANIMALES", 28), ("FARMACIA EQUINA", 52), ("INDUMENTARIA", 76), ("ECUESTRE", 88), ("BALANCEADOS", 112), ("ACCESORIOS", 134), ("PET SHOP", 156)):
        h.tx(75, y, t, "slabc", 9, "#dcdcd8", w=min(132, len(t) * 7))
    h.line([(16, 172), (134, 172)], "#8a8c8a", 1, False)


# ---------------------------------------------------------------- Hipólito Yrigoyen

@sign("mixtura", 200, 200)
def _(h):
    w = "#d9dcd9"; h.oval(100, 100, 99, 99, w); h.oval(100, 100, 96, 96, "#1b1d20"); h.oval(100, 100, 92, 92, None, w, 1.4); h.oval(100, 100, 86, 86, None, w, 2.4)
    h.arc(100, 100, 70, "CAFETERÍA - COMEDOR", "lato", 12, w, tr=0.06); h.arc(100, 100, 70, "PANADERÍA", "lato", 12, w, 90, True, tr=0.06); h.tx(100, 98, "Mixtura", "brush", 34, w, w=144, rot=5, ln=w, lw=0.7)


@sign("gripp", 730, 100, "#f6f5f2")
def _(h):
    c = ("#e23b3b", "#f29a2e", "#f4d03a", "#5cb14a", "#3a8fd0", "#8a4aa8", "#e05a9a")
    for i in range(24):
        h.rect(i * 30.5, 0, i * 30.5 + 31, 6, c[i % 7]); h.rect(i * 30.5, 94, i * 30.5 + 31, 100, c[(i + 3) % 7])
    for i in range(10):
        a = math.tau * i / 10
        h.pl([(150 + 12 * math.cos(a), 48 + 10 * math.sin(a), 6), (150 + 26 * math.cos(a), 48 + 22 * math.sin(a), 12), (150 + 38 * math.cos(a + 0.2), 48 + 32 * math.sin(a + 0.2), 3)], c[i % 7])
    h.tx(400, 42, "GRIPP", "bern", 50, "#26262a", w=280); h.poly([(380, 72), (560, 68), (562, 86), (382, 88)], "#e0508a", smooth=False)


@sign("gimnasio", 1090, 116, "#232c47", ppm=60)
def _(h):
    w = "#d6dae2"; h.tx(545, 58, "GIMNASIO", "arial", 60, w, w=720, tr=0.35)
    for s in (0, 1):
        for i in range(5):
            q = [(150, 48 + i * 6, 6), (110, 40 + i * 9, 8), (64 + i * 12, 22 + i * 13, 2)]
            h.pl([(1090 - x if s else x, y, t) for x, y, t in q], "#8d97ad")
        h.oval(1090 - 152 if s else 152, 60, 11, 15, "#8d97ad")


@sign("eleven", 970, 130, "#20283c", ppm=60)
def _(h):
    g = random.Random(7)
    for r in range(5):
        for c in range(46):
            x, y = 14 + c * 21 + (r % 2) * 10.5, 14 + r * 18
            if r > 3 and c % 5 > 2:
                continue
            h.poly([(x + 9.4 * math.cos(math.pi / 6 + math.pi / 3 * i), y + 9.4 * math.sin(math.pi / 6 + math.pi / 3 * i)) for i in range(6)], "#d9683a" if g.random() < 0.28 else "#c3c6c6", smooth=False)
    for x in (120, 850):
        h.tx(x, 34, "ELEVEN", "ariali", 28, "#ee6a3a", w=176, ln="#20283c", lw=5); h.tx(x, 64, "FUNCTIONAL", "ariali", 11, WH, w=130, ln="#20283c", lw=4)


@sign("lavasec", 1030, 160, "#2b2e33", ppm=62)
def _(h):
    for i in range(14):
        h.rect(0, i * 11.6, 1030, i * 11.6 + 5, "#4a4e55")
    h.tx(513, 63, "LAVASEC", "arial", 72, "#15171a", w=540); h.tx(506, 58, "LAVASEC", "arial", 72, "#e6e7e5", w=540); h.rect(290, 122, 722, 142, "#24272b"); h.tx(506, 132, "LAVADERO FAMILIAR - ART. DE LIMPIEZA", "arial", 14, WH, w=420)


@sign("zetta", 340, 90)
def _(h): h.tx(173, 47, "zetta", "round", 62, "#a8303a", w=320); h.tx(169, 43, "zetta", "round", 62, "#e0505a", w=320)


@sign("disensa", 1180, 120, "#e2572f", ppm=60)
def _(h):
    def d(x, w, c=38):
        r = h.tx(x, 48, "disens", "goth", c, WH, w=w * 0.8, ln=WH, lw=1.0); a = x + r / 2 + c * 0.44
        h.oval(a, 56, c * 0.4, c * 0.4, "#f7cf3a"); h.oval(a, 56, c * 0.17, c * 0.17, "#e2572f"); h.rect(a + c * 0.24, 56 - c * 0.38, a + c * 0.4, 56 + c * 0.4, WH); h.tx(x + c * 0.4, 94, "TU RED DE CONSTRUCCIÓN", "goth", 9, WH, w=w)
    d(170, 230); d(1010, 180, 30); h.tx(600, 58, "La Villa", "cal", 38, WH, w=160)


@sign("echo", 800, 110, "#1d1e20", ppm=66)
def _(h):
    for i in range(4):
        h.poly([(34 + i * 12, 22), (42 + i * 12, 22), (36 + i * 12, 76), (28 + i * 12, 76)], "#d8323a", smooth=False)
    h.tx(196, 48, "ECHO", "arial", 48, WH, w=210); h.rect(400, 0, 800, 110, "#2456a0"); h.oval(456, 48, 24, 24, None, WH, 4); h.tx(456, 48, "H", "arial", 24, WH); h.tx(632, 48, "Husqvarna", "arial", 36, WH, w=270)


@sign("salamanca", 440, 100, "#f1f0ee")
def _(h): h.tx(220, 26, "Claudia", "georgiar", 20, "#6b6a6c", w=116); h.tx(220, 56, "Salamanca", "georgiar", 20, "#6b6a6c", w=170); h.line([(130, 76), (310, 76)], "#a9a8aa", 1, False); h.tx(220, 88, "PELUQUERÍA", "gothr", 8, "#6b6a6c", tr=0.25)


@sign("puntova", 480, 150, "#33373c")
def _(h):
    g = random.Random(5)
    for r in range(-3, 9):
        for c in range(-2, 15):
            m = h.map(30 + c * 42 + r * 12, 10 + r * 26 - c * 5, 1, 0, 0, -9); h.poly(m([(-17, -10), (17, -10), (17, 10), (-17, 10)]), "#17191c", "#4a4f56", 1, False); g.random() < 0.7 and h.tx(*m([(-6, -2)])[0], g.choice("QWERTYASDFGZXC"), "arialr", 5, "#8c9198")
    h.tx(222, 62, "Puntov", "berlr", 50, WH, w=214, ln="#22252a", lw=3); h.tx(352, 62, "a", "berlr", 50, "#6bbce8", w=34, ln="#22252a", lw=3)
    for r in (16, 32, 48):
        h.stroke(h.t([(366 + r * math.cos(math.radians(a)), 44 + r * 0.8 * math.sin(math.radians(a))) for a in range(-145, -24, 10)]), "#6bbce8", 7)
    h.rect(114, 92, 316, 126, "#56aee0", 5); h.tx(215, 109, "Informática", "berlr", 20, WH, w=176)


def tabla(h, w, H, a="#7a4a28", b="#5d361c"):
    g = random.Random(4); h.rect(0, 0, w, H, a)
    for i in range(6):
        h.rect(0, i * H / 6, w, i * H / 6 + 1.4, "#3a2110")
        for _i in range(9):
            x = g.uniform(0, w); y = (i + g.random()) * H / 6; h.line([(x, y), (x + g.uniform(20, 90), y)], g.choice([b, "#925c34"]), 1.4, False)


@sign("kuntuy", 420, 95)
def _(h): tabla(h, 420, 95); h.tx(210, 14, "· CASA DE COMIDAS ·", "tw", 9, WH, w=140); h.tx(210, 47, "KUNTUY", "twcb", 44, WH, w=240, ln=WH, lw=1); h.tx(210, 84, "VILLA ALLENDE", "tw", 8, WH, w=90)


@sign("pg_estetica", 400, 130, "#181a1c")
def _(h): h.oval(200, 42, 30, 38, None, "#d9dbda", 2.6); h.tx(192, 34, "P", "gothr", 34, "#d9dbda", w=22, ln="#d9dbda", lw=1); h.tx(210, 52, "G", "gothr", 34, "#d9dbda", w=26, ln="#d9dbda", lw=1); h.tx(200, 98, "PRODUCTOS DE ESTÉTICA VEHICULAR", "fel", 13, WH, w=330, ln=WH, lw=0.6); whats(h, 280, 118, 5, None); h.tx(330, 118, "3518107786", "gothr", 9, WH, w=80)


@sign("barber", 320, 66)
def _(h): h.tx(160, 33, "BARBER", "bodc", 46, "#26282b", w=296, ln="#26282b", lw=1.2)


@sign("kiosco_movalli", 230, 110)
def _(h):
    r = "#d42a34"; q = curve([(4, 26), (60, 14), (115, 6), (170, 14), (226, 26)], False) + curve([(226, 26), (214, 55), (226, 84)], False) + curve([(226, 84), (170, 98), (115, 104), (60, 98), (4, 84)], False) + curve([(4, 84), (16, 55), (4, 26)], False)
    h.poly(q, r, smooth=False); h.poly([(115 + (x - 115) * 0.93, 55 + (y - 55) * 0.88) for x, y in q], None, "#f2c9cc", 1.4, False); h.tx(112, 38, "Kiosco", "script", 25, WH, w=108, rot=4, ln=WH, lw=0.6); h.tx(118, 66, "Movalli", "script", 25, WH, w=126, rot=4, ln=WH, lw=0.6)


@sign("coca_ovalo", 190, 84)
def _(h): h.oval(95, 42, 94, 41, "#d42a34"); h.oval(95, 42, 88, 36, None, WH, 1.8); coca(h, 95, 42, 128); h.tx(95, 14, "DRINK", "arial", 6, WH); h.tx(95, 70, "DELICIOUS & REFRESHING", "arialr", 4.6, WH, w=80)


@sign("gnosis", 240, 80, "#1e2f6a")
def _(h):
    for i in range(12):
        a = math.tau * i / 12
        h.pl([(48 + 8 * math.cos(a), 34 + 8 * math.sin(a), 4), (48 + (28 if i % 2 else 20) * math.cos(a), 34 + (28 if i % 2 else 20) * math.sin(a), 1)], "#f2a83a" if i % 2 else "#cfe0f6")
    h.oval(48, 34, 13, 13, "#f4d27a"); h.oval(48, 34, 7, 7, WH); h.tx(150, 34, "GNOSIS", "pertl", 28, WH, w=140, ln=WH, lw=0.6)


@sign("total", 700, 120, "#eef0ef", ppm=68)
def _(h):
    r, g = "#d8302e", "#2f9a4c"; h.tx(350, 20, "DISTRIBUIDORA DE ALIMENTOS", "bahn", 18, "#3b3d40", w=500); h.tx(230, 74, "T", "ariali", 76, r, w=76); h.oval(296, 82, 26, 26, None, g, 14); h.tx(422, 82, "TAL", "ariali", 54, r, w=170)


@sign("ambiente", 660, 50)
def _(h): h.tx(330, 25, "DIRECCIÓN DE AMBIENTE", "tw", 28, "#2f5f45", w=640)


def nodo(h, x, y, k, a="#f0c63a", b=WH):
    m = h.map(x, y, k)
    h.pl(m([(-18, -32, 9), (-38, -62, 7), (-54, -78, 14)]), b); h.oval(*m([(-58, -84)])[0], 17 * k, 15 * k, b); h.pl(m([(18, -32, 9), (34, -58, 7), (44, -74, 12)]), a); h.oval(*m([(48, -80)])[0], 14 * k, 13 * k, a); h.oval(*m([(0, 0)])[0], 38 * k, 40 * k, None, a, 17 * k); h.pl(m([(0, 44, 7), (0, 76, 6)]), a)


@sign("fusion", 200, 90)
def _(h): h.tx(66, 46, "FUSI", "goth", 38, WH, w=108); nodo(h, 142, 48, 0.42, "#ef9a3a"); h.tx(180, 46, "N", "goth", 38, WH, w=30)


@sign("costanera", 590, 145, "#e9ecde")
def _(h):
    g = random.Random(6)
    for i in range(50):
        x = g.uniform(0, 590); y = 92 + 46 * abs(x - 295) / 420 * -1 + g.uniform(0, 26); r = g.uniform(8, 18); h.oval(x, y, r, r * 0.85, g.choice(["#c3cf74", "#dfe6a4", "#a8bd5a", "#e8dfa0", "#8fae58"])); h.oval(x - r * 0.3, y - r * 0.3, r * 0.3, r * 0.2, "#f3f5d8")
    h.poly([(20, 44), (200, 36), (420, 40), (570, 34), (570, 78), (300, 96), (20, 84)], "#e9ecde"); h.tx(295, 26, "FRUTERÍA Y VERDULERÍA", "bahn", 26, "#b9bf5e", w=500, ln="#b9bf5e", lw=0.6); h.pl([(60, 52, 1), (200, 42, 3), (470, 52, 1)], "#8fae6a")
    h.tx(180, 76, "La", "script", 40, "#d8c354", w=70, ln=WH, lw=4); h.tx(350, 74, "Costanera", "script", 42, "#d8c354", w=246, ln=WH, lw=4); h.rect(140, 118, 452, 140, "#3f8a4a", 0, WH, 1); h.tx(296, 129, "VENTAS POR MAYOR Y MENOR", "arial", 13, WH, w=286); whats(h, 516, 106, 13, None, "#4a4d4a"); h.tx(516, 132, "351 252-6811", "gill", 13, "#4a4d4a", w=112)


@sign("vidrio_huevos", 270, 170)
def _(h):
    for t, x, y, c, w in (("HUEVOS", 66, 16, 17, 104), ("3000", 74, 42, 17, 56), ("Yogur", 60, 68, 15, 76), ("1500", 74, 92, 15, 50), ("Salchicha", 66, 120, 14, 110), ("2 x 1600", 66, 146, 16, 90), ("Cremoso", 200, 18, 16, 112)):
        h.tx(x, y, t, "ink", c, WH, w=w, rot=2, ln=WH, lw=0.7)
    h.rect(188, 104, 264, 160, "#f0ece0"); h.tx(226, 114, "PASTAS FRESCAS", "arial", 6, "#c9242c", w=66); h.rect(196, 122, 256, 144, "#2456a0", 4); h.tx(226, 133, "Los Granaderos", "ariali", 7, "#f4d03a", w=54); h.tx(226, 152, "Pídalas Aquí", "arial", 6, "#c9242c", w=56)


def miri(h, x, y, k, col=WH):
    m = h.map(x, y, k)
    h.poly(m([(-10, -44), (-26, -30), (-26, -12), (-34, 0), (-27, 4), (-28, 14), (-20, 20), (-12, 18), (-10, 34), (4, 44), (10, 10), (4, -20)]), col); h.pl(m([(-18, -40, 6), (8, -40, 16), (18, -12, 14), (12, 14, 14), (26, 36, 8), (52, 46, 2)]), K)


@sign("miriam", 180, 80, "#b23a6c")
def _(h): miri(h, 46, 40, 0.8); h.tx(124, 34, "MIRIAM", "gillr", 19, WH, w=84); h.tx(124, 56, "ESTÉTICA INTEGRAL", "gillr", 7, WH, w=80)


@sign("miriam_poste", 160, 130, "#a83238")
def _(h): h.rect(0, 0, 44, 130, "#1d1c1f"); miri(h, 40, 62, 1.1); h.tx(110, 32, "MIRIAM", "gillr", 18, WH, w=82); h.tx(110, 56, "Estética Integral", "script", 10, WH, w=80); h.line([(76, 80), (142, 80)], WH, 2, False)


@sign("lavanderia", 160, 160, "#2f63b0")
def _(h):
    h.poly([(0, 0), (160, 0), (160, 60), (0, 110)], "#4f86cc", smooth=False); h.oval(80, 70, 56, 58, WH, "#24427c", 5); h.rect(50, 34, 112, 98, "#d8485a", 4); h.rect(56, 38, 106, 48, WH, 2)
    for x in (66, 96):
        h.oval(x, 72, 14, 14, WH); h.oval(x, 72, 11, 11, "#6fb0dc"); h.pl([(x - 6, 76, 2), (x, 70, 5), (x + 7, 74, 2)], WH)
    h.poly([(10, 108), (30, 104), (30, 126), (10, 132), (18, 119)], "#dfe6f0", smooth=False); h.poly([(150, 108), (130, 104), (130, 126), (150, 132), (142, 119)], "#dfe6f0", smooth=False); h.poly(curve([(24, 100), (80, 112), (136, 100)], False) + curve([(136, 122), (80, 134), (24, 122)], False), WH, "#24427c", 1.6, False); h.tx(80, 118, "LA LAVANDERÍA", "cooper", 10, "#24427c", w=98)


@sign("cb_electronica", 220, 125, "#f0f0ee")
def _(h):
    h.rect(12, 6, 208, 30, K, 2); h.tx(110, 18, "SERVICIO TÉCNICO", "arial", 14, WH, w=180)
    h.stroke(h.t([(106, 42), (74, 42), (74, 72), (106, 72)]), "#3a3b3e", 9); h.line([(60, 57), (94, 57)], "#3a3b3e", 7, False); h.stroke(h.t([(118, 42), (148, 42), (148, 56), (124, 57), (150, 58), (150, 72), (116, 72)]), "#d8506a", 9)
    h.tx(84, 86, "CB ELECTRÓNICA", "gillr", 8, "#6a6b6e", w=100); h.rect(144, 80, 200, 92, K); h.tx(172, 86, "PlayStation", "arial", 6, WH, w=48); h.tx(110, 104, "VIDEO - AUDIO - TV", "arial", 12, K, w=190)


@sign("ferreteria", 1000, 80, "#f1ecec", ppm=64)
def _(h):
    p = "#e06488"; h.poly([(0, 0), (330, 0), (350, 24), (330, 56), (0, 56)], p); h.rect(0, 0, 120, 58, p); h.poly([(1000, 0), (640, 0), (620, 26), (650, 54), (1000, 60)], p); h.rect(880, 0, 1000, 58, p)
    h.tx(176, 32, "FERRETERÍA", "bahn", 38, WH, w=290, ln="#4a3a40", lw=2.4); h.tx(810, 32, "CORRALÓN", "bahn", 38, WH, w=300, ln="#4a3a40", lw=2.4); h.tx(486, 32, "CASTRO", "bahn", 20, "#4a4a4e", w=180)


@sign("sanremo", 175, 92, "#d6ea6a")
def _(h):
    h.rect(1, 1, 174, 91, None, 0, "#f3f7cf", 3); h.pl([(56, 16, 2), (70, 11, 4), (84, 17, 3), (98, 11, 4), (118, 15, 2)], "#6f9a3a"); h.rect(40, 26, 140, 46, "#d23a78"); h.tx(94, 36, "SANREMO", "arial", 12, WH, w=70); h.oval(50, 36, 6, 6, None, WH, 2.4)
    h.rect(10, 22, 26, 66, "#eef0f2", 2, "#8c9096", 1); h.rect(150, 14, 168, 56, "#eef0f2", 2, "#8c9096", 1)
    for x, c in ((58, "#7a7f86"), (92, "#3a4aa0"), (124, "#33363a")):
        for i in range(3):
            h.oval(x, 72 - i * 7, 15 - i * 3, 5, c); h.oval(x, 70 - i * 7, 15 - i * 3, 4, "#c9ced4")


def rotulo(h, x, y, t, w):
    q = [(-w / 2, -14), (-w / 2 + 12, -22), (w / 2 - 12, -22), (w / 2, -14), (w / 2 + 6, 0), (w / 2, 14), (w / 2 - 12, 22), (-w / 2 + 12, 22), (-w / 2, 14), (-w / 2 - 6, 0)]
    h.poly([(x + a * 1.03, y + b * 1.14) for a, b in q], WH, smooth=False); h.poly([(x + a, y + b) for a, b in q], "#d2323a", smooth=False); h.tx(x, y, t, "show", 24, WH, w=w - 34); h.oval(x - w / 2 + 9, y, 2.4, 2.4, WH); h.oval(x + w / 2 - 9, y, 2.4, 2.4, WH)


def chiru(h, x, y, w):
    h.tx(x, y, "El Chiru", "brush", w * 0.25, WH, w=w, ln=K, lw=w * 0.04); h.line([(x - w * 0.6, y + w * 0.24), (x + w * 0.6, y + w * 0.24)], "#f4d03a", 2.4, False)


def campo(h):
    h.rect(0, 0, 440, 145, "#8cc4ea"); h.poly([(0, 40), (120, 34), (260, 42), (440, 34), (440, 120), (0, 120)], "#4d8f3a"); h.rect(0, 62, 440, 120, "#7ab648")
    g = random.Random(9)
    for i in range(120):
        x, y = g.uniform(0, 440), g.uniform(62, 118); h.line([(x, y), (x + 2, y - 6)], "#96cc5a" if i % 2 else "#5f9a38", 1.2, False)


@sign("carniceria", 440, 145)
def _(h):
    campo(h); h.oval(44, 36, 28, 27, K); h.oval(44, 36, 24, 23, "#f4d889"); h.tx(44, 30, "1ERA", "arial", 12, K); h.tx(44, 46, "CALIDAD", "arial", 6, K)
    # gallina, chancho y vaca
    h.poly([(4, 122), (6, 84), (26, 70), (46, 84), (54, 122)], "#c4622c"); h.poly([(20, 74), (26, 56), (38, 56), (44, 72)], "#e08a3e"); h.pl([(26, 54, 6), (32, 48, 8), (38, 54, 6)], "#d2262a"); h.oval(34, 64, 2, 2, K); h.poly([(42, 64), (52, 68), (42, 71)], "#f2c03a", smooth=False)
    h.oval(98, 98, 32, 27, "#eba9a4"); h.poly([(72, 82), (66, 62), (86, 74)], "#d98a86"); h.poly([(124, 82), (130, 62), (110, 74)], "#d98a86"); h.oval(98, 106, 13, 10, "#f3c3bd"); h.oval(93, 106, 2.4, 3.4, "#a85a58"); h.oval(103, 106, 2.4, 3.4, "#a85a58"); h.oval(86, 90, 2.6, 3, K); h.oval(110, 90, 2.6, 3, K)
    h.poly([(344, 122), (350, 60), (372, 34), (410, 34), (436, 60), (444, 122)], "#8a4a2a"); h.poly([(374, 28), (390, 16), (408, 28), (406, 80), (400, 106), (382, 106), (376, 80)], "#f3efe8"); h.poly([(374, 40), (350, 34), (344, 46), (370, 52)], "#7a3e22"); h.poly([(408, 40), (432, 34), (438, 46), (412, 52)], "#7a3e22"); h.oval(380, 54, 3, 4, K); h.oval(403, 54, 3, 4, K); h.oval(391, 98, 15, 10, "#e3b0a2"); h.oval(385, 97, 2.4, 3, "#6a3a2e"); h.oval(397, 97, 2.4, 3, "#6a3a2e")
    rotulo(h, 218, 36, "CARNICERÍA", 200); chiru(h, 214, 80, 88); h.rect(0, 122, 440, 145, "#1f2226"); h.tx(220, 134, "CARNES DE TERNERA - POLLO Y CERDO", "blk", 11, WH, w=330)


@sign("verduleria", 440, 145)
def _(h):
    campo(h); g = random.Random(12)
    for x, y, r, c in [(g.uniform(70, 330), g.uniform(100, 122), g.uniform(8, 15), g.choice(["#d2322c", "#e0862a", "#6fae3a", "#8a3a6a", "#f0c83a", "#c8342e"])) for _i in range(44)]:
        h.oval(x, y, r, r * 0.92, c); h.oval(x - r * 0.3, y - r * 0.35, r * 0.28, r * 0.2, "#f7e8d0")
    h.poly([(22, 122), (18, 84), (36, 66), (54, 84), (52, 122)], "#d99a3a")
    for i in range(12):
        h.line([(20, 82 + i * 5), (52, 70 + i * 5)], "#a86e22", 1.2, False)
    for a in (-60, -32, -10, 12, 34, 60):
        b = math.radians(a - 90); h.pl([(36, 70, 6), (36 + 24 * math.cos(b), 70 + 30 * math.sin(b), 6), (36 + 38 * math.cos(b), 72 + 42 * math.sin(b), 1)], "#3f8a3a")
    for x, k in ((350, 1.0), (404, 1.15)):
        for d in (-20, 20, -10, 10, 0):
            h.oval(x + d * k, 100, 15 * k, 24 * k, "#e2812a" if d else "#f09a3e", "#b85c18", 1)
        h.pl([(x, 76, 7), (x + 6, 66, 5)], "#5f7a2e")
    rotulo(h, 226, 32, "VERDULERÍA", 204); chiru(h, 220, 80, 88); h.rect(0, 122, 440, 145, "#1f2226"); h.tx(220, 134, "FRUTAS - VERDURAS - FRUTOS SECOS", "blk", 11, WH, w=330)


@sign("chiru_cartel", 220, 60, "#b8b48e")
def _(h):
    for i in range(14):
        h.oval(random.Random(i).uniform(0, 150), random.Random(i + 50).uniform(20, 60), 9, 8, ("#8f9a6a", "#d3cba0", "#a09a72")[i % 3])
    chiru(h, 100, 30, 74); h.oval(186, 30, 24, 24, "#6a5f3a"); h.oval(186, 30, 21, 21, "#efe3b4"); h.tx(186, 26, "1ERA", "arial", 10, K); h.tx(186, 40, "CALIDAD", "arial", 5, K)


@sign("san_ignacio", 380, 220, "#f0eeea")
def _(h):
    b = "#1f4a86"; h.rect(0, 0, 380, 84, b); h.poly([(0, 82), (60, 92), (140, 82), (240, 92), (380, 80), (380, 70), (0, 70)], b)
    h.tx(62, 34, "SAN", "berlr", 26, WH, w=66); h.tx(174, 34, "IGNACIO", "berlr", 26, WH, w=114); h.tx(106, 34, "$".replace("$", "S"), "berlr", 44, WH, w=24); h.line([(106, 4), (106, 66)], WH, 3, False); h.tx(140, 62, "CLÍNICA VETERINARIA", "gillr", 7, WH, w=150)
    h.tx(84, 122, "FAWNA", "goth", 30, "#3c4650", w=142); h.tx(74, 148, "Patagonic Taste", "gillr", 9, "#3c4650", w=96)
    h.rect(172, 100, 300, 220, "#d9b48a"); h.poly([(172, 160), (210, 120), (250, 150), (300, 116), (300, 220), (172, 220)], "#b07a4a")
    for x in (190, 206):
        h.poly([(x, 104), (x + 12, 200), (x - 12, 200)], "#4a4a34", smooth=False)
    h.oval(254, 128, 7, 8, "#7a4a30"); h.poly([(242, 138), (266, 138), (272, 180), (264, 218), (244, 218), (238, 180)], "#c9a06a"); h.poly([(274, 218), (276, 192), (290, 186), (296, 218)], "#3a2a20")


@sign("moresi", 560, 230, "#1f5fc0")
def _(h):
    for i in range(8):
        h.poly([(0, 40 + i * 28), (560, -60 + i * 30), (560, -46 + i * 30), (0, 60 + i * 28)], "#2f7ad8" if i % 2 else "#184e a8".replace(" ", ""), smooth=False)
    h.poly([(0, 196), (230, 190), (330, 200), (560, 196), (560, 230), (0, 230)], WH); h.tx(166, 42, "CASA MORESI", "hat", 46, "#1f6fd0", w=296, ln=WH, lw=6); h.tx(150, 94, "SERVICE OFICIAL", "bahn", 14, WH, w=126, ln="#184ea8", lw=2); h.tx(154, 126, "JANOME", "eras", 28, "#8d9ab8", w=172, ln=WH, lw=5)
    for x, t, f, w in ((46, "SIRUBA", "eras", 58), (134, "SINGER", "times", 68), (206, "Godeco", "brush", 50), (258, "ALFA", "blk", 32), (308, "butterfly", "gillr", 50)):
        h.tx(x, 166, t, f, 11, WH, w=w)
    h.tx(146, 212, "3543 433488     351 7512640     @casamoresi", "bahn", 11, "#2b3a58", w=270)
    # máquina de coser
    h.poly([(346, 26), (520, 20), (530, 40), (534, 160), (548, 166), (550, 200), (352, 206), (350, 176), (470, 168), (466, 78), (420, 80), (416, 100), (366, 102), (344, 84)], "#f4f6f8", "#9fb0c8", 2, False); h.rect(352, 32, 460, 52, "#4a9ae0", 4); h.rect(376, 100, 400, 124, "#dfe5ec"); h.line([(388, 124), (388, 150)], "#5a6470", 3, False); h.rect(372, 150, 406, 156, "#5a6470"); h.oval(500, 60, 16, 16, "#dfe5ec", "#9fb0c8", 2); h.rect(486, 92, 522, 144, "#16337a", 4)
    for i in range(8):
        h.rect(491 + (i % 2) * 15, 97 + i // 2 * 11, 502 + (i % 2) * 15, 105 + i // 2 * 11, "#7fb4ec", 1)


@sign("janome_franja", 620, 36, "#e6e6e4")
def _(h):
    r = "#d23a44"
    for x, t, f, w in ((72, "JANOME", "eras", 100), (238, "SINGER", "times", 92), (356, "SIRUBA", "eras", 92), (468, "MASTER", "arial", 92), (566, "ALFA", "blk", 62)):
        h.tx(x, 18, t, f, 17, r, w=w)
    h.oval(172, 18, 11, 11, r); h.tx(172, 18, "S", "times", 14, WH)


@sign("coca_valla", 720, 250, "#d5202e", ppm=70)
def _(h):
    coca(h, 122, 116, 200); h.tx(122, 172, "Magia de Verdad", "tre", 14, WH, w=154)
    h.rect(244, 0, 720, 250, "#5a2a38"); h.poly([(244, 0), (420, 0), (360, 250), (244, 250)], "#7a3a48", smooth=False)
    # dos personas compartiendo una mesa, en figuras planas
    h.poly([(300, 250), (306, 176), (350, 120), (430, 104), (482, 140), (500, 250)], "#e8b7b4"); h.poly([(486, 250), (500, 130), (560, 100), (640, 122), (668, 250)], "#27406e")
    h.poly([(404, 74), (404, 30), (430, 8), (474, 10), (496, 34), (494, 66), (486, 44), (430, 46)], "#241a18"); h.oval(450, 66, 32, 40, "#dba07c", rot=10); h.poly([(414, 44), (424, 22), (460, 14), (488, 30), (490, 50), (460, 38)], "#241a18")
    h.poly([(520, 86), (516, 40), (548, 14), (592, 18), (618, 50), (622, 110), (596, 120), (584, 60)], "#1c1416"); h.oval(556, 70, 28, 36, "#a86c4a", rot=-10)
    for x, y in ((452, 84), (552, 88)):
        h.line([(x - 12, y), (x, y + 6), (x + 12, y)], WH, 5)
    for x, y in ((440, 58), (466, 62), (544, 62), (568, 58)):
        h.pl([(x - 5, y, 2), (x, y - 3, 3), (x + 5, y, 2)], K)
    h.pl([(330, 180, 34), (400, 200, 28), (470, 186, 20), (506, 190, 14)], "#dba07c"); h.oval(520, 224, 60, 18, "#f0ece4"); h.oval(520, 214, 46, 12, "#d8a24a"); h.pl([(490, 210, 5), (520, 202, 8), (548, 210, 5)], "#c4472a")
    h.poly([(672, 70), (690, 70), (692, 100), (704, 124), (704, 230), (660, 230), (660, 124), (670, 100)], "#3a1512", smooth=False); h.rect(660, 134, 704, 178, "#d5202e"); coca(h, 682, 156, 40); h.rect(672, 58, 690, 72, "#d5202e", 3); h.rect(608, 168, 648, 226, "#6a2418", 4); h.rect(608, 160, 648, 176, "#f0d8d0", 4)


@sign("maxikiosco", 720, 50, "#cf1f2c", ppm=74)
def _(h): coca(h, 62, 25, 84); h.tx(330, 24, "Maxi Kiosco Costanera", "gill", 27, WH, w=390); coca(h, 640, 25, 100)


@sign("hielo", 40, 200, "#d5202e")
def _(h):
    for i, c in enumerate("HIELO"):
        h.tx(20, 44 + i * 33, c, "arial", 22, WH, w=9 if c == "I" else 21)
    for a in range(3):
        b = math.pi * a / 3; h.line([(20 - 9 * math.cos(b), 16 - 9 * math.sin(b)), (20 + 9 * math.cos(b), 16 + 9 * math.sin(b))], WH, 2.4, False)


@sign("muleka", 460, 120, "#eceff2")
def _(h):
    h.pl([(30, 40, 10), (44, 26, 18), (60, 40, 10)], "#4a2a1c"); h.oval(46, 44, 13, 15, "#a86c4a"); h.pl([(22, 70, 5), (46, 62, 20), (74, 76, 5)], "#e0702e"); h.tx(160, 34, "MULEKA", "gill", 28, "#46608c", w=154)
    for i, c in enumerate(("#3a8fd0", "#33466e", "#d8323a")):
        h.rect(26 + i * 70, 84, 96 + i * 70, 98, c)
    for y, w, c in ((28, 150, "#e0902e"), (60, 164, "#3a78b8"), (92, 176, "#d8504a")):     # renglones que la foto no deja leer
        h.line([(262, y), (262 + w, y)], c, 9, False)


@sign("puente_alsina", 190, 110, "#c3cfe2")
def _(h): h.rect(1, 1, 189, 109, None, 0, "#2c3f86", 4); h.tx(95, 27, "PUENTE", "lato", 15, "#26386a", w=80); h.tx(95, 52, "PEATONAL", "lato", 15, "#26386a", w=108); h.tx(95, 82, "ALSINA", "lato", 22, "#26386a", w=106)


@sign("estaca", 560, 100)
def _(h):
    for i, c in enumerate(("#3f7fb0", "#e9e2d0", "#4a94c4")):
        h.pl([(76, 14 + i * 5, 2), (30 + i * 5, 22 + i * 3, 7), (18 + i * 7, 50, 9), (44 + i * 4, 80 - i * 4, 7), (100, 72 - i * 6, 2)], c)
    h.tx(300, 28, "CARNES ASADAS", "berl", 32, "#5a3020", w=370); h.tx(297, 25, "CARNES ASADAS", "berl", 32, "#e8c23e", w=370); h.tx(325, 74, "A LA ESTACA", "berl", 32, "#5a3020", w=300); h.tx(322, 71, "A LA ESTACA", "berl", 32, "#e8a23a", w=300)


# ---------------------------------------------------------------- rotondas y estaciones

def axl(h, x, y, r, disc=True, gap=WH):
    """Emblema de Axion: disco bordó con la X de cintas blancas."""
    c = "#c4204e"; h.oval(x, y, r * 1.06, r * 1.06, WH); h.oval(x, y, r, r, c)
    m = h.map(x, y, r / 100)
    q = Cartel(h.w, h.h, h.im.width / h.k[0], h.im.height / h.k[1]); q.k = h.k; q.pl(m([(-104, 34, 20), (-56, 30, 40), (0, -8, 38), (34, -58, 36), (62, -104, 30)]), gap); q.pl(m([(-60, -34, 4), (-20, -2, 16), (26, 26, 34), (52, 62, 38), (62, 104, 34)]), gap)
    z = Image.new("L", h.im.size, 0); ImageDraw.Draw(z).ellipse(((x - r) * h.k[0], (y - r) * h.k[1], (x + r) * h.k[0], (y + r) * h.k[1]), fill=255); q.im.putalpha(ImageChops.multiply(q.im.getchannel("A"), z)); h.im.alpha_composite(q.im)


@sign("axion", 340, 100, "#5a2350")
def _(h): h.poly([(230, 0), (300, 0), (240, 100), (170, 100)], "#c4204e", smooth=False); h.rect(1, 1, 339, 99, None, 0, "#e8dfe6", 3); h.tx(166, 50, "AXION", "goth", 52, WH, w=280, ln=WH, lw=1.4)


@sign("axion_totem", 236, 500, "#f3f3f2", ppm=92)
def _(h):
    b = "#26398c"; axl(h, 118, 92, 74); h.tx(118, 208, "AXION", "goth", 40, b, w=170, ln=b, lw=1.4); h.tx(140, 240, "energy", "gothr", 12, b, w=60)
    h.oval(48, 296, 20, 20, WH, "#2f9a4c", 7); h.pl([(38, 306, 3), (52, 290, 8), (64, 284, 3)], "#2f9a4c"); h.tx(150, 298, "Castrol", "gill", 26, "#d8323a", w=128); h.line([(20, 334), (216, 334)], "#b9bcc0", 1.2, False)
    h.tx(112, 382, "Spot", "segr", 44, "#d8323a", w=116, ln="#d8323a", lw=1.6); h.oval(160, 418, 5, 5, "#d8323a"); h.tx(118, 456, "GNC", "goth", 32, "#2a5ca8", w=92)


@sign("spot", 210, 62)
def _(h): h.tx(94, 32, "Spot", "segr", 42, WH, w=150, ln=WH, lw=1.6); h.oval(150, 56, 4, 4, WH)


def aca(h, x, y, H, c="#c3311f"):
    m = h.map(x, y, H / 60); t = 11 * H / 60
    h.stroke(h.t(m([(-86, 26), (-52, -26), (-34, 26), (-60, 26)])), c, t); h.stroke(h.t(m([(22 * 1.0, -20), (-4, -26), (-24, 0), (-4, 26), (22, 20)])), c, t); h.stroke(h.t(m([(86, 26), (52, -26), (34, 26), (60, 26)])), c, t)


@sign("aca", 200, 70)
def _(h): aca(h, 100, 35, 56)


@sign("aca_totem", 186, 520, "#eceeee", ppm=92)
def _(h):
    o = "#ee8a2a"; h.poly([(93 + (62 if i % 4 < 2 else 54) * math.cos(math.tau * i / 48), 92 + (62 if i % 4 < 2 else 54) * math.sin(math.tau * i / 48)) for i in range(48)], o, smooth=False); h.oval(93, 92, 46, 46, "#f6e9d6"); h.arc(93, 92, 36, "AUTOMÓVIL CLUB ARGENTINO", "arial", 9, "#3c5a9a", tr=0.04, mid=-90); h.oval(93, 92, 27, 27, o)
    for i in range(8):
        a = math.tau * i / 8; h.line([(93 + 8 * math.cos(a), 92 + 8 * math.sin(a)), (93 + 22 * math.cos(a), 92 + 22 * math.sin(a))], "#f6e9d6", 4.6, False)
    h.oval(93, 92, 5, 5, "#f6e9d6"); r = "#a8452f"; h.tx(93, 186, "Villa", "gill", 24, r, w=62); h.tx(93, 222, "Allende", "gill", 24, r, w=102)
    for i, t in enumerate(("Auxilio", "Seguros", "Turismo")):
        h.tx(93, 270 + i * 40, t, "gill", 17, "#3c4c68")
    for y in (246, 290, 330, 370, 400):
        h.line([(0, y), (186, y)], "#c4c9cb", 1, False)
    h.rect(12, 408, 174, 514, "#dfe2e2", 0, "#a9adb0", 1); h.line([(60, 512), (74, 470), (110, 440), (120, 410)], "#4a4d52", 3); h.line([(20, 440), (74, 470), (150, 505)], "#4a4d52", 2.4); h.line([(110, 440), (170, 460)], "#4a4d52", 2); h.oval(110, 440, 5, 5, "#d8323a")


@sign("ypf", 105, 60)
def _(h):
    for x, q in ((0, [(8, 10), (20, 10), (26, 28), (34, 10), (46, 10), (30, 36), (26, 52), (14, 52), (18, 36)]), (0, [(46, 52), (52, 10), (72, 10), (78, 18), (74, 34), (62, 38), (58, 38), (56, 52)]), (0, [(76, 52), (82, 10), (102, 10), (100, 19), (90, 19), (89, 27), (98, 27), (97, 35), (88, 35), (86, 52)])):
        h.poly(q, WH, smooth=False)
    h.poly([(61, 18), (67, 18), (66, 28), (60, 28)], "#1c4f9f", smooth=False)


@sign("ypf_servicios", 112, 340, "#16305c")
def _(h):
    h.rect(0, 0, 112, 44, "#ef9a2d"); h.tx(56, 22, "GNC", "arial", 20, "#1b2a4a"); h.rect(0, 50, 112, 98, "#e6e8ea"); h.rect(44, 58, 68, 90, "#3a4a6a", 3); h.rect(48, 62, 64, 72, "#e6e8ea"); h.rect(0, 104, 112, 138, "#2a3aa0"); h.tx(56, 121, "FULL", "ariali", 17, WH)
    for i, w in enumerate((56, 44, 50, 40)):         # renglones de combustibles: en la foto no se leen
        h.line([(12, 164 + i * 42), (12 + w, 164 + i * 42)], "#cfd8e8", 7, False); h.line([(6, 184 + i * 42), (106, 184 + i * 42)], "#3a5488", 1, False)


@sign("full", 260, 80)
def _(h): h.tx(130, 40, "FULL", "ariali", 62, WH, w=240, ln="#1c4f9f", lw=4)


@sign("pintecord", 480, 130)
def _(h):
    for d, c in ((3, "#101722"), (0, "#2a78d8")):
        h.tx(240 + d, 40 + d, "PINTECORD", "gilli", 52, c, w=450, ln=c, lw=1.6)
    h.pl([(70, 108, 1), (150, 92, 14), (250, 84, 18), (350, 92, 14), (430, 108, 1)], "#ef8a5a"); h.pl([(96, 112, 1), (250, 100, 9), (404, 112, 1)], "#d85a3a")


@sign("sherwin", 360, 90, "#1f74d0")
def _(h):
    h.oval(40, 46, 15, 15, WH); h.poly([(26, 38), (30, 18), (52, 20), (56, 40), (46, 44), (40, 58), (34, 46)], "#d8323a"); h.oval(40, 54, 12, 9, "#bfe0f6"); h.tx(204, 46, "SHERWIN-WILLIAMS", "cop", 24, WH, w=286, sl=10, ln=WH, lw=0.8)


@sign("menzi", 600, 160)
def _(h):
    d = "#3b3f46"; h.oval(292, 60, 54, 54, None, d, 7); h.tx(126, 64, "Menzi", "cop", 44, d, w=210); h.tx(292, 62, "MA", "gillu", 34, d, w=88); h.tx(472, 64, "Almada", "cop", 44, d, w=230); h.tx(300, 140, "AUTOMÓVILES", "goth", 15, d, w=520, tr=0.9)


@sign("baterias", 470, 118, "#31348c")
def _(h):
    h.tx(235, 38, "BATERÍAS", "arial", 44, WH, w=360); h.tx(190, 84, "QUARK", "blki", 26, WH, w=180, sl=0); h.line([(110, 106), (270, 106)], WH, 4, False)


@sign("conde", 360, 130)
def _(h):
    g = "#d9a441"; h.poly([(156, 40), (150, 12), (166, 26), (180, 4), (194, 26), (210, 12), (204, 40)], g, smooth=False); h.rect(156, 44, 204, 49, g); [h.oval(x, y, 3.4, 3.4, g) for x, y in ((150, 10), (180, 3), (210, 10))]; h.tx(180, 86, "CONDE", "timesr", 46, WH, w=340, tr=0.3, ln=WH, lw=0.8)


@sign("cremolatti", 480, 105)
def _(h):
    w = "#f6ecda"; h.pl([(236, 26, 3), (240, 14, 16), (246, 6, 8)], w); h.poly([(226, 22), (254, 22), (240, 40)], w, smooth=False); h.tx(240, 62, "CREMOLATTI", "timesr", 34, w, w=430, ln=w, lw=0.8); h.tx(240, 94, "HELADOS", "gillr", 11, w, tr=0.4)


@sign("cremolatti_disco", 100, 100)
def _(h): w = "#f6ecda"; h.oval(50, 50, 49, 49, w); h.oval(50, 50, 43, 43, "#6a4330"); h.pl([(46, 44, 5), (50, 28, 22), (56, 18, 8)], w); h.poly([(34, 44), (66, 44), (50, 80)], w, smooth=False)


@sign("insupan", 370, 150)
def _(h): h.tx(185, 46, "insupan", "gill", 62, WH, w=340, ln=WH, lw=0.8); h.tx(185, 106, "DISTRIBUIDORA", "gillr", 14, WH, w=150, tr=0.06); h.tx(185, 134, "PANADERÍA - REPOSTERÍA", "gillr", 14, WH, w=250, tr=0.06)


@sign("bancor", 420, 80)
def _(h): h.rect(14, 4, 24, 76, "#ef7a4a"); h.tx(222, 40, "BANCOR", "gillr", 50, WH, w=370, ln=WH, lw=2)


@sign("bancor_arco", 190, 100)
def _(h): h.stroke(h.t([(95 + 72 * math.cos(math.radians(a)), 100 - 72 * math.sin(math.radians(a))) for a in range(0, 181, 6)]), "#ef8a5a", 34)


# ---------------------------------------------------------------- VAS

@sign("vas", 940, 290, ppm=66)
def _(h):
    w = "#f1f2f3"; h.poly([(6, 4), (150, 4), (204, 176), (256, 4), (392, 4), (268, 286), (132, 286)], w, smooth=False); h.poly([(300, 286), (424, 4), (556, 4), (670, 286), (528, 286), (512, 236), (440, 236), (424, 286)], w, smooth=False); h.poly([(456, 176), (498, 176), (478, 104)], "#2b2e36", smooth=False)
    h.tx(790, 145, "S", "blk", 272, w, w=276)


@sign("vas_url", 300, 24)
def _(h): h.tx(150, 12, "VASSHOPPING.COM.AR", "goth", 14, "#dfe1e4", w=280, tr=0.3)


@sign("showcase", 740, 250, "#efede4")
def _(h): d = "#33343a"; h.tx(370, 96, "SHOWCASE", "slab", 74, d, w=610, tr=0.16); h.rect(60, 158, 680, 206, "#3373c4"); h.tx(370, 182, "CINEMAS", "arial", 30, "#efede4", w=250, tr=0.15)


@sign("showcase_chico", 370, 70)
def _(h): h.tx(185, 24, "SHOWCASE", "slab", 32, WH, w=350, tr=0.16); h.rect(10, 48, 360, 66, "#3373c4"); h.tx(185, 57, "CINEMAS", "arial", 12, WH, w=110, tr=0.15)


@sign("mcdonalds", 410, 125, "#c1272d")
def _(h): h.tx(205, 62, "McDonald's", "frank", 56, WH, w=360)


@sign("hospital", 500, 78)
def _(h): hp(h, 92, 39, 60, "#aebdd6", None); h.tx(280, 24, "HOSPITAL", "goth", 24, WH, w=250, ln=WH, lw=1); h.tx(280, 54, "PRIVADO", "goth", 24, WH, w=226, ln=WH, lw=1)


@sign("hospital_cartel", 330, 330, "#c3d2ea")
def _(h): hp(h, 148, 96, 160, "#3f8fd8", "#93aace"); b = "#4a5aa8"; h.tx(165, 204, "HOSPITAL", "goth", 34, b, w=270, ln=b, lw=2); h.tx(158, 244, "PRIVADO", "goth", 34, b, w=250, ln=b, lw=2); h.rect(0, 274, 330, 330, "#d2426a"); h.tx(165, 302, "GUARDIA 24 H", "goth", 24, WH, w=250, ln=WH, lw=0.8)


@sign("farmacia_vas", 580, 78)
def _(h): h.poly([(60, 60), (72, 18), (112, 18), (108, 30), (84, 30), (81, 40), (102, 40), (98, 51), (78, 51), (75, 60)], WH, smooth=False); h.tx(330, 39, "FARMACIA", "ariali", 38, WH, w=360)


@sign("vas_negro", 470, 145)
def _(h): h.tx(235, 72, "VAS", "blk", 136, "#26282b", w=462)


@sign("alfatay", 260, 130)
def _(h): h.tx(130, 58, "Al fatay", "free", 62, WH, w=248, ln=WH, lw=2.4)


@sign("alfatay_tabla", 320, 150, "#241d1b")
def _(h):
    for x, y, a, b, c in ((40, 22, 17, 14, "#ece6dc"), (80, 22, 18, 14, "#c9a27a"), (118, 22, 17, 14, "#efe9df"), (118, 48, 9, 8, "#efe9df"), (118, 68, 9, 8, "#efe9df"), (14, 60, 8, 16, "#efe9df")):
        h.oval(x, y, a, b, c)
    h.rect(66, 40, 104, 76, "#8a4f2c", 3); h.rect(28, 42, 62, 74, "#5a3722", 3)
    for x in (42, 82, 122):
        h.poly([(x - 20, 86), (x, 80), (x + 18, 86), (x + 10, 112), (x, 118), (x - 10, 112)], "#ece4d6")
    h.rect(148, 8, 312, 118, "#b8683a"); g = random.Random(4)
    for i in range(16):                              # empanadas árabes: triángulos dorados
        x, y, r = 164 + (i % 4) * 44, 20 + i // 4 * 28, g.uniform(-40, 40)
        m = h.map(x, y, 1, 0, 0, r); h.poly(m([(0, -20), (22, 14), (-22, 14)]), "#e3a868", "#a8602e", 1); h.line(m([(0, -12), (0, 4), (12, 10)]), "#f4d4a0", 2.4); h.line(m([(0, 4), (-12, 10)]), "#f4d4a0", 2.4)
    h.rect(0, 118, 320, 150, "#241d1b"); h.tx(160, 134, "PICADA LIBANESA - EMPANADAS ARABES", "berlb", 13, WH, w=296)


@sign("puma", 520, 130, "#cf4a2c")
def _(h):
    h.pl([(20, 50, 2), (36, 36, 10), (56, 30, 14), (74, 40, 8), (66, 58, 3)], WH); h.pl([(40, 40, 8), (34, 60, 5), (44, 70, 2)], WH); h.tx(138, 42, "PUMA", "ariali", 28, WH, w=112); h.tx(130, 66, "LUBRICANTES", "ariali", 9, WH, w=100); h.tx(356, 36, "LUBRICENTRO", "twcb", 50, WH, w=290, ln=WH, lw=1); h.tx(356, 80, "San Miguel", "brush", 22, WH, w=140, ln=WH, lw=0.5)
    h.rect(0, 102, 520, 130, K)
    for i in range(9):
        h.oval(40 + i * 55, 116, 12, 8, None, "#d9dad8", 2)


@sign("cambio_aceite", 420, 90, "#c93a5a")
def _(h):
    h.line([(16, 34), (40, 34)], WH, 6, False); h.line([(26, 24), (14, 34), (26, 44)], WH, 6, False); h.tx(150, 32, "Cambio", "tre", 32, WH, w=180); h.tx(150, 68, "de Aceite y Filtros", "tre", 17, WH, w=230)
    h.poly([(280, 66), (284, 44), (310, 38), (326, 20), (376, 18), (396, 38), (412, 48), (410, 68)], "#e3e6ea", K, 1.6, False); h.poly([(318, 38), (330, 24), (350, 23), (350, 38)], "#33383e", smooth=False); h.poly([(355, 38), (355, 23), (374, 23), (386, 38)], "#33383e", smooth=False)
    for x in (308, 384):
        h.oval(x, 68, 12, 12, K); h.oval(x, 68, 6, 6, "#a9adb2")


@sign("papanato_letras", 460, 150, ppm=90)
def _(h):
    ln = "#efe6cf"
    for dx, dy, c, o in ((5, 5, "#201c1c", None), (0, 0, "#4a474d", ln)):
        h.tx(230 + dx, 52 + dy, "PAPANATO", "gillu", 62, c, w=430, ln=o or c, lw=4.5 if o else 5)
    h.tx(230, 52, "PAPANATO", "gillu", 62, "#4a474d", w=430)
    h.tx(232, 124, "BAR DE PAPAS", "cop", 20, "#e05a28", w=270, tr=0.05, ln="#e05a28", lw=0.8)


@sign("papanato_disco", 88, 88, ppm=230)
def _(h):
    h.oval(44, 44, 44, 44, "#dd4a2c"); h.oval(44, 44, 38.5, 38.5, "#eadfc4"); h.oval(44, 44, 18.5, 18.5, "#37302f")
    h.arc(44, 44, 28.3, "PAPANATO", "gillu", 9.0, "#2b2627", tr=0.10, sx=0.72)
    h.arc(44, 44, 28.3, "BAR DE PAPAS", "gill", 8.0, "#2b2627", mid=90, inside=True, tr=0.13, sx=0.9)
    h.rect(37.5, 38, 47, 55, "#e6c98a", 1.2, "#f6f2e6", 1.1); h.pl([(48, 41, 1.6), (53, 42, 1.6), (53, 50, 1.6), (48, 51.5, 1.6)], "#f6f2e6")
    for x in (40.2, 42.6, 45):
        h.line([(x, 42), (x, 53)], "#f3e2b8", 0.8, False)
    for x, y, r in ((37.5, 36.5, 2.6), (41, 34.6, 3.2), (45, 35.6, 2.9), (47.6, 37.8, 2.0), (42, 38, 3)):
        h.oval(x, y, r, r, "#fbf8ef")


@sign("papanato_179", 20, 13, "#f3f1e8", ppm=300)
def _(h):
    h.rect(0.6, 0.6, 19.4, 12.4, None, 1.5, "#2c4a86", 0.5); h.tx(10, 6.6, "179", "timesr", 6.5, "#25304a")


@sign("papanato_mural", 200, 275, "#efe1bd", ppm=130)
def _(h):
    org, k = "#e2662f", "#2a2526"
    h.poly([(0, 150), (40, 170), (30, 210), (70, 235), (200, 215), (200, 275), (0, 275)], org); h.poly([(150, 0), (200, 0), (200, 90), (172, 70), (178, 30)], org)
    h.tx(66, 14, "ME PINTA", "gillu", 11, org, w=96); h.tx(66, 34, "FRESCA", "gillu", 15, org, w=104)
    skin = "#ead9b4"
    # piernas, medias y zapatillas
    for x in (84, 118):
        h.poly([(x - 11, 176), (x + 11, 176), (x + 8, 252), (x - 8, 252)], skin, k, 1.6); h.rect(x - 9, 240, x + 9, 256, "#f6f2e6", 1, k, 1.2); h.poly([(x - 10, 256), (x + 10, 254), (x + 16, 268), (x - 16, 268)], k)
    h.poly([(66, 150), (136, 150), (142, 196), (106, 194), (101, 178), (96, 194), (60, 196)], "#4a4045", k, 1.8, False); h.line([(66, 156), (136, 156)], "#f0e6cc", 2, False)
    # brazos: uno levantado con la chomba, otro con el vaso
    h.pl([(62, 104, 13), (50, 128, 12), (64, 142, 11)], skin); h.pl([(140, 104, 13), (152, 130, 12), (142, 152, 11)], skin)
    # remera con la P
    h.poly([(70, 86), (132, 86), (138, 152), (64, 152)], "#f7f4ea", k, 1.8, False); h.poly([(70, 86), (84, 86), (66, 116), (48, 110)], "#1f6a4c", k, 1.6); h.poly([(132, 86), (118, 86), (136, 116), (154, 110)], "#1f6a4c", k, 1.6)
    h.tx(101, 119, "P", "slabx", 26, k)
    h.rect(56, 122, 72, 146, "#f2d58a", 2, k, 1.4); h.oval(64, 122, 10, 5, "#fbf8ef", k, 1)
    # cabeza con anteojos, rodete y pelo largo
    h.poly([(78, 40), (124, 40), (132, 92), (120, 96), (118, 66), (84, 66), (82, 96), (70, 92)], "#dcbf7e", k, 1.6); h.rect(93, 74, 109, 92, skin); h.oval(101, 58, 20, 24, skin, k, 1.8)
    h.oval(82, 32, 9, 9, "#dcbf7e", k, 1.6); h.oval(120, 32, 9, 9, "#dcbf7e", k, 1.6); h.rect(83, 50, 99, 60, k, 3); h.rect(103, 50, 119, 60, k, 3); h.line([(99, 54), (103, 54)], k, 1.6, False); h.pl([(94, 72, 1.4), (101, 74, 2), (109, 71, 1.4)], k)
    for x, y in ((22, 100), (176, 130), (24, 60)):
        h.line([(x - 6, y), (x + 6, y)], org, 2, False); h.line([(x, y - 6), (x, y + 6)], org, 2, False)


@sign("papanato_muro", 1340, 250, "#eadcb8", ppm=66)
def _(h):
    g, org, k = random.Random(9), "#dd7a4e", "#35302e"
    for x, w in ((60, 150), (330, 120), (560, 170), (800, 130), (1180, 150)):
        h.poly([(x, 250), (x + g.uniform(5, 20), 150 + g.uniform(-30, 30)), (x + w * 0.5, 120 + g.uniform(-30, 20)), (x + w, 175), (x + w + 15, 250)], org if g.random() < 0.7 else "#c9a679")
    for x, y, r in ((190, 60, 26), (720, 52, 30), (1120, 48, 24)):
        h.oval(x, y, r, r, "#e39a5e")
    # ramas negras
    for i in range(17):
        x, y, s = 30 + i * 80 + g.uniform(-22, 22), g.uniform(70, 215), g.choice((-1, 1))
        if 880 < x < 1170:
            continue
        h.pl([(x, y + 34, 2), (x + s * 6, y, 3), (x + s * 18, y - 34, 1.6)], k)
        for j in range(5):
            q = y + 24 - j * 13
            for d in (-1, 1):
                h.oval(x + s * (3 + j * 3) + d * 10, q - 4, 9, 4, k, rot=d * 28)
    # papas con cara y patas
    for x, y, r in ((130, 176, 30), (430, 160, 34), (650, 190, 28), (790, 120, 26)):
        h.pl([(x - r * 0.4, y + r, 3), (x - r * 0.5, y + r * 1.6, 3)], k); h.pl([(x + r * 0.4, y + r, 3), (x + r * 0.5, y + r * 1.6, 3)], k)
        h.oval(x, y, r * 0.85, r * 1.1, "#d9b06a", k, 3); h.oval(x - r * 0.3, y - r * 0.2, 3.4, 4.4, k); h.oval(x + r * 0.3, y - r * 0.2, 3.4, 4.4, k); h.pl([(x - r * 0.35, y + r * 0.25, 2), (x, y + r * 0.48, 3), (x + r * 0.35, y + r * 0.25, 2)], k)
    # carro de papas
    h.poly([(890, 90), (930, 50), (1090, 50), (1130, 90), (1130, 200), (890, 200)], "#e8c88e", k, 5, False); h.rect(912, 100, 1108, 152, "#f3ead2", 6, k, 3); h.tx(1010, 126, "PAPANATO", "gillu", 26, org, w=172)
    for x in (940, 1080):
        h.oval(x, 205, 30, 30, k); h.oval(x, 205, 19, 19, "#eadcb8"); h.oval(x, 205, 6, 6, k)


HOPB, HOPR = "#24489a", "#e2553c"


def spaced(h, x, y, s, f, cap, col, w, **k):
    """Letras sueltas repartidas en un ancho (rótulos muy espaciados)."""
    for i, c in enumerate(s):
        h.tx(x - w / 2 + w * i / max(1, len(s) - 1), y, c, f, cap, col, **k)


@sign("hop_nombre", 720, 76, ppm=68)
def _(h):
    for d, c in ((3, "#7d8086"), (0, "#fbfaf6")):
        h.tx(358 + d, 37 + d, "HOPPINESS", "lato", 58, c, w=690, ln=c, lw=2.2)


@sign("hop_h", 230, 230, ppm=150)
def _(h):
    def ache(m, col):
        h.poly([(m, m), (80 - m, m), (80 - m, 75 + m), (150 + m, 75 + m), (150 + m, m), (230 - m, m), (230 - m, 230 - m), (150 + m, 230 - m), (150 + m, 150 - m), (80 - m, 150 - m), (80 - m, 230 - m), (m, 230 - m)], col, smooth=False)
    ache(0, "#1d3a80"); ache(4, "#f4f6fa"); ache(9, "#2a58ae")
    for x, s in ((40, "CASA"), (190, "CLUB")):
        for i, c in enumerate(s):
            h.tx(x, 38 + i * 51, c, "lato", 31, "#f8f8f6", ln="#f8f8f6", lw=1)


def hop_circulo(h, x, y, r, c):
    k = r / 100
    h.oval(x, y, r, r, None, c, 7 * k); h.oval(x, y, 47 * k, 47 * k, None, c, 5 * k)
    h.arc(x, y, 71 * k, "HOPPINESS", "lato", 24 * k, c, tr=0.2); h.tx(x, y + 74 * k, "CLUB", "lato", 15 * k, c, w=62 * k)
    m = h.map(x, y, k)
    h.pl(m([(-43, -10, 4), (0, -13, 4), (43, -16, 4)]), c)
    for q in (2, 19):
        h.pl(m([(-43, q, 4), (-28, q + 4, 4), (-12, q - 3, 4), (6, q + 4, 4), (24, q - 4, 4), (43 if q < 9 else 39, q - 1, 4)]), c)


@sign("hop_logo", 175, 175, ppm=190)
def _(h): hop_circulo(h, 87.5, 87.5, 84, "#f1ece4")


def hop_mascota(h, fill, ln, wh, w=2.4):
    """Flor de lúpulo con cara, zapatillas y una hamburguesa en la mano. Lienzo 125 x 165."""
    h.pl([(22, 66, w + 5), (10, 88, w + 5), (13, 108, w + 5)], ln); h.pl([(22, 66, w + 2), (10, 88, w + 2), (13, 108, w + 2)], fill or HOPB); h.oval(13, 112, 7, 8, wh, ln, w * 0.7)
    for x in (45, 72):
        h.rect(x - 5, 118, x + 5, 146, wh, 0, ln, w * 0.7); h.line([(x - 5, 128), (x + 5, 128)], HOPR if fill else ln, 1.8, False); h.line([(x - 5, 133), (x + 5, 133)], HOPR if fill else ln, 1.8, False)
        h.poly([(x - 7, 144), (x + 6, 144), (x + 20, 152), (x + 20, 159), (x - 7, 159)], wh, ln, w * 0.7, False); h.line([(x - 7, 156), (x + 20, 156)], ln, 1.2, False)
    h.poly([(58, 3), (70, 22), (82, 30), (84, 44), (98, 54), (92, 70), (100, 84), (86, 98), (78, 114), (64, 116), (58, 126), (50, 116), (36, 114), (30, 98), (16, 86), (24, 70), (18, 54), (32, 44), (34, 30), (46, 22)], fill or HOPB, ln, w, False)
    ink = fill or HOPB
    for x in (47, 69):
        h.oval(x, 56, 9, 14, wh, ln, w * 0.7); h.oval(x + 2, 60, 4.5, 8, HOPB if not fill else fill)
        h.pl([(x - 9, 38, 1.6), (x, 33, 2.4), (x + 8, 37, 1.6)], ln)
    h.oval(58, 92, 13, 15, ln); h.oval(58, 97, 9, 8, ink if fill else HOPB)
    h.pl([(94, 72, w + 3), (106, 76, w + 3)], fill or ln)
    h.oval(103, 66, 20, 20, fill or HOPB, ln, w); h.poly([(88, 60), (92, 50), (104, 47), (115, 51), (119, 60)], wh, ln, w * 0.6); h.rect(87, 62, 120, 69, ink, 2); h.rect(88, 64, 119, 67, ln, 1); h.poly([(88, 71), (119, 71), (114, 80), (94, 80)], wh, ln, w * 0.6, False)


@sign("hop_mascota", 125, 165, ppm=200)
def _(h): hop_mascota(h, HOPR, "#f6f1e8", "#f6f1e8")


@sign("hop_mascota_linea", 125, 165, ppm=130)
def _(h): hop_mascota(h, None, "#f1ece4", HOPB, 2.0)


@sign("hop_slogan", 130, 60, ppm=220)
def _(h):
    c = "#e8a04a"
    for y, a, b in ((18, "P", "RN"), (43, "F", "OD")):
        h.tx(24, y, a, "lato", 19, c, w=16, ln=c, lw=0.8); h.tx(86, y, b, "lato", 19, c, w=40, ln=c, lw=0.8)
    h.oval(48, 18, 11, 12, None, c, 5); h.oval(48, 43, 11, 12, None, c, 5); h.rect(43, 26, 53, 35, HOPB); h.pl([(41, 26, 4), (43, 30.5, 4), (41, 35, 4)], c); h.pl([(55, 26, 4), (53, 30.5, 4), (55, 35, 4)], c)
    for x, s in ((6, "CASA"), (119, "CLUB")):
        for i, q in enumerate(s):
            h.tx(x, 12 + i * 12.5, q, "lato", 6.5, HOPR, ln=HOPR, lw=0.3)


@sign("hop_hps", 60, 80, ppm=170)
def _(h):
    c = HOPR
    h.line([(4, 4), (56, 4), (56, 58), (30, 76), (4, 58), (4, 4)], c, 2, False)
    h.tx(30, 15, "HPS", "lato", 9, c, w=30); h.line([(8, 24), (52, 24)], c, 1, False); h.tx(30, 33, "CLUB DE", "lato", 6, c, w=38); h.tx(30, 45, "AMIGXS", "lato", 6, c, w=38); h.line([(8, 53), (52, 53)], c, 1, False); h.tx(30, 61, "CBA", "lato", 5, c, w=14)


def burga(h, x, y, k, pisos=2):
    m = h.map(x, y, k)
    h.poly(m([(-30, -4), (-28, -20), (-12, -30), (12, -30), (28, -20), (30, -4)]), "#d98d3c", "#8f4d1c", 1 * k)
    for a, b in ((-14, -20), (0, -24), (13, -19), (-5, -15), (7, -14)):
        q = m([(a, b)])[0]; h.oval(q[0], q[1], 2 * k, 1.2 * k, "#f7e3b0")
    for i in range(pisos):
        y0 = -3 + i * 11
        h.poly(m([(-32, y0), (32, y0), (32, y0 + 6), (-32, y0 + 6)]), "#4d2716"); h.poly(m([(-33, y0 + 5), (33, y0 + 5), (22, y0 + 11), (10, y0 + 6), (-4, y0 + 12), (-18, y0 + 6)]), "#f7b92c", smooth=False)
    e = -3 + pisos * 11
    h.poly(m([(-30, e), (30, e), (26, e + 9), (-26, e + 9)]), "#d08436", "#8f4d1c", 1 * k)


@sign("hop_menu", 500, 82, "#17181b", ppm=130)
def _(h):
    for a, b, t in ((2, 178, "BEST SELLERS"), (181, 352, "ORIGINALES"), (355, 440, "NOT")):
        h.rect(a, 2, b, 80, "#c9242a"); h.tx(a + 6, 10, t, "lato", 7.5, "#fbf6ee", al="l", ln="#fbf6ee", lw=0.3); h.rect(a + 6, 17, a + 60, 18.6, "#f3c24a")
        n = 3 if b - a > 100 else 2
        for i in range(n):
            x = a + (b - a) * (i + 0.5) / n
            burga(h, x, 56, 0.68 if n == 3 else 0.55, 1 + (i % 3 if t[0] != "O" else 2)); h.rect(x - 14, 24, x + 14, 27, "#fbf6ee"); h.rect(x - 10, 29, x + 10, 33.5, "#2747b0", 2)
    h.rect(443, 2, 498, 80, "#2747b0"); h.oval(470, 20, 20, 12, "#f3c24a")
    for i in range(9):
        h.line([(455 + i * 3.7, 13 + i % 3 * 3), (459 + i * 3.4, 25 - i % 2 * 3)], "#fae08a", 2, False)
    for i in range(5):
        h.rect(449, 40 + i * 7, 480, 42 + i * 7, "#fbf6ee"); h.rect(485, 40 + i * 7, 493, 42 + i * 7, "#f3c24a")


def pastilla(name, s, H):
    @sign(name, 30, H, ppm=260)
    def _(h):
        h.rect(0, 0, 30, H, HOPR, 14); h.rect(2, 2, 28, H - 2, "#3450a8", 12.5)
        for i, c in enumerate(s):
            h.tx(15, H * (i + 0.72) / (len(s) + 0.44), c, "lato", min(13, H / len(s) * 0.62), "#f39a86", ln="#f39a86", lw=0.5)


pastilla("hop_pedi", "PEDÍ", 100)
pastilla("hop_retira", "RETIRÁ", 70)


@sign("hop_heladera", 72, 26, "#f7f6f2", ppm=200)
def _(h):
    h.tx(36, 13, "Hoppiness", "script", 9, "#c99a5a", w=42)
    for x, s in ((6, "CASA"), (66, "CLUB")):
        for i, c in enumerate(s):
            h.tx(x, 4.5 + i * 5.6, c, "lato", 3.6, HOPB)


@sign("hop_salida", 80, 22, "#eaf6ec", ppm=160)
def _(h): h.tx(40, 11, "SALIDA", "lato", 13, "#1f9a4c", w=60, ln="#1f9a4c", lw=0.4)


@sign("hop_azulejo", 310, 96, HOPB, ppm=62)
def _(h):
    for i in range(0, 21):
        x = i * 15.5
        h.rect(x - 0.5, 0, x + 0.5, 96, HOPR)
    for i in range(0, 7):
        h.rect(0, i * 16 - 0.5, 310, i * 16 + 0.5, HOPR)
    for x in (0, 77.5, 155, 232.5, 310):
        h.rect(x - 2.4, 0, x + 2.4, 96, HOPR)
    h.rect(0, 0, 310, 3, HOPR); h.rect(0, 93, 310, 96, HOPR)
