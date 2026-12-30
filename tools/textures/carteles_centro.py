"""Carteles del centro (decisión 71): Avenida Goycoechea de Hipólito Yrigoyen a Ricardo Balbín y primera cuadra de Rivadavia.

Dibujos propios mirando 100 fotos. Lo tapado o ilegible no se inventa: esos carteles van lisos en la fachada.
"""
from __future__ import annotations

import math

from carteles_base import K, WH, coca, pritty, sign
from carteles_goycochea import linea

RD, NV, YE = "#d3222a", "#1d2f6f", "#f3c21f"


def flor(h, x, y, r, cols=("#e63f7d", "#4fb848", "#f39a1f", "#36a3dc")):
    """Molinete de óvalos de Red Sarmiento."""
    for i, c in enumerate(cols):
        a = math.radians(45 + 90 * i)
        h.oval(x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a), r * 0.62, r * 0.36, c, rot=45 + 90 * i)


def cruz(h, x, y, r, col):
    h.rect(x - r, y - r * 0.34, x + r, y + r * 0.34, col); h.rect(x - r * 0.34, y - r, x + r * 0.34, y + r, col)


def tiza(name, w, h_, *filas, tit=None, bg="#22252a"):
    """Pizarra de vereda con marco de madera."""
    @sign(name, w, h_, "#8a5b3c")
    def _(h):
        h.rect(5, 5, w - 5, h_ - 5, bg)
        n = len(filas) + (1 if tit else 0)
        for i, s in enumerate(((tit,) if tit else ()) + filas):
            h.tx(w / 2, 5 + (h_ - 10) * (i + 0.5) / n, s, "segr", (h_ - 10) / n * 0.42, YE if tit and i == 0 else WH, w=(w - 20) * min(1, max(0.45, len(s) / 9)))


# ---------------------------------------------------------------- Yrigoyen a Maipú y Jujuy
@sign("cen_avitue", 260, 90, "#d9cfb8")
def _(h):
    h.rect(3, 3, 257, 87, None, 0, "#7d705c", 1.5); h.tx(140, 38, "Avitue", "edw", 34, "#2b2622", w=190); h.tx(172, 74, "ESTILISTAS", "copl", 8, "#2b2622", w=120, tr=0.1); h.tx(56, 68, "L'ORÉAL", "gothr", 10, "#2b2622", w=66)


@sign("cen_103", 420, 130, "#3f93d2")
def _(h):
    h.poly([(330, 0), (420, 0), (420, 130), (290, 130)], "#f1f3f4", None, 0, False); h.tx(200, 65, "103", "goth", 58, WH, w=150)
    h.line([(58, 32), (50, 62), (68, 92), (98, 102)], WH, 13); h.line([(58, 32), (70, 36)], WH, 15); h.line([(90, 96), (98, 102)], WH, 15)


@sign("cen_seguridad", 1160, 130, "#f1f3f4")
def _(h):
    c = "#5a5f66"
    h.tx(370, 42, "SEGURIDAD CIUDADANA", "cal", 36, c, w=560); h.tx(370, 96, "Centro de Operaciones y Monitoreo", "cal", 34, c, w=700); h.line([(762, 30), (762, 102)], c, 3)
    h.oval(842, 65, 46, 46, None, c, 5); h.line([(806, 82), (826, 62), (842, 78), (860, 50), (880, 74)], c, 5); h.line([(812, 92), (842, 86), (874, 92)], c, 4); h.line([(842, 78), (842, 34)], c, 4)
    h.tx(1020, 42, "Municipalidad de", "cal", 24, c, w=230); h.tx(1020, 88, "Villa Allende", "cal", 36, c, w=230)


linea("cen_com", 900, 60, "#e3b53a", (470, 31, "CENTRO DE OPERACIONES Y MONITOREO", "cal", 32, "#3a352a", 740))


@sign("cen_import", 1000, 130, "#f4f5f6")
def _(h):
    for i in range(14):
        h.line([(0, 9 * i + 5), (1000, 9 * i + 5)], "#dfe3e6", 1.2, False)
    cs = ("#e53a3a", "#f08a24", "#f3d52a", "#54b848", "#2f8fd8", "#7a4bb0")
    for x in (120, 880):
        for i, c in enumerate(cs):
            y0, y1 = 14 + i * 17, 14 + (i + 1) * 17
            r = lambda y: 52 * math.sqrt(max(0.05, 1 - ((y - 65) / 60) ** 2))
            h.poly([(x - r(y0), y0), (x + r(y0), y0), (x + r(y1), y1), (x - r(y1), y1)], c, None, 0, False)
    h.tx(388, 56, "Import", "blki", 50, "#2f8fd8", w=330, sl=6, ln=WH, lw=5); h.tx(566, 60, ".", "blk", 50, RD); h.tx(690, 60, "cba", "blki", 44, "#f08a24", w=200, sl=6, ln=WH, lw=5); h.tx(500, 114, "Importadores y mayoristas", "cal", 11, NV, w=330)


linea("cen_import_v", 90, 200, "#23508f", (45, 30, "LIBRERÍA", "arial", 12, WH, 78), (45, 70, "BAZAR", "arial", 12, WH, 60), (45, 110, "HERRAMIENTAS", "arial", 9, WH, 80), (45, 150, "JUGUETERÍA", "arial", 10, WH, 78))
linea("cen_import_v2", 90, 200, "#23508f", (45, 30, "MAQUILLAJES", "arial", 10, WH, 80), (45, 75, "UÑAS", "arial", 13, WH, 50), (45, 120, "PESTAÑAS", "arial", 11, WH, 76), (45, 165, "BIJOUTERIE", "arial", 10, WH, 78))
linea("cen_import_v3", 40, 220, "#23508f", *[(20, 14 + i * 21.5, c, "blk", 13, WH, 5 if c == "Í" else 16) for i, c in enumerate("JUGUETERÍA")])
linea("cen_vende", 230, 120, "#f4f5f6", (115, 24, "VENDE", "blk", 26, "#e2483a", 180), (115, 74, "RE/MAX", "blk", 18, "#2a4f9c", 120))
@sign("cen_playa", 460, 90, "#f1c327")
def _(h):
    h.rect(4, 5, 456, 85, "#f6f2dc"); h.rect(16, 6, 74, 56, "#3a4fc0"); h.tx(45, 31, "E", "blk", 34, WH)
    h.poly([(12, 80), (14, 66), (26, 64), (34, 54), (58, 54), (66, 64), (80, 66), (82, 80)], K, None, 0, False); h.oval(28, 80, 7, 7, K); h.oval(66, 80, 7, 7, K); h.poly([(33, 63), (37, 57), (55, 57), (60, 63)], "#cfe0ea", None, 0, False)
    h.tx(268, 46, "PLAYA DEL CENTRO", "gillc", 48, K, w=356)


@sign("cen_lavilla", 420, 92, "#e9b23a")
def _(h):
    fr = ("#d6352c", "#f08a24", "#6fae3a", "#f3d52a", "#8c2f5e", "#4f8c33")
    for i in range(64):
        x, y = (i * 53) % 420, (i * 37) % 92
        h.oval(x, y, 15 + i % 4 * 3, 14 + i % 3 * 3, fr[i % 6]); h.oval(x - 4, y - 5, 4, 3, "#fff3d0")
    h.poly([(210, 4), (330, 46), (210, 88), (90, 46)], "#d8322c", WH, 2, False); h.tx(210, 48, "La Villa", "brush", 30, WH, w=150)


