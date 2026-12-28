# Informe de calidad — Polideportivo Villa Allende

- Descarga: `osm_20261228_021457.json` (2026-12-28T02:14:57+00:00), base OSM 2026-12-28T02:13:09Z
- Área de juego: 500 × 500 m (0.25 km²), 4 celdas de 250 m
- Elementos descargados: 972 (incluye margen de 80 m)

## Calles (descarga completa, antes de recortar)

| tipo | tramos | km | ancho usado (m) |
|---|---:|---:|---:|
| secondary | 39 | 3.45 | 9.0 |
| residential | 35 | 7.82 | 7.0 |
| footway | 10 | 1.02 | 2.0 |
| service | 10 | 0.97 | 4.5 |
| tertiary | 5 | 1.83 | 8.0 |
| raceway | 3 | 0.35 | 6.0 |
| path | 3 | 0.11 | 1.8 |
| living_street | 2 | 0.20 | 6.0 |
| secondary_link | 1 | 0.06 | 6.0 |

- Calles de autos sin nombre: 5
- Ignoradas en el prototipo: {'tunel': 1} (los puentes se dibujan a nivel del suelo)
- Grafo de conducción (dentro del área): 179 nodos, 183 tramos, 17 esquinas con nombre
- Superficie (incluye margen de descarga): calzada 10.63 ha, vereda 6.20 ha

## Edificios

- De OSM: **17** (densidad 68 por km² en el área de juego)
- Altura de OSM: height=0, building:levels=0, por defecto según tipo=17, corrección manual=0
- Tipos OSM: {'yes': 15, 'roof': 1, 'commercial': 1}
- **Inventados** (relleno de manzanas vacías, `invented=true`): **308**

## Suelos

- water: 0.00 ha
- pitch: 0.50 ha
- parking: 0.21 ha
- forest: 0.00 ha
- green: 1.54 ha
- Árboles (OSM + dispersos): 278

## Evaluación

- ⚠ Muy pocos edificios en OSM (17): el barrio se ve gracias al relleno inventado.
- ⚠ 0% de edificios OSM con altura real.
- ✓ Red vial: 183 tramos.

Datos © OpenStreetMap contributors, ODbL — https://www.openstreetmap.org/copyright
