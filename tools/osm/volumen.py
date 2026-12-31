"""Volumen de los carteles de Goycoechea Sur (decisión 95): letras corpóreas, marcos, lonas y reflectores."""
from __future__ import annotations

import base64
import json
import math
from pathlib import Path

import numpy as np

LETRAS = json.loads((Path(__file__).parent / "letras_gs.json").read_text(encoding="utf-8"))


def _tono(col: str, k: float) -> str:
    return "#" + "".join(f"{min(255, round(int(col[i:i + 2], 16) * k)):02x}" for i in (1, 3, 5))


def letras(o, nombre: str, x: float, y: float, z: float, cap: float, col: str, fondo: float = 0.1, tex: str = "plain", ancho: float = 1.0) -> None:
    """Texto corpóreo centrado en x, y (mitad de la mayúscula), apoyado en z. cap = alto de mayúscula en metros."""
    d = LETRAS[nombre]
    e = np.array([cap * ancho, cap]) / 1000
    c = np.array(d["cara"], dtype=float).reshape(-1, 3, 2) * e
    cara = np.dstack([c, np.full(c.shape[:2], fondo)])
    lado = []
    for b in d["bordes"]:
        p = np.array(b, dtype=float).reshape(-1, 2) * e
        for (ax, ay), (bx, by) in zip(p, np.roll(p, -1, axis=0)):
            lado += [[(ax, ay, 0), (bx, by, 0), (bx, by, fondo)], [(ax, ay, 0), (bx, by, fondo), (ax, ay, fondo)]]
    for t, c in ((cara, col), (np.array(lado), _tono(col, 0.62))):         # los cantos más oscuros: de lejos se nota el espesor
        t = t + np.array([x, y, z])
        o._put(x, z, lambda a, b, t=t, c=c: ["malla", c, tex, base64.b64encode(np.round((t - np.array([a, 0.0, b])) * 1000).astype("<i2").tobytes()).decode("ascii")])


def marco(o, x: float, y: float, w: float, h: float, z0: float, z1: float, col: str, t: float = 0.06) -> None:
    """Marco por fuera de un cartel de w × h centrado en x, y."""
    a, b, c, d = x - w / 2, x + w / 2, y - h / 2, y + h / 2
    for q in ((a - t, b + t, d, d + t), (a - t, b + t, c - t, c), (a - t, a, c, d), (b, b + t, c, d)):
        o.box(*q, z0, z1, col, "metal")


def chapa(o, nombre: str, x: float, y: float, w: float, h: float, z: float, col: str, borde: str, luz: float = 0.5, fondo: float = 0.09, t: float = 0.06) -> None:
    """Cartel de chapa: bandeja con marco que sobresale del dibujo."""
    o.box(x - w / 2, x + w / 2, y - h / 2, y + h / 2, z, z + fondo - 0.03, col)
    o.calco(x, y, z + fondo - 0.01, nombre, w, h, luz=luz)
    marco(o, x, y, w, h, z, z + fondo + 0.02, borde, t)


def lona(o, nombre: str, x: float, y: float, w: float, h: float, z: float, col: str, luz: float = 0.5, cano: str = "#8d9298") -> None:
    """Lona tensada sobre bastidor de caño: queda separada de la pared y el caño asoma por los bordes."""
    marco(o, x, y, w - 0.02, h - 0.02, z, z + 0.07, cano, 0.045)
    o.box(x - w / 2 + 0.03, x + w / 2 - 0.03, y - h / 2 + 0.03, y + h / 2 - 0.03, z + 0.05, z + 0.085, col)
    o.calco(x, y, z + 0.10, nombre, w, h, luz=luz)


def reflector(o, x: float, y: float, z: float, largo: float = 0.9, k: float = 0.9, radio: float = 5.0) -> None:
    """Brazo con reflector que alumbra el cartel desde arriba."""
    o.box(x - 0.02, x + 0.02, y, y + 0.04, z, z + largo, "#3a3d42", "metal")
    o.box(x - 0.13, x + 0.13, y - 0.12, y + 0.05, z + largo, z + largo + 0.12, "#2b2e33", "metal")
    o.box(x - 0.10, x + 0.10, y - 0.10, y + 0.02, z + largo - 0.02, z + largo, "#fff3d8", "luz")
    o.luz(x, y - 0.2, z + largo, radio, "#fff0d2", k, 0.0, y + 0.6)