@sign("cen_buen", 340, 70, "#1b1c1f")
def _(h):
    h.tx(170, 35, "BUEN GUSTO", "goth", 34, "#7a5a38", w=310)
    h.tx(170, 35, "BUEN GUSTO", "gothr", 34, "#ffe0a0", w=306)


linea("cen_panch", 130, 82, "#2a1c17", (65, 20, "PANCHERÍA", "blk", 13, YE, 110), (65, 64, "BUEN GUSTO", "blk", 13, YE, 112), (65, 42, "~~~~", "blk", 20, "#c8402c", 90))


@sign("cen_libreria", 260, 74, "#f1efec")
def _(h):
    for x in (28, 232):
        h.oval(x, 28, 20, 20, RD); h.poly([(x - 14, 40), (x + 14, 40), (x, 68)], RD, None, 0, False); h.rect(x - 11, 20, x + 11, 34, WH); h.line([(x, 20), (x, 34)], RD, 2, False)
    h.tx(130, 20, "LIBRERÍA DEL", "blk", 13, RD, w=140); h.tx(130, 47, "CENTRO", "blk", 25, RD, w=150)


linea("cen_libreria_v", 34, 190, "#f1efec", *[(17, 12 + i * 18.5, c, "blk", 11, RD, 4 if c == "I" else 14) for i, c in enumerate("FOTOCOPIAS")])
linea("cen_simple", 170, 80, "#2b3442", (85, 42, "Simple", "georgiar", 34, "#d9c08a", 140))


@sign("cen_ergueta", 230, 76)
def _(h): h.tx(60, 22, "ESTEVAN", "goth", 13, "#7b7f86", w=100); h.tx(70, 52, "de ERGUETA", "goth", 13, "#7b7f86", w=126)


@sign("cen_farmacia", 520, 84)
def _(h): h.tx(260, 42, "FARMACIA", "blk", 60, "#c9ccd2", w=500); h.tx(257, 40, "FARMACIA", "blk", 60, "#26356f", w=496)


@sign("cen_1977", 110, 80)
def _(h): h.tx(55, 22, "DESDE", "gothr", 18, "#6d7178", w=96); h.tx(55, 55, "1977", "gothr", 26, "#6d7178", w=92)


@sign("cen_cruz", 70, 70, "#e9f2ea")
def _(h): h.rect(2, 2, 68, 68, "#1f9a4c"); cruz(h, 35, 35, 28, WH); cruz(h, 35, 35, 20, "#1f9a4c")


linea("cen_drug", 280, 120, "#1a1b1d", (140, 34, "DRUGSTORE", "goth", 30, WH, 250), (140, 86, "LA TORRE", "goth", 30, WH, 230))


@sign("cen_muni", 460, 270)
def _(h):
    c, d = "#5a4636", "#8a745c"
    h.poly([(112, 14), (152, 22), (192, 14), (196, 62), (184, 92), (152, 112), (120, 92), (108, 62)], c, None, 0, False); h.poly([(120, 26), (152, 32), (184, 26), (187, 62), (177, 84), (152, 100), (127, 84), (117, 62)], d, None, 0, False)
    h.poly([(126, 66), (142, 46), (152, 60), (164, 42), (180, 66)], c, None, 0, False); h.line([(126, 74), (180, 74)], c, 4); h.line([(134, 83), (170, 83)], c, 3); h.oval(152, 38, 6, 6, c)
    h.tx(230, 166, "MUNICIPALIDAD", "gothr", 34, c, w=430, ln=c, lw=3); h.tx(230, 226, "VILLA ALLENDE", "gothr", 34, c, w=430, ln=c, lw=3)


# ---------------------------------------------------------------- Maipú a Sargento Cabral
@sign("cen_optica", 470, 118, "#d9dcdf")
def _(h):
    h.tx(110, 32, "ÓPTICA", "blk", 32, K, w=190); h.tx(110, 78, "Fotolent", "script", 26, K, w=170)
    h.rect(232, 0, 470, 118, "#15171b"); h.oval(330, 52, 46, 54, "#caa184"); h.oval(330, 20, 48, 26, "#1d2f8c"); h.rect(286, 40, 324, 62, "#23262b", 8); h.rect(334, 40, 374, 62, "#23262b", 8); h.oval(424, 48, 18, 18, None, WH, 7); h.tx(424, 90, "OAKLEY", "goth", 9, WH, w=56)


linea("cen_takos", 160, 118, "#2b2d33", (80, 26, "TAKO'S", "blk", 19, WH, 116), (80, 52, "de la Villa", "ariali", 10, WH, 80), (80, 96, "TALLER DE CALZADO", "arial", 10, WH, 146))


@sign("cen_ab", 220, 118, "#1b1c1f")
def _(h):
    for i in range(7):
        h.line([(120 + i * 16, 0), (150 + i * 16, 70)], "#8d9197", 5, False)
    h.tx(66, 40, "AB", "blk", 44, WH, w=100); h.tx(110, 94, "PELUQUERÍA", "gothr", 20, WH, w=200)


@sign("cen_piojo", 360, 138, "#ecdf6a")
def _(h):
    h.tx(200, 24, "TIENDA", "blk", 17, "#5a7a3a", w=110); h.tx(215, 72, "EL PIOJO", "cooper", 42, WH, w=262, ln=RD, lw=9); h.tx(215, 72, "EL PIOJO", "cooper", 42, "#f2d43a", w=256)
    h.tx(200, 118, "DAMAS Y CABALLEROS", "blk", 11, RD, w=220); h.oval(42, 62, 24, 30, "#7fae4a"); h.oval(34, 52, 6, 8, WH); h.oval(50, 52, 6, 8, WH); h.oval(35, 53, 2.6, 3.4, K); h.oval(49, 53, 2.6, 3.4, K); h.line([(30, 74), (42, 82), (54, 74)], K, 2.4)


linea("cen_dieguito", 330, 118, "#2f82bd", (165, 26, "DIEGUITO", "blk", 24, WH, 200), (165, 54, "Tiendas", "blk", 14, WH, 100), (165, 80, "Indumentaria para toda la Familia", "ariali", 10, WH, 250), (165, 102, "Blanco - Calzados", "ariali", 10, WH, 140))


@sign("cen_credicoop", 460, 66, "#3b3f45")
def _(h):
    h.tx(230, 28, "CREDICOOP", "times", 28, WH, w=250)
    for i, c in enumerate(("#d8322c", "#ef7a22", "#f3d52a", "#54b848", "#2f8fd8", "#2a3f9c", "#7a4bb0", "#d8322c", "#ef7a22", "#f3d52a", "#54b848", "#2f8fd8", "#2a3f9c", "#7a4bb0")):
        h.rect(i * 460 / 14, 54, (i + 1) * 460 / 14, 66, c)


@sign("cen_vig", 250, 66, "#d9512b")
def _(h): cruz(h, 34, 33, 19, WH); h.tx(150, 33, "VIGFarma", "tre", 30, WH, w=176)


@sign("cen_almacen", 330, 60)
def _(h): h.tx(165, 32, "El Almacén Natural", "poor", 34, "#1f3a2c", w=316, ln="#1f3a2c", lw=4); h.tx(165, 32, "El Almacén Natural", "poor", 34, "#cfe6d4", w=312)


