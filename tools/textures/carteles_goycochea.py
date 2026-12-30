"""Carteles de Avenida Goycoechea, de Hipólito Yrigoyen a las rotondas (decisión 70): dibujos propios mirando 49 fotos de enero de 2026.

Lo que en las fotos queda tapado o no se lee no se inventa: esos carteles van lisos en la fachada.
"""
from __future__ import annotations

import math
import random

from carteles import gallo
from carteles_base import K, WH, sign

NAVY, OR = "#1c3f7c", "#ef7a22"


def linea(name, w, h, bg, *txt, ppm=None):
    """Cartel de sólo letras: cada texto = (x, y, frase, tipografía, alto, color, ancho)."""
    @sign(name, w, h, bg, ppm=ppm)
    def _(q):
        for x, y, s, f, cap, col, ww in txt:
            q.tx(x, y, s, f, cap, col, w=ww)


def huella(h, x, y, k, col):
    h.oval(x, y + 7 * k, 10 * k, 8 * k, col)
    for a, b, r in ((-13, -3, -20), (-5, -11, -8), (5, -11, 8), (13, -3, 20)):
        h.oval(x + a * k, y + b * k, 3.9 * k, 5.6 * k, col, rot=r)


# ---------------------------------------------------------------- vereda de numeración impar
@sign("goy_rincon", 330, 62, "#f6f3ee")
def _(h):
    for i, (a, c) in enumerate(((-58, "#4a9ad0"), (-32, "#d4568c"), (0, "#5b62b4"), (32, "#d4568c"), (58, "#4a9ad0"))):
        b = math.radians(a - 90)
        h.oval(165 + 10 * math.cos(b), 21 + 10 * math.sin(b), 9, 3.6, c, rot=a - 90)
    h.tx(165, 38, "Rincón Holístico", "script", 13, "#33507e", w=150)
    for x, s in ((38, "Decoración"), (292, "Regalos")):
        h.tx(x, 24, s, "latoi", 7, "#5a5f68")
    h.tx(38, 42, "Artesanías", "latoi", 7, "#5a5f68"); h.tx(292, 42, "Artesanías", "latoi", 7, "#5a5f68")


linea("goy_alquilo", 130, 62, "#f7f6f1", (65, 20, "ALQUILO", "blk", 17, "#c8242a", 108), (65, 45, "1141633100", "arial", 12, K, 106))
linea("goy_alquila", 110, 60, "#f7f6f1", (55, 30, "ALQUILA", "blk", 17, "#c8242a", 92))
@sign("goy_gabo", 280, 82, "#17181b")
def _(h):
    c = "#d9b45a"
    h.poly([(118, 22), (114, 6), (127, 14), (140, 3), (153, 14), (166, 6), (162, 22)], c, None, 0, False); h.tx(140, 43, "GABO", "georgiar", 30, WH, w=130); h.tx(140, 71, "PELUQUERÍA UNISEX", "georgiar", 11, c, w=200)


@sign("goy_gabo_v", 150, 110, None)
def _(h):
    c = "#e0b23c"
    h.poly([(48, 40), (40, 12), (60, 26), (75, 6), (90, 26), (110, 12), (102, 40)], c, None, 0, False); h.tx(75, 65, "GABO", "georgiar", 34, WH, w=136); h.tx(75, 97, "PELUQUERÍA UNISEX", "georgiar", 9, WH, w=130)


@sign("goy_barbero", 240, 30, "#f4f2ed")
def _(h):
    for i in range(12):
        x = i * 20 + 2; h.poly([(x + 8, 0), (x + 16, 0), (x + 8, 30), (x, 30)], "#c8342f" if i % 2 else "#2f5aa8", None, 0, False)


linea("goy_oro", 150, 32, "#e8b821", (75, 16, "COMPRO ORO", "blk", 19, K, 134))
linea("goy_oro_p", 62, 90, "#1e1f22", (31, 14, "REALIZAMOS", "arial", 7, WH, 54), (31, 28, "HECHURAS Y", "arial", 7, WH, 54), (31, 42, "COMPOSTURAS", "arial", 7, WH, 54), (31, 56, "EN GENERAL", "arial", 7, WH, 54), (31, 74, "PLATA Y ORO", "arial", 8, WH, 54))
linea("goy_horario", 90, 60, "#f7f3ea", (45, 16, "HORARIO", "blk", 11, "#c4322c", 60), (45, 34, "Lunes a sábados", "arial", 7, "#c4322c", 70), (45, 48, "Domingos", "arial", 7, "#c4322c", 44))
linea("goy_zapas", 280, 82, "#c9c7c2", (140, 28, "IMAGINE", "blk", 30, "#1d1e21", 210), (140, 67, "ZAPAS SC", "blk", 13, "#1d1e21", 110))
linea("goy_meissa", 290, 82, "#18191c", (145, 41, "M E I S S A", "georgiar", 30, WH, 200))


