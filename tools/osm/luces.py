"""Mapa de luz nocturna: todas las luces del mapa pintadas en una sola imagen vista desde arriba (decisión 66).

Lee las celdas ya armadas y junta faroles, piezas "luz", surtidores y frentes de locales. Escribe luz.dat (un PNG con otro nombre
para que Godot no lo importe): RGB = raíz de la mitad de la luz, A = altura de la fuente / 25 m. 1 píxel = PASO metros.
El dibujo lo hace Meshes (sombreador) y las fuentes sueltas ("luces" de zone.json) las usa DayNight para gente y autos.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PASO = 1.0
ALTO = 25.0
FAROL = ("#ffdb66", 19.0, 1.05, 6.7)          # sodio (más naranja, el asfalto queda violeta), radio, fuerza, altura
KIND_SHOP = {"retail", "commercial", "supermarket", "shop", "kiosk", "local"}


def rgb(h: str) -> np.ndarray:
    """Color #rrggbb a lineal."""
    c = np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])
    return c ** 2.2


def fuentes(cells: list[dict]) -> list[tuple]:
    """[(x, z, y, radio, color, fuerza, halo, hasta qué altura alumbra)] en coordenadas del juego."""
    out = []
    for c in cells:
        cx, cz = c["center"]
        t = c["trees"].get("lamp", []) if isinstance(c["trees"], dict) else []
        for i in range(0, len(t) - 1, 2):
            out.append((t[i] + cx, t[i + 1] + cz, FAROL[3], FAROL[1], FAROL[0], FAROL[2], 0.0, FAROL[3]))
        t = c["trees"].get("farol", []) if isinstance(c["trees"], dict) else []
        for a, i in zip(c.get("calle", {}).get("giro", []), range(0, len(t) - 1, 2)):       # poste de barrio: el foco cae sobre la calle
            out.append((t[i] + cx + math.cos(a) * 1.7, t[i + 1] + cz + math.sin(a) * 1.7, 6.2, FAROL[1] + 2.0, FAROL[0], FAROL[2] * 1.1, 0.0, 6.2))
        for p in c["props"]:
            if p["type"] != "piezas":
                continue
            yaw = p.get("yaw", 0.0)
            f = (math.cos(yaw), math.sin(yaw))
            for v in p["p"]:
                if v[0] == "luz":
                    x, y, z = v[1]
                    out.append((cx + p["pos"][0] + f[1] * x + f[0] * z, cz + p["pos"][1] - f[0] * x + f[1] * z, y, v[2], v[3], v[4], v[5], v[6] if len(v) > 6 else y))
                elif v[0] == "techo" and v[2] > 3.4:                # techos de surtidores armados con piezas
                    sx, sz = [q[0] for q in v[1]], [q[1] for q in v[1]]
                    x, z, r = (min(sx) + max(sx)) / 2, (min(sz) + max(sz)) / 2, max(max(sx) - min(sx), max(sz) - min(sz)) / 2
                    if r > 3:
                        out.append((cx + p["pos"][0] + f[1] * x + f[0] * z, cz + p["pos"][1] - f[0] * x + f[1] * z, v[2] - 0.2, r + 9, "#f4f8ff", 1.3, 0.0, v[2] + 1.0))
    return out


