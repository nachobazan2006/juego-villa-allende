# Licencias y origen de recursos

| Recurso | Origen | Licencia | Notas |
|---|---|---|---|
| Datos de mapa (`data/raw/`, y derivados en `game/generated/`) | OpenStreetMap vía Overpass API (`overpass-api.de`), descarga única registrada en `data/raw/<zona>/meta.json` (fecha y consulta) | **ODbL 1.0** — © OpenStreetMap contributors — https://www.openstreetmap.org/copyright | Crédito visible en el juego (abajo a la derecha). Si se distribuye públicamente, la base derivada (`game/generated/`) debe ofrecerse bajo ODbL. |
| Edificios "inventados" | Generados por `tools/osm/buildings.py` (relleno de manzanas sin datos) | Propios del proyecto | Marcados `invented=true` en los datos. No son edificios reales. |
| Motor Godot 4.8 (incluido en el `.exe`) | godotengine.org / github.com/godotengine/godot, release `4.8-stable`, SHA512 verificado | MIT (+ licencias de terceros del motor: ver `COPYRIGHT.txt` de Godot) | |
| Fuente de la interfaz | Fuente por defecto incluida en Godot | Ver `COPYRIGHT.txt` de Godot | No se agregaron fuentes. |
| Modelos 3D (casas, árboles, auto, personaje) y colores | Generados por código en este proyecto (`game/world/`, `game/vehicles/`, `game/player/`) | Propios del proyecto | No se usan modelos, texturas ni sonidos externos. |
| Herramientas (no se distribuyen con el juego) | Python 3.12, shapely 2.2 (BSD-3), pytest 9 (MIT) | — | Sólo para preparar el mapa. |

No se usan tiles, APIs pagas ni datos de Google.
