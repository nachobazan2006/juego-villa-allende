"""Carteles de Av. Goycoechea Sur (tramo rotonda de Bodereau -> Del Niágara / Barceló): 76 dibujos propios.

Hechos mirando las 74 capturas de referencia (decisión 67), sin copiar píxeles de fotos ni inventar nombres ilegibles.
Usa únicamente fuentes presentes en Windows estándar y registradas en carteles_base.F.
"""
from __future__ import annotations

import math

from carteles_base import K, RED, WH, coca, sign, whats


def _placa(name, w, h_, bg, *rows, bd=None, bw=3):
    """Cartel rectangular con lista de renglones: (x, y, txt, font, cap, col, ancho)."""
    @sign(name, w, h_, bg)
    def _(h):
        if bd:
            h.rect(bw / 2, bw / 2, w - bw / 2, h_ - bw / 2, None, 0, bd, bw)
        for x, y, s, f, cap, col, wd in rows:
            h.tx(x, y, s, f, cap, col, w=wd)


def _cruz(h, x, y, r, col):
    h.rect(x - r, y - r * 0.34, x + r, y + r * 0.34, col)
    h.rect(x - r * 0.34, y - r, x + r * 0.34, y + r, col)


def _ojales(h, w, alto, n):
    """Ojales de lona: bordes con dobladillo y argollas."""
    h.rect(1, 1, w - 1, alto - 1, None, 0, "#c9ccd0", 1.6)
    for i in range(n + 1):
        for y in (6, alto - 6):
            h.oval(8 + (w - 16) * i / n, y, 2.6, 2.6, "#6f757c"); h.oval(8 + (w - 16) * i / n, y, 1.2, 1.2, "#24262a")


def _rayo(h, x, y, r):
    """Logo de Electro Mundo: disco celeste con el rayo naranja."""
    k = r / 100
    m = h.map(x, y, k)
    h.oval(x, y, r, r, "#15264e"); h.oval(x, y, 92 * k, 92 * k, "#3f97d8"); h.oval(x - 14 * k, y - 16 * k, 70 * k, 68 * k, "#6cb8ea")
    h.poly(m([(34, -98), (-52, 6), (-8, 6), (-40, 98), (54, -16), (8, -16)]), "#15264e", smooth=False)
    h.poly(m([(26, -82), (-38, -1), (6, -1), (-22, 74), (40, -9), (-4, -9)]), "#f0862e", smooth=False)
    h.poly(m([(26, -82), (-38, -1), (-20, -1), (18, -66)]), "#f8c04a", smooth=False)


def _race(h, x, y, k):
    """RACE SPORT con la barra de tres cortes. El renglón chico de abajo no se lee y no va."""
    m = h.map(x, y, k)
    for a, b, c, d in ((0, 30, 18, 4), (34, 66, 36, 40), (70, 112, 54, 76)):
        h.poly(m([(18, a if a else 14), (46, 0 if not a else a - 8), (46, b - 12), (18, b)]), WH, smooth=False)
    h.tx(*m([(214, 34)])[0], "RACE", "agency", 62 * k, WH, w=300 * k, ln=WH, lw=2.0 * k)
    h.tx(*m([(142, 92)])[0], "SPORT", "agency", 32 * k, WH, w=154 * k, ln=WH, lw=0.8 * k)


# ================================================================ BARCELÓ (#001, ya aprobado)

@sign("gs_barcelo", 450, 145)
def _(h):
    """Logo 3D blanco 'COMPLEJO barceló' sobre pared gris oscura, con relieve inferior."""
    sh = "#131519"
    cut = (0, 0, 0, 0)
    h.tx(266, 22, "COMPLEJO", "goth", 13, sh, w=134, tr=0.10)
    h.tx(264, 20, "COMPLEJO", "goth", 13, WH, w=134, tr=0.10)

    def draw_glyphs(dx, dy, col, hole):
        h.rect(20 + dx, 36 + dy, 40 + dx, 124 + dy, col, r=9)
        h.oval(55 + dx, 92 + dy, 33, 33, col)
        if hole:
            h.oval(55 + dx, 92 + dy, 13, 13, cut)
        h.oval(124 + dx, 92 + dy, 32, 33, col)
        h.rect(137 + dx, 60 + dy, 157 + dx, 124 + dy, col, r=8)
        if hole:
            h.oval(123 + dx, 92 + dy, 13, 13, cut)
        h.rect(167 + dx, 60 + dy, 187 + dx, 124 + dy, col, r=8)
        h.pl([(181 + dx, 82 + dy, 18), (192 + dx, 69 + dy, 18), (206 + dx, 68 + dy, 17)], col, 10)
        h.oval(240 + dx, 92 + dy, 31, 33, col)
        if hole:
            h.oval(241 + dx, 92 + dy, 12.5, 13, cut)
            h.poly([(251, 80), (274, 76), (274, 108), (251, 104)], cut, smooth=False)
        h.oval(309 + dx, 92 + dy, 32, 33, col)
        if hole:
            h.oval(309 + dx, 91 + dy, 13, 13, cut)
            h.poly([(315, 97), (343, 97), (342, 109), (316, 106)], cut, smooth=False)
        h.rect(294 + dx, 85 + dy, 340 + dx, 97 + dy, col, r=4)
        h.rect(349 + dx, 36 + dy, 369 + dx, 124 + dy, col, r=9)
        h.oval(409 + dx, 92 + dy, 32, 33, col)
        if hole:
            h.oval(409 + dx, 92 + dy, 12.5, 13, cut)
        h.pl([(414 + dx, 48 + dy, 11.5), (426 + dx, 37 + dy, 11.5)], col, 8)

    draw_glyphs(4, 6, sh, False)
    draw_glyphs(0, 0, WH, True)


@sign("gs_corona", 350, 128)
def _(h):
    """Cartel corpóreo Corona sobre fondo azul marino contorneado con corona dorada arriba."""
    nv, nv2 = "#1a2b4a", "#0e1729"
    gold, gold_hi, gold_dk = "#f0bc26", "#ffe382", "#a87312"
    h.rect(14, 54, 338, 120, nv2, r=24)
    h.rect(10, 50, 334, 116, nv, r=24, line="#283d66", lw=2.2)
    h.poly([(114, 56), (106, 28), (134, 14), (174, 8), (214, 14), (242, 28), (234, 56)], nv2)
    h.poly([(112, 54), (104, 26), (132, 12), (172, 6), (212, 12), (240, 26), (232, 54)], nv)
    h.rect(126, 43, 218, 52, gold_dk, r=3)
    h.rect(126, 41, 218, 49, gold, r=3)
    h.poly([(124, 41), (114, 24), (136, 20), (150, 36), (156, 17), (172, 15), (188, 17), (194, 36), (208, 20), (230, 24), (220, 41)], gold, line=gold_dk, lw=1.6)
    for cx, cy, rx, ry in ((136, 33, 7, 5), (158, 30, 6, 6), (186, 30, 6, 6), (208, 33, 7, 5)):
        h.oval(cx, cy, rx, ry, nv)
    for px in (136, 154, 172, 190, 208):
        h.oval(px, 45, 3.2, 2.2, nv)
    h.rect(170, 7, 174, 17, gold_hi, r=1)
    h.rect(167, 10, 177, 13, gold_hi, r=1)
    for px, py in ((124, 22), (152, 17), (172, 15), (192, 17), (220, 22)):
        h.oval(px, py, 3.2, 3.2, gold_hi)
    for dx, dy, col in ((3, 3, nv2), (0, 0, WH)):
        h.tx(68 + dx, 84 + dy, "C", "georgia", 54, col, w=52, ln=col, lw=1.4)
        h.rect(56 + dx, 63 + dy, 61 + dx, 103 + dy, col, r=1)
        h.tx(206 + dx, 87 + dy, "orona", "georgia", 44, col, w=214, ln=col, lw=1.5)


# ================================================================ CARTELES VIALES (#004 y #069)

@sign("gs_vial_cementerio", 420, 195, "#3e6448")
def _(h):
    h.rect(6, 6, 414, 189, None, 10, WH, 5)
    h.tx(210, 44, "CEMENTERIO PARQUE", "arial", 25, WH, w=366)
    h.tx(148, 98, "LOMAS DE", "arial", 28, WH, w=210)
    h.rect(272, 90, 352, 106, WH)
    h.poly([(346, 74), (386, 98), (346, 122)], WH, smooth=False)
    h.tx(210, 152, "VILLA ALLENDE", "arial", 28, WH, w=330)


