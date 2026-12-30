# Prompt para otra conversación: punta norte del Poli y borde de Sáenz Peña

Trabajá en el juego **Villa Allende 3D** (Godot 4.8, GDScript). Carpeta del repo:
`C:\Users\Usuario\AppData\Roaming\Claude\scratch-workspaces\66a81bb1-435f-40af-8c0e-a8a0d9aa592a\b231f6cc-9a28-41c3-98fa-563f1753541b\scratch-2026-12-29-1990db\juego-villa-allende`
Rama `etapa1-pinas-vida`, con todo lo anterior ya commiteado. Leé primero `CLAUDE.md`.

Te adjunto 4 capturas: 2 del juego (cómo está) y 2 de Street View (cómo tiene que quedar). **Resolvé esas partes.**
Respondeme en español rioplatense y corto.

## Qué se ve en las fotos

**Lugar 1: punta norte, desde Sáenz Peña hacia Río de Janeiro (foto de sep 2024)**
- Murete bajo de ladrillo, curvo y continuo, que rodea la punta norte de la pista por afuera y sigue por el lado de Río de Janeiro. Termina en un extremo recto del lado de Sáenz Peña.
- Cordón fino que sale del murete y cruza el pasto hacia la esquina.
- Pista de tierra clara y gris, con una línea blanca fina en el borde. Pasto gastado, con manchones de tierra.
- Afuera del murete, hacia la punta: cantero bajo con una piedra grande, hilera de pastos altos, arbustos, palmera y faroles finos.
- Árboles de tronco oscuro que se abren en varias ramas gruesas desde abajo, con copa liviana.
- En el juego hoy: no hay murete, la pista es marrón y con esquinas muy marcadas, el pasto es verde parejo y las copas son bolas densas que llegan casi al piso.

**Lugar 2: vereda del Poli sobre Sáenz Peña (foto de ene 2026)**
- Muros bajos revestidos en **mosaico** de cerámica rota: un tramo terracota/naranja con círculos claros y negros, un hueco de entrada con ladrillo, y después un tramo celeste.
- Barandas de **caño gris** con puntas redondeadas: una baja sobre el muro y otras en el borde de la vereda.
- Vereda ancha de baldosas, cordón pintado amarillo en la esquina y blanco después, poste de luz grueso, postes finos y una señal en rombo (se ve de atrás).
- Detrás del muro se ven la pista y la cancha abiertas, sin reja. Los árboles están adentro o en el pasto de la punta.
- En el juego hoy: muro de ladrillo rojo de bloques grandes, reja negra alta encima y árboles en el medio de la vereda.

La foto de ene 2026 es la más nueva: usala para el color del pasto (verde con zonas gastadas, no todo seco).

## Lo que ya averigüé (no hace falta repetirlo)

- El interior del Poli sale de la **maqueta GLB del usuario**, no de `landmarks.json`: `data/corrections/polideportivo/maqueta.json` + `maqueta/Minoldo-V4.glb`, leídos por `tools/osm/maqueta.py` (`resolve` → `flat`, `tris`, `boxes`, `trees`) y dibujados por `game/world/maqueta_mesh.gd`.
- Los hitos de `landmarks.json` que caen dentro del predio **se descartan** en `build.py`. Por eso no aparece el muro curvo que está cargado ahí (`oval` con `terrace`).
- Marco del predio: X = metros de norte a sur (s × 404,11); t en metros (× 33,70), negativo = Sáenz Peña, positivo = Río de Janeiro. `landmarks.Frame.at(s, t)` pasa a coordenadas del juego.
- Mallas del GLB en juego (coordenadas X / t):
  - `Sáenz Peña · Tres terrazas de ladrillo y cemento`: X 44 a 164, t −34 a −29, en tramos. Los primeros van de X 44,3 a 48,6, de 51 a 65, de 68 a 79 y de 81 a 94. Incluye la reja negra.
  - `22 Circuito norte`: la pista, 33 piezas planas, de X 27 a 166, ancho unos 5 m, color `#674e39`. Es un polígono de pocos lados.
  - `16 Tierra · cuatro arcos`: cancha de tierra, X 53 a 113, t −18 a 12.
  - `11 Paseo`: vereda interna; del lado de Sáenz Peña, t −33,7 a −30,2 desde X 52.
  - `06 · 25 Muro y baranda`: lado de Río de Janeiro, X 76 a 149, alto 0,66 m, con baranda.
  - `Arbolado y bancos aproximados`: árboles en t −28,5, en X 50, 66,5, 80 y siguientes. Se reemplazan por árboles del juego.
  - `02 Cartel norte`: letras VILLA ALLENDE en X 13, t −6 a 10. Palmeras cerca de X 18, t −8 y t 10.