@sign("goy_fatmark", 380, 78, "#17181b")
def _(h):
    c = "#eadcb8"
    h.tx(190, 40, "FAT MARK TATTOO", "play", 40, c, w=290)
    for sx in (0, 1):
        for sy in (0, 1):
            p = lambda q: [((380 - x) if sx else x, (78 - y) if sy else y) for x, y in q]
            h.line(p([(8, 34), (8, 8), (40, 8)]), c, 1.6, False); h.line(p([(14, 30), (22, 22), (16, 15), (12, 20), (18, 25), (30, 14)]), c, 1.8)


@sign("goy_tattoo", 34, 210, "#17181b")
def _(h):
    for i, c in enumerate("TATTOO"):
        h.tx(17, 24 + i * 32.5, c, "play", 22, "#eadcb8")


@sign("goy_fat93", 200, 170, None)
def _(h):
    c = "#eadcb8"
    for y in (14, 156):                                  # volutas simples arriba y abajo
        h.line([(62, y), (82, y - 6), (100, y + 4), (118, y - 6), (138, y)], c, 2.2, False)
    h.line([(16, 62), (40, 38), (70, 26), (100, 22), (130, 26), (160, 38), (184, 62)], c, 2, False); h.line([(16, 108), (40, 132), (70, 144), (100, 148), (130, 144), (160, 132), (184, 108)], c, 2, False)
    h.tx(100, 42, "FAT MARK", "play", 18, c, w=100); h.tx(100, 85, "TATTOO", "play", 42, c, w=186); h.tx(100, 124, "DESDE 1993", "play", 14, c, w=100)
    for y in (60, 111):
        h.line([(6, y), (194, y)], c, 2.2, False)


@sign("goy_nexo", 420, 84, "#f5f4f0")
def _(h):
    h.tx(76, 42, "NE", "blk", 42, K, w=92); h.tx(158, 42, "X", "blk", 50, "#d8232a", w=52); h.tx(210, 42, "O", "blk", 42, K, w=46)
    h.tx(326, 28, "LA RADIO", "blk", 17, K, w=150); h.tx(326, 57, "QUE NOS UNE", "blk", 15, "#d8232a", w=160)


linea("goy_aire", 190, 62, "#d8232a", (95, 21, "ESTAMOS", "blk", 16, WH, 130), (95, 45, "EN EL AIRE", "blk", 14, WH, 150))
linea("goy_colorin", 460, 66, "#20386f", (230, 33, "COLORÍN", "blk", 34, WH, 300))
linea("goy_rivadavia", 360, 72, "#1f4f9e", (180, 28, "RIVADAVIA", "lato", 26, WH, 290), (180, 56, "SEGUROS", "lato", 11, "#9ed0f2", 150))


@sign("goy_mundo", 320, 80, "#f4f3ee")
def _(h):
    h.rect(0, 58, 320, 80, "#e8b821"); h.tx(160, 28, "MUNDO CELULAR", "blk", 24, "#1b3f86", w=292); h.tx(160, 69, "351 - 6848411", "arial", 11, K, w=140)


linea("goy_federico", 760, 100, None, (270, 34, "FEDERICO", "blk", 44, WH, 420), (380, 80, "MUEBLES Y COLCHONES", "arial", 22, "#ffe9a8", 560))
linea("goy_necks", 460, 54, None, (230, 27, "[ NECK'S HAIR SALON ]", "lator", 23, "#5b5f64", 420))
linea("goy_vende", 110, 62, "#c8242a", (55, 19, "RED", "blk", 14, WH, 50), (55, 42, "VENDE", "blk", 17, WH, 90))


@sign("goy_avicola", 260, 130)
def _(h):
    h.oval(130, 65, 126, 62, "#1f6b3a"); h.oval(130, 65, 119, 56, "#f6f5ee"); gallo(h, 58, 104, 0.6)
    h.tx(162, 54, "Avícola", "brush", 34, "#1f6b3a", w=126); h.tx(166, 90, "PROCESADOS", "lato", 11, "#b32a26", w=104)


