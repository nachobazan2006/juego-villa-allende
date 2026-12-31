# Villa Allende 3D — guía para el agente

Juego 3D en tercera persona, "onda GTA" con estética PS2, sobre 1 × 1 km de Villa Allende (Córdoba) alrededor del Polideportivo Atilio Minoldo, más una franja hasta el VAS (`recorrido.json`, versión simple a detallar con fotos; ya detalladas las dos rotondas y sus estaciones: `rotondas.json`; el VAS y Vidón Bar, donde se puede entrar: `tools/osm/obras.py`, con el interior del VAS en `tools/osm/obras_vas.py` y sus locales en `vas_comercios.json`; e Hipólito Yrigoyen, costanera, puente Alsina, salón de piedra y Maluf: `tools/osm/obras_yrigoyen.py`; comercios, casas y mural entre Maipú y Alsina: `tools/osm/obras_costanera.py`).
Sin conexión, sin APIs pagas. Responder al usuario en español rioplatense y corto.

**Antes de tocar algo, leer [`AGENTS.md`](AGENTS.md):** ramas, sectores de cada uno y archivos generados que no van en un pull request.

## Estado (30/12/2026)

- **MVP completo en sus 5 etapas** (piñas y vida, autos, peatones, mapa de 1 km, tráfico) más la pasada estética PS2 y los comercios relevados.
- **Lo último está en la rama `misiones`** (sale de `vida-semaforos-sonidos-mapa`; suma misiones, diálogos, plata, guardado, menú y luz nueva a la pelea nueva, los gráficos de la decisión 80, la iglesia y la casa del personaje). `main` va atrás: todavía no se integró. Commit, push o merge sólo si el usuario lo pide.
- Última corrida (30/12): 81 pruebas rápidas del mapa y `traffic_check` sin fallas. `test_build_real` y los otros chequeos pasaron antes de sumar la casa del personaje; con ella no se repitieron.
- **Rendimiento medido** el 30/12 en la PC objetivo, sin la casa: 16 a 22 ms por cuadro en promedio y p95 de 25 a 33 ms en ocho lugares; unos 370 MB de video.
- `docs/estado.md` quedó en la v12 (anterior al MVP): si contradice a este archivo, vale este.

### Funciona
- **A pie:** caminar, correr, saltar, pelea con golpes de cuerpo entero, patadas al que está en el piso (decisiones 78 y 79), vida con recuperación, K.O. y reaparición, sparring en el Poli.
- **Autos:** catorce modelos y quince colores en estacionados y tráfico, manejables (E sube/baja), choques con abolladura y motor fundido, atropellos. Se les puede pegar y al conductor se lo saca con animación.
- **Motos:** 110 y 250, en el tránsito y estacionadas, con el conductor a la vista (decisión 75).
- **Peatones:** 16 vecinos (28 modelos propios, decisiones 63 y 83) por veredas y cruces, más 8 sentados en las terrazas del Poli, cantidad que cambia según la hora; hay parejas, grupitos que charlan, gente con el celular y esperando en las paradas (decisión 98); esquivan, escapan o pelean (35 %).
- **Tráfico:** 14 autos (9 en calidad baja); frenan, ceden, rodean abandonados y se pueden robar. Respetan los semáforos de la Goycoechea (decisión 73).
- **Sonidos y mapa:** motores, bocina (H), golpes, pasos y ambiente; radar y mapa grande (M).
- **Misiones** A→B, HUD (F3 muestra métricas y posición) y borde del mapa cerrado.
- **Día y noche:** 24 min por día, luces en calles, Poli, locales y autos (decisión 66). T = +1 hora; `-- --hora=22` la fija.
- **Fachadas relevadas:** Sáenz Peña, Lo de Pablo, Río de Janeiro (lado este), Santander, Chuii, Shell, plazoleta y Mercadito.

### Pendiente
1. Punta norte del Poli: hecha hasta X 80 m sobre Sáenz Peña (decisión 52). El resto de la cuadra espera fotos.
2. Propuestas sin respuesta del usuario: que el personaje empiece y reaparezca en su casa ("Mi casa", Rivadavia 254; hoy usa `zone.spawn`) y suavizar las matas de pasto, que aparecen de golpe a 70 m.
3. Ideas anotadas, sin empezar: interior de la casa, una misión de 5 minutos, esquivar y cubrirse en la pelea.
4. Integrar esta rama en `main` (ya incluye `sector/la-veleta`). Al juntarlas con la del amigo, hacer que `antes` de `recorrido.json` admita varias etapas (hecho: se encadenan).
5. Consultas abiertas sobre lo que no está en la maqueta (tanque naranja, Dirección de Deportes, mural "Pinceladas"): ver `docs/estado.md`.