@sign("cen_charote", 340, 170, "#20241c")
def _(h):
    h.poly([(200, 0), (340, 0), (340, 170), (260, 170)], "#2f3a22", None, 0, False); h.tx(118, 52, "MAXIKIOSCO", "blk", 25, "#d6dc52", w=200); h.tx(118, 98, "CHAROTE", "blk", 33, "#d6dc52", w=206)
    h.oval(276, 78, 52, 52, "#d6dc52"); h.oval(276, 78, 45, 45, "#20241c"); h.tx(276, 66, "Pritty", "berl", 25, "#d6dc52", w=78, rot=8); h.tx(276, 98, "CERO", "blk", 13, "#d6dc52", w=46)


linea("cen_hola", 440, 92, "#6b1a2f", (140, 40, "Hola", "script", 40, WH, 150), (300, 42, "CASA", "gothr", 34, WH, 160), (220, 80, "Creamos hogar, todos los días.", "gothr", 10, WH, 230))


@sign("cen_wu", 420, 92, "#26272b")
def _(h): h.line([(28, 26), (46, 66), (64, 26), (82, 66), (100, 26)], YE, 13, False); h.tx(258, 46, "WesternUnion", "tre", 32, WH, w=290)


@sign("cen_pf", 420, 92, "#f0b41e")
def _(h):
    c = "#5b2a7c"
    h.oval(48, 46, 30, 30, None, c, 7); h.line([(34, 58), (48, 28), (62, 58)], c, 6, False); h.tx(170, 46, "PAGO", "blk", 32, c, w=150); h.tx(320, 46, "Fácil", "forte", 36, c, w=130)


linea("cen_pf2", 170, 170, "#f0b41e", (85, 40, "¡PÁ,", "blk", 26, "#5b2a7c", 90), (85, 84, "DAME", "blk", 26, "#5b2a7c", 120), (85, 128, "PLATA!", "blk", 26, "#5b2a7c", 146))
linea("cen_wu2", 170, 170, "#2b2c30", (85, 46, "Enviá y", "tre", 20, WH, 110), (85, 80, "recibí dinero", "tre", 20, WH, 150), (85, 132, "WU", "blk", 34, YE, 84))


@sign("cen_grido", 330, 200, "#1a05a0")
def _(h):
    h.tx(165, 74, "grido", "berl", 78, WH, w=262)
    h.line([(66, 128), (100, 156), (165, 170), (230, 156), (264, 128)], "#e02b2b", 13); h.poly([(52, 122), (74, 116), (80, 134)], "#e02b2b", None, 0, False)


@sign("cen_mark", 620, 90)
def _(h):
    h.tx(150, 45, "CARNES", "blk", 50, "#c9ccd0", w=280); h.tx(488, 45, "MARK", "blk", 50, "#c9ccd0", w=220); h.oval(332, 45, 40, 40, WH)
    for q in ([(312, 22), (336, 14), (350, 28), (334, 40), (316, 36)], [(330, 46), (352, 44), (356, 62), (340, 76), (328, 62)], [(300, 44), (312, 48), (314, 62), (304, 58)]):
        h.poly(q, "#26272b")


linea("cen_riling", 190, 60, None, (95, 32, "Riling", "tre", 30, "#b9bdc2", 170))


# ---------------------------------------------------------------- Sargento Cabral a 9 de Julio y Balcarce
linea("cen_angry", 240, 62, "#d3e2dc", (120, 32, "Vi Angry", "ink", 34, "#2d3d3a", 200))
linea("cen_dega", 300, 66, "#dfe6e2", (136, 28, "Deja vu", "free", 40, "#c23a78", 190), (188, 56, "BIJOUTERIE · ACCESORIOS", "gothr", 9, "#5a6a68", 180))
linea("cen_life", 300, 96, "#e9e6dc", (150, 26, "LIFE MUSIC", "agency", 34, "#d8472c", 200), (150, 58, "The Music Store", "free", 20, "#4a4640", 170), (150, 84, "351-557-0441", "arial", 13, "#4a4640", 180))
@sign("cen_sevende", 270, 170, "#eef0f2")
def _(h):
    c = "#23406e"
    h.oval(212, 22, 13, 13, "#b9a57e"); h.poly([(200, 24), (212, 12), (224, 24)], c, None, 0, False); h.rect(0, 40, 270, 84, c); h.tx(135, 62, "SE VENDE", "blk", 31, WH, w=236)
    h.tx(30, 106, "351", "blk", 15, c, w=40); h.tx(158, 106, "2111620", "blk", 29, c, w=196); h.tx(135, 136, "OPORTUNIDAD PARA", "arial", 14, c, w=200); h.tx(135, 156, "DESARROLLISTAS", "arial", 14, c, w=180)


linea("cen_oviedo", 340, 120, "#84745a", (84, 62, "Bar", "timesr", 44, "#efe6cf", 110), (232, 62, "OVIEDO", "times", 44, "#efe6cf", 190))
linea("cen_villa", 330, 44, None, (166, 23, "LA VILLA", "slabx", 30, "#4a4a4c", 250))
linea("cen_paseo", 230, 44, None, (115, 23, "PASEO", "slabx", 30, "#4a4a4c", 200))
linea("cen_disponible", 170, 90, "#f3f1ef", (85, 18, "ESPACIO", "times", 15, "#6a6468", 90), (85, 38, "PUBLICITARIO", "times", 15, "#6a6468", 136), (85, 58, "DISPONIBLE", "times", 15, "#6a6468", 116), (85, 80, "3543 61 4824", "arial", 10, "#c8324a", 110))


@sign("cen_aparicio", 200, 90)
def _(h):
    c = "#23262e"
    h.poly([(8, 66), (34, 22), (62, 22), (56, 32), (42, 32), (22, 66)], c, None, 0, False); h.poly([(46, 42), (60, 42), (72, 66), (58, 66)], c, None, 0, False)
    h.tx(134, 28, "APARICIO &", "goth", 14, c, w=112); h.tx(134, 48, "ASOCIADOS", "goth", 14, c, w=112); h.rect(70, 60, 198, 74, c); h.tx(134, 67, "ESTUDIO JURÍDICO CONTABLE", "arial", 7, WH, w=118)


@sign("cen_magia", 150, 150, "#d3222a")
def _(h): coca(h, 75, 58, 124, WH); h.tx(75, 112, "Magia de Verdad", "arial", 11, WH, w=110)


@sign("cen_envios", 110, 190, "#dadcda")
def _(h):
    c = "#2c312e"
    h.oval(55, 40, 28, 28, None, c, 2.4); h.tx(55, 34, "El Almacén", "poor", 11, c, w=46); h.tx(55, 48, "Natural", "poor", 11, c, w=36)
    for y, s, w in ((86, "TE LO LLEVAMOS", 88), (102, "A DOMICILIO", 74), (120, "SIN CARGO", 84)):
        h.tx(55, y, s, "blk", 11, c, w=w)
    for y in (142, 154, 166):
        h.line([(22, y), (88, y)], "#8a8f8b", 3, False)