@sign("goy_danal", 480, 150, "#f4efe9")
def _(h):
    h.rect(0, 0, 480, 7, "#8d5136"); h.rect(0, 143, 480, 150, "#8d5136")
    h.tx(240, 32, "DISTRIBUIDORA", "gill", 19, "#c23a5c", w=270); h.tx(240, 70, "DANAL", "blk", 36, "#b82140", w=300)
    h.tx(240, 104, "VENTAS POR MAYOR Y MENOR", "arial", 11, K, w=330); h.tx(240, 127, "PASTAS · SNACKS · FIAMBRES · QUESOS · ENCURTIDOS", "arial", 9, "#b82140", w=430)


@sign("goy_danal_v", 46, 240, "#bf1f31")
def _(h):
    for i, c in enumerate("DANAL"):
        h.tx(23, 32 + i * 44, c, "blk", 28, WH)


def pizarra(name, *rows):
    @sign(name, 80, 100, "#23292a")
    def _(h):
        h.rect(0, 0, 80, 100, None, 2, "#9a7a50", 5)
        for i, (s, c) in enumerate(rows):
            h.tx(40, 100 * (i + 0.65) / (len(rows) + 0.3), s, "seg", 10, c, w=min(66, 10 * len(s)))


pizarra("goy_oferta1", ("OFERTAS", "#ffe063"), ("CREMOSO", WH), ("YOGURES", "#ff9fb8"))
pizarra("goy_oferta2", ("OFERTAS", "#ffe063"), ("COMBOS", WH), ("PANCHOS", "#ff9a5c"))
pizarra("goy_pizarra", ("HOLA!", "#ffe063"), ("ESTAMOS", WH), ("AL LADO", WH))
pizarra("goy_pollo", ("POLLO", WH), ("ENTERO", WH), ("$19.000", "#ffe063"), ("2 x", WH), ("$36.000", "#ffe063"))
linea("goy_marcas", 420, 56, "#f4f3ee", (55, 28, "Grassetto", "georgiai", 14, "#a8242a", 86), (160, 28, "PALADINI", "blk", 14, "#1b4a9a", 90), (265, 28, "La Paulina", "brush", 20, "#c8242a", 92), (370, 28, "FRIAR", "blk", 16, "#1d6b3a", 70))


@sign("goy_pescaderia", 520, 84, "#8fcbe6")
def _(h):
    h.tx(290, 42, "LA PESCADERÍA", "berl", 36, WH, w=400, ln="#2c6f9c", lw=2.2)
    h.oval(46, 42, 27, 14, WH, "#2c6f9c", 2); h.poly([(68, 42), (86, 26), (86, 58)], WH, "#2c6f9c", 2, False); h.oval(33, 38, 2.6, 2.6, "#2c6f9c")


def bodega(name, w, H, two=False):
    @sign(name, w, H)
    def _(h):
        r = "#ad2f2c"
        if two:
            h.line([(w * 0.12, H * 0.28), (w * 0.3, H * 0.08), (w * 0.5, H * 0.2), (w * 0.7, H * 0.08), (w * 0.9, H * 0.28)], r, H * 0.05)
            h.tx(w / 2, H * 0.44, "La Nueva", "script", H * 0.2, r, w=w * 0.8, ln=r, lw=0.8); h.tx(w / 2, H * 0.78, "Bodega", "script", H * 0.21, r, w=w * 0.74, ln=r, lw=0.8)
        else:
            h.tx(w / 2, H * 0.52, "La Nueva Bodega", "script", H * 0.5, r, w=w * 0.94, ln=r, lw=1)


bodega("goy_bodega", 520, 74)
bodega("goy_bodega2", 280, 150, True)
linea("goy_bodega_r", 110, 104, "#5f5a52", (55, 38, "La Nueva", "script", 20, "#efe6d2", 88), (55, 70, "Bodega", "script", 20, "#efe6d2", 80))
linea("goy_bodega_txt", 300, 60, None, (150, 18, "Vinos  Bebidas", "script", 15, "#ad2f2c", 230), (150, 44, "Fiambrería  Regalos", "script", 14, "#ad2f2c", 260))


