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


_placa("gs_gnc_box", 180, 90, "#1b4f9c", (90, 46, "GNC", "blk", 46, WH, 136), bd=WH, bw=4)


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


@sign("gs_todosusp", 520, 130, "#183e7a")
def _(h):
    h.poly([(330, 130), (395, 0), (450, 0), (385, 130)], WH, smooth=False)
    h.poly([(385, 130), (450, 0), (520, 0), (520, 130)], "#cf232a", smooth=False)
    h.tx(56, 48, "t", "blki", 54, WH, w=32)
    h.tx(96, 48, "s", "blki", 54, "#e02b2f", w=42)
    h.tx(180, 98, "TODO SUSPENSIÓN", "blki", 26, WH, w=308)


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

_placa("gs_larotonda", 320, 96, "#c6262a",
       (160, 26, "REPUESTOS", "arial", 18, WH, 186),
       (160, 66, '"LA ROTONDA"', "blk", 28, WH, 286))


@sign("gs_naranjax", 320, 130, "#f4f6f8")
def _(h):
    h.rect(0, 0, 320, 130, None, 0, "#cf2828", 8)
    h.poly([(190, 8), (312, 8), (312, 122), (230, 122)], "#bfe5f7", smooth=False)
    h.tx(112, 38, "Naranja X", "segblk", 28, "#ef6a1e", w=178)
    h.tx(120, 92, "15%   25%", "blk", 34, "#ef6a1e", w=186)


_placa("gs_monk", 180, 110, "#17181b", (90, 56, "MON<", "goth", 44, WH, 146))


@sign("gs_embragues", 320, 150, "#e6dec8")
def _(h):
    h.tx(160, 32, "EMBRAGUES", "blk", 32, "#f6f5f0", w=284, ln="#585a5e", lw=3)
    h.rect(24, 62, 296, 138, None, 4, "#3a3836", 2)
    h.tx(160, 80, "Auto EXPRESS", "blki", 22, "#24262a", w=216)
    h.tx(160, 116, "435 500", "blk", 30, "#1a1c1f", w=188)


_placa("gs_electromundo", 380, 84, "#24272c", (190, 43, "ELECTRO MUNDO", "blk", 32, WH, 336))


@sign("gs_electro_rayo", 180, 180, "#24272c")
def _(h):
    h.oval(90, 90, 72, 72, "#1f6fb8", line="#f2c424", lw=6)
    h.oval(90, 90, 52, 52, "#cf242a")
    h.poly([(98, 36), (66, 94), (92, 94), (78, 144), (116, 82), (90, 82)], "#f6d636", smooth=False)


@sign("gs_villavet", 440, 86, "#f4f5f6")
def _(h):
    h.tx(114, 44, "Veterinaria", "blk", 32, WH, w=196, ln=K, lw=4)
    h.line([(224, 12), (224, 74)], "#9aa0a6", 2, False)
    h.tx(316, 44, "VILLA VET", "blk", 30, WH, w=164, ln=K, lw=4)
    h.oval(414, 50, 12, 16, K); h.oval(414, 30, 9, 9, K)


@sign("gs_vidrios", 240, 175, "#1f5a8a")
def _(h):
    for i, s in enumerate(("LAMINADOS", "TEMPLADOS", "MAMPARAS", "ESPEJOS", "FABRICA DVH")):
        h.oval(22, 24 + i * 31, 5, 5, "#6ad2f0")
        h.tx(132, 24 + i * 31, s, "arial", 18, WH, w=186)


_placa("gs_piedritas", 360, 105, "#2b1d16",
       (180, 28, "PARRILLA", "georgia", 22, "#efe6d4", 180),
       (180, 74, "Las Piedritas", "georgia", 36, "#f6f0e2", 312), bd="#5a3e2e", bw=3)


_placa("gs_karu", 150, 74, "#191b1e", (75, 38, "KARÚ", "goth", 30, WH, 114))


@sign("gs_cerrajeria", 420, 130, "#f09a24")
def _(h):
    h.tx(130, 40, "CÓRDOBA", "blk", 36, "#b81d24", w=224, ln="#f6e042", lw=3)
    whats(h, 40, 96, 18)
    h.tx(148, 96, "351 6981227", "blk", 22, WH, w=168)
    for i, s in enumerate(("CERRAJERÍA 24 HS", "ALARMAS · 4x4")):
        h.rect(256, 20 + i * 50, 408, 56 + i * 50, "#b81d24", r=4)
        h.tx(332, 38 + i * 50, s, "arial", 15, WH, w=138)


@sign("gs_okey", 320, 96, "#383c42")
def _(h):
    for y in (16, 80):
        h.line([(12, y), (308, y)], "#565b63", 2, False)
    h.tx(160, 48, "OKEY", "blk", 52, WH, w=226)


@sign("gs_financiero", 360, 86, "#88cf36")
def _(h):
    h.tx(152, 43, "CENTRO FINANCIERO", "blk", 24, "#193666", w=272)
    h.oval(324, 43, 24, 24, "#247a38", line=WH, lw=2.5)
    h.tx(324, 43, "$", "blk", 26, WH, w=18)


