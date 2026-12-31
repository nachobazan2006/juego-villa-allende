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


def pedregullo():
    """Piedritas sueltas de 3 a 5 cm (2 m por baldosa), redondeadas y de tonos mezclados."""
    G, r = 46, np.random.default_rng(83)
    jx, jy, br, cal = (r.uniform(0, 1, (G, G)) for _ in range(4))
    yy, xx = np.mgrid[0:N, 0:N].astype(float) * G / N
    iy, ix = yy.astype(int), xx.astype(int)
    d1, d2, de = np.full((N, N), 9.0), np.full((N, N), 9.0), np.zeros((N, N), int)
    lx, ly = np.zeros((N, N)), np.zeros((N, N))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            cy, cx = (iy + a) % G, (ix + b) % G
            dx, dy = xx - (ix + b + 0.1 + 0.8 * jx[cy, cx]), yy - (iy + a + 0.1 + 0.8 * jy[cy, cx])
            d = np.hypot(dx, dy)
            m = d < d1
            d2 = np.where(m, d1, np.minimum(d2, d))
            de, lx, ly, d1 = np.where(m, cy * G + cx, de), np.where(m, dx, lx), np.where(m, dy, ly), np.where(m, d, d1)
    lomo = np.clip((d2 - d1) / 0.42, 0, 1) ** 0.6
    k = (0.36 + 0.64 * lomo) * (0.72 + 0.5 * br.ravel()[de]) * (1 - 0.35 * (lx + ly)) + 0.07 * cloud(83) + grain(83, 0.03)
    t = cal.ravel()[de][..., None]
    return rgb((np.array((196, 184, 166.0)) * (1 - t) + np.array((168, 166, 166.0)) * t) * k[..., None])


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