@sign("goy_vino", 400, 290, "#8a6048", ppm=70)
def _(h):
    h.oval(270, 150, 170, 150, "#a5795c"); h.rect(0, 226, 400, 290, "#5f3d2d")
    h.poly([(218, 236), (218, 118), (228, 92), (230, 40), (246, 40), (248, 92), (258, 118), (258, 236)], "#2a1518", None, 0, False); h.rect(220, 140, 256, 196, "#efe6d2")
    for x in (312, 352):
        h.oval(x, 120, 19, 30, "#e9d9cf"); h.oval(x, 130, 16, 19, "#7d1b28"); h.rect(x - 2, 148, x + 2, 212, "#e9d9cf"); h.oval(x, 214, 15, 4, "#e9d9cf")
    h.tx(95, 62, "SÉPTIMA", "georgiar", 17, WH, w=130); h.tx(95, 92, "Sera", "script", 17, WH, w=52)
    for i in range(6):
        h.oval(80 + i * 22, 246 + (i % 2) * 9, 14, 9, ("#c4472e", "#d9a24a", "#7f9a4c")[i % 3])


linea("goy_mazapan", 330, 78, "#d9504d", (150, 40, "MAZAPÁN", "gillr", 34, "#fbeee6", 236))


@sign("goy_renault", 330, 78, "#f4f3ee")
def _(h):
    def rombo(x, c):
        h.poly([(x, 12), (x + 19, 39), (x, 66), (x - 19, 39)], None, c, 6, False)
    rombo(32, "#4a4c50"); rombo(300, "#c79a1c"); h.oval(165, 39, 21, 21, "#4a4c50"); h.tx(165, 39, "OLD", "blk", 10, "#e8c23a", w=30)
    for x in (92, 236):
        h.tx(x, 29, "RENAULT", "lato", 13, K, w=74); h.tx(x, 52, "REPUESTOS", "lato", 9, K, w=74)


@sign("goy_sabor", 330, 78, "#c22b46")
def _(h):
    h.tx(120, 12, "03543 431295", "arial", 7, WH, w=90); h.tx(185, 40, "El Rincón del Sabor", "script", 21, "#fff3da", w=220); h.oval(38, 42, 25, 22, "#1d1b1c"); h.tx(38, 42, "SABOR", "blk", 8, "#f0c23a", w=36)
    h.tx(185, 66, "Lomos   pastas   pizzas", "latoi", 9, WH, w=170)


linea("goy_mazapan_v", 34, 160, "#efe3d6", *((17, 14 + i * 22, c, "gill", 12, "#8a3a30", None) for i, c in enumerate("MAZAPÁN")))


@sign("goy_cardozo", 560, 110)
def _(h):
    h.tx(118, 46, "Maxi", "forte", 40, WH, w=150); h.tx(338, 48, "KIOSCO", "berl", 44, WH, w=270); h.tx(410, 92, "Cardozo", "forte", 24, "#58b7e6", w=150, rot=4)


@sign("goy_annie", 480, 150, "#1d1a19", ppm=90)
def _(h):
    huella(h, 92, 58, 3.0, OR); h.tx(300, 46, "ANNIE", "berl", 40, OR, w=170); h.tx(350, 106, "Locuras", "berl", 34, OR, w=220, rot=3); h.tx(104, 122, "pet shop", "berl", 20, WH, w=140)


@sign("goy_annie2", 480, 150, "#1d1a19", ppm=90)
def _(h):
    huella(h, 215, 58, 3.0, OR); h.tx(365, 46, "ANNIE", "berl", 36, OR, w=150); h.tx(372, 98, "Locuras", "berl", 32, OR, w=180, rot=3); h.tx(96, 124, "3543-664540", "arial", 14, WH, w=140)


linea("goy_annie_v", 210, 90, None, (105, 20, "Delivery sin cargo", "latoi", 13, WH, 170), (105, 46, "pet shop", "berl", 13, OR, 80), (105, 76, "FORRAJERÍA", "arial", 12, WH, 130))


@sign("goy_huella", 90, 90)
def _(h): huella(h, 45, 44, 2.2, "#b9b9b4")


