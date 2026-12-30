"""Pluma, letras y marcas compartidas de los carteles de comercios (decisión 67). Medidas en centímetros reales, y hacia abajo."""
from __future__ import annotations

import math

from PIL import Image, ImageDraw, ImageFont

from carteles import FONTS, Hoja, S, curve

F = {"arial": "arialbd.ttf", "arialr": "arial.ttf", "ariali": "arialbi.ttf", "blk": "ariblk.ttf", "narrow": "ARIALNB.TTF", "goth": "GOTHICB.TTF", "gothr": "GOTHIC.TTF", "gothi": "GOTHICBI.TTF", "round": "ARLRDBD.TTF",
     "imp": "impact.ttf", "slab": "ROCKB.TTF", "slabx": "ROCKEB.TTF", "slabc": "ROCCB___.TTF", "slabr": "ROCK.TTF", "bern": "BERNHC.TTF", "times": "timesbd.ttf", "timesr": "times.ttf", "timesi": "timesi.ttf", "tw": "TCB_____.TTF", "twc": "TCCEB.TTF", "twcb": "TCCB____.TTF",
     "twr": "TCM_____.TTF", "gill": "GILB____.TTF", "gillr": "GIL_____.TTF", "gillu": "GILSANUB.TTF", "gilli": "GILBI___.TTF", "gillc": "GILC____.TTF", "tre": "trebucbd.ttf", "trer": "trebuc.ttf", "trei": "trebucbi.ttf", "lato": "LatoWeb-Bold.ttf", "lator": "LatoWeb-Regular.ttf",
     "latoi": "LatoWeb-BoldItalic.ttf", "latol": "LatoWeb-Light.ttf", "script": "SCRIPTBL.TTF", "brush": "BRUSHSCI.TTF", "mistral": "MISTRAL.TTF", "forte": "FORTE.TTF", "free": "FREESCPT.TTF", "edw": "ITCEDSCR.TTF", "ink": "Inkfree.ttf", "seg": "segoeprb.ttf", "segr": "segoepr.ttf",
     "berl": "BRLNSDB.TTF", "berlb": "BRLNSB.TTF", "berlr": "BRLNSR.TTF", "bau": "BAUHS93.TTF", "show": "SHOWG.TTF", "ravie": "RAVIE.TTF", "agency": "AGENCYB.TTF", "agencyr": "AGENCYR.TTF", "bahn": "bahnschrift.ttf", "eras": "ERASBD.TTF", "erasd": "ERASDEMI.TTF", "erasm": "ERASMD.TTF",
     "frank": "FRADM.TTF", "frankc": "FRADMCN.TTF", "frankh": "FRAHV.TTF", "cop": "COPRGTB.TTF", "copl": "COPRGTL.TTF", "fel": "FELIXTI.TTF", "pert": "PERTIBD.TTF", "pertl": "PERTILI.TTF", "maian": "MAIAN.TTF", "bod": "BOD_B.TTF", "bodc": "BOD_CB.TTF", "play": "PLAYBILL.TTF", "old": "OLDENGL.TTF",
     "georgia": "georgiab.ttf", "georgiai": "georgiai.ttf", "geobi": "georgiaz.ttf", "georgiar": "georgia.ttf", "comic": "comicbd.ttf", "vlad": "VLADIMIR.TTF", "gara": "GARA.TTF", "garai": "GARAIT.TTF", "prist": "PRISTINA.TTF", "segb": "segoeuib.ttf", "segs": "seguisb.ttf", "segl": "segoeuil.ttf", "segblk": "seguibl.ttf", "blki": "seguibli.ttf",
     "cal": "calibrib.ttf", "cali": "calibriz.ttf", "candara": "Candarab.ttf", "candi": "Candarai.ttf", "corbel": "corbelb.ttf", "corbeli": "corbeli.ttf", "verd": "verdanab.ttf", "hat": "HATTEN.TTF", "harl": "HARLOWSI.TTF", "ener": "ENGR.TTF", "onyx": "ONYX.TTF", "calist": "CALISTB.TTF", "poor": "POORICH.TTF", "cooper": "COOPBL.TTF", "stencil": "STENCIL.TTF"}
SIGNS: dict = {}
WH, K, RED = "#f4f3ee", "#1b1c1f", "#d3222a"