@sign("cen_ofertas_v", 110, 190, "#e4e6e4")
def _(h): h.tx(55, 22, "EL ALMACÉN", "imp", 15, "#2c312e", w=84); h.rect(16, 42, 94, 172, WH); h.tx(55, 66, "PROMOS", "blk", 13, "#3a7fc0", w=66); h.tx(55, 88, "DE HOY", "blk", 13, "#3a7fc0", w=60); h.oval(55, 128, 22, 22, "#7fc0dc"); h.tx(55, 128, "10%", "blk", 14, WH, w=34)


@sign("cen_hermanos", 130, 200, "#efc21d")
def _(h):
    h.poly([(20, 22), (112, 14), (118, 96), (74, 116), (16, 100)], "#e9dfc4", None, 0, True); h.oval(66, 60, 34, 26, "#7fae3a"); h.oval(66, 60, 22, 16, "#5c8f2c"); h.tx(64, 140, "Los", "free", 15, "#7a2a1a", w=30); h.tx(66, 164, "Hermanos", "free", 28, "#7a2a1a", w=108)
    for x, y in ((24, 122), (108, 120), (40, 186), (92, 188)):
        h.oval(x, y, 8, 5, "#5c8f2c")


@sign("cen_estante", 130, 200, "#7a5a34")
def _(h):
    cs = ("#e9c86a", "#d9843a", "#c9b078", "#e2d3a4", "#a8602c", "#efe0b0")
    for j in range(5):
        h.rect(4, 6 + j * 39, 126, 40 + j * 39, "#d9c08c"); h.rect(4, 36 + j * 39, 126, 42 + j * 39, "#5c4226")
        for i in range(5):
            h.oval(16 + i * 25, 24 + j * 39, 11, 11, cs[(i * 2 + j) % 6])


@sign("cen_parrillas", 110, 200, "#17181a")
def _(h): h.rect(0, 0, 110, 40, "#d3222a"); h.tx(55, 20, "CARNES", "imp", 20, WH, w=80); h.oval(56, 108, 40, 30, "#8c2a24"); h.oval(56, 108, 28, 19, "#c4524a"); h.oval(66, 102, 8, 6, "#efe0d4"); h.tx(55, 166, "AL VACÍO", "imp", 17, YE, w=76)


# Goycoechea 640 a 645: no hay foto ni dato público de estos cuatro locales; nombres y rubros inventados (pedido del usuario)
@sign("cen_celu", 340, 80, "#5a2f8c")
def _(h): h.rect(20, 12, 52, 68, WH, 5); h.rect(24, 19, 48, 58, "#8fd0e8"); h.tx(196, 32, "CELU SIERRA", "eras", 28, WH, w=240); h.tx(196, 62, "Reparaciones · Accesorios", "tre", 12, "#e8dcf6", w=200)


@sign("cen_espiga", 340, 80, "#3b2a1e")
def _(h):
    for i in range(5):
        h.oval(30 + i * 7, 58 - i * 10, 9, 5, "#e9bd62", rot=-70); h.oval(42 + i * 7, 62 - i * 10, 9, 5, "#e9bd62", rot=-20)
    h.tx(206, 32, "La Espiga", "script", 32, "#f3dfb0", w=210); h.tx(206, 64, "PANADERÍA Y CAFÉ", "goth", 11, "#f3dfb0", w=170)


linea("cen_punto", 340, 80, "#1f6a72", (170, 32, "Punto y Coma;", "tre", 30, WH, 270), (170, 63, "LIBRERÍA · REGALERÍA", "goth", 11, "#d6ecee", 190))
linea("cen_calma", 340, 80, "#e9dcc9", (170, 32, "calma", "gothr", 36, "#7a4a3a", 170), (170, 64, "ROPA · DECO", "goth", 10, "#7a4a3a", 120))


@sign("cen_b", 110, 110)
def _(h): h.oval(55, 55, 54, 54, "#e9e6de"); h.oval(55, 55, 49, 49, "#17181b"); h.tx(55, 55, "B", "bod", 60, "#e9e6de", w=42)


@sign("cen_parrillada", 360, 88, "#f3f1ec")
def _(h): h.oval(42, 44, 32, 32, None, K, 3); h.tx(42, 44, "B", "bod", 34, K); h.tx(216, 44, "HOY PARRILLADA", "slabc", 40, K, w=268)


linea("cen_fanatic", 260, 110, "#17191d", (130, 42, "FANÁTICOS", "agency", 40, WH, 236), (130, 88, "Indumentaria de Fútbol", "agencyr", 12, "#cfd3d8", 170))


@sign("cen_ponte", 470, 140, "#c9202c")
def _(h):
    for x, s in ((26, 1), (444, -1)):
        for i in range(5):
            h.oval(x + s * i * 7, 24 + i * 22, 20, 7, ("#e8a02c", "#3f9a4c", "#f0c8d0")[i % 3], rot=s * (30 + i * 20))
    h.tx(235, 34, "PONTE LO QUE QUIERAS", "pert", 25, WH, w=360); h.tx(235, 72, "Ropa de Mujer para todo momento", "lator", 13, WH, w=310); h.tx(235, 112, "todos los talles", "bau", 24, "#f3d52a", w=230)


@sign("cen_libertador", 600, 120, "#4a4d50")
def _(h):
    h.oval(94, 60, 84, 48, WH); h.oval(94, 60, 78, 42, RD); h.tx(94, 46, "DISTRIBUIDORA", "arial", 12, WH, w=124); h.tx(94, 72, "LIBERTADOR", "blk", 16, WH, w=136)
    h.tx(390, 24, "DISTRIBUIDORA MAYORISTA", "arial", 17, WH, w=350); h.tx(390, 60, "HUEVERÍA", "blk", 26, "#f3a02c", w=200); h.tx(390, 98, "HUEVOS · FIAMBRES · QUESOS · DULCES", "arial", 11, WH, w=360)


linea("cen_huevos", 260, 60, "#f1efec", (90, 30, "HUEVOS", "blk", 24, "#2b2d30", 150), (212, 30, "Productores", "ariali", 11, "#d3622a", 84))
tiza("cen_ofertas", 130, 170, "HUEVOS", "QUESO", "JAMÓN", "SALAME", tit="OFERTAS")


@sign("cen_hiltex", 520, 124)
def _(h): h.tx(260, 42, "HILTEX", "erasd", 58, "#e8d8c0", w=420); h.tx(260, 104, "TELAS", "goth", 24, "#e8d8c0", w=230, tr=0.1)


linea("cen_telas", 520, 30, "#f1efec", (130, 15, "TELAS POR METRO", "blk", 14, "#5a2a5c", 220), (390, 15, "TELAS POR KILO", "blk", 14, "#5a2a5c", 210))
linea("cen_everr", 330, 76, None, (165, 38, "EVERR", "goth", 58, WH, 310))
linea("cen_caler", 420, 92, "#2f6a35", (210, 26, "FRUTAS Y VERDURAS", "blk", 24, RD, 380), (210, 66, "CALERFRUT III", "blk", 26, "#f3e04a", 330))


@sign("cen_sarmiento", 960, 118, "#2a35a8")
def _(h):
    for x in (80, 880):
        flor(h, x, 59, 50)
    h.tx(480, 20, "FARMACIA", "tre", 13, WH, w=130); h.tx(390, 60, "Red", "tre", 40, WH, w=130); h.tx(605, 60, "Sarmiento", "tre", 40, WH, w=280); h.tx(480, 102, "BENEFICIOS 1X", "tre", 13, WH, w=180)