# ---------------------------------------------------------------- vereda de numeración par
@sign("goy_rodamax", 1700, 100, "#1e4c9c", ppm=70)
def _(h):
    h.rect(0, 92, 1700, 100, "#f0c62a")
    h.tx(300, 34, "RODAMAX", "blki", 40, "#f3d02c", w=430); h.tx(300, 76, "FRENOS - ACCESORIOS - CONTROL PARA ITV", "arial", 14, WH, w=500)
    h.tx(850, 34, "GOMERÍA", "blk", 34, WH, w=290); h.tx(850, 75, "LUBRICENTRO", "blk", 20, "#f3d02c", w=280)
    for x in (640, 1060):
        h.oval(x, 48, 38, 38, "#17181b"); h.oval(x, 48, 22, 22, "#c9ccd0"); h.oval(x, 48, 7, 7, "#17181b")
    h.tx(1400, 24, "TREN DELANTERO", "blk", 17, WH, w=360); h.tx(1400, 51, "ALINEADO - BALANCEO", "arial", 14, "#f3d02c", w=380); h.tx(1400, 76, "CAMBIO DE LÁMPARAS - CENTRADO DE LLANTAS", "arial", 11, WH, w=520)


@sign("goy_garin", 720, 90, "#1c55a5", ppm=90)
def _(h):
    h.tx(180, 45, "GARIN", "blk", 44, WH, w=290); h.tx(500, 45, "PINTURERÍAS", "lato", 30, WH, w=300)


@sign("goy_tersuave", 170, 84)
def _(h): h.oval(85, 42, 84, 41, WH); h.oval(85, 42, 78, 35, "#d5262d"); h.tx(85, 43, "Tersuave", "latoi", 20, WH, w=126)


@sign("goy_plena", 420, 150)
def _(h): h.tx(210, 58, "plena", "script", 60, "#a9cf4a", w=300, ln="#a9cf4a", lw=1.2); h.tx(210, 124, "pilates & gym", "lator", 21, WH, w=280)


@sign("goy_pilates", 100, 230, "#efeee9")
def _(h):
    h.rect(0, 0, 100, 30, "#8fb53a"); h.oval(50, 78, 11, 12, "#3c4046"); h.line([(50, 92), (46, 130), (74, 146)], "#3c4046", 13); h.line([(48, 100), (22, 84), (12, 60)], "#3c4046", 7)
    for i, s in enumerate(("Pilates", "TRX", "Funcional")):
        h.tx(50, 168 + i * 21, s, "lato", 12, "#4a7a1f")


linea("goy_vivero", 250, 62, "#2f6b3c", (125, 24, "VIVERO", "gara", 24, WH, 130), (125, 49, "BOUTIQUE", "gara", 10, "#d7e6b8", 110))
linea("goy_rapipago", 300, 70, "#22306b", (150, 36, "rapipago", "berl", 32, "#f4c62c", 220))


@sign("goy_cima", 430, 240, "#1b1c1f")
def _(h):
    h.line([(74, 112), (112, 92), (150, 48), (172, 66), (186, 54)], WH, 5, False); h.line([(162, 58), (198, 24), (234, 52), (262, 32), (306, 78), (326, 88), (356, 112)], WH, 5, False)
    h.oval(222, 24, 15, 13, WH); h.line([(210, 28), (222, 22), (234, 26)], "#1b1c1f", 2.4, False)
    h.tx(215, 154, "C I M A", "gara", 62, WH, w=330); h.tx(215, 214, "CASA DE CAFÉ", "gara", 20, WH, w=250, tr=0.12)


@sign("goy_pittsburgh", 560, 90, "#6d1f2c")
def _(h): h.tx(280, 35, "PITTSBURGH", "blk", 36, WH, w=460); h.tx(280, 73, "PINTURAS", "lato", 14, WH, w=210)


@sign("goy_ppg", 170, 110, "#1c62b0")
def _(h):
    h.rect(8, 8, 162, 102, WH); h.tx(85, 48, "PPG", "blk", 44, "#1c62b0", w=130); h.tx(85, 88, "Pittsburgh", "latoi", 11, "#1c62b0", w=110)


linea("goy_ferreteria", 460, 72, "#f6f0f2", (230, 36, "Ferretería Avenida", "cooper", 28, "#c62f6c", 420))
linea("goy_peluq", 220, 56, "#f4f3ee", (110, 28, "PELUQUERÍA", "goth", 18, K, 180))


@sign("goy_hc", 560, 110, "#17181b")
def _(h): h.tx(82, 56, "HC", "blk", 62, "#e33a2b", w=130); h.tx(350, 38, "HARD", "blk", 30, WH, w=170); h.tx(350, 82, "COMPUTACIÓN", "blk", 26, WH, w=350)


