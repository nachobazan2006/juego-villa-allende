"""Horizonte real de las Sierras Chicas a partir de elevación SRTM (dominio público).

Uso: python tools/osm/sierras.py S32W065.hgt.gz        (tesela "skadi", 1 segundo de arco; no va en el repo)
Escribe game/world/sierras.dat: el relieve de 2,5 a 60 km visto desde el Poli, corrido hasta unos 480-680 m de la cámara
con las proporciones de la realidad (sin exagerar la altura; ver ZOOM). Es decorado: ni choques ni terreno jugable.
"""
from __future__ import annotations

import gzip
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
STEP = 0.5                      # grados entre columnas
NEAR, FAR, ROWS = 2500.0, 60000.0, 46
R0, R1 = 480.0, 672.0           # dentro del "far" de la cámara (700 m)
EYE = 4.0                       # ojo sobre el piso
ZOOM, FLANK = 1.5, 65.0         # acercamiento y grados a cada lado del oeste
EARTH = 7.4e6                   # radio con refracción


def main(path: str) -> None:
    zone = json.loads((ROOT / "data/zones/polideportivo.json").read_text("utf-8"))
    lat0, lon0 = zone["center_lat"], zone["center_lon"]
    raw = np.frombuffer(gzip.open(path).read(), ">i2").astype(float)
    n = int(math.sqrt(len(raw)))
    dem = raw.reshape(n, n)
    top, left = math.ceil(lat0), math.floor(lon0)

    def height(x, z):
        """Metros al este y al sur del Poli -> metros sobre el mar (promedio de 3 x 3 muestras vecinas)."""
        lat, lon = lat0 - z / 111320.0, lon0 + x / (111320.0 * math.cos(math.radians(lat0)))
        r, c = np.clip((top - lat) * (n - 1), 1, n - 2), np.clip((lon - left) * (n - 1), 1, n - 2)
        i, j = np.minimum(r.astype(int), n - 3), np.minimum(c.astype(int), n - 3)
        f, g = r - i, c - j
        return dem[i, j] * (1 - f) * (1 - g) + dem[i + 1, j] * f * (1 - g) + dem[i, j + 1] * (1 - f) * g + dem[i + 1, j + 1] * f * g

    base = float(height(np.array([0.0]), np.array([0.0]))[0])
    cols = int(360 / STEP)
    az = np.radians(np.arange(cols + 1) * STEP)             # 0 = este, 90 = sur (x este, z sur)
    dist = NEAR * (FAR / NEAR) ** (np.arange(ROWS) / (ROWS - 1))
    D, A = np.meshgrid(dist, az, indexing="ij")
    X, Z = np.cos(A) * D, np.sin(A) * D
    H = height(X, Z)
    tan = (H - base - EYE - D * D / (2 * EARTH)) / D
    # el lente del juego (70 grados) achica lo lejano: hacia el oeste se acerca 1,5 veces, parejo a lo ancho y a lo alto,
    # así la silueta conserva su forma. Al este, que es llanura, los rumbos se comprimen.
    west = np.degrees(A) - 180.0
    near = np.abs(west) <= FLANK
    turned = np.where(near, west * ZOOM, np.sign(west) * (FLANK * ZOOM + (np.abs(west) - FLANK) * (180.0 - FLANK * ZOOM) / (180.0 - FLANK)))
    T = np.radians(turned + 180.0)
    grow = 1.0 + (ZOOM - 1.0) * np.clip((FLANK + 25.0 - np.abs(west)) / 25.0, 0.0, 1.0)
    tan = tan * np.where(tan > 0, grow, 1.0)
    R = R0 + (R1 - R0) * (np.log(D / NEAR) / math.log(FAR / NEAR)) ** 0.8
    # luz de la tarde (noroeste) sobre las laderas, con el relieve de verdad
    e = 90.0
    nx, nz = -(height(X + e, Z) - height(X - e, Z)) / (2 * e), -(height(X, Z + e) - height(X, Z - e)) / (2 * e)
    ln = np.sqrt(nx * nx + nz * nz + 1.0)
    shade = np.clip((nx * -0.55 + nz * -0.45 + 0.7) / ln, 0.0, 1.0)
    rng = np.random.default_rng(5)
    speck = rng.random(D.shape)
    speck = (speck + np.roll(speck, 1, 1) + np.roll(speck, 1, 0)) / 3.0
    # monte verde oliva abajo y en quebradas; pastizal seco y roca hacia la cumbre
    dry = np.clip((H - 700.0) / 450.0 + (speck - 0.5) * 1.1, 0.0, 1.0)[..., None]
    col = np.array([0.40, 0.45, 0.31]) * (1 - dry) + np.array([0.62, 0.56, 0.43]) * dry
    col = col * (0.62 + 0.56 * shade[..., None])
    haze = (1.0 - np.exp(-D / 11000.0))[..., None]
    col = col * (1 - haze) + np.array([0.58, 0.68, 0.80]) * haze
    # se descarta lo que nunca asoma: hundido o tapado por lomas más cercanas
    ahead = np.vstack([np.full((1, cols + 1), -1.0), np.maximum.accumulate(tan, axis=0)[:-1]])
    seen = (tan > ahead - 0.012) & (tan > -0.004)
    idx = []
    for r in range(ROWS - 1):
        for c in range(cols):
            if seen[r:r + 2, c:c + 2].any() and tan[r:r + 2, c:c + 2].max() > 0.0015:
                a, b, d, f = r * (cols + 1) + c, r * (cols + 1) + c + 1, (r + 1) * (cols + 1) + c + 1, (r + 1) * (cols + 1) + c
                idx += [a, b, d, a, d, f]
    use, idx = np.unique(np.array(idx), return_inverse=True)
    pos = np.stack([np.cos(T) * R, np.maximum(tan, -0.02) * R, np.sin(T) * R], -1).reshape(-1, 3)[use].astype("<f4")
    rgb = np.clip(col.reshape(-1, 3)[use] * 255, 0, 255).astype(np.uint8)
    rgba = np.hstack([rgb, np.full((len(rgb), 1), 255, np.uint8)])
    out = ROOT / "game/world/sierras.dat"
    out.write_bytes(struct.pack("<II", len(pos), len(idx)) + pos.tobytes() + rgba.tobytes() + idx.astype("<u4").tobytes())
    m = tan.max(axis=0)
    deg = np.degrees(np.arctan(m))
    print(f"{len(pos)} vértices, {len(idx) // 3} triángulos, {out.stat().st_size // 1024} KB; oeste {deg[int(180 / STEP)]:.1f} grados, máximo {deg.max():.1f} en {np.argmax(m) * STEP:.0f}")
    print([round(float(v), 1) for v in deg[:: int(15 / STEP)]])


if __name__ == "__main__":
    main(sys.argv[1])