@sign("gs_vial_rotonda", 460, 210, "#2f6a46")
def _(h):
    h.rect(6, 6, 454, 204, None, 10, WH, 5)
    h.tx(230, 34, "VILLA ALLENDE", "arial", 22, WH, w=260)
    h.oval(230, 112, 34, 34, None, WH, 8)
    h.line([(230, 188), (230, 146)], WH, 9, False)
    h.line([(196, 112), (144, 112)], WH, 8, False)
    h.poly([(148, 98), (124, 112), (148, 126)], WH, smooth=False)
    h.line([(264, 112), (316, 112)], WH, 8, False)
    h.poly([(312, 98), (336, 112), (312, 126)], WH, smooth=False)
    h.tx(70, 134, "VILLA", "arial", 16, WH, w=72)
    h.tx(70, 158, "RIVERA", "arial", 16, WH, w=88)
    h.tx(70, 182, "INDARTE", "arial", 16, WH, w=102)
    h.tx(390, 146, "CENTRO", "arial", 17, WH, w=96)


# ================================================================ VEREDA NE IMPAR (de norte 1267 a sur 2137)

@sign("gs_gnc_canada", 480, 170, "#e8f2f8")
def _(h):
    # Camisetas celeste/blanca a la izquierda + caja azul GNC LA CAÑADA a la derecha
    for i in range(5):
        h.rect(14 + i * 24, 22, 26 + i * 24, 148, "#6bb3e0")
    h.oval(74, 86, 30, 30, WH); h.tx(74, 88, "10", "blk", 24, "#1b325c", w=34)
    h.rect(155, 16, 464, 102, "#193366", r=8)
    h.tx(242, 58, "GNC", "blk", 44, WH, w=136)
    h.tx(382, 58, "LA CAÑADA", "blk", 24, "#f07e22", w=142)
    h.tx(310, 136, "COMBUSTIBLES", "arial", 20, "#193366", w=250)


@sign("gs_gnc_box", 180, 90, "#1b4f9c", ppm=150)
def _(h):
    h.rect(5, 5, 175, 85, None, 5, WH, 3)
    h.tx(90, 46, "GNC", "blk", 47, WH, w=140)


@sign("gs_salida", 200, 64, "#7a4a2a")
def _(h):
    h.tx(84, 32, "SALIDA", "arial", 24, WH, w=120)
    h.poly([(154, 16), (186, 32), (154, 48)], WH, smooth=False)


@sign("gs_marin", 540, 150, "#f3f4f6")
def _(h):
    h.rect(4, 4, 536, 146, None, 0, "#24498a", 3)
    h.rect(10, 10, 138, 140, "#1e4b94")
    h.oval(74, 75, 48, 48, RED, line="#f3c622", lw=4)
    h.tx(74, 75, "MARIN", "blk", 18, "#f3c622", w=74)
    h.tx(338, 44, "BATERÍAS MARÍN", "blki", 36, RED, w=364)
    h.line([(156, 74), (520, 74)], RED, 3, False)
    h.tx(338, 100, "OPTIMO RENDIMIENTO", "georgiai", 20, "#1e4b94", w=330)
    h.tx(446, 128, "desde 1978", "arial", 15, "#2b2e34", w=128)


_placa("gs_baterias_muro", 280, 66, "#dcc35a", (140, 34, "baterias", "arial", 38, "#2e6ea6", 230))


@sign("gs_disco_totem", 260, 260)
def _(h):
    h.oval(130, 130, 126, 126, "#8d9298")
    h.oval(130, 130, 118, 118, "#d4232a")
    h.oval(130, 130, 108, 108, None, WH, 3)
    h.tx(130, 132, "DiSCO", "segblk", 66, WH, w=196)


@sign("gs_disco_est", 56, 260, "#cf232a")
def _(h):
    h.oval(28, 30, 20, 20, None, WH, 3.5)
    h.tx(28, 30, "E", "blk", 20, WH, w=16)
    for i, ch in enumerate("ESTACIONAMIENTO"):
        h.tx(28, 66 + i * 12.5, ch, "blk", 10, WH, w=5 if ch == "I" else 13)


@sign("gs_reinacarlota", 320, 135, "#f5f4f0")
def _(h):
    h.rect(3, 3, 317, 132, None, 0, "#d88ca4", 2)
    h.poly([(145, 28), (149, 15), (156, 22), (160, 13), (164, 22), (171, 15), (175, 28)], "#d46a8c")
    h.tx(160, 66, "Reina Carlota", "prist", 40, "#242224", w=260)
    h.tx(160, 110, "PASTELERÍA Y CHOCOLATERÍA", "goth", 11, "#5c585a", w=276)


@sign("gs_autoexpress", 320, 95, "#192233")
def _(h):
    h.tx(96, 34, "AUTO", "blki", 28, "#72b8e8", w=120)
    h.tx(96, 68, "EXPRESS", "blki", 22, WH, w=146)
    h.tx(242, 28, "03543", "arial", 15, "#a9c6de", w=74)
    h.tx(236, 66, "435-500", "blk", 28, WH, w=134)


@sign("gs_valkiria", 320, 130, "#e56a1e")
def _(h):
    # Emblema de alas oscuras + VALKIRIA
    for s in (-1, 1):
        h.poly([(160, 44), (160 + s * 28, 22), (160 + s * 68, 18), (160 + s * 52, 38), (160 + s * 22, 50)], "#1f1c1a")
    h.oval(160, 38, 10, 14, "#1f1c1a")
    h.tx(160, 92, "VALKIRIA", "georgia", 32, "#1f1c1a", w=250, tr=0.08)


@sign("gs_acindar", 460, 105, "#1b4448")
def _(h):
    h.poly([(0, 0), (335, 0), (290, 105), (0, 105)], "#db5b2b", smooth=False)
    h.tx(86, 54, "Red", "segb", 40, "#2b2f33", w=92)
    h.tx(212, 54, "Acindar", "segb", 40, WH, w=162)


_placa("gs_ferrocons", 400, 105, "#1c4850", (200, 54, "Ferrocons", "segb", 46, WH, 310))


@sign("gs_amanogar", 380, 95, "#f4f4f2")
def _(h):
    h.rect(18, 18, 76, 77, "#c92b27", r=6)
    h.tx(47, 48, "A", "blk", 38, WH, w=36)
    h.tx(226, 49, "AMANOGAR", "blk", 34, "#c92b27", w=262)


@sign("gs_buenosdias", 340, 120, "#f5f6f8")
def _(h):
    h.poly([(0, 0), (340, 0), (340, 22), (0, 36)], "#2484c6", smooth=False)
    h.tx(170, 62, "Buenos Días", "segblk", 38, "#1b3e7a", w=292)
    h.tx(170, 100, "Supermercado", "segb", 20, "#2484c6", w=196)


@sign("gs_oregon", 260, 110, "#1c1e22")
def _(h):
    h.rect(18, 14, 242, 64, "#cf242a", r=16)
    h.tx(130, 39, "OREGON", "blk", 30, WH, w=194)
    h.tx(130, 88, "Hunter", "blki", 20, WH, w=116)


@sign("gs_papa", 280, 115, "#f2f3f5")
def _(h):
    h.tx(140, 22, "MIGUEL ANGEL", "arial", 14, "#1e4b94", w=176)
    h.tx(114, 68, "PAPA", "georgia", 46, "#1b3d82", w=174)
    h.oval(236, 66, 26, 26, "#f0c224", line="#1b3d82", lw=2)
    h.tx(236, 66, "50", "blk", 22, "#1b3d82", w=32)
    h.rect(14, 98, 266, 108, "#e86a1c")


@sign("gs_echo", 260, 110, "#1c1e22")
def _(h):
    for i in range(3):
        h.poly([(18 + i * 16, 62), (30 + i * 16, 18), (40 + i * 16, 18), (28 + i * 16, 62)], "#e85a1c", smooth=False)
    h.tx(158, 40, "ECHO", "blk", 34, WH, w=160)
    h.tx(130, 88, "SENSEI", "blk", 20, "#f2c424", w=136)


@sign("gs_bridgestone", 440, 85, "#cfd3d8")
def _(h):
    h.tx(54, 43, "B", "blki", 52, "#1b1d20", w=46)
    h.poly([(46, 18), (72, 18), (58, 38)], RED, smooth=False)
    h.tx(256, 44, "BRIDGESTONE", "blki", 34, "#1b1d20", w=328)