@sign("goy_bb", 260, 130, "#17181b")
def _(h):
    g = "#d8b15a"
    h.rect(5, 5, 255, 125, None, 3, g, 2.5); h.tx(130, 60, "B&B", "bod", 54, g, w=160); h.tx(130, 107, "ESTAMPA", "goth", 11, g, w=110)


@sign("goy_vagoneta", 330, 130, "#235fae")
def _(h):
    y = "#f5cf2e"
    h.oval(56, 68, 38, 40, "#f4f1ea", K, 2); h.oval(24, 58, 11, 26, "#7a4a2c", K, 1.5, 12); h.oval(88, 58, 11, 26, "#7a4a2c", K, 1.5, -12)
    for x in (43, 69):
        h.oval(x, 58, 5, 7, K)
    h.oval(56, 78, 9, 6.5, K); h.line([(42, 91), (56, 97), (70, 91)], K, 2.5); h.tx(212, 66, "Vagoneta", "berl", 38, y, w=205)


linea("goy_colazione", 640, 60, "#2a2526", (170, 30, "COLAZIONE", "gara", 30, "#ecd9b4", 270), (480, 31, "PASTELERÍA ARTESANAL", "gara", 14, "#ecd9b4", 290))
linea("goy_maxi", 560, 64, "#f5f4ef", (230, 33, "MAXIKIOSCO - BAR", "blk", 30, "#c8242a", 400), (500, 33, "986", "blk", 34, K, 84))
linea("goy_foto", 170, 60, "#f4d731", (85, 20, "FOTOCOPIAS", "blk", 14, K, 140), (85, 43, "TIMBRADOS", "blk", 13, "#c8242a", 130))


@sign("goy_becerra", 700, 100, "#6f1d28")
def _(h):
    h.oval(62, 50, 42, 42, WH); h.oval(62, 50, 37, 37, None, "#6f1d28", 2); h.poly([(38, 44), (30, 30), (46, 38), (62, 35), (78, 38), (94, 30), (86, 44), (76, 72), (62, 78), (48, 72)], "#6f1d28", None, 0, False)
    h.tx(395, 32, "CARNICERÍA", "lato", 20, WH, w=300); h.tx(395, 70, "BECERRA", "blk", 38, WH, w=400)


linea("goy_villanorte", 300, 60, None, (150, 22, "VILLA NORTE", "gothr", 15, "#55585c", 200), (150, 45, "Goycoechea 1068", "gothr", 7, "#55585c", 110))


@sign("goy_kinleiner", 380, 180, "#df5f92")
def _(h):
    h.rect(0, 110, 380, 180, "#e2769f"); h.oval(190, 46, 30, 27, "#8d2450"); h.tx(190, 46, "K", "blk", 30, "#f6dbe6", w=28); h.tx(190, 100, "KINLEINER", "blk", 26, "#4b2338", w=270); h.tx(190, 138, "INMOBILIARIA", "goth", 13, WH, w=230)


@sign("goy_odalia", 380, 180, "#2f7f8c")
def _(h):
    h.tx(170, 74, "Odalia", "lato", 46, WH, w=210); h.poly([(300, 48), (314, 42), (328, 48), (340, 42), (350, 56), (344, 82), (336, 104), (328, 84), (320, 84), (312, 104), (304, 82)], WH); h.tx(190, 134, "Odontología Integral", "lator", 13, "#d8edf0", w=250)


linea("goy_dietetica", 380, 120, "#eef0e2", (190, 60, "DIETÉTICA", "goth", 28, "#4d7a3a", 270))


@sign("goy_borja", 470, 130, "#1a1b1e")
def _(h):
    h.rect(26, 18, 54, 112, WH, 12)
    for i in range(6):
        h.poly([(29, 30 + i * 14), (51, 22 + i * 14), (51, 28 + i * 14), (29, 36 + i * 14)], "#c8242a" if i % 2 else "#27509a", None, 0, False)
    h.tx(265, 52, "BORJA", "slabx", 50, WH, w=330); h.tx(265, 104, "BARBERÍA", "slab", 17, "#c9c5ba", w=220)


linea("goy_calandria", 190, 50, None, (95, 25, "LA CALANDRIA", "gothr", 13, "#5a5d62", 150))
linea("goy_estufas", 620, 60, "#8f3a2e", (310, 30, "ESTUFAS Y HORNOS A LEÑA EREN", "arial", 24, WH, 590))