## Reglas

- Godot **4.8 estable**, renderer **Compatibility** (`gl_compatibility`), **GDScript tipado**. Python sólo en `tools/`.
- Ahorrar tokens: sin auditorías, benchmarks ni documentos largos que no se pidan; 2 rondas de comparación visual como máximo. No tocar mapa ni mecánicas ajenas al pedido.
- PC objetivo: Ryzen 5 7520U, gráficos integrados, 7,2 GB de RAM. Nunca editor y juego exportado a la vez durante una medición; cerrar lo que se abra.
- `data/raw/` no se toca. `data/corrections/` es manual: ningún script del repo escribe ahí. `game/generated/` es salida de `build.py`: no editar a mano.
- Dos materiales compartidos (`Meshes.shared_material()` opaco y `Meshes.cutout_material()` recortado); color de vértice = tinte.
  No agregar materiales sin motivo (excepciones documentadas: autos (`CarBody`), personajes, sierras sin niebla y letras del cartel, halos de luz y calcomanías).
- Altura del terreno: sólo `Terrain.height_at()` (`game/core/terrain.gd`).
- Nada sólido sobre calles, veredas ni senderos (`tools/osm/clean.py`). Sin árboles en las veredas de enfrente del Poli.
- Fotos, Street View y videos: sólo mirar; no guardarlos en el repo ni usarlos de textura. Logos, escudos y letras de los carteles: permitidos y lo más fieles posible (decisión 65). No inventar lo que no se ve claro. No aplicar huellas de Overture en masa.
- Crédito OSM: en el menú, unos segundos al empezar a jugar y en el mapa grande (`ui/hud.gd`, decisión 86); no sacarlo de ahí. Recurso nuevo → `LICENSES.md`. Decisión → `docs/decisiones.md` (breve; van 90).
- Distinguir siempre medido / estimado / no probado. Metas: p95 ≤ 33 ms, < 1,5 GB, sin fugas.
- Varios archivos usan CRLF: conservar el final de línea de cada uno.

## Forma de trabajar con este usuario

- Es un juego personal y quiere avanzar rápido: probar sólo lo tocado, una vez, y no leer el proyecto entero. El índice de abajo alcanza para ubicar cada cosa.
- Suele jugar mientras se trabaja. Con el juego abierto no se tocan los archivos de `game/`: trabajar en otra copia de la carpeta y, al terminar, preguntarle si se cierra y se pasa.
- Un solo Godot de prueba a la vez (más el que él tenga abierto): con más se acaba la memoria.
- Regenerar el mapa tarda unos 3 minutos: correrlo en segundo plano y esperar a que diga que terminó antes de sacar capturas o probar. Hasta el final, `game/generated/` sigue siendo el mapa viejo.
- Para una obra nueva, mirar primero sus piezas solas en una escena de prueba y regenerar el mapa una vez que se ven bien.
- Las fotos nuevas mandan sobre OSM y sobre lo ya hecho. Decir siempre qué se estimó o se supuso.

## Arquitectura

**Mapa:** OSM (`data/raw`) + correcciones (`data/corrections/<zona>`) → `tools/osm/build.py` → `game/generated/<zona>/` (`zone.json` + 16 celdas de 250 m + 26 de la franja, `tools/osm/recorrido.py`) → `CellStreamer` carga por distancia → `CellBuilder` arma mallas agrupadas y colisión.

- `build.py` llama, en orden, a calles, comercios, maqueta, edificios, árboles, limpieza, peatones y, al final, `rio_janeiro.json` y `alrededores.json` (`comercios.insertar`) para no mover el resto. Los tramos nuevos convienen ahí.
- **Interior del Poli = maqueta GLB del usuario.** Los hitos de `landmarks.json` que caen dentro del predio se descartan.
- **Marco del predio** (`landmarks.Frame.at(s, t)`): s 0 = norte, 1 = sur (404,11 m); t −1 = Sáenz Peña, +1 = Río de Janeiro (33,70 m por unidad). Juego: x este, z sur.
- `zone.json` trae además la red de peatones (`walk`, de `walk.py`) y los carriles (`traffic`, de `traffic.py`).
- Zona nueva = `data/zones/<id>.json` + `fetch.py --zone <id>` + `build.py --zone <id>` + `"zone"` en `game.json`. Sin código.