- El borde del predio va de la punta (X 0, t 3) a (X 43, t −34) por Sáenz Peña y a (X 38, t 28) por Río de Janeiro.
- Ya existen y se pueden reusar: props `low_wall` (con `ring`, `h`, `brick`), `tube_rail`, `paint_ring`, `planting` y la capa de textura `mural`. Están en `game/world/props.gd` y `game/textures/layers.json`; las texturas se regeneran con `tools/textures/make_textures.py`.

## Plan

De este pedido **todavía no hay nada hecho**: sólo miré cómo está armado. Los pasos son una propuesta.

1. **Murete, pista y pasto.** Agregar un archivo de corrección propio (por ejemplo `data/corrections/polideportivo/punta_norte.json`) que entre después de la maqueta. Murete curvo por afuera de la pista, cordón fino hacia la esquina, pista más clara con curva suave y línea blanca, y manchones de tierra en el pasto. No tocar el GLB: suavizar o reemplazar sólo la malla de la pista al importar.
2. **Muros de mosaico, barandas y vereda.** Reemplazar en el tramo de la foto el ladrillo y la reja negra por muros bajos de mosaico (terracota y celeste) y caño gris. Dejar la entrada abierta, la vereda ancha y el cordón amarillo/blanco. La foto muestra sólo el comienzo norte: ubicar bien el tramo y no inventar el resto de la cuadra.
3. **Árboles y cantero.** Sacar los árboles de la vereda del Poli en ese tramo y ponerlos en el pasto. Tronco oscuro ramificado desde abajo, copa más alta y liviana. Piedra, pastos altos y arbustos en la punta; postes y faroles finos.
4. **Comparar** con las dos fotos desde el mismo ángulo, con 2 rondas visuales como máximo.
5. **Chequeos**, abrir el juego y contar qué quedó.

Cuidar que se pueda caminar por la entrada y subir donde corresponde, que nada nuevo quede sobre la calzada, y que las cajas de colisión coincidan con lo que se ve.

## Reglas

- Ahorrar tokens: sin auditorías, benchmarks ni documentos largos. No tocar el resto del mapa ni las mecánicas.
- Prioridad: rendimiento en Ryzen 5 7520U con gráficos integrados y 8 GB de RAM. Sin materiales nuevos (usar los dos compartidos) y sin servicios pagos.
- No inventar lo que no se ve claro. Las capturas de Street View sólo se miran: no copiarlas al repo ni usarlas de textura. Carteles con texto simple, sin logos.
- No poner árboles en las veredas de enfrente del Poli.
- `data/raw` no se toca y ningún script del repo escribe en `data/corrections`. Decisiones breves en `docs/decisiones.md` y recursos nuevos en `LICENSES.md`. Respetar los finales de línea CRLF.
- No commitear ni pushear si no lo pido.

## Comandos

Python: `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`

```
python tools/osm/build.py --zone polideportivo
python -m pytest tools/osm/tests -q
C:\Godot\Godot_v4.8-stable_win64_console.exe --headless --fixed-fps 60 --path game --script res://bench/traffic_check.gd
C:\Godot\Godot_v4.8-stable_win64_console.exe --path game
```

También están `car_check.gd`, `combat_check.gd` y `people_check.gd` en `game/bench`. Todos tienen que terminar en `Fallas: 0`. En la última corrida, antes de este pedido, daban 0.
En el juego, F3 muestra la posición.
