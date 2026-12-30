# Informe de calidad — Polideportivo Villa Allende

- Descarga: `osm_20261230_005348.json` (2026-12-30T00:53:48+00:00), base OSM 2026-12-30T00:51:32Z
- Área de juego: 1000 × 1000 m (1.00 km²), 42 celdas de 250 m
- Elementos descargados: 2777 (incluye margen de 80 m)

## Calles (descarga completa, antes de recortar)

| tipo | tramos | km | ancho usado (m) |
|---|---:|---:|---:|
| residential | 113 | 24.28 | 7.0 |
| secondary | 46 | 5.44 | 9.0 |
| footway | 40 | 2.27 | 2.0 |
| tertiary | 29 | 4.80 | 8.0 |
| service | 22 | 1.71 | 4.5 |
| living_street | 6 | 0.52 | 6.0 |
| raceway | 3 | 0.35 | 3.0 |
| path | 3 | 0.11 | 1.8 |
| steps | 3 | 0.01 | 2.0 |
| secondary_link | 1 | 0.06 | 6.0 |
| tertiary_link | 1 | 0.01 | 6.0 |

- Calles de autos sin nombre: 34
- Ignoradas en el prototipo: {'tunel': 1} (los puentes se dibujan a nivel del suelo)
- Grafo de conducción (dentro del área): 1489 nodos, 1666 tramos, 208 esquinas con nombre
- Superficie (incluye margen de descarga): calzada 26.25 ha, vereda 15.78 ha

## Edificios

- De OSM: **130** (densidad 130 por km² en el área de juego)
- Altura de OSM: height=1, building:levels=2, por defecto según tipo=20, corrección manual=0
- Tipos OSM: {'school': 4, 'yes': 16, 'roof': 1, 'commercial': 1, 'public': 1, 'fachada': 82, 'sport': 1, 'shop': 24}
- **Inventados** (relleno de manzanas vacías, `invented=true`): **1453**

## Suelos

- marking: 0.02 ha
- water: 0.04 ha
- rubber: 0.00 ha
- ladrillo: 0.00 ha
- lajas: 0.04 ha
- concrete: 0.20 ha
- dirt: 0.00 ha
- gravel: 0.11 ha
- plaza: 0.00 ha
- walkway: 0.01 ha
- pitch: 0.74 ha
- parking: 0.18 ha
- forest: 0.00 ha
- green: 3.11 ha
- Árboles (OSM + dispersos): 3993

## Evaluación

- ⚠ 2% de edificios OSM con altura real.
- ✓ Red vial: 1666 tramos.

Datos © OpenStreetMap contributors, ODbL — https://www.openstreetmap.org/copyright

## Limpieza de calles y senderos

- fachada/resto_toldo_verde: fondo 18 -> 13 m para no pisar la calle
- fachada/casa_pollos: fondo 14 -> 8 m para no pisar la calle
- fachada/las_lenas: fondo 14 -> 11.5 m para no pisar la calle
- fachada/resto_318: corrida 20 m (fondo 18 m) para no pisar la calle
- fachada/estacion_azcuenaga: corrida 11 m (fondo 16 m) para no pisar la calle
- fachada/esquina_vende: sacada, no entra sin pisar la calle
- relation/14351140: huella recortada 20.5 m² sobre la vía pública
- way/1244112717: huella recortada 0.7 m² sobre la vía pública
- way/1244112719: huella recortada 22.7 m² sobre la vía pública
- way/1244112725: huella recortada 69.0 m² sobre la vía pública
- way/1244112732: huella recortada 2.6 m² sobre la vía pública
- way/1302627428: huella recortada 1.9 m² sobre la vía pública
- way/1458971085: huella recortada 24.8 m² sobre la vía pública
- place/SPORT VILLA ALLENDE: corrido 11 m para no pisar la calle
- árboles y postes: 43 corridos y 1 sacados por pisar calles, veredas, senderos o edificios
- árboles sacados de las veredas de enfrente del predio: 114
- way/1458971085: huella recortada 24.8 m² sobre la vía pública
- way/329915055: huella recortada 0.7 m² sobre la vía pública
- way/968219889: huella recortada 2.4 m² sobre la vía pública
- árboles y postes: 10 corridos y 0 sacados por pisar calles, veredas, senderos o edificios
- fachada/rio_7sentidos_norte: fondo 9.5 -> 7.5 m para no pisar la calle
- fachada/rio_7sentidos_sur: fondo 38 -> 36 m para no pisar la calle
- árbol en s=1.1185 t=-1.632: cae sobre la calle o la vereda, no se pone
- árbol en s=0.65939 t=-1.51695: cae sobre la calle o la vereda, no se pone
- árbol en s=0.67217 t=-1.52347: cae sobre la calle o la vereda, no se pone