@sign("cen_sarmiento2", 1500, 120, "#33296e", ppm=46)
def _(h):
    for x in (440, 560, 980, 1100):
        flor(h, x, 60, 42)
    for x in (200, 1310):
        h.tx(x, 48, "sarmiento", "tre", 38, WH, w=300); h.tx(x, 98, "FARMACIA BENEFICIOS 1X" if x < 700 else "PAÑALERA BENEFICIOS 1X", "tre", 14, WH, w=290)
    h.oval(770, 60, 100, 58, WH); h.oval(770, 60, 94, 53, "#33296e"); h.tx(770, 62, "sarmiento", "tre", 20, WH, w=140); flor(h, 770, 34, 14)


linea("cen_horno", 330, 60, "#3d302a", (165, 30, "El Horno Santiagueño", "georgiai", 24, "#e8dcc8", 300))


def mu(h, x, y, r):
    p = [(x + r * math.cos(math.radians(60 * i + 30)), y + r * math.sin(math.radians(60 * i + 30))) for i in range(6)]
    h.poly(p, WH, None, 0, False); h.poly([(x + (a - x) * 0.9, y + (b - y) * 0.9) for a, b in p], "#24262a", None, 0, False)
    h.tx(x, y + r * 0.22, "MU", "blk", r * 0.5, WH, w=r * 0.95)
    h.poly([(x - r * 0.42, y - r * 0.42), (x - r * 0.2, y - r * 0.52), (x + r * 0.34, y - r * 0.5), (x + r * 0.42, y - r * 0.2), (x + r * 0.32, y - r * 0.12), (x + r * 0.26, y - r * 0.28), (x - r * 0.12, y - r * 0.28), (x - r * 0.16, y - r * 0.12), (x - r * 0.26, y - r * 0.12), (x - r * 0.26, y - r * 0.34)], WH, None, 0, False)


@sign("cen_mu", 1000, 170, ppm=60)
def _(h): h.tx(190, 86, "CARNES", "gill", 56, "#d8dade", w=310); h.tx(812, 86, "PREMIUM", "gill", 56, "#d8dade", w=330); mu(h, 500, 85, 84)


def cordiez(h, x, y, k, c="#4a4f57"):
    """Triángulo naranja con carrito y letras de Cordiez; k = alto de las letras."""
    o = "#e8622c"
    h.poly([(x - 3.4 * k, y - 0.95 * k), (x - 2.55 * k, y + 0.7 * k), (x - 4.25 * k, y + 0.7 * k)], None, o, 0.24 * k)
    h.line([(x - 3.75 * k, y + 0.05 * k), (x - 3.05 * k, y + 0.05 * k)], o, 0.2 * k, False); h.tx(x + 0.6 * k, y, "CORDIEZ", "blk", k, c, w=5.7 * k)


@sign("cen_cordiez", 900, 170, ppm=60)
def _(h): cordiez(h, 440, 90, 92)


@sign("cen_cordiez_est", 430, 340, "#cfcfca")
def _(h):
    h.tx(215, 36, "ESTACIONAMIENTO", "arial", 28, "#4c5055", w=390); h.tx(215, 78, "EXCLUSIVO PARA CLIENTES", "arial", 18, "#4c5055", w=390); h.rect(0, 104, 430, 190, "#e8622c"); cordiez(h, 226, 148, 46, WH)
    h.rect(40, 208, 390, 336, "#3a55a8"); h.tx(215, 236, "ESTIMADO CLIENTE", "arial", 14, WH, w=240)
    for i in range(4):
        h.line([(80, 262 + i * 18), (350 - i * 24, 262 + i * 18)], "#c9d2ee", 4, False)


linea("cen_cordial", 330, 82, "#c9b892", (150, 40, "CORDIAL", "slab", 34, "#6d4a2c", 230), (290, 40, "♣", "seg", 34, "#4f7a3c", 40))


# ---------------------------------------------------------------- Balcarce a Paraná
@sign("cen_garabatos", 340, 130, "#2f8f62")
def _(h):
    x = 26
    for i, c in enumerate("GaRaBaTos"):
        h.tx(x, 44 + (4 if i % 2 else -3), c, "comic", 38 if c.isupper() else 30, WH, rot=(6 if i % 2 else -6)); x += 36
    h.tx(170, 100, "LIBRERÍA", "comic", 24, WH, w=190, tr=0.08)


@sign("cen_hl", 190, 150, "#d3222a")
def _(h): h.rect(6, 6, 92, 144, WH); h.tx(49, 75, "H", "blk", 84, RD, w=70); h.tx(142, 75, "L", "blk", 84, WH, w=60)


@sign("cen_delicious", 330, 160, "#8c1f27")
def _(h):
    h.oval(165, 62, 55, 55, None, WH, 2.4); h.oval(165, 44, 12, 14, WH); h.poly([(150, 62), (180, 62), (174, 78), (156, 78)], WH, None, 0, False); h.line([(180, 22), (180, 58)], WH, 5, False); h.tx(165, 90, "DELICIOUS", "bodc", 13, WH, w=86)
    h.rect(0, 130, 330, 160, "#1b1c1f"); h.tx(165, 145, "VINOS & FIAMBRES", "goth", 14, WH, w=260)


@sign("cen_chic", 260, 96, "#d94a86")
def _(h):
    for i in range(9):
        h.oval(20 + i * 30, 14 + (i * 37) % 66, 12, 9, "#e885ac")
    h.tx(130, 40, "CHIC", "bod", 44, WH, w=150); h.tx(130, 80, "Ropa femenina", "lato", 12, WH, w=130)


linea("cen_todolindo", 150, 46, "#1b1c1f", (75, 23, "#TODOLINDO", "narrow", 22, WH, 134))


@sign("cen_supervielle", 620, 90, "#eef0f1")
def _(h): h.tx(265, 46, "SUPERVIELLE", "gill", 40, "#3a3c42", w=390); h.poly([(486, 14), (560, 45), (486, 76), (506, 45)], "#e02a3a", None, 0, False)


@sign("cen_credito", 260, 90, "#1f2a52")
def _(h): h.tx(160, 30, "crédito", "goth", 22, WH, w=120); h.tx(160, 62, "argentino", "goth", 22, WH, w=150); h.oval(46, 46, 26, 26, None, "#6fb4e0", 6)


linea("cen_comidas", 420, 190, "#ecebe6", (210, 38, "COMIDAS", "slabx", 36, "#e8cda0", 330), (210, 108, "1+", "blk", 42, "#d8584a", 80), (310, 168, "Av. Goycoechea 314", "arialr", 11, "#6d7178", 170))
linea("cen_outlet", 640, 74, "#e8681e", (105, 20, "LA VILLA", "blk", 13, K, 90), (105, 50, "OUTLET", "blk", 28, K, 180), (320, 24, "ROPA INFORMAL", "goth", 14, K, 180), (320, 52, "GOYCOECHEA 320", "goth", 12, K, 160), (535, 20, "LA VILLA", "blk", 13, K, 90), (535, 50, "OUTLET", "blk", 28, K, 180))
linea("cen_outlet_v", 60, 60, "#e8681e", (30, 30, "OUTLET", "blk", 13, K, 52))


