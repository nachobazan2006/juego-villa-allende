"""Carteles de Sáenz Peña (Poli, vereda de enfrente) y Vidón, dibujados mirando las fotos del usuario."""
from __future__ import annotations

import math
import random

from carteles import curve
from carteles_base import K, RED, WH, Cartel, carrefour, coca, insta, pritty, quilmes, royal, sign, vidon, whats


@sign("coca_roja", 300, 126, ppm=100)
def _(h): coca(h, 150, 63, 292, "#cf2230")


@sign("santander", 980, 110, "#e01b24")
def _(h):
    m = h.map(330, 54, 0.95, 1055, 42)
    for p in ([(1015, 54, 4), (1022, 62, 12), (1050, 68, 14), (1082, 62, 12), (1096, 50, 4)], [(1052, 4, 1), (1048, 20, 8), (1058, 38, 14), (1070, 52, 12), (1070, 62, 4)], [(1036, 18, 1), (1030, 32, 8), (1042, 46, 13), (1052, 58, 8)], [(1076, 34, 1), (1092, 42, 6), (1092, 52, 6), (1080, 58, 5)]):
        h.pl(m(p), WH)
    h.tx(385, 57, "Santander", "lato", 46, WH, w=262, al="l")


@sign("mercadito", 660, 62)
def _(h): h.tx(330, 31, "MERCADITO DE LA VILLA", "slabc", 52, "#e6e2d6", w=650, ln="#5b5f60", lw=1.2)


@sign("mercadito_logo", 169, 250, "#c2222e")
def _(h):
    h.tx(84, 104, "Mercadito", "berl", 30, WH, w=138, rot=4, ln=K, lw=3.4); h.tx(44, 140, "de la", "berl", 17, WH, w=44, rot=4, ln=K, lw=2.6); h.tx(112, 140, "Villa", "berl", 32, WH, w=68, rot=4, ln=K, lw=3.4)
    for x, y, r in ((146, 84, -30), (24, 128, 35), (30, 137, 5)):
        h.oval(x, y, 8, 3.6, "#5da345", rot=r)
    coca(h, 84, 215, 80)


@sign("catalina", 135, 145)
def _(h):
    n = 12
    e = [(66 + (58 + 5 * math.cos(n * a)) * math.cos(a), 72 + (62 + 5 * math.cos(n * a)) * math.sin(a)) for a in (math.tau * i / 120 for i in range(120))]
    h.poly(e, "#5d2f1b", smooth=False); h.poly([(66 + (x - 66) * 0.96, 72 + (y - 72) * 0.96) for x, y in e], "#7a4226", smooth=False)
    h.grain("#8f5432", 60, 1, 24, 28, 108, 118, 3); h.grain("#64351f", 50, 2, 24, 28, 108, 118, 3)
    for x, y in ((66, 28), (42, 36), (90, 36), (34, 104), (60, 120), (92, 108)):
        for a in range(5):
            h.oval(x + 4 * math.cos(a * 1.256), y + 4 * math.sin(a * 1.256), 2.4, 1.4, "#c79a64", rot=a * 72)
    for x, y in ((122, 52), (124, 62), (116, 96), (112, 108), (10, 60)):
        h.oval(x, y, 3.4, 6, "#6b3a22", rot=20)
    h.tx(66, 72, "Doña Catalina", "vlad", 20, "#ecd9b0", w=106, rot=3, ln="#ecd9b0", lw=0.3)


@sign("pastas_pollos", 260, 130, "#7c3a20")
def _(h):
    h.grain("#8e4a2a", 90, 3, 0, 0, 260, 130, 6); h.grain("#6a2f1a", 80, 4, 0, 0, 260, 130, 5); h.rect(1, 1, 259, 129, None, 0, "#4a2314", 2)
    h.tx(130, 44, "PASTAS ARTESANALES", "gillc", 29, "#efe0b4", w=240, ln="#efe0b4", lw=1.0); h.tx(130, 92, "POLLOS DE CHACRA", "gillc", 25, "#efe0b4", w=196, ln="#efe0b4", lw=1.0)
    for x in (10, 130, 250):
        h.oval(x, 6, 2, 2, "#c9b9a0"); h.oval(x, 124, 2, 2, "#c9b9a0")


@sign("sport_club", 200, 230)
def _(h):
    h.arc(100, 108, 88, "VILLA ALLENDE SPORT CLUB", "arial", 14, WH, tr=0.05)
    out = [(62, 62), (80, 66), (100, 54), (120, 66), (138, 62), (142, 96), (134, 132), (100, 168), (66, 132), (58, 96)]
    sh = curve([(62, 62), (82, 66), (100, 55)], False) + curve([(100, 55), (118, 66), (138, 62)], False) + curve([(138, 62), (143, 95), (132, 134), (100, 168)], False) + curve([(100, 168), (68, 134), (57, 95), (62, 62)], False)
    c = Cartel(*[round(v) for v in (h.w, h.h)], 200, 230)
    c.poly(sh, "#c8242c", smooth=False)
    a = c.im.getchannel("A")
    for x in (66, 86, 106, 126):
        c.rect(x, 40, x + 10, 180, WH)
    c.im.putalpha(a)
    h.im.alpha_composite(c.im); h.stroke(h.t(sh), WH, 3.4, True)
    h.tx(86, 92, "V", "timesr", 30, K, rot=8); h.tx(112, 92, "A", "timesr", 30, K, rot=-6); h.tx(92, 116, "S", "timesr", 30, K); h.tx(114, 118, "C", "timesr", 26, K)
    h.tx(100, 204, "SEDE SOCIAL", "arial", 17, WH, w=130)


@sign("super_promo", 180, 110, "#26282b")
def _(h):
    h.rect(2, 2, 178, 108, None, 0, "#8a6a45", 4); h.tx(90, 38, "SÚPER", "seg", 24, "#f0ead8", rot=2); h.tx(90, 76, "PROMO", "seg", 27, "#f2d04a", rot=-2)


@sign("macro", 360, 100)
def _(h): h.tx(180, 50, "Macro", "cal", 92, "#1b3a78", w=352)


def _macro_bg(h, w, H): h.rect(0, 0, w, H, "#e9edf3"); h.rect(5, 5, w - 5, H - 5, "#1747b8", 5)


@sign("macro_prestamo", 260, 180, ppm=100)
def _(h):
    _macro_bg(h, 260, 180)
    for y, t, c in ((36, "¡Sacá tu", WH), (54, "Préstamo Personal", "#f0a6c8"), (72, "100% online!", WH)):
        h.tx(16, y, t, "segb", 12, c, al="l")
    for i, y in enumerate((92, 99)):
        h.line([(16, y), (100 - i * 14, y)], "#9db8ee", 2)
    h.rect(16, 116, 42, 142, WH, 2); h.grain("#1747b8", 26, 5, 19, 119, 39, 139, 2)
    # mujer de buzo celeste, en figuras planas
    h.poly([(150, 170), (152, 120), (166, 98), (188, 88), (214, 92), (234, 110), (240, 170)], "#62b4e6"); h.poly([(160, 118), (150, 98), (164, 62), (178, 58), (180, 70), (172, 100)], "#4fa3d8")
    h.poly([(176, 70), (178, 36), (196, 22), (218, 28), (226, 56), (230, 92), (212, 96), (184, 88)], "#3a2219"); h.oval(200, 58, 14, 18, "#d99a78", rot=12); h.line([(194, 68), (201, 71), (208, 67)], WH, 2.4)
    h.line([(16, 166), (150, 166)], "#6f93e0", 1.2)


@sign("macro_whatsapp", 320, 180, ppm=100)
def _(h):
    _macro_bg(h, 320, 180)
    whats(h, 24, 34, 7); h.tx(34, 34, "BancoChat", "segb", 7, WH, al="l")
    h.tx(18, 58, "Tu Banco", "segb", 15, WH, al="l"); w = h.tx(18, 79, "en ", "segb", 15, WH, al="l"); h.tx(24 + w, 79, "WhatsApp", "segb", 15, "#f0a6c8", al="l")
    for i, t in enumerate(("Pagá", "Transferí", "Consultá")):
        h.rect(18 + i * 40, 95, 54 + i * 40, 106, "#dfe8fa", 5); h.tx(36 + i * 40, 100.5, t, "segb", 4.6, "#1747b8")
    h.rect(18, 118, 44, 144, WH, 2); h.grain("#1747b8", 26, 6, 21, 121, 41, 141, 2); h.tx(52, 126, "+54 9 11 3110-1338", "segb", 6.4, WH, al="l"); h.tx(52, 138, "Seguro    Sin claves", "segs", 5, WH, al="l")
    h.rect(190, 26, 296, 156, "#6d9cf0", 10)
    h.poly([(196, 156), (200, 116), (222, 100), (264, 100), (288, 116), (292, 156)], "#4a6ea8"); h.poly([(228, 100), (258, 100), (254, 156), (232, 156)], "#e9ecef"); h.poly([(232, 98), (254, 98), (250, 110), (236, 110)], "#d99a78", smooth=False)
    h.oval(243, 70, 19, 24, "#dba182"); h.poly([(223, 64), (226, 42), (244, 36), (262, 44), (264, 64), (254, 54), (234, 54)], "#33231c"); h.poly([(224, 76), (232, 84), (243, 82), (254, 84), (262, 76), (258, 92), (243, 98), (228, 92)], "#3f2a20")
    for x in (235, 251):
        h.oval(x, 68, 6, 5, None, "#222428", 1.6)
    h.line([(237, 86), (243, 88), (249, 86)], WH, 2); h.rect(256, 116, 272, 144, "#15171c", 3); h.poly([(262, 132), (282, 124), (284, 142), (266, 146)], "#dba182"); h.rect(202, 128, 222, 150, WH, 2)
    whats(h, 294, 78, 11)