def pintar(cells: list[dict], cell_m: float) -> tuple[dict, bytes, list]:
    """-> (caja {x, z, w, h}, bytes del PNG, fuentes)."""
    xs, zs = [c["center"][0] for c in cells], [c["center"][1] for c in cells]
    x0, z0 = min(xs) - cell_m / 2, min(zs) - cell_m / 2
    w, h = int((max(xs) + cell_m / 2 - x0) / PASO), int((max(zs) + cell_m / 2 - z0) / PASO)
    luz = np.zeros((h, w, 3), np.float32)
    alto, peso = np.full((h, w), 6.0, np.float32), np.zeros((h, w), np.float32)
    src = fuentes(cells)
    for x, z, _, r, col, k, _, y in src:
        i, j, n = (x - x0) / PASO - 0.5, (z - z0) / PASO - 0.5, int(r / PASO) + 1
        a0, a1, b0, b1 = max(0, int(i) - n), min(w, int(i) + n + 2), max(0, int(j) - n), min(h, int(j) + n + 2)
        if a0 >= a1 or b0 >= b1:
            continue
        gx, gy = np.meshgrid(np.arange(a0, a1) - i, np.arange(b0, b1) - j)
        f = np.clip(1.0 - (gx * gx + gy * gy) * (PASO / r) ** 2, 0.0, 1.0) ** 2 * k
        luz[b0:b1, a0:a1] += f[:, :, None] * rgb(col)
        m = f > peso[b0:b1, a0:a1]
        peso[b0:b1, a0:a1][m] = f[m]
        alto[b0:b1, a0:a1][m] = y
    # frentes de locales y techos de surtidores: resplandor alrededor de la huella
    for kind, col, k, soft, grow in (("shop", "#ffe2b0", 0.7, 2.6, 2), ("fuel", "#f4f8ff", 1.5, 3.0, 4)):
        im = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(im)
        for c in cells:
            for b in c["buildings"]:
                fuel = bool(b.get("fuel"))
                shop = not fuel and (b.get("facade") or b.get("kind") in KIND_SHOP)
                if (fuel and kind == "fuel") or (shop and kind == "shop"):
                    q = [((b["ring"][i] + c["center"][0] - x0) / PASO, (b["ring"][i + 1] + c["center"][1] - z0) / PASO) for i in range(0, len(b["ring"]) - 1, 2)]
                    if len(q) > 2:
                        d.polygon(q, fill=255)
        im = im.filter(ImageFilter.MaxFilter(grow * 2 + 1)).filter(ImageFilter.GaussianBlur(soft / PASO))
        f = np.asarray(im, np.float32) / 255.0 * k
        luz += f[:, :, None] * rgb(col)
        m = f > peso
        alto[m] = 5.0 if kind == "fuel" else 3.6
        peso = np.maximum(peso, f)
    px = np.empty((h, w, 4), np.uint8)
    px[:, :, :3] = np.sqrt(np.clip(luz / 2.0, 0, 1)) * 255 + 0.5
    # la altura se suaviza para que no se marquen los bordes entre una fuente y otra
    al = Image.fromarray(np.clip(alto / ALTO * 255, 1, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
    px[:, :, 3] = np.maximum(np.asarray(al), 1)
    import io
    buf = io.BytesIO()
    Image.fromarray(px, "RGBA").save(buf, "PNG", compress_level=6)
    return {"x": x0, "z": z0, "w": w * PASO, "h": h * PASO}, buf.getvalue(), src


def extras(path: Path) -> list[dict]:
    """luces.json (a mano): fuentes sueltas como un objeto "piezas" por celda de 40 m."""
    if not path.exists():
        return []
    out = {}
    for g in json.loads(path.read_text(encoding="utf-8"))["grupos"]:
        for x, z in g["p"]:
            key = (math.floor(x / 40), math.floor(z / 40))
            o = out.setdefault(key, {"type": "piezas", "pos": [key[0] * 40 + 20.0, key[1] * 40 + 20.0], "yaw": math.pi / 2, "p": []})
            o["p"].append(["luz", [round(x - o["pos"][0], 2), g["y"], round(z - o["pos"][1], 2)], g["radio"], g["color"], g["fuerza"], g["halo"]])
            if g.get("torre"):                                  # poste alto con dos reflectores
                a, b = o["p"][-1][1][0], o["p"][-1][1][2]
                o["p"] += [["cil", [a, 0, b], 0.17, g["y"], "#c9cdd1", "metal"], ["caja", [a, g["y"] - 0.3, b], [2.2, 0.12, 0.12], "#c9cdd1", "metal"],
                           ["choca", [a, 1.5, b], [0.4, 3.0, 0.4]]]
                for s in (-0.75, 0.75):
                    o["p"] += [["caja", [a + s, g["y"] + 0.05, b], [0.62, 0.5, 0.3], "#6d7378", "metal"], ["caja", [a + s, g["y"] + 0.03, b], [0.54, 0.42, 0.34], "#f4f8ff", "luz"]]
    return list(out.values())