@sign("cen_gabos", 290, 140, "#e4e2ae")
def _(h):
    h.tx(165, 38, "GABO´S", "slabx", 42, "#c9303a", w=220); h.tx(180, 86, "Tallas Especiales Hombre", "ariali", 14, "#4c6a3c", w=180); h.tx(180, 116, "INDUMENTARIA", "arialr", 9, "#4c6a3c", w=110)
    h.oval(34, 74, 13, 16, "#d9a884"); h.rect(18, 90, 52, 128, "#3f7a4c", 6)


linea("cen_florencia", 420, 96, "#4a342a", (230, 40, "FLORENCIA", "times", 42, "#e8dcc8", 330), (310, 82, "PIZZERÍA", "times", 16, "#e8dcc8", 130))


@sign("cen_panpan", 400, 150, "#e9ead8")
def _(h):
    cs = ("#7fb8a4", "#d9d58a", "#5f9ac0", "#e9ead8", "#a8c878", "#e0a848")
    for i in range(9):
        for j in range(4):
            h.rect(i * 44.4 + 1, j * 30 + 1, i * 44.4 + 43, j * 30 + 29, cs[(i * 5 + j * 7 + i * j) % 6])
    for x, y, s in ((112, 16, "AL"), (200, 46, "PAN"), (155, 78, "PAN")):
        h.tx(x, y + 6, s, "goth", 27, "#1f2a24", w=86 if len(s) > 2 else 52)
    h.rect(0, 122, 400, 150, "#26382e"); h.tx(200, 136, "PANADERÍA · CONFITERÍA · CAFÉ AL PASO", "goth", 11, WH, w=370)


@sign("cen_loteria", 130, 150, "#eceef2")
def _(h):
    h.rect(8, 6, 122, 100, "#2a3f8c"); h.poly([(30, 22), (66, 22), (50, 52), (84, 86), (40, 86), (30, 60)], "#e0483a", None, 0, False); h.poly([(66, 22), (102, 40), (84, 86), (50, 52)], WH, None, 0, False); h.tx(65, 114, "Lotería", "tre", 15, "#2a3f8c", w=96); h.tx(65, 136, "de Córdoba", "tre", 9, "#2a3f8c", w=86)


@sign("cen_maxi", 330, 110, "#c2478c")
def _(h):
    for i in range(10):
        h.oval(20 + i * 33, 70 + (i * 29) % 32, 17, 12, ("#e8a8cc", "#8a2f6a", "#f0d0e0")[i % 3])
    h.tx(165, 28, "MAXIKIOSCO", "blk", 25, WH, w=290)


@sign("cen_pollo", 420, 140, "#e0dc9c")
def _(h): h.tx(200, 50, "PIN POLLO", "cooper", 48, "#8a72a8", w=340); h.tx(210, 94, "Distribuidora por mayor y menor", "ariali", 14, "#6d6a4c", w=300); h.rect(0, 112, 420, 140, "#c9c078"); h.tx(210, 126, "POLLOS · HUEVOS · PASTAS · FIAMBRES · DULCES", "arial", 11, "#4c4a34", w=400)


@sign("cen_verduleria", 500, 160, "#3c4a34")
def _(h):
    for i in range(26):
        h.oval((i * 71) % 500, (i * 43) % 130, 30, 9, ("#55683f", "#6f8552", "#2b3826")[i % 3], rot=i * 37)
    h.tx(250, 46, "VERDULERÍA", "seg", 46, "#eef0e4", w=440, rot=3, ln="#1f2a1c", lw=5); h.rect(0, 130, 500, 160, "#cfe0e4"); h.tx(250, 145, "FRUTAS · VERDURAS · VENTAS POR MAYOR Y MENOR", "blk", 11, "#2f6f8a", w=470)


tiza("cen_piz_verdu", 110, 190, "ACELGA", "PAPA", "CEBOLLA", "BERENJENA", "CHOCLO")
tiza("cen_piz_pollo", 90, 150, "ALITAS", "ARROLLADO", "MILANESA", tit="PIN POLLO")
tiza("cen_piz", 70, 110, "MENÚ", "DEL DÍA", tit="HOY")


@sign("cen_veleta", 270, 230)
def _(h):
    c = "#dcdcd6"
    h.tx(72, 62, "La", "calist", 52, c, w=96); h.rect(150, 0, 222, 92, c); g = "#1f2125"
    h.poly([(166, 70), (172, 36), (184, 20), (192, 26), (200, 18), (200, 34), (212, 40), (198, 46), (200, 66), (186, 80)], g, None, 0, False)
    h.tx(135, 138, "Veleta", "calist", 60, c, w=250); h.tx(135, 206, "1992", "calist", 22, c, w=66); h.line([(40, 206), (60, 200), (80, 208), (92, 204)], c, 3); h.line([(178, 206), (192, 200), (212, 208), (230, 204)], c, 3)


@sign("cen_comite", 260, 210)
def _(h):
    c = "#dcdcd6"
    for i in range(16):
        a = math.tau * i / 16; h.oval(130 + 31 * math.cos(a), 40 + 31 * math.sin(a), 7, 7, c)
    h.oval(130, 40, 30, 30, c); h.oval(130, 40, 22, 22, "#1f2125"); h.line([(120, 30), (140, 50)], c, 5, False); h.line([(140, 30), (120, 50)], c, 5, False)
    h.tx(130, 116, "Comité", "prist", 58, c, w=230); h.tx(130, 182, "Bar", "prist", 48, c, w=100)


linea("cen_motos", 60, 90, "#eef0f2", (30, 26, "E", "blk", 26, "#1f4fae", 22), (30, 58, "EXCLUSIVO", "arial", 7, K, 52), (30, 74, "MOTOS", "arial", 9, K, 44))

# ---------------------------------------------------------------- Paraná a 25 de Mayo
linea("cen_lupita", 420, 92, "#a02a6a", (210, 38, "Lupita Bijou", "brush", 42, WH, 350), (210, 80, "Bolsos · Carteras · Accesorios", "ariali", 10, WH, 230))


@sign("cen_artes", 520, 150, "#1f2738")
def _(h):
    h.tx(260, 20, "ESCUELA DE ARTES MARCIALES", "arial", 15, YE, w=360); h.tx(260, 56, "KARATE DO·JIUJITSU·MMA", "times", 26, WH, w=330); h.tx(260, 92, "KICK BOXING·BOXEO", "times", 26, WH, w=290); h.tx(260, 122, "DEFENSA PERSONAL", "arial", 11, YE, w=170); h.tx(260, 140, "NIÑOS Y ADULTOS", "arial", 10, WH, w=150)
    h.oval(460, 60, 38, 38, "#c9d0dc"); h.oval(460, 60, 32, 32, "#26407c"); h.oval(56, 42, 24, 28, RD); h.oval(56, 42, 14, 18, WH)
    for x in (66, 446):
        h.oval(x, 96, 7, 8, WH); h.line([(x, 104), (x + 4, 124)], WH, 10, False); h.line([(x + 4, 124), (x + 30, 112)], WH, 7, False); h.line([(x + 4, 124), (x - 4, 146)], WH, 7, False)


linea("cen_regina", 300, 74, None, (150, 38, "La Regina", "script", 44, "#17181b", 280))
linea("cen_pastas", 540, 40, "#2b2c30", (270, 20, "PASTAS & TARTAS ARTESANALES", "copl", 19, WH, 500))
linea("cen_milano", 330, 84, None, (165, 44, "milano", "goth", 52, "#e4e2dc", 300))


