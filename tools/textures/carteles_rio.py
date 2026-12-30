"""Carteles de Río de Janeiro entre el Poli y la rotonda (decisión 77).

Dibujos propios mirando 24 fotos. Lo tapado o ilegible no se inventa: queda liso.
"""
from __future__ import annotations

import math

from carteles_base import K, WH, sign
from carteles_goycochea import linea

OR, GOLD = "#f07a28", "#cda75e"


def corredor(h, x, y, k, col):
    """Figura que corre, inclinada hacia adelante."""
    m = h.map(x, y, k)
    h.oval(*m([(14, -40)])[0], 8 * k, 8 * k, col)
    for p in ([(8, -28, 14), (0, -8, 15), (-6, 8, 12)], [(-4, 6, 12), (14, 16, 10), (6, 38, 6)], [(-6, 6, 11), (-20, 22, 9), (-38, 24, 5)], [(8, -26, 8), (24, -14, 7), (34, -24, 5)], [(4, -26, 8), (-16, -22, 7), (-22, -6, 5)]):
        h.pl(m(p), col)


@sign("rio_zoom", 320, 130)
def _(h):
    for p in ([(18, 30, 5), (40, 20, 9), (72, 20, 9), (48, 50, 8), (16, 80, 10), (50, 78, 9), (92, 70, 5)],
              [(112, 36, 7), (92, 58, 10), (100, 80, 9), (124, 66, 8), (128, 42, 7), (112, 36, 7), (150, 46, 4)],
              [(166, 34, 7), (146, 56, 10), (154, 78, 9), (178, 64, 8), (182, 40, 7), (166, 34, 7), (198, 44, 4)],
              [(212, 34, 7), (202, 78, 10)], [(206, 60, 5), (230, 34, 9), (232, 48, 9), (224, 78, 10)], [(228, 60, 5), (254, 34, 9), (256, 50, 9), (250, 74, 9), (300, 62, 3)]):
        h.pl(p, GOLD)
    h.tx(168, 112, "FITNESS CENTER", "gothr", 11, GOLD, w=210, tr=0.12)


@sign("rio_copello", 900, 110)
def _(h):
    s, d = "#c9ced3", "#8d949b"
    h.poly([(60, 8), (112, 40), (72, 104), (18, 58)], s, None, 0, False); h.poly([(112, 40), (72, 104), (58, 62)], d, None, 0, False)
    h.line([(18, 58), (58, 62), (112, 40)], "#3f4347", 5, False); h.line([(60, 8), (58, 62), (72, 104)], "#3f4347", 5, False)
    h.tx(640, 60, "COPELLO", "bahn", 46, s, w=430, sl=10, ln=s, lw=2.5, tr=0.06)


@sign("rio_mapfre", 300, 56, "#cf2027")
def _(h):
    for a in (90, 210, 330):
        h.oval(50 + 9 * math.cos(math.radians(a)), 28 - 9 * math.sin(math.radians(a)), 8, 8, WH)
    h.tx(172, 28, "MAPFRE", "arial", 25, WH, w=180)


@sign("rio_mapfre_v", 60, 270, "#cf2027")
def _(h): h.tx(30, 135, "MAPFRE", "arial", 27, WH, w=200, rot=90)


linea("rio_odonto", 520, 120, "#23272f", (170, 84, "ODONTOLÓGICAS", "gothr", 19, "#c7ccd2", 260))


@sign("rio_huella", 200, 170, "#e9e9e6")
def _(h):
    for i in range(6):
        y = 18 + i * 14; a = 34 - i * 3.5
        for sg in (-1, 1):
            h.pl([(100 + sg * 4, y + 22, 5), (100 + sg * a * 0.6, y + 10, 8), (100 + sg * a, y - 8, 3)], "#2a2d31")
    h.line([(70, 140), (130, 140)], "#8b8d8f", 4)


@sign("rio_peluq", 460, 170, "#2b2a28")
def _(h):
    for x, s in ((178, 1), (282, -1)):
        h.oval(x, 46, 30, 22, WH); h.oval(x - 20 * s, 26, 10, 10, WH); h.oval(x + 14 * s, 24, 10, 10, WH); h.rect(x - 22, 50, x + 22, 80, WH, 8)
    h.line([(214, 34), (246, 66)], WH, 6); h.line([(246, 34), (214, 66)], WH, 6)
    h.rect(110, 80, 350, 90, "#b9d233"); h.tx(230, 114, "PELUQUINHAS", "twcb", 30, WH, w=250); h.tx(230, 150, "KIDS & TEENS", "tw", 14, WH, w=170, tr=0.08)