@sign("gs_altovillage", 280, 150, "#d6dade")
def _(h):
    h.rect(4, 4, 276, 146, None, 6, "#8c9298", 3)
    h.pl([(104, 30, 7), (126, 18, 8), (150, 34, 8), (174, 22, 7)], "#2f8f94", 8)
    h.tx(140, 68, "ALTO", "georgia", 36, "#484d54", w=150, tr=0.08)
    h.tx(140, 116, "VILLAGE", "georgia", 32, "#484d54", w=230, tr=0.06)


_placa("gs_nelson", 300, 110, "#1b2e59", (150, 56, "NELSON", "blk", 44, WH, 246))


@sign("gs_abierto_pm", 320, 88, "#a81d4e")
def _(h):
    _cruz(h, 38, 44, 22, "#e0243c")
    h.tx(186, 44, "ABIERTO", "blk", 38, WH, w=224)


@sign("gs_delmilagro", 420, 100, "#b02062")
def _(h):
    h.tx(176, 36, "FARMACIA", "blk", 34, WH, w=264)
    h.tx(364, 38, "24 Hs.", "arial", 22, WH, w=86)
    h.tx(210, 78, "del Milagro", "free", 32, "#ffe6f0", w=186)


@sign("gs_andreani", 420, 92, "#cf232a")
def _(h):
    h.oval(58, 46, 28, 28, None, WH, 5)
    h.tx(58, 46, "A", "blk", 28, WH, w=26)
    h.tx(248, 46, "ANDREANI", "goth", 36, WH, w=282, tr=0.06)


@sign("gs_iptel", 340, 96, "#5a2478")
def _(h):
    h.rect(0, 0, 220, 96, "#ef6c1e")
    h.tx(110, 48, "+ internet + TV", "segb", 22, WH, w=194)
    h.tx(280, 48, "iptel", "segblk", 34, WH, w=96)


@sign("gs_landi", 340, 96, "#f4f5f6")
def _(h):
    h.tx(96, 48, "LANDI", "blk", 38, "#c9242b", w=156)
    h.oval(214, 48, 20, 20, None, K, 3); h.tx(214, 48, "VW", "arial", 16, K, w=26)
    h.poly([(264, 24), (280, 48), (264, 72), (248, 48)], None, line=K, lw=3, smooth=False)
    h.oval(312, 48, 18, 18, None, K, 3); h.tx(312, 48, "NISSAN", "arial", 8, K, w=32)


@sign("gs_eucaliptus", 220, 120, "#3b3e42")
def _(h):
    h.oval(110, 32, 16, 16, "#d9b86c")
    h.tx(110, 82, "Los Eucaliptus", "georgiai", 24, "#efe6cf", w=192)


@sign("gs_skay", 360, 150, "#231d1c")
def _(h):
    h.rect(0, 0, 220, 150, "#231c1a")
    h.tx(110, 20, "SÁBADO 24 ENERO", "arial", 11, WH, w=156)
    h.tx(110, 66, "SKAY", "georgia", 44, "#d62828", w=176, ln=WH, lw=2)
    h.tx(110, 108, "y los Fakires", "free", 28, WH, w=164)
    h.rect(220, 0, 360, 150, "#8ed0ec")
    h.tx(290, 34, "Naranja X", "segblk", 20, "#ef6a1e", w=116)
    h.rect(232, 74, 348, 118, "#d62828", r=4)
    h.tx(290, 96, "VERANO", "blk", 20, WH, w=96)


@sign("gs_cloro", 340, 125, "#1f82c4")
def _(h):
    for i in range(6):
        h.oval(40 + i * 54, 30 + (i % 2) * 55, 34, 18, "#3399db")
    h.tx(166, 48, "CLORO", "blk", 52, WH, w=288, ln="#cf232a", lw=6)
    h.tx(212, 98, "Super", "free", 44, "#13294b", w=146, ln=WH, lw=3)


_placa("gs_lagarez", 260, 90, None,
       (130, 26, "COMPLEJO", "goth", 22, "#e5e3dc", 196),
       (130, 66, "LAGAREZ 1731", "goth", 24, "#e5e3dc", 242))


@sign("gs_todosusp", 1060, 260, "#f3f4f2", ppm=78)
def _(h):
    """Lona blanca, azul y roja en diagonal. El reparto de los colores es a ojo: en la foto la tapa el sol."""
    h.poly([(560, 260), (690, 0), (1060, 0), (1060, 260)], "#1d4f9e", smooth=False)
    h.poly([(745, 260), (875, 0), (960, 0), (830, 260)], WH, smooth=False)
    h.poly([(830, 260), (960, 0), (1060, 0), (1060, 260)], "#d0262c", smooth=False)
    h.tx(94, 96, "t", "blki", 104, "#183e7a", w=62)
    h.tx(176, 96, "s", "blki", 104, "#d0262c", w=86)
    h.tx(318, 204, "TODO SUSPENSIÓN", "blki", 44, "#183e7a", w=520)
    _ojales(h, 1060, 260, 9)


@sign("gs_corven", 380, 80, "#32363c")
def _(h):
    h.tx(70, 40, "CORVEN", "blk", 24, "#f2c422", w=112)
    h.rect(144, 14, 214, 66, "#e5e7ea"); h.tx(179, 40, "SKF", "blk", 24, "#1e4b94", w=54)
    h.rect(226, 14, 366, 66, "#e5e7ea"); h.tx(296, 40, "CAPEMI", "blk", 24, "#1e4b94", w=116)


@sign("gs_arriero", 380, 105, "#e6dec8")
def _(h):
    h.rect(3, 3, 377, 102, None, 0, "#7a5234", 3)
    h.tx(190, 40, "EL ARRIERO", "georgia", 38, "#c82428", w=320)
    h.tx(190, 82, "CARNICERÍA Y VERDULERÍA", "blk", 16, "#1f1d1b", w=340)


@sign("gs_todocerdo", 300, 105, "#3a2620")
def _(h):
    h.oval(150, 42, 34, 28, "#f2ebe4")
    h.rect(30, 62, 270, 94, "#cf232a", r=4)
    h.tx(150, 78, "TODO CERDO", "blk", 22, WH, w=212)


_placa("gs_piz_carne", 150, 210, "#1d2024",
       (75, 32, "ALITAS 3Kg", "segr", 18, "#f3c622", 126),
       (75, 62, "$5999", "seg", 24, WH, 98),
       (75, 112, "COSTILLA", "segr", 18, "#f3c622", 118),
       (75, 144, "$7900", "seg", 24, WH, 98),
       (75, 184, "CHORIZO", "segr", 17, WH, 112), bd="#7a5438", bw=6)


@sign("gs_pollo_lena", 300, 96, "#f5f3ee")
def _(h):
    h.tx(150, 50, "Pollo a la Leña", "free", 48, "#cf2428", w=272, ln="#cf2428", lw=1.5)


_placa("gs_radiadores", 280, 105, "#f3f4f6",
       (140, 34, "RADIADORES", "blk", 28, "#c92428", 248),
       (140, 78, "PINO", "blk", 32, "#1e3d78", 130), bd="#c92428", bw=3)


@sign("gs_hueveria", 300, 86, "#ecd836")
def _(h):
    h.oval(38, 48, 18, 14, WH); h.oval(48, 32, 9, 9, WH)
    h.poly([(56, 30), (63, 33), (56, 36)], "#e05a1e", smooth=False)
    h.tx(182, 45, "LA HUEVERÍA", "blk", 30, "#1f7a3a", w=214, ln=WH, lw=3)


@sign("gs_tacos", 340, 84, "#f6f2e8")
def _(h):
    h.tx(78, 44, "TACOS", "blk", 32, "#d63224", w=126)
    h.oval(170, 42, 22, 22, "#e86a1c")
    h.tx(262, 44, "HOT DOG", "blk", 30, "#d63224", w=138)


@sign("gs_allocco", 460, 128, "#f4f5f7")
def _(h):
    h.pl([(24, 18, 6), (160, 10, 7), (310, 18, 6)], "#1e4e9c", 8)
    h.pl([(150, 22, 5), (300, 14, 6), (436, 22, 5)], "#cf232a", 8)
    h.tx(230, 46, "TALLER · ALLOCCO", "blk", 26, "#2c3036", w=388)
    h.rect(8, 68, 452, 98, "#cf232a")
    h.tx(230, 83, "CARROCERRIA Y PINTURA", "arial", 18, WH, w=380)
    h.tx(230, 114, "GOYCOCHEA 1977", "arial", 14, "#23262b", w=210)


@sign("gs_ferremar", 520, 130, "#e0322c")
def _(h):
    h.tx(260, 46, "FERREMAR", "blki", 56, "#181a1e", w=430, ln=WH, lw=5)
    h.rect(0, 92, 520, 130, "#191b1f")
    h.tx(260, 111, "BULONERIA | REPUESTOS | SANITARIOS | PINTURERIA", "arial", 15, WH, w=496)