@sign("cen_celular", 420, 110, "#26282c")
def _(h):
    h.tx(210, 26, "CLÍNICA DEL", "arial", 15, WH, w=150); h.tx(230, 66, "CELULAR", "blk", 34, WH, w=240); h.rect(24, 16, 72, 96, WH, 7); h.rect(30, 26, 66, 84, "#26282c"); h.line([(38, 66), (56, 46)], WH, 6, False)
    for i in range(4):
        h.line([(352 + i * 14, 20), (352 + i * 14, 60 + i * 8)], "#8d9197", 5, False)


linea("cen_precios", 330, 130, "#e0562c", (165, 40, "LOS MEJORES", "blk", 26, WH, 290), (165, 88, "PRECIOS!", "blk", 30, WH, 230))
linea("cen_jugue", 330, 130, "#d8432c", (165, 36, "Juguetería", "brush", 28, WH, 220), (165, 70, "Regalería", "brush", 28, WH, 200), (165, 104, "Accesorios", "brush", 26, WH, 200))


@sign("cen_kimetsu", 620, 150, "#1f1c1f")
def _(h):
    h.oval(310, 75, 66, 66, "#7a1f2c"); h.oval(310, 75, 58, 58, "#a8303c"); h.tx(310, 52, "KIMETSU", "blk", 32, WH, w=250, ln="#1f1c1f", lw=5); h.tx(310, 100, "TIENDA", "blk", 26, WH, w=180, ln="#1f1c1f", lw=5)
    for x, s in ((80, 1), (540, -1)):
        for i in range(5):
            h.oval(x + s * i * 14, 40 + i * 18, 26, 8, ("#e8d8dc", "#c24a5a")[i % 2], rot=s * 35)


@sign("cen_animales", 700, 130, "#e6e3d8")
def _(h):
    c = "#26272a"

    def bicho(x, k, largo=1.0, cuerno=False):
        h.poly([(x - 60 * k * largo, 40), (x + 40 * k * largo, 36), (x + 58 * k * largo, 24), (x + 84 * k * largo, 40), (x + 74 * k * largo, 54), (x + 54 * k * largo, 58), (x + 46 * k, 80), (x - 58 * k * largo, 80), (x - 68 * k * largo, 54)], c)
        for a in (-52, -38, 26, 40):
            h.rect(x + a * k * largo - 4 * k, 72, x + a * k * largo + 5 * k, 112, c)
        if cuerno:
            h.line([(x + 56 * k * largo, 28), (x + 62 * k * largo, 12)], c, 4)
    bicho(120, 0.75, 1.1); bicho(570, 1.0, 1.0, True)
    h.oval(270, 62, 22, 17, c); h.oval(290, 40, 8, 9, c); h.poly([(250, 60), (232, 36), (258, 46)], c, None, 0, False); h.line([(266, 76), (264, 104)], c, 4, False); h.line([(276, 76), (278, 104)], c, 4, False)
    h.line([(380, 30), (430, 96)], c, 8, False); h.line([(430, 30), (380, 96)], c, 8, False)


linea("cen_1001", 400, 96, "#2a5fae", (200, 38, "LAS 1001 OFERTAS", "show", 28, "#f3c93a", 370), (200, 78, "Regalos · Cotillón · Bazar", "comic", 12, WH, 230))


@sign("cen_mascotas", 400, 200, "#4a2a80")
def _(h):
    for x, y, r in ((30, 20, 34), (380, 180, 44), (330, 10, 26)):
        h.oval(x, y, r, r, "#e8902c")
    h.oval(82, 52, 32, 30, "#8a8480"); h.poly([(54, 34), (58, 8), (76, 24)], "#8a8480", None, 0, False); h.poly([(110, 34), (106, 8), (88, 24)], "#8a8480", None, 0, False); h.oval(72, 48, 5, 6, "#d6dc52"); h.oval(94, 48, 5, 6, "#d6dc52")
    h.tx(290, 58, "forrajería", "bau", 20, "#e8902c", w=150); h.tx(206, 104, "ESPACIO MASCOTAS", "comic", 27, WH, w=340)
    for y, s in ((140, "balanceados, accesorios,"), (160, "artículos de limpieza y"), (180, "aromatizantes")):
        h.tx(200, y, s, "comic", 11, "#d9c8ee", w=len(s) * 9.6)


linea("cen_revistas", 200, 46, "#2f7a4c", (100, 23, "DIARIOS Y REVISTAS", "blk", 14, WH, 180))

# ---------------------------------------------------------------- 25 de Mayo a Rivadavia y Laprida
linea("cen_panaderia", 330, 74, "#33343a", (165, 38, "PANADERÍA", "gilli", 40, WH, 300))
linea("cen_muffins", 330, 64, "#b7ab9c", (90, 32, "Muffin's", "brush", 36, WH, 150))
linea("cen_muffins2", 100, 50, None, (50, 25, "Muffin's", "brush", 24, WH, 92))


@sign("cen_doce", 700, 100)
def _(h): h.tx(170, 52, "La Doce", "slabx", 54, "#3a3c42", w=300); h.oval(318, 53, 0.1, 0.1, RD); h.tx(530, 54, "CARNICERÍAS", "slabc", 50, "#3a3c42", w=310)


@sign("cen_toro", 130, 110)
def _(h):
    c = "#2b2c30"
    h.line([(8, 10), (14, 34), (40, 42)], c, 11); h.line([(122, 10), (116, 34), (90, 42)], c, 11); h.poly([(40, 34), (90, 34), (100, 52), (82, 62), (76, 96), (65, 104), (54, 96), (48, 62), (30, 52)], c, None, 0, False)


@sign("cen_outletclub", 420, 120, "#26272b")
def _(h): h.tx(210, 56, "OUTLET", "goth", 46, WH, w=230); h.tx(370, 66, "CLUB", "goth", 20, WH, w=66); h.poly([(16, 74), (24, 52), (46, 56), (66, 70), (86, 74), (86, 84), (16, 84)], "#d08a3c", None, 0, False)


@sign("cen_vimar", 340, 120, "#c4242c")
def _(h): h.tx(118, 38, "MAXIKIOSCO", "arial", 22, WH, w=200); h.tx(118, 80, "“VIMAR”", "arial", 28, WH, w=150); coca(h, 274, 58, 116); h.poly([(0, 112), (170, 100), (340, 114), (340, 120), (0, 120)], WH, None, 0, False)


@sign("cen_goyco", 420, 110, "#c4242c")
def _(h): h.tx(130, 34, "MAXIKIOSCO", "arial", 20, WH, w=200); h.tx(130, 74, "“GOYCO”", "arial", 28, WH, w=180); coca(h, 326, 56, 160)


@sign("cen_dieguito2", 640, 170, "#4aa9b8")
def _(h):
    for i in range(6):
        h.poly([(i * 34, 170), (i * 34 + 18, 170), (i * 34 + 80, 0), (i * 34 + 62, 0)], "#5cbccb", None, 0, False)
    h.tx(390, 72, "DIEGUITO", "blk", 58, WH, w=440, ln="#2a6f8c", lw=6); h.tx(390, 136, "tiendas", "blk", 24, WH, w=180)


