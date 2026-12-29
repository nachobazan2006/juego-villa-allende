# Licencias y origen de recursos

| Recurso | Origen | Licencia | Notas |
|---|---|---|---|
| Datos de mapa (`data/raw/`, y derivados en `game/generated/`) | OpenStreetMap vía Overpass API (`overpass-api.de`), descarga única registrada en `data/raw/<zona>/meta.json` (fecha y consulta) | **ODbL 1.0** — © OpenStreetMap contributors — https://www.openstreetmap.org/copyright | Crédito visible en el juego (abajo a la derecha). Si se distribuye públicamente, la base derivada (`game/generated/`) debe ofrecerse bajo ODbL. |
| Edificios "inventados" | Generados por `tools/osm/buildings.py` (relleno de manzanas sin datos) | Propios del proyecto | Marcados `invented=true` en los datos. No son edificios reales. |
| Motor Godot 4.8 (incluido en el `.exe`) | godotengine.org / github.com/godotengine/godot, release `4.8-stable`, SHA512 verificado | MIT (+ licencias de terceros del motor: ver `COPYRIGHT.txt` de Godot) | |
| Fuente de la interfaz | Fuente por defecto incluida en Godot | Ver `COPYRIGHT.txt` de Godot | No se agregaron fuentes. |
| Modelos 3D (casas, árboles, auto, personaje, hitos del Poli, sierras) y colores | Generados por código en este proyecto (`game/world/`, `game/vehicles/`, `game/player/`) | Propios del proyecto | No se usan modelos, texturas ni sonidos externos. |
| Texturas (`game/textures/layers.png`) | Generadas por `tools/textures/make_textures.py` (Pillow) | Propias del proyecto | Dibujadas por código; no derivan de fotos. |
| Hitos del Poli (`data/corrections/polideportivo/landmarks.json`) | Ubicación aproximada cargada a mano a partir de la descripción y fotos del usuario | Propios del proyecto | Las fotos fueron sólo referencia: no están en el repositorio ni se distribuyen. |
| Herramientas (no se distribuyen con el juego) | Python 3.12, shapely 2.2 (BSD-3), pytest 9 (MIT), Pillow (MIT-CMU) | — | Sólo para preparar el mapa y las texturas. |

No se usan tiles, APIs pagas ni datos de Google.

## Referencias visuales (no incluidas)
- Capturas de Google Street View, fotos/videos del usuario y un video público de YouTube sobre el Polideportivo: usados sólo para ubicar y modelar a mano. Ninguna imagen ni cuadro entra al juego ni al repositorio.
- Foto aérea Esri World Imagery (fuente Vantor/WorldView-2, toma del 29-01-2026, servicio services.arcgisonline.com): mirada en el navegador sólo para medir posiciones en el predio (2026-12-29). No se descargó ni se guarda ninguna tesela; el plano `docs/polideportivo/plano.*` se dibuja únicamente con datos OSM y `landmarks.json`.