def muebles(name, w, *rows):
    """Lona blanca de la mueblería: título y muebles de madera dibujados."""
    @sign(name, w, 240, "#ecebe6", ppm=60)
    def _(h):
        h.tx(w / 2, 26, rows[0], "goth", 16, "#6b5a50", w=min(w * 0.88, 13 * len(rows[0])))
        n, b, c = max(1, round(w / 190)), "#8a5638", "#b98459"
        for i in range(n):
            x, s = w * (i + 0.5) / n, min(70, w / n * 0.42)
            if rows[1] == "logo":
                h.oval(w / 2, 140, 74, 74, None, "#b9b4ab", 5); h.tx(w / 2, 142, "RH", "script", 60, "#b9b4ab"); break
            if i % 2:                       # cama
                h.rect(x - s, 95, x - s + 9, 190, b); h.rect(x - s, 150, x + s, 178, b); h.rect(x - s + 8, 136, x + s, 152, "#e2d3bf"); h.rect(x + s - 8, 130, x + s, 190, b)
            else:                           # mesa y sillas
                h.rect(x - s, 128, x + s, 138, c); h.rect(x - s + 6, 138, x - s + 14, 192, b); h.rect(x + s - 14, 138, x + s - 6, 192, b)
                for k in (-0.45, 0.45):
                    h.rect(x + k * s - 11, 98, x + k * s + 11, 128, b); h.rect(x + k * s - 7, 104, x + k * s + 7, 128, "#ecebe6")


muebles("goy_muebles1", 640, "MUEBLES & COLCHONES", "logo")
muebles("goy_muebles2", 230, "RECIBIMOS", "m")
muebles("goy_muebles3", 400, "MUEBLES ESPECIALES Y A MEDIDA", "m")
muebles("goy_muebles4", 400, "MUEBLES DE COCINA Y COMEDOR", "m")


@sign("goy_cec", 260, 150, "#f4f4f0")
def _(h):
    for a in (0, 60, 120):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        h.line([(60 - 38 * c, 75 - 38 * s), (60 + 38 * c, 75 + 38 * s)], "#1d62b4", 17, False)
    h.tx(176, 75, "CEC", "blki", 46, "#5a5e64", w=130)


# ---------------------------------------------------------------- después del pasaje Córdoba
linea("goy_artesano", 420, 110, None, (210, 22, "ALMACÉN", "cooper", 24, "#2f9a78", 200), (210, 53, "DEL", "cooper", 12, "#2f9a78", 40), (210, 85, "ARTESANO", "cooper", 26, "#2f9a78", 230))


@sign("goy_humo", 1300, 150, "#18191b", ppm=60)
def _(h):
    h.oval(470, 75, 62, 66, "#c8242a"); h.tx(470, 47, "HU", "blk", 44, WH, w=104); h.tx(470, 101, "MO", "blk", 44, WH, w=104)
    h.tx(860, 52, "SABORES", "blk", 26, WH, w=230); h.tx(860, 96, "QUE UNEN", "blk", 26, WH, w=230)


@sign("goy_frutas", 330, 130, "#2f6b52")
def _(h):
    h.rect(0, 0, 330, 34, "#eef0ea"); h.tx(165, 18, "ALMACÉN DE FRUTAS Y VERDURAS", "arial", 11, "#2f6b52", w=300); h.tx(165, 80, "MAC FRUTAS", "blk", 34, WH, w=296, ln="#173a2b", lw=2)


@sign("goy_parada", 130, 50, "#e6ae22")
def _(h): h.oval(20, 25, 13, 13, WH); h.tx(80, 25, "Villa Allende", "lato", 10, WH, w=82)


@sign("goy_parada2", 130, 200, "#2b84ac")
def _(h):
    h.tx(65, 24, "Villa Allende", "lato", 11, WH, w=100); h.rect(12, 50, 118, 188, "#e9ecea"); h.tx(65, 78, "40", "blk", 26, "#2b84ac"); h.tx(65, 106, "CUADRAS", "blk", 11, "#2b84ac", w=80)
    for i in range(5):
        h.rect(24, 124 + i * 12, 106 - i * 9, 129 + i * 12, "#9fb4bd")


@sign("goy_donnatal", 560, 76, "#232222")
def _(h):
    g = "#d9c48a"
    h.oval(82, 40, 23, 25, None, g, 6); h.line([(64, 14), (82, 24), (100, 14)], g, 5); h.tx(330, 38, "DON NATAL", "gara", 38, g, w=370, tr=0.08)