class Cartel(Hoja):
    """Hoja en centímetros. cap = alto de mayúscula; y = centro de la mayúscula."""

    def tx(self, x, y, s, f, cap, col, w=None, rot=0.0, sl=0.0, ln=None, lw=0.0, al="c", tr=0.0):
        k = self.k[1]
        ft = ImageFont.truetype(FONTS + F[f], 220)
        hb = ft.getbbox("H")
        sc = cap * k / (hb[3] - hb[1])
        st = round(lw * k / sc)
        pad = 90 + st
        if tr:
            adv = [ft.getlength(c) + tr * 220 for c in s]
            L = int(sum(adv))
        else:
            L = int(ft.getlength(s))
        im = Image.new("RGBA", (L + 2 * pad + 60, 560 + 2 * st), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        oy = 110 + st
        for fill, sw in ((ln, st), (col, 0)) if ln else ((col, 0),):
            cx = pad
            for c, a in zip(s, adv) if tr else ((s, 0),):
                d.text((cx, oy), c, font=ft, fill=fill, stroke_width=sw, stroke_fill=fill)
                cx += a
        bb = im.getchannel("A").getbbox()
        x0, x1, mid = bb[0], bb[2], oy + (hb[1] + hb[3]) / 2
        ex = 1.0 if w is None else (w * self.k[0]) / ((x1 - x0) * sc)
        im = im.crop((x0, 0, x1, im.height))
        if sl:
            m = math.tan(math.radians(sl))
            g = int(abs(m) * im.height)
            im = im.transform((im.width + 2 * g, im.height), Image.AFFINE, (1, m, -g - m * mid + 0, 0, 1, 0), Image.BICUBIC)
        W, H = max(1, round(im.width * sc * ex)), max(1, round(im.height * sc))
        im = im.resize((W, H), Image.LANCZOS)
        cy = mid * sc
        rw = (x1 - x0) * sc * ex
        dx = {"c": 0, "l": rw / 2, "r": -rw / 2}[al]
        px, py = x * self.k[0] + dx, y * k
        if rot:
            big = Image.new("RGBA", (W, int(2 * max(cy, H - cy)) + 2), (0, 0, 0, 0))
            big.paste(im, (0, round(big.height / 2 - cy)))
            im = big.rotate(rot, Image.BICUBIC, expand=True)
            pos = (round(px - im.width / 2), round(py - im.height / 2))
        else:
            pos = (round(px - W / 2), round(py - cy))
        if pos[0] + im.width <= 0 or pos[1] + im.height <= 0 or pos[0] >= self.im.width or pos[1] >= self.im.height:
            return rw / self.k[0]                    # todo afuera de la hoja
        self.im.alpha_composite(im, (max(0, pos[0]), max(0, pos[1])), (max(0, -pos[0]), max(0, -pos[1])))
        self.d = ImageDraw.Draw(self.im)
        return rw / self.k[0]

    def arc(self, cx, cy, r, s, f, cap, col, mid=-90.0, inside=False, tr=0.06, sx=1.0):
        """Texto en arco; mid = ángulo del centro (−90 arriba); inside = se lee desde abajo."""
        ft = ImageFont.truetype(FONTS + F[f], 220)
        hb = ft.getbbox("H")
        u = cap / (hb[3] - hb[1])
        adv = [(ft.getlength(c) + tr * 220) * u * sx for c in s]
        t = -sum(adv) / 2
        for c, a in zip(s, adv):
            q = (t + a / 2) / r
            an = math.radians(mid) + (-q if inside else q)
            t += a
            if c == " ":
                continue
            bb = ft.getmask(c).getbbox()
            self.tx(cx + r * math.cos(an), cy + r * math.sin(an), c, f, cap, col, w=(bb[2] - bb[0]) * u * sx, rot=-math.degrees(an) + (90 if inside else -90))

    def rect(self, x0, y0, x1, y1, col, r=0.0, line=None, lw=0.0):
        a, b = self.t([(x0, y0), (x1, y1)])
        self.d.rounded_rectangle((*a, *b), r * self.k[0], col, line, max(1, round(lw * self.k[0])) if line else 0)

    def pl(self, pts, col, n=14):
        """Trazo de pluma: puntos (x, y, grosor) unidos con curva suave."""
        xy, ww = curve([p[:2] for p in pts], False, n), curve([(p[2], 0) for p in pts], False, n)
        kx, ky = self.k
        prev = None
        for (x, y), (w, _) in zip(xy, ww):
            q = (x * kx, y * ky, max(0.3, w) * (kx + ky) / 4)
            if prev:
                m = max(1, int(math.hypot(q[0] - prev[0], q[1] - prev[1]) / max(0.8, q[2] * 0.25)))
                for i in range(m + 1):
                    a, b, r = (prev[j] + (q[j] - prev[j]) * i / m for j in range(3))
                    self.d.ellipse((a - r, b - r, a + r, b + r), fill=col)
            prev = q

    def map(self, ox, oy, k, cx=0.0, cy=0.0, rot=0.0):
        """Devuelve la función que lleva coordenadas de un logo (centro cx, cy) a la hoja."""
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))

        def m(pts):
            return [(ox + ((p[0] - cx) * c - (p[1] - cy) * s) * k, oy + ((p[0] - cx) * s + (p[1] - cy) * c) * k, *(v * k for v in p[2:])) for p in pts]
        return m

    def grain(self, col, n, seed, x0, y0, x1, y1, r):
        import random
        g = random.Random(seed)
        for _ in range(n):
            q = r * (0.3 + g.random())
            self.oval(g.uniform(x0, x1), g.uniform(y0, y1), q, q, col)