@sign("macro_pensa", 110, 220, "#eef1f5")
def _(h):
    h.rect(0, 150, 110, 220, "#1747b8"); h.tx(55, 58, "Pensá", "cal", 20, "#1b3a78"); h.tx(55, 84, "en grande,", "cal", 14, "#1b3a78"); h.tx(55, 108, "pensá", "cal", 14, "#1b3a78"); h.tx(55, 130, "en Macro", "cal", 16, "#1b3a78"); h.tx(55, 186, "Macro", "cal", 20, WH)


@sign("rancho", 560, 130, "#6e1f24")
def _(h):
    h.rect(2, 2, 558, 128, None, 0, "#8d3a3c", 2)
    for i, x in enumerate((40, 100, 160, 400, 458, 518)):
        h.rect(x - 24, 34, x + 24, 88, "#2d1c18", 3); h.oval(x, 62, 21, 19, "#e8ddc8"); h.oval(x, 62, 16, 14, ("#b5672f", "#e2b86a", "#d9942f", "#a8482a", "#caa04a", "#c4562f")[i]); h.oval(x - 4, 58, 6, 4, "#f0d79a")
    h.poly([(196, 92), (204, 56), (232, 30), (280, 20), (328, 30), (356, 56), (364, 92), (280, 98)], "#d9b050", "#8e6a22", 2)
    for i in range(13):
        a = math.radians(200 + i * 11.6)
        h.line([(280 + 76 * math.cos(a), 92 + 64 * math.sin(a)), (280 + 85 * math.cos(a), 92 + 73 * math.sin(a))], "#8e6a22", 2.4)
    h.tx(280, 46, "Rancho", "calist", 18, "#4f1d16", w=76); h.tx(280, 72, "Tucumano", "calist", 20, "#4f1d16", w=112)
    h.poly([(172, 90), (190, 94), (190, 112), (172, 110), (180, 100)], "#cbb98f", smooth=False); h.poly([(388, 90), (370, 94), (370, 112), (388, 110), (380, 100)], "#cbb98f", smooth=False)
    h.poly(curve([(188, 88), (280, 96), (372, 88)], False) + curve([(372, 104), (280, 112), (188, 104)], False), "#efe3c4", smooth=False)
    h.tx(280, 102, "COMIDAS REGIONALES", "narrow", 6.5, "#4f1d16", w=130); h.tx(280, 121, "DELIVERY: 03543 - 430810", "narrow", 7, "#efe3c4", w=130)


@sign("xl", 350, 100, WH)
def _(h): h.tx(175, 50, "XL", "blk", 62, K, w=150)


@sign("rincon", 390, 90, "#f1f2f1")
def _(h):
    h.rect(1, 1, 389, 89, None, 0, "#c4c8c8", 1.5); h.tx(195, 38, "EL RINCÓN", "maian", 34, "#55585a", w=330, tr=0.06); h.tx(195, 72, "CARTERAS Y ACCESORIOS", "gothr", 10, "#7b7f80", w=264, tr=0.16)


@sign("dicarlo", 1210, 430, "#43a047")
def _(h):
    dk, sky = "#24583c", "#a9d8e6"
    h.poly([(-30, 40), (40, 10), (118, 26), (130, 70), (70, 160), (20, 176), (-30, 170)], dk); h.rect(-30, -30, 60, 40, dk, 30)
    q = h.map(312, 138, 1, 0, 0, -8)
    for a, b in (((-72, 0), (72, 0)), ((0, -72), (0, 72))):
        h.line(q([a, b]), "#eaf0ea", 26)
    h.oval(908, 104, 58, 58, sky)
    h.poly([(1118, 60), (1216, 20), (1216, 240), (1170, 300), (1110, 320), (1052, 290), (1046, 240)], dk); h.poly([(1140, 130), (1216, 60), (1216, 190), (1170, 240), (1120, 226)], "#43a047")
    h.poly([(-10, 196), (250, 330), (262, 372), (232, 420), (190, 420), (-10, 316)], sky); h.poly([(200, 378), (242, 446), (120, 446), (136, 420)], "#b9c0c4"); h.poly([(196, 366), (240, 440), (122, 440)], "#b9c0c4", None, 0, True)
    h.poly([(1056, 330), (1156, 360), (1168, 392), (1140, 440), (970, 440), (1030, 344)], sky)
    h.rect(520, 44, 744, 214, dk, 36)
    h.tx(668, 136, "M", "slab", 74, WH, w=104); h.poly([(552, 92), (644, 92), (628, 112), (570, 112)], WH, smooth=False); h.rect(578, 66, 585, 94, WH, 3); h.rect(591, 60, 598, 94, WH, 3)
    for i in range(4):
        h.line([(586, 120 + i * 12), (606, 126 + i * 12)], WH, 6, False)
    h.rect(572, 164, 622, 174, WH)
    h.tx(640, 262, "Me. Dicarlo", "slab", 58, WH, w=590); h.tx(655, 313, "RED DE FARMACIAS", "tre", 18, WH, w=292); h.tx(650, 366, "FARMACIA", "slabr", 34, WH, w=296)


def neo(h, x, y, w, col):
    k = w / 100
    h.tx(x, y, "neozoo", "cooper", 26 * k, col, w=w, ln=col, lw=0.7 * k)
    h.pl(h.map(x, y, k)([(6, 12, 5), (13, 19, 5), (22, 21, 5.5), (30, 18, 4.5), (35, 13, 2)]), col)


@sign("neozoo", 350, 110, WH)
def _(h): h.rect(1, 1, 349, 109, None, 0, "#9ba09f", 2); neo(h, 175, 42, 262, "#17332a")


@sign("neozoo_verde", 360, 130)
def _(h): neo(h, 180, 48, 340, "#1f8a5f")


@sign("royal", 240, 110)
def _(h): royal(h, 120, 70, 232)


@sign("neozoo_info", 540, 92, "#eceef0")
def _(h):
    h.rect(1, 1, 539, 91, None, 0, "#3a3d3f", 2)
    h.tx(18, 22, "Alimentos Balanceados  |  Accesorios", "cal", 11, "#33383c", w=236, al="l"); h.tx(74, 43, "Acuario  |  Mascotas", "cal", 11, "#33383c", w=132, al="l")
    whats(h, 30, 68, 12, None, "#33383c"); h.tx(48, 68, "+ 54 9 351 3737121", "cal", 16, "#33383c", w=206, al="l")
    royal(h, 364, 57, 160)
    m = h.map(504, 46, 0.72)
    h.poly(m([(-34, 30), (-36, -8), (-32, -44), (-12, -26), (12, -26), (32, -44), (36, -8), (34, 30), (0, 48)]), "#6d6f70")
    h.poly(m([(-16, 10), (0, -14), (16, 10), (18, 34), (0, 44), (-18, 34)]), "#f0efec")
    for s in (-1, 1):
        for j in range(3):
            h.line(m([(s * (10 + j * 10), -24 + j * 4), (s * (8 + j * 8), -6 + j * 4)]), "#2b2c2d", 3)
        h.oval(*m([(s * 15, 4)])[0], 5, 4, "#c8cf7a"); h.oval(*m([(s * 15, 4)])[0], 1.6, 3.6, K); h.line(m([(s * 14, 26), (s * 48, 20)]), WH, 0.9); h.line(m([(s * 14, 29), (s * 48, 32)]), WH, 0.9)
    h.poly(m([(-6, 18), (6, 18), (0, 25)]), "#b76a6a", smooth=False)


def trip(h, x, y, s, cap, col, lw=None):
    """Letras de tres renglones de 2X1."""
    k = cap / 100
    G = {"2": ([(6, 24), (14, 6), (34, 0), (56, 8), (62, 28), (52, 50), (10, 92)], [(8, 92), (64, 92)]), "X": ([(4, 0), (62, 100)], [(62, 0), (4, 100)]), "1": ([(6, 24), (30, 4)], [(30, 2), (30, 100)]), "=": ([(0, 40), (64, 40)], [(0, 66), (64, 66)])}
    W = {"2": 78, "X": 78, "1": 48, "=": 78}
    x -= sum(W[c] for c in s) * k / 2
    for c in s:
        for p in G[c]:
            q = curve(p, False) if len(p) > 2 else p
            for o in (-11, 0, 11):
                r = []
                for i, (a, b) in enumerate(q):
                    (a0, b0), (a1, b1) = q[max(0, i - 1)], q[min(len(q) - 1, i + 1)]
                    n = math.hypot(a1 - a0, b1 - b0) or 1
                    r.append((x + (a - (b1 - b0) / n * o) * k, y + (b - 50 + (a1 - a0) / n * o) * k))
                h.stroke(h.t(r), col, 5 * k)
        x += W[c] * k


@sign("dosxuno", 144, 144)
def _(h):
    g = "#c9cbc8"
    h.oval(72, 72, 71, 71, "#17181a"); h.oval(72, 72, 69, 69, "#33383a"); h.oval(72, 72, 58, 58, None, g, 1.4); h.oval(72, 72, 54, 54, None, g, 0.8)
    for s in (-1, 1):
        h.line([(72 + s * 38, 68), (72 + s * 58, 68)], g, 1.3, False); h.line([(72 + s * 38, 76), (72 + s * 58, 76)], g, 1.3, False)
    trip(h, 74, 72, "2X1", 40, g); h.arc(72, 72, 45, "LOMITOS", "goth", 7.5, g, tr=0.1); h.arc(72, 72, 45, "BURGERS", "goth", 7.5, g, 90, True, tr=0.1)


@sign("dosxuno_vidrio", 520, 210, ppm=80)
def _(h):
    g = "#dfe2e0"
    for x, y, s, c in ((120, 44, "X", 66), (166, 58, "XX", 36), (262, 42, "2X1", 84), (62, 130, "2", 66), (100, 128, "X", 34), (146, 128, "1X", 74), (262, 118, "=", 60), (212, 116, "X", 32), (314, 116, "X", 32), (226, 182, "2", 56), (456, 116, "21", 66), (470, 178, "XX", 60), (398, 176, "=", 50)):
        trip(h, x, y, s, c, g)
    h.oval(386, 48, 40, 40, None, g, 1.4); h.oval(386, 48, 37, 37, None, g, 0.8); trip(h, 387, 48, "2X1", 25, g); h.arc(386, 48, 30, "LOMITOS", "goth", 5, g); h.arc(386, 48, 30, "BURGERS", "goth", 5, g, 90, True)


