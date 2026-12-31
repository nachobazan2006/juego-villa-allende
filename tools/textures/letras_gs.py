"""Letras corpóreas de Goycoechea Sur (decisión 95): contorno y cara triangulada de cada texto -> tools/osm/letras_gs.json.

Se corre a mano cuando cambia un texto; build.py sólo lee el json, así no necesita las fuentes. Medidas en milésimas del alto de mayúscula,
con el origen en el centro (ancho del dibujo, mitad de la mayúscula) e y hacia arriba.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import shapely
from PIL import Image, ImageDraw, ImageFont
from shapely.affinity import affine_transform, rotate, scale, translate
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.ops import unary_union

OUT = Path(__file__).resolve().parents[1] / "osm" / "letras_gs.json"
FONTS = "C:/Windows/Fonts/"
PX = 200                                                   # alto de mayúscula en píxeles al calcar la letra


def letra(c: str, ft, cap: float, tol: float) -> Polygon | MultiPolygon:
    """Contorno de una letra con la línea de base en y = 0 y mayúscula de alto 1."""
    w = int(ft.getlength(c)) + 2 * PX
    im = Image.new("L", (w, 4 * PX))
    ImageDraw.Draw(im).text((PX, 2.5 * PX), c, font=ft, fill=255, anchor="ls")
    a = np.array(im) > 127
    rows = []
    for y in np.flatnonzero(a.any(axis=1)):
        d = np.flatnonzero(np.diff(np.r_[0, a[y].astype(int), 0]))
        rows += [box(x0, y, x1, y + 1) for x0, x1 in zip(d[::2], d[1::2])]
    g = unary_union(rows).simplify(tol * cap)
    return affine_transform(g, [1 / cap, 0, 0, -1 / cap, -PX / cap, 2.5 * PX / cap])


def texto(s: str, fuente: str, sep: float = 0.0, chicas: float = 1.0, ancho: float = 1.0, tol: float = 0.009) -> list:
    """[(letra, x del centro)] con la línea de base en y = -0,5. chicas = alto de lo que sigue a la primera letra (versalitas)."""
    ft = ImageFont.truetype(FONTS + fuente, PX)
    b = ft.getbbox("H", anchor="ls")
    cap = float(b[3] - b[1])
    out, x = [], 0.0
    for i, c in enumerate(s):
        k = chicas if i else 1.0
        adv = (ft.getlength(c) / cap * k + sep) * ancho
        if c != " ":
            g = translate(scale(letra(c, ft, cap, tol), k * ancho, k, origin=(0, 0)), x, -0.5)
            out.append((g, x + adv / 2 - sep * ancho / 2))
        x += adv
    return out


def junto(ls: list):
    g = unary_union([p[0] for p in ls])
    x0, _, x1, _ = g.bounds
    return translate(g, -(x0 + x1) / 2, 0)


def curva(ls: list, cap: float, a: float, b: float, paso: float):
    """Letras apoyadas sobre la elipse de semiejes a, b (metros): cada una derecha según la normal. paso = largo del texto / ancho natural."""
    x0, x1 = ls[0][0].bounds[0], ls[-1][0].bounds[2]
    t = np.radians(np.linspace(180, 0, 721))
    ex, ey = a * np.cos(t), b * np.sin(t)
    s = np.r_[0, np.cumsum(np.hypot(np.diff(ex), np.diff(ey)))]
    out = []
    for g, cx in ls:
        d = s[-1] / 2 + (cx - (x0 + x1) / 2) * cap * paso
        u = np.interp(d, s, t)
        nx, ny = math.cos(u) / a, math.sin(u) / b
        g = rotate(scale(translate(g, -cx, 0), cap, cap, origin=(0, 0)), math.degrees(math.atan2(ny, nx)) - 90, origin=(0, 0))
        out.append(translate(g, a * math.cos(u), b * math.sin(u)))
    return unary_union(out)


def pieza(g) -> dict:
    q = [shapely.set_precision(p, 0.001) for p in getattr(g, "geoms", [g])]
    q = [shapely.geometry.polygon.orient(r) for p in q for r in getattr(p, "geoms", [p]) if r.area > 1e-5]
    cara, bordes = [], []
    n = lambda c: [round(v * 1000) for p in c for v in p[:2]]
    for p in q:
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            cara += n(shapely.geometry.polygon.orient(t).exterior.coords[:3])
        bordes += [n(r.coords[:-1]) for r in (p.exterior, *p.interiors)]
    x0, y0, x1, y1 = g.bounds
    return {"caja": [round(v, 3) for v in (x0, y0, x1, y1)], "cara": cara, "bordes": bordes}


def _k_de_kapa():
    """La K del logo en centímetros del cartel (y hacia abajo): barra amarilla aparte."""
    f = lambda pts: Polygon([(x / 100, -y / 100) for x, y in pts])
    return f([(62, 26), (122, 26), (122, 137), (62, 137)]), unary_union([
        f([(62, 153), (122, 153), (122, 266), (62, 266)]), f([(196, 26), (263, 26), (209, 142), (272, 266), (202, 266), (136, 142)])])


def _logo_canete():
    """Aro abierto con la V adentro."""
    t = [math.radians(a) for a in range(52, 309, 16)]
    aro = Polygon([(1.02 * math.cos(a), 1.02 * math.sin(a)) for a in t] + [(0.80 * math.cos(a), 0.80 * math.sin(a)) for a in reversed(t)])
    v = scale(junto(texto("V", "GARABD.TTF")), 1.05, 1.15, origin=(0, 0))
    return unary_union([aro, translate(v, 0.12, 0.0)])


def _arco_motel() -> tuple:
    """Logo de El Motel en metros: arco abierto a la derecha con las puntas enruladas y la flecha acostada."""
    t = [math.radians(a) for a in range(52, 309, 8)]
    g = lambda a: 0.10 + 0.13 * abs(math.sin((math.degrees(a) - 52) / 256 * math.pi))                  # más gordo en el lomo
    aro = Polygon([(0.62 * math.cos(a), 0.70 * math.sin(a)) for a in t] + [((0.62 - g(a) * 1.25) * math.cos(a), (0.70 - g(a) * 1.25) * math.sin(a)) for a in reversed(t)])
    puntas = [shapely.Point(0.40, s * 0.47).buffer(0.13, 5) for s in (1, -1)]
    flecha = unary_union([box(-1.0, -0.055, 0.78, 0.055), Polygon([(-1.28, 0), (-1.02, 0.12), (-0.94, 0.05), (-0.94, -0.05), (-1.02, -0.12)]),
                          Polygon([(0.62, 0), (0.78, 0.17), (1.22, 0.17), (1.10, 0.085), (1.22, 0), (1.10, -0.085), (1.22, -0.17), (0.78, -0.17)])])
    return unary_union([aro, *puntas]), flecha


def main() -> None:
    arco, flecha = _arco_motel()
    amarilla, blanca = _k_de_kapa()
    ls, x = [], 0.0
    for palabra, primera in (("CONSTRUCCION", 1.0), ("EN", 0.8), ("SECO", 0.8)):          # versalitas: sólo la primera C es alta
        t = texto(palabra, "ARIALNB.TTF", 0.03, 0.8) if primera == 1.0 else [(scale(g, 0.8, 0.8, origin=(0, -0.5)), c * 0.8) for g, c in texto(palabra, "ARIALNB.TTF", 0.03)]
        ls += [(translate(g, x, 0), c + x) for g, c in t]
        x = ls[-1][0].bounds[2] + 0.42
    d = {
        "marina": junto(texto("Marina I", "cambriaz.ttf", 0.03)),
        "akrova": junto(texto("AKROVA", "GOTHICB.TTF", 0.05)),
        "akrova_2": junto(texto("ACADEMIA DE GIMNASIA", "GOTHICB.TTF", 0.10, tol=0.014)),
        "mf": junto(texto("MF", "PERB____.TTF", 0.05)),
        "mf_2": junto(ls),
        "canete_logo": _logo_canete(),
        "canete_1": junto(texto("VIDRIOS", "GARABD.TTF", 0.0)),
        "canete_2": junto(texto("CAÑETE", "GARABD.TTF", 0.0, tol=0.014)),
        "kapa_barra": amarilla, "kapa_k": blanca,
        "kapa_apa": junto(texto("APA", "GOTHICB.TTF", 0.0)),
        "complejo": junto(texto("COMPLEJO", "GOTHICB.TTF", 0.10)),
        "motel_letras": junto(texto("El Motel", "BAUHS93.TTF", 0.04)),
        "motel_arco": arco, "motel_arco_borde": arco.buffer(0.045, 2), "motel_flecha": flecha, "motel_flecha_borde": flecha.buffer(0.04, 2),
        # en metros, con el centro del arco como origen
        "predio_1": curva(texto("PREDIO DEPORTIVO", "GOTHICB.TTF", 0.10, tol=0.014), 0.25, 2.45 + 0.65 * 0.70, 1.55 + 0.55 * 0.70, 1.5),
        "predio_2": curva(texto("Agencia Córdoba Deportes", "GOTHICB.TTF", 0.12, tol=0.018), 0.17, 2.45 + 0.65 * 0.26, 1.55 + 0.55 * 0.26, 1.35),
    }
    out = {k: pieza(g) for k, g in d.items()}
    OUT.write_text(json.dumps(out, separators=(",", ":")).replace('},"', '},\n"') + "\n", encoding="utf-8", newline="\r\n")
    for k, v in out.items():
        print(k, v["caja"], len(v["cara"]) // 6 + 2 * sum(len(b) // 2 for b in v["bordes"]), "triángulos")


if __name__ == "__main__":
    main()
