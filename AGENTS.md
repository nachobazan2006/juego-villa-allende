# Guía para desarrolladores y sus IA

Juego 3D de Villa Allende (Córdoba) hecho por más de una persona, cada una con su IA. Este archivo dice **cómo trabajar juntos**.
La arquitectura, las reglas técnicas y el índice de archivos están en [`CLAUDE.md`](CLAUDE.md): leelo también, vale para cualquier IA.
Los formatos de datos están en `docs/correcciones.md` y los motivos, en `docs/decisiones.md`. `docs/estado.md` es viejo.

Responder en español rioplatense y corto.

## Empezar

Hace falta Windows (los carteles usan sus fuentes), Python 3.12 y Godot **4.8 estable**.

```
git clone https://github.com/nachobazan2006/juego-villa-allende
cd juego-villa-allende
git switch misiones                               # lo más nuevo de nachobazan2006, hasta que se integre a main
git switch -c sector/<nombre-del-sector>
python -m pip install -r tools/requirements.txt
<godot 4.8> --headless --path game --import      # una vez, y después de cada clase o textura nueva
<godot 4.8> --path game                          # jugar
```

`<godot 4.8>` es la ruta a tu ejecutable (en la PC original, `C:\Godot\Godot_v4.8-stable_win64_console.exe`).
El mapa ya viene generado: para jugar no hace falta Python. La radio del auto necesita `game/config/radio.json` y mp3 propios; no van a git y sin eso el juego anda igual.

## Flujo

1. `main` es la versión estable. Nadie trabaja directo ahí: una rama por sector y pull request.
2. Antes de empezar, anotá tu sector en la tabla de abajo, en un pull request chico que se integra primero. Dos personas no tocan el mismo sector.
3. Traé `main` a tu rama seguido (`git fetch`, `git merge origin/main`). No reescribas historia compartida ni uses `push --force`.
4. La IA hace commit o push sólo si su usuario lo pide, y nunca integra un pull request por su cuenta.
5. Un pull request = un sector. Nada de refactorizaciones, cambios de formato ni arreglos ajenos al pedido.

### Quién hace qué

| Sector | Límites | Responsable | Rama | Estado |
|---|---|---|---|---|
| Poli y alrededores, Yrigoyen, costanera, VAS, rotondas | | nachobazan2006 | `main` | hecho |
| Centro: Goycoechea de Yrigoyen a Balbín y Rivadavia hasta Alsina | `zona` de `obras_centro.py` | nachobazan2006 | `main` | hecho, con correcciones pendientes |
| La Veleta (GLB del usuario) | lote de `_veleta` en `obras_centro_norte.py` | nachobazan2006 | `sector/la-veleta` | en curso |
| Iglesia del Carmen, plaza Belgrano, Rivadavia y casa del personaje | `zona` de `obras_carmen.py` | nachobazan2006 | `vida-semaforos-sonidos-mapa` | hecho, sin integrar a `main` |
| Av. Goycoechea Sur: rotonda Bodereau (1267) a Barceló / Amazonas (2160) | `zona` de `obras_goycoechea_sur.py` | colaborador | `sector/goycoechea-sur` | hecho, integrado en `misiones` |

## Archivos generados: no van en el pull request

Cambiar un solo sector vuelve a escribir casi todas las celdas (cambia el orden de los triángulos del suelo), así que dos ramas siempre chocarían ahí. **No los incluyas en tus commits ni resuelvas sus conflictos a mano:**

- `game/generated/` y `reports/` (salida de `build.py`)
- `game/textures/carteles.png` y `carteles.json` (salida de `carteles.py`)

Generalos en tu PC para probar y descartalos antes del commit:

```
git restore game/generated reports game/textures/carteles.png game/textures/carteles.json
git clean -n game/generated        # muestra las celdas nuevas; si son sólo eso, repetir con -f
```

Quien integra el pull request los regenera sobre `main` ya unido, prueba y los sube en un commit aparte.

## Archivos que tocan todos

En estos agregá sólo tus líneas, sin reordenar ni reformatear:

| Archivo | Qué se agrega |
|---|---|
| `data/corrections/polideportivo/recorrido.json` | el sector en `sectores`; la línea de `ruta` si se amplía el mapa |
| `tools/osm/sector.py` | el `import` y la entrada en `OBRAS` |
| `tools/textures/carteles.py` | el `import` de tu módulo de carteles |
| `CLAUDE.md`, `docs/decisiones.md`, `LICENSES.md` | una fila o un párrafo; el número de decisión se pone al integrar |

