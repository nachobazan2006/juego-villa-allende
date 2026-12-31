"""Detalles de calzada (decisión 101): grietas, juntas, parches, desgaste y pintura vial. Todo pintado por código, sin fotos.

Salida: game/textures/calzada.png (lámina con transparencia) y calzada.json (recortes). Los usa game/world/road_detail.gd.
Las tiras ("tira": metros de largo) se repiten a lo largo: el recorte guardado es justo un período y afuera sigue el dibujo.
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parents[2] / "game" / "textures"
SIZE = 1024
PERIOD, PAD = 480, 16                 # las tiras miden 512 px y repiten cada 480


def noise(w: int, h: int, seed: int, cell: float) -> np.ndarray:
    """Ruido suave 0..1 que se repite a lo ancho cada PERIOD píxeles."""
    r = np.random.default_rng(seed)
    nx, ny = max(2, round(PERIOD / cell)), int(h / cell) + 3
    g = r.uniform(0, 1, (ny, nx))
    x, y = (np.arange(w) - PAD) % PERIOD * nx / PERIOD, np.arange(h) / cell
    i, j = x.astype(int), y.astype(int)
    f, k = x - i, y - j
    f, k = (f * f * (3 - 2 * f))[None, :], (k * k * (3 - 2 * k))[:, None]
    a = g[j][:, i % nx] * (1 - f) + g[j][:, (i + 1) % nx] * f
    b = g[j + 1][:, i % nx] * (1 - f) + g[j + 1][:, (i + 1) % nx] * f
    return a * (1 - k) + b * k


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def make(col, alpha: np.ndarray) -> Image.Image:
    """col: (r, g, b) fijo o arreglo h x w x 3."""
    h, w = alpha.shape
    c = np.broadcast_to(np.asarray(col, dtype=float), (h, w, 3))
    return Image.fromarray(np.dstack([np.clip(c, 0, 255), np.clip(alpha, 0, 1) * 255]).astype(np.uint8), "RGBA")


def shade(col, k: np.ndarray) -> np.ndarray:
    return np.asarray(col, dtype=float)[None, None, :] * k[..., None]


def paint(w: int, h: int, seed: int, col, worn: float, soft: int = 3) -> Image.Image:
    """Pintura vial gastada: se descascara por manchas y deja ver el grano del pavimento."""
    n = 0.5 * noise(w, h, seed, 40) + 0.3 * noise(w, h, seed + 1, 12) + 0.2 * noise(w, h, seed + 2, 3.2)
    a = 0.95 - 0.8 * step(1.0 - worn - 0.13, 1.0 - worn + 0.13, n)
    y = np.arange(h)[:, None]
    edge = np.minimum(y, h - 1 - y) + 1.6 * (noise(w, h, seed + 3, 6) - 0.5)
    return make(shade(col, 0.86 + 0.2 * noise(w, h, seed + 4, 7)), a * step(0, soft, edge))


def bar(w: int, h: int, seed: int, col, worn: float) -> Image.Image:
    """Bastón de senda: rectángulo de pintura, borde apenas comido en los cuatro lados."""
    im = paint(w, h, seed, col, worn)
    a = np.asarray(im).astype(float)
    x = np.arange(w)[None, :]
    a[..., 3] *= step(0, 3, np.minimum(x, w - 1 - x) + 1.6 * (noise(w, h, seed + 9, 6) - 0.5))
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def _blur(im: Image.Image, r: float) -> np.ndarray:
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), dtype=float) / 255


def cracks(n: int, seed: int, arms: int, web: int) -> Image.Image:
    """Grieta ramificada que sale del medio; 'web' = celdas chicas de piel de cocodrilo cerca del centro."""
    M, r = n * 2, random.Random(seed)
    im = Image.new("L", (M, M), 0)
    d = ImageDraw.Draw(im)

    def run(x, y, ang, length, wide, depth):
        while length > 0 and 24 < x < M - 24 and 24 < y < M - 24:
            ang += r.uniform(-0.55, 0.55)
            s = r.uniform(9, 22)
            nx, ny = x + math.cos(ang) * s, y + math.sin(ang) * s
            d.line([x, y, nx, ny], fill=255, width=max(2, round(wide * r.uniform(0.6, 1.4))))
            x, y, length = nx, ny, length - s
            if depth and r.random() < 0.11:
                run(x, y, ang + r.choice((-1, 1)) * r.uniform(0.7, 1.4), length * r.uniform(0.3, 0.7), wide * 0.65, depth - 1)
            wide = max(2.0, wide * 0.992)
    a0 = r.uniform(0, math.tau)
    for k in range(arms):
        run(M / 2 + r.uniform(-30, 30), M / 2 + r.uniform(-30, 30), a0 + math.tau * k / arms + r.uniform(-0.4, 0.4), M * r.uniform(0.3, 0.6), 6.0, 2)
    im = im.resize((n, n), Image.LANCZOS)
    # celdas: borde entre los dos puntos más cercanos, sólo cerca del centro y con tramos que faltan
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    wx, wy = xx + 9 * (noise(n, n, seed + 31, 15) - 0.5), yy + 9 * (noise(n, n, seed + 32, 15) - 0.5)
    dist = np.sort(np.stack([np.hypot(wx - r.uniform(0, n), wy - r.uniform(0, n)) for _ in range(web)]), axis=0)
    near = np.hypot((xx - n / 2) / (n * 0.36), (yy - n / 2) / (n * 0.27)) + 0.9 * (noise(n, n, seed + 33, 60) - 0.5)
    cells = step(1.9, 0.7, dist[1] - dist[0]) * step(0.95, 0.6, near) * step(0.25, 0.45, noise(n, n, seed + 34, 24))
    im = Image.fromarray(np.maximum(np.asarray(im), (cells * 215)).astype(np.uint8))
    line, halo = np.asarray(im, dtype=float) / 255, _blur(im, 4.0)
    k = np.clip(line * 1.15, 0, 1)
    col = np.where((k > 0.25)[..., None], (38, 36, 35), (92, 88, 82))      # polvo claro alrededor, fondo oscuro
    rim = step(0, n * 0.1, np.minimum(np.minimum(xx, yy), np.minimum(n - 1 - xx, n - 1 - yy)))
    return make(col, (np.maximum(k * 0.88, halo * 0.4)) * rim)


def long_crack(h: int, seed: int, wide: float, tar: bool, wave: float = 0.28) -> Image.Image:
    """Tira: costura entre pavimentos. 'tar' = junta tomada con brea, más ancha y pareja."""
    x = np.arange(512)
    big = noise(512, 1, seed, 60)[0] + 0.45 * noise(512, 1, seed + 1, 15)[0] + 0.2 * noise(512, 1, seed + 2, 5)[0]
    c = h / 2 + (big - 0.82) * h * (wave if tar else 0.62)
    w = wide * (0.55 + 0.9 * noise(512, 1, seed + 3, 18)[0])
    y = np.arange(h)[:, None]
    dist = np.abs(y - c[None, x])
    a = step(1.3, -0.6, dist - w[None, :])
    gap = 1.0 if tar else step(0.18, 0.4, noise(512, 1, seed + 4, 45)[0])[None, :]
    halo = np.exp(-dist / (wide * 2.4)) * 0.28
    return make((40, 39, 40) if tar else (44, 42, 40), np.maximum(a * (0.7 if tar else 0.8), halo) * gap)


def _blob(w: int, h: int, seed: int, rough: float) -> np.ndarray:
    """Distancia al borde de una mancha irregular: > 0 adentro."""
    r = random.Random(seed)
    ph = [(k, r.uniform(0, math.tau), rough * r.uniform(0.4, 1.0) / k ** 0.8) for k in (2, 3, 5, 8, 13)]
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    u, v = (xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)
    a = np.arctan2(v, u)
    lim = 0.78 + sum(m * np.sin(k * a + p) for k, p, m in ph)
    return lim - np.hypot(u, v) + 0.05 * (noise(w, h, seed + 5, 9) - 0.5)


def patch(n: int, seed: int, col, power: float, soft: float, rough: float = 0.12) -> Image.Image:
    """Parche de bacheo: casi rectangular, de esquinas gastadas, con el grano del material y borde apenas marcado."""
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    u, v = np.abs(xx - n / 2) / (n / 2), np.abs(yy - n / 2) / (n / 2)
    p = 6 if rough > 0.1 else 24             # el paño de hormigón se corta recto; el bacheo de asfalto, no
    dist = 0.86 - (u ** p + v ** p) ** (1 / p) + rough * (noise(n, n, seed, 34) - 0.5) + rough * 0.4 * (noise(n, n, seed + 1, 9) - 0.5)
    inside = step(0, soft, dist)
    rim = step(0.0, 0.02, dist) * step(0.075, 0.025, dist)
    g = np.random.default_rng(seed).normal(0, 0.055, (n, n))
    k = 0.92 + 0.16 * noise(n, n, seed + 2, 22) + g - 0.3 * rim
    return make(shade(col, k), inside * (power + 0.12 * (noise(n, n, seed + 3, 28) - 0.5)))


def stain(n: int, seed: int, col, power: float) -> Image.Image:
    d = _blob(n, n, seed, 0.2)
    a = step(-0.02, 0.5, d) * (0.55 + 0.9 * (noise(n, n, seed + 1, 26) - 0.3))
    return make(col, a * power)


def gutter(h: int, seed: int) -> Image.Image:
    """Tira: tierra, hojas y borde comido contra el cordón (v = 0), que se pierde hacia la calzada."""
    y = np.arange(h)[:, None] / h
    n = 0.55 * noise(512, h, seed, 46) + 0.3 * noise(512, h, seed + 1, 14) + 0.15 * noise(512, h, seed + 2, 4)
    a = step(0.12, -0.3, y - n * 0.95 + 0.1) * 0.72
    grit = np.random.default_rng(seed).uniform(0, 1, (h, 512))
    grit[:, 512 - PAD:] = grit[:, PAD * 2:PAD * 3]
    dark = step(0.55, 0.75, noise(512, h, seed + 7, 17)) * step(0.5, 0.1, y)
    k = 0.8 + 0.3 * noise(512, h, seed + 3, 6) + 0.18 * (grit - 0.5) - 0.38 * dark
    a = np.maximum(a, (grit > 0.965) * step(1.0, 0.35, y) * 0.5)
    return make(shade((126, 116, 99), k), a * step(1.0, 0.85, y))


def gravel(h: int, seed: int) -> Image.Image:
    """Tira: grava suelta que invade el asfalto desde la banquina (v = 0)."""
    im = Image.new("RGBA", (1024, h * 2), (150, 135, 110, 0))
    d = ImageDraw.Draw(im)
    r = random.Random(seed)
    edge = noise(512, 1, seed + 1, 50)[0]
    for _ in range(5200):
        x, t = r.uniform(PAD, PAD + PERIOD), r.random() ** 1.9
        y = t * h
        if t > 0.35 + 0.65 * edge[int(x)]:
            continue
        s, c = r.uniform(0.9, 2.6), r.gauss(1.0, 0.13)
        col = tuple(int(min(255, max(0, v * c))) for v in (158, 142, 117)) + (int(235 * (1 - 0.45 * t)),)
        for ox in (-PERIOD, 0, PERIOD):
            q = ((x + ox) * 2, y * 2)
            if -8 < q[0] < 1032:
                d.ellipse([q[0] - s * 2, q[1] - s * 1.6, q[0] + s * 2, q[1] + s * 1.6], fill=col)
    im = im.resize((512, h), Image.LANCZOS)
    a = np.asarray(im).astype(float)
    y = np.arange(h)[:, None] / h
    base = step(0.32, -0.08, y - 0.3 * noise(512, h, seed + 4, 30)) * 0.85
    pa = a[..., 3] / 255
    out = np.maximum(pa, base)
    mix = (pa / np.maximum(out, 1e-3))[..., None]
    col = a[..., :3] * mix + shade((146, 130, 105), 0.85 + 0.3 * noise(512, h, seed + 5, 8)) * (1 - mix)
    return make(col, out * step(1.0, 0.9, y))


def scuff(n: int, seed: int) -> Image.Image:
    """Roce de ruedas sobre pintura: motas grises que se pierden hacia los bordes."""
    v = 0.5 * noise(n, n, seed, 24) + 0.3 * noise(n, n, seed + 1, 8) + 0.2 * noise(n, n, seed + 2, 3)
    yy, xx = np.mgrid[0:n, 0:n]
    rim = step(0, n * 0.12, np.minimum(np.minimum(xx, yy), np.minimum(n - 1 - xx, n - 1 - yy)))
    return make(shade((104, 101, 97), 0.85 + 0.3 * noise(n, n, seed + 3, 5)), step(0.5, 0.64, v) * 0.8 * rim)


WHITE, YELLOW = (220, 219, 212), (214, 160, 52)
# nombre: (x, y, imagen, metros por período si es tira)
SHEET = {
    "linea_blanca": (0, 0, lambda: paint(512, 32, 1, WHITE, 0.36), 6.0),
    "linea_amarilla": (0, 40, lambda: paint(512, 32, 21, YELLOW, 0.4), 6.0),
    "junta": (0, 80, lambda: long_crack(32, 41, 3.4, True), 5.0),
    "junta_placa": (0, 920, lambda: long_crack(32, 47, 1.5, True, 0.05), 5.0),
    "grieta_larga": (0, 120, lambda: long_crack(72, 51, 1.9, False), 5.0),
    "cuneta": (0, 200, lambda: gutter(136, 61), 6.0),
    "grava": (0, 344, lambda: gravel(152, 71), 5.0),
    "parche_oscuro": (520, 0, lambda: patch(248, 81, (74, 74, 76), 0.86, 0.07), 0),
    "parche_claro": (776, 0, lambda: patch(248, 91, (158, 153, 143), 0.88, 0.03, 0.03), 0),
    "mancha": (520, 256, lambda: stain(248, 101, (40, 37, 34), 1.15), 0),
    "baston": (776, 256, lambda: bar(72, 248, 111, WHITE, 0.36), 0),
    "baston_b": (856, 256, lambda: bar(72, 248, 121, WHITE, 0.46), 0),
    "mancha_clara": (936, 256, lambda: stain(88, 131, (168, 158, 138), 0.8), 0),
    "grieta_a": (0, 512, lambda: cracks(400, 141, 5, 110), 0),
    "grieta_b": (408, 512, lambda: cracks(400, 151, 3, 190), 0),
    "roce": (816, 512, lambda: scuff(200, 161), 0),
}


def main() -> None:
    sheet = Image.new("RGBA", (SIZE, SIZE), (120, 118, 114, 0))
    meta = {"size": SIZE, "rects": {}, "tira": {}}
    for name, (x, y, fn, metros) in SHEET.items():
        im = fn()
        sheet.paste(im, (x, y))
        meta["rects"][name] = [x + PAD, y, PERIOD, im.height] if metros else [x, y, im.width, im.height]
        if metros:
            meta["tira"][name] = metros
    sheet.save(OUT / "calzada.png", optimize=True)
    (OUT / "calzada.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"OK {len(SHEET)} detalles de calzada")


if __name__ == "__main__":
    main()
