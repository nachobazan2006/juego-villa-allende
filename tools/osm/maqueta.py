"""Maqueta 3D del usuario (GLB) como referencia geométrica principal de un predio.

Lee data/corrections/<zona>/maqueta.json y el GLB que nombra. Pasa las coordenadas del GLB (metros, +X este, -Z norte,
origen lat/lon) a las del juego (x este, z sur, origen = centro de la zona) y separa:
  - lo plano (pisos, senderos, líneas pintadas): polígonos por malla y color, recortados al predio y sin pisar
    calzadas ni veredas, a su altura original;
  - lo que tiene volumen: triángulos tal cual, con color (sRGB) y capa de textura;
  - árboles, palmeras y faroles: se reemplazan por los del juego en la misma posición;
  - cajas de colisión: una por cada nivel de superficie superior (así los escalones se pueden subir de a uno).
Sólo lee el GLB; no inventa nada que no esté en la maqueta.
"""
from __future__ import annotations

import json
import math
import struct
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.ops import unary_union

from osm import polygons_of
from zone import Projector

FLAT_Y = 0.13           # todo lo que no sube de acá y mira hacia arriba es "suelo"
TEXTURED = {"brick", "dirt", "pavers", "leaves", "bark", "grass", "asphalt", "roof_tiles"}  # capas con color propio
_CT = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}
_NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def load(path: Path) -> dict | None:
    if not path.exists():
        return None
    spec = json.loads(path.read_text(encoding="utf-8"))
    spec["_dir"] = str(path.parent)
    return spec


# ---------------- lectura del GLB ----------------

def _glb(path: Path):
    b = path.read_bytes()
    if b[:4] != b"glTF":
        raise ValueError(f"{path} no es un GLB")
    off, js, binc = 12, None, b""
    while off < len(b):
        ln, ty = struct.unpack_from("<II", b, off)
        chunk = b[off + 8:off + 8 + ln]
        off += 8 + ln
        if ty == 0x4E4F534A:
            js = json.loads(chunk)
        else:
            binc = chunk
    return js, binc


def _acc(js, binc, i):
    a = js["accessors"][i]
    bv = js["bufferViews"][a["bufferView"]]
    dt = _CT[a["componentType"]]
    n = _NC[a["type"]]
    o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", 0)
    isz = np.dtype(dt).itemsize * n
    if stride and stride != isz:
        rows = [np.frombuffer(binc, dt, count=n, offset=o + k * stride) for k in range(a["count"])]
        out = np.stack(rows)
    else:
        out = np.frombuffer(binc, dt, count=a["count"] * n, offset=o).reshape(a["count"], n)
    if a.get("normalized"):
        out = out.astype(np.float64) / np.iinfo(dt).max
    return out


def _node_mat(n) -> np.ndarray:
    if "matrix" in n:
        return np.array(n["matrix"], dtype=float).reshape(4, 4).T
    x, y, z, w = n.get("rotation", [0, 0, 0, 1])
    r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    m = np.eye(4)
    m[:3, :3] = r @ np.diag(n.get("scale", [1, 1, 1]))
    m[:3, 3] = n.get("translation", [0, 0, 0])
    return m


def read_meshes(path: Path) -> list[tuple[str, np.ndarray, np.ndarray]]:
    """-> [(nombre, triángulos (T,3,3) en coordenadas del GLB, color lineal por triángulo (T,3))]"""
    js, binc = _glb(path)
    out = []
    stack = [(i, np.eye(4)) for i in js["scenes"][js.get("scene", 0)]["nodes"]]
    while stack:
        i, parent = stack.pop()
        node = js["nodes"][i]
        m = parent @ _node_mat(node)
        stack += [(c, m) for c in node.get("children", [])]
        if "mesh" not in node:
            continue
        for pr in js["meshes"][node["mesh"]]["primitives"]:
            if pr.get("mode", 4) != 4:
                continue
            p = _acc(js, binc, pr["attributes"]["POSITION"]).astype(np.float64)
            p = (np.c_[p, np.ones(len(p))] @ m.T)[:, :3]
            if "COLOR_0" in pr["attributes"]:
                c = _acc(js, binc, pr["attributes"]["COLOR_0"]).astype(np.float64)[:, :3]
            else:
                c = np.full((len(p), 3), 0.8)
            idx = _acc(js, binc, pr["indices"]).reshape(-1) if "indices" in pr else np.arange(len(p))
            t = idx.reshape(-1, 3)
            out.append((node.get("name", f"malla{i}"), p[t], c[t].mean(axis=1)))
    return out


# ---------------- color y capa ----------------

def _hex_lin(c) -> str:
    return "#%02x%02x%02x" % tuple(int(255 * min(1.0, max(0.0, v))) for v in c)


def srgb(c) -> tuple[int, int, int]:
    def f(v: float) -> float:
        v = min(1.0, max(0.0, float(v)))
        return v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
    return tuple(int(round(255 * f(v))) for v in c)