@sign("delivery_2x1", 260, 56, K)
def _(h): h.rect(2, 2, 258, 54, None, 0, "#cfd2d0", 2); whats(h, 34, 28, 21); h.tx(154, 17, "DELIVERY", "blk", 15, WH, w=150); h.tx(154, 39, "3513902745", "blk", 15, WH, w=186)


@sign("jacinto", 300, 92, "#3d5a33")
def _(h):
    h.rect(0, 8, 300, 22, "#d8c62e"); h.poly([(26, 10), (150, 12), (268, 2), (276, 4), (272, 46), (264, 54), (34, 60), (24, 54)], "#dfe2dc", smooth=False); h.poly([(32, 15), (150, 17), (268, 8), (266, 47), (150, 52), (36, 54), (30, 50)], "#c62a2c", smooth=False)
    h.tx(150, 33, "Lo de Jacinto", "seg", 24, WH, w=208); h.tx(150, 78, "351 217 4400 / 351 711 8569", "gillc", 11, "#e3e4d8", w=200)


@sign("torino", 400, 120, "#f3f1ec")
def _(h):
    h.oval(78, 60, 44, 48, "#efe05c"); h.pl([(82, 18, 2), (74, 28, 10), (88, 38, 18), (72, 46, 26), (80, 54, 30)], "#f8f3d8"); h.line([(74, 32), (84, 38), (72, 46), (88, 52)], "#d9c23c", 2)
    h.poly([(62, 60), (96, 60), (84, 104), (74, 104)], "#d8b53c", smooth=False)
    for i in range(4):
        h.line([(66 + i * 8, 62), (76 + i * 2, 102)], "#b9942a", 1.2, False)
    h.tx(256, 46, "IL TORINO", "gill", 46, "#1d1d1e", w=258); h.tx(256, 88, "TRADICION EN HELADOS NATURALES", "gill", 11, "#1d1d1e", w=252); insta(h, 334, 108, 4, K); h.tx(362, 108, "iltorinova", "gillr", 6, K)


@sign("kiosco", 420, 170, "#f4f3ef")
def _(h):
    h.poly([(0, 0), (208, 0), (218, 170), (0, 170)], "#e02536", smooth=False); coca(h, 104, 52, 168)
    for t, y, r in (("SUPER", 36, 5), ("PANCHO", 62, 3)):
        h.tx(268, y, t, "cooper", 20, "#f0a024", w=78 if t == "SUPER" else 90, rot=r, ln="#8e4a12", lw=1.4)
    m = h.map(366, 54, 0.9)
    h.oval(362, 62, 38, 13, "#e9b268", "#8a5420", 1.4); h.pl(m([(-40, -2, 17), (0, 2, 19), (30, -8, 17)]), "#a34a24"); h.pl(m([(-36, 0, 3), (-20, -5, 3), (-4, 3, 3), (12, -4, 3), (26, 0, 3)]), "#f2cf3e")
    h.oval(*m([(36, -22)])[0], 11, 10, "#a85a2c", "#5d2d14", 1); h.pl(m([(28, -26, 7), (22, -12, 9), (24, -2, 7)]), "#6b3417"); h.oval(*m([(46, -18)])[0], 6, 4.6, "#c47a42"); h.oval(*m([(51, -20)])[0], 2.2, 2, K); h.oval(*m([(38, -27)])[0], 1.7, 2, K); h.pl(m([(-42, 0, 4), (-54, -14, 2)]), "#a34a24")
    for s in (-20, -4, 14, 28):
        h.pl(m([(s, 18, 4), (s, 28, 5)]), "#8c4320")
    x0, x1 = 36, 396
    for c, a, b in ((WH, x0, 212), ("#e02536", 212, x1)):
        h.line([(a, 100), (b, 100)], c, 3, False); h.line([(a, 156), (b, 156)], c, 3, False)
    c = Cartel(h.w, h.h, 420, 170); c.tx(216, 128, "KIOSCO 24 HS.", "gillu", 33, "#e02536", w=356)
    d = Cartel(h.w, h.h, 420, 170); d.tx(216, 128, "KIOSCO 24 HS.", "gillu", 33, WH, w=356)
    cut = int(214 * h.k[0])
    h.im.alpha_composite(c.im.crop((cut, 0, *c.im.size)), (cut, 0)); h.im.alpha_composite(d.im.crop((0, 0, cut, d.im.height)))


def chalk(name, w, H, lines, f="seg", frame="#7a5a3a"):
    @sign(name, w, H, "#232527")
    def _(h):
        h.rect(1, 1, w - 1, H - 1, None, 0, frame, 3)
        for t, y, cap, tw, col in lines:
            h.tx(w / 2, y, t, f, cap, col, w=tw, rot=random.Random(t).uniform(-3, 3))


chalk("pizarra_mate", 75, 105, [("AGUA", 24, 17, 52, WH), ("PARA", 50, 11, 34, WH), ("MATE", 78, 21, 58, WH)], "ink")
chalk("pizarra_milanesas", 50, 170, [("MILANESAS", 40, 8, 42, WH), ("NAPO", 70, 12, 34, "#f2d04a"), ("POLLO", 100, 12, 38, WH), ("2x1", 134, 16, 30, "#ef8a5a")], "ink")


for n_, L_ in (("palta", ("PALTA", "$3399", "DURAZNO", "$2500")), ("choclo", ("CHOCLO", "$1399", "MANGO", "$2800")), ("osobuco", ("OSOBUCO", "$18999", "", "")), ("molida", ("MOLIDA", "INTERMEDIA", "$18999", ""))):
    chalk("pizarra_" + n_, 134, 225, [(t, 34 + i * 52, 22 if i % 2 == 0 else 30 if t[0] == "$" else 17, 108 if t[0] == "$" else 104, WH) for i, t in enumerate(L_) if t], "seg", "#b8303a")
for n_, L_ in (("fruta", ("PALTA", "TOMATE", "PAPA")), ("verdura", ("CHOCLO", "PERA", "ZAPALLO")), ("carne", ("OSOBUCO", "PUCHERO", "AGUJA")), ("pollo2", ("MOLIDA", "PATA", "MUSLO"))):
    chalk("pizarra_" + n_, 250, 260, [(t, 48 + i * 80, 36, 190 - i * 14, WH) for i, t in enumerate(L_)], "seg", "#b8303a")


@sign("grido", 430, 100, "#1c4fc4")
def _(h):
    h.poly([(0, 0), (430, 0), (430, 30), (0, 52)], "#2a62d6", smooth=False); h.tx(215, 38, "grido", "round", 48, WH, w=150)
    h.pl([(156, 70, 3), (184, 86, 7), (216, 91, 9), (248, 85, 7), (274, 66, 3)], "#e0202c")


@sign("pasion", 400, 50, "#1e7a5f")
def _(h):
    h.tx(200, 20, "Pasión por las cosas ricas", "candi", 19, WH, w=310, ln=WH, lw=0.3)
    for i in range(20):
        h.rect(i * 20, 40, i * 20 + 10, 50, "#e9c4b6"); h.rect(i * 20 + 10, 40, i * 20 + 20, 50, "#efe9de")


@sign("betos_arabe", 205, 250)
def _(h):
    for i, (x, r) in enumerate(((22, -14), (34, -6), (46, 4), (57, 12), (68, 20))):
        m = h.map(x + 6, 74, 1, 0, 0, r)
        h.poly(m([(-7, 40), (-7, -36), (7, -36), (7, 40)]), ("#e6b04a", "#efd9b8", "#c9562f", "#efc468", "#e8ddcc")[i], smooth=False)
    h.poly([(10, 96), (92, 96), (80, 196), (24, 196)], "#1f8a4c", smooth=False); h.poly([(10, 96), (50, 112), (92, 96), (90, 108), (50, 126), (12, 108)], WH, smooth=False); h.tx(51, 156, "Árabe", "cooper", 19, WH, w=56, rot=6)
    h.tx(150, 46, "Árabe", "cooper", 28, "#f0a23a", w=88, rot=4); h.oval(182, 18, 14, 11, "#d8232e"); h.tx(130, 20, "BETOS", "goth", 7, "#f0a23a")
    for y, t in ((92, "PARA AQUELLOS"), (108, "QUE NO TEMEN")):
        h.tx(148, y, t, "ariali", 9, WH, w=94)
    for y, t in ((124, "ENSUCIARSE"), (140, "LAS MANOS")):
        h.tx(146, y, t, "ariali", 9, "#f0a23a", w=80)


@sign("betos", 280, 36)
def _(h): h.tx(140, 18, "BETOS LOMITOS", "gillc", 30, "#c9ccca", w=272, ln="#c9ccca", lw=0.8)


@sign("panicafe", 320, 62)
def _(h): h.tx(160, 38, "PANICAFÉ", "poor", 42, WH, w=310, ln=WH, lw=0.9)


@sign("estacion", 1090, 74, ppm=60)
def _(h):
    h.tx(545, 40, "ESTACIÓN VILLA ANITA 1920 -", "pertl", 52, "#d9d1c6", w=1060, ln="#d9d1c6", lw=1.4)
    g = random.Random(8); a = h.im.getchannel("A")
    from PIL import ImageDraw
    d = ImageDraw.Draw(a)
    for y in range(0, a.height, max(3, int(9 * h.k[1]))):
        d.line([(0, y), (a.width, y)], fill=0, width=max(1, int(0.9 * h.k[1])))
    for _i in range(900):
        x, y, r = g.random() * a.width, g.random() * a.height, g.random() * 2.2 * h.k[0]
        d.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=0)
    h.im.putalpha(a)


