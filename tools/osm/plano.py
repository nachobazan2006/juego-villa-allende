"""Plano 2D del predio para revisar con el usuario antes de modelar.

Uso: python tools/osm/plano.py --zone polideportivo
Lee lo mismo que build.py (OSM crudo + correcciones + hitos) y escribe docs/<zona>/plano.svg y plano.png.
El eje del predio queda horizontal: punta norte a la izquierda, Río de Janeiro (este) arriba, Sáenz Peña (oeste) abajo.
Partido en dos franjas (mitad norte arriba, mitad sur abajo). Los hitos con "DUDOSO" en la nota van con "?" naranja.
No usa imágenes de ningún servicio: sólo datos OSM y el archivo de hitos.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from shapely.geometry import box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import areas  # noqa: E402
import corrections as cor  # noqa: E402
import landmarks as lmk  # noqa: E402
import osm  # noqa: E402
import roads  # noqa: E402
from zone import ROOT, Projector, load_zone  # noqa: E402

COLORS = {
    "green": "#cfe8b8", "forest": "#9cc98a", "pitch": "#a9d98f", "parking": "#d6d3cc", "walkway": "#e6d9c8",
    "plaza": "#efe2cf", "gravel": "#cfccc6", "dirt": "#d9b98f", "concrete": "#e9e9e6", "rubber": "#7fa6e6",
    "water": "#8ec5f0", "marking": "#ffffff", "road": "#a9a9a9", "sidewalk": "#c9c9c9", "path": "#d8cdb8",
}
NAMES = {
    "city_sign": "cartel VILLA ALLENDE", "palm": "palmera", "goal": "arco", "hoop": "aro", "court_lines": "lineas basquet",
    "volley_net": "red voley", "paint_oval": "ovalito pintado", "flood": "torre de luz", "sports_office": "Direccion de Deportes",
    "sandpit": "arenero", "paint_circle": "circulo", "bench": "banco", "old_station": "vieja estacion",
    "white_house": "casita blanca", "planting": "pampas", "bin": "cesto", "bocce": "bochas", "picnic_table": "mesa",
    "calisthenics": "barras", "pergola": "pergola", "water_tower": "tanque", "carousel": "calesita", "play_tower": "torre juegos",
    "tube_slide": "tobogan", "climb_net": "red trepar", "spring_rider": "resorte", "tunnels": "tubos", "swings": "hamacas",
    "planters": "macetones", "mural": "mural", "place": "", "tree": "", "steps": "gradas", "wall_line": "murito",
}
SKIP_LABEL = {"oval", "court_lines", "walk_loop", "benches", "palm", "bin", "bench", "tree", "flood", "spring_rider", "picnic_table"}
PX = 3.0          # px por metro
PAD = 40


class Plan:
    """Primitivas en coordenadas de plano (metros: u a lo largo, v hacia el oeste) que se dibujan en SVG y PNG."""

    def __init__(self, fr: lmk.Frame, u0: float, u1: float, v0: float, v1: float):
        self.fr, self.u0, self.u1, self.v0, self.v1 = fr, u0, u1, v0, v1
        self.prims: list = []

    def uv(self, x: float, z: float) -> tuple[float, float]:
        fr = self.fr
        dx, dz = x - fr.n[0], z - fr.n[1]
        return dx * fr.ax[0] + dz * fr.ax[1], -(dx * fr.perp[0] + dz * fr.perp[1])

    def st(self, s: float, t: float) -> tuple[float, float]:
        return s * self.fr.length, -t * self.fr.width / 2

    def poly(self, g, fill: str, stroke: str = "none", w: float = 0.0):
        for p in osm.polygons_of(g):
            ext = [self.uv(*c) for c in p.exterior.coords]
            holes = [[self.uv(*c) for c in r.coords] for r in p.interiors]
            self.prims.append(("poly", ext, holes, fill, stroke, w))

    def line(self, pts: list, col: str, w: float, dash: bool = False):
        self.prims.append(("line", pts, col, w, dash))

    def dot(self, p, r: float, col: str):
        self.prims.append(("dot", p, r, col))

    def text(self, p, s: str, col: str = "#222", size: int = 11, bold: bool = False):
        self.prims.append(("text", p, s, col, size, bold))


def _band_xy(u: float, v: float, band: tuple) -> tuple[float, float]:
    bu0, bu1, oy = band
    return PAD + (u - bu0) * PX, oy + v * PX


def render(plan: Plan, bands: list, width: int, height: int, svg_path: Path, png_path: Path, title: str):
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" font-family="Arial">',
           f'<rect width="{width}" height="{height}" fill="#f7f5f0"/>',
           f'<text x="{PAD}" y="24" font-size="16" font-weight="bold">{title}</text>']
    img = Image.new("RGB", (width * 2, height * 2), "#f7f5f0")
    dr = ImageDraw.Draw(img)

    def font(sz, bold=False):
        for name in (["arialbd.ttf"] if bold else []) + ["arial.ttf", "DejaVuSans.ttf"]:
            try:
                return ImageFont.truetype(name, sz * 2)
            except OSError:
                continue
        return ImageFont.load_default()
    dr.text((PAD * 2, 8), title, fill="#000", font=font(16, True))
    for bi, band in enumerate(bands):
        bu0, bu1, oy = band
        vy0, vy1 = oy + plan.v0 * PX, oy + plan.v1 * PX
        clip = f"c{bi}"
        svg.append(f'<clipPath id="{clip}"><rect x="{PAD}" y="{vy0}" width="{(bu1 - bu0) * PX}" height="{vy1 - vy0}"/></clipPath>')
        svg.append(f'<g clip-path="url(#{clip})">')
        sub = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sub)
        for pr in plan.prims:
            kind = pr[0]
            if kind == "poly":
                _, ext, holes, fill, stroke, w = pr
                if max(u for u, _ in ext) < bu0 - 5 or min(u for u, _ in ext) > bu1 + 5:
                    continue
                pts = [_band_xy(u, v, band) for u, v in ext]
                d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
                for h in holes:
                    d += " M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in (_band_xy(u, v, band) for u, v in h)) + " Z"
                svg.append(f'<path d="{d}" fill="{fill}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{w}"/>')
                if fill != "none":
                    # agujeros con máscara propia: no borran lo dibujado antes
                    mk = Image.new("L", sub.size, 0)
                    md = ImageDraw.Draw(mk)
                    md.polygon([(x * 2, y * 2) for x, y in pts], fill=255)
                    for h in holes:
                        md.polygon([(x * 2, y * 2) for x, y in (_band_xy(u, v, band) for u, v in h)], fill=0)
                    sub.paste(Image.new("RGBA", sub.size, fill), (0, 0), mk)
                if stroke != "none":
                    sd.line([(x * 2, y * 2) for x, y in pts + pts[:1]], fill=stroke, width=max(1, int(w * 2)))
            elif kind == "line":
                _, pts, col, w, dash = pr
                xy = [_band_xy(u, v, band) for u, v in pts]
                svg.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in xy)}" fill="none" stroke="{col}" '
                           f'stroke-width="{w}"{" stroke-dasharray=\"4,3\"" if dash else ""}/>')
                sd.line([(x * 2, y * 2) for x, y in xy], fill=col, width=max(1, int(w * 2)))
            elif kind == "dot":
                _, p, r, col = pr
                if not (bu0 - 3 <= p[0] <= bu1 + 3):
                    continue
                x, y = _band_xy(*p, band)
                svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}"/>')
                sd.ellipse((x * 2 - r * 2, y * 2 - r * 2, x * 2 + r * 2, y * 2 + r * 2), fill=col)
        # textos sin recorte, encima
        for pr in plan.prims:
            if pr[0] != "text":
                continue
            _, p, s, col, size, bold = pr
            if not (bu0 <= p[0] <= bu1):
                continue
            x, y = _band_xy(*p, band)
            svg.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{col}"{" font-weight=\"bold\"" if bold else ""} '
                       f'stroke="#f7f5f0" stroke-width="3" paint-order="stroke">{s}</text>')
            sd.text((x * 2, y * 2 - size * 1.6), s, fill=col, font=font(size, bold), stroke_width=3, stroke_fill="#f7f5f0")
        rect = (int(PAD * 2), int(vy0 * 2), int((PAD + (bu1 - bu0) * PX) * 2), int(vy1 * 2))
        part = sub.crop(rect)
        img.paste(part, rect[:2], part)
        dr.rectangle(rect, outline="#888", width=2)
        svg.append("</g>")
    svg.append("</svg>")
    svg_path.write_text("\n".join(svg), encoding="utf-8")
    img.resize((width, height), Image.LANCZOS).save(png_path)


def make(zone_id: str) -> Path:
    zone = load_zone(zone_id)
    raw = ROOT / "data/raw" / zone_id
    meta = json.loads((raw / "meta.json").read_text("utf-8"))
    data = json.loads((raw / meta["file"]).read_text("utf-8"))
    corr = cor.load(ROOT / "data/corrections" / zone_id / "corrections.json")
    proj = Projector(zone["center_lat"], zone["center_lon"])
    all_feats = osm.parse(data, proj)
    feats = cor.apply_to_features(all_feats, corr)
    spec = lmk.load(ROOT / "data/corrections" / zone_id / "landmarks.json")
    lm = lmk.resolve(spec, all_feats)
    by = {f.osm_id: f for f in all_feats}
    fr = lmk.Frame(osm.polygons_of(by[spec["frame_area"]].geom)[0])
    L, W = fr.length, fr.width
    plan = Plan(fr, -0.06 * L, 1.1 * L, -1.9 * W / 2, 1.9 * W / 2)

    surfaces = roads.build_surfaces(feats)
    extra = {k: list(v) for k, v in lm["ground"].items()}
    extra.setdefault("marking", []).extend(lm["markings"])
    ground = areas.build_ground(feats, extra)
    view = box(-400, -400, 400, 400)
    order = ["green", "forest", "pitch", "parking", "walkway", "plaza", "gravel", "dirt", "concrete", "rubber", "water", "marking"]
    for k in order:
        g = ground.get(k)
        if g is not None and not g.is_empty:
            plan.poly(g.intersection(view), COLORS[k])
    for k in ("sidewalk", "path", "road"):
        g = surfaces.get(k)
        if g is not None and not g.is_empty:
            plan.poly(g.intersection(view), COLORS[k])
    for f in feats:
        if "building" in f.tags and f.geom.geom_type != "LineString":
            plan.poly(f.geom, "#c9b6c9", "#7a5a7a", 0.6)
    plan.poly(by[spec["frame_area"]].geom, "none", "#3a8a2a", 1.0)
    # calles con nombre
    seen = set()
    for f in feats:
        nm = f.tags.get("name")
        if "highway" in f.tags and nm and nm not in seen and f.geom.geom_type == "LineString" and f.geom.length > 60:
            mid = f.geom.interpolate(0.5, normalized=True)
            u, v = plan.uv(mid.x, mid.y)
            if -40 < u < 1.05 * L and abs(v) < 1.8 * W / 2:
                seen.add(nm)
                plan.text((u, v + 2), nm, "#555", 10, True)
    # props resueltos (formas) y árboles
    for p in lm["props"]:
        if "ring" in p:
            pts = [plan.uv(*c) for c in p["ring"]]
            col = {"low_wall": "#a0522d", "paint_ring": "#e0b000" if p.get("yellow") else "#ffffff",
                   "railing": "#666", "tube_rail": "#666"}.get(p["type"], "#444")
            plan.line(pts, col, 1.4 if p["type"] == "low_wall" else 1.0)
    for x, z, ty in lm["trees"]:
        plan.dot(plan.uv(x, z), 2.2 if ty != "flood" else 2.8, {"palm": "#2f7d32", "flood": "#333", "lamp": "#999"}.get(ty, "#3f8f3f"))
    # grilla s/t
    for k in range(0, 23):
        s = k * 0.05
        major = k % 2 == 0
        a, b = plan.st(s, 1.0), plan.st(s, -1.0)
        plan.line([a, b], "#b8860b" if major else "#d9c27a", 0.7 if major else 0.4, not major)
        if major:
            plan.text(plan.st(s + 0.003, -1.12), f"s {s:.1f}", "#8a6400", 10, True)
    for t in (-1.0, -0.5, 0.0, 0.5, 1.0):
        plan.line([plan.st(-0.02, t), plan.st(1.08, t)], "#c0a060", 0.4, True)
    # huellas de edificios y equipamientos dibujados a mano (no están en OSM)
    from shapely.geometry import Point
    for it in spec["items"]:
        ty, rot = it["type"], it.get("rot", 0.0)
        if "s" not in it:
            continue
        s, t = it["s"], it.get("t", 0.0)
        if ty == "old_station":
            dp, pd = it.get("dep", 8.0), it.get("porch", 2.6)
            plan.poly(fr.rect(s, t, it.get("len", 24.0), dp), "#c9b6c9", "#7a5a7a", 0.8)
            plan.poly(fr.rect(s, t - (dp + pd) / fr.width, it.get("len", 24.0) * 0.67, pd), "#e4dbe4", "#7a5a7a", 0.5)
        elif ty == "white_house":
            ln, wd = it.get("len", 10.0), it.get("wid", 8.0)
            a, b = (wd, ln) if abs(rot) in (90, 270, -90) else (ln, wd)
            plan.poly(fr.rect(s, t, a, b), "#ffffff", "#7a5a7a", 0.8)
        elif ty == "sports_office":
            plan.poly(fr.rect(s, t, 6.0, 9.0), "#c9b6c9", "#7a5a7a", 0.8)
        elif ty == "bocce":
            plan.poly(fr.rect(s, t, it.get("len", 22.0), it.get("wid", 4.5), rot), "#555555", "#333", 0.5)
        elif ty == "carousel":
            plan.poly(Point(*fr.at(s, t)).buffer(it.get("r", 5.0)), "#f2c9c9", "#a33", 0.8)
        elif ty == "sandpit":
            plan.poly(fr.rect(s, t, it.get("len", 9.0), it.get("wid", 3.0), rot), "#f1df9e", "#b09030", 0.5)
    # hitos: marca + nombre
    dudosos = []
    for it in spec["items"]:
        ty = it["type"]
        if "s" in it:
            s, t = it["s"], it.get("t", 0.0)
        elif "s0" in it:
            s, t = (it["s0"] + it["s1"]) / 2, it.get("t", it.get("t0", 0.0))
        else:
            continue
        p = plan.st(s, t)
        doubt = "DUDOSO" in it.get("note", "")
        name = it.get("name") or NAMES.get(ty, ty)
        if ty == "ground":
            continue
        if doubt:
            dudosos.append((name, s, t, it.get("note", "")))
            plan.text((p[0] - 2, p[1] + 4), "?", "#e06000", 16, True)
        if ty in SKIP_LABEL or not name:
            continue
        plan.dot(p, 2.0, "#c0392b")
        plan.text((p[0] + 2, p[1] - 1.5), name, "#c0392b" if not doubt else "#e06000", 11, True)
    # leyenda de suelos
    legend = [("pasto", "green"), ("tierra", "dirt"), ("cemento", "concrete"), ("adoquin", "plaza"), ("camino", "walkway"),
              ("ripio", "gravel"), ("goma", "rubber"), ("estacionam.", "parking"), ("calle", "road")]
    half = 0.55
    bh = (plan.v1 - plan.v0) * PX
    bands = [(-0.04 * L, half * L, 60 - plan.v0 * PX), (half * L - 0.07 * L, 1.1 * L, 60 + bh + 50 - plan.v0 * PX)]
    width = int(PAD * 2 + max(b[1] - b[0] for b in bands) * PX) + 60
    height = int(60 + 2 * bh + 50 + 80)
    out = ROOT / "docs" / zone_id
    out.mkdir(parents=True, exist_ok=True)
    title = f"Plano para revisar - {zone['name']}  (norte a la izq.; arriba = este; grilla cada {0.05 * L:.0f} m)"
    lx = PAD
    ly = height - 46
    render(plan, bands, width, height, out / "plano.svg", out / "plano.png", title)
    # leyenda (abajo) y lista de dudosos al costado: se agregan al PNG y al SVG por separado
    img = Image.open(out / "plano.png").convert("RGB")
    dr = ImageDraw.Draw(img)
    try:
        f11 = ImageFont.truetype("arial.ttf", 12)
    except OSError:
        f11 = ImageFont.load_default()
    svg = (out / "plano.svg").read_text("utf-8").replace("</svg>", "")
    for nm, k in legend:
        dr.rectangle((lx, ly, lx + 14, ly + 12), fill=COLORS[k], outline="#666")
        dr.text((lx + 18, ly - 1), nm, fill="#222", font=f11)
        svg += f'<rect x="{lx}" y="{ly}" width="14" height="12" fill="{COLORS[k]}" stroke="#666"/><text x="{lx + 18}" y="{ly + 10}" font-size="12">{nm}</text>'
        lx += 100
    dr.text((lx + 10, ly - 1), "?  naranja = dudoso, corregir", fill="#e06000", font=f11)
    dr.text((PAD, height - 14), "Datos: © OpenStreetMap contributors (ODbL) - openstreetmap.org/copyright; hitos a mano en landmarks.json",
            fill="#444", font=f11)
    svg += (f'<text x="{PAD}" y="{height - 3}" font-size="11" fill="#444">Datos: © OpenStreetMap contributors (ODbL) - '
            f'openstreetmap.org/copyright; hitos a mano en landmarks.json</text>')
    svg += f'<text x="{lx + 10}" y="{ly + 10}" font-size="12" fill="#e06000">? naranja = dudoso, corregir</text></svg>'
    img.save(out / "plano.png")
    (out / "plano.svg").write_text(svg, encoding="utf-8")
    return out / "plano.png"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--zone", required=True)
    print(make(ap.parse_args().zone))
