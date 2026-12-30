# Estado del proyecto — Villa Allende 3D

Actualizado: 29/12/2026 · versión jugable **v12** (commit `3359d58` + este documento).

Prototipo 3D en tercera persona (a pie y en auto) sobre 1 × 1 km de Villa Allende, Córdoba, alrededor del
Polideportivo Atilio Minoldo. Godot 4.8 (Compatibility, GDScript tipado); Python sólo para preparar el mapa.
Funciona sin conexión, sin APIs pagas ni claves.

## Qué está hecho

- **Mapa desde OpenStreetMap**: descargas guardadas en `data/raw/` con fecha y consulta; `tools/osm/build.py`
  genera 16 celdas de 250 m en `game/generated/`. Las correcciones manuales viven aparte en `data/corrections/` y
  regenerar nunca las borra. Informe de calidad en `reports/`.
- **Calles medidas** con fuentes oficiales (IDECOR/CONAE y catastro municipal), veredas, cordones, carteles de esquina.
- **Barrio**: 98 edificios reales + 1.564 genéricos marcados como inventados donde OSM no tiene nada; árboles y faroles.
- **Comercios de Av. Sáenz Peña** frente al Poli (39 edificios relevados de fotos): vidrieras, carteles, Estación Villa
  Anita con el ala sobre Azcuénaga, Panicafé, BRISKBOX, Rancho Tucumano, etc. Retroceden detrás de la vereda real y no
  pisan calles transversales.
- **Polideportivo desde la maqueta del usuario** (`Minoldo-V4.glb`, prevalece sobre la distribución anterior):
  terrazas de ladrillo y cemento, canchas, arcos, aros, baños, edificio de chapa, bochas, calistenia, juegos, calesita,
  senderos, cartel norte; colisión por escalón.
- **Juego**: personaje con animación, cámara con colisión, auto arcade (subir/bajar con E), misiones A→B (cilindros
  amarillos), HUD con crédito "© OpenStreetMap contributors — openstreetmap.org/copyright".
- **Pelea y vida** (etapa 1 del MVP): combinación de tres piñas, vida con barra, K.O. y reaparición, sparring de práctica en el Poli.
- **Peatones**: 16 vecinos que pasean por las veredas, esquivan autos, escapan o se defienden (decisión 45; rendimiento sin medir).
- **Autos**: cuatro modelos, unos 75 estacionados y todos manejables; choques con abolladuras, humo y motor fundido; atropellos
  con daño (decisión 44; rendimiento sin medir).
- **Mapa limpio**: ningún árbol, edificio ni objeto pisa calles, veredas o senderos (decisión 43, con prueba automática).
- **Estética PS2**: personajes con esqueleto, texturas pintadas de 256 px con desgaste, árboles de hojas recortadas,
  pasto, arbustos y tachos, luz cálida apagada con bruma (decisión 42; rendimiento sin medir).
- **Escala**: carga de celdas por distancia y modo "ciudad simulada" de ~18,5 km² para medir si la PC aguanta.
- **Medición**: `run_bench.ps1` (recorrido automático, FPS, p95/p99, memoria, draw calls); resultados en `benchmarks/`.
- **Pruebas**: 32 pruebas de Python del proceso del mapa (`tools/osm/tests`).

## Qué falta / consultas abiertas

Consultas con captura en `docs/polideportivo/maqueta_consultas.png`:
1. Resuelto (decisión 66): volvieron las 4 torres de la canchita de tierra; las otras canchas usan los focos de la maqueta.
2. El tanque naranja y la Dirección de Deportes tampoco están en la maqueta.
3. El mural "Pinceladas" y las mesas de picnic (lado de Río de Janeiro) tampoco.
4. Cartel "SPORT VILLA ALLENDE" al sur del Poli: quedó como estaba; puede estar duplicado con el Sport Club.
5. "Área Deportes": el usuario indicó que no va en el local donde estaba; falta saber cuál es.

Además:
- Medir el rendimiento de v12 (no se corrió el benchmark).
- Resto de la ciudad: fuera de alcance por ahora (sólo la zona del Poli).
- MVP: subirse a cualquier auto (etapa 2), peatones (3), agrandar el mapa (4), tráfico (5).

## Decisiones tomadas

Detalle completo (40 decisiones, con motivo y alternativa descartada) en [`docs/decisiones.md`](decisiones.md).
Las principales:
- Compatibility y no Forward+, por la GPU integrada de la PC objetivo (Radeon 610M, 7,2 GB de RAM).
- Mallas agrupadas por material a mano, porque Compatibility no instancia automáticamente.
- Datos de OSM con una sola descarga local. Nada de tiles ni datos de Google. Las fotos y videos son sólo referencia y
  no se guardan en el repositorio.
- Edificios faltantes se rellenan con edificios genéricos marcados como inventados.
- La maqueta Minoldo-V4 del usuario manda dentro del predio. Los hitos viejos quedan en `landmarks.json` sin usar.
- Fuera de alcance: ciudad completa, relieve real, multijugador, armas y réplicas exactas de
  edificios.

Formatos de correcciones manuales: [`docs/correcciones.md`](correcciones.md). Licencias: [`LICENSES.md`](../LICENSES.md).

## Problemas conocidos

- **Rendimiento de v12 no probado.** La maqueta suma unos 57.000 triángulos. Lo último medido es v11, en esta PC
  Etapa 1 (1 min a pie, 1280×720, Godot del editor y no el .exe exportado, sin sparring): p95 4,9 ms, 254 FPS de promedio.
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

# Probar la pelea (sale con código 1 si algo falla)
C:\Godot\Godot_v4.8-stable_win64_console.exe --headless --fixed-fps 60 --path game --script res://bench/combat_check.gd

# Probar los autos (subir, chocar, atropellar)
C:\Godot\Godot_v4.8-stable_win64_console.exe --headless --fixed-fps 60 --path game --script res://bench/car_check.gd

# Probar los peatones
C:\Godot\Godot_v4.8-stable_win64_console.exe --headless --fixed-fps 60 --path game --script res://bench/people_check.gd

# Medir (con el editor cerrado)
.\run_bench.ps1 -Label prueba -Mode real -Minutes 3 -Exe export\VillaAllende.exe
```

Controles: WASD mover · Shift correr · Espacio saltar · clic izquierdo o F pegar · E subir/bajar del auto · Esc liberar el mouse · F3 métricas.
