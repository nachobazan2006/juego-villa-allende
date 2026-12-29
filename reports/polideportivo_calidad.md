# Informe de calidad — Polideportivo Villa Allende

- Descarga: `osm_20261228_025744.json` (2026-12-28T02:57:44+00:00), base OSM 2026-12-28T02:56:17Z
- Área de juego: 500 × 500 m (0.25 km²), 4 celdas de 250 m
- Elementos descargados: 1003 (incluye margen de 80 m)

## Calles (descarga completa, antes de recortar)

| tipo | tramos | km | ancho usado (m) |
|---|---:|---:|---:|
| residential | 42 | 7.48 | 7.0 |
| secondary | 35 | 3.68 | 9.0 |
| footway | 8 | 0.99 | 2.0 |
| service | 8 | 0.60 | 4.5 |
| tertiary | 4 | 0.82 | 8.0 |
| raceway | 3 | 0.35 | 3.0 |
| path | 2 | 0.06 | 1.8 |
| secondary_link | 1 | 0.06 | 6.0 |
| living_street | 1 | 0.10 | 6.0 |

- Calles de autos sin nombre: 4
- Ignoradas en el prototipo: {'tunel': 1} (los puentes se dibujan a nivel del suelo)
- Grafo de conducción (dentro del área): 181 nodos, 187 tramos, 21 esquinas con nombre
- Superficie (incluye margen de descarga): calzada 9.45 ha, vereda 5.30 ha

## Edificios

- De OSM: **71** (densidad 284 por km² en el área de juego)
- Altura de OSM: height=0, building:levels=0, por defecto según tipo=18, corrección manual=0
- Tipos OSM: {'school': 1, 'yes': 15, 'roof': 1, 'commercial': 1, 'fachada': 39, 'sport': 1, 'shop': 13}
- **Inventados** (relleno de manzanas vacías, `invented=true`): **348**

## Suelos

- marking: 0.01 ha
- water: 0.00 ha
- rubber: 0.00 ha
- concrete: 0.00 ha
- dirt: 0.00 ha
- gravel: 0.00 ha
- plaza: 0.00 ha
- walkway: 0.00 ha
- pitch: 0.00 ha
- parking: 0.18 ha
- forest: 0.00 ha
- green: 2.08 ha
- Árboles (OSM + dispersos): 993

## Evaluación

- ⚠ 0% de edificios OSM con altura real.
- ✓ Red vial: 187 tramos.

Datos © OpenStreetMap contributors, ODbL — https://www.openstreetmap.org/copyright
