"""Texturas de la calidad "experimental": reemplazan por nombre a las de make_textures.py (que no se toca).

Salida: game/textures/layers_fino.png (512 x 512*N) y layers_fino.json. Todas pintadas por código, sin fotos.
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

N = 512
OUT = Path(__file__).resolve().parents[2] / "game" / "textures"


def cloud(seed: int, scales=((4, 0.5), (9, 0.3), (21, 0.2))) -> np.ndarray:
    """Ruido suave que se repite sin costuras, aprox. -1..1."""
    r = np.random.default_rng(seed)
    out = np.zeros((N, N))
    for c, w in scales:
        g = np.pad(r.uniform(-1, 1, (c, c)), ((0, 1), (0, 1)), mode="wrap")
        x = np.arange(N) * c / N
        i = x.astype(int)
        f = x - i
        f = f * f * (3 - 2 * f)
        a = g[i][:, i] * (1 - f)[None, :] + g[i][:, i + 1] * f[None, :]
        b = g[i + 1][:, i] * (1 - f)[None, :] + g[i + 1][:, i + 1] * f[None, :]
        out += w * (a * (1 - f)[:, None] + b * f[:, None])
    return out * 1.6


def grain(seed: int, s: float) -> np.ndarray:
    return np.random.default_rng(seed).normal(0, s, (N, N))


def rgb(a: np.ndarray) -> Image.Image:
    a = np.clip(a, 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([a, np.full((N, N), 255, np.uint8)]), "RGBA")


def tone(c, k: np.ndarray) -> np.ndarray:
    return np.array(c, dtype=float)[None, None, :] * k[..., None]


def _blades(back: np.ndarray, pals, seed: int, count: int) -> Image.Image:
    """Hojitas cortas dibujadas al doble de tamaño, de la más oscura (abajo) a la más clara (arriba)."""
    M = N * 2
    im = rgb(back).convert("RGB").resize((M, M), Image.BICUBIC)
    d = ImageDraw.Draw(im)
    r = random.Random(seed)
    zone = cloud(seed + 5, ((3, 0.6), (7, 0.4)))
    for i in range(count):
        x, y = r.uniform(0, M), r.uniform(0, M)
        z = zone[int(y / 2) % N, int(x / 2) % N]
        pal = pals[1] if len(pals) > 1 and z + r.uniform(-0.5, 0.5) > 0.35 else pals[0]
        if pal is None:
            continue
        c = r.choice(pal)
        k = 0.72 + 0.42 * i / count + r.uniform(-0.08, 0.08)
        a, ln = r.uniform(0, math.tau), r.uniform(9, 24)
        dx, dy = math.cos(a) * ln, math.sin(a) * ln * 0.8
        col = tuple(int(min(255, v * k)) for v in c)
        for ox in (0, -M, M):
            for oy in (0, -M, M):
                if -30 < x + ox < M + 30 and -30 < y + oy < M + 30:
                    d.line([x + ox, y + oy, x + ox + dx, y + oy + dy], fill=col, width=3)
    return im.resize((N, N), Image.LANCZOS).convert("RGBA")


GREEN = [(104, 134, 58), (118, 146, 66), (92, 122, 52), (132, 154, 76), (112, 136, 62)]
STRAW = [(158, 154, 96), (170, 160, 108), (138, 144, 82), (150, 140, 92)]


def grass():
    return _blades(tone((74, 96, 42), 1 + 0.1 * cloud(1)), [GREEN, GREEN[2:] + STRAW[:2]], 1, 26000)


def pasto_gastado():
    soil = tone((132, 122, 86), 1 + 0.1 * cloud(3) + grain(3, 0.05))
    return _blades(soil, [GREEN + GREEN[1:4] + STRAW[:1], GREEN[2:4] + STRAW[:3]], 2, 21000)


def _stones(seed: int, count: int, lo: float, hi: float) -> np.ndarray:
    """Piedritas: mapa de brillo alrededor de 1."""
    M = N * 2
    im = Image.new("L", (M, M), 118)
    d = ImageDraw.Draw(im)
    r = random.Random(seed)
    for _ in range(count):
        x, y, s = r.uniform(0, M), r.uniform(0, M), r.uniform(lo, hi)
        c = int(min(255, max(0, r.gauss(130, 34))))
        pts = [(math.cos(a) * s * r.uniform(0.7, 1.1), math.sin(a) * s * r.uniform(0.7, 1.1)) for a in (0.3, 1.5, 2.8, 4.0, 5.2)]
        for ox in (0, -M, M):
            for oy in (0, -M, M):
                if -9 < x + ox < M + 9 and -9 < y + oy < M + 9:
                    d.polygon([(x + ox + p, y + oy + q) for p, q in pts], fill=c)
    return np.asarray(im.resize((N, N), Image.LANCZOS), dtype=float) / 128


def _cracks(a: np.ndarray, seed: int, count: int, dark: float) -> np.ndarray:
    im = Image.new("L", (N * 2, N * 2), 0)
    d = ImageDraw.Draw(im)
    r = random.Random(seed)
    for _ in range(count):
        x, y, ang = r.uniform(120, 900), r.uniform(120, 900), r.uniform(0, math.tau)
        for _ in range(r.randint(14, 34)):
            ang += r.uniform(-0.6, 0.6)
            nx, ny = x + math.cos(ang) * 11, y + math.sin(ang) * 11
            if not (8 < nx < 1016 and 8 < ny < 1016):
                break
            d.line([x, y, nx, ny], fill=255, width=3)
            x, y = nx, ny
    m = np.asarray(im.resize((N, N), Image.LANCZOS), dtype=float) / 255
    return a * (1 - dark * m)[..., None]


def asphalt():
    k = 0.62 + 0.38 * _stones(11, 60000, 1.6, 4.2) + 0.07 * cloud(11) + grain(11, 0.02)
    return rgb(_cracks(tone((136, 136, 139), k), 12, 2, 0.35))


def _tiles(cols: int, base, seed: int, joint: float, var: float) -> np.ndarray:
    """Baldosas con junta hundida, canto claro arriba/izquierda y tono propio."""
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    s = N / cols
    ix, iy = (xx // s).astype(int), (yy // s).astype(int)
    fx, fy = xx - ix * s, yy - iy * s
    edge = np.minimum(np.minimum(fx, s - 1 - fx), np.minimum(fy, s - 1 - fy))
    k = 1 + var * r.uniform(-1, 1, (cols, cols))[iy, ix] + 0.07 * cloud(seed) + grain(seed, 0.025)
    k += np.where((edge >= joint) & (edge < joint + 2), np.where((fx < s / 2) & (fx <= fy) | (fy < s / 2) & (fy < fx), 0.08, -0.07), 0)
    hue = r.uniform(-1, 1, (cols, cols))[iy, ix][..., None] * np.array([5, 0, -5])
    a = tone(base, k) + hue
    j = np.clip((joint - edge) / 1.5 + 0.5, 0, 1)[..., None]
    return a * (1 - j) + tone((112, 104, 94), 1 + grain(seed + 1, 0.06)) * j


def pavers():
    return rgb(_tiles(5, (164, 151, 140), 21, 1.6, 0.055))


def concrete():
    return rgb(tone((190, 186, 177), 1 + 0.09 * cloud(31) + grain(31, 0.028) + 0.05 * (_stones(32, 9000, 1, 3) - 0.95)))


def tierra_clara():
    k = 0.84 + 0.16 * _stones(41, 9000, 1.2, 4.5) + 0.09 * cloud(41) + grain(41, 0.035)
    return rgb(tone((186, 172, 152), k))


def brick():
    """Ladrillo visto: 4 x 8 hiladas trabadas, junta de cemento y tono distinto por ladrillo."""
    r = np.random.default_rng(51)
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    row = (yy // 64).astype(int)
    x2 = (xx + (row % 2) * 64) % N
    ix = (x2 // 128).astype(int)
    fx, fy = x2 - ix * 128, yy - row * 64
    edge = np.minimum(np.minimum(fx, 127 - fx), np.minimum(fy, 63 - fy))
    k = 1 + 0.16 * r.uniform(-1, 1, (8, 4))[row, ix] + 0.09 * cloud(51, ((9, 0.5), (31, 0.5))) + grain(51, 0.045)
    k += np.where((edge > 4) & (edge < 8), np.where(fy < 32, 0.08, -0.12), 0)
    a = tone((186, 116, 92), k)
    j = np.clip((4.5 - edge) / 2 + 0.5, 0, 1)[..., None]
    return rgb(a * (1 - j) + tone((176, 168, 156), 1 + grain(52, 0.05)) * j)


def bark():
    """Corteza con grietas verticales."""
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    w = cloud(61, ((3, 0.5), (8, 0.5))) * 22
    k = np.zeros((N, N))
    for f, a in ((9, 0.5), (17, 0.3), (31, 0.2)):
        k += a * np.abs(np.sin((xx + w) * math.pi * f / N + 1.3 * np.sin(yy * math.tau * 3 / N + f)))
    return rgb(tone((128, 104, 82), 0.5 + 0.68 * k ** 0.7 + 0.08 * cloud(62) + grain(62, 0.05)))


def tronco_palmera():
    """Cicatrices en rombo de las hojas cortadas."""
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    u, v = xx * 6 / N, yy * 6 / N
    p, q = u + v, u - v
    fp, fq = p % 1, q % 1
    e = np.minimum(np.minimum(fp, 1 - fp), np.minimum(fq, 1 - fq))
    lit = (fp - fq + 1) / 2                                   # labio de arriba claro, base en sombra
    r = np.random.default_rng(71).uniform(-1, 1, (12, 12))
    k = 0.72 + 0.5 * np.clip(e * 4, 0, 1) - 0.34 * lit + 0.1 * r[p.astype(int) % 6, q.astype(int) % 6] + grain(71, 0.05) + 0.06 * cloud(71)
    return rgb(tone((152, 122, 90), k))


def _cut(im: Image.Image, fill) -> Image.Image:
    """Baja a N con borde nítido y rellena el color de lo transparente para que no salga halo."""
    im = im.resize((N, N), Image.LANCZOS)
    a = np.asarray(im).astype(float)
    al = a[..., 3:4] / 255
    wide = np.asarray(im.filter(ImageFilter.GaussianBlur(6))).astype(float)
    c = np.where(al > 0.5, a[..., :3], np.where(wide[..., 3:4] > 12, wide[..., :3] * 255 / np.maximum(wide[..., 3:4], 12), np.array(fill)))
    return Image.fromarray(np.dstack([np.clip(c, 0, 255), a[..., 3]]).astype(np.uint8), "RGBA")


def hoja_palmera():
    """Hoja pinnada: raquis vertical (v = 1 en la base) y folíolos largos hacia la punta."""
    M = N * 2
    im = Image.new("RGBA", (M, M), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = random.Random(81)
    cx = M / 2
    for i in range(74):
        t = i / 73                                            # 0 base, 1 punta
        y = M * (0.985 - 0.9 * t)
        ln = M * 0.49 * (0.45 + 0.55 * math.sin(math.pi * min(1, 0.22 + t * 0.95))) * (1 - 0.45 * max(0, t - 0.7) / 0.3)
        for s in (-1, 1):
            a = math.radians(24 + 40 * t + r.uniform(-4, 4))
            ex, ey = cx + s * math.cos(a) * ln, y - math.sin(a) * ln
            mx, my = cx + s * math.cos(a) * ln * 0.45, y - math.sin(a) * ln * 0.45 - 6
            k = r.uniform(0.74, 1.12)
            c = tuple(int(v * k) for v in (108, 138, 62))
            d.polygon([(cx, y - 5), (mx, my - 8), (ex, ey), (mx, my + 8), (cx, y + 5)], fill=(*c, 255))
            d.line([(cx, y), (mx, my), (ex, ey)], fill=(*(min(255, int(v * 1.25)) for v in c), 255), width=2)
    d.polygon([(cx - 11, M), (cx - 3, M * 0.08), (cx + 3, M * 0.08), (cx + 11, M)], fill=(168, 160, 92, 255))
    return _cut(im, (96, 122, 56))


def _leaves(seed: int, pal, count: int, size) -> Image.Image:
    """Ramillete de hojas chicas: atrás oscuras, adelante claras, con nervadura."""
    M = N * 2
    im = Image.new("RGBA", (M, M), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = random.Random(seed)
    knots = [(M / 2 + math.cos(a) * q * M * 0.33, M / 2 + math.sin(a) * q * M * 0.33) for a, q in
             ((r.uniform(0, math.tau), math.sqrt(r.random())) for _ in range(26))]
    for i in range(count):
        kx, ky = r.choice(knots)
        x, y = r.gauss(kx, M * 0.062), r.gauss(ky, M * 0.062)
        a = math.atan2(y - M / 2, x - M / 2) + r.uniform(-1.1, 1.1)
        ln = r.uniform(*size)
        ux, uy, w = math.cos(a), math.sin(a), ln * 0.24
        if not all(10 < v < M - 10 for v in (x, y, x + ux * ln, y + uy * ln)):
            continue
        k = 0.5 + 0.62 * (i / count) + r.uniform(-0.09, 0.09)
        c = tuple(int(min(255, v * k)) for v in r.choice(pal))
        d.polygon([(x, y), (x + ux * ln * 0.35 - uy * w, y + uy * ln * 0.35 + ux * w), (x + ux * ln * 0.7 - uy * w * 0.7, y + uy * ln * 0.7 + ux * w * 0.7),
                   (x + ux * ln, y + uy * ln), (x + ux * ln * 0.7 + uy * w * 0.7, y + uy * ln * 0.7 - ux * w * 0.7),
                   (x + ux * ln * 0.35 + uy * w, y + uy * ln * 0.35 - ux * w)], fill=(*c, 255))
        d.line([(x, y), (x + ux * ln * 0.9, y + uy * ln * 0.9)], fill=(*(min(255, int(v * 1.2)) for v in c), 255), width=2)
    return _cut(im, pal[0])


def leaf_clump():
    return _leaves(91, [(98, 124, 52), (110, 136, 58), (86, 112, 48), (124, 144, 68)], 1500, (42, 74))


def grass_tuft():
    M = N * 2
    im = Image.new("RGBA", (M, M), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = random.Random(95)
    for i in range(150):
        x = min(M * 0.72, max(M * 0.28, r.gauss(M / 2, M * 0.11)))
        lean, h = (x - M / 2) * r.uniform(0.4, 1.2) + r.uniform(-50, 50), M * r.uniform(0.4, 0.96)
        w = r.uniform(5, 10)
        k = 0.42 + 0.42 * i / 150 + r.uniform(-0.08, 0.08)
        c = tuple(int(v * k) for v in r.choice(GREEN + STRAW[:2]))
        L, R = [], []
        for q in range(9):
            t = q / 8
            px, py = min(M - 8, max(8, x + lean * t * t)), M - h * t
            L.append((px - w * (1 - t) ** 0.7, py))
            R.append((px + w * (1 - t) ** 0.7, py))
        d.polygon(L + R[::-1], fill=(*c, 255))
    return _cut(im, GREEN[0])


def _flags(seed: int, count: int, stone, joint, wide: float, var: float) -> Image.Image:
    """Piedras irregulares encajadas (Voronoi que se repite sin costura), con junta de mortero y relieve propio."""
    r = np.random.default_rng(seed)
    pts = r.uniform(0, N, (count, 2))
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    warp = 7 * cloud(seed)
    d1, d2 = np.full((N, N), 1e9), np.full((N, N), 1e9)
    who = np.zeros((N, N), dtype=int)
    for i, (px, py) in enumerate(pts):
        dx = np.abs((xx + warp - px + N / 2) % N - N / 2)
        dy = np.abs((yy - warp - py + N / 2) % N - N / 2)
        d = np.hypot(dx, dy)
        near = d < d1
        d2 = np.where(near, d1, np.minimum(d2, d))
        who = np.where(near, i, who)
        d1 = np.where(near, d, d1)
    edge = (d2 - d1) / 2
    k = 1 + var * r.uniform(-1, 1, count)[who] + 0.13 * cloud(seed + 1, ((9, 0.5), (31, 0.5))) + grain(seed, 0.035)
    k += 0.1 * np.clip((edge - wide) / 9, 0, 1) - 0.1
    hue = r.uniform(-1, 1, count)[who][..., None] * np.array([8, 1, -9])
    a = tone(stone, k) + hue
    j = np.clip((wide - edge) / 2 + 0.5, 0, 1)[..., None]
    return rgb(a * (1 - j) + tone(joint, 1 + grain(seed + 2, 0.05)) * j)


def piedra():
    return _flags(61, 46, (206, 196, 176), (134, 124, 108), 3.4, 0.17)


def lajas():
    return _flags(62, 30, (178, 168, 156), (120, 112, 98), 2.6, 0.11)


LAYERS = [grass, pasto_gastado, asphalt, pavers, concrete, tierra_clara, brick, bark, leaf_clump, grass_tuft, tronco_palmera, hoja_palmera, piedra, lajas]


def main() -> None:
    strip = Image.new("RGBA", (N, N * len(LAYERS)))
    for i, fn in enumerate(LAYERS):
        strip.paste(fn(), (0, i * N))
    strip.save(OUT / "layers_fino.png", optimize=True)
    (OUT / "layers_fino.json").write_text(json.dumps({"size": N, "layers": {f.__name__: i for i, f in enumerate(LAYERS)}}, indent=1), encoding="utf-8")
    print(f"OK {len(LAYERS)} capas finas")


if __name__ == "__main__":
    main()
