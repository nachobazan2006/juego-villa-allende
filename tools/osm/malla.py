"""Formas libres para una Obra (telas, sillas con funda, tubos): se juntan por color y capa y salen como piezas "malla".

No chocan solas: los choques van aparte con Obra.hit. Ejes de la Obra, en metros.
"""
from __future__ import annotations

import base64
import math

import numpy as np


class Malla:
    def __init__(self):
        self.g: dict = {}
        self.t = (0.0, 0.0, 0.0, 0.0)            # dónde se apoya lo que sigue: x, y, z y giro en grados

    def en(self, x=0.0, y=0.0, z=0.0, giro=0.0) -> "Malla":
        self.t = (x, y, z, giro)
        return self

    def _add(self, t, col, lay, hacia=None, doble=False) -> None:
        """hacia: punto interior; las caras miran para el otro lado. doble: se ve de los dos lados."""
        t = np.asarray(t, dtype=float).reshape(-1, 3, 3)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        t, n = t[np.linalg.norm(n, axis=1) > 1e-9], n[np.linalg.norm(n, axis=1) > 1e-9]
        if hacia is not None:
            mal = np.einsum("ij,ij->i", n, t.mean(axis=1) - np.asarray(hacia, dtype=float)) < 0
            t[mal] = t[mal][:, ::-1]
        if doble:
            t = np.concatenate([t, t[:, ::-1]])
        x, y, z, a = self.t
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        t = np.stack([t[:, :, 0] * c - t[:, :, 2] * s + x, t[:, :, 1] + y, t[:, :, 0] * s + t[:, :, 2] * c + z], axis=2)
        self.g.setdefault((col, lay), []).append(t)

    def caja(self, x0, x1, y0, y1, z0, z1, col, lay="plain") -> None:
        self.anillos([[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)] for y in (y0, y1)], col, lay, True, True)

    def anillos(self, rs, col, lay="plain", tapa=True, base=False) -> None:
        """Piel entre contornos cerrados con la misma cantidad de puntos, de abajo hacia arriba."""
        rs = [np.asarray(r, dtype=float) for r in rs]
        for a, b in zip(rs, rs[1:]):
            a2, b2 = np.roll(a, -1, axis=0), np.roll(b, -1, axis=0)
            self._add(np.concatenate([np.stack([a, a2, b2], 1), np.stack([a, b2, b], 1)]), col, lay, (a.mean(0) + b.mean(0)) / 2)
        c = np.mean([r.mean(0) for r in rs], axis=0)
        for r, si in ((rs[-1], tapa), (rs[0], base)):
            if si:
                self._add(np.stack([np.repeat(r.mean(0)[None], len(r), 0), r, np.roll(r, -1, axis=0)], 1), col, lay, c)

    def torno(self, perfil, col, lay="plain", n=10, tapa=True, base=False, x=0.0, z=0.0) -> None:
        """Perfil [(radio, alto)] que gira alrededor de un eje vertical."""
        self.anillos([[(x + r * math.cos(math.tau * i / n), y, z + r * math.sin(math.tau * i / n)) for i in range(n)] for r, y in perfil], col, lay, tapa, base)

    def bola(self, x, y, z, r, col, lay="plain", n=6, m=4) -> None:
        self.torno([(max(1e-4, r * math.sin(math.pi * i / m)), y - r * math.cos(math.pi * i / m)) for i in range(m + 1)], col, lay, n, False, False, x, z)

    def tubo(self, p, q, r, col, lay="metal", n=4) -> None:
        p, q = np.asarray(p, dtype=float), np.asarray(q, dtype=float)
        d = (q - p) / np.linalg.norm(q - p)
        u = np.cross(d, (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        c = [u * r * math.cos(math.tau * (i + 0.5) / n) + v * r * math.sin(math.tau * (i + 0.5) / n) for i in range(n)]
        for i in range(n):
            a, b = c[i], c[(i + 1) % n]
            self._add([[p + a, p + b, q + b], [p + a, q + b, q + a]], col, lay, (p + q) / 2)

    def tela(self, filas, col, lay="plain") -> None:
        """Paño que pasa por una grilla de puntos; se ve de los dos lados."""
        f = np.asarray(filas, dtype=float)
        a, b, c, d = (v.reshape(-1, 3) for v in (f[:-1, :-1], f[:-1, 1:], f[1:, 1:], f[1:, :-1]))
        self._add(np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]), col, lay, None, True)

    def a(self, o) -> None:
        for (col, lay), ts in sorted(self.g.items()):
            t = np.concatenate(ts)
            mx, mz = (float(v) for v in t.mean(axis=(0, 1))[[0, 2]])

            def pieza(a, b, t=t, col=col, lay=lay):
                q = np.round((t - np.array([a, 0.0, b])) * 1000)
                if np.abs(q).max() > 32767:
                    raise ValueError("la malla no entra en ±32 m")
                return ["malla", col, lay, base64.b64encode(q.astype("<i2").tobytes()).decode("ascii")]
            o._put(mx, mz, pieza)
