"""Un GLB del usuario puesto como local dentro de una Obra (La Veleta). El modelo va en metros, con el frente hacia +Z.

Guarda sólo las caras que se ven, agrupadas por color y capa (pieza "malla" de game/world/piezas.gd: vértices int16 en milímetros),
y arma los choques con las cajas de cada pieza. No agrega nada que no esté en el modelo.
"""
from __future__ import annotations

import base64
from pathlib import Path

import numpy as np

import maqueta

DIR = Path(__file__).resolve().parents[2] / "data" / "corrections" / "polideportivo" / "maqueta"


def leer(nombre: str) -> list[tuple[str, str, np.ndarray, tuple]]:
    """-> [(malla, material, triángulos (T,3,3), color sRGB)]"""
    js, binc = maqueta._glb(DIR / nombre)
    out = []
    stack = [(i, np.eye(4)) for i in js["scenes"][js.get("scene", 0)]["nodes"]]
    while stack:
        i, parent = stack.pop()
        node = js["nodes"][i]
        m = parent @ maqueta._node_mat(node)
        stack += [(c, m) for c in node.get("children", [])]
        for pr in js["meshes"][node["mesh"]]["primitives"] if "mesh" in node else []:
            p = maqueta._acc(js, binc, pr["attributes"]["POSITION"]).astype(np.float64)
            p = (np.c_[p, np.ones(len(p))] @ m.T)[:, :3]
            mat = js["materials"][pr["material"]]
            col = maqueta.srgb(mat["pbrMetallicRoughness"].get("baseColorFactor", (0.8, 0.8, 0.8))[:3])
            out.append((node.get("name", ""), mat.get("name", ""), p[maqueta._acc(js, binc, pr["indices"]).reshape(-1, 3)], col))
    return out


def cajas(tris: np.ndarray) -> list[tuple[np.ndarray, np.ndarray]]:
    """Esquinas [mín, máx] de cada pieza suelta de la malla."""
    comp = maqueta._components(tris)
    return [(tris[comp == c].min(axis=(0, 1)), tris[comp == c].max(axis=(0, 1))) for c in np.unique(comp)]


def _normal(t: np.ndarray) -> np.ndarray:
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]


def poner(o, nombre: str, en, capas: dict, omitir=(), arriba=(), frente=(), adentro=(), solidos=(), sueltos=(), libres=(), claro: float = 1.0,
          escala=(1.0, 1.0, 1.0), filtro=None, colores=None) -> None:
    """en: (x, y, z) de la Obra donde cae el origen del modelo. capas: material -> capa.
    omitir/arriba/frente/adentro: comienzo del nombre de las mallas que no van, o de las que sólo se ve la cara de arriba, la de
    adelante o la que da al interior (ladrillos). solidos: chocan con su caja entera; sueltos: una caja por pieza, desde el piso,
    salvo los que se llaman exactamente como en libres.
    claro: exponente que aclara los colores medios (los casi negros quedan igual): adentro no llega el sol.
    escala: por eje, alrededor del origen del modelo. filtro(malla, material, triángulos en metros del modelo) devuelve los que van (None = ninguno).
    colores: material -> color sRGB que reemplaza al del modelo. En capas y colores también vale el nombre de una malla."""
    en = np.array(en, dtype=float)
    groups: dict = {}
    for name, mat, t, col in leer(nombre):
        if filtro:
            t = filtro(name, mat, t)
            if t is None or not len(t):
                continue
        t = t * np.array(escala)
        col = (colores or {}).get(name, (colores or {}).get(mat, col))
        is_ = name.startswith
        if solidos and is_(tuple(solidos)):
            a, b = t.min(axis=(0, 1)) + en, t.max(axis=(0, 1)) + en
            o.hit(a[0], b[0], a[1], b[1], a[2], b[2])
        if sueltos and is_(tuple(sueltos)) and name not in libres:
            for a, b in cajas(t):
                a, b = a + en, b + en
                o.hit(a[0], b[0], 0.0, b[1], a[2], b[2])
        if omitir and is_(tuple(omitir)):
            continue
        n = _normal(t)
        c = t.mean(axis=1)
        keep = ~((n[:, 1] < -0.9) & (c[:, 1] < 0.1))
        if arriba and is_(tuple(arriba)):
            keep &= n[:, 1] > 0.9
        elif frente and is_(tuple(frente)):
            keep &= n[:, 2] > 0.5
        elif adentro and is_(tuple(adentro)):
            keep &= (n[:, 2] > 0.5) | (n[:, 0] * np.where(c[:, 0] < 1.0, 1.0, -1.0) > 0.5)
        if max(col) > 80:
            col = tuple(round(255 * (v / 255) ** claro) for v in col)
        groups.setdefault(("#%02x%02x%02x" % col, capas.get(name, capas.get(mat, "plain"))), []).append(t[keep] + en)
    for (col, lay), ts in sorted(groups.items()):
        t = np.concatenate(ts)
        mx, mz = (float(v) for v in t.mean(axis=(0, 1))[[0, 2]])

        def pieza(a, b, t=t, col=col, lay=lay):
            q = np.round((t - np.array([a, 0.0, b])) * 1000)
            if np.abs(q).max() > 32767:
                raise ValueError(f"{nombre}: el modelo no entra en ±32 m")
            return ["malla", col, lay, base64.b64encode(q.astype("<i2").tobytes()).decode("ascii")]
        o._put(mx, mz, pieza)