@sign("cen_comidas2", 330, 80, "#e8c65a")
def _(h):
    for i in range(7):
        x = 28 + i * 46; h.oval(x, 40, 19, 19, WH); h.oval(x, 40, 14, 14, ("#c8502c", "#e0a02c", "#6f9a3c")[i % 3]); h.oval(x - 3, 36, 4, 4, "#f6e6b0")


linea("cen_loteria2", 460, 76, "#e6d9a0", (240, 38, "Lotería de Córdoba", "georgiar", 34, "#4a4334", 390))
linea("cen_indu", 270, 60, "#c4242c", (135, 30, "INDUMENTARIA", "arial", 24, WH, 246))
linea("cen_laura", 480, 120, "#1f7a68", (240, 54, "Laura Posada", "free", 60, WH, 340), (240, 100, "Ropa Femenina", "gothr", 10, WH, 110))


@sign("cen_roberts", 460, 190, "#26262b")
def _(h): h.tx(230, 50, "ROBERTS", "show", 42, "#d8d4e4", w=330); h.tx(230, 116, "Librería - Imprenta", "goth", 24, WH, w=400); h.tx(230, 164, "Goycoechea 102", "gothr", 14, "#b9b4c8", w=190)


# ---------------------------------------------------------------- hasta Ricardo Balbín
@sign("cen_odonto", 190, 200, "#d9467c")
def _(h):
    h.tx(95, 30, "ODONTOLOGÍA", "goth", 15, WH, w=160); h.tx(95, 176, "MG DENTAL", "goth", 12, WH, w=110)
    h.poly([(62, 78), (76, 66), (95, 74), (114, 66), (128, 78), (124, 104), (114, 142), (104, 116), (95, 110), (86, 116), (76, 142), (66, 104)], "#f8d8e4")


@sign("cen_valla", 700, 210, "#e8e4e0")
def _(h):
    for a in (6, 354):
        h.rect(a, 6, a + 340, 204, "#4a8fd0"); h.poly([(a, 6), (a + 190, 6), (a + 120, 204), (a, 204)], "#e8542c", None, 0, False); h.tx(a + 80, 108, "15%" if a < 99 else "12%", "blk", 46, WH, w=120); h.tx(a + 252, 108, "25%", "blk", 46, WH, w=130); h.tx(a + 170, 40, "Promociones", "tre", 20, WH, w=190)


@sign("cen_polo", 400, 70)
def _(h): h.tx(200, 36, "FARMACIA POLO", "goth", 30, "#2b2d30", w=280); cruz(h, 28, 36, 20, "#1f8a4c"); cruz(h, 372, 36, 20, "#1f8a4c")


linea("cen_polo_v", 110, 170, "#1f8a4c", (55, 34, "+", "blk", 30, WH, 30), (55, 80, "FARMACIA", "arial", 14, WH, 92), (55, 106, "POLO", "blk", 18, WH, 66), (55, 146, "TURNOS", "arial", 9, WH, 54))
linea("cen_super", 160, 60, "#c4242c", (80, 30, "SÚPER OFERTAS", "blk", 14, WH, 144))
linea("cen_uniformes", 440, 62, "#5a4640", (220, 31, "UNIFORMES PIRÁMIDE", "slabx", 26, "#e8dcd0", 416))


@sign("cen_vialibre", 660, 180, "#f0a81e")
def _(h):
    h.poly([(40, 18), (298, 18), (322, 98), (64, 98)], WH, None, 0, False); h.poly([(48, 23), (293, 23), (314, 93), (69, 93)], "#d3222a", None, 0, False); h.tx(182, 60, "VíA", "bau", 52, WH, w=190, sl=-8)
    h.tx(474, 66, "LibRE", "bau", 72, WH, w=300, ln=WH, lw=14); h.tx(474, 66, "LibRE", "bau", 72, "#2a4fae", w=294); h.tx(410, 130, "CALZADOS", "blk", 22, "#2a4fae", w=220); h.line([(20, 154), (640, 154)], WH, 4, False)


@sign("cen_fresh", 280, 70)
def _(h): h.tx(62, 36, "es", "gothr", 40, WH, w=74); h.tx(180, 36, "fresh", "goth", 44, WH, w=150)


@sign("cen_majo", 280, 290)
def _(h):
    h.oval(140, 190, 136, 98, "#26272b"); h.oval(150, 52, 52, 52, "#26272b"); h.oval(150, 52, 47, 47, None, "#8d9197", 1.6)
    for y, s in ((32, "salón"), (52, "de"), (72, "eventos")):
        h.tx(150, y, s, "goth", 13, WH)
    h.tx(140, 180, "CASONA MAJÓ", "gothr", 24, WH, w=220); h.tx(140, 222, "SALÓN DE EVENTOS", "gothr", 9, "#b9bdc2", w=130)
    h.line([(60, 158), (110, 120), (170, 126), (222, 150)], "#8d9197", 3)


@sign("cen_grafica", 420, 170, "#1b1c1f")
def _(h):
    h.tx(262, 42, "ROBERTS", "show", 34, "#e24a9a", w=220); h.tx(262, 78, "Impresiones Offset y Digital", "arial", 12, WH, w=210); h.tx(250, 110, "¡Tu Tiempo Vale!", "forte", 15, YE, w=150); h.oval(178, 146, 10, 10, "#31b254"); h.tx(286, 146, "351-3525107", "blk", 18, WH, w=180)
    h.rect(22, 40, 104, 92, "#d8dce0", 8); h.rect(34, 28, 92, 44, "#f4f3ee"); h.rect(34, 84, 92, 112, "#36a3dc"); h.rect(338, 70, 404, 116, "#d8dce0", 6)


@sign("cen_prevencion", 420, 250, "#dfe6ec")
def _(h):
    h.rect(0, 0, 420, 62, WH); h.tx(150, 34, "Prevención", "tre", 30, "#2a4f9c", w=230); h.tx(330, 34, "SALUD", "trer", 26, "#6fa4d4", w=110)
    h.oval(140, 170, 56, 46, "#b9bec4"); h.oval(220, 190, 70, 50, "#cfd3d8"); h.rect(300, 92, 404, 224, "#4f8fc8")
    for i in range(6):
        h.line([(314, 112 + i * 18), (388, 112 + i * 18)], WH, 4, False)


linea("cen_lena", 420, 70, "#dcdad2", (210, 46, "CARBÓN · LEÑA", "arial", 17, "#8d8c88", 220))


@sign("cen_sol", 150, 150)
def _(h):
    for i in range(14):
        a = math.tau * i / 14; h.oval(75 + 52 * math.cos(a), 75 + 52 * math.sin(a), 20, 7, WH, rot=math.degrees(a))
    h.oval(75, 75, 36, 36, WH)


linea("cen_inscr", 280, 84, "#7fc4b4", (140, 28, "INSCRIPCIONES", "comic", 20, "#d9467c", 230), (140, 60, "ABIERTAS", "comic", 22, "#d9467c", 160))


@sign("cen_noentre", 70, 70)
def _(h): h.oval(35, 35, 34, 34, "#c8322c"); h.rect(9, 27, 61, 43, WH); h.tx(35, 35, "NO ENTRE", "arial", 8, "#c8322c", w=46)


linea("cen_taxi", 90, 90, "#2a6fae", (45, 34, "TAXI", "blk", 20, WH, 70), (45, 66, "PARADA", "arial", 9, WH, 54))