@sign("briskbox", 200, 78)
def _(h): h.tx(70, 14, "SOMOS", "blk", 14, "#8e8f8a", w=68, rot=0); h.tx(68, 12, "SOMOS", "blk", 14, WH, w=68); h.tx(102, 51, "BRISKBOX", "blk", 36, "#8e8f8a", w=190); h.tx(98, 47, "BRISKBOX", "blk", 36, WH, w=190)


@sign("vende", 150, 102, "#f3f2ee")
def _(h):
    h.rect(1, 1, 149, 101, None, 0, "#8d8f90", 1.5); h.rect(84, 10, 148, 18, K); h.rect(0, 93, 150, 102, K)
    for i in range(3):
        h.line([(10, 17 - i * 4 + 4), (26, 9 - i * 1.5 + 2), (42, 17 - i * 4 + 4)], K, 2, False)
    h.tx(64, 16, "CALSINA", "timesr", 9, K, w=40); h.tx(75, 42, "VENDE", "segblk", 26, "#d8232c", w=126)
    whats(h, 24, 67, 6, None, K); h.tx(84, 67, "3518-644742", "arial", 11, "#d8232c", w=102); h.tx(75, 84, "03543-430464", "arial", 11, "#d8232c", w=112)


@sign("casa_pollos", 326, 101, "#eceae6")
def _(h):
    g = "#7c7e80"; h.rect(2, 2, 324, 99, None, 0, "#8b7a6c", 4)
    h.line([(38, 46), (32, 46), (30, 40), (66, 12), (102, 40), (100, 46), (94, 46), (92, 86), (86, 90), (46, 90), (40, 86), (38, 46)], g, 3, False)
    h.tx(66, 45, "CA", "goth", 17, g, w=34); h.tx(66, 70, "SA", "goth", 17, g, w=34); h.tx(206, 32, "de Pollos", "script", 23, g, w=118); h.tx(216, 71, "y Pastas", "script", 23, g, w=104)


@sign("lenas", 140, 140)
def _(h):
    h.oval(70, 70, 69, 69, "#1c1d1f")
    h.tx(66, 40, "Las", "mistral", 34, WH, w=58, rot=6, ln=WH, lw=1.2); h.tx(70, 82, "Leñas", "mistral", 36, WH, w=104, rot=5, ln=WH, lw=1.2); h.tx(74, 114, "de la Villa", "tre", 9, WH, w=58)


@sign("gloria", 212, 140, "#1c1622")
def _(h):
    h.rect(6, 6, 206, 134, None, 0, "#e9e7ea", 1.6); h.tx(96, 48, "GLORIA", "slabx", 26, "#e9e7ea", w=118); h.line([(40, 69), (92, 69)], "#e9e7ea", 1, False); h.line([(100, 69), (152, 69)], "#e9e7ea", 1, False)
    h.oval(96, 69, 2, 2, "#e9e7ea"); h.tx(96, 88, "1953", "timesr", 20, "#e9e7ea", w=84, tr=0.18)


@sign("gloria_letras", 180, 42)
def _(h): h.tx(90, 21, "GLORIA", "slabx", 34, "#e6e4dc", w=172)


def gcasa(h, x, y, H, col, bg):
    m = h.map(x, y, H / 192, 572, 1034)
    h.poly(m([(458, 1130), (490, 970), (598, 938), (686, 979), (680, 1012), (660, 1002), (610, 1000), (566, 1016), (536, 1056), (536, 1090), (552, 1108), (590, 1098), (627, 1096), (633, 1072), (603, 1072), (609, 1041), (686, 1041), (668, 1130)]), col, smooth=False)


@sign("garcia", 570, 145, "#d92b33")
def _(h):
    gcasa(h, 186, 52, 82, WH, "#d92b33"); h.tx(262, 18, "grupo garcía", "trei", 13, WH, w=110, al="l"); h.tx(256, 50, "RED", "gilli", 33, WH, w=100, al="l"); h.line([(254, 72), (372, 72)], WH, 1.2, False); h.tx(252, 85, "Inmobiliaria", "trei", 12, WH, w=112, al="l")
    h.rect(0, 100, 570, 118, "#f0efec"); h.tx(285, 109, "VENTAS - ADMINISTRACION - ALQUILERES", "gilli", 10.5, "#55585c", w=330)
    h.tx(285, 132, "www.gruporedinm.com.ar    3543-436881    351-6817684    @grupogarciaredinmobiliaria", "trei", 8.4, WH, w=520)


@sign("garcia_g", 80, 90)
def _(h): gcasa(h, 40, 45, 78, WH, None)


@sign("fiambreria", 440, 140, "#c3d22f")
def _(h):
    h.poly([(0, 0), (440, 0), (440, 40), (0, 80)], "#cddb42", smooth=False); pritty(h, 84, 68, 124)
    for x, y, r in ((410, 20, 5), (396, 32, 3), (180, 118, 4)):
        h.oval(x, y, r, r, "#dfe97a")
    h.tx(296, 42, "FIAMBRERÍA", "show", 24, "#f0ee9a", w=196, ln="#6f8a1c", lw=1.4); h.tx(292, 92, "LA GLORIA", "show", 36, "#f0ee9a", w=264, ln="#6f8a1c", lw=1.6)


@sign("plan_burguer", 400, 140, "#241d2b")
def _(h):
    y = "#f3bb33"
    h.line([(48, 60), (52, 38), (78, 22), (104, 28), (122, 46), (124, 60), (48, 60)], y, 5, False); h.line([(66, 40), (70, 34)], y, 4)
    h.line([(46, 72), (58, 80), (68, 72), (80, 80), (92, 72), (104, 80), (114, 72), (126, 74)], y, 5); h.rect(46, 88, 126, 98, None, 5, y, 4.4); h.rect(50, 106, 122, 122, None, 7, y, 4.6)
    h.tx(268, 56, "PLAN BURGUER", "twcb", 50, y, w=236); h.tx(268, 108, "LOMOS Y BURGERS", "twcb", 20, WH, w=190, ln=WH, lw=0.8)


@sign("n166", 36, 90)
def _(h): h.tx(18, 45, "166", "goth", 27, "#d8dad8", w=78, rot=90)


@sign("plan_miga", 260, 125, "#e8cf9f")
def _(h):
    h.tx(130, 30, "PLAN MIGA.", "berlb", 32, "#1d1b1a", w=226, ln=WH, lw=1.5); h.tx(130, 64, "SANDWICHERIA HOT-DOGS", "frankc", 15, "#1d1b1a", w=212); h.tx(130, 85, "SERVICIO UNIDAD - DOCENA - EVENTOS", "frankc", 8.5, "#1d1b1a", w=206); whats(h, 46, 106, 7); h.tx(140, 106, "351 - 158591200", "frankc", 13, "#1d1b1a", w=154, sl=6)


@sign("neograf", 670, 86, "#e79a33")
def _(h):
    h.poly(curve([(-5, 24), (24, 28), (38, 48), (44, -6)], False) + [(-5, -6)], WH, smooth=False); h.line([(-5, 24), (22, 28), (40, 52)], K, 5)
    h.poly(curve([(198, -6), (206, 18), (236, 32), (268, 22), (292, -6)], False), WH, smooth=False); h.line([(206, 16), (236, 32), (268, 22), (294, -6)], K, 5)
    h.poly(curve([(618, -6), (644, 4), (664, 30), (680, 40)], False) + [(680, -6)], WH, smooth=False); h.line([(616, -6), (644, 6), (664, 30), (680, 42)], K, 4)
    h.poly([(40, 6), (90, 0), (170, 0), (204, 8), (212, 40), (208, 72), (196, 90), (60, 90), (46, 76), (38, 40)], "#1d1b1c")
    h.tx(120, 45, "NEOGRAF", "agencyr", 34, WH, w=108, sl=10, ln=WH, lw=0.8); h.oval(184, 36, 5, 7.5, "#ea7b3a"); h.oval(184, 57, 8, 4.4, "#ea7b3a", rot=-6)
    h.tx(466, 45, "INSUMOS PC - IMPRESIONES - ARTÍSTICA", "narrow", 26, "#1d1b1c", w=384, rot=0.0)


@sign("mfp", 470, 125, "#1a1b1c")
def _(h):
    w = "#e6e7e5"
    sh = [(240, 8), (274, 20), (276, 82), (240, 118), (204, 82), (206, 20)]
    for s in (-1, 1):
        for i, (d, a) in enumerate(((44, 24), (54, 30), (64, 30), (74, 24), (82, 16))):
            h.rect(240 + s * d - 4, 60 - a, 240 + s * d + 4, 60 + a, w)
        h.rect(min(240, 240 + s * 96), 57, max(240, 240 + s * 96), 63, w)
    h.poly(sh, "#1a1b1c", w, 4, False)
    h.tx(240, 36, "MF&P", "blki", 17, w, w=56); h.tx(240, 54, "ACADEMIA", "goth", 6.5, w, w=48); h.tx(240, 68, "GYM &", "blk", 9, w, w=40); h.tx(240, 83, "FITNESS", "blk", 9.5, w, w=54)
    h.poly([(240 + (7 if i % 2 == 0 else 3) * math.sin(i * math.pi / 5), 100 - (7 if i % 2 == 0 else 3) * math.cos(i * math.pi / 5)) for i in range(10)], w, smooth=False)
    insta(h, 96, 22, 8, w); h.tx(104, 46, "academia_gym_fitness", "goth", 7, w, w=92); whats(h, 104, 70, 9, "#3b8f6a"); h.tx(104, 98, "3543 513760", "goth", 13, w, w=104)
    for i, t in enumerate(("ENTRENAMIENTOS", "- GUIADO", "- ALTO RENDIMIENTO", "- COMPETITIVO", "- FISICOCULTURISMO", "- FITNESS", "- ASESORAMIENTO", "INTEGRAL")):
        h.tx(384, 16 + i * 13.4, t, "goth", 7, w)
    for x0, s in ((0, 1),):              # brazos en blanco y negro
        h.poly([(x0, 125), (x0, 30), (x0 + s * 22, 24), (x0 + s * 36, 48), (x0 + s * 38, 84), (x0 + s * 30, 125)], "#9a9b9a"); h.poly([(x0, 80), (x0 + s * 16, 50), (x0 + s * 28, 60), (x0 + s * 24, 100), (x0, 118)], "#cfd0ce")


