"""Plano de revisión de los comercios de Av. Sáenz Peña: alzado de cada cuadra (como se ve desde el Poli) a escala.

Uso: python tools/osm/plano_comercios.py --zone polideportivo  ->  docs/polideportivo/comercios_plano.png
Sur a la izquierda, norte a la derecha (mirando hacia el oeste desde la vereda del Poli). Rojo = dudoso.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from zone import ROOT

PX = 10.0         # px por metro
LEN = 404.1117    # largo del predio (marco de landmarks)


def _font(sz: int):
    for f in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def _hex(h: str, k: float = 1.0):
    h = h.lstrip("#")
    return tuple(int(min(255, int(h[i:i + 2], 16) * k)) for i in (0, 2, 4))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zone", required=True)
    a = ap.parse_args()
    spec = json.loads((ROOT / "data/corrections" / a.zone / "comercios.json").read_text("utf-8"))
    eds = spec["edificios"]
    # cuadras: se corta donde hay un hueco (calle) entre edificios
    rows, cur = [], [eds[0]]
    for e in eds[1:]:
        if cur[-1]["s1"] - e["s0"] > 0.01:
            rows.append(cur)
            cur = [e]
        else:
            cur.append(e)
    rows.append(cur)
    names = {0: "Cuadras 400 y 300: Sport Club → Rivera Indarte (sin calle entre medio)", 1: "Cuadra 200: Rivera Indarte → Azcuénaga",
             2: "Cuadra 100: Azcuénaga → hacia Dean Funes (hasta Wonder; lo que sigue al norte no está en las capturas)"}
    f_t, f_s, f_n = _font(22), _font(13), _font(11)
    row_h = int(12 * PX) + 170
    maxlen = max((r[0]["s0"] - r[-1]["s1"]) * LEN for r in rows)
    W = int(maxlen * PX) + 80
    img = Image.new("RGB", (W, row_h * len(rows) + 110), (250, 249, 246))
    d = ImageDraw.Draw(img)
    d.text((20, 15), "Comercios de Av. Sáenz Peña frente al Poli — alzado desde el Poli (sur ← → norte). Escala 1 m = 10 px. "
                     "Rojo: dudoso.", fill=(30, 30, 30), font=f_t)
    for ri, r in enumerate(rows):
        y0 = 70 + ri * row_h
        base = y0 + row_h - 100
        s_start = r[0]["s0"]
        d.text((20, y0), names.get(ri, f"Tramo {ri + 1}") + f"   s {r[0]['s0']:.3f} → {r[-1]['s1']:.3f}", fill=(40, 40, 40), font=f_s)
        d.line([(30, base), (30 + (s_start - r[-1]["s1"]) * LEN * PX, base)], fill=(60, 60, 60), width=2)
        for ei, e in enumerate(r):
            lab_y = base + 4 + (ei % 3) * 30
            x0 = 30 + (s_start - e["s0"]) * LEN * PX
            x1 = 30 + (s_start - e["s1"]) * LEN * PX
            h = e["h"] * PX
            col = _hex(e["pared"])
            d.rectangle([x0, base - h, x1, base], fill=col, outline=(40, 40, 40))
            if e.get("plantas", 1) == 2:
                d.line([(x0, base - h / 2), (x1, base - h / 2)], fill=_hex(e["pared"], 0.7), width=1)
            tot = sum(u["w"] for u in e["locales"])
            ux = x0
            for u in e["locales"]:
                uw = (x1 - x0) * u["w"] / tot
                fr = u.get("frente", "vidriera")
                if fr not in ("pared", "patio"):
                    gh = min(3.0 * PX, h * 0.7)
                    gcol = {"vidriera": (120, 160, 185), "vidriera_oscura": (50, 60, 70), "puerta_vidrio": (140, 175, 195),
                            "cortina": (190, 60, 60), "reja": (170, 170, 175), "puerta": (110, 75, 45), "casa": (110, 75, 45),
                            "ventanas": (90, 120, 150), "arco": (110, 75, 45)}.get(fr, (120, 160, 185))
                    d.rectangle([ux + 3, base - gh, ux + uw - 3, base - 2], fill=gcol)
                if fr == "patio":
                    d.rectangle([ux, base - 0.8 * PX, ux + uw, base], fill=(205, 200, 190), outline=(90, 90, 90))
                    d.text((ux + 4, base - 2.6 * PX), "patio", fill=(60, 60, 60), font=f_n)
                if "toldo" in u:
                    t = u["toldo"]
                    c = _hex(t["c"] if isinstance(t, dict) else t)
                    d.rectangle([ux + 2, base - 3.3 * PX, ux + uw - 2, base - 2.9 * PX], fill=c)
                cs = u.get("cartel")
                if cs or "cartel_sin_texto" in u:
                    bg = _hex(cs["bg"]) if cs else _hex(u["cartel_sin_texto"])
                    sy = base - (min(h, 4.2 * PX) if not (cs and cs.get("alto")) else h - 0.4 * PX)
                    d.rectangle([ux + 3, sy - 0.9 * PX, ux + uw - 3, sy], fill=bg, outline=(30, 30, 30))
                    if cs:
                        d.text((ux + 5, sy - 0.9 * PX + 1), cs["t"], fill=_hex(cs["fg"]), font=f_n)
                ux += uw
            if "franja" in e:
                fz = e["franja"]
                d.rectangle([x0, base - h, x1, base - h + 1.0 * PX], fill=_hex(fz["c"]))
                d.text((x0 + 6, base - h + 1), fz["t"], fill=_hex(fz["fg"]), font=f_s)
            if "letras" in e:
                d.text((x0 + 4, base - h - 16), e["letras"]["t"], fill=(60, 40, 30), font=f_s)
            label = e["id"].replace("_", " ")
            d.line([(x0 + 1, base), (x0 + 1, lab_y)], fill=(150, 150, 150))
            d.text((x0 + 3, lab_y), label, fill=(200, 0, 0) if e.get("dudoso") else (40, 40, 40), font=f_n)
            d.text((x0 + 3, lab_y + 12), f"{(e['s0'] - e['s1']) * LEN:.1f} m · {e['h']:.1f} m", fill=(90, 90, 90), font=f_n)
            if e.get("dudoso"):
                d.text((x0 + 3 + 7 * len(label), lab_y - 2), "?", fill=(200, 0, 0), font=f_s)
    out = ROOT / "docs" / "polideportivo" / "comercios_plano.png"
    img.save(out)
    print("OK", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
