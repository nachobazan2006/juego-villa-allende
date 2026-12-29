# Villa Allende 3D — reglas para el agente

- Godot **4.8 estable**, renderer **Compatibility** (`gl_compatibility`), **GDScript tipado**. Python sólo en `tools/` (mapa en `tools/osm/`, texturas en `tools/textures/`).
- Godot está en `C:\Godot\` (modo autocontenido). Python: `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`.
- PC objetivo con poca RAM (7,2 GB): nunca abrir editor y juego exportado a la vez durante una medición; cerrar lo que se abra.
- Carpetas: `data/raw/` (OSM crudo, no tocar), `data/corrections/` (manual, ningún script escribe ahí),
  `game/generated/` (salida regenerable de `build.py`). Regenerar nunca borra correcciones.
- Nueva zona = `data/zones/<id>.json` + `fetch.py --zone <id>` + `build.py --zone <id>` + `"zone"` en `game/config/game.json`. Sin código.
- Altura del terreno: sólo `Terrain.height_at()` (`game/core/terrain.gd`).
- Edificios (`game/buildings/styles/*.tres`), autos (`game/vehicles/defs/*.tres`) y misiones (`game/missions/defs/*.tres`) son datos.
- Dos materiales compartidos (`Meshes.shared_material()` opaco y `Meshes.cutout_material()` recortado) sobre un arreglo de
  texturas 128×128 pintadas (`game/textures/layers.png`, regenerar con `python tools/textures/make_textures.py`); color de vértice = tinte.
  No agregar materiales sin motivo (excepción documentada: sierras sin niebla y letras del cartel).
- Capas visuales y calidad (baja/media): `game/config/visual.json` (o `-- --calidad=baja`).
- Hitos a mano de la zona: `data/corrections/<zona>/landmarks.json` (posiciones relativas al predio, s/t).
- Frentes de comercios relevados: `data/corrections/<zona>/comercios.json` (dibujo en `game/world/facades.gd`; plano: `python tools/osm/plano_comercios.py --zone <zona>`).
- Maqueta 3D de un predio (prevalece sobre los hitos adentro): `data/corrections/<zona>/maqueta.json` + GLB (`tools/osm/maqueta.py`, dibujo `game/world/maqueta_mesh.gd`).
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