def _franc(h, x, y, k, lema):
    for i in range(4):
        h.pl([(x - 188 * k, y + (-34 + i * 16) * k, 5 * k), (x - 172 * k, y + (-26 + i * 16) * k, 9 * k), (x - 184 * k, y + (-12 + i * 16) * k, 4 * k)], WH)
    h.tx(x - 40 * k, y - 34 * k, "Andrea", "georgiai", 12 * k, WH, w=64 * k)
    h.tx(x + 20 * k, y, "Franceschini", "geobi", 32 * k, WH, w=310 * k)
    if lema:
        h.line([(x + 60 * k, y + 24 * k), (x + 175 * k, y + 20 * k)], WH, 3 * k); h.tx(x + 10 * k, y + 46 * k, "sentí lo dulce", "georgiar", 15 * k, WH, w=190 * k, tr=0.06)


@sign("rio_franc", 560, 140, "#d8432f")
def _(h): _franc(h, 280, 62, 1.12, True)


@sign("rio_franc_b", 420, 76, "#e0502f")
def _(h): _franc(h, 212, 44, 0.8, False)


@sign("rio_constanza", 340, 130, "#f3f2ee")
def _(h): h.tx(170, 54, "CONSTANZA", "gara", 34, "#26282b", w=270, ln="#26282b", lw=1.2); h.tx(170, 94, "CLOTHING", "gothr", 11, "#3b3d40", w=130, tr=0.18)


@sign("rio_keep", 340, 190)
def _(h):
    g = "#ece9e4"
    h.tx(44, 48, "K", "blk", 62, OR, w=62); h.tx(152, 54, "EEP", "blk", 46, g, w=130)
    corredor(h, 50, 128, 1.25, g)
    h.tx(134, 122, "M", "blk", 50, OR, w=60); h.tx(246, 122, "OVING", "blk", 42, g, w=150)
    h.rect(110, 158, 320, 166, g); h.rect(130, 174, 320, 180, g)


@sign("rio_km", 250, 90)
def _(h):
    corredor(h, 46, 44, 0.85, WH); h.line([(96, 12), (96, 72)], WH, 3); h.tx(172, 42, "KM", "blk", 44, OR, w=130, sl=8)


@sign("rio_coco", 260, 90, "#26262a")
def _(h): h.tx(130, 34, "COCO", "gothr", 25, "#dfe0e2", w=150, tr=0.12); h.tx(160, 70, "BLACK", "arial", 13, "#dfe0e2", w=74)


@sign("rio_wollen", 460, 140, "#2a2a2d")
def _(h): h.tx(230, 76, "wöllen", "cooper", 68, WH, w=310)


linea("rio_bakery", 170, 44, None, (85, 22, "BAKERY", "slabr", 22, "#e9e2d2", 150))
linea("rio_bonafide", 300, 74, None, (150, 40, "Bonafide", "arial", 42, WH, 270))


@sign("rio_bonafide_b", 170, 170)
def _(h):
    r = "#c0232c"
    h.oval(85, 85, 84, 84, r); h.oval(85, 85, 66, 66, None, "#e7b9b6", 1.6); h.tx(85, 85, "B", "slabx", 62, WH, w=56)


@sign("rio_agofa", 240, 120)
def _(h):
    c = "#efe6da"
    h.pl([(84, 24, 3), (100, 42, 9), (124, 44, 10), (142, 26, 4)], c); h.pl([(84, 24, 3), (112, 30, 4), (142, 26, 3)], c); h.pl([(112, 18, 3), (120, 8, 8), (134, 4, 2)], c)
    h.tx(120, 78, "AGOFA", "gara", 34, c, w=190, ln=c, lw=1.4); h.line([(34, 108), (206, 108)], c, 4)


@sign("rio_numen", 230, 90, "#1c1d20")
def _(h):
    for i in range(12):
        x = 6 + i * 20
        h.pl([(x, 8 + i * 7 % 16, 3), (x + 12, 24 + i * 11 % 20, 5), (x + 2, 84 - i * 5 % 18, 3)], "#6d757c")
    h.tx(115, 46, "NUMEN", "show", 42, "#d9dfe2", w=186, ln=K, lw=4)