@sign("goy_farmared", 360, 390, "#1658a6", ppm=80)
def _(h):
    h.tx(180, 95, "FARMACIAS", "lator", 38, WH, w=280); h.tx(172, 215, "RED", "blk", 104, "#8fd12e", w=290); h.tx(258, 322, "REAL", "lator", 26, "#8fd12e", w=90)


linea("goy_farmasalud", 430, 130, None, (215, 65, "Salud y Belleza", "brush", 58, WH, 390))
linea("goy_farmaesp", 500, 150, None, (250, 48, "ESPECIALISTAS EN", "lator", 30, WH, 420), (250, 104, "DERMOCOSMÉTICA", "lator", 30, WH, 430))


@sign("goy_ypfful", 900, 130, "#d5d7d9", ppm=60)
def _(h):
    def puntos(x, y, r):
        for k in range(3, int(r / 8)):
            n = int(math.tau * k * 8 / 9)
            for i in range(n):
                a = math.tau * i / n
                h.oval(x + k * 8 * math.cos(a), y + k * 8 * math.sin(a), 2, 2, "#f3f4f5")
    for x, y, r in ((150, 130, 110), (440, 40, 90), (770, 125, 85), (860, 10, 60)):
        puntos(x, y, r)


linea("goy_full", 230, 110, None, (115, 60, "full", "berl", 74, "#3c4046", 205))


# ---------------------------------------------------------------- LTO by littio
@sign("goy_lto", 330, 400, ppm=110)
def _(h):
    w, s = "#f3f2ee", 17
    h.line([(38, 14), (38, 252), (104, 252)], w, s, False); h.line([(98, 14), (202, 14)], w, s, False); h.line([(150, 14), (150, 258)], w, s, False)
    h.poly([(258, 14), (284, 26), (290, 60), (290, 206), (284, 244), (258, 256), (232, 244), (226, 206), (226, 60), (232, 26)], None, w, s, False)
    h.tx(170, 340, "by littio", "bahn", 58, w, w=230)


linea("goy_1186", 90, 34, None, (45, 17, "1186", "gothr", 21, WH, 78))
linea("goy_lto_ch", 90, 50, None, (45, 19, "LTO", "bahn", 24, WH, 44), (45, 42, "by littio", "bahn", 8, WH, 40))


@sign("goy_remera", 70, 74)
def _(h):
    h.poly([(20, 4), (50, 4), (68, 18), (60, 30), (52, 25), (52, 72), (18, 72), (18, 25), (10, 30), (2, 18)], "#f4f3ef", None, 0, False)
    h.line([(20, 4), (35, 11), (50, 4)], "#c4262c", 3); h.line([(60, 30), (68, 18)], "#c4262c", 3, False); h.line([(10, 30), (2, 18)], "#c4262c", 3, False)
    h.tx(35, 32, "LOCAL", "blk", 7, "#c4262c", w=30); h.tx(35, 44, "ICON", "blk", 7, "#c4262c", w=26)


# ---------------------------------------------------------------- paredes pintadas
@sign("goy_mural", 1100, 220, "#d9cdb4", ppm=50)
def _(h):
    r = random.Random(5)
    for i, c in enumerate(("#3f7fb0", "#e0a03a", "#b84a3c", "#5b9a62", "#7a5a9c", "#e6c85a")):
        x = 90 + i * 185
        h.poly([(x + (80 + r.random() * 40) * math.cos(a), 120 + (60 + r.random() * 35) * math.sin(a)) for a in (math.tau * k / 9 for k in range(9))], c)
        h.oval(x + 20, 105, 24, 24, "#f3eee0"); h.line([(x - 60, 160), (x, 130), (x + 70, 170)], "#2b2c30", 6)


@sign("goy_graf", 720, 130, ppm=60)
def _(h):
    for i, p in enumerate(([(0, 10), (120, 0), (110, 45), (140, 60), (110, 118), (10, 120), (20, 65)], [(0, 5), (130, 8), (60, 70), (140, 80), (130, 122), (0, 118), (70, 50), (4, 48)], [(0, 0), (130, 8), (120, 40), (70, 45), (110, 62), (70, 80), (135, 90), (120, 124), (0, 118)], [(0, 4), (48, 0), (50, 40), (100, 0), (145, 14), (90, 60), (150, 110), (105, 128), (52, 84), (46, 122), (2, 118)])):
        h.poly([(20 + i * 172 + x, y + 3) for x, y in p], "#b98a3a", "#2a2320", 8)