_placa("gs_ferreteria", 340, 72, "#dc322c", (170, 37, "FERRETERIA", "blk", 38, WH, 304), bd="#b5b8be", bw=5)


@sign("gs_pupy", 360, 120, "#23252a")
def _(h):
    h.tx(108, 34, "PUPY", "georgia", 28, "#f0d27a", w=120)
    h.tx(108, 72, "FOOD", "georgia", 32, WH, w=142)
    h.rect(210, 8, 352, 62, "#5b3b8c", r=6)
    h.tx(281, 36, "Nutribon", "segblk", 24, WH, w=124)
    h.rect(210, 70, 352, 112, WH, r=4)
    h.tx(281, 91, "RAZA · KEN-L", "blk", 18, "#cf232a", w=126)


@sign("gs_laprevia", 200, 115, "#191b1f")
def _(h):
    h.tx(100, 44, "la previa", "free", 44, WH, w=164)
    h.tx(100, 88, "Imperial", "georgiai", 20, "#d8c084", w=116)


_placa("gs_ferrucci", 340, 110, "#eceee9",
       (170, 36, "FERRUCCI", "blk", 34, "#1e509a", 272),
       (170, 80, "MÁRMOLES", "blk", 30, "#1e509a", 272))


@sign("gs_emun", 340, 125, "#1b64b0")
def _(h):
    h.rect(4, 4, 336, 121, None, 0, "#9aa0a8", 3)
    for dy in (34, 58, 82):
        h.rect(34, dy - 7, 88, dy + 7, WH, r=2)
    h.tx(206, 58, "MUN", "blk", 62, WH, w=206)


# ================================================================ VEREDA SW PAR (de norte 1289 a sur 2150)

@sign("gs_larotonda", 430, 122, "#c6262a", ppm=150)
def _(h):
    h.rect(5, 5, 425, 117, None, 4, WH, 2.4)
    h.tx(215, 30, "REPUESTOS", "arial", 22, WH, w=236, tr=0.06)
    h.tx(217, 81, '"LA ROTONDA"', "blk", 40, "#6d1013", w=384, ln="#6d1013", lw=1.5)
    h.tx(215, 79, '"LA ROTONDA"', "blk", 40, WH, w=384)


@sign("gs_naranjax", 320, 130, "#f4f6f8")
def _(h):
    h.rect(0, 0, 320, 130, None, 0, "#cf2828", 8)
    h.poly([(190, 8), (312, 8), (312, 122), (230, 122)], "#bfe5f7", smooth=False)
    h.tx(112, 38, "Naranja X", "segblk", 28, "#ef6a1e", w=178)
    h.tx(120, 92, "15%   25%", "blk", 34, "#ef6a1e", w=186)


@sign("gs_monk", 190, 190, "#17181b", ppm=130)
def _(h):
    h.tx(95, 80, "MONK", "goth", 36, "#e9ebee", w=146, tr=0.12)
    h.tx(95, 124, "TALLER", "goth", 13, "#d9dce0", w=86, tr=0.22)


@sign("gs_embragues", 320, 150, "#e6dec8")
def _(h):
    h.tx(160, 32, "EMBRAGUES", "blk", 32, "#f6f5f0", w=284, ln="#585a5e", lw=3)
    h.rect(24, 62, 296, 138, None, 4, "#3a3836", 2)
    h.tx(160, 80, "Auto EXPRESS", "blki", 22, "#24262a", w=216)
    h.tx(160, 116, "435 500", "blk", 30, "#1a1c1f", w=188)


@sign("gs_electromundo", 860, 80, "#1c1a26", ppm=95)
def _(h):
    h.tx(222, 41, "ELECTRO", "agency", 46, "#f2f3f8", w=352, tr=0.04)
    h.tx(588, 41, "MUNDO", "agency", 46, "#cbd63a", w=316, tr=0.08)
    _rayo(h, 806, 40, 34)


@sign("gs_electro_rayo", 200, 200, ppm=130)
def _(h):
    _rayo(h, 100, 100, 97)


@sign("gs_villavet", 440, 86, "#f4f5f6")
def _(h):
    h.tx(114, 44, "Veterinaria", "blk", 32, WH, w=196, ln=K, lw=4)
    h.line([(224, 12), (224, 74)], "#9aa0a6", 2, False)
    h.tx(316, 44, "VILLA VET", "blk", 30, WH, w=164, ln=K, lw=4)
    h.oval(414, 50, 12, 16, K); h.oval(414, 30, 9, 9, K)


@sign("gs_vidrios", 275, 195, "#1d2150", ppm=165)
def _(h):
    # edificio vidriado de esquina redonda: dibujo propio
    h.rect(148, 0, 275, 195, "#8fb8e6")
    for i in range(14):
        x0, x1 = 160 + i * i * 0.0 + i * 8.3, 160 + (i + 1) * 8.3
        k = math.sin(math.pi * (i + 0.6) / 15)
        h.poly([(x0, 195), (x0, 34 - 26 * k), (x1, 34 - 26 * math.sin(math.pi * (i + 1.6) / 15)), (x1, 195)], "#%02x%02x%02x" % (round(28 + 50 * k), round(62 + 78 * k), round(140 + 80 * k)), smooth=False)
        h.line([(x0, 195), (x0, 34 - 26 * k)], "#24356f", 0.9, False)
    for j in range(11):
        h.line([(160 + i * 5.8, 22 + j * 17 - 20 * math.sin(math.pi * i / 20)) for i in range(21)], "#1f2d63", 1.6, False)
    h.poly([(0, 0), (150, 0), (170, 195), (0, 195)], "#1d2150", smooth=False)
    h.poly([(0, 62), (34, 58), (104, 112), (160, 195), (138, 195), (88, 128), (0, 96)], "#3f8fe0", smooth=False)
    for i, s in enumerate(("LAMINADOS", "TEMPLADOS", "MAMPARAS", "ESPEJOS", "FABRICA DVH")):
        y = 23 + i * 37
        h.rect(12, y - 7, 26, y + 7, None, 2.5, WH, 1.8); h.line([(16, y + 3), (22, y - 3)], WH, 1.8, False)
        h.tx(38, y, s, "lato", 12.5, WH, al="l")
    _ojales(h, 275, 195, 5)


@sign("gs_piedritas", 600, 175, "#2b1d16", ppm=100)
def _(h):
    # manuscrita gruesa y despareja: cada letra sube, baja y se inclina un poco
    def fila(s, x0, x1, y, cap, grande):
        an = [{"i": 0.5, "I": 0.5, "r": 0.72, "t": 0.72, "s": 0.8, " ": 0.45, "L": 0.95, "P": 1.15}.get(c, 1.0) for c in s]
        xs = [x0 + (x1 - x0) * (sum(an[:i]) + an[i] / 2) / sum(an) for i in range(len(s))]
        for i, (c, x) in enumerate(zip(s, xs)):
            if c != " ":
                k = 1.22 if c.isupper() and grande else 1.0
                h.tx(x, y + (-1.5, 1.8, 0.4, -0.8, 1.2)[i % 5], c, "maian", cap * k, "#f6f0e2", rot=(3, -2, 2, -3, 1)[i % 5], ln="#f6f0e2", lw=cap * 0.055)
    fila("PARRILLA", 178, 452, 42, 32, False)
    fila("Las Piedritas", 52, 560, 118, 54, True)


_placa("gs_karu", 150, 74, "#191b1e", (75, 38, "KARÚ", "goth", 30, WH, 114))


@sign("gs_cerrajeria", 820, 254, "#f09a24", ppm=92)
def _(h):
    h.tx(254, 80, "CÓRDOBA", "blk", 72, "#7c1216", w=440, ln="#7c1216", lw=5)
    h.tx(250, 76, "CÓRDOBA", "blk", 72, "#c01f26", w=440, ln="#f6e042", lw=5)
    whats(h, 74, 190, 34)
    h.tx(290, 192, "351 6981227", "blk", 44, "#8a4a08", w=346)
    h.tx(287, 189, "351 6981227", "blk", 44, WH, w=346)
    for i, s in enumerate(("CERRAJERÍA 24 HS", "ALARMAS · 4x4")):
        y = 76 + i * 102
        h.rect(500, y - 37, 796, y + 37, "#b81d24", 8, "#f6e042", 3)
        h.tx(648, y, s, "arial", 29, WH, w=264)
    _ojales(h, 820, 254, 8)


