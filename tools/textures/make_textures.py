"""Genera las texturas del juego en una sola tira vertical.

Estilo "retro realista" (tipo juegos de PS2): se dibujan a 64x64 y se pasan a 128x128 con un
suavizado pintado (sin ruido de píxeles), más capas dibujadas directo a 128. Al final todo pasa a
256x256 con desgaste pintado (manchas, grano, grietas) y se suman recortes de follaje a 256.
Salida: game/textures/layers.png (256 x 256*N, RGBA) y game/textures/layers.json (nombre -> índice).
Todas son propias (generadas por código). La mayoría son claras/neutras: el color final lo da
el color de vértice (así una misma textura de revoque sirve para casas de distintos colores).
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 64          # lienzo de dibujo de las capas de escenario
OUT = 128       # tamaño de trabajo de cada capa
FINAL = 256     # tamaño final (con desgaste)
ROOT = Path(__file__).resolve().parents[2]
rng = random.Random(42)


def noise(img, amt, step=1, mono=True):
    px = img.load()
    for y in range(0, S, step):
        for x in range(0, S, step):
            d = rng.randint(-amt, amt)
            for yy in range(y, min(S, y + step)):
                for xx in range(x, min(S, x + step)):
                    r, g, b, a = px[xx, yy]
                    if mono:
                        px[xx, yy] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)), a)
    return img


def base(c, a=255):
    return Image.new("RGBA", (S, S), (*c, a))


def plain():
    return base((255, 255, 255))


def plaster():
    return noise(base((236, 232, 224)), 10, 2)


def window():
    im = plaster()
    d = ImageDraw.Draw(im)
    d.rectangle([18, 14, 45, 44], fill=(70, 62, 55, 255))           # marco
    d.rectangle([20, 16, 43, 42], fill=(60, 80, 100, 255))          # vidrio
    d.rectangle([20, 16, 30, 26], fill=(120, 150, 175, 255))        # reflejo
    d.line([31, 16, 31, 42], fill=(70, 62, 55, 255), width=2)
    d.rectangle([16, 44, 47, 47], fill=(200, 196, 188, 255))        # alféizar
    for y in range(16, 43, 4):                                       # persiana a medio bajar
        if y < 24:
            d.line([20, y, 43, y], fill=(150, 120, 90, 255))
    return im


def shopfront():
    im = base((210, 210, 210))
    d = ImageDraw.Draw(im)
    d.rectangle([2, 10, 61, 62], fill=(55, 60, 66, 255))
    d.rectangle([4, 12, 59, 60], fill=(70, 100, 120, 255))
    d.rectangle([6, 14, 20, 30], fill=(140, 170, 190, 255))
    d.line([32, 12, 32, 60], fill=(55, 60, 66, 255), width=2)
    d.rectangle([0, 0, 63, 8], fill=(240, 240, 240, 255))
    return noise(im, 6, 2)


def door():
    im = plaster()
    d = ImageDraw.Draw(im)
    d.rectangle([20, 8, 44, 63], fill=(110, 72, 42, 255))
    for y in range(12, 63, 10):
        d.rectangle([24, y, 40, y + 6], outline=(85, 55, 32, 255))
    d.rectangle([38, 36, 40, 38], fill=(220, 200, 120, 255))
    return im


def brick():
    im = base((190, 190, 190))
    d = ImageDraw.Draw(im)
    for row in range(8):
        y = row * 8
        off = 0 if row % 2 == 0 else 8
        for x in range(-8, S, 16):
            c = 150 + rng.randint(-25, 25)
            d.rectangle([x + off + 1, y + 1, x + off + 15, y + 7], fill=(c + 70, c - 20, c - 50, 255))
    return noise(im, 6, 1)


def roof_tiles():
    im = base((200, 90, 60))
    d = ImageDraw.Draw(im)
    for row in range(8):
        y = row * 8
        for x in range(0, S, 8):
            o = 4 if row % 2 else 0
            c = rng.randint(-20, 20)
            d.ellipse([x + o - 1, y - 2, x + o + 8, y + 8], fill=(195 + c, 85 + c // 2, 55 + c // 3, 255),
                      outline=(130, 55, 35, 255))
    return im


def roof_flat():
    return noise(base((175, 172, 165)), 14, 4)


def asphalt():
    im = noise(base((150, 150, 155)), 22, 1)
    d = ImageDraw.Draw(im)
    for _ in range(3):
        x, y = rng.randrange(S), rng.randrange(S)
        d.line([x, y, x + rng.randint(-12, 12), y + rng.randint(4, 14)], fill=(110, 110, 115, 255))
    return im


def pavers():
    im = base((200, 196, 186))
    d = ImageDraw.Draw(im)
    for y in range(0, S, 16):
        for x in range(0, S, 16):
            c = rng.randint(-14, 14)
            d.rectangle([x + 1, y + 1, x + 14, y + 14], fill=(228 + c, 222 + c, 208 + c, 255))
    return noise(im, 5, 1)


def grass():
    im = base((140, 175, 95))
    px = im.load()
    for y in range(S):
        for x in range(S):
            if rng.random() < 0.35:
                c = rng.randint(-45, 35)
                px[x, y] = (max(0, 140 + c), max(0, 175 + c), max(0, 95 + c // 2), 255)
    return im


def dirt():
    im = noise(base((172, 150, 122)), 20, 2)
    px = im.load()
    for _ in range(60):
        x, y = rng.randrange(S), rng.randrange(S)
        px[x, y] = (150, 120, 90, 255)
    return im


def concrete():
    im = noise(base((205, 203, 198)), 10, 2)
    d = ImageDraw.Draw(im)
    d.line([0, 0, 63, 0], fill=(170, 168, 162, 255))
    d.line([0, 0, 0, 63], fill=(170, 168, 162, 255))
    return im


def rubber():
    """Piso de goma de juegos: manchas de colores (turquesa, coral, azul, amarillo) con granulado."""
    im = base((70, 125, 205))
    d = ImageDraw.Draw(im)
    for c, box in [((225, 130, 110), (0, 0, 26, 20)), ((40, 95, 80), (36, 30, 63, 54)),
                   ((90, 150, 220), (8, 36, 30, 63))]:
        d.ellipse(box, fill=(*c, 255))
    px = im.load()
    for y in range(S):
        for x in range(S):
            if rng.random() < 0.25:
                r, g, b, a = px[x, y]
                k = rng.randint(-30, 10)
                px[x, y] = (max(0, r + k), max(0, g + k), max(0, b + k), 255)
    return im


def _unused_rubber():
    im = base((230, 230, 230))
    px = im.load()
    for y in range(S):
        for x in range(S):
            if rng.random() < 0.25:
                c = rng.randint(-40, 10)
                px[x, y] = (230 + c, 230 + c, 230 + c, 255)
    return im


def bark():
    im = base((120, 95, 70))
    d = ImageDraw.Draw(im)
    for x in range(0, S, 4):
        d.line([x, 0, x + rng.randint(-2, 2), 63], fill=(90, 70, 52, 255))
    return noise(im, 8, 1)


def leaves():
    im = base((95, 140, 70))
    px = im.load()
    for y in range(S):
        for x in range(S):
            r = rng.random()
            if r < 0.3:
                px[x, y] = (60, 100, 45, 255)
            elif r < 0.4:
                px[x, y] = (140, 185, 95, 255)
    return im


def metal():
    im = base((200, 200, 205))
    d = ImageDraw.Draw(im)
    for x in range(0, S, 8):
        d.line([x, 0, x, 63], fill=(160, 160, 168, 255), width=2)
    return im


def reja():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x in range(2, S, 8):
        d.line([x, 0, x, 63], fill=(40, 40, 44, 255), width=2)
    d.line([0, 4, 63, 4], fill=(40, 40, 44, 255), width=3)
    d.line([0, 60, 63, 60], fill=(40, 40, 44, 255), width=3)
    return im


def palm_leaf():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([32, 0, 32, 63], fill=(90, 110, 50, 255), width=3)
    for y in range(2, 62, 4):
        w = int(30 * (1 - abs(y - 30) / 34))
        d.line([32, y, 32 - w, y + 5], fill=(80, 130, 55, 255), width=2)
        d.line([32, y, 32 + w, y + 5], fill=(70, 120, 50, 255), width=2)
    return im


def water():
    im = noise(base((90, 150, 200)), 12, 4)
    d = ImageDraw.Draw(im)
    for _ in range(6):
        x, y = rng.randrange(S), rng.randrange(S)
        d.line([x, y, x + 8, y], fill=(170, 210, 235, 255))
    return im


def garage():
    im = plaster()
    d = ImageDraw.Draw(im)
    d.rectangle([4, 10, 59, 63], fill=(150, 150, 155, 255))
    for y in range(12, 63, 5):
        d.line([4, y, 59, y], fill=(120, 120, 125, 255))
    return im


def mural():
    """Murito pintado: fondo claro con trazos de colores (estilo grafiti barrial, genérico)."""
    im = base((235, 232, 225))
    d = ImageDraw.Draw(im)
    cols = [(70, 90, 200), (150, 70, 170), (235, 140, 60), (60, 160, 120), (220, 70, 90)]
    for k in range(9):
        c = cols[k % len(cols)]
        x0, y0 = rng.randrange(-10, 60), rng.randrange(0, 60)
        pts = [(x0 + i * 6, y0 + int(8 * __import__("math").sin(i + k))) for i in range(10)]
        d.line(pts, fill=(*c, 255), width=3)
    return noise(im, 6, 1)


def blossom():
    """Copa de jacarandá en flor: lila con manchas más oscuras y algo de verde."""
    im = base((160, 130, 215))
    px = im.load()
    for y in range(S):
        for x in range(S):
            r = rng.random()
            if r < 0.3:
                px[x, y] = (115, 90, 175, 255)
            elif r < 0.38:
                px[x, y] = (90, 120, 70, 255)
            elif r < 0.45:
                px[x, y] = (195, 170, 235, 255)
    return im


# ---------- suavizado "pintado" ----------

def _tile_noise(n: int, cells: int, seed: int) -> list[list[float]]:
    """Ruido de valor suave y repetible (sin costuras), valores en [-1, 1]."""
    r = random.Random(seed)
    g = [[r.uniform(-1, 1) for _ in range(cells)] for _ in range(cells)]
    out = []
    for y in range(n):
        fy = y / n * cells
        y0 = int(fy); ty = fy - y0; ty = ty * ty * (3 - 2 * ty)
        row = []
        for x in range(n):
            fx = x / n * cells
            x0 = int(fx); tx = fx - x0; tx = tx * tx * (3 - 2 * tx)
            a = g[y0 % cells][x0 % cells]; b = g[y0 % cells][(x0 + 1) % cells]
            c = g[(y0 + 1) % cells][x0 % cells]; d = g[(y0 + 1) % cells][(x0 + 1) % cells]
            row.append((a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty)
        out.append(row)
    return out


def _wrap_blur(im: Image.Image, r: float) -> Image.Image:
    """Desenfoque que respeta la repetición (se calcula sobre un mosaico 3x3)."""
    w, h = im.size
    big = Image.new(im.mode, (w * 3, h * 3))
    for i in range(3):
        for j in range(3):
            big.paste(im, (i * w, j * h))
    return big.filter(ImageFilter.GaussianBlur(r)).crop((w, h, 2 * w, 2 * h))


SMOOTH = {"grass", "dirt", "asphalt", "roof_flat", "concrete", "leaves", "blossom", "plaster", "water", "rubber"}


def soften(im: Image.Image, seed: int, cutout: bool = False, strong: bool = False) -> Image.Image:
    """64 -> 128 con interpolación, mezcla con desenfoque (quita el grano de píxel) y variación tonal suave."""
    if im.size != (OUT, OUT):
        im = im.resize((OUT, OUT), Image.BICUBIC)
    if cutout:
        a = im.getchannel("A").point(lambda v: 255 if v > 110 else 0)
        rgb = im.convert("RGB").filter(ImageFilter.GaussianBlur(0.6))
        out = rgb.convert("RGBA")
        out.putalpha(a)
        return out
    blur = _wrap_blur(im, 2.6 if strong else 1.2)
    im = Image.blend(im, blur, 0.8 if strong else 0.45)
    nz = _tile_noise(OUT, 4, seed)
    px = im.load()
    for y in range(OUT):
        for x in range(OUT):
            r, g, b, a = px[x, y]
            k = 1.0 + 0.06 * nz[y][x]
            px[x, y] = (min(255, int(r * k)), min(255, int(g * k)), min(255, int(b * k)), a)
    return im


# ---------- desgaste a 256 ----------

# capa: (manchas grandes, grano fino, grietas)
WEAR = {"plaster": (0.13, 0.03, 3), "brick": (0.14, 0.05, 0), "roof_tiles": (0.18, 0.05, 0), "roof_flat": (0.16, 0.05, 2),
        "asphalt": (0.12, 0.09, 5), "pavers": (0.14, 0.05, 2), "grass": (0.16, 0.13, 0), "dirt": (0.14, 0.1, 0),
        "concrete": (0.13, 0.05, 4), "bark": (0.14, 0.1, 0), "metal": (0.1, 0.03, 0), "garage": (0.12, 0.03, 0),
        "door": (0.08, 0.03, 0), "window": (0.06, 0.02, 0), "shopfront": (0.05, 0.02, 0), "corrugated": (0.12, 0.03, 0),
        "slats": (0.1, 0.04, 0), "shutter": (0.12, 0.03, 0), "mural": (0.1, 0.04, 2)}
# corrección de color: verdes y rojos menos chillones
TONE = {"grass": (1.02, 0.86, 0.9), "brick": (0.86, 0.95, 1.0), "roof_tiles": (0.88, 0.95, 1.0)}


def wear(im: Image.Image, name: str, seed: int) -> Image.Image:
    """Pasa a 256 y pinta el desgaste: manchas en varias escalas, grano y grietas. Se repite sin costuras."""
    im = im.resize((FINAL, FINAL), Image.NEAREST if name in CUTOUT else Image.BICUBIC)
    if name not in WEAR:
        return im
    stain, grain, cracks = WEAR[name]
    a = np.asarray(im, dtype=np.float32).copy()
    n = sum(np.array(_tile_noise(FINAL, c, seed + c), dtype=np.float32) * w for c, w in ((3, 0.45), (7, 0.3), (17, 0.25)))
    r = np.random.default_rng(seed)
    g = r.normal(0, 1, (FINAL, FINAL)).astype(np.float32)
    g = (g + np.roll(g, 1, 0) + np.roll(g, 1, 1)) / 1.7
    k = 1.0 - stain * 0.25 + stain * 1.3 * n + grain * g
    # las manchas oscuras tiran a marrón (mugre), no a gris
    dark = np.clip(-n, 0, 1)[..., None] * stain * np.array([0.0, 0.25, 0.6], dtype=np.float32)
    a[..., :3] = a[..., :3] * k[..., None] * (1.0 - dark) * np.array(TONE.get(name, (1, 1, 1)), dtype=np.float32)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    if cracks:
        lay = Image.new("L", (FINAL, FINAL), 0)
        d = ImageDraw.Draw(lay)
        cr = random.Random(seed)
        for _ in range(cracks):
            x, y, ang = cr.uniform(20, 236), cr.uniform(20, 236), cr.uniform(0, math.tau)
            for _ in range(cr.randint(8, 20)):
                ang += cr.uniform(-0.7, 0.7)
                nx, ny = x + math.cos(ang) * 6, y + math.sin(ang) * 6
                if not (4 < nx < 252 and 4 < ny < 252):
                    break
                d.line([x, y, nx, ny], fill=110)
                x, y = nx, ny
        im.paste(Image.new("RGBA", im.size, (45, 40, 36, 255)), (0, 0), lay)
    return im


# ---------- punta norte del Poli (dibujado a 256, se repite sin costuras) ----------

def _mosaic(pal, circles, seed, count=620):
    """Cerámica rota: baldosas irregulares (Voronoi) con junta clara y algunos círculos."""
    r = np.random.default_rng(seed)
    pts = r.uniform(0, FINAL, (count, 2))
    col = np.array(pal, dtype=np.float32)[r.integers(0, len(pal), count)] * r.uniform(0.85, 1.1, (count, 1))
    for cx, cy, rad, c in circles:
        d = np.abs(pts - (cx, cy))
        d = np.minimum(d, FINAL - d)
        col[np.hypot(d[:, 0], d[:, 1]) < rad] = c
    yy, xx = np.mgrid[0:FINAL, 0:FINAL]
    best = np.full((FINAL, FINAL), 1e9)
    second = best.copy()
    idx = np.zeros((FINAL, FINAL), dtype=int)
    for i, (px, py) in enumerate(pts):
        dx, dy = np.abs(xx - px), np.abs(yy - py)
        d = np.hypot(np.minimum(dx, FINAL - dx), np.minimum(dy, FINAL - dy))
        near = d < best
        second = np.where(near, best, np.minimum(second, d))
        idx = np.where(near, i, idx)
        best = np.where(near, d, best)
    im = col[idx]
    im[second - best < 1.3] = (176, 164, 150)
    im = np.clip(im + r.normal(0, 5, (FINAL, FINAL, 1)), 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([im, np.full((FINAL, FINAL), 255, np.uint8)]), "RGBA")


def mosaico_terracota():
    light, black = (226, 214, 196), (44, 40, 40)
    return _mosaic([(188, 92, 52), (204, 112, 62), (168, 78, 48), (196, 128, 84), (178, 98, 70), (150, 74, 50)],
                   [(30, 40, 17, light), (88, 66, 15, black), (150, 34, 19, light), (214, 62, 16, light), (60, 150, 18, light),
                    (124, 170, 14, light), (186, 146, 18, black), (236, 180, 17, light)], 61)


def mosaico_celeste():
    return _mosaic([(120, 172, 190), (146, 192, 204), (102, 152, 176), (168, 204, 208), (134, 176, 178), (196, 208, 202)],
                   [(70, 60, 13, (214, 200, 176)), (190, 160, 15, (84, 126, 160))], 62)


def _soil(c0, c1, seed, grain):
    """Mezcla de dos colores por manchas en varias escalas más grano fino."""
    n = sum(np.array(_tile_noise(FINAL, c, seed + c), dtype=np.float32) * w for c, w in ((4, 0.45), (9, 0.3), (23, 0.25)))
    k = np.clip(n * 1.5 + 0.5, 0, 1)[..., None]
    g = np.random.default_rng(seed).normal(0, grain, (FINAL, FINAL, 1))
    a = np.array(c0, dtype=np.float32) * (1 - k) + np.array(c1, dtype=np.float32) * k + g
    return Image.fromarray(np.dstack([np.clip(a, 0, 255).astype(np.uint8), np.full((FINAL, FINAL), 255, np.uint8)]), "RGBA")


def tierra_clara():
    return _soil((176, 164, 148), (198, 188, 172), 71, 7)


def pasto_gastado():
    return _soil((92, 112, 52), (150, 142, 98), 72, 11)


# ---------- follaje recortado (dibujado a 256) ----------

def _leaf(d, x, y, ang, ln, wd, col):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(0, 0), (ln * 0.35, wd), (ln, 0), (ln * 0.35, -wd)]
    d.polygon([(x + px * c - py * s, y + px * s + py * c) for px, py in pts], fill=col)


def _clump(pal, seed, count=430, size=(17, 28)):
    """Ramillete de hojas: oscuras atrás, claras adelante y arriba. Fondo del color de la hoja (sin halo)."""
    r = random.Random(seed)
    im = Image.new("RGBA", (FINAL, FINAL), (*pal[0], 0))
    d = ImageDraw.Draw(im)
    for i in range(count):
        t = i / count
        a, rad = r.uniform(0, math.tau), math.sqrt(r.random()) * (112 - 22 * t)
        rad *= 0.8 + 0.2 * math.sin(a * 5 + seed)
        x, y = 128 + math.cos(a) * rad, 128 + math.sin(a) * rad * 0.9
        lit = min(1.0, max(0.0, t * 0.75 + (128 - y) / 420 + r.uniform(-0.15, 0.15)))
        c = tuple(int(pal[0][j] * (1 - lit) + pal[1][j] * lit) for j in range(3))
        ln = r.uniform(*size)
        _leaf(d, x, y, a + r.uniform(-0.9, 0.9), min(ln, 126 - rad if rad > 100 else ln), ln * 0.24, (*c, 255))
    return im


def leaf_clump():
    return _clump(((44, 58, 28), (142, 156, 84)), 3)


def blossom_clump():
    return _clump(((84, 66, 110), (190, 168, 212)), 5, 480, (12, 20))


def grass_tuft():
    r = random.Random(9)
    im = Image.new("RGBA", (FINAL, FINAL), (92, 100, 52, 0))
    d = ImageDraw.Draw(im)
    for i in range(70):
        x = r.gauss(128, 42)
        h, lean = r.uniform(90, 235) * (1 - abs(x - 128) / 190), r.uniform(-45, 45)
        k = r.uniform(0.6, 1.15)
        d.polygon([(x - 4, 255), (x + 4, 255), (x + lean, 255 - h)], fill=(int(112 * k), int(124 * k), int(62 * k), 255))
    return im


# ---------- capas de personaje (dibujadas a 128) ----------

def _canvas(c):
    return Image.new("RGBA", (OUT, OUT), (*c, 255))


def skin():
    """Piel: tono claro neutro (el tinte lo da el color de vértice), con leve variación cálida."""
    im = _canvas((236, 212, 196))
    nz = _tile_noise(OUT, 6, 7)
    px = im.load()
    for y in range(OUT):
        for x in range(OUT):
            k = nz[y][x] * 6
            px[x, y] = (int(236 + k), int(210 + k * 1.2), int(194 + k * 1.3), 255)
    return im


def face():
    """Cara (proyección cilíndrica: el frente ocupa el centro, u 0.30..0.70). Rasgos pintados, sin píxel."""
    im = skin()
    d = ImageDraw.Draw(im)
    cx = OUT // 2
    sh = (190, 150, 128, 255)
    # sombra de las cuencas y laterales de la nariz
    for sx in (-1, 1):
        d.ellipse([cx + sx * 13 - 10, 44, cx + sx * 13 + 10, 62], fill=(222, 192, 174, 255))
    # cejas
    for sx in (-1, 1):
        x0 = cx + sx * 5
        d.line([(x0, 45), (x0 + sx * 8, 42), (x0 + sx * 17, 44)], fill=(70, 50, 38, 255), width=4)
    # ojos: blanco, iris azul grisáceo, pupila, párpado superior marcado
    for sx in (-1, 1):
        ex = cx + sx * 13
        d.ellipse([ex - 8, 50, ex + 8, 58], fill=(242, 238, 232, 255))
        d.ellipse([ex - 4, 50, ex + 4, 58], fill=(70, 95, 115, 255))
        d.ellipse([ex - 2, 52, ex + 2, 56], fill=(20, 20, 24, 255))
        d.point([(ex + 1, 52)], fill=(255, 255, 255, 255))
        d.line([(ex - 9, 50), (ex, 48), (ex + 9, 50)], fill=(60, 40, 32, 255), width=3)
        d.arc([ex - 9, 54, ex + 9, 64], 25, 155, fill=sh, width=2)
    # nariz: tabique con luz, sombra a un lado y fosas
    d.line([(cx, 52), (cx, 70)], fill=(244, 222, 206, 255), width=3)
    d.line([(cx + 4, 54), (cx + 5, 71)], fill=sh, width=3)
    d.ellipse([cx - 6, 69, cx + 6, 76], fill=(220, 186, 166, 255))
    d.ellipse([cx - 5, 73, cx - 2, 76], fill=(140, 95, 82, 255))
    d.ellipse([cx + 2, 73, cx + 5, 76], fill=(140, 95, 82, 255))
    # boca: comisura, labio superior oscuro, inferior con luz
    d.line([(cx - 11, 84), (cx, 83), (cx + 11, 84)], fill=(120, 70, 66, 255), width=3)
    d.ellipse([cx - 10, 79, cx + 10, 84], fill=(185, 120, 112, 255))
    d.ellipse([cx - 9, 85, cx + 9, 91], fill=(205, 145, 132, 255))
    # mentón y pómulos
    d.arc([cx - 16, 88, cx + 16, 104], 20, 160, fill=sh, width=3)
    for sx in (-1, 1):
        d.ellipse([cx + sx * 24 - 7, 64, cx + sx * 24 + 7, 78], fill=(228, 186, 168, 255))
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    px = im.load()
    r = random.Random(3)
    for _ in range(700):                       # barba de días, suave
        x, y = cx + r.randint(-24, 24), r.randint(86, 110)
        if abs(x - cx) > 12 or y > 92:
            p = px[x, y]
            px[x, y] = (p[0] - 22, p[1] - 22, p[2] - 18, 255)
    return im.filter(ImageFilter.GaussianBlur(0.6))


def hair():
    """Pelo: mechones ondulados con brillo y sombra (el color lo da el vértice)."""
    im = _canvas((150, 120, 95))
    d = ImageDraw.Draw(im)
    r = random.Random(11)
    for k in range(90):
        x = r.randrange(OUT)
        c = r.choice([(110, 85, 65), (180, 150, 120), (135, 105, 80), (205, 175, 140)])
        pts = [(x + 5 * math.sin(i * 0.6 + k), i * 8) for i in range(17)]
        d.line(pts, fill=(*c, 255), width=r.randint(2, 4))
    return _wrap_blur(im, 0.9)


def denim():
    """Jean: sarga diagonal, costura lateral con pespunte y pliegues suaves."""
    im = _canvas((92, 116, 158))
    d = ImageDraw.Draw(im)
    for k in range(-OUT, OUT, 3):
        d.line([(k, 0), (k + OUT, OUT)], fill=(80, 102, 142, 255), width=1)
    nz = _tile_noise(OUT, 3, 21)
    px = im.load()
    for y in range(OUT):
        for x in range(OUT):
            r, g, b, a = px[x, y]
            k = 1.0 + 0.16 * nz[y][x]
            px[x, y] = (int(min(255, r * k)), int(min(255, g * k)), int(min(255, b * k)), 255)
    # costura lateral (u = 0.25 y 0.75 caen a los costados de la pierna)
    for sx in (OUT // 4, 3 * OUT // 4):
        d.line([(sx, 0), (sx, OUT)], fill=(60, 78, 110, 255), width=3)
        for y in range(0, OUT, 6):
            d.line([(sx + 3, y), (sx + 3, y + 3)], fill=(200, 160, 90, 255), width=1)
    return _wrap_blur(im, 0.6)


def shirt():
    """Remera/camisa de algodón: tejido fino y pliegues horizontales suaves."""
    im = _canvas((235, 235, 235))
    px = im.load()
    nz = _tile_noise(OUT, 2, 31)
    for y in range(OUT):
        fold = 0.07 * math.sin(y / OUT * math.tau * 3 + 1.3 * nz[y][0])
        for x in range(OUT):
            k = 1.0 + fold + 0.05 * nz[y][x] + (0.02 if (x + y) % 2 else -0.02)
            v = int(min(255, 235 * k))
            px[x, y] = (v, v, v, 255)
    d = ImageDraw.Draw(im)
    for sx in (OUT // 4, 3 * OUT // 4):   # costuras laterales
        d.line([(sx, 0), (sx, OUT)], fill=(200, 200, 200, 255), width=2)
    return _wrap_blur(im, 0.7)


def sneaker():
    """Zapatilla blanca: capellada, suela crema y cordones."""
    im = _canvas((240, 240, 236))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 96, OUT, OUT], fill=(205, 180, 140, 255))          # suela
    d.line([(0, 96), (OUT, 96)], fill=(170, 150, 120, 255), width=2)
    d.polygon([(40, 30), (88, 30), (96, 90), (32, 90)], fill=(222, 222, 216, 255))  # lengüeta/empeine
    for y in range(36, 86, 9):
        d.line([(46, y), (82, y + 4)], fill=(250, 250, 250, 255), width=3)
    d.rectangle([4, 60, 30, 92], fill=(200, 200, 195, 255))            # refuerzo talón
    return _wrap_blur(im, 0.7)


# ---------- capas de fachada (dibujadas a 128, para los comercios relevados) ----------

def corrugated():
    """Chapa acanalada: ondas verticales con luz y sombra suaves (el color lo da el vértice)."""
    im = _canvas((200, 200, 200))
    px = im.load()
    nz = _tile_noise(OUT, 3, 41)
    for y in range(OUT):
        for x in range(OUT):
            w = math.sin(x / OUT * math.tau * 8)          # 8 ondas por capa
            v = 205 + 32 * w + 8 * nz[y][x]
            v = int(max(0, min(255, v)))
            px[x, y] = (v, v, v + 2 if v < 253 else 255, 255)
    return _wrap_blur(im, 0.6)


def slats():
    """Listones verticales de madera con juntas oscuras y veta suave."""
    im = _canvas((190, 150, 110))
    d = ImageDraw.Draw(im)
    r = random.Random(43)
    for x in range(0, OUT, 16):
        c = r.randint(-18, 18)
        d.rectangle([x + 1, 0, x + 13, OUT], fill=(185 + c, 145 + c, 105 + c, 255))
        for k in range(6):
            gx = x + 2 + r.randint(0, 10)
            d.line([(gx, 0), (gx + r.randint(-2, 2), OUT)], fill=(165 + c, 125 + c, 90 + c, 255), width=1)
        d.rectangle([x + 13, 0, x + 15, OUT], fill=(70, 50, 35, 255))
    return _wrap_blur(im, 0.6)


def glass():
    """Vidriera: vidrio con reflejo de cielo en degradé, interior en sombra y marco fino arriba y abajo."""
    im = _canvas((120, 135, 150))
    px = im.load()
    for y in range(OUT):
        for x in range(OUT):
            t = y / OUT
            refl = max(0.0, 1.0 - abs((x + y * 0.6) % OUT - OUT * 0.35) / (OUT * 0.18))
            r_ = 150 - 70 * t + 50 * refl
            g_ = 170 - 70 * t + 50 * refl
            b_ = 190 - 60 * t + 45 * refl
            px[x, y] = (int(min(255, r_)), int(min(255, g_)), int(min(255, b_)), 255)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, OUT, 4], fill=(60, 62, 66, 255))
    d.rectangle([0, OUT - 5, OUT, OUT], fill=(60, 62, 66, 255))
    d.rectangle([0, 0, 3, OUT], fill=(60, 62, 66, 255))
    return _wrap_blur(im, 0.8)


def shutter():
    """Cortina metálica de enrollar: listones horizontales con sombra."""
    im = _canvas((210, 210, 212))
    px = im.load()
    for y in range(OUT):
        k = (y % 8) / 8.0
        v = int(215 - 45 * k + (12 if y % 8 == 0 else 0))
        for x in range(OUT):
            px[x, y] = (v, v, v + 2, 255)
    return _wrap_blur(im, 0.5)


CHAR_LAYERS = [("skin", skin), ("face", face), ("hair", hair), ("denim", denim), ("shirt", shirt),
               ("sneaker", sneaker), ("corrugated", corrugated), ("slats", slats), ("glass", glass), ("shutter", shutter)]
FOLIAGE = [("leaf_clump", leaf_clump), ("blossom_clump", blossom_clump), ("grass_tuft", grass_tuft)]
GROUNDS = [("mosaico_terracota", mosaico_terracota), ("mosaico_celeste", mosaico_celeste), ("tierra_clara", tierra_clara),
           ("pasto_gastado", pasto_gastado)]
CUTOUT = {"reja", "palm_leaf"}

LAYERS = [("plain", plain), ("plaster", plaster), ("window", window), ("shopfront", shopfront), ("door", door),
          ("brick", brick), ("roof_tiles", roof_tiles), ("roof_flat", roof_flat), ("asphalt", asphalt),
          ("pavers", pavers), ("grass", grass), ("dirt", dirt), ("concrete", concrete), ("rubber", rubber),
          ("bark", bark), ("leaves", leaves), ("metal", metal), ("water", water), ("garage", garage),
          ("reja", reja), ("palm_leaf", palm_leaf), ("mural", mural), ("blossom", blossom)]


def main() -> None:
    allc = LAYERS + CHAR_LAYERS + FOLIAGE + GROUNDS
    strip = Image.new("RGBA", (FINAL, FINAL * len(allc)))
    index = {}
    for i, (name, fn) in enumerate(allc):
        im = fn()
        if im.size == (FINAL, FINAL):
            strip.paste(im, (0, i * FINAL))
            index[name] = i
            continue
        if im.size != (OUT, OUT) or (name, fn) in LAYERS:
            im = soften(im, 100 + i, name in CUTOUT, name in SMOOTH)
        strip.paste(wear(im, name, 500 + i), (0, i * FINAL))
        index[name] = i
    out = ROOT / "game" / "textures"
    out.mkdir(parents=True, exist_ok=True)
    strip.save(out / "layers.png")
    (out / "layers.json").write_text(json.dumps({"size": FINAL, "layers": index}, indent=1), encoding="utf-8")
    print(f"OK {len(allc)} capas -> {out / 'layers.png'}")


if __name__ == "__main__":
    main()
