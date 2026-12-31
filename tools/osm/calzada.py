"""Estado de las calles según el relevamiento vial (decisión 101): superficie, desgaste, pintura, daños puntuales y la lomada.

Todo sale de una tabla, data/corrections/<zona>/calzada.json, con un registro por tramo del relevamiento. No cambia el trazado:
`aplicar` reparte la calzada ya armada en tipos de suelo ("road_vieja", "road_nueva"...) y prepara los detalles; `a_celda` agrega
a cada celda lo suyo. Lo dibuja game/world/road_detail.gd con la lámina de tools/textures/make_calzada.py.

Detalles: triángulos [x, z, u, v] recortados contra la calzada, así ninguno se sube al cordón. u y v van de 0 a 1 en el recorte.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import shapely
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box
from shapely.ops import linemerge, substring, unary_union
from shapely.prepared import prep

from osm import polygons_of

SUELOS = ("road_vieja", "road_nueva", "road_hormigon", "road_hormigon_viejo", "road_adoquin", "road_banquina")
VEREDAS = ("sidewalk", "vereda_cemento", "vereda_vieja", "vereda_tierra")
RODADO = ("road", "cuneta", "parking") + SUELOS
# de abajo hacia arriba: en la lámina manda el orden en que se dibujan
ORDEN = ("mancha_clara", "mancha", "parche_oscuro", "parche_claro", "cuneta", "grava", "junta", "junta_placa", "grieta_larga", "grieta_a", "grieta_b",
         "linea_blanca", "linea_amarilla", "baston", "baston_b", "roce")
COLOR = {"amarillo": 0, "blanco": 1}
TIRAS = json.loads((Path(__file__).resolve().parents[2] / "game" / "textures" / "calzada.json").read_text(encoding="utf-8"))["tira"]


def load(path) -> dict | None:
    return json.loads(Path(path).read_text(encoding="utf-8")) if Path(path).exists() else None


# ---------------------------------------------------------------- ubicación

def _linea(feats: dict, ids: list) -> LineString:
    """Eje de una o más calles de OSM, unidas en el orden dado."""
    faltan = [i for i in ids if f"way/{i}" not in feats]
    if faltan:
        raise ValueError(f"calzada.json: no existe la calle {faltan}")
    g = linemerge(MultiLineString([feats[f"way/{i}"] for i in ids])) if len(ids) > 1 else feats[f"way/{ids[0]}"]
    if g.geom_type != "LineString":
        raise ValueError(f"calzada.json: las calles {ids} no forman una sola línea")
    return g


def _tramo(g: LineString, desde, hasta) -> LineString:
    a = g.project(Point(desde)) if desde else 0.0
    b = g.project(Point(hasta)) if hasta else g.length
    return substring(g, min(a, b), max(a, b))


def eje(feats: dict, d: dict) -> LineString:
    """{"vias": [...]} o {"medio": [mano, contramano]} (línea del medio entre las dos manos), con "desde" y "hasta" opcionales."""
    if "medio" in d:
        a, b = (_linea(feats, [i]) for i in d["medio"])
        n = int(a.length // 4)
        pts = [a.interpolate(a.length * k / n) for k in range(n + 1)]
        pares = [(p, b.interpolate(b.project(p))) for p in pts]
        g = LineString([((p.x + q.x) / 2, (p.y + q.y) / 2) for p, q in pares if p.distance(q) < 25]).simplify(0.15)
    else:
        g = _linea(feats, d["vias"])
    return _tramo(g, d.get("desde"), d.get("hasta"))


def zona(feats: dict, d: dict):
    if "zona" in d:
        return Polygon(d["zona"]).buffer(0)
    if "medio" in d or d.get("junta"):
        return eje(feats, d).buffer(d["ancho"] / 2, cap_style="flat")
    return unary_union([_tramo(feats[f"way/{i}"], None, None).buffer(d["ancho"] / 2) if not (d.get("desde") or d.get("hasta"))
                        else eje(feats, d).buffer(d["ancho"] / 2, cap_style="flat") for i in d["vias"]])


# ---------------------------------------------------------------- dibujo

class Dibujo:
    """Junta triángulos con sus coordenadas de lámina, recortados contra la calzada."""

    def __init__(self, suelo):
        self.suelo, self.tris, self.fuera = suelo, {k: [] for k in ORDEN}, 0.0

    def tri(self, name: str, p: list) -> None:
        t = Polygon([q[:2] for q in p])
        if t.area < 1e-5:
            return
        g = t.intersection(self.suelo)
        self.fuera += t.area - g.area
        if g.area > t.area * 0.999:
            self.tris[name].append(p)
            return
        (x0, z0, u0, v0), (x1, z1, u1, v1), (x2, z2, u2, v2) = p
        det = (z1 - z2) * (x0 - x2) + (x2 - x1) * (z0 - z2)

        def uv(x, z):
            a = ((z1 - z2) * (x - x2) + (x2 - x1) * (z - z2)) / det
            b = ((z2 - z0) * (x - x2) + (x0 - x2) * (z - z2)) / det
            c = 1 - a - b
            return (x, z, a * u0 + b * u1 + c * u2, a * v0 + b * v1 + c * v2)
        for q in polygons_of(g):
            if q.area < 1e-4:
                continue
            q = q.simplify(0.02) if q.simplify(0.02).geom_type == "Polygon" else q
            for s in shapely.constrained_delaunay_triangles(q).geoms:
                self.tris[name].append([uv(*c[:2]) for c in list(s.exterior.coords)[:3]])

    def cuadro(self, name: str, x: float, z: float, giro: float, largo: float, ancho: float) -> None:
        """Rectángulo suelto: 'giro' es el ángulo del lado largo."""
        f = (math.cos(giro) * largo / 2, math.sin(giro) * largo / 2)
        n = (-math.sin(giro) * ancho / 2, math.cos(giro) * ancho / 2)
        c = [(x + i * f[0] + j * n[0], z + i * f[1] + j * n[1], (i + 1) / 2, (j + 1) / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.tri(name, [c[0], c[1], c[2]])
        self.tri(name, [c[0], c[2], c[3]])

    def tira(self, name: str, g, o0: float, o1: float, corre: float = 0.0) -> None:
        """Franja a lo largo de una línea, entre dos distancias al eje. v = 0 cae en o0. 'corre' desfasa el dibujo."""
        if g.geom_type != "LineString":
            for q in getattr(g, "geoms", []):
                self.tira(name, q, o0, o1, corre)
            return
        if g.length < 0.3:
            return
        per = TIRAS[name]
        acum, vert = 0.0, [0.0]
        cs = list(g.coords)
        for p, q in zip(cs, cs[1:]):
            acum += math.dist(p[:2], q[:2])
            vert.append(acum)
        cortes = sorted({round(s, 3) for s in vert} | {round(k * per - corre % per, 3) for k in range(1, int(g.length / per) + 2)
                                                       if 0.02 < k * per - corre % per < g.length - 0.02})
        pts = []
        for s in cortes:
            p = g.interpolate(s)
            a, b = g.interpolate(max(0, s - 0.25)), g.interpolate(min(g.length, s + 0.25))
            ln = math.hypot(b.x - a.x, b.y - a.y) or 1.0
            n = (-(b.y - a.y) / ln, (b.x - a.x) / ln)
            pts.append((s, (p.x + n[0] * o0, p.y + n[1] * o0), (p.x + n[0] * o1, p.y + n[1] * o1)))
        for (s0, a0, a1), (s1, b0, b1) in zip(pts, pts[1:]):
            if s1 - s0 < 0.01:
                continue
            k = math.floor((s0 + corre + 0.005) / per)
            u0, u1 = max(0.0, (s0 + corre) / per - k), min(1.0, (s1 + corre) / per - k)
            c = [(*a0, u0, 0.0), (*b0, u1, 0.0), (*b1, u1, 1.0), (*a1, u0, 1.0)]
            self.tri(name, [c[0], c[1], c[2]])
            self.tri(name, [c[0], c[2], c[3]])


def _bordes(rodado, firme, z) -> list[LineString]:
    """Líneas donde la calzada toca el cordón, dentro de z. La calzada queda del lado positivo (normal = (-dz, dx))."""
    g = rodado.intersection(z.buffer(2.0)).boundary.intersection(firme.buffer(0.12)).intersection(z)
    g = linemerge(g) if g.geom_type != "LineString" else g
    out = []
    dentro = prep(rodado)
    for q in getattr(g, "geoms", [g]):
        if q.geom_type != "LineString" or q.length < 1.0:
            continue
        q = q.simplify(0.08)
        a, b = q.interpolate(q.length / 2 - 0.1), q.interpolate(q.length / 2 + 0.1)
        n = (-(b.y - a.y) / 0.2 * 0.4, (b.x - a.x) / 0.2 * 0.4)
        out.append(q if dentro.contains(Point((a.x + b.x) / 2 + n[0], (a.y + b.y) / 2 + n[1])) else LineString(list(q.coords)[::-1]))
    return out


def _senda(dib: Dibujo, m: dict) -> None:
    """Bastones a lo largo del tránsito, repartidos de cordón a cordón."""
    (ax, az), (bx, bz) = m["de"], m["a"]
    ln = math.dist(m["de"], m["a"])
    u = ((bx - ax) / ln, (bz - az) / ln)
    n = max(3, round(ln / m.get("cada", 1.0)))
    giro = math.atan2(u[0], -u[1])
    for k in range(n):
        s = ln * (k + 0.5) / n
        dib.cuadro("baston" if k * 7 % 3 else "baston_b", ax + u[0] * s, az + u[1] * s, giro + math.pi / 2, m.get("baston", 0.5), m.get("ancho", 3.0))
    if m.get("borde"):
        for lado in (-1, 1):
            o = lado * (m.get("ancho", 3.0) / 2 + 0.25)
            dib.tira(m["borde"], LineString([m["de"], m["a"]]), o - 0.07, o + 0.07, 1.7 * lado)


def _ancho_libre(g: LineString, rodado, lado: int, paso: float = 3.0) -> tuple[float, list]:
    """(distancia habitual del eje al cordón de ese lado, [(s, distancia)...]). En las bocacalles la distancia salta."""
    out = []
    for k in range(int(g.length / paso) + 1):
        s = min(k * paso, g.length)
        p, a, b = g.interpolate(s), g.interpolate(max(0, s - 0.5)), g.interpolate(min(g.length, s + 0.5))
        ln = math.hypot(b.x - a.x, b.y - a.y) or 1.0
        n = (-(b.y - a.y) / ln * lado, (b.x - a.x) / ln * lado)
        ray = LineString([(p.x, p.y), (p.x + n[0] * 16, p.y + n[1] * 16)]).intersection(rodado)
        partes = [q for q in getattr(ray, "geoms", [ray]) if q.geom_type == "LineString" and q.distance(p) < 0.05]
        out.append((s, max((q.length for q in partes), default=0.0)))
    v = sorted(d for _, d in out)
    return v[len(v) // 2], out


# ---------------------------------------------------------------- aplicación

def aplicar(spec: dict, feats: list, capas: list[tuple[dict, object]], log: list) -> dict:
    """Cambia los suelos de 'capas' ([(capas, área que cubren)...]) y devuelve los detalles, en coordenadas de zona."""
    via = {f.osm_id: f.geom for f in feats if f.geom.geom_type == "LineString"}
    tramos = [t for t in spec["tramos"] if t["estado"] in ("aplicado", "parcial")]
    antes = [unary_union([lay[k] for k in ("road", "parking") if k in lay]).area for lay, _ in capas]

    def suma(kinds):
        return unary_union([lay[k].intersection(area) for lay, area in capas for k in kinds if k in lay])
    entero = suma(RODADO).buffer(0.02).buffer(-0.02)
    firme = suma(VEREDAS)
    # 1) superficies: la primera que ocupa un lugar se lo queda
    usado, giros = Polygon(), {}
    zonas = []
    for t in tramos:
        for s in t.get("surface", {}).get("zonas", []):
            z = zona(via, s).difference(usado)
            zonas.append((t, s, z))
            usado = unary_union([usado, z])
    banq = []
    for t in tramos:
        for b in t.get("surface", {}).get("banquina", []):
            banq.append(_banquina(via, b, entero))
    banquina = unary_union([b[0] for b in banq])
    for lay, _ in capas:
        for t, s, z in zonas:
            tipo = s["tipo"]
            if tipo == "igual":
                continue
            if tipo not in SUELOS:
                raise ValueError(f"calzada.json: superficie desconocida {tipo}")
            if "giro" in s:
                giros[tipo] = s["giro"]
            for k in s.get("sobre", ["road"]):
                parte = lay[k].intersection(z) if k in lay else Polygon()
                if parte.is_empty:
                    continue
                lay[tipo] = unary_union([lay.get(tipo, Polygon()), parte])
                lay[k] = lay[k].difference(z)
        if not banquina.is_empty:
            for k in ("road",) + SUELOS[:4]:
                if k in lay and lay[k].intersects(banquina):
                    lay["road_banquina"] = unary_union([lay.get("road_banquina", Polygon()), lay[k].intersection(banquina)])
                    lay[k] = lay[k].difference(banquina)
        for k in SUELOS:
            lay.setdefault(k, Polygon())
    despues = [unary_union([lay[k] for k in ("road", "parking") + SUELOS]).area for lay, _ in capas]
    for a, b in zip(antes, despues):
        if abs(a - b) > 0.5:
            raise ValueError(f"calzada.json cambió el tamaño de la calzada: {a:.1f} -> {b:.1f} m2")

    # 2) detalles
    dib = Dibujo(entero)
    cordon, lomadas = [], []
    for t in tramos:
        for s in t.get("surface", {}).get("zonas", []):
            if s.get("borde"):                      # costura donde cambia el material, para que no sea un corte seco
                iguales = unary_union([q for _, o, q in zonas if o["tipo"] == s["tipo"]]).buffer(0.05)
                linde = zona(via, s).boundary.intersection(entero.buffer(-0.05)).difference(iguales.buffer(-0.35))
                linde = linemerge(linde) if linde.geom_type == "MultiLineString" else linde
                for q in getattr(linde, "geoms", [linde]):
                    if q.geom_type == "LineString" and q.length > 1.0:
                        dib.tira(s["borde"], q, -0.4, 0.4)
        w = t.get("wearProfile", {})
        for c in w.get("cuneta", []):
            for q in _bordes(entero, firme, zona(via, c)):
                dib.tira("cuneta", q, 0.0, c.get("mide", 0.8), q.coords[0][0] % 6)
        for j in w.get("juntas", []):
            g = eje(via, j)
            for o in j.get("largo", [0.0]):
                dib.tira("junta_placa", g, o - 0.2, o + 0.2)
            n = int(g.length / j["cada"])
            for k in range(1, n):
                s = k * j["cada"]
                p, a, b = g.interpolate(s), g.interpolate(s - 0.4), g.interpolate(s + 0.4)
                f = ((b.x - a.x) / 0.8, (b.y - a.y) / 0.8)
                h = j["ancho"] / 2
                dib.tira("junta_placa", LineString([(p.x + f[1] * h, p.y - f[0] * h), (p.x - f[1] * h, p.y + f[0] * h)]), -0.2, 0.2, k * 1.9)
        for m in t.get("markings", []):
            tipo = m["tipo"]
            if tipo == "cordon":
                cordon.append((LineString(m["linea"]).buffer(m.get("radio", 1.2), cap_style="flat"), COLOR[m["color"]]))
            elif tipo == "senda":
                _senda(dib, m)
            elif tipo == "linea":
                g = eje(via, m["eje"])
                for o in m["a"]:
                    dib.tira(m["pintura"], g, o - m.get("ancho", 0.12) / 2, o + m.get("ancho", 0.12) / 2, 2.3 * o)
            elif tipo == "cocheras":
                (ax, az), (bx, bz) = m["de"], m["a"]
                ln = math.dist(m["de"], m["a"])
                for k in range(int(ln / m["cada"]) + 1):
                    s = k * m["cada"] / ln
                    x, z = ax + (bx - ax) * s, az + (bz - az) * s
                    q = LineString([(x, z), (x + math.cos(m["giro"]) * m["largo"], z + math.sin(m["giro"]) * m["largo"])])
                    dib.tira("linea_blanca", q, -0.06, 0.06, k * 1.3)
            elif tipo != "existente":
                raise ValueError(f"calzada.json: marca desconocida {tipo}")
        for d in t.get("localDefects", []):
            if "linea" in d:
                h = d["ancho"] / 2
                dib.tira(d["tipo"], LineString(d["linea"]), -h, h)
            else:
                dib.cuadro(d["tipo"], *d["en"], math.radians(d.get("giro", 0)), d["largo"], d["ancho"])
        lomadas += [{"id": s["id"], **s} for s in t.get("speedCalming", []) if s.get("tipo") == "lomada"]
    for z, grava, linea in banq:
        for q in grava:
            dib.tira("grava", q, 0.0, 1.1, q.coords[0][1] % 5)
        for q in linea:
            dib.tira("linea_blanca", q, -0.06, 0.06)
    for x in lomadas:
        x["zona"] = LineString([x["de"], x["a"]]).buffer(x["meseta"] / 2 + x["rampa"], cap_style="flat")
    # nada pintado ni agrietado debajo de la lomada
    for x in lomadas:
        dib.tris = {k: [p for p in v if not Polygon([q[:2] for q in p]).representative_point().within(x["zona"])] for k, v in dib.tris.items()}
    log.append("calzada: " + ", ".join(f"{len(v)} {k}" for k, v in dib.tris.items() if v) + f", {len(lomadas)} lomada(s)")
    return {"tris": dib.tris, "cordon": cordon, "rodado": prep(entero.buffer(0.02)), "firme": prep(firme), "lomadas": lomadas, "giro": giros}


def _banquina(via: dict, b: dict, entero) -> tuple:
    """Banquina de tierra en el borde de la calzada: (superficie, bordes para la grava, líneas blancas). Se corta en las bocacalles."""
    g = eje(via, b)
    sup, grava, linea = [], [], []
    for lado in b.get("lados", [1, -1]):
        med, muestras = _ancho_libre(g, entero, lado)
        tramo: list = []
        for s, d in muestras + [(g.length + 9, 0.0)]:
            if abs(d - med) < 1.3 and s <= g.length:
                tramo.append((s, d))
                continue
            if len(tramo) > 3:
                def corrida(menos):
                    out = []
                    for q, dd in tramo:
                        p, a, c = g.interpolate(q), g.interpolate(max(0, q - 0.5)), g.interpolate(min(g.length, q + 0.5))
                        ln = math.hypot(c.x - a.x, c.y - a.y) or 1.0
                        o = (dd - menos) * lado
                        out.append((p.x - (c.y - a.y) / ln * o, p.y + (c.x - a.x) / ln * o))
                    return out
                m = b["mide"]
                dentro, fuera = corrida(m), corrida(-0.4)
                sup.append(Polygon(dentro + fuera[::-1]).buffer(0))
                ln = LineString(dentro)
                # la grava avanza hacia el eje: con lado +1 el eje queda del lado negativo
                grava.append(ln if lado < 0 else LineString(dentro[::-1]))
                linea.append(LineString(corrida(m + 0.95)))
            tramo = []
    return unary_union(sup), grava, linea


def a_celda(c: dict, cbox, cx: float, cz: float, cal: dict) -> None:
    """Agrega a la celda ya armada sus detalles, el cordón pintado y la lomada, en coordenadas locales."""
    x0, z0, x1, z1 = cbox.bounds
    out: dict = {}

    def mia(x, z):
        return x0 <= x < x1 and z0 <= z < z1
    det = []
    for name in ORDEN:
        flat = []
        for p in cal["tris"][name]:
            if mia(sum(q[0] for q in p) / 3, sum(q[1] for q in p) / 3):
                for q in p:
                    flat += [round(q[0] - cx, 2), round(q[1] - cz, 2), round(q[2], 3), round(q[3], 3)]
        if flat:
            det.append([name, flat])
    if det:
        out["detalle"] = det
    borde = _cordon(c, cx, cz, cal)
    if borde:
        out["cordon"] = borde
    lom = []
    for x in cal["lomadas"]:
        if mia((x["de"][0] + x["a"][0]) / 2, (x["de"][1] + x["a"][1]) / 2):
            lom.append({"id": x["id"], "de": [round(x["de"][0] - cx, 2), round(x["de"][1] - cz, 2)], "a": [round(x["a"][0] - cx, 2), round(x["a"][1] - cz, 2)],
                        "alto": x["alto"], "rampa": x["rampa"], "meseta": x["meseta"]})
    if lom:
        out["lomada"] = lom
    giro = {k: round(v, 4) for k, v in cal["giro"].items() if c["ground"].get(k)}
    if giro:
        out["giro"] = giro
    if out:
        c["calzada"] = out


def _cordon(c: dict, cx: float, cz: float, cal: dict) -> list:
    """[x1, z1, x2, z2, nx, nz, color]: los mismos bordes de vereda que levanta el juego, donde el relevamiento los vio pintados."""
    cerca = [(z, col) for z, col in cal["cordon"] if z.intersects(box(cx - 125.5, cz - 125.5, cx + 125.5, cz + 125.5))]
    out = []
    if not cerca:
        return out
    for kind in VEREDAS:
        t = c["ground"].get(kind, [])
        lados: dict = {}
        for i in range(0, len(t) - 5, 6):
            p = [(t[i], t[i + 1]), (t[i + 2], t[i + 3]), (t[i + 4], t[i + 5])]
            for k in range(3):
                a, b = p[k], p[(k + 1) % 3]
                key = (a, b) if a < b else (b, a)
                lados[key] = None if key in lados else (a, b, p[(k + 2) % 3])
        for e in lados.values():
            if e is None:
                continue
            (ax, az), (bx, bz), q = e
            ln = math.dist((ax, az), (bx, bz))
            if ln < 0.02:
                continue
            n = ((bz - az) / ln, -(bx - ax) / ln)
            if n[0] * (q[0] - ax) + n[1] * (q[1] - az) > 0:
                n = (-n[0], -n[1])
            s = LineString([(ax + cx, az + cz), (bx + cx, bz + cz)])
            for z, col in cerca:                          # un mismo borde largo puede pasar por varios tramos pintados
                g = s.intersection(z)
                s = s.difference(z)
                for h in getattr(g, "geoms", [g]):
                    if h.geom_type != "LineString" or h.length < 0.05:
                        continue
                    (px, pz), (rx, rz) = h.coords[0], h.coords[-1]
                    m = Point((px + rx) / 2 + n[0] * 0.2, (pz + rz) / 2 + n[1] * 0.2)
                    if not cal["rodado"].contains(m) or cal["firme"].contains(m):
                        continue
                    fila = [round(px - cx, 2), round(pz - cz, 2), round(rx - cx, 2), round(rz - cz, 2), round(n[0], 3), round(n[1], 3), col]
                    if fila not in out:                   # dos suelos de vereda pueden compartir el borde
                        out.append(fila)
    return out