def _emer(h, x, y, k, col="#24408f"):
    h.pl([(x - 78 * k, y - 16 * k, 1.5 * k), (x + 8 * k, y - 27 * k, 5 * k), (x + 70 * k, y - 15 * k, 1.5 * k)], OR)
    h.tx(x, y, "emergencias", "arial", 17 * k, col, w=160 * k, sl=12)


@sign("rio_consultorios", 1900, 130, "#eef0f1")
def _(h):
    _emer(h, 190, 72, 1.7); h.tx(760, 66, "Consultorios Médicos", "arial", 58, "#d3392c", w=640)
    h.poly([(1290, 0), (1900, 0), (1900, 130), (1250, 130)], "#e06f34", None, 0, False)
    for i in range(9):
        for j in range(5):
            if (i + j) % 2 == 0:
                h.rect(1170 + i * 26, j * 26, 1196 + i * 26, j * 26 + 26, "#d3392c" if i < 4 else "#eef0f1")
    h.tx(1660, 40, "Centro de", "arialr", 25, WH, w=160); h.tx(1640, 90, "Especialidades Médicas", "arialr", 30, WH, w=440)


@sign("rio_emer", 300, 90)
def _(h): _emer(h, 150, 54, 1.6)


@sign("rio_totem", 120, 360, "#2b3a8c")
def _(h):
    h.tx(40, 140, "CONSULTORIOS", "arial", 17, WH, w=220, rot=90); h.tx(78, 175, "MÉDICOS", "arial", 19, WH, w=150, rot=90)
    h.rect(0, 270, 120, 360, WH)
    for i in range(6):
        for j in range(3):
            if (i + j) % 2 == 0:
                h.rect(i * 20, 270 + j * 20, i * 20 + 20, 290 + j * 20, "#d3392c")


linea("rio_eyro", 460, 190, None, (230, 82, "eyro", "arial", 108, "#1d2440", 420))


def _petmini(h, x, y, r):
    h.oval(x, y, r, r, None, WH, r * 0.06)
    h.tx(x - r * 0.1, y - r * 0.26, "Pet", "round", r * 0.36, WH, w=r * 0.95); h.tx(x + r * 0.16, y + r * 0.3, "one", "round", r * 0.36, "#f2a79a", w=r * 0.95)
    h.rect(x - r * 0.72, y + r * 0.22, x - r * 0.42, y + r * 0.34, WH); h.rect(x - r * 0.63, y + r * 0.13, x - r * 0.51, y + r * 0.43, WH)
    h.line([(x + r * 0.52, y - r * 0.5), (x + r * 0.7, y - r * 0.5), (x + r * 0.7, y - r * 0.3)], "#f2a79a", r * 0.1, False)


@sign("rio_petone", 330, 170)
def _(h):
    h.tx(102, 74, "Pet", "round", 52, WH, w=128); h.tx(226, 74, "one", "round", 52, OR, w=124)
    h.line([(270, 16), (306, 16), (306, 54)], OR, 15, False)
    h.rect(8, 108, 56, 124, WH); h.rect(24, 92, 40, 140, OR)
    h.tx(192, 128, "VETERINARIA & PET SHOP", "arial", 13, WH, w=240)


@sign("rio_petone_a", 330, 100)
def _(h): _petmini(h, 52, 50, 42); h.tx(214, 50, "Consultorio", "ariali", 24, WH, w=200)


@sign("rio_petone_b", 470, 120)
def _(h): h.tx(130, 62, "Cirugía", "ariali", 36, WH, w=210); _petmini(h, 370, 60, 54)


@sign("rio_text", 360, 200, "#f1f1ee")
def _(h):
    h.tx(76, 84, "TEXT", "twr", 52, "#55585c", w=118); h.tx(284, 84, "TEXT", "twr", 52, "#55585c", w=118)
    for y, a, b in ((44, "#4fa9cf", "#7a6fb4"), (92, "#d2453c", "#e8b23a"), (140, "#e8b23a", "#7a8c3f")):
        h.poly([(180, y - 34), (212, y), (180, y + 34), (148, y)], a, None, 0, False); h.poly([(180, y - 14), (212, y), (180, y + 34), (164, y + 17)], b, None, 0, False)
    h.poly([(180, 154), (212, 194), (196, 194), (180, 176), (164, 194), (148, 194)], "#2f3236", None, 0, False)


linea("rio_piso", 200, 110, None, (92, 34, "piso", "gothr", 36, "#d8c26a", 130), (112, 84, "teens", "gothr", 26, "#d8c26a", 130))