def sign(name, w, h, bg=None, ppm=None):
    """Registra un cartel de w × h centímetros. ppm = píxeles por metro."""
    def deco(fn):
        def make():
            p = ppm or (min(68.0, 66000.0 / w) if w > 260 else min(130.0, 21000.0 / max(w, h)))
            c = Cartel(max(8, round(w * p / 100)), max(8, round(h * p / 100)), w, h, bg or (0, 0, 0, 0))
            fn(c)
            return c.out()
        SIGNS[name] = make
        return fn
    return deco


# ---------------------------------------------------------------- marcas que se repiten

COCA = [[(112, 92, 7), (133, 72, 12), (130, 48, 12), (100, 46, 16), (66, 78, 22), (38, 130, 28), (30, 175, 26), (48, 202, 18), (85, 206, 12), (130, 192, 14), (175, 190, 20), (215, 202, 20), (264, 212, 3)],
        [(118, 94, 6), (95, 108, 14), (80, 140, 17), (84, 168, 12), (102, 160, 8), (120, 128, 14), (124, 102, 9), (114, 94, 6)],
        [(176, 112, 11), (174, 95, 8), (152, 104, 14), (138, 136, 17), (143, 164, 12), (162, 160, 6), (182, 138, 3)],
        [(230, 92, 7), (208, 100, 13), (192, 134, 17), (196, 162, 12), (212, 152, 7), (232, 112, 9)], [(242, 88, 14), (226, 130, 16), (219, 158, 13), (232, 164, 7), (256, 138, 3)], [(264, 98, 11), (302, 88, 11)],
        [(410, 43, 9), (372, 62, 18), (330, 108, 26), (302, 158, 28), (300, 194, 22), (322, 212, 14), (356, 198, 12), (374, 166, 9), (364, 144, 7), (346, 152, 7), (342, 178, 7)],
        [(404, 88, 4), (382, 106, 7), (367, 92, 8), (376, 62, 10), (402, 44, 12), (436, 48, 14), (478, 70, 18), (516, 80, 16), (550, 64, 12), (574, 36, 3)],
        [(418, 126, 6), (392, 136, 13), (376, 172, 17), (382, 206, 12), (402, 198, 8), (420, 160, 14), (424, 134, 9), (414, 126, 6)],
        [(430, 190, 3), (456, 150, 7), (490, 92, 7), (507, 64, 6), (496, 54, 6), (474, 92, 14), (446, 160, 17), (440, 200, 13), (456, 210, 8), (474, 190, 3)],
        [(530, 124, 7), (506, 136, 13), (488, 172, 17), (492, 206, 12), (510, 194, 7), (531, 150, 9)], [(543, 120, 14), (526, 166, 16), (519, 204, 13), (531, 213, 7), (556, 184, 3)]]


def coca(h, x, y, w, col=WH, rot=0.0):
    m = h.map(x, y, w / 556, 298, 128, rot)
    for p in COCA:
        h.pl(m(p), col, 10)


