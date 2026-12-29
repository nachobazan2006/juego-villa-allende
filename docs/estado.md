# Estado del proyecto — Villa Allende 3D

Actualizado: 29/12/2026 · versión jugable **v12** (commit `3359d58` + este documento).

Prototipo 3D en tercera persona (a pie y en auto) sobre 500 × 500 m reales de Villa Allende, Córdoba, alrededor del
Polideportivo Atilio Minoldo. Godot 4.8 (Compatibility, GDScript tipado); Python sólo para preparar el mapa.
Funciona sin conexión, sin APIs pagas ni claves.

## Qué está hecho

- **Mapa desde OpenStreetMap**: una sola descarga guardada en `data/raw/` con fecha y consulta; `tools/osm/build.py`
  genera 4 celdas de 250 m en `game/generated/`. Las correcciones manuales viven aparte en `data/corrections/` y
  regenerar nunca las borra. Informe de calidad en `reports/`.
- **Calles medidas** con fuentes oficiales (IDECOR/CONAE y catastro municipal), veredas, cordones, carteles de esquina.
- **Barrio**: 71 edificios OSM + edificios genéricos marcados como inventados donde OSM no tiene nada; árboles y faroles.
- **Comercios de Av. Sáenz Peña** frente al Poli (39 edificios relevados de fotos): vidrieras, carteles, Estación Villa
  Anita con el ala sobre Azcuénaga, Panicafé, BRISKBOX, Rancho Tucumano, etc. Retroceden detrás de la vereda real y no
  pisan calles transversales.
- **Polideportivo desde la maqueta del usuario** (`Minoldo-V4.glb`, prevalece sobre la distribución anterior):
  terrazas de ladrillo y cemento, canchas, arcos, aros, baños, edificio de chapa, bochas, calistenia, juegos, calesita,
  senderos, cartel norte; colisión por escalón.
- **Juego**: personaje con animación, cámara con colisión, auto arcade (subir/bajar con E), misiones A→B (cilindros
  amarillos), HUD con crédito "© OpenStreetMap contributors — openstreetmap.org/copyright".
- **Estética**: retro 3D con texturas pintadas de 128 px en un único arreglo de texturas y dos materiales compartidos.
- **Escala**: carga de celdas por distancia y modo "ciudad simulada" de ~18,5 km² para medir si la PC aguanta.
- **Medición**: `run_bench.ps1` (recorrido automático, FPS, p95/p99, memoria, draw calls); resultados en `benchmarks/`.
- **Pruebas**: 32 pruebas de Python del proceso del mapa (`tools/osm/tests`).

## Qué falta / consultas abiertas

Consultas con captura en `docs/polideportivo/maqueta_consultas.png`:
1. Las 8 torres de luz del Poli anterior no están en la maqueta: ¿se vuelven a poner?
2. El tanque naranja y la Dirección de Deportes tampoco están en la maqueta.
3. El mural "Pinceladas" y las mesas de picnic (lado de Río de Janeiro) tampoco.
4. Cartel "SPORT VILLA ALLENDE" al sur del Poli: quedó como estaba; puede estar duplicado con el Sport Club.
5. "Área Deportes": el usuario indicó que no va en el local donde estaba; falta saber cuál es.

Además:
- Medir el rendimiento de v12 (no se corrió el benchmark).
- Resto de la ciudad: fuera de alcance por ahora (sólo la zona del Poli).

## Decisiones tomadas

Detalle completo (40 decisiones, con motivo y alternativa descartada) en [`docs/decisiones.md`](decisiones.md).
Las principales:
- Compatibility y no Forward+, por la GPU integrada de la PC objetivo (Radeon 610M, 7,2 GB de RAM).
- Mallas agrupadas por material a mano, porque Compatibility no instancia automáticamente.
- Datos de OSM con una sola descarga local. Nada de tiles ni datos de Google. Las fotos y videos son sólo referencia y
  no se guardan en el repositorio.
- Edificios faltantes se rellenan con edificios genéricos marcados como inventados.
- La maqueta Minoldo-V4 del usuario manda dentro del predio. Los hitos viejos quedan en `landmarks.json` sin usar.
- Fuera de alcance: ciudad completa, relieve real, tráfico, peatones, multijugador, armas y réplicas exactas de
  edificios.

Formatos de correcciones manuales: [`docs/correcciones.md`](correcciones.md). Licencias: [`LICENSES.md`](../LICENSES.md).

## Problemas conocidos

- **Rendimiento de v12 no probado.** La maqueta suma unos 57.000 triángulos. Lo último medido es v11, en esta PC
  (3 min, mundo real): p95 10,29 ms, 135 FPS de promedio, unos 427 MB de memoria privada. Metas: p95 ≤ 33 ms y < 1,5 GB.
- El fondo de los edificios de Villa Anita (ala de Azcuénaga, 16 m) es estimado: el catastro no tiene plantas.
- Los árboles de la maqueta se reemplazan por los del juego en la misma posición; la forma de la copa es aproximada.
- 20 piezas chicas de la maqueta que caían sobre la vereda no se importan (listadas en `reports/polideportivo_maqueta.md`).
- Los ejecutables exportados pesan ~105 MB y no se suben al repositorio: hay que exportarlos (ver abajo).

## Cómo ejecutarlo

Requisitos (Windows):
- Godot 4.8 estable con las plantillas de exportación, en `C:\Godot\` (modo autocontenido).
- Python 3.12 con `pip install -r tools/requirements.txt` (sólo para regenerar el mapa o correr las pruebas).

El mapa ya generado está en el repositorio, así que para jugar alcanza con Godot.

```
# Jugar desde el editor: abrir game/project.godot con Godot 4.8 y apretar F5, o bien
C:\Godot\Godot_v4.8-stable_win64_console.exe --path game

# Exportar el ejecutable
C:\Godot\Godot_v4.8-stable_win64_console.exe --headless --path game --export-release "Windows Desktop" ../export/VillaAllende.exe

# Regenerar el mapa y correr las pruebas
python tools/osm/build.py --zone polideportivo
python -m pytest tools/osm/tests -q

# Medir (con el editor cerrado)
.\run_bench.ps1 -Label prueba -Mode real -Minutes 3 -Exe export\VillaAllende.exe
```

Controles: WASD mover · Shift correr · Espacio saltar · E subir/bajar del auto · Esc liberar el mouse · F3 métricas.