def layer_for(lin_hex: str, rgb: tuple[int, int, int], capas: dict) -> str:
    if lin_hex in capas:
        return capas[lin_hex]
    r, g, b = (v / 255 for v in rgb)
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    if lum < 0.22:
        return "metal"
    if r > 1.5 * g and r > 1.5 * b:
        return "brick"
    if g > r * 1.1 and g > b * 1.1:
        return "leaves"
    return "plaster"


def tint(rgb: tuple[int, int, int], layer: str) -> str:
    """Las capas con color propio se tiñen suave (si no, quedan oscuras); las neutras llevan el color tal cual."""
    if layer in TEXTURED:
        rgb = tuple(int(round(255 + (v - 255) * 0.35)) for v in rgb)
    return "#%02x%02x%02x" % rgb


# ---------------- componentes conexas ----------------

def _components(tris: np.ndarray) -> np.ndarray:
    """Etiqueta de pieza por triángulo (triángulos que comparten un vértice, redondeado al mm, son la misma pieza)."""
    n = len(tris)
    keys = np.round(tris.reshape(-1, 3) * 1000).astype(np.int64)
    _, inv = np.unique(keys, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    parent = list(range(n))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    first: dict[int, int] = {}
    for v, t in zip(inv.tolist(), np.repeat(np.arange(n), 3).tolist()):
        if v in first:
            ra, rb = find(first[v]), find(t)
            if ra != rb:
                parent[ra] = rb
        else:
            first[v] = t
    return np.array([find(i) for i in range(n)])


# ---------------- resolución ----------------

def resolve(spec: dict, zone: dict, park, paved) -> dict:
    """-> {'flat': [(Polygon, y, capa, color)], 'tris': [(p (3,3), n (3), color, capa)], 'boxes': [(cx, cy, cz, sx, sy, sz, yaw)],
    'trees': [(x, z, tipo)], 'area': Polygon (zona que la maqueta reemplaza), 'removed': [str]}"""
    proj = Projector(zone["center_lat"], zone["center_lon"])
    ox, oz = proj.to_xz(*spec["origen"])
    capas = {k.lower(): v for k, v in spec.get("capas", {}).items()}
    omit = set(spec.get("omitir", []))
    keep_area = park.buffer(0.3)
    flat_groups: dict = {}
    tris_out, trees, removed = [], [], []
    tops: dict = {}

    for name, T, C in read_meshes(Path(spec["_dir"]) / spec["glb"]):
        if name in omit:
            continue
        T = T.copy()
        T[:, :, 0] += ox
        T[:, :, 2] += oz
        nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        ln = np.linalg.norm(nrm, axis=1)
        ok = ln > 1e-9
        T, C, nrm, ln = T[ok], C[ok], nrm[ok], ln[ok]
        nrm = nrm / ln[:, None]
        ymax = T[:, :, 1].max(axis=1)
        flat = (ymax <= FLAT_Y) & (nrm[:, 1] > 0.95)
        comp = _components(T)
        # árboles y palmeras: piezas altas con copa verde -> árbol del juego; su tronco (pieza aparte, marrón y fina)
        # se quita si está debajo de una copa. Los faroles de la maqueta quedan como están (poste y artefacto son piezas
        # distintas y reemplazar sólo una duplicaba el poste).
        swap = np.zeros(len(T), dtype=bool)
        order = np.argsort(comp, kind="stable")
        cuts = np.nonzero(np.diff(comp[order]))[0] + 1
        groups = np.split(order, cuts)
        crowns, trunks = [], []
        for idx in groups:
            pts = T[idx].reshape(-1, 3)
            top = float(pts[:, 1].max())
            if top < 3.0:
                continue
            rgbs = [srgb(c) for c in C[idx]]
            greens = sum(1 for r, g, b in rgbs if g > r * 1.05 and g > b * 1.2)
            span = float(np.ptp(pts[:, [0, 2]], axis=0).max())
            base = pts[pts[:, 1] <= pts[:, 1].min() + 0.3]
            x, z = float(base[:, 0].mean()), float(base[:, 2].mean())
            if greens > 0.3 * len(idx) and top >= 4.0:
                crowns.append((idx, x, z, top))
            elif span < 3.5 and all(r > b and r < 140 and g < 110 for r, g, b in rgbs):
                trunks.append((idx, x, z))
        for idx, x, z, top in crowns:
            swap[idx] = True
            kind = "palm" if "Cartel" in name else ("tall" if top >= 10.5 else "round")
            trees.append((round(x, 2), round(z, 2), kind))
        for idx, x, z in trunks:
            if any(math.hypot(x - cx, z - cz) < 4.0 for _, cx, cz, _ in crowns):
                swap[idx] = True
        for k in np.nonzero(~swap)[0]:
            lin = _hex_lin(C[k])
            rgb = srgb(C[k])
            lay = layer_for(lin, rgb, capas)
            if flat[k]:
                key = (name, lin)
                g = flat_groups.setdefault(key, {"polys": [], "y": [], "lay": lay, "col": tint(rgb, lay)})
                p = Polygon(T[k][:, [0, 2]])
                if p.area > 1e-6:
                    g["polys"].append(p)
                    g["y"].append(float(T[k][:, 1].mean()))
                continue
            tris_out.append((T[k], nrm[k], tint(rgb, lay), lay))
            if nrm[k][1] > 0.9 and ymax[k] > 0.2:
                h = round(float(ymax[k]) * 20) / 20
                p = Polygon(T[k][:, [0, 2]])
                if p.area > 1e-6:
                    tops.setdefault((name, h), []).append(p)

    # pisos y líneas: recortados al predio, sin calzadas ni veredas; capas apiladas para no titilar
    flat_out = []
    clip = park.difference(paved) if paved is not None else park
    order = sorted(flat_groups.items(), key=lambda kv: (np.median(kv[1]["y"]), -sum(p.area for p in kv[1]["polys"])))
    for i, (key, g) in enumerate(order):
        geom = _grow_union(g["polys"], 0.005).intersection(clip)
        if geom.is_empty or geom.area < 0.05:
            continue
        y = max(float(np.median(g["y"])), 0.02) + 0.004 * i
        flat_out.append((geom, round(y, 3), g["lay"], g["col"]))

    # lo que tiene volumen fuera del predio (por ejemplo sobre la vereda) se informa y no se importa (chequeo vectorizado)
    tris_in = []
    if tris_out:
        cen = np.array([t[0].mean(axis=0) for t in tris_out])
        inside = shapely.contains_xy(keep_area, cen[:, 0], cen[:, 2])
        for t, ok_in, c in zip(tris_out, inside, cen):
            if ok_in:
                tris_in.append(t)
            else:
                removed.append(f"triángulo fuera del predio en x={c[0]:.1f} z={c[2]:.1f}")
    trees = [t for t in trees if shapely.contains_xy(keep_area, t[0], t[1])]

    # colisión: por nivel de techo, cajas orientadas (los polígonos largos y curvos se parten en tramos de 6 m)
    boxes = []
    for (name, h), ps in tops.items():
        u = _grow_union(ps, 0.02)
        for poly in polygons_of(u):
            for part in _split(poly, 6.0):
                if part.area < 0.5:
                    continue
                boxes.append(_obb(part, 0.0, h))
    return {"flat": flat_out, "tris": tris_in, "boxes": boxes, "trees": trees, "area": park, "removed": removed}


HARD = {"pavers", "concrete", "plain", "rubber", "asphalt"}


def hard_floor(res: dict) -> list:
    """Pisos de la maqueta por donde se camina o se juega: ahí no va ningún árbol."""
    return [g for g, _y, lay, _c in res["flat"] if lay in HARD]


def _grow_union(polys: list, d: float):
    """Une triángulos que se tocan: los agranda d (esquinas en inglete, vectorizado), une y vuelve a achicar."""
    arr = shapely.buffer(np.array(polys, dtype=object), d, quad_segs=1, join_style="mitre")
    return shapely.union_all(arr).buffer(-d, quad_segs=1, join_style="mitre")


def _split(poly: Polygon, step: float) -> list:
    r = poly.minimum_rotated_rectangle
    if poly.area > 0.75 * r.area or r.area < 4.0:
        return [poly]
    cs = list(r.exterior.coords)[:4]
    e0 = (cs[1][0] - cs[0][0], cs[1][1] - cs[0][1])
    e1 = (cs[2][0] - cs[1][0], cs[2][1] - cs[1][1])
    long_e = e0 if math.hypot(*e0) >= math.hypot(*e1) else e1
    L = math.hypot(*long_e)
    if L < step * 1.5:
        return [poly]
    ux, uz = long_e[0] / L, long_e[1] / L
    proj = [(x * ux + z * uz) for x, z in poly.exterior.coords]
    lo, hi = min(proj), max(proj)
    out = []
    n = max(1, int(math.ceil((hi - lo) / step)))
    for k in range(n):
        a, b = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
        # franja perpendicular al eje largo
        big = 1e4
        strip = Polygon([(ux * a - uz * big, uz * a + ux * big), (ux * b - uz * big, uz * b + ux * big),
                         (ux * b + uz * big, uz * b - ux * big), (ux * a + uz * big, uz * a - ux * big)])
        piece = poly.intersection(strip)
        out += [p for p in polygons_of(piece)]
    return out


def _obb(poly: Polygon, y0: float, y1: float) -> tuple:
    r = poly.minimum_rotated_rectangle
    cs = list(r.exterior.coords)[:4]
    e0 = (cs[1][0] - cs[0][0], cs[1][1] - cs[0][1])
    e1 = (cs[2][0] - cs[1][0], cs[2][1] - cs[1][1])
    cx = sum(c[0] for c in cs) / 4
    cz = sum(c[1] for c in cs) / 4
    sx, sz = math.hypot(*e0), math.hypot(*e1)
    yaw = math.atan2(-e0[1], e0[0])
    return (round(cx, 2), round((y0 + y1) / 2, 3), round(cz, 2), round(max(sx, 0.05), 2), round(y1 - y0, 3),
            round(max(sz, 0.05), 2), round(yaw, 4))


def clear_inside(area, geom):
    """Quita del suelo OSM/hitos lo que cae dentro del predio que reemplaza la maqueta."""
    if geom is None or geom.is_empty:
        return geom
    return geom.difference(area)