def pepsi(h, x, y, r, rot=-28.0, ring=True):
    if ring:
        h.oval(x, y, r * 1.08, r * 1.08, "#f3f4f6")
    m = h.map(x, y, r / 100, 0, 0, rot)
    top = [(100 * math.cos(math.radians(a)), 100 * math.sin(math.radians(a))) for a in range(188, 357, 6)]
    bot = [(100 * math.cos(math.radians(a)), 100 * math.sin(math.radians(a))) for a in range(18, 171, 6)]
    h.oval(x, y, r, r, "#f5f6f8")
    h.poly(m(top + curve([(96, -8), (50, -34), (0, -10), (-50, 14), (-98, -8)], False)), "#d8232e", smooth=False)
    h.poly(m(bot + curve([(-98, 20), (-50, 44), (0, 26), (50, 4), (96, 30)], False)), "#1d4b9e", smooth=False)


def carrefour(h, x, y, H, a="#f0803c", b="#f0803c"):
    """Rombo con la C en negativo. H = alto."""
    m = h.map(x, y, H / 272, 238, 164)
    h.poly(m([(34, 165), (40, 157)] + [(160, 38)] + curve([(160, 38), (128, 95), (113, 165), (126, 232), (160, 294)], False) + [(40, 173)]), a, smooth=False)
    q = curve([(298, 62), (280, 38), (243, 28), (210, 46), (190, 100), (184, 165), (192, 235), (212, 285), (245, 300), (275, 292), (292, 268)], False)
    q += curve([(292, 268), (272, 245), (273, 211), (292, 194), (318, 197), (337, 216), (338, 246), (320, 294)], False)
    q += [(438, 173), (443, 165), (438, 157)] + curve([(323, 36), (341, 70), (341, 104), (322, 130), (295, 130), (274, 112), (276, 80), (298, 62)], False)
    h.poly(m(q), b, smooth=False)


def whats(h, x, y, r, col="#31b254", ink=WH):
    if col:
        h.oval(x, y, r, r, col)
    m = h.map(x, y, r / 100)
    h.oval(x, y - r * 0.03, r * 0.66, r * 0.66, None, ink, r * 0.13); h.poly(m([(-72, 76), (-58, 22), (-20, 58)]), ink, smooth=False)
    h.pl(m([(-26, -34, 24), (-22, -6, 14), (4, 24, 14), (34, 26, 24)]), ink)


def insta(h, x, y, r, col=WH):
    h.rect(x - r, y - r, x + r, y + r, None, r * 0.5, col, r * 0.22); h.oval(x, y, r * 0.42, r * 0.42, None, col, r * 0.2); h.oval(x + r * 0.55, y - r * 0.55, r * 0.12, r * 0.12, col)


def royal(h, x, y, w, col="#d5202c", crown=True):
    """ROYAL CANIN con corona; x, y = centro de las letras."""
    k = w / 470
    m = h.map(x, y - 22 * k if crown else y, k, 862, 795)
    if crown:
        for a, b, r in ((790, 710, 13), (826, 695, 13), (864, 689, 13), (904, 697, 13), (940, 716, 13), (806, 734, 11), (846, 722, 11), (884, 722, 11), (924, 738, 11)):
            p = m([(a, b)])[0]
            h.oval(*p, r * k, r * k, col)
        for a, b, c, d in ((790, 710, 816, 752), (826, 695, 838, 744), (864, 689, 864, 742), (904, 697, 892, 744), (940, 716, 914, 756)):
            h.pl(m([(a, b, 4), ((a + c) / 2, (b + d) / 2, 5), (c, d, 7)]), col)
        h.line(m([(814, 754), (864, 743), (916, 758)]), col, 8 * k); h.line(m([(818, 768), (864, 758), (912, 771)]), col, 7 * k)
    h.tx(x, y + 22 * k if crown else y, "ROYAL CANIN", "tw", 44 * k, col, w=w, ln=col, lw=1.6 * k)


