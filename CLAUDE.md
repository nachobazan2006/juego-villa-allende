# Villa Allende 3D — reglas para el agente

- Godot **4.8 estable**, renderer **Compatibility** (`gl_compatibility`), **GDScript tipado**. Python sólo en `tools/osm/`.
- Godot está en `C:\Godot\` (modo autocontenido). Python: `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`.
- PC objetivo con poca RAM (7,2 GB): nunca abrir editor y juego exportado a la vez durante una medición; cerrar lo que se abra.
- Carpetas: `data/raw/` (OSM crudo, no tocar), `data/corrections/` (manual, ningún script escribe ahí),
  `game/generated/` (salida regenerable de `build.py`). Regenerar nunca borra correcciones.
- Nueva zona = `data/zones/<id>.json` + `fetch.py --zone <id>` + `build.py --zone <id>` + `"zone"` en `game/config/game.json`. Sin código.
- Altura del terreno: sólo `Terrain.height_at()` (`game/core/terrain.gd`).
- Edificios (`game/buildings/styles/*.tres`), autos (`game/vehicles/defs/*.tres`) y misiones (`game/missions/defs/*.tres`) son datos.
- Un solo material compartido (`Meshes.shared_material()`, colores por vértice). No agregar materiales sin motivo.
- Crédito OSM visible siempre (`ui/hud.gd`). Todo recurso nuevo va a `LICENSES.md`. Decisiones a `docs/decisiones.md`.
- Mediciones: `run_bench.ps1` sobre el `.exe` exportado; resultados en `benchmarks/`. Metas: p95 ≤ 33 ms, < 1,5 GB, sin fugas.
  Distinguir siempre medido / estimado / no probado.

## Comandos
```
python tools/osm/build.py --zone polideportivo        # regenera el mapa
python -m pytest tools/osm/tests -q                    # pruebas del proceso
C:\Godot\Godot_v4.8-stable_win64_console.exe --headless --path game --export-release "Windows Desktop" ../export/VillaAllende.exe
.\run_bench.ps1 -Label etapaN -Mode real|simulated|empty -Minutes 10
```