def lam(h, x, y, k, col):
    h.poly(h.map(x, y, k)([(-50, 38), (-14, -38), (14, -38), (50, 38), (24, 38), (0, -12), (-24, 38)]), col, smooth=False)


@sign("area_disco", 116, 116)
def _(h): h.oval(58, 58, 57, 57, "#c9272e"); h.oval(58, 58, 50, 50, "#1c1d20"); lam(h, 58, 50, 0.66, "#efece0"); h.rect(20, 80, 96, 84, "#c9272e")


@sign("area_deportiva", 360, 95, "#1b1819")
def _(h):
    g = random.Random(3)
    for i in range(420):
        s = 1 if i % 2 else -1
        r = abs(g.gauss(0, 34)); x = (0 if s > 0 else 360) + s * r; q = 0.4 + 1.5 * g.random() * (1 - min(1, r / 90))
        h.oval(x, g.random() * 95, q, q, "#c9272e")
    c = "#dccca0"
    lam(h, 142, 36, 0.34, c); h.tx(172, 36, "R", "eras", 26, c, w=26)
    for y in (24, 34, 44):
        h.rect(189, y, 212, y + 5, c)
    lam(h, 236, 36, 0.34, c); h.rect(108, 57, 254, 59.5, c); h.tx(181, 74, "DEPORTIVA", "eras", 19, "#cf3034", w=150)


@sign("tech_store", 350, 95, "#d9dbdb")
def _(h): h.rect(1, 1, 349, 94, None, 0, "#8a8d8f", 2); h.tx(175, 46, "Tech Store", "tw", 44, "#222427", w=286, ln="#222427", lw=1)


@sign("mayo", 700, 170, "#2b3138")
def _(h):
    c = "#dfe2e0"; m = h.map(118, 84, 0.62, 95, 1420)
    h.poly(m([(10, 1414), (88, 1524)] + [(178, 1438)] + curve([(178, 1438), (110, 1440), (50, 1428), (10, 1414)], False)), c, smooth=False)
    for a, b, d in (((14, 1404), (36, 1374), (174, 1432)), ((42, 1368), (72, 1342), (168, 1428)), ((78, 1336), (110, 1315), (164, 1424))):
        h.poly(m([a, b, ((b[0] + d[0]) / 2 + 12, (b[1] + d[1]) / 2 - 6), d, ((a[0] + d[0]) / 2, (a[1] + d[1]) / 2 + 12)]), c, smooth=False)
    h.tx(282, 70, "Mayo", "script", 62, c, w=214, ln=c, lw=0.8); h.tx(256, 122, "HELADOS", "timesr", 17, c, w=112, tr=0.1); h.tx(606, 112, "Helados", "gill", 30, c, w=140); h.tx(638, 146, "y tortas", "gillr", 17, c, w=74)


@sign("mayo_cono", 100, 230, "#d8d4cd")
def _(h):
    h.poly([(0, 140), (30, 128), (70, 138), (100, 126), (100, 230), (0, 230)], "#8fb0b8"); h.tx(50, 24, "2X1", "agency", 21, K, w=46, sl=6); h.tx(50, 48, "CONO DOBLE", "agency", 14, K, w=74)
    h.oval(50, 76, 21, 14, "#f0cf74"); h.oval(42, 68, 10, 7, "#f7e2a0"); h.oval(50, 94, 24, 14, "#e58f86"); h.oval(42, 90, 9, 5, "#f3b6ac"); h.poly([(30, 102), (72, 102), (62, 160), (44, 160)], "#23201f", smooth=False); h.tx(52, 128, "Mayo", "script", 8, WH, rot=78)
    h.poly([(10, 230), (14, 190), (26, 150), (28, 118), (36, 118), (38, 152), (48, 164), (48, 200), (60, 230)], "#dba581"); h.poly([(58, 150), (76, 118), (84, 120), (82, 142), (72, 166), (60, 168)], "#d09a76")
    h.rect(12, 188, 88, 204, WH, 8); h.tx(50, 196, "2X1 TODOS LOS JUEVES", "agency", 7, K, w=66)


@sign("almacen", 460, 130, "#1f3a30")
def _(h):
    for i in range(24):
        h.rect(i * 20, 0, i * 20 + 9, 130, "#26463a")
    h.tx(232, 66, "El Almacén Natural", "slabc", 50, "#12241c", w=424); h.tx(230, 62, "El Almacén Natural", "slabc", 50, "#a9d8b4", w=424); h.tx(230, 108, "DIETÉTICA", "gill", 12, "#cfe3d2", tr=0.15)


@sign("carrefour_express", 640, 180)
def _(h):
    c = "#f0803c"; h.tx(204, 66, "Carrefour", "slab", 58, c, w=400); carrefour(h, 520, 74, 118); h.tx(286, 138, "express", "candi", 38, c, w=232, ln=c, lw=1.6)


@sign("carrefour_azul", 620, 130, ppm=80)
def _(h): h.tx(196, 68, "Carrefour", "slab", 62, "#1d3f9c", w=380, ln="#1d3f9c", lw=1.2); carrefour(h, 520, 65, 114, "#d8232c", "#1d3f9c")


@sign("carrefour_blanco", 480, 100, "#1f4fa3")
def _(h): h.tx(166, 52, "Carrefour", "slab", 44, WH, w=280); h.rect(326, 8, 470, 92, WH, 6); carrefour(h, 398, 50, 68, "#d8232c", "#1d3f9c")


@sign("ind03", 480, 100)
def _(h): h.tx(105, 50, "IND", "twc", 92, "#a9b0b8", w=200); h.tx(276, 34, "Nº", "twc", 46, "#a9b0b8", w=56); h.tx(392, 50, "03", "twc", 92, "#a9b0b8", w=150)


@sign("lodepablo", 330, 100)
def _(h):
    h.tx(168, 60, "LoDePablo", "slab", 52, "#5a5f66", w=300); h.tx(165, 57, "LoDePablo", "slab", 52, WH, w=300)
    h.poly([(6, 14), (18, 4), (26, 10), (40, 6), (48, 16), (42, 30), (30, 26), (24, 36), (12, 30)], "#d8545c"); h.oval(16, 16, 2, 2, K); h.tx(170, 94, "PIZZERIA", "slab", 9, WH, tr=0.2)


@sign("sushi2x1", 455, 170, "#2b2f33")
def _(h):
    h.tx(150, 88, "sushi", "arial", 58, "#f2f2f0", w=200); h.poly([(262, 40), (340, 34), (424, 32), (436, 46), (438, 110), (424, 132), (340, 140), (278, 136), (264, 118)], "#e8e8e6"); h.poly([(268, 46), (340, 40), (418, 38), (430, 50), (431, 108), (418, 126), (340, 133), (282, 130), (270, 114)], "#d5303c")
    h.tx(350, 88, "2x1", "tre", 56, WH, w=134)


@sign("bevacqua", 330, 76, "#cfd0cd")
def _(h):
    c, e = "#e9e9e6", "#8f9190"
    h.line([(8, 30), (52, 30)], e, 1.4, False); h.line([(278, 30), (322, 30)], e, 1.4, False); h.tx(165, 30, "CARNES BEVACQUA", "twc", 29, c, w=214, ln=e, lw=1.6); h.tx(165, 62, "CARNES PREMIUM DE TERNERA - LECHONES - CABRITOS", "twcb", 8, "#7d7f7e", w=290)


for n_, L_ in (("bevacqua_a", ("CARNES DE", "TERNERA", "SALAMES", "DE LA CASA")), ("bevacqua_b", ("CABRITOS", "LECHONES", "EMBUTIDOS", "CASEROS"))):
    def _mk(L=L_):
        def f(h):
            h.rect(1, 1, 99, 109, None, 0, "#8a8a84", 1.5)
            for i, t in enumerate(L):
                h.tx(50, 18 + i * 25, t, "frankh", 11, "#9e3028" if i < 2 else K, w=min(84, len(t) * 9.4)); h.line([(8, 30.5 + i * 25), (92, 30.5 + i * 25)], "#a9a9a2", 0.7, False)
        return f
    sign(n_, 100, 110, "#efece2")(_mk())


@sign("wonder", 300, 88)
def _(h): h.tx(150, 32, "WONDER", "berl", 54, "#5c4a22", w=286); h.tx(147, 29, "WONDER", "berl", 54, "#e2b04c", w=286); h.tx(243, 76, "EXPRESS", "berl", 17, "#e2b04c", w=88)


def navaja(h, x, y, k, col):
    m = h.map(x, y, k)
    h.poly(m([(-28, -50), (-18, -52), (4, 40), (-2, 52), (-8, 44)]), col, smooth=False); h.poly(m([(20, -42), (28, -40), (6, 50), (0, 46)]), col, smooth=False)


@sign("vadon", 265, 110)
def _(h):
    navaja(h, 34, 54, 1.0, "#eceeec"); h.tx(150, 60, "adón", "bodc", 46, "#eceeec", w=170, ln="#eceeec", lw=0.6)


