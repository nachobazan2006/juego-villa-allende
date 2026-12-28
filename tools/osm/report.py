"""Informe de calidad de los datos OSM de una zona (Markdown)."""
from __future__ import annotations

from collections import Counter

from roads import ROAD_WIDTH, PATH_WIDTH, is_skipped


def make_report(zone: dict, meta: dict, features, buildings: list[dict], invented: list[dict],
                graph: dict, cells: list[dict], trees: int, surfaces: dict, ground: dict) -> str:
    area_km2 = (zone["size_m"] / 1000) ** 2
    hw_len: Counter = Counter()
    hw_n: Counter = Counter()
    skipped: Counter = Counter()
    unnamed = 0
    for f in features:
        hw = f.tags.get("highway")
        if not hw or f.geom.geom_type != "LineString":
            continue
        reason = is_skipped(f.tags)
        if reason:
            skipped[reason] += 1
            continue
        hw_len[hw] += f.geom.length
        hw_n[hw] += 1
        if hw in ROAD_WIDTH and not f.tags.get("name") and hw not in ("service", "raceway", "track"):
            unnamed += 1
    src = Counter(b["h_src"] for b in buildings)
    osm_n = len(buildings)
    lines = [
        f"# Informe de calidad — {zone['name']}",
        "",
        f"- Descarga: `{meta['file']}` ({meta['downloaded_utc']}), base OSM {meta['osm_base_timestamp']}",
        f"- Área de juego: {zone['size_m']} × {zone['size_m']} m ({area_km2:.2f} km²), {len(cells)} celdas de {zone['cell_m']} m",
        f"- Elementos descargados: {meta['element_count']} (incluye margen de {zone['fetch_margin_m']} m)",
        "",
        "## Calles (descarga completa, antes de recortar)",
        "",
        "| tipo | tramos | km | ancho usado (m) |",
        "|---|---:|---:|---:|",
    ]
    for hw, n in hw_n.most_common():
        w = ROAD_WIDTH.get(hw, PATH_WIDTH.get(hw, "—"))
        lines.append(f"| {hw} | {n} | {hw_len[hw] / 1000:.2f} | {w} |")
    lines += [
        "",
        f"- Calles de autos sin nombre: {unnamed}",
        f"- Ignoradas en el prototipo: {dict(skipped) or 'ninguna'} (los puentes se dibujan a nivel del suelo)",
        f"- Grafo de conducción (dentro del área): {len(graph['nodes'])} nodos, {len(graph['edges'])} tramos, "
        f"{len(graph['corners'])} esquinas con nombre",
        f"- Superficie (incluye margen de descarga): calzada {surfaces['road'].area / 1e4:.2f} ha, vereda {surfaces['sidewalk'].area / 1e4:.2f} ha",
        "",
        "## Edificios",
        "",
        f"- De OSM: **{osm_n}** (densidad {osm_n / area_km2:.0f} por km² en el área de juego)",
        f"- Altura de OSM: height={src.get('height', 0)}, building:levels={src.get('levels', 0)}, "
        f"por defecto según tipo={src.get('default', 0)}, corrección manual={src.get('correction', 0)}",
        f"- Tipos OSM: {dict(Counter(b['kind'] for b in buildings))}",
        f"- **Inventados** (relleno de manzanas vacías, `invented=true`): **{len(invented)}**",
        "",
        "## Suelos",
        "",
    ]
    for k, g in ground.items():
        if not k.startswith("_"):
            lines.append(f"- {k}: {g.area / 1e4:.2f} ha")
    lines += [
        f"- Árboles (OSM + dispersos): {trees}",
        "",
        "## Evaluación",
        "",
    ]
    pct = 0 if osm_n == 0 else 100 * (src.get("height", 0) + src.get("levels", 0)) / osm_n
    verdict = []
    if osm_n < 30:
        verdict.append(f"- ⚠ Muy pocos edificios en OSM ({osm_n}): el barrio se ve gracias al relleno inventado.")
    verdict.append(f"- {'⚠' if pct < 20 else '✓'} {pct:.0f}% de edificios OSM con altura real.")
    verdict.append(f"- {'✓' if len(graph['edges']) > 50 else '⚠'} Red vial: {len(graph['edges'])} tramos.")
    lines += verdict
    lines.append("")
    lines.append("Datos © OpenStreetMap contributors, ODbL — https://www.openstreetmap.org/copyright")
    return "\n".join(lines) + "\n"