**Juego:** `game/main.gd` crea todo y conecta jugador, autos, peatones, tráfico, misiones y HUD.

- El daño pasa siempre por `take_hit(hit: Hit)` + `Health` (piñas y atropellos, jugador y peatones).
- `Car` es uno solo: lo maneja el jugador (`driven`), un `TrafficDriver` (`ai`) o nadie. Los estacionados no procesan hasta que alguien los usa o choca.
- `Traffic` mantiene la cantidad cerca del jugador y reparte turnos en cruces. Para sacar un auto usar `_drop()`: deshace sus excepciones de colisión.
- Edificios, autos, golpes y misiones son datos (`.tres`).

## Dónde está cada cosa

| Tema | Archivos |
|---|---|
| Configuración | `game/config/game.json` (zona, radios, `traffic_cars`), `game/config/visual.json` (capas y calidad; o `-- --calidad=baja`); predeterminada: `experimental` (`game/world/fine_look.gd`), la gráfica anterior es `media` |
| Jugador y cámara | `game/player/` (`player.gd`, `human.gd`, `human_fall.gd`, `camera_rig.gd`) |
| Día/noche | `game/world/day_night.gd`; luces: `tools/osm/luces.py`, `luces.json`, `Obra.luz()` |
| Logos y murales | `python tools/textures/carteles.py` genera `carteles.png`; dibujos en `carteles_base.py`, `carteles_saenz.py` y `carteles_barrio.py`; se pegan con `Obra.calco()` o `"k": "calco"` (decisión 67) |
| Estado de las calles: superficies, grietas, pintura, cordones y lomada (decisión 101) | `data/corrections/polideportivo/calzada.json`, `tools/osm/calzada.py`, `game/world/road_detail.gd`, `tools/textures/make_calzada.py`; chequeo `bench/calzada_check.gd` |
| Ambientación de barrio (especies, veredas, postes, cables, casas y locales inventados) | `tools/osm/calle.py`; `game/world/street.gd`, `houses.gd`, `shops.gd`, `detalle.gd`; sierras: `tools/osm/sierras.py` (decisión 80) |
| Pelea | `game/combat/` (golpes en `defs/`) |
| Autos y tráfico | `game/vehicles/` (`car.gd`, `car_body.gd`, `moto_body.gd`, `carjack.gd`, `parked_cars.gd`, `traffic*.gd`; modelos en `defs/`) |
| Semáforos | `game/vehicles/traffic_lights.gd`; cruces y tiempos en `obras_centro.py` y ese archivo |
| Sonidos | `game/audio/sounds.gd`; regenerar con `python tools/audio/make_sounds.py` |
| Radar y mapa | `game/ui/game_map.gd`, `tools/osm/mapa.py`, lugares en `data/corrections/polideportivo/mapa.json` |
| Radio del auto | `game/vehicles/car_radio.gd`; carpeta de mp3 en `game/config/radio.json` (sólo de esta PC, fuera de git) |
| Peatones | `game/npc/` |
| Dibujo del mapa | `game/world/`: `cell_builder.gd`, `props.gd`, `facades.gd`, `meshes.gd`, `maqueta_mesh.gd` |
| Estilos de edificio, misiones | `game/buildings/styles/*.tres`, `game/missions/defs/*.tres` |
| Misiones por pasos (decisión 84) | `game/missions/mission_runner.gd`, `steps/*.gd`, `npc/actor.gd`, `vehicles/race_driver.gd`, textos en `game/dialogs/*.json`, chequeo `bench/mission_check.gd` |
| Diálogos, plata y guardado (decisión 85) | `game/ui/dialog_box.gd` y `game/dialogs/LEEME.md`, `core/wallet.gd` y `config/economia.json`, `core/save_game.gd`, `ui/street_menu.gd` (menú pintado en la calle), `ui/barks.gd`, `world/places.gd`; chequeo `bench/partida_check.gd` |
| Texturas (arreglo 256×256) | `game/textures/layers.png` y `layers.json`; regenerar con `python tools/textures/make_textures.py` |
| Personajes (Rocketbox, MIT) | `game/characters/`; regenerar con `tools/characters/build_characters.gd`; usar con `Human.model`. Vecinos propios: `tools/characters/vecinos.json` → `atlas_vecinos.py` → `build_vecinos.gd` |
| Fachadas relevadas | `data/corrections/polideportivo/`: `comercios.json`, `rio_janeiro.json`, `alrededores.json` (`tools/osm/comercios.py`) |
| Papanato y Hoppiness | `tools/osm/obras_papanato.py`, `tools/osm/obras_hoppiness.py` (decisión 68) |
| Estación Villa Anita y Betos | `tools/osm/obras_estacion.py` (decisión 69) |
| Avenida Goycoechea y LTO por dentro | `tools/osm/obras_goycochea.py`, carteles en `carteles_goycochea.py` (decisión 70) |
| Centro (Goycoechea de Yrigoyen a Balbín, La Veleta, Cordiez) y Rivadavia hasta Alsina | `tools/osm/obras_centro.py`, `obras_centro_norte.py`, `obras_centro_sur.py`, `obras_centro_paseo.py` (Oviedo, galería, Municipalidad, Paseo La Villa; decisión 74); carteles en `carteles_centro.py` (decisión 71). La Veleta sale de `maqueta/La-Veleta.glb` con `tools/osm/modelo.py`, que sirve para otros locales en GLB (decisión 72) |
| Iglesia del Carmen, plaza Belgrano, Rivadavia y Tablada | `tools/osm/obras_iglesia.py`, `obras_carmen.py`; silueta de lejos: `game/world/landmark.gd` (decisión 81) |
| Casa del personaje (Rivadavia 254) | `tools/osm/obras_casa.py` (decisión 82) |
| Avenida Goycoechea Sur (rotonda Bodereau a Barceló / Amazonas) | `tools/osm/obras_goycoechea_sur.py`, `obras_goycoechea_sur_este.py`, `obras_goycoechea_sur_oeste.py`; El Motel, canchas Doble 5, Sentiloco, Gorda Bella, El Gera y EMUN en `obras_goycoechea_sur_zonas.py` (decisión 97); interior de Barceló en `obras_barcelo.py` (decisión 94); carteles en `carteles_goycoechea_sur.py`; casas sorteadas de alrededor en `data/corrections/polideportivo/sorteo_ampliacion_sur.json` (decisiones 88 y 91) |
| Poli | `maqueta.json` + `maqueta/Minoldo-V4.glb` (`tools/osm/maqueta.py`); punta norte: `punta_norte.json` (`tools/osm/punta_norte.py`, `game/world/border_props.gd`); fuera del predio, `landmarks.json` |
| Formatos y motivos | `docs/correcciones.md`, `docs/decisiones.md` (41 pelea, 42 estética, 43 limpieza, 44 autos, 45 peatones, 47 mapa, 48–50 fachadas, 51 tráfico, 52 punta norte, 53 calidad experimental, 54 terrazas y vecinos sentados) |

## Comandos

Python: `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`. Godot: `C:\Godot\` (modo autocontenido).

```
C:\Godot\Godot_v4.8-stable_win64_console.exe --path game       # jugar
python tools/osm/build.py --zone polideportivo                 # regenera el mapa
python -m pytest tools/osm/tests -q                            # pruebas del mapa (test_build_real es la parte lenta)
C:\Godot\Godot_v4.8-stable_win64_console.exe --headless --fixed-fps 60 --path game --script res://bench/traffic_check.gd
C:\Godot\Godot_v4.8-stable_win64_console.exe --headless --path game --export-release "Windows Desktop" ../export/VillaAllende.exe
.\run_bench.ps1 -Label etapaN -Mode real|simulated|empty -Minutes 10   # mide el .exe exportado; resultados en benchmarks/
```

Chequeos en `game/bench/`: `traffic_check`, `car_check`, `combat_check`, `people_check`, `robo_check`, `barcelo_check`, `valkiria_check`, `salones_check` y `manejo_check`; todos deben terminar en `Fallas: 0`.
Después de crear una clase nueva, correr una vez con `--headless --path game --import`.