def quilmes(h, x, y, w, col="#e4e6da", rot=6.0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    h.tx(x - w * 0.37 * c, y + w * 0.37 * s, "Q", "old", w * 0.3, col, w=w * 0.27, rot=rot, sl=6, ln=col, lw=w * 0.012)
    h.tx(x + w * 0.13 * c, y - w * 0.13 * s, "uilmes", "bodc", w * 0.25, col, w=w * 0.73, rot=rot, sl=6, ln=col, lw=w * 0.004)
    h.line([(x - w * 0.18 * c + w * 0.23 * s, y + w * 0.18 * s + w * 0.23 * c), (x + w * 0.4 * c + w * 0.23 * s, y - w * 0.4 * s + w * 0.23 * c)], col, w * 0.012)


def shell(h, x, y, r):
    m = h.map(x, y, r / 100)
    out = [(-88, -2), (-96, 18), (-98, 40)]
    edge = [(-50, 92), (-24, 92), (0, 98), (24, 92), (50, 92)]
    q = curve([(-94, 22), (-88, -18), (-68, -56), (-38, -82), (0, -92), (38, -82), (68, -56), (88, -18), (94, 22)], False)
    full = q + [(62, 52), (58, 88), (22, 88), (0, 98), (-22, 88), (-58, 88), (-62, 52)]
    h.poly(m([(a * 1.06, b * 1.05) for a, b in full]), "#d8222a", smooth=False)
    h.poly(m([(a * 0.86, b * 0.86 + 2) for a, b in full]), "#f8b32c", smooth=False)
    for a in (-66, -44, -22, 0, 22, 44, 66):
        b = math.radians(a - 90)
        h.pl(m([(4 * math.cos(b) * 5, 78 + 10 * math.sin(b), 2), (46 * math.cos(b), 40 + 62 * math.sin(b) * 0.9, 5), (80 * math.cos(b), 12 + 92 * math.sin(b), 8)]), "#d8222a")


def vidon(h, x, y, w, col="#eef1e8", bar=True):
    h.tx(x, y, "Vidón", "script", w * 0.33, col, w=w, ln=col, lw=w * 0.004)
    if bar:
        h.tx(x, y + w * 0.34, "BAR", "slab", w * 0.085, col, tr=0.08); h.tx(x - w * 0.23, y + w * 0.34, "EST", "slab", w * 0.04, col, tr=0.1); h.tx(x + w * 0.23, y + w * 0.34, "INC", "slab", w * 0.04, col, tr=0.1)


def pritty(h, x, y, w):
    m = h.map(x, y, w / 405, 215, 1105)
    for a, b, r in ((95, 1118, 82), (305, 1085, 122), (208, 1205, 64)):
        p = m([(a, b)])[0]
        h.oval(*p, r * w / 405, r * w / 405, "#2f7a35"); h.oval(p[0] - r * 0.12 * w / 405, p[1] - r * 0.14 * w / 405, r * 0.8 * w / 405, r * 0.78 * w / 405, "#44963f")
    for a, b, r in ((186, 970, 16), (140, 997, 17), (170, 1012, 9), (92, 1262, 18), (302, 1242, 9), (363, 1233, 17)):
        h.oval(*m([(a, b)])[0], r * w / 405, r * w / 405, "#2f7a35")
    k = w / 405
    p = m([(112, 1070)])[0]; h.tx(*p, "Tomá", "tre", 26 * k, WH, w=78 * k)
    p = m([(222, 1115)])[0]; h.tx(*p, "Pritty", "berl", 88 * k, "#f3f0a0", w=350 * k, rot=11, sl=6, ln="#1f5d2a", lw=5 * k)
    p = m([(268, 1168)])[0]; h.tx(*p, "limón", "berl", 40 * k, "#f3f0a0", w=165 * k, rot=11, ln="#1f5d2a", lw=4 * k)


def hp(h, x, y, H, a="#3f8fd8", lines="#a9bdd6"):
    """hp de Hospital Privado sobre renglones."""
    k = H / 240
    if lines:
        for i in range(24):
            h.line([(x - 150 * k, y - 118 * k + i * 10 * k), (x + 150 * k, y - 118 * k + i * 10 * k)], lines, 3.4 * k, False)
    R = lambda x0, y0, x1, y1: h.rect(x + x0 * k, y + y0 * k, x + x1 * k, y + y1 * k, a)
    R(-150, -120, -112, 40); R(-112, -40, -88, -16); R(-88, -40, -50, 40); R(-26, -40, 12, 120); R(12, -40, 40, -16); R(12, 16, 40, 40); R(40, -40, 78, 40)