@sign("gs_okey", 320, 96, "#383c42")
def _(h):
    for y in (16, 80):
        h.line([(12, y), (308, y)], "#565b63", 2, False)
    h.tx(160, 48, "OKEY", "blk", 52, WH, w=226)


@sign("gs_financiero", 580, 138, "#88cf36", ppm=115)
def _(h):
    h.rect(7, 7, 573, 131, None, 5, "#193666", 2.2)
    h.tx(246, 70, "CENTRO FINANCIERO", "blk", 38, "#193666", w=438)
    h.oval(522, 69, 39, 39, "#247a38", line=WH, lw=4)
    h.tx(522, 69, "$", "blk", 42, WH, w=29)


@sign("gs_race", 700, 185, "#f1f2f4", ppm=105)
def _(h):
    g = "#3c4450"
    h.rect(0, 137, 700, 185, "#d3262b")
    for s, x0, x1 in (("MENZI", 62, 268), ("ALMADA", 402, 646)):
        h.tx(x0, 65, s[0], "gara", 50, g, al="l")
        a = 68 if s[0] == "M" else 55
        h.tx((x0 + a + x1) / 2, 69, s[1:], "gara", 40, g, w=x1 - x0 - a)
    h.oval(334, 68, 54, 54, None, line=g, lw=3)
    h.tx(334, 70, "MA", "tw", 32, g, w=80, ln=g, lw=0.8)
    h.tx(350, 161, "EQUIPAMIENTOS", "arial", 25, WH, w=560, tr=0.55)


@sign("gs_jgl", 260, 115, "#2b2e33")
def _(h):
    h.tx(130, 36, "JGL", "blk", 40, WH, w=136)
    h.rect(14, 70, 246, 104, "#1e56a8", r=3)
    h.tx(130, 87, "BATERÍAS", "blk", 20, WH, w=164)


@sign("gs_bolanos", 590, 255, "#eef0f1", ppm=105)
def _(h):
    """Silueta de espalda en trazo negro. "Fisiatría" sale del relevamiento; hay un tercer renglón que no se lee y no va."""
    n = "#24262b"
    for t in ([(118, 26, 3), (114, 46, 6), (106, 66, 4), (120, 78, 5), (142, 92, 4)], [(106, 70, 3), (84, 86, 4), (62, 100, 5), (54, 124, 7), (46, 160, 6), (34, 198, 8), (22, 232, 3)],
              [(142, 92, 4), (160, 110, 7), (168, 140, 5), (184, 176, 5), (202, 212, 6), (212, 240, 2)], [(128, 104, 3), (138, 132, 9), (134, 166, 13), (142, 200, 9), (150, 238, 3)],
              [(76, 128, 3), (84, 160, 5), (82, 192, 4), (76, 238, 3)], [(104, 84, 2), (110, 120, 3), (110, 170, 3), (108, 214, 2)]):
        h.pl(t, n)
    h.tx(384, 56, "Lic. Pablo Bolaños", "forte", 40, "#c6cacf", w=372, ln="#2f3238", lw=2.2)
    h.tx(384, 128, "Kinesiología", "forte", 28, "#c6cacf", w=222, ln="#2f3238", lw=1.7)
    h.tx(384, 186, "Fisiatría", "forte", 28, "#c6cacf", w=154, ln="#2f3238", lw=1.7)


@sign("gs_seguros", 300, 135, "#1a3566")
def _(h):
    h.oval(150, 42, 24, 24, None, "#c9d2e0", 3)
    h.tx(150, 88, "Organización", "segb", 20, WH, w=184)
    h.tx(150, 114, "Centro", "segb", 20, WH, w=110)


@sign("gs_seguros_v", 58, 220, "#1a3566")
def _(h):
    h.rect(0, 0, 58, 30, "#cf232a")
    for i, ch in enumerate("SEGUROS"):
        h.tx(29, 50 + i * 24, ch, "blk", 20, WH, w=32)


@sign("gs_sepelios", 380, 119, "#f2f5f8", ppm=135)
def _(h):
    h.rect(0, 0, 380, 41, "#4aa3d8")
    h.rect(0, 41, 380, 43.5, "#1b4a8a")
    h.tx(190, 20.5, "SALAS VELATORIAS", "blk", 19, WH, w=316)
    h.tx(190, 81, "SEPELIOS", "blk", 47, "#1b4a8a", w=330)


_placa("gs_dagostino", 300, 80, "#eae2ce", (150, 42, "Casa D'Agostino", "georgiai", 28, "#5a3e28", 258), bd="#8a6b4e", bw=2)





@sign("gs_durlock", 220, 210, ppm=125)
def _(h):
    """Pintado sobre el muro amarillo: sólo las letras y el hexágono."""
    n = "#17181a"
    h.poly([(110, 6), (145, 25), (145, 62), (110, 82), (75, 62), (75, 25)], n, smooth=False)
    y = (0, 0, 0, 0)
    h.poly([(75, 30), (75, 35), (97, 48), (110, 40), (123, 48), (145, 35), (145, 30), (123, 42), (110, 34), (97, 42)], y, smooth=False)
    h.tx(110, 112, "DURLOCK", "agency", 32, n, w=204, ln=n, lw=0.5)
    h.tx(110, 156, "MATERIALES", "arial", 14, n, w=112)
    h.tx(110, 191, "Y MANO DE OBRA", "arial", 14, n, w=150)


@sign("gs_lubricentro", 340, 130, "#1b1d21")
def _(h):
    h.tx(170, 28, "LUBRICENTRO", "blk", 26, "#f2c624", w=276)
    for r in range(2):
        for c in range(8):
            if (r + c) % 2 == 0:
                h.rect(90 + c * 20, 50 + r * 12, 110 + c * 20, 62 + r * 12, WH)
    h.tx(170, 98, "MECÁNICA INTEGRAL", "arial", 18, WH, w=282)


@sign("gs_kapa", 490, 310, "#34373d", ppm=100)
def _(h):
    h.rect(62, 26, 122, 137, "#eeb72a"); h.rect(62, 153, 122, 266, WH)
    h.poly([(196, 26), (263, 26), (209, 142), (272, 266), (202, 266), (136, 142)], WH, smooth=False)
    h.tx(362, 112, "APA", "goth", 84, WH, w=232)
    h.rect(236, 170, 478, 175, "#eeb72a")
    h.tx(478, 194, "INSTALACIONES", "arial", 21, "#e6e8ea", w=226, al="r")
    h.tx(478, 226, "SANITARIAS", "arial", 21, "#e6e8ea", w=168, al="r")


_placa("gs_aserrados", 420, 64, "#f3f4f5", (210, 33, "COLORADO · ASERRADOS", "blk", 24, "#1e509a", 378))


@sign("gs_deportivo", 360, 148, "#1c67b4", ppm=135)
def _(h):
    for i in range(60):
        k = i / 59
        h.rect(i * 6, 0, i * 6 + 6.5, 148, "#%02x%02x%02x" % (round(24 + 96 * k ** 1.5), round(92 + 94 * k ** 1.2), round(172 + 52 * k)))
    for p, c in (([(0, 0), (26, 0), (0, 26)], "#e08a2c"), ([(0, 22), (22, 44), (0, 66)], "#c8382e"), ([(22, 40), (38, 56), (14, 82), (0, 68)], "#9cc044"),
                 ([(0, 72), (20, 92), (0, 112)], "#3b9a56"), ([(0, 100), (22, 122), (0, 144)], "#d2552c"), ([(0, 148), (12, 134), (26, 148)], "#7a3a8c")):
        h.poly(p, c, smooth=False)
    for i, s in enumerate(("CENTRO DE", "DESARROLLO", "DEPORTIVO")):
        h.tx(50, 36 + i * 32, s, "lato", 21, WH, al="l", ln=WH, lw=1.0)
    h.rect(236, 18, 342, 42, WH)
    h.tx(289, 30, "VILLA ALLENDE", "arial", 11, "#2a62b0", w=92)


_placa("gs_algarrobo", 420, 78, "#e6dec8", (210, 40, "MUEBLES DE ALGARROBO", "blk", 26, "#8c2228", 384), bd="#8c2228", bw=2)


@sign("gs_cocacola", 280, 86, "#cf2228")
def _(h):
    coca(h, 140, 43, 210, WH)


@sign("gs_farmacia_llano", 320, 80, "#f4f5f6")
def _(h):
    h.oval(46, 40, 24, 24, "#248c46")
    _cruz(h, 46, 40, 14, WH)
    h.tx(192, 42, "Farmacia", "segblk", 36, "#248c46", w=206)


