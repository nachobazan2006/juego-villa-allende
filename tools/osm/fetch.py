"""Descarga única de OSM para una zona (Overpass API). Guarda datos crudos + meta con fecha y consulta.

Uso: python tools/osm/fetch.py --zone polideportivo [--force]
Nunca sobrescribe una descarga existente sin --force.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zone import ROOT, load_zone, bbox_deg  # noqa: E402

ENDPOINT = "https://overpass-api.de/api/interpreter"
USER_AGENT = "villa-allende-3d-prototype/0.1 (offline game prototype)"

QUERY_TEMPLATE = """[out:json][timeout:120];
(
  way["highway"]({bbox});
  way["building"]({bbox});
  relation["building"]({bbox});
  way["leisure"]({bbox});
  way["landuse"]({bbox});
  way["natural"]({bbox});
  way["amenity"]({bbox});
  relation["leisure"]({bbox});
  relation["landuse"]({bbox});
  node["natural"="tree"]({bbox});
  node["amenity"]({bbox});
  node["shop"]({bbox});
  node["tourism"]({bbox});
);
out body;
>;
out skel qt;
"""


def build_query(zone: dict) -> str:
    s, w, n, e = bbox_deg(zone, zone["size_m"] / 2 + zone["fetch_margin_m"])
    return QUERY_TEMPLATE.format(bbox=f"{s:.6f},{w:.6f},{n:.6f},{e:.6f}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zone", required=True)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    zone = load_zone(args.zone)
    raw_dir = ROOT / "data" / "raw" / zone["id"]
    meta_path = raw_dir / "meta.json"
    if meta_path.exists() and not args.force:
        print(f"Ya existe una descarga en {raw_dir}. Usá --force para bajar otra (se guarda aparte).")
        return 1
    raw_dir.mkdir(parents=True, exist_ok=True)
    if meta_path.exists():
        # Las descargas anteriores se conservan; su meta se archiva con el nombre de su archivo.
        old = json.loads(meta_path.read_text(encoding="utf-8"))
        meta_path.rename(raw_dir / f"meta_{Path(old['file']).stem}.json")

    query = build_query(zone)
    req = urllib.request.Request(
        ENDPOINT,
        data=urllib.parse.urlencode({"data": query}).encode(),
        headers={"User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        body = resp.read()
    data = json.loads(body)
    now = dt.datetime.now(dt.timezone.utc)
    fname = f"osm_{now:%Y%m%d_%H%M%S}.json"
    (raw_dir / fname).write_bytes(body)
    meta = {
        "file": fname,
        "downloaded_utc": now.isoformat(timespec="seconds"),
        "endpoint": ENDPOINT,
        "query": query,
        "osm_base_timestamp": data.get("osm3s", {}).get("timestamp_osm_base"),
        "element_count": len(data.get("elements", [])),
        "license": "ODbL 1.0 - (c) OpenStreetMap contributors - https://www.openstreetmap.org/copyright",
    }
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"OK {fname}: {meta['element_count']} elementos, base OSM {meta['osm_base_timestamp']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