Son compartidos y se cambian sólo con acuerdo previo, en un pull request propio: `build.py`, `recorrido.py`, `sector.py` (fuera del registro), `obras.py`, `obras_yrigoyen.py` y `obras_goycochea.py` (sus ayudantes los usan otros sectores), `carteles_base.py`, `layers.json`, `game/world/`, `game/core/` y `game/config/`.

## Coordenadas y escala

- 1 unidad = 1 metro. **x = este, z = sur**, y = arriba. El origen es lat −31.289335, lon −64.2933174.
- x = (lon + 64.2933174) × 95136 y z = −(lat + 31.289335) × 111320 (aproximado; la conversión oficial es `zone.Projector`).
- Zona original: x y z de −500 a 500. Celda `(i, j)`: x de `i·250 − 500` a `i·250 − 250`, igual con `j` y z. `i` puede ser negativo; `j`, no.
- OSM ya descargado para la franja (`data/raw/recorrido`): x de −580 a 1830 y z de 170 a 1580, aproximadamente. Más allá hace falta otra descarga: acordarlo antes.
- Terreno plano: la altura sale sólo de `Terrain.height_at()`. La vereda está 0,12 m sobre la calle, sin choque.
- El jugador no sube un escalón de 0,30 m: usar `stairs` o `ramp`.
- Las calles salen de OSM. No moverlas para que entre un edificio; lo estimado con fotos se anota como estimado.

## Hacer un sector

Copiá la forma de `tools/osm/obras_centro.py`:

1. Un archivo propio `tools/osm/obras_<sector>.py` con una función que devuelve el sector y `TODAS = {"<sector>": funcion}`.
2. `zona` es un polígono en metros. **Adentro no se genera nada solo:** todo lo que se ve sale de tus datos. No puede superponerse con la `zona` de otro.
3. Ejes locales sobre la calle (`s` a lo largo, `t` a lo ancho) para ubicar los lotes con la numeración y las esquinas.
4. Carteles propios en `tools/textures/carteles_<sector>.py`, con un prefijo único en los nombres (`cen_`, por ejemplo). Los ids de los edificios también llevan prefijo.
5. Si un edificio de OSM ocupa el lugar, su id va en `quitar_edificios`. `data/raw/` no se edita.

**Ampliar el mapa (`ruta`) es distinto de rellenar un sector.** Las casas, árboles y autos de relleno salen de un sorteo: agregar celdas o zonas los cambia en lugares ya terminados. La clave `antes` de `recorrido.json` lo evita, y admite etapas encadenadas (un `antes` adentro de otro). Al ampliar, todo lo que había (`raw`, `ruta`, `sectores`, `anchos` y su `antes`) pasa a ser el nuevo `antes`. Igual, avisá antes de tocar `ruta`.

## Estilo gráfico

- Estética de GTA de PS2. Volúmenes simples con proporciones creíbles; el parecido lo dan colores, carteles, aberturas y remates.
- Sólo las capas de `game/textures/layers.json` y el color de vértice. Sin materiales nuevos (las excepciones están en `CLAUDE.md`).
- El juego oscurece los colores medios: los sectores usan `"aclarar": 0.62`.
- Logos y carteles, dibujados y lo más fieles posible. Las fotos se miran, no se copian al repo ni se usan de textura.
- Lo que no se lee va sin nombre. No inventar marcas. En lo que ninguna foto muestra, casas neutras, y decirlo.
- Nada sólido sobre calles, veredas o senderos, salvo árboles, postes y mobiliario contra el cordón.

## Rendimiento

- PC objetivo: Ryzen 5 7520U, gráficos integrados, 7,2 GB de RAM. Metas: p95 ≤ 33 ms y < 1,5 GB. Última medición: ver `CLAUDE.md`.
- Renderer Compatibility. Choque con cajas simples y sólo donde se puede llegar.
- Pocas luces por local (`luz`) y detalle chico sólo a la altura del jugador. Interiores recorribles, únicamente los pedidos.

## Antes del pull request

```
python tools/osm/build.py --zone polideportivo                  # unos 3 min
python tools/textures/carteles.py                               # si tocaste carteles
<godot 4.8> --headless --path game --import
python -m pytest tools/osm/tests -q --ignore=tools/osm/tests/test_build_real.py    # medio minuto
python -m pytest tools/osm/tests/test_build_real.py -q          # unos 6 min
<godot 4.8> --headless --fixed-fps 60 --path game --script res://bench/traffic_check.gd
```

Repetir el último con `car_check`, `combat_check` y `people_check`: todos terminan en `Fallas: 0`. Además, caminar las veredas y manejar por la calle del sector.

En el pull request poné: qué sector es, capturas del juego, qué salió de fotos y qué es estimado, qué se probó y qué no, y si tocaste algún archivo compartido.