_placa("gs_moto", 260, 74, "#d63224", (130, 38, "Moto", "blki", 38, "#f5d426", 140))
_placa("gs_lagranja", 340, 78, "#1d1f23", (170, 40, "LA GRANJA", "narrow", 38, WH, 248))


# ================================================================ RELEVAMIENTO DE FOTOS (decisión 91)










@sign("gs_nuevolook", 400, 40, "#17181b")
def _(h):
    h.tx(200, 21, "NUEVO LOOK", "blk", 24, "#f2c81e", w=300, tr=0.06)


@sign("gs_obleas", 300, 40, "#2f8a4a")
def _(h):
    h.tx(92, 21, "OBLEAS", "blk", 22, "#f6e042", w=140)
    h.tx(232, 21, "GNC", "blk", 24, WH, w=84)


@sign("gs_personal", 640, 140, "#1fb4d8")
def _(h):
    h.oval(560, 70, 120, 120, "#38c6e6")
    h.oval(560, 70, 66, 66, "#1fb4d8")
    h.tx(230, 72, "Personal", "segblk", 58, WH, w=340)


@sign("gs_bridge_b", 110, 150, "#cf232a")
def _(h):
    h.rect(6, 6, 104, 144, None, 0, WH, 4)
    h.tx(55, 76, "B", "blki", 84, WH, w=66)


@sign("gs_race_sport", 250, 95, "#cf232a", ppm=140)
def _(h):
    _race(h, 14, 14, 0.62)


@sign("gs_lona_gimnasio", 280, 100, "#f1efe6")
def _(h):
    h.rect(0, 0, 280, 16, "#1e58a6")
    h.rect(0, 84, 280, 100, "#1e58a6")
    h.tx(140, 51, "GIMNASIO", "blk", 34, "#1e58a6", w=236)


@sign("gs_lona_folklore", 280, 100, "#b8342c")
def _(h):
    for i in range(14):
        h.poly([(i * 20, 0), (i * 20 + 20, 0), (i * 20 + 10, 14)], "#f0c22c", smooth=False)
    h.tx(140, 56, "FOLKLORE", "georgia", 34, WH, w=234)


@sign("gs_aviso_azul", 640, 170, "#2a62b0")
def _(h):
    h.poly([(0, 170), (0, 96), (320, 170)], "#3f7ccc", smooth=False)


@sign("gs_aviso_claro", 640, 160, "#e9eef0")
def _(h):
    h.poly([(420, 0), (640, 0), (640, 160), (340, 160)], "#d8432c", smooth=False)
    h.oval(520, 80, 42, 42, "#f2c81e")


@sign("gs_marcas", 3180, 310, "#e9ebec", ppm=66)
def _(h):
    """Banda de vinilo de KAPA: sólo las marcas que se leen en las fotos; las dos ilegibles van como recuadro liso."""
    am, os_, cl, g = "#e3cf3e", "#5c6168", "#b9bdc1", "#454b52"
    h.rect(0, 0, 3180, 165, am)
    h.poly([(2010, 165), (2110, 0), (2620, 0), (2520, 165)], os_, smooth=False)
    h.poly([(2520, 165), (2620, 0), (3180, 0), (3180, 165)], cl, smooth=False)
    for x in (2010, 2520):
        h.poly([(x - 34, 165), (x + 66, 0), (x + 100, 0), (x, 165)], "#f4f5f5", smooth=False)
    h.poly([(0, 0), (150, 0), (52, 155), (150, 310), (0, 310)], "#34373d", smooth=False)
    h.poly([(150, 0), (206, 0), (108, 155), (206, 310), (150, 310), (52, 155)], "#f4f5f5", smooth=False)
    y = 238
    h.tx(460, y + 8, "Rotoplas", "lato", 40, g, w=190, rot=4)
    for i in range(3):
        h.pl([(352, 226 - i * 15, 3), (384, 200 - i * 13, 9), (424, 194 - i * 11, 3)], g)
    h.rect(775, 196, 835, 284, "#a4a9ae", 3)
    h.tx(1120, y, "SEÑORIAL", "gill", 40, g, w=216)
    h.tx(1490, y - 8, "Roca", "lato", 60, g, w=176)
    h.pl([(1408, 276, 5), (1470, 284, 10), (1572, 274, 5)], g)
    h.tx(1810, y, "FV", "gothi", 74, g, w=104)
    h.pl([(2128, 204, 4), (2122, 240, 10), (2102, 262, 12), (2084, 250, 6)], g); h.pl([(2128, 204, 4), (2148, 238, 6), (2130, 266, 5)], g)
    h.tx(2256, y, "MOZART", "arial", 36, g, w=186)
    h.tx(2560, y, "AWADUCT", "narrow", 56, g, w=216, ln=g, lw=1.5); h.rect(2452, 196, 2668, 201, g); h.rect(2452, 276, 2668, 281, g)
    h.rect(2766, 194, 2902, 282, None, 0, "#8d9298", 3); h.rect(2776, 204, 2892, 262, "#7d8a86")
    h.tx(3044, y, "Piazza", "arial", 48, g, w=176)

# ================================================================ ZONAS DEL DOCUMENTO DEL 31/12/2026 (decisión 97)

@sign("gs_gera", 670, 155, "#d3302f", ppm=110)
def _(h):
    h.tx(335, 42, "MAXIKIOSCO - DESPENSA", "goth", 34, WH, w=600, ln=WH, lw=1.5)
    h.tx(335, 104, "El Gera", "brush", 62, WH, w=330, ln=WH, lw=2)


@sign("gs_gera_chico", 230, 78, "#d3302f")
def _(h):
    h.tx(115, 14, "MAXIKIOSCO", "goth", 13, WH, w=170)
    h.tx(115, 40, "El Gera", "brush", 23, WH, w=120)
    h.tx(115, 62, "FIAMBRES - BEBIDAS", "narrow", 7, WH, w=140); h.tx(115, 72, "LÁCTEOS - HELADOS", "narrow", 7, WH, w=140)


def _vertical(name, txt):
    @sign(name, 30, 160, "#1c1d20", ppm=130)
    def _(h):
        p = 148 / len(txt)
        for i, c in enumerate(txt):
            h.tx(15, 6 + p * (i + 0.5), c, "arial", min(13, p * 0.72), WH)


for _n, _t in (("gs_v_lacteos", "LÁCTEOS"), ("gs_v_fiambres", "FIAMBRES"), ("gs_v_cigarrillo", "CIGARRILLO"), ("gs_v_panchos", "PANCHOS")):
    _vertical(_n, _t)


@sign("gs_gorda", 830, 60, "#cf2430", ppm=90)
def _(h):
    d = "#2a1a1c"
    for x in (52, 640):
        h.tx(x, 20, "MI", "blk", 24, d, w=44); h.tx(x, 42, "GORDA", "goth", 8, d, w=46); h.tx(x, 53, "BELLA", "goth", 8, d, w=46)
    h.tx(345, 31, "GORDA BELLA", "goth", 34, d, w=470, ln=d, lw=1)


@sign("gs_gorda_logo", 235, 172, "#d8303a", ppm=130)
def _(h):
    d = "#2a1a1c"
    h.poly([(56, 14), (74, 14), (98, 46), (122, 14), (140, 14), (140, 90), (118, 90), (118, 52), (98, 78), (78, 52), (78, 90), (56, 90)], d, smooth=False)
    h.rect(152, 14, 174, 90, d)
    h.tx(117, 116, "GORDA", "goth", 25, d, w=140, ln=d, lw=0.8); h.tx(117, 149, "BELLA", "goth", 25, d, w=132, ln=d, lw=0.8)


@sign("gs_motorep", 800, 60, "#c4261f", ppm=90)
def _(h):
    h.tx(300, 25, "Moto Repuestos", "blki", 28, "#f3c23a", w=430, ln="#3a0f0c", lw=2)
    h.rect(0, 47, 800, 60, "#efe3b8"); h.tx(330, 53.5, "IMPORTADOS     ACCESORIOS     CASCOS     CUBIERTAS", "narrow", 7, "#4a2a1a", w=560)
    for x in (610, 676):
        h.oval(x, 30, 13, 13, None, 0, "#1b1c1f", 4)
    h.poly([(612, 26), (632, 12), (662, 14), (678, 28), (650, 32), (628, 32)], "#1b1c1f")


