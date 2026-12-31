"""Pinta el atlas de 1536 × 1024 px de cada vecino a partir de las texturas Rocketbox (MIT) y vecinos.json.

  python tools/characters/atlas_vecinos.py <carpeta con los .tga> <carpeta de salida> [id ...]

Cuadros (los mismos que TILES en build_vecinos.gd): torso y brazos, cabeza, calzado, abajo y cuatro chicos
(gorra, piel de piernas, medias, colores lisos). Marcas y escudos de las referencias no se copian.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
SHOE = (.2, .66, .8, 1.0)
LOW = (0, 0, 1, .44)
rng = np.random.default_rng(7)


def load(name, size=1024, crop=None):
    im = Image.open(SRC / f"{name}_color.tga").convert("RGB")
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    return np.asarray(im.resize(size if isinstance(size, tuple) else (size, size), Image.LANCZOS)).astype(np.float32)


def blur(a, r):
    """Dos pasadas de promedio en caja (Pillow no desenfoca flotantes)."""
    for ax in (0, 1, 0, 1):
        pad = [(0, 0)] * a.ndim
        pad[ax] = (r + 1, r)
        s = np.cumsum(np.pad(a, pad, mode="edge"), axis=ax, dtype=np.float64)
        n = s.shape[ax]
        a = ((np.take(s, range(2 * r + 1, n), ax) - np.take(s, range(0, n - 2 * r - 1), ax)) / (2 * r + 1)).astype(np.float32)
    return a


def lum(a):
    return a @ np.array([.3, .59, .11], np.float32)


def dye(a, color, contrast, r=60, mask=None):
    """Tiñe una tela conservando pliegues y costuras: detalle = brillo / brillo medio de la zona (sin contar lo de afuera)."""
    y = lum(a) + 4
    m = ((y > 12) if mask is None else mask & (y > 12)).astype(np.float32)
    k = np.clip(y / (blur(y * m, r) / (blur(m, r) + .02) + 1), .35, 1.9) ** contrast
    k = np.where(k > 1, 1 + (k - 1) * .5, k)
    return np.clip(k[..., None] * np.array(color, np.float32), 0, 255)


def noise(h, w, cells):
    n = np.zeros((h, w), np.float32)
    for c, g in cells:
        n += g * np.asarray(Image.fromarray(rng.random((c, c)).astype(np.float32), "F").resize((w, h), Image.BICUBIC))
    return n


def camo(h, w):
    pal = np.array([[116, 104, 82], [72, 70, 52], [88, 66, 48], [44, 40, 34]], np.float32)
    out = np.tile(pal[0], (h, w, 1))
    for c, lim in ((1, .56), (2, .6), (3, .66)):
        out[noise(h, w, ((26, .7), (58, .3))) > lim] = pal[c]
    return out


def skin_to(a, mask, target):
    m = a[mask].mean(0)
    return np.clip(a * (np.array(target, np.float32) / m), 0, 255)


# Zonas de tela y muestra de piel en la textura de cuerpo de cada donante (u, v)
CLOTH = {
    "m017": (lambda u, v: [(u > .31) & (u < .70) & (v < .9), (u <= .31) & (v > .42) & (v < .574), (u >= .70) & (v > .42) & (v < .574)], (.04, .62, .2, .82)),
    "m003": (lambda u, v: [(u > .3) & (u < .7) & (v < .9), (u <= .3) & (v > .42) & (v < .79), (u >= .7) & (v > .42) & (v < .79)], (.03, .85, .2, .95)),
    "m012": (lambda u, v: [(u > .275) & (u < .725) & (v > .1) & (v < .9), (u <= .275) & (v > .42) & (v < .845), (u >= .725) & (v > .42) & (v < .845)], (.03, .88, .2, .96)),
    "f001": (lambda u, v: [(np.abs(u - .5) < .2) & (v < .99), (u <= .3) & (u > .215) & (v > .25) & (v < .58), (u >= .7) & (u < .785) & (v > .25) & (v < .58)], (.05, .33, .2, .48)),
    "f003": (lambda u, v: [(np.abs(u - .5) < .24) & (v < .285), (np.abs(u - .5) < .2) & (v > .53)], (.1, .36, .25, .48)),
}


def box(u, v, r):
    return (u > r[0]) & (v > r[1]) & (u < r[2]) & (v < r[3])


def sun(g, x, y, r, col):
    """Sol con cara (estampa de la 07)."""
    for i in range(16):
        a, b = i * np.pi / 8, .10 if i % 2 else .13
        r1 = r * (1.9 if i % 2 == 0 else 1.6)
        g.polygon([(x + r * 1.15 * np.cos(a - b), y + r * 1.15 * np.sin(a - b)), (x + r1 * np.cos(a), y + r1 * np.sin(a)), (x + r * 1.15 * np.cos(a + b), y + r * 1.15 * np.sin(a + b))], fill=col)
    g.ellipse([x - r, y - r, x + r, y + r], outline=col, width=max(2, int(r * .12)))
    for s in (-1, 1):
        g.arc([x + s * r * .4 - r * .25, y - r * .35, x + s * r * .4 + r * .25, y + r * .05], 200, 340, col, max(2, int(r * .1)))
        g.ellipse([x + s * r * .4 - r * .1, y - r * .2, x + s * r * .4 + r * .1, y - r * .02], fill=col)
    g.line([(x, y - r * .1), (x - r * .1, y + r * .3), (x + r * .08, y + r * .3)], fill=col, width=max(2, int(r * .09)))
    g.arc([x - r * .35, y + r * .25, x + r * .35, y + r * .65], 20, 160, col, max(2, int(r * .12)))


def body(c, t):
    a = load(t["de"] + "_body")
    n = a.shape[0]
    v, u = np.mgrid[0:n, 0:n] / n
    if t["de"] == "m017":                     # estampa, tatuaje y etiqueta: se tapan con tela o piel de al lado
        def patch(x0, y0, x1, y1, dx, dy):
            s = [int(q * n) for q in (x0, y0, x1, y1)]
            src = a[s[1] + int(dy * n):s[3] + int(dy * n), s[0] + int(dx * n):s[2] + int(dx * n)].copy()
            m = np.zeros(src.shape[:2], np.float32); e = max(4, min(m.shape) // 8); m[e:-e, e:-e] = 1
            m = np.clip(blur(m, e // 2), 0, 1)[..., None]
            a[s[1]:s[3], s[0]:s[2]] = a[s[1]:s[3], s[0]:s[2]] * (1 - m) + src * m
        patch(.36, .53, .66, .73, 0, -.42)
        patch(.50, .76, .70, .88, -.13, 0)
        patch(.06, .70, .16, .86, .07, -.06)
    parts, skin = CLOTH[t["de"]]
    parts = parts(u, v)
    out = skin_to(a, box(u, v, skin), c["piel"])
    if t["de"] == "f003":                     # tatuaje y pulseras: se copia el otro brazo
        s = (slice(int(.285 * n), int(.53 * n)), slice(0, int(.42 * n)))
        a[s] = a[:, ::-1][s].copy()
        out = skin_to(a, box(u, v, skin), c["piel"])
    if t["de"] == "f003":                    # vivos violetas del vestido original
        m = (a[..., 2] > a[..., 1] + 18) & (a[..., 0] > a[..., 1] + 18) & (a[..., 2] > a[..., 0] * .72)
        m = blur(m.astype(np.float32), 2) > .2
        out[m] = t["color"]
        if t.get("sin_munequeras"):
            out[m & (v > .285) & (v < .53)] = np.array(c["piel"], np.float32) * .97
    d = np.zeros_like(a)
    for m in parts:
        d[m] = dye(a, t["color"], t.get("contraste", 1), 60, m)[m]
    if t.get("lavado"):
        d *= (1 + t["lavado"] * (noise(n, n, ((9, .5), (60, .3), (200, .2))) - .5))[..., None]
    if t.get("rayas"):                        # camisa a rayas verticales
        s = np.sin(u * 2 * np.pi * 46)
        d = np.where((s > .1)[..., None], d * (np.array(t["rayas"]) / np.array(t["color"])), d)
    if t.get("canale"):                       # tejido acanalado
        d *= (1 + .07 * np.sign(np.sin(u * 2 * np.pi * 70)))[..., None]
    if t.get("botones"):
        d[(np.abs(u - .5) > .017) & (np.abs(u - .5) < .0195) & (v > .5) & (v < .60)] *= .8
        for y in (.53, .555, .58):
            d[np.hypot(u - .5, v - y) < .006] = (92, 72, 60)
    if t.get("lino"):
        d *= (1 + .10 * (rng.random((n, 1)) - .5) + .10 * (rng.random((1, n)) - .5))[..., None]
    if t.get("tiras"):                        # tres tiras a lo largo de la manga
        for u0 in (.15, .85):
            for k in (-.02, 0, .02):
                d[(np.abs(u - u0 - k) < .0045) & (v > .42) & (v < .574)] = 238
    if t.get("escudo"):                       # escudo simple, sin emblema de club
        x, y = np.abs(u - .565) / .026, (v - .60) / .034
        sh = (np.abs(y) < 1) & (x < np.where(y > .1, np.sqrt(np.clip(1 - ((y - .1) / .9) ** 2, 0, 1)), 1))
        d[sh] = t["escudo"][0]
        d[sh & (np.abs(u - .565 - (v - .60) * .7) < .006)] = t["escudo"][1]
    if t.get("logo"):                         # logo en el pecho: la bandera de la 18 o el nombre de la 19 (decisión 65)
        im = Image.new("RGBA", (440, 130)); g = ImageDraw.Draw(im)
        if t["logo"] == "bandera":
            g.rectangle([0, 5, 440, 125], fill=(236, 236, 234, 255))
            g.rectangle([130, 18, 310, 112], fill=(24, 34, 74, 255))
            g.rectangle([130, 38, 220, 92], fill=(240, 240, 238, 255)); g.rectangle([220, 38, 310, 92], fill=(206, 36, 46, 255))
        else:
            for i in range(9):
                x, y = 40 + (i % 3 - i // 3) * 13, 34 + (i % 3 + i // 3) * 13
                g.polygon([(x, y - 11), (x + 11, y), (x, y + 11), (x - 11, y)], fill=(240, 234, 234, 255))
            g.text((92, 64), t["logo"], (240, 234, 234, 255), ImageFont.truetype("georgiab.ttf", 72), "lm")
        w, h = int(.17 * n), int(.05 * n)
        im = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
        x, y = n // 2 - w // 2, int(t.get("logo_y", .60) * n) - h // 2
        k = im[..., 3:] / 255 * .95
        d[y:y + h, x:x + w] = d[y:y + h, x:x + w] * (1 - k) + im[..., :3] * k
    if t.get("estampa"):
        im = Image.fromarray(np.zeros((n, n), np.uint8)); g = ImageDraw.Draw(im)
        if t["estampa"] == "sol":
            sun(g, .5 * n, .60 * n, .05 * n, 255)
        else:                                 # letras puntiagudas abstractas, no se leen
            y0 = .62
            for i in range(-5, 6):
                x, h = .5 + i * .02, .022 + .012 * (abs(i) in (0, 2, 5))
                g.line([(int((x + rng.uniform(-.006, .006)) * n), int((y0 - h) * n)), (int(x * n), int(y0 * n)), (int((x + rng.uniform(-.008, .008)) * n), int((y0 + h) * n))], 255, 5)
                g.line([(int((x - .011) * n), int((y0 + rng.uniform(-.014, .014)) * n)), (int((x + .011) * n), int((y0 + rng.uniform(-.014, .014)) * n))], 255, 4)
            for s in (-1, 1):
                g.polygon([(int((.5 + s * .10) * n), int((y0 - .005) * n)), (int((.5 + s * .145) * n), int((y0 - .02) * n)), (int((.5 + s * .10) * n), int((y0 + .008) * n))], 255)
        k = (np.asarray(im.filter(ImageFilter.GaussianBlur(.8))) / 255.0 * .9)[..., None]
        d = d * (1 - k) + np.array([205, 206, 210]) * k
    for m in parts:
        out[m] = d[m]
    if t.get("escote"):                       # musculosa: piel alrededor del cuello
        k = np.clip((1 - np.hypot((u - .5) / .105, (v - .475) / .115)) * 14, 0, 1)[..., None]
        out = out * (1 - k) + np.array(c["piel"], np.float32) * .97 * k
    if t.get("abierto"):                      # dos botones abiertos
        k = np.clip((1 - (np.abs(u - .5) / np.clip(.045 * (1 - (v - .52) / .14), .001, 1))) * 5, 0, 1) * (v > .5) * (v < .66)
        out = out * (1 - k[..., None]) + np.array(c["piel"], np.float32) * .93 * k[..., None]
    if t.get("cierre"):                       # medio cierre abierto: asoma la camisa a cuadritos
        e = .034 * (1 - (v - .47) / .13)
        q = (np.abs(u - .5) < e) & (v > .44) & (v < .60)
        sq = np.where(((u * 130) % 1 < .3) | ((v * 130) % 1 < .3), .62, 1.0)
        out[q] = (np.array([226, 220, 208], np.float32) * sq[..., None])[q]
        out[(np.abs(np.abs(u - .5) - e) < .003) & (v > .44) & (v < .60)] = np.array(t["color"]) * .55
        out[(np.abs(u - .5) < .004) & (v > .60) & (v < .618)] = (176, 128, 74)
    if c.get("tatuaje") and t is c["torso"]:  # trazos abstractos en el antebrazo
        im = Image.fromarray(np.zeros((n, n), np.uint8)); g = ImageDraw.Draw(im)
        for x0, y0 in ((.07, .62), (.13, .66), (.09, .72), (.15, .75), (.06, .78)):
            pts, q = [(x0, y0)], rng.random() * 6
            for _ in range(5):
                q += rng.uniform(-1.5, 1.5)
                pts.append((pts[-1][0] + .017 * np.cos(q), pts[-1][1] + .017 * np.sin(q)))
            g.line([(int(x * n), int(y * n)) for x, y in pts], 255, 7, "curve")
            g.polygon([(int((x0 + dx) * n), int((y0 + dy) * n)) for dx, dy in ((0, -.02), (.007, 0), (0, .02), (-.007, 0))], 255)
        k = (np.asarray(im.filter(ImageFilter.GaussianBlur(1.2))) / 255.0 * .55)[..., None]
        out = out * (1 - k) + np.array([52, 54, 58]) * k
    return out


def head(c):
    a = load(c["cabeza"] + "_head")
    n = a.shape[0]
    v, u = np.mgrid[0:n, 0:n] / n
    face = (np.abs(u - .5) < .1) & (v > .22) & (v < .27) | (np.abs(u - .5) < .15) & (v > .58) & (v < .61)
    if c["cabeza"][0] == "f":
        face = (np.abs(u - .5) < .09) & (v > .37) & (v < .4) | (np.abs(u - .5) < .15) & (v > .56) & (v < .62)
    eye = ((u < .17) & (v > .6)) | ((u < .37) & (v > .82))
    y0 = lum(a)
    out = np.where(eye[..., None], a, skin_to(a, face, c["piel"]))
    p = c.get("pelo", {})
    if c["cabeza"] == "f001":                 # rubia: el pelo se separa por forma, no por brillo
        out_face = np.hypot((u - .5) / (.215 + .03 * (v > .25)), (v - .37) / .245) > 1
        hair = np.clip(blur((out_face & (v < .43) & ~((np.abs(u - .245) < .035) & (v > .3)) & ~((np.abs(u - .765) < .035) & (v > .3)) | (u > .47) & (v > .60 + .52 * (1 - u))).astype(np.float32), 8), 0, 1)
        ref = 150.0
    else:
        hair = np.clip((95 - y0) / 45, 0, 1) * ((np.hypot((u - .5) / .17, (v - .34) / .17) > 1) | (v < .19)) * (v < .62)
        ref = 42.0
    if "rapado" in p:                         # la sombra bajo la pera y las orejas no son pelo
        hair = hair * (1 - np.clip((.25 - np.abs(u - .5)) / .02, 0, 1) * np.clip((v - .37) / .03, 0, 1))
        hair = hair * (1 - np.clip(1.6 - 1.6 * np.hypot((np.abs(u - .5) - .255) / .045, (v - .365) / .075), 0, 1))
    hair = np.where(eye, 0, hair)[..., None]
    tint = a if "color" not in p else np.clip((y0[..., None] / ref) ** .7 * np.array(p["color"], np.float32), 0, 255)
    if "rapado" in p:                         # pelo al ras: se ve el cuero cabelludo
        tint = np.array(p.get("color", [40, 32, 28]), np.float32) * (.86 + .28 * noise(n, n, ((400, 1),)))[..., None] * .72 + np.array(c["piel"], np.float32) * .28
    out = out * (1 - hair) + tint * hair
    b = c.get("barba", 0)
    if b:                                     # barba corta: mandíbula, mentón y bigote
        dx, dy = np.abs(u - .5), v - .415
        jaw = np.clip((v - (.36 + .03 * (dx < .06))) / .05, 0, 1) * np.clip((.545 - .35 * dx - v) / .035, 0, 1) * np.clip((.21 - dx) / .03, 0, 1)
        if c.get("bigote"):
            jaw = jaw * .45 + np.clip((.07 - dx) / .03, 0, 1) * np.clip(1 - np.abs(v - .387 - dx * .15) / .017, 0, 1) * 1.1
        lips = np.clip(1 - ((dx / .05) ** 2 + (dy / .022) ** 2), 0, 1) ** .4
        k = np.clip(jaw, 0, 1.2) * (1 - lips) * b * (.7 + .5 * noise(n, n, ((300, .6), (90, .4))))
        k = np.clip(blur(k.astype(np.float32), 2), 0, .92)[..., None]
        out = out * (1 - k) + np.array(c.get("barba_color", [34, 25, 20]), np.float32) * k
    if c.get("afeitado"):                     # tapa la barba de la cabeza original
        dx = np.abs(u - .5)
        k = np.clip((v - .365) / .03, 0, 1) * np.clip((.56 - .35 * dx - v) / .03, 0, 1) * np.clip((.23 - dx) / .03, 0, 1) * (1 - np.clip(1.3 - ((dx / .055) ** 2 + ((v - .415) / .026) ** 2), 0, 1))
        k = (blur(k.astype(np.float32), 6) * c["afeitado"])[..., None]
        y = lum(out)
        out = out * (1 - k) + np.array(c["piel"], np.float32) * np.clip(y / (blur(y, 14) + 1), .8, 1.2)[..., None] * .93 * k
    if c.get("canas"):
        m = (np.hypot((u - .5) / .26, (v - .45) / .13) < 1) & (v > .37) & (y0 < 120)
        out[m] = out[m] * .75 + 34
    return out


SHOES = {"gris": [150, 155, 164], "blanco": [226, 226, 224], "crema": [222, 212, 190], "negro": [40, 40, 43], "oliva": [118, 110, 82], "camel": [186, 142, 92], "marron": [128, 80, 48], "grafito": [72, 74, 80], "rojo": [186, 40, 46], "turquesa": [40, 158, 156]}


def shoes(c):
    s = c["calzado"]
    a = load(s["de"] + "_body", (1024, 512), SHOE)
    y = lum(a)
    if s["estilo"] == "blanco_negro":         # paneles oscuros, puntera y suela claras
        g = np.repeat(y[..., None], 3, 2)
        k = blur(np.clip((y - 70) / 50, 0, 1) * np.clip((165 - y) / 25, 0, 1), 3)[..., None] * .82
        return np.clip(g * 1.1, 0, 255) * (1 - k) + np.array([26, 27, 32]) * k
    ref = {"m024": 195, "m006": 175, "m012": 48, "m003": 70, "m017": 60}[s["de"]]
    col = np.tile(np.array(SHOES[s["estilo"]], np.float32), (512, 1024, 1))
    if s.get("estilo2"):                      # una zapatilla de cada color
        col[:, 512:] = SHOES[s["estilo2"]]
    return np.clip(np.clip(y / ref, .25, 1.35)[..., None] ** .7 * col, 0, 250)


def low(c):
    t = c["abajo"]
    if t["de"][0] == "f":
        a = load(t["de"] + "_body", (1024, 512), (0, .56, 1, 1))
    else:
        a = load(t["de"] + "_body", (1024, 512), LOW)
    if t.get("tela") == "camuflado":
        y = lum(a) + 4
        k = np.clip(y / (blur(y, 40) + 1), .5, 1.5) ** t["contraste"]
        return np.clip(camo(512, 1024) * k[..., None], 0, 255)
    d = dye(a, t["color"], t["contraste"], 90)
    if t.get("vivo"):                         # vivo blanco en el costado
        v, u = np.mgrid[0:512, 0:1024] / np.array([512, 1024])[:, None, None]
        d[(np.abs(np.abs(u - .5) - .35) < .004) & (v > .02)] = 215
    if t.get("gastado"):
        v, u = np.mgrid[0:512, 0:1024] / np.array([512, 1024])[:, None, None]
        for u0 in (.15, .85):
            d *= (1 + t["gastado"] * np.exp(-((u - u0) / .06) ** 2 - ((v - .45) / .3) ** 2))[..., None]
    return np.clip(d, 0, 255)


def cap(g):
    """u = vuelta (0.5 = frente de la gorra), v = de arriba (0) al borde (1)."""
    n = 512
    v, u = np.mgrid[0:n, 0:n] / n
    f = np.abs(u - .5) < .17
    a = np.where(f[..., None], np.array(g["frente"], np.float32), np.array(g["atras"], np.float32))
    if g["frente"] != g["atras"]:
        a[(~f) & ((np.indices((n, n)).sum(0) % 8) < 3)] *= .72         # red de la parte de atrás
    for s in (.5, .33, .67, .17, .83, .0):
        a[np.abs(u - s) < .004] *= .8
    a[v > .93] *= .82
    if g.get("parche"):
        m = (np.abs(u - .5) < .085) & (v > .5) & (v < .84)
        a[m] = g["parche"]
        a[m & ((np.abs(np.abs(u - .5) - .077) < .003) | (np.abs(np.abs(v - .67) - .155) < .008))] = 235
        for y0, w in ((.60, .055), (.67, .062), (.74, .045)):           # renglones, sin marca
            a[(np.abs(v - y0) < .018) & (np.abs(u - .5) < w) & ((u * 90) % 1 < .72)] = 238
    return a * (1 + .1 * (noise(n, n, ((160, 1),)) - .5))[..., None]


SWATCH = ["visera", "cadena", "negro", "blanco", "lunar", "cuello", "lente", "metal"]


def plain(c):
    """Ocho colores lisos en columnas, en el orden de SWATCH."""
    a = np.zeros((512, 512, 3), np.float32)
    col = {"visera": c.get("gorra", {}).get("visera_color", [40, 40, 40]), "cadena": c.get("cadena", [190, 190, 190]), "negro": [24, 24, 26], "blanco": [226, 226, 223],
           "lunar": [int(q * .55) for q in c["piel"]], "cuello": c.get("cuello_color", c["torso"]["color"]), "lente": [16, 17, 20], "metal": c.get("cartera", [176, 172, 160])}
    for i, k in enumerate(SWATCH):
        a[:, i * 64:(i + 1) * 64] = col[k]
    a[:, 64:128] *= (.72 + .45 * (np.indices((512, 64))[0] % 64 < 34))[..., None]     # eslabones
    return np.clip(a, 0, 255)


def strands(col, n=512, tips=None):
    """Mechones para el pelo modelado: u = a lo ancho, v = de arriba a abajo."""
    u = np.arange(n) / n
    s = sum(g * np.interp(u * f % f, np.arange(f + 1), rng.random(f + 1)) for f, g in ((14, .35), (50, .35), (170, .3)))
    k = .62 + .75 * s[None, :] * (1 + .12 * np.sin(np.arange(n) / n * 9)[:, None])
    c = np.array(col, np.float32)[None, None]
    if tips:                                  # raíz oscura y puntas claras
        q = np.clip(np.linspace(-.1, 1.5, n)[:, None] + .5 * (s[None, :] - .5), 0, 1)[..., None]
        c = c * (1 - q) + np.array(tips, np.float32) * q
    return np.clip(k[..., None] * c, 0, 255)


def fabric(t, n=512):
    """Tela suelta (pollera, cintura, top): mezclilla del jean teñida o tela lisa con pliegues suaves."""
    if t.get("jean"):
        a = dye(load("m017_body", n, (.02, .06, .27, .4)), t["color"], .8, 70)
        v, u = np.mgrid[0:n, 0:n] / n
        for m in (np.abs(v - .955) < .006, np.abs(v - .07) < .006, (np.abs(u - .985) < .006), (np.abs(u - .62) < .005) & (v < .3)):
            a[m] = a[m] * .4 + np.array([120, 104, 84]) * .6         # costuras
        a[:, n // 2:] = a[:, :n // 2][:, ::-1]                       # simétrica: sin salto atrás ni adelante
        return a
    a = np.clip((.93 + .14 * noise(n, n, ((6, .6), (24, .4))))[..., None] * np.array(t["color"], np.float32), 0, 255)
    v, u = np.mgrid[0:n, 0:n] / n
    if t.get("canale"):
        a *= (1 + .06 * np.sign(np.sin(u * 2 * np.pi * 64)))[..., None]
    if t.get("estampa") == "albiceleste":     # bastones, escudo simple y marca
        a = np.where((np.cos((u - .5) * 2 * np.pi * 5) > 0)[..., None], a * np.array([.46, .74, .95], np.float32), a)
        x, y = (u - .583) / .026, (v - .34) / .062
        sh = (np.abs(y) < 1) & (np.abs(x) < np.where(y > .1, np.sqrt(np.clip(1 - ((y - .1) / .9) ** 2, 0, 1)), 1))
        a[sh] = (196, 160, 74); a[sh & (np.abs(x) < .6) & (np.abs(y) < .6)] = (236, 238, 240); a[sh & (np.abs(x) < .22) & (np.abs(y) < .6)] = (110, 172, 222)
        for i in range(3):
            a[(np.abs(u - .405 - i * .013 - (v - .32) * .12) < .004) & (v < .345) & (v > .33 - i * .018)] = (26, 32, 56)
    if t.get("estampa") == "sol":             # el cuadro da toda la vuelta: la estampa va angosta
        im = Image.new("L", (400, 400)); sun(ImageDraw.Draw(im), 200, 200, 95, 255)
        k = np.zeros((n, n), np.float32)
        k[int(n * .30):int(n * .30) + 236, n // 2 - 50:n // 2 + 50] = np.asarray(im.resize((100, 236), Image.LANCZOS)) / 255 * .9
        a = a * (1 - k[..., None]) + np.array([205, 206, 210]) * k[..., None]
    return a


def paint(c):
    big = Image.new("RGB", (3072, 2048))
    put = lambda a, x, y: big.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x, y))
    put(body(c, c["torso"]), 0, 0); put(head(c), 1024, 0); put(shoes(c), 0, 1024); put(low(c), 1024, 1024)
    if c.get("gorra"):
        put(cap(c["gorra"]), 0, 1536)
    if c.get("paleta"):                       # colores lisos sueltos (ver _pal en build_vecinos.gd)
        pal = np.zeros((512, 512, 3), np.float32)
        for i, q in enumerate(c["paleta"]):
            pal[:, i * 64:(i + 1) * 64] = q
        put(pal, 0, 1536)
    sk = load("m017_body", 512, (.03, .60, .2, .68)); sk = sk * (np.array(c["piel"], np.float32) * .97 / sk.mean((0, 1)))
    if c.get("tatuaje_piernas"):              # flores y hojas en el muslo
        im = Image.new("L", (512, 512)); g = ImageDraw.Draw(im)
        for x, y, r in ((420, 60, 26), (380, 100, 18), (430, 130, 20), (395, 165, 15)):
            for i in range(5):
                q = i * 2 * np.pi / 5
                g.ellipse([x + r * .6 * np.cos(q) - r * .45, y + r * .6 * np.sin(q) - r * .45, x + r * .6 * np.cos(q) + r * .45, y + r * .6 * np.sin(q) + r * .45], outline=255, width=4)
        g.line([(420, 60), (380, 100), (430, 130), (395, 165), (410, 200)], 255, 4, "curve")
        k = np.asarray(im.filter(ImageFilter.GaussianBlur(1)))[..., None] / 255 * .65
        sk = sk * (1 - k) + 48 * k
    put(sk, 512, 1536)
    v, u = np.mgrid[0:512, 0:512] / 512
    put(np.repeat((232 - 22 * (np.sin(u * 2 * np.pi * 44) > .3))[..., None], 3, 2), 1024, 1536)
    put(plain(c), 1536, 1536)
    if c.get("debajo"):
        put(body(c, c["debajo"]), 2048, 0)
    put(strands(c.get("pelo", {}).get("mechones", c.get("pelo", {}).get("color", [40, 32, 28])), tips=c.get("pelo", {}).get("puntas")), 2048, 1024)
    for i, k in enumerate(("tela", "tela2")):
        if c.get(k):
            put(fabric(c[k]), 2560, 1024 + 512 * i)
    return big.resize((1536, 1024), Image.LANCZOS)


def merge(a, b):
    return {**a, **{k: merge(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v for k, v in b.items()}}


if __name__ == "__main__":
    data = json.loads((Path(__file__).parent / "vecinos.json").read_text(encoding="utf-8"))
    for k, c in data.items():
        if k == "nota" or (len(sys.argv) > 3 and k not in sys.argv[3:]):
            continue
        c = merge(data[c["variante_de"]], c) if "variante_de" in c else c
        c = {q: w for q, w in c.items() if w is not None}
        paint(c).save(OUT / f"{k}.png")
        p = c.get("pelo", {})
        if p.get("tarjetas"):
            im = Image.open(SRC / f"{c['cabeza']}_opacity_color.tga").convert("RGBA").resize((512, 512), Image.LANCZOS)
            if "color" in p:
                a = np.asarray(im).astype(np.float32); y = lum(a[..., :3])
                ref = max(12.0, float(y[a[..., 3] > 128].mean()))
                a = np.dstack([np.clip(np.clip(y / ref, .3, 2.2)[..., None] ** .7 * np.array(p["color"], np.float32), 0, 255), a[..., 3]])
                im = Image.fromarray(a.astype(np.uint8), "RGBA")
            im.save(OUT / f"{k}_pelo.png")
        print(k, "ok")