@sign("gs_race", 440, 135, "#f3f4f6")
def _(h):
    h.tx(220, 26, "MENZI ALMADA", "georgia", 24, "#23262b", w=280)
    h.rect(0, 52, 440, 82, "#eb6e1e")
    h.tx(220, 67, "EQUIPAMIENTOS", "arial", 18, WH, w=246)
    h.rect(0, 82, 440, 135, "#cf232a")
    for x in (48, 66):
        h.poly([(x, 130), (x + 14, 88), (x + 22, 88), (x + 8, 130)], WH, smooth=False)
    h.tx(236, 108, "RACE", "blki", 36, WH, w=180)


@sign("gs_jgl", 260, 115, "#2b2e33")
def _(h):
    h.tx(130, 36, "JGL", "blk", 40, WH, w=136)
    h.rect(14, 70, 246, 104, "#1e56a8", r=3)
    h.tx(130, 87, "BATERÍAS", "blk", 20, WH, w=164)


@sign("gs_bolanos", 280, 155, "#f4f5f6")
def _(h):
    h.tx(140, 30, "Lic. Pablo Bolaños", "georgia", 22, "#5c6066", w=246)
    h.rect(0, 62, 280, 155, "#191b1f")
    h.pl([(46, 140, 12), (88, 78, 12), (130, 138, 12)], WH, 6)
    h.pl([(130, 138, 12), (172, 78, 12), (214, 140, 12), (242, 98, 12)], "#5be038", 6)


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


@sign("gs_sepelios", 320, 100, "#f2f5f8")
def _(h):
    h.rect(0, 0, 320, 34, "#4aa3d8")
    h.tx(160, 17, "SALAS VELATORIAS", "arial", 16, WH, w=256)
    h.tx(160, 68, "SEPELIOS", "blk", 38, "#1b4a8a", w=268)


_placa("gs_dagostino", 300, 80, "#eae2ce", (150, 42, "Casa D'Agostino", "georgiai", 28, "#5a3e28", 258), bd="#8a6b4e", bw=2)


@sign("gs_mf", 420, 100, "#1c1e22")
def _(h):
    h.tx(68, 50, "MF", "georgia", 50, "#d62828", w=98)
    h.tx(268, 50, "CONSTRUCCIONES", "arial", 24, WH, w=268)


_placa("gs_durlock", 260, 86, "#f0c424", (130, 44, "DURLOCK", "blk", 34, "#1a1c1f", 218))


@sign("gs_lubricentro", 340, 130, "#1b1d21")
def _(h):
    h.tx(170, 28, "LUBRICENTRO", "blk", 26, "#f2c624", w=276)
    for r in range(2):
        for c in range(8):
            if (r + c) % 2 == 0:
                h.rect(90 + c * 20, 50 + r * 12, 110 + c * 20, 62 + r * 12, WH)
    h.tx(170, 98, "MECÁNICA INTEGRAL", "arial", 18, WH, w=282)


@sign("gs_kapa", 340, 130, "#2b2e33")
def _(h):
    h.rect(18, 18, 34, 96, "#ef6e1e")
    h.tx(78, 56, "K", "blk", 58, WH, w=54)
    h.tx(198, 56, "APA", "blk", 52, "#b5bac0", w=160)
    h.tx(178, 108, "INSTALACIONES SANITARIAS", "arial", 14, WH, w=292)


_placa("gs_aserrados", 420, 64, "#f3f4f5", (210, 33, "COLORADO · ASERRADOS", "blk", 24, "#1e509a", 378))


@sign("gs_deportivo", 340, 140, "#1c58a6")
def _(h):
    h.rect(240, 0, 340, 140, "#f3f5f7")
    h.oval(290, 70, 28, 28, "#4aa3d8")
    h.tx(120, 34, "CENTRO DE", "blk", 22, WH, w=186)
    h.tx(120, 70, "DESARROLLO", "blk", 22, WH, w=206)
    h.tx(120, 106, "DEPORTIVO", "blk", 22, WH, w=194)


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

@sign("gs_akrova", 520, 96)
def _(h):
    h.tx(260, 36, "AKROVA", "blk", 44, WH, w=330, tr=0.10)
    h.tx(260, 80, "ACADEMIA DE GIMNASIA", "goth", 13, WH, w=330, tr=0.08)


@sign("gs_marina", 400, 72)
def _(h):
    h.tx(200, 38, "Marina I", "goth", 44, WH, w=300)


@sign("gs_vidrios_canete", 420, 80)
def _(h):
    h.tx(210, 42, "Vidrios Cañete", "segblk", 40, "#1f5a8a", w=380)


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


@sign("gs_race_sport", 200, 104, "#cf232a")
def _(h):
    for x in (18, 34):
        h.poly([(x, 92), (x + 20, 14), (x + 29, 14), (x + 9, 92)], WH, smooth=False)
    h.tx(128, 38, "RACE", "blki", 32, WH, w=118)
    h.tx(128, 76, "SPORT", "blki", 20, WH, w=104)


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
    h.tx(320, 66, "ESPACIO DISPONIBLE", "blk", 40, WH, w=540)
    h.tx(320, 124, "ANUNCIE AQUÍ", "arial", 24, "#f2c81e", w=250)


@sign("gs_aviso_claro", 640, 160, "#e9eef0")
def _(h):
    h.poly([(420, 0), (640, 0), (640, 160), (340, 160)], "#d8432c", smooth=False)
    h.oval(520, 80, 42, 42, "#f2c81e")