@sign("gs_bijou", 840, 58, "#17181c", ppm=90)
def _(h):
    o = "#d9a63c"
    h.pl([(330, 30, 2), (352, 8, 4), (372, 24, 5), (350, 38, 3), (396, 20, 3), (420, 32, 4), (446, 14, 3), (470, 32, 4), (520, 12, 2)], o)      # el nombre en cursiva no se lee
    h.tx(300, 48, "BIJOU", "slab", 11, o, w=76); h.tx(560, 48, "ACCESORIOS", "slab", 11, o, w=140)


@sign("gs_oroplata", 200, 56, "#2a3036")
def _(h):
    h.tx(100, 18, "COMPRO ORO", "arial", 17, "#5a86f0", w=180); h.tx(100, 41, "Y PLATA", "arial", 17, "#5a86f0", w=120)


@sign("gs_farma_k", 62, 62)
def _(h):
    h.oval(31, 31, 30, 30, "#1f6a48"); h.rect(12, 26, 50, 36, "#e8a23a"); h.rect(26, 12, 36, 50, "#e8a23a"); h.tx(32, 31, "K", "blk", 19, WH)


@sign("gs_coca_magia", 320, 120, "#d3222c")
def _(h):
    coca(h, 160, 48, 185); h.tx(160, 98, "Magia de Verdad", "arial", 12, WH, w=150)


@sign("gs_constantina", 320, 145, "#cc1f29")
def _(h):
    h.tx(160, 52, "KIOSCO - BAR", "arial", 26, WH, w=235); h.tx(160, 93, "“CONSTANTINA”", "arial", 26, WH, w=278)


@sign("gs_coca_blanca", 62, 19, ppm=200)
def _(h):
    coca(h, 31, 9.5, 56)


@sign("gs_coca_afiche", 95, 115, "#d3222c")
def _(h):
    coca(h, 47, 28, 74); h.tx(47, 49, "Magia de Verdad", "arial", 5, WH, w=56)
    for y, t in ((68, "Visita sorpresa,"), (79, "picadas"), (90, "& Coca-Cola.")):
        h.tx(44, y, t, "arial", 6.5, WH, w=len(t) * 4)


@sign("gs_coca_botellas", 50, 75, "#d3222c", ppm=160)
def _(h):
    for x in (11, 25, 39):
        h.poly([(x - 2, 12), (x + 2, 12), (x + 5, 30), (x + 4, 60), (x - 4, 60), (x - 5, 30)], "#2a1210"); h.rect(x - 5, 32, x + 5, 44, "#e8e2dc"); h.rect(x - 2, 8, x + 2, 12, WH)


_placa("gs_kiosco", 80, 24, "#1d1416", (40, 12, "KIOSCO", "arial", 13, "#ff4a3c", 66))


@sign("gs_lomos", 910, 160, "#f1ece8", ppm=85)
def _(h):
    r, d = "#c8303a", "#fdfbf8"
    for x, y, s, cap, w in ((190, 48, "DELIVERY", 38, 230), (225, 104, "03543-436380", 40, 370), (720, 46, "LOMOS", 40, 210)):
        h.tx(x, y, s, "blk", cap, d, w=w, rot=2, ln=r, lw=9); h.tx(x, y, s, "blk", cap, d, w=w, rot=2)
    h.poly([(450, 120), (500, 84), (640, 78), (800, 92), (870, 118), (800, 134), (600, 138)], "#d9a59a"); h.poly([(480, 112), (560, 94), (760, 98), (840, 116), (640, 124)], "#b03a34")
    h.tx(740, 146, "ME GUSTA", "arial", 12, "#5a2a2a", w=130)
    _ojales(h, 910, 160, 10)


@sign("gs_powerade", 230, 34, "#17191c")
def _(h):
    h.tx(115, 17, "POWERADE", "blki", 18, WH, w=180)


@sign("gs_emun2", 480, 215, "#1f74cf", ppm=110)
def _(h):
    for dy in (44, 68, 92):
        h.rect(70, dy - 8, 122, dy + 8, WH, r=2)
    h.tx(262, 68, "MUN", "blk", 62, WH, w=250)
    h.tx(262, 134, "Iluminación", "arialr", 17, WH, w=130)
    h.rect(0, 166, 480, 215, "#1b62b4"); h.oval(276, 190, 12, 12, None, 0, WH, 3); h.tx(378, 190, "3512614126", "arial", 20, WH, w=160)


_placa("gs_2013", 50, 20, None, (25, 10, "2013", "times", 14, "#d8d4c8", 44))


@sign("gs_doble5", 560, 160, ppm=80)
def _(h):
    a, r = "#1f4356", "#c8463a"
    h.tx(62, 80, "D", "blk", 120, a, w=100)
    h.oval(168, 80, 54, 54, "#f4f4f0", 0, a, 12); h.poly([(168, 56), (190, 72), (182, 98), (154, 98), (146, 72)], a, smooth=False)
    for t in range(5):
        c, s = math.cos(math.radians(-90 + 72 * t)), math.sin(math.radians(-90 + 72 * t))
        h.poly([(168 + 50 * c - 14 * s, 80 + 50 * s + 14 * c), (168 + 50 * c + 14 * s, 80 + 50 * s - 14 * c), (168 + 36 * c, 80 + 36 * s)], a, smooth=False)
    h.tx(345, 80, "BLE", "blk", 120, a, w=235); h.tx(512, 80, "5", "blk", 120, r, w=82)


@sign("gs_escudo_d5", 160, 175, ppm=110)
def _(h):
    e = [(8, 14), (44, 22), (80, 8), (116, 22), (152, 14), (154, 80), (132, 132), (80, 170), (28, 132), (6, 80)]
    h.poly(e, "#24406e", smooth=False)
    h.poly([(152, 26), (154, 80), (132, 132), (108, 150), (18, 116), (12, 100)], "#f2f2ee", smooth=False)
    h.poly([(153, 62), (154, 80), (132, 132), (80, 170), (28, 132), (22, 122)], "#c04038", smooth=False)
    h.tx(66, 46, "D5", "blk", 30, WH, w=62)


@sign("gs_sentiloco", 430, 86, ppm=130)
def _(h):
    x = 12
    for c, col in zip("SENTILOCO", ("#7fd0b4", "#d8584a", "#d8584a", "#d8584a", "#d8584a", "#e8e6e0", "#e8e6e0", "#7fd0b4", "#7fd0b4")):
        w = 18 if c == "I" else 43
        h.tx(x + w / 2, 43, c, "bodc", 66, col, w=w, ln=col, lw=2.5)
        x += w + 5
    h.rect(0, 41, 430, 44, "#33363b")


@sign("gs_mural_boina", 270, 275, "#25272b", ppm=100)
def _(h):
    g = ("#e4e7ea", "#c2c7cc", "#969ca3", "#646a71", "#3b3f45", "#17191c")
    h.poly([(40, 275), (62, 222), (110, 200), (170, 202), (222, 224), (250, 275)], g[3], smooth=False)
    h.poly([(98, 206), (138, 246), (182, 208), (196, 226), (150, 275), (122, 275), (84, 224)], g[0], smooth=False)
    for i in range(6):
        h.pl([(118 + i * 8, 250, 1.5), (120 + i * 7, 275, 1.5)], g[3])
    h.poly([(104, 176), (176, 176), (180, 216), (140, 240), (100, 214)], g[2])
    h.poly([(76, 96), (204, 96), (206, 146), (190, 182), (160, 208), (122, 208), (92, 182), (74, 146)], g[1])
    h.poly([(150, 100), (204, 96), (206, 146), (190, 182), (160, 208), (146, 206), (166, 170)], g[2])
    h.oval(70, 142, 8, 17, g[2]); h.oval(210, 142, 8, 17, g[3])
    h.poly([(46, 98), (40, 66), (74, 30), (140, 14), (206, 30), (240, 66), (234, 98), (186, 86), (140, 82), (94, 86)], g[3])
    for x0, x1, c in ((66, 84, g[4]), (92, 104, g[1]), (118, 124, g[4]), (140, 140, g[1]), (164, 158, g[4]), (188, 176, g[1]), (214, 196, g[4])):
        h.pl([(x0, 84, 7), ((x0 + x1) / 2, 54, 5), (140 + (x1 - 140) * 0.3, 20, 2)], c)
    h.poly([(58, 104), (94, 88), (140, 83), (186, 88), (222, 104), (190, 112), (140, 106), (90, 112)], g[5])
    for x in (112, 168):
        h.poly([(x - 19, 126), (x, 119), (x + 19, 126), (x + 16, 133), (x - 16, 133)], g[4]); h.oval(x, 129, 4, 4, g[5]); h.oval(x - 5, 128, 2.5, 2, g[0]); h.pl([(x - 22, 117, 4), (x + 20, 115, 4)], g[5])
    h.poly([(134, 128), (146, 128), (154, 162), (140, 169), (126, 162)], g[0]); h.pl([(126, 163, 3), (140, 169, 4), (154, 162, 3)], g[3])
    h.poly([(118, 184), (140, 179), (164, 184), (142, 193)], g[3]); h.pl([(116, 185, 2), (166, 184, 2)], g[5])
    h.pl([(154, 187, 4.5), (178, 202, 4.5)], WH); h.oval(179, 203, 3, 3, g[2])