@sign("vadon_vidrio", 170, 200)
def _(h):
    g = "#b99a5a"; h.oval(80, 66, 46, 46, None, g, 1.6)
    for s in (-1, 1):
        for y in (30, 66, 100):
            h.line([(80 + s * 40, y), (80 + s * 58, y - 10), (80 + s * 62, y + 6), (80 + s * 50, y + 10), (80 + s * 48, y)], g, 2)
    navaja(h, 80, 66, 0.62, WH); h.line([(62, 104), (74, 98), (86, 104), (98, 98)], WH, 4); h.tx(80, 128, "BARBERÍA", "bodc", 11, WH, w=54); h.tx(48, 184, "@vadonbarberia", "bodc", 11, WH, w=88); h.tx(132, 176, "3543 534622", "bodc", 11, WH, w=70)


@sign("pizza_r", 84, 84)
def _(h):
    h.oval(42, 42, 41, 41, "#ecebe6"); h.oval(42, 42, 38, 38, "#d2262f"); h.tx(42, 34, "PIZZA", "gillc", 15, WH, w=50, ln=WH, lw=0.8); h.oval(42, 58, 10, 10, WH); h.tx(42, 58, "R", "times", 11, "#d2262f"); h.tx(42, 18, "LA MEJOR", "gillc", 5, WH)


@sign("divisar", 580, 125, "#2c5a47")
def _(h):
    w = "#e6ece6"
    L, R, T, B, q = 12, 398, 8, 117, 14
    e = []
    for cx, cy, a0, a1 in ((L, T, 90, 0), (R, T, 180, 90), (R, B, 270, 180), (L, B, 360, 270)):
        e += [(cx + q * math.cos(math.radians(a0 + (a1 - a0) * i / 8)), cy + q * math.sin(math.radians(a0 + (a1 - a0) * i / 8))) for i in range(9)]
    h.stroke(h.t(e), w, 1.8, True)
    h.oval(205, 34, 46, 27, "#c4cbc8"); c = Cartel(h.w, h.h, 580, 125); c.oval(205, 34, 46, 27, "#b7c92e"); x = int(205 * h.k[0]); h.im.alpha_composite(c.im.crop((x, 0, *c.im.size)), (x, 0))
    h.oval(205, 34, 23, 21, "#2c5a47"); h.oval(205, 34, 19, 17, "#d5dcd8"); h.oval(205, 34, 9, 9, "#2c5a47"); h.tx(205, 80, "DIVISAR", "timesr", 27, w, w=200, tr=0.08, sl=0); h.tx(205, 106, "ÓPTICA", "corbeli", 12, w, w=146, tr=0.4)
    for i, t in enumerate(("FILTROS ESPECIALES", "LENTES DE SOL", "AUDIOLOGÍA", "REHABILITACIÓN")):
        y = 18 + i * 29
        h.poly([(424 + i * 8, y - 9), (572, y - 9), (572, y + 9), (432 + i * 8, y + 9)], "#5f9c80", smooth=False); h.tx(566, y, t, "gillr", 11, w, al="r")


@sign("approach", 965, 135, "#27463c")
def _(h):
    w = "#eef0ea"
    h.tx(520, 52, "APPROACH", "fel", 52, w, w=350, ln=w, lw=1.8); h.line([(490, 66), (514, 82), (546, 74), (560, 54)], w, 3); h.arc(520, -300, 402, "· RESTO BAR ·", "goth", 14, w, 90, True, tr=0.2)
    for x, k in ((190, 1.15), (838, 1.0)):
        h.tx(x - 54 * k, 60, "STELLA", "cop", 14 * k, w, w=88 * k); h.oval(x + 1 * k, 60, 3 * k, 6 * k, "#c9272e"); h.tx(x + 54 * k, 60, "ARTOIS", "cop", 14 * k, w, w=88 * k)


@sign("approach_poster", 110, 170, "#1f3d33")
def _(h):
    h.tx(55, 14, "APPROACH", "fel", 10, WH, w=70, ln=WH, lw=0.4); h.tx(55, 30, "PROBÁ NUESTRAS HAMBURGUESAS", "twcb", 6, WH, w=98); h.tx(55, 39, "2 BURGERS COMPLETA O AMERICANA", "twcb", 5, WH, w=98); h.rect(30, 46, 80, 58, None, 4, WH, 1); h.tx(40, 52, "$", "tre", 7, WH)
    h.rect(8, 64, 102, 140, "#6b5038"); h.poly([(28, 92), (34, 74), (56, 68), (78, 76), (84, 92)], "#e0a24a"); h.rect(26, 92, 86, 97, "#f2ead0", 2); h.rect(24, 97, 88, 106, "#5a2d1a", 4); h.line([(24, 108), (40, 111), (56, 107), (72, 111), (88, 108)], "#6ba03c", 3); h.rect(28, 111, 84, 119, "#d99a44", 4)
    for i in range(9):
        h.line([(14 + i * 5, 136), (22 + i * 6, 114 + i % 3 * 3)], "#f0cc62", 3.4, False)
    h.line([(46, 152), (52, 158), (64, 146)], "#58b04a", 3.4, False)


@sign("gas", 70, 45, "#1a1b1c")
def _(h): h.tx(35, 22, "GAS", "goth", 11, WH); h.rect(29, 3, 41, 12, WH); h.rect(31, 33, 43, 42, WH)


def chui(h, x, y, w, col="#1b78b8", b="#3a9fd0", o="#e06a30"):
    k = w / 450; m = h.map(x, y, k, 988, 1680); L = 34 * k
    a = [(812 + 47 * math.cos(math.radians(t)), 1703 + 47 * math.sin(math.radians(t))) for t in range(48, 313, 8)]
    h.stroke(h.t(m(a)), col, L); h.line(m([(888, 1590), (888, 1750)]), col, L, False)
    h.stroke(h.t(m([(888 + 32 + 32 * math.cos(math.radians(t)), 1690 + 34 * math.sin(math.radians(t))) for t in range(180, 361, 10)] + [(952, 1750)])), col, L)
    h.stroke(h.t(m([(1000, 1656)] + [(1034 + 34 * math.cos(math.radians(t)), 1712 + 38 * math.sin(math.radians(t))) for t in range(180, -1, -10)] + [(1068, 1656)])), col, L); h.line(m([(1068, 1656), (1068, 1750)]), col, L, False)
    for c in (1128, 1184):
        h.line(m([(c, 1656), (c, 1750)]), col, L, False)
    p = m([(1128, 1594)])[0]; h.oval(*p, 28 * k, 28 * k, b); q = m([(1182, 1606)])[0]
    return q, k, o


@sign("chuii", 300, 155, "#ecebe7")
def _(h):
    h.rect(2, 2, 298, 153, None, 0, "#bdbab2", 3); q, k, o = chui(h, 146, 74, 238); h.oval(*q, 30 * k, 30 * k, "#ecebe7"); h.oval(*q, 21 * k, 21 * k, o); h.tx(150, 136, "helados", "gothr", 12, "#6b6e70", w=84)


@sign("chuii_poster", 360, 270, "#eeeef0")
def _(h):
    h.oval(120, 112, 116, 116, "#3a9fd0"); h.oval(262, 120, 92, 92, "#eeeef0"); h.oval(262, 120, 70, 70, "#e0602a"); h.rect(326, 0, 360, 270, "#eeeef0")
    q, k, o = chui(h, 236, 236, 124, "#2f96c8"); h.oval(*q, 30 * k, 30 * k, "#eeeef0"); h.oval(*q, 21 * k, 21 * k, o)


@sign("shell_precios", 190, 290, "#f5f5f3")
def _(h):
    for i, (a, b, p) in enumerate((("Súper", "", "1764"), ("V-Power", "Nitro+ Nafta", "2015"), ("V-Power", "Nitro+ Diesel", "1999"), ("Evolux", "Diesel", "1839"), ("GNC", "", "695"))):
        y = 34 + i * 50
        h.tx(12, y - 7, a, "arial", 8, "#33363a", al="l"); b and h.tx(12, y + 5, b, "arialr", 5, "#33363a", al="l"); h.tx(88, y, "$", "arial", 18, "#c9202a"); h.tx(178, y, p, "narrow", 28, "#c9202a", w=len(p) * 18, al="r", tr=0.12); h.line([(8, y + 25), (182, y + 25)], "#cfcfca", 1, False)


@sign("shell_peligro", 220, 80, "#f1f0ec")
def _(h): h.rect(2, 2, 218, 78, None, 0, "#b9b9b4", 2); h.tx(110, 32, "PELIGRO", "arial", 24, "#cf2a2a", w=126); h.tx(110, 62, "DESCARGA DE COMBUSTIBLE", "arial", 10, "#cf2a2a", w=172)


# ---------------------------------------------------------------- Vidón Bar

def _hoja_verde(h, w, H):
    h.rect(0, 0, w, H, "#22462f")


@sign("vidon_arco", 720, 160, "#25492f", ppm=92)
def _(h):
    for s in (0, 1):                                # trama de rombos en las puntas
        for i in range(17):
            for j in range(9):
                x, y = 8 + i * 9 + (j % 2) * 4.5, 8 + j * 11
                if i * 9 + j * 6 < 150:
                    h.oval(720 - x if s else x, y, 2.2, 2.6, "#1b3725")
    # retratos en sombra a cada lado, apenas más oscuros que el fondo
    for c, s in ((224, 1), (496, -1)):
        m = h.map(c, 84, 1)
        h.poly([(x if s > 0 else 2 * c - x, y) for x, y in m([(-60, 76), (-46, 40), (-26, 30), (-30, 4), (-36, -10), (-26, -36), (0, -50), (30, -46), (44, -22), (40, 8), (30, 26), (34, 38), (62, 48), (74, 76)])], "#1c3a26")
        h.poly([(x if s > 0 else 2 * c - x, y) for x, y in m([(-24, -6), (-10, -22), (14, -20), (24, -2), (20, 20), (0, 32), (-18, 20)])], "#2d5338")
        h.poly([(x if s > 0 else 2 * c - x, y) for x, y in m([(-46, -14), (-18, -30), (26, -32), (50, -16), (20, -20), (-14, -14)])], "#15301e")
        for a, b in (((-14, -4), (-4, -6)), ((8, -6), (18, -4)), ((-4, 16), (10, 16))):
            h.line([(x if s > 0 else 2 * c - x, y) for x, y in m([a, b])], "#1a3524", 3)
    quilmes(h, 96, 66, 132); quilmes(h, 624, 70, 132)
    h.rect(0, 0, 720, 3, "#3d6a48")


