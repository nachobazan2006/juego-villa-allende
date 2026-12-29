"""Genera las texturas del juego (estilo PS1: 64x64, pocas tintas, ruido) en una sola tira vertical.

Salida: game/textures/layers.png (64 x 64*N, RGBA) y game/textures/layers.json (nombre -> índice).
Todas son propias (generadas por código). La mayoría son claras/neutras: el color final lo da
el color de vértice (así una misma textura de revoque sirve para casas de distintos colores).
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from PIL import Image, ImageDraw

S = 64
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


LAYERS = [("plain", plain), ("plaster", plaster), ("window", window), ("shopfront", shopfront), ("door", door),
          ("brick", brick), ("roof_tiles", roof_tiles), ("roof_flat", roof_flat), ("asphalt", asphalt),
          ("pavers", pavers), ("grass", grass), ("dirt", dirt), ("concrete", concrete), ("rubber", rubber),
          ("bark", bark), ("leaves", leaves), ("metal", metal), ("water", water), ("garage", garage),
          ("reja", reja), ("palm_leaf", palm_leaf), ("mural", mural), ("blossom", blossom)]


def main() -> None:
    strip = Image.new("RGBA", (S, S * len(LAYERS)))
    index = {}
    for i, (name, fn) in enumerate(LAYERS):
        strip.paste(fn(), (0, i * S))
        index[name] = i
    out = ROOT / "game" / "textures"
    out.mkdir(parents=True, exist_ok=True)
    strip.save(out / "layers.png")
    (out / "layers.json").write_text(json.dumps({"size": S, "layers": index}, indent=1), encoding="utf-8")
    print(f"OK {len(LAYERS)} capas -> {out / 'layers.png'}")


if __name__ == "__main__":
    main()