@sign("gs_mural_sombrero", 190, 260, "#232528", ppm=100)
def _(h):
    g = ("#dfe3e6", "#b9bec3", "#8d9399", "#5d6268", "#383b40", "#16181a")
    h.poly([(48, 260), (60, 226), (130, 226), (146, 260)], g[3]); h.poly([(52, 108), (138, 108), (136, 168), (118, 214), (95, 228), (72, 214), (54, 168)], g[1])
    h.poly([(96, 110), (138, 108), (136, 168), (118, 214), (96, 226)], g[2])
    h.poly([(20, 112), (44, 90), (54, 40), (92, 22), (130, 36), (144, 88), (170, 108), (132, 120), (95, 112), (56, 120)], g[2]); h.poly([(50, 82), (95, 74), (142, 82), (144, 94), (95, 86), (48, 96)], g[4])
    for x in (76, 114):
        h.poly([(x - 14, 138), (x, 131), (x + 14, 138), (x, 146)], g[0]); h.oval(x, 138, 5, 5, g[5]); h.pl([(x - 17, 126 + (x < 95) * -2, 5), (x + 15, 126 + (x < 95) * 5, 6)], g[5]); h.pl([(x - 13, 151, 2), (x + 13, 152, 2)], g[3])
    h.poly([(88, 140), (102, 140), (112, 172), (95, 180), (78, 172)], g[0]); h.pl([(66, 184, 3), (78, 180, 8), (95, 184, 5), (112, 180, 8), (124, 184, 3)], g[4])
    h.pl([(78, 200, 3), (95, 197, 3), (112, 200, 3)], g[5])
    for x, y in ((62, 176), (128, 176)):
        h.pl([(x, y - 14, 2), (x + (4 if x < 95 else -4), y, 3), (x + (2 if x < 95 else -2), y + 20, 2)], g[3])


@sign("gs_graffiti", 300, 150, ppm=90)
def _(h):
    """Garabato propio: trazos sueltos, no la firma de la foto."""
    c = "#dfe1e2"
    for p in ([(20, 120), (34, 30), (72, 34), (40, 74), (84, 116)], [(92, 110), (112, 52), (132, 112)], [(98, 88), (128, 84)], [(148, 116), (142, 58), (182, 60), (150, 90)], [(196, 44), (190, 112)], [(228, 40), (222, 112)],
              [(190, 80), (228, 76)], [(272, 58), (244, 70), (246, 104), (280, 108), (290, 74), (268, 58)], [(16, 134), (150, 126), (292, 132)]):
        h.pl([(x, y, 6.5) for x, y in p], c)


@sign("gs_graffiti2", 150, 110)
def _(h):
    c = "#b9b6ae"
    for p in ([(12, 60), (30, 24), (52, 44), (24, 74), (56, 92)], [(62, 84), (70, 30), (92, 40), (74, 60), (98, 88)], [(104, 30), (100, 86), (134, 78), (138, 40), (108, 34)], [(8, 100), (80, 72), (142, 98)]):
        h.pl([(x, y, 3) for x, y in p], c)


@sign("gs_oxido", 450, 95, "#9a4a28", ppm=90)
def _(h):
    """Cartel oxidado: lo que decía no se lee, quedan manchas de pintura."""
    for i in range(46):
        x, y = (i * 97) % 450, (i * 41) % 95
        h.poly([(x, y), (x + 30, y - 7), (x + 48, y + 6), (x + 18, y + 13)], ("#b8623a", "#7c3820", "#c98a62", "#8f4426")[i % 4])
    h.poly([(70, 22), (240, 18), (360, 26), (372, 52), (330, 66), (96, 62), (62, 48)], "#8d8278"); h.poly([(90, 28), (220, 25), (350, 32), (350, 46), (110, 50)], "#a59a8e")
    for x in (150, 176, 204, 232, 262):
        h.pl([(x, 34, 2), (x + 8, 40, 3), (x - 2, 46, 2)], "#d2c8bb")
    for x in (398, 422):
        h.pl([(x, 8, 5), (x + 4, 84, 9)], "#d8cbbc")
    h.rect(2, 2, 448, 93, None, 0, "#4a2416", 4)


@sign("gs_puerta_oxido", 370, 245, "#9c4a2a", ppm=90)
def _(h):
    """Portón de chapa de tres hojas con el sol y las hojas pintadas, ya oxidado."""
    for i in range(70):
        x, y = (i * 83) % 370, (i * 59) % 245
        h.poly([(x, y), (x + 22, y - 10), (x + 34, y + 12), (x + 8, y + 20)], ("#ad5832", "#86401f", "#b86a42", "#75371f")[i % 4])
    c = "#bfa389"
    h.poly([(104, 60), (180, 128), (262, 40), (262, 90), (200, 160), (262, 200), (262, 240), (104, 240), (104, 190), (160, 150)], c, smooth=False)
    for i in range(7):
        a = math.radians(180 + i * 30)
        h.pl([(182, 150, 3), (182 + 78 * math.cos(a), 150 + 78 * math.sin(a), 6)], "#8a4a2c")
    h.pl([(20, 60, 6), (60, 110, 14), (84, 200, 5)], c); h.pl([(16, 130, 4), (44, 170, 10), (60, 232, 4)], c)
    h.pl([(330, 40, 5), (292, 100, 13), (320, 160, 5)], c); h.pl([(352, 90, 5), (314, 150, 12), (344, 215, 5)], c)
    for x in (96, 268):
        h.rect(x - 3, 0, x + 3, 245, "#2a1a14")
    h.rect(210, 100, 216, 160, "#22252a"); h.rect(1, 1, 369, 244, None, 0, "#3a2018", 5)


@sign("gs_tejido", 300, 190, ppm=85)
def _(h):
    for i in range(-20, 32):
        h.pl([(i * 10, 0, 1.0), (i * 10 + 190, 190, 1.0)], "#8f979b", 2); h.pl([(i * 10 + 190, 0, 1.0), (i * 10, 190, 1.0)], "#a3aaad", 2)


@sign("gs_red", 1100, 630, ppm=38)
def _(h):
    for i in range(37):
        h.rect(i * 30.5 - 2.0, 0, i * 30.5 + 2.0, 630, "#4a5256")
    for i in range(22):
        h.rect(0, i * 30 - 2.0, 1100, i * 30 + 2.0, "#4a5256")


@sign("gs_red_arco", 300, 180, ppm=80)
def _(h):
    for i in range(-12, 22):
        h.pl([(i * 15, 0, 1.6), (i * 15 + 180, 180, 1.6)], "#eceeee", 2); h.pl([(i * 15 + 180, 0, 1.6), (i * 15, 180, 1.6)], "#eceeee", 2)


@sign("gs_reflejo", 190, 270, ppm=45)
def _(h):
    """Vidrio templado: sólo los reflejos, para que se vea lo de atrás."""
    c = "#d3e6e2"
    h.pl([(20, 236, 3), (96, 60, 3)], c, 2); h.pl([(44, 236, 6), (120, 60, 6)], c, 2); h.pl([(120, 240, 3), (168, 128, 3)], c, 2)


def _colgante(name, cols):
    @sign(name, 290, 400, ppm=48)
    def _(h):
        import random
        r = random.Random(name)
        for i in range(44):
            x, y = r.uniform(4, 286), r.uniform(0, 210)
            ln = r.uniform(60, 180)
            h.pl([(x, y, 2.5), (x + r.uniform(-8, 8), y + ln * 0.5, 6), (x + r.uniform(-14, 14), y + ln, 3)], cols[i % len(cols)])
            for _j in range(9):
                u = r.random()
                h.oval(x + r.uniform(-10, 10), y + ln * u, r.uniform(3, 6), r.uniform(3, 6), cols[(i + _j) % len(cols)])


_colgante("gs_colgante_v", ("#8f86b8", "#a99fd0", "#6f7f7a", "#7d72ae"))
_colgante("gs_colgante_a", ("#7f8fb4", "#95a5c8", "#6f8a7c", "#7480b0"))