@sign("vidon_disco", 210, 210, ppm=170)
def _(h): h.oval(105, 105, 104, 104, "#e9ede2"); h.oval(105, 105, 95, 95, "#234a32"); vidon(h, 104, 94, 150)


@sign("vidon_poste", 370, 304, ppm=110)
def _(h):
    h.oval(185, 152, 184, 151, "#7f8c84"); h.oval(185, 152, 178, 146, "#66756c"); h.oval(185, 152, 112, 112, None, "#dfe5de", 2.6); vidon(h, 185, 140, 176, "#dfe5de")


@sign("vidon_pilar", 125, 290, "#25492f", ppm=100)
def _(h):
    vidon(h, 62, 40, 74); quilmes(h, 62, 236, 84)
    h.poly([(0, 290), (0, 150), (22, 120), (40, 96), (66, 92), (86, 110), (90, 140), (108, 160), (125, 200), (125, 200)], "#1f4029")
    quilmes(h, 62, 236, 88)


def jugador(h, x, y, k, pose, shirt, short, sock, num=""):
    """Futbolista del mural: cabeza, camiseta, pantalón y piernas con pluma. x, y = cadera."""
    m, skin = h.map(x, y, k), "#c08c6a"
    for q, w in pose["piernas"]:
        a, b, c = q
        h.pl(m([(*a, 17 * w), (*b, 14 * w)]), skin); h.pl(m([(*b, 13 * w), (*c, 9 * w)]), sock); h.pl(m([(*c, 9), (c[0] + pose["pie"], c[1] + 3, 7)]), "#17181a")
    h.poly(m(pose["pant"]), short)
    for q in pose["brazos"]:
        h.pl(m([(*q[0], 12), (*q[1], 9), (*q[2], 7)]), skin); h.pl(m([(*q[0], 15), ((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2, 13)]), shirt)
    h.poly(m(pose["torso"]), shirt)
    if num:
        h.tx(*m([pose["num"]])[0], num, "arial", 22 * k, WH, sl=0)
    a, b = pose["cabeza"]
    h.pl(m([(a - 1, b + 16, 10), (a, b + 8, 10)]), skin); h.oval(*m([(a, b)])[0], 11 * k, 14 * k, skin); h.poly(m([(a - 13, b + 2), (a - 13, b - 12), (a, b - 19), (a + 13, b - 12), (a + 13, b + 1), (a + 7, b - 7), (a - 6, b - 8)]), "#1c1714")


@sign("vidon_mural", 1420, 415, "#3f4a52", ppm=72)
def _(h):
    """Mural de Diego (firmado @caro.coper), redibujado a ojo: 1600 × 500 puntos de la foto ya enderezada."""
    g = random.Random(10)
    m = h.map(0, 0, 0.8875, 0, 0)
    h.rect(0, 0, 1420, 130, "#39434d")
    for i in range(150):                             # techo de la tribuna: pinceladas horizontales
        x, y = g.uniform(-40, 1400), g.uniform(4, 130)
        h.line([(x, y), (x + g.uniform(20, 120), y + g.uniform(-1, 1))], g.choice(["#2b333b", "#46525d", "#333d46", "#525f6a"]), g.uniform(3, 8), False)
    h.rect(0, 118, 1420, 285, "#565e64")
    for i in range(5200):                            # público en puntitos
        x, y = g.uniform(0, 1420), 110 + 172 * g.random() ** 0.8
        q = g.uniform(1.1, 2.4)
        h.oval(x, y, q, q * 1.2, g.choice(["#d9d9d2", "#b9bcb8", "#8b9196", "#3a4046", "#2b3036", "#e6e4da", "#7f8a94"]))
    h.rect(0, 278, 1420, 290, "#8a5a36"); 
    for i in range(12):
        h.rect(i * 120, 278, i * 120 + 70, 290, ("#3a5a8c", "#c8b25a", "#7a3330")[i % 3])
    h.rect(0, 290, 1420, 415, "#3f7a45")
    for i in range(7):
        h.poly([(0, 296 + i * 20), (1420, 292 + i * 20), (1420, 300 + i * 20), (0, 306 + i * 20)], "#4a8a4e" if i % 2 else "#37703f", smooth=False)
    h.line([(380, 350), (1420, 312)], "#cfe0c8", 3, False)
    # pelota de arriba
    c = m([(268, 50)])[0]
    h.oval(*c, 98, 62, "#e8e9e4")
    for a, b, r in ((-52, 4, 17), (4, -20, 18), (52, 6, 17), (-22, 34, 14), (28, 36, 14)):
        h.poly([(c[0] + a + r * math.cos(math.tau * i / 5 - 1.57), c[1] + b + r * 0.72 * math.sin(math.tau * i / 5 - 1.57)) for i in range(5)], "#6d767c", smooth=False)
    # busto (coordenadas de la ampliación, 0.8875 cm por punto)
    ink, sk, li, sd = "#16181c", "#d9b7a0", "#ecd3c2", "#a9806a"
    y0 = lambda q: m([(a, b - 40) for a, b in q])
    h.poly(y0([(178, 236), (186, 208), (206, 192), (236, 186), (272, 178), (312, 184), (346, 196), (370, 220), (386, 250), (398, 290), (404, 324), (398, 356), (384, 382), (362, 400), (326, 404), (300, 392), (214, 398), (194, 380), (196, 330), (186, 290)]), ink)
    for i in range(70):                              # rulos del borde
        a = g.uniform(-1.9, 1.2); r = g.uniform(0.92, 1.05)
        x, y = 300 + 100 * r * math.cos(a), 290 + 108 * r * math.sin(a) - 6
        h.oval(*y0([(x, y)])[0], 9, 8, ink)
    h.poly(y0([(208, 360), (212, 404), (196, 418), (230, 474), (330, 410), (318, 392), (322, 340)]), sd); h.poly(y0([(214, 384), (218, 420), (240, 452), (276, 430), (300, 400), (290, 376)]), sk)
    h.poly(y0([(204, 230), (232, 224), (262, 222), (296, 226), (316, 244), (326, 280), (330, 312), (322, 338), (296, 352), (262, 360), (226, 362), (204, 350), (194, 326), (190, 298), (188, 272), (186, 256), (194, 240)]), sk)
    h.poly(y0([(322, 312), (338, 306), (346, 318), (338, 338), (318, 346)]), sk, sd, 2)
    h.poly(y0([(296, 232), (318, 250), (328, 300), (320, 336), (292, 350), (304, 316), (306, 276)]), sd)
    h.poly(y0([(208, 236), (240, 230), (248, 240), (222, 246), (206, 252)]), ink); h.poly(y0([(258, 230), (286, 236), (300, 248), (278, 246), (258, 240)]), ink)      # cejas
    for a, b in ((222, 258), (272, 256)):
        h.poly(y0([(a - 14, b + 2), (a, b - 5), (a + 15, b + 2), (a, b + 6)]), "#f4f1ea"); h.oval(*y0([(a - 2, b)])[0], 4.6, 4.2, ink); h.line(y0([(a - 15, b + 1), (a, b - 6), (a + 16, b + 1)]), ink, 2.4)
    h.poly(y0([(238, 252), (246, 252), (250, 276), (244, 288), (222, 290), (212, 282), (222, 274)]), li); h.line(y0([(212, 283), (222, 291), (236, 290), (246, 286)]), sd, 3); h.line(y0([(246, 254), (252, 274)]), sd, 2.6)
    h.poly(y0([(202, 302), (222, 296), (246, 298), (262, 304), (246, 318), (222, 320), (206, 314)]), "#8c3f38"); h.poly(y0([(208, 303), (226, 300), (252, 303), (242, 310), (216, 311)]), "#f6f3ec"); h.line(y0([(210, 326), (228, 330), (248, 324)]), sd, 3)
    h.poly(y0([(204, 346), (226, 356), (262, 354), (290, 346), (268, 366), (226, 368)]), sd)
    h.poly(y0([(92, 560), (108, 460), (150, 424), (198, 404), (228, 474), (334, 396), (384, 402), (418, 410), (402, 470), (384, 560)]), "#24529c"); h.poly(y0([(300, 440), (400, 412), (390, 480), (376, 560), (300, 560)]), "#1c4386")
    for q in ([(130, 470), (150, 520), (146, 552)], [(180, 450), (200, 510), (196, 552)], [(340, 440), (330, 500), (340, 552)]):
        h.line(y0(q), "#3868b4", 4)
    h.poly(y0([(188, 408), (206, 404), (230, 454), (318, 396), (340, 398), (222, 480)]), "#eceae2", smooth=False); h.line(y0([(214, 414), (236, 446), (270, 436), (308, 404)]), "#3a2a22", 2.4)
    # jugadores del gol del siglo
    blue, wht, dk = "#2f5fa8", "#e9e8e2", "#20242e"
    corre = {"torso": [(-20, -4), (-24, -40), (-16, -66), (10, -70), (28, -60), (24, -30), (20, 0)], "num": (4, -38), "cabeza": (-14, -84), "pie": -10, "pant": [(-22, -6), (20, -4), (30, 24), (4, 26), (-26, 22)],
             "piernas": [(((-10, 18), (-22, 52), (-50, 86)), 1.0), (((14, 18), (26, 46), (14, 92)), 1.0)], "brazos": [((-18, -56), (-34, -28), (-56, -4)), ((22, -54), (36, -30), (30, -8))]}
    salta = {"torso": [(-22, 0), (-14, -40), (4, -64), (26, -58), (26, -20), (16, 4)], "num": (0, 0), "cabeza": (26, -74), "pie": 10, "pant": [(-26, -6), (18, 0), (18, 30), (-10, 34), (-34, 24)],
             "piernas": [(((-18, 22), (-34, 50), (-66, 78)), 1.0), (((4, 26), (-8, 54), (0, 84)), 1.0)], "brazos": [((10, -58), (12, -96), (10, -136)), ((22, -48), (34, -26), (30, -6))]}
    tira = {"torso": [(-18, 0), (-24, -36), (-18, -68), (10, -72), (28, -58), (24, -20), (22, 2)], "num": (0, -36), "cabeza": (-8, -88), "pie": 12, "pant": [(-20, -4), (22, -4), (34, 22), (6, 28), (-22, 24)],
            "piernas": [(((-10, 20), (-14, 56), (-8, 98)), 1.0), (((18, 18), (64, 34), (46, 82)), 1.0)], "brazos": [((-18, -56), (-34, -28), (-42, -2)), ((22, -56), (62, -34), (104, -44))]}
    parado = {"torso": [(-24, 0), (-26, -40), (-20, -72), (4, -78), (26, -70), (26, -36), (22, 2)], "num": (0, -40), "cabeza": (4, -92), "pie": 8, "pant": [(-26, -4), (24, -4), (26, 34), (2, 36), (-26, 34)],
              "piernas": [(((-14, 30), (-16, 60), (-12, 100)), 1.0), (((14, 30), (18, 60), (20, 100)), 1.0)], "brazos": [((-20, -62), (-36, -34), (-20, -8)), ((22, -62), (38, -34), (24, -8))]}
    P = lambda a, b: m([(a, b - 6)])[0]
    jug = jugador

    def jugador_(h, x, y, k, *r):
        jug(h, x, y - 22, k * 0.8, *r)
    jugador_(h, *P(604, 418), 0.92, salta, wht, wht, wht); jugador_(h, *P(545, 392), 0.92, corre, blue, dk, wht, "11")
    # arquero caído
    a = h.map(*P(700, 446), 0.8)
    h.pl(a([(60, 24, 26), (110, 18, 20), (160, 26, 16)]), wht); h.pl(a([(56, 36, 22), (100, 40, 18), (150, 44, 14)]), "#c08c6a"); h.poly(a([(-56, 40), (-50, 4), (-26, -14), (10, -4), (52, 14), (62, 40), (20, 52), (-20, 46)]), "#7e8790"); h.pl(a([(-30, -6, 14), (6, -26, 12), (40, -40, 10)]), "#3c434a"); h.pl(a([(-52, 14, 13), (-56, 40, 11), (-50, 56, 9)]), "#7e8790")
    h.oval(*a([(-58, -14)])[0], 11, 13, "#c08c6a", rot=30); h.poly(a([(-72, -18), (-66, -34), (-48, -30), (-46, -16), (-58, -24)]), ink)
    jugador_(h, *P(925, 392), 0.92, {**parado, "piernas": [(((-10, 30), (30, 64), (12, 112)), 1.0), (((14, 28), (50, 50), (26, 104)), 1.0)]}, wht, wht, wht); jugador_(h, *P(880, 392), 0.98, tira, blue, dk, wht, "10")
    b = P(1040, 398); h.oval(*b, 16, 15, "#eceae2"); h.poly([(b[0] + 6 * math.cos(math.tau * i / 5), b[1] + 6 * math.sin(math.tau * i / 5)) for i in range(5)], "#4a5158", smooth=False)
    jugador_(h, *P(1118, 340), 0.62, parado, blue, dk, wht)
    a = h.map(*P(1190, 412), 0.8)                   # inglés barriéndose y el que cae sobre él
    h.pl(a([(20, 20, 26), (70, 26, 20), (130, 40, 14)]), wht); h.pl(a([(24, 4, 22), (80, -4, 18), (120, 26, 14)]), wht); h.poly(a([(-76, 10), (-60, -20), (-20, -26), (24, -10), (30, 26), (-10, 34), (-56, 28)]), wht); h.pl(a([(-70, 8, 12), (-100, 40, 10), (-140, 56, 8)]), "#c08c6a"); h.oval(*a([(-72, -30)])[0], 11, 13, "#c08c6a"); h.poly(a([(-86, -30), (-82, -46), (-62, -46), (-58, -30), (-72, -38)]), "#3a2a1e")
    jugador_(h, *P(1262, 352), 0.86, {**corre, "brazos": [((-18, -56), (-40, -20), (-70, 6))]}, blue, dk, wht); jugador_(h, *P(1330, 392), 0.92, {**parado, "cabeza": (-2, -92), "piernas": [(((-14, 30), (-44, 50), (-20, 92)), 1.0), (((10, 30), (-6, 60), (20, 96)), 1.0)]}, wht, wht, wht); jugador_(h, *P(1492, 372), 1.05, parado, wht, "#a9bcd0", wht)
    h.tx(104, 402, "@CARO.COPER", "comic", 12, "#e4e6e0", w=132)
    d = h.im.getchannel("A")                         # chapa acanalada
    for y in range(0, 415, 9):
        h.line([(0, y), (1420, y)], "#2f373d", 0.7, False)
    h.im.putalpha(d)


@sign("lodepablo_pared", 390, 262)
def _(h):
    c = "#d9d7cd"                                    # letras pintadas y gastadas en la pared
    h.tx(168, 22, "LO DE", "slab", 26, c, w=88); h.tx(150, 92, "PABLO", "slab", 72, c, w=268, rot=6)
    h.tx(200, 150, "VILLA ALLENDE", "slab", 15, c, w=130); h.tx(195, 202, "ALMACÉN DE", "slab", 17, c, w=110); h.tx(200, 238, "RAMOS GENERALES", "slab", 32, c, w=350)


@sign("portho", 260, 110, ppm=150)
def _(h):
    for d, c in ((3, "#7f8488"), (0, "#f3f3f0")):
        h.tx(130 + d, 55 + d, "Portho", "script", 74, c, w=236, ln=c, lw=2.2)


@sign("portho_disco", 70, 70, ppm=200)
def _(h):
    h.oval(35, 35, 34, 34, "#f3f2ee", "#c9c9c5", 1.5); h.tx(35, 35, "Portho", "script", 17, "#a23a35", w=52, ln="#a23a35", lw=0.5)


@sign("portho_promo", 90, 130, "#6b2420", ppm=120)
def _(h):
    h.tx(45, 13, "PROMO CAMPO", "lato", 8, "#f3e9dc", w=70); h.rect(6, 24, 84, 108, "#d8c3a4", 3)
    h.oval(34, 70, 25, 14, "#f6f2ea"); h.oval(34, 67, 15, 8, "#c98a45"); h.oval(63, 48, 14, 9, "#f6f2ea"); h.oval(63, 47, 10, 6, "#7a4a2c")
    h.oval(62, 86, 17, 9, "#f6f2ea"); h.oval(62, 84, 11, 6, "#e0b46a"); h.rect(18, 114, 72, 118, "#f3e9dc", 2)


@sign("pisocompartido", 440, 62, ppm=110)
def _(h):
    c = "#eceae6"
    h.tx(66, 28, "p\u0131so", "latol", 34, c, w=116, ln=c, lw=0.6); h.tx(282, 28, "compart\u0131do", "lato", 36, c, w=300, ln=c, lw=0.8)


@sign("feliz_viaje", 170, 46, ppm=130)
def _(h): h.tx(85, 18, "Feliz Viaje", "script", 22, "#f1f0ec", w=150, ln="#f1f0ec", lw=0.6); h.rect(30, 38, 140, 39.5, "#f1f0ec")


@sign("estacion_medalla", 130, 130, ppm=130)
def _(h):
    r, k = "#8a4a30", "#4f2a1e"
    h.oval(65, 65, 64, 64, "#6f7478"); h.oval(65, 65, 56, 56, r, k, 3); h.line([(28, 82), (102, 82)], k, 3, False)
    for x, t in ((50, 40), (76, 34)):
        h.line([(x, 82), (x + 2, t)], k, 3, False)
        for a in range(-2, 3):
            h.pl([(x + 2, t, 3), (x + 2 + a * 7, t - 7 + abs(a) * 3, 2.5), (x + 2 + a * 11, t + 1 + abs(a) * 4, 1.2)], k)
    h.rect(40, 90, 90, 94, k); h.rect(48, 99, 82, 102, k)


@sign("betos_delivery", 150, 52, ppm=150)
def _(h):
    c = "#e6e7e6"
    h.tx(75, 15, "DELIVERY", "lato", 21, c, w=140, ln=c, lw=0.8); h.tx(75, 40, "436400", "lato", 16, c, w=92, ln=c, lw=0.6)


@sign("betos_letras", 330, 52, ppm=140)
def _(h):
    for d, c in ((2.5, "#2b3140"), (0, "#e9ebec")):
        h.tx(165 + d, 25 + d, "BETOS LOMITOS", "gillc", 40, c, w=316, ln=c, lw=1.6)
    h.tx(165, 25, "BETOS LOMITOS", "gillc", 40, "#aeb4bd", w=316)


@sign("betos_pizarra", 70, 120, "#eceae4", ppm=120)
def _(h):
    h.rect(5, 5, 65, 115, "#1d1f20")
    for i, w in enumerate((40, 48, 30, 0, 44, 36, 48, 0, 40, 28)):
        if w:
            h.pl([(35 - w / 2, 16 + i * 10, 1.6), (35 - w / 4, 13 + i * 10, 1.6), (35, 17 + i * 10, 1.6), (35 + w / 2, 14 + i * 10, 1.6)], "#e8e6df")


@sign("pedidos", 34, 34, ppm=160)
def _(h): h.rect(0, 0, 34, 34, "#d5203f", 5); h.tx(17, 17, "P", "latoi", 21, "#fbfbfb", ln="#fbfbfb", lw=1.2)