def ladrillo_viejo():
    """Ladrillo antiguo de la iglesia: 16 hiladas finas trabadas, marrón rosado, desparejo y con partes quemadas."""
    r = np.random.default_rng(77)
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    row = (yy // 32).astype(int)
    x2 = (xx + (row % 2) * 32) % N
    ix = (x2 // 64).astype(int)
    fx, fy = x2 - ix * 64, yy - row * 32
    edge = np.minimum(np.minimum(fx, 63 - fx), np.minimum(fy, 31 - fy))
    k = 1 + 0.2 * r.uniform(-1, 1, (16, 8))[row, ix] + 0.12 * cloud(77, ((5, 0.6), (23, 0.4))) + grain(77, 0.06)
    k += np.where((edge > 2.5) & (edge < 5), np.where(fy < 16, 0.07, -0.13), 0)
    rosa = r.uniform(0, 1, (16, 8))[row, ix][..., None]
    a = tone((158, 112, 94), k) * (1 - rosa) + tone((146, 118, 104), k) * rosa
    j = np.clip((2.4 - edge) / 1.6 + 0.4, 0, 1)[..., None]
    return rgb(a * (1 - j) + tone((150, 138, 124), 1 + grain(78, 0.06)) * j)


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


def manchas():
    """No se ve: tres ruidos suaves (R brillo, G pasto seco o asfalto gastado, B tierra) que el sombreador estira sobre el mundo."""
    def ch(seed, sc):
        a = cloud(seed, sc)
        return (np.argsort(np.argsort(a.ravel())).reshape(N, N) / (N * N - 1)) * 255      # parejo de 0 a 255
    return rgb(np.dstack([ch(201, ((3, 0.5), (7, 0.3), (17, 0.2))), ch(202, ((4, 0.45), (9, 0.3), (23, 0.25))), ch(203, ((5, 0.4), (13, 0.35), (37, 0.25)))]))


def _como(a: np.ndarray, media) -> np.ndarray:
    """Lleva el promedio al de la textura que reemplaza: los colores ya elegidos en el mapa no cambian."""
    return a * (np.array(media, dtype=float) / a.reshape(-1, 3).mean(axis=0))[None, None, :]


def plaster():
    """Revoque a la cal: llana, chorreaduras finas y alguna fisura."""
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    run = cloud(211, ((23, 0.6), (61, 0.4)))[7][None, :] * (0.5 + 0.5 * cloud(212))
    k = 1 + 0.045 * cloud(213) + 0.035 * cloud(214, ((31, 0.5), (67, 0.5))) + 0.03 * run + grain(215, 0.018)
    return rgb(_como(_cracks(tone((226, 221, 209), k), 216, 1, 0.16), MEDIAS["plaster"]))


def roof_tiles():
    """Teja colonial: canaletas verticales con sombra y solape de hiladas."""
    r = np.random.default_rng(221)
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    cols, rows = 8, 6
    u, v = xx * cols / N, yy * rows / N
    ix, iy = u.astype(int), v.astype(int)
    fx, fy = u - ix, v - iy
    k = 0.52 + 0.62 * np.sin(np.pi * np.clip(fx * 1.25, 0, 1)) ** 0.8
    k *= 1 - 0.42 * np.exp(-fy * 9) + 0.1 * np.exp(-(1 - fy) * 14)
    k *= 1 + 0.17 * r.uniform(-1, 1, (rows, cols))[iy, ix] + 0.09 * cloud(222) + grain(223, 0.04)
    moss = np.clip(cloud(224, ((5, 0.5), (19, 0.5))) - 0.35, 0, 1)[..., None]
    a = tone((196, 104, 72), k)
    return rgb(_como(a * (1 - 0.6 * moss) + tone((112, 104, 78), k) * 0.6 * moss, MEDIAS["roof_tiles"]))


def roof_flat():
    """Membrana de techo: paños solapados, charcos secos y polvo."""
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    seam = np.minimum(xx % 170, 170 - xx % 170)
    k = 1 + 0.12 * cloud(231) + 0.05 * cloud(232, ((29, 0.5), (71, 0.5))) + grain(233, 0.025) - 0.16 * np.exp(-seam / 2.0)
    ring = np.abs(cloud(234, ((3, 0.6), (6, 0.4))) - 0.2)
    k -= 0.1 * np.exp(-ring * 26)
    return rgb(_como(tone((186, 182, 172), k), MEDIAS["roof_flat"]))


def corrugated():
    """Chapa ondulada con óxido en los solapes y los clavos."""
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    wave = 0.84 + 0.2 * np.sin(xx * math.tau * 16 / N)
    k = wave * (1 + 0.05 * cloud(241) + grain(242, 0.02))
    a = tone((205, 208, 210), k)
    rust = np.clip(cloud(243, ((7, 0.5), (27, 0.5))) - 0.32 + 0.5 * np.exp(-np.minimum(yy, N - yy) / 14), 0, 1)[..., None]
    a = a * (1 - 0.55 * rust) + tone((150, 98, 66), k) * 0.55 * rust
    a[(yy % 128 > 60) & (yy % 128 < 65) & (np.abs(xx % 96 - 24) < 3)] = (96, 84, 76)
    return rgb(_como(a, MEDIAS["corrugated"]))


def rama_colgante():
    """Ramas finas que cuelgan (sauce, aguaribay): el borde de arriba es donde nacen."""
    M = N * 2
    im = Image.new("RGBA", (M, M), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = random.Random(251)
    pal = [(116, 140, 66), (102, 126, 58), (132, 150, 78), (90, 114, 54)]
    for i in range(30):
        x, ln = r.uniform(M * 0.1, M * 0.9), M * r.uniform(0.5, 0.97)
        sway, k = r.uniform(-40, 40), 0.55 + 0.5 * i / 30
        for q in range(int(ln / 13)):
            y = q * 13 + 6
            px = x + sway * (y / ln) ** 1.6
            for s in (-1, 1):
                a = math.radians(52 + r.uniform(-14, 14))
                l2 = r.uniform(26, 46) * (1 - 0.45 * y / ln)
                ex, ey = px + s * math.cos(a) * l2, y + math.sin(a) * l2
                if 6 < ex < M - 6 and ey < M - 6:
                    c = tuple(int(min(255, v * k * r.uniform(0.86, 1.14))) for v in r.choice(pal))
                    d.polygon([(px, y - 3), ((px + ex) / 2 - 5 * s, (y + ey) / 2 + 7), (ex, ey), ((px + ex) / 2 + 5 * s, (y + ey) / 2 - 7)], fill=(*c, 255))
    return _cut(im, (104, 128, 60))


def hoja_fina():
    """Follaje ralo de ramitas y agujas: espinillo y casuarina."""
    M = N * 2
    im = Image.new("RGBA", (M, M), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = random.Random(261)
    pal = [(112, 124, 70), (98, 112, 62), (128, 136, 82), (86, 100, 56)]
    for i in range(120):
        a, q = r.uniform(0, math.tau), math.sqrt(r.random()) * M * 0.3
        x, y = M / 2 + math.cos(a) * q, M / 2 + math.sin(a) * q
        b = a + r.uniform(-1.2, 1.2)
        ln, k = r.uniform(90, 190), 0.55 + 0.5 * i / 120
        for s in range(int(ln / 8)):
            px, py = x + math.cos(b) * s * 8, y + math.sin(b) * s * 8
            for t in (-1, 1):
                w = r.uniform(18, 34) * (1 - 0.5 * s * 8 / ln)
                e = b + t * r.uniform(0.7, 1.1)
                ex, ey = px + math.cos(e) * w, py + math.sin(e) * w
                if 8 < ex < M - 8 and 8 < ey < M - 8:
                    d.line([(px, py), (ex, ey)], fill=(*(int(min(255, v * k)) for v in r.choice(pal)), 255), width=6)
    return _cut(im, (104, 116, 66))


def cortadera():
    """Cortadera: mata de hojas finas arqueadas y plumeros claros."""
    M = N * 2
    im = Image.new("RGBA", (M, M), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = random.Random(271)
    for i in range(230):
        a = r.uniform(-1, 1)
        h, w = M * r.uniform(0.3, 0.62), M * 0.46 * a
        k = 0.5 + 0.5 * i / 230
        c = tuple(int(v * k) for v in r.choice(GREEN[:3] + STRAW))
        pts = [(M / 2 + a * 60 + w * t ** 1.5, M - h * (1.7 * t - 0.85 * t * t)) for t in (q / 8 for q in range(9))]
        d.line([(min(M - 8, max(8, x)), y) for x, y in pts], fill=(*c, 255), width=5)
    for i in range(9):
        a = (i - 4) / 4 * 0.8 + r.uniform(-0.1, 0.1)
        top = M * r.uniform(0.04, 0.22)
        x0, x1 = M / 2 + a * 60, M / 2 + a * M * 0.36
        d.line([(x0, M * 0.8), ((x0 + x1) / 2, M * 0.5), (x1, top + 150)], fill=(176, 164, 116, 255), width=6)
        for q in range(150):
            t = q / 149
            w = 44 * math.sin(math.pi * min(1, 0.12 + t * 0.88)) ** 0.7
            y = top + t * 260
            k = r.uniform(0.8, 1.06)
            x = x1 + (x0 - x1) * 0.1 * t
            d.line([(x, y), (x + r.uniform(-w, w), y - r.uniform(4, 30))], fill=(*(int(min(255, v * k)) for v in (232, 220, 190)), 255), width=5)
    return _cut(im, (170, 160, 110))


def _medias() -> dict:
    """Color promedio de las capas de make_textures.py."""
    meta = json.loads((OUT / "layers.json").read_text("utf-8"))
    im = Image.open(OUT / "layers.png").convert("RGB")
    s = meta["size"]
    return {n: np.asarray(im.crop((0, i * s, s, (i + 1) * s)), dtype=float).reshape(-1, 3).mean(axis=0) for n, i in meta["layers"].items()}


MEDIAS = _medias()
def asfalto_viejo():
    """Asfalto lavado por los años: la piedra asoma, más claro y tirando a marrón, sin grietas (van aparte, donde se vieron)."""
    k = 0.6 + 0.4 * _stones(211, 42000, 1.8, 5.0) + 0.09 * cloud(211) + grain(211, 0.03)
    a = tone((134, 132, 128), k)
    return rgb(a * (1 + 0.05 * cloud(213)[..., None] * np.array([1.0, 0.8, 0.5])))


def asfalto_nuevo():
    """Asfalto recién hecho: grano fino y parejo."""
    return rgb(tone((92, 93, 97), 0.8 + 0.2 * _stones(221, 90000, 1.0, 2.2) + 0.03 * cloud(221) + grain(221, 0.03)))


def adoquin():
    """Adoquín de hormigón de 20 x 10 cm trabado (2 m por baldosa), juntas con arena."""
    cols, rows = 10, 20
    r = np.random.default_rng(231)
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    iy = (yy * rows / N).astype(int)
    fx = (xx * cols / N + 0.5 * (iy % 2)) % cols
    ix = fx.astype(int)
    dx, dy = (fx - ix) * N / cols, yy - iy * N / rows
    edge = np.minimum(np.minimum(dx, N / cols - dx), np.minimum(dy, N / rows - dy))
    k = 1 + 0.09 * r.uniform(-1, 1, (rows, cols))[iy, ix] + 0.06 * cloud(231) + grain(231, 0.035)
    a = tone((176, 166, 148), k)
    j = np.clip((2.0 - edge) / 1.6 + 0.4, 0, 1)[..., None]
    return rgb(a * (1 - j) + tone((122, 112, 96), 1 + grain(232, 0.07)) * j)


LAYERS = [grass, pasto_gastado, asphalt, pavers, concrete, tierra_clara, brick, bark, leaf_clump, grass_tuft, tronco_palmera, hoja_palmera, piedra, lajas, manchas, plaster, roof_tiles, roof_flat, corrugated,
          rama_colgante, hoja_fina, cortadera, ladrillo_viejo, pedregullo, asfalto_viejo, asfalto_nuevo, adoquin]


def main() -> None:
    strip = Image.new("RGBA", (N, N * len(LAYERS)))
    for i, fn in enumerate(LAYERS):
        strip.paste(fn(), (0, i * N))
    strip.save(OUT / "layers_fino.png", optimize=True)
    (OUT / "layers_fino.json").write_text(json.dumps({"size": N, "layers": {f.__name__: i for i, f in enumerate(LAYERS)}}, indent=1), encoding="utf-8")
    print(f"OK {len(LAYERS)} capas finas")


if __name__ == "__main__":
    main()
