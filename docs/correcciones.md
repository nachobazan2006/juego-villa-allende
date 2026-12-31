# Correcciones manuales

Archivo: `data/corrections/<zona>/corrections.json`. Ningún script lo escribe; `build.py` sólo lo lee.

```json
{
  "remove": ["way/123456"],
  "building_overrides": { "way/987": { "height": 12, "kind": "school" } },
  "add_buildings": [ { "id": "manual/1", "kind": "house", "height": 5,
                       "latlon": [[-31.2890, -64.2930], [-31.2890, -64.2929], [-31.2891, -64.2929], [-31.2891, -64.2930]] } ],
  "no_fill_areas": [ { "latlon": [[...], [...], [...]] } ]
}
```

- `remove`: elimina un elemento OSM (calle, edificio, área).
- `building_overrides`: cambia altura o tipo de un edificio OSM.
- `add_buildings`: agrega un edificio que falta en OSM.
- `no_fill_areas`: zonas donde no se deben inventar casas (baldíos reales, plazas sin mapear).
- `tag_overrides`: cambia o agrega etiquetas de un elemento OSM, por ejemplo `{"way/388293730": {"width": 14}}`. `width` es el ancho de calzada en metros y le gana al ancho por tipo y carriles.
- `way_shifts`: corre una vía `{"way/321515563": {"shift_m": [dx, dz], "taper_m": 40}}`, en metros locales (x hacia el este, z hacia el sur). Los extremos quedan fijos y el corrimiento crece en los primeros y últimos `taper_m` metros, así los cruces no se cortan.
- Las claves que empiezan con `_` son comentarios; ahí va la fuente de cada medida.

Después de editar: `python tools/osm/build.py --zone <zona>` y volver a exportar.

## `comercios.json` — frentes de comercios relevados

Cada elemento de `"edificios"` ocupa el tramo `s0` (sur) → `s1` (norte) de la línea de edificación (`linea_m`, en metros al oeste del eje del predio) y tiene estos campos:

- `fondo`, `h`, `plantas`;
- `pared` (color hex) y `material`: `revoque`, `ladrillo`, `chapa`, `panel` o `madera`;
- opcionales: `remate` (`cornisa`, `ornamento` o `esquina_curva`), `arriba` (`cinta`, `ventanas`, `balcon` o `listones`), `franja`, `letras`, `lona`, `alero_tejas`, `murito`, `baranda_techo`, `techo_verde`, `puente`, `escalones`, `patio`, `dudoso` y `nota`.

`locales` reparte el frente en proporción a cada `w`. Cada local tiene un `frente` (`vidriera`, `vidriera_oscura`, `puerta_vidrio`, `cortina`, `reja`, `puerta`, `arco`, `casa`, `ventanas`, `pared` o `patio`) y, opcionalmente:

- `cartel`: un diccionario con `t`, `bg`, `fg`, `chico` y `alto`;
- `cartel_sin_texto`;
- `toldo`: un color, o `{c, rayas}` para un toldo a rayas;
- `cruz`, `escalones` y `pared`.

`reemplaza_osm` lista los rasgos de OSM que el frente reemplaza, para que no queden duplicados. Para revisar el resultado, el plano se genera con `python tools/osm/plano_comercios.py --zone polideportivo`.

## `maqueta.json` — maqueta 3D de un predio (GLB)

- `glb`: ruta relativa a la carpeta de correcciones.
- `origen`: [lat, lon] del (0, 0) del GLB, que usa metros con +X al este, −Z al norte y +Y arriba.
- `predio`: rasgo OSM del área que la maqueta reemplaza.
- `omitir`: nombres de mallas que no se usan.
- `capas`: color del GLB (hex lineal, tal como está en el archivo) → capa de textura del juego (`brick`, `concrete`, `dirt`, `pavers`, `asphalt`, `rubber`, `grass`, `corrugated`, `roof_flat`, `plain`...).

Lo que no figura en `capas` se decide por tono: oscuro → `metal`, rojizo → `brick`, verde → `leaves`, el resto → `plaster`.

Dentro del predio se dejan de usar los hitos de `landmarks.json`; el detalle sale en `reports/<zona>_maqueta.md`.

En `comercios.json`, además de `s0`/`s1`, un edificio puede tener un frente libre sobre una calle transversal, con estos campos:
- `desde` y `hasta`: puntos [s, t] de los extremos del frente;
- `adentro`: un punto [s, t] del lado hacia el que crece.

Un local puede llevar además:
- `retiro` (metros);
- `terraza` (`{"mesas": n}`);
- `letras` propias (`{t, c}`).

### `detalles`: piezas sueltas de un frente

Lista opcional en cualquier edificio de `comercios.json`, para copiar un frente con precisión. Medidas en metros: `u` a lo largo del frente (0 = extremo `s0`; crece hacia `s1`), `y` altura, `d` hacia la calle. `c` = color, `tex` = capa de textura.

- `caja`: `u`, `y`, `d` como [desde, hasta]; `choca` agrega colisión.
- `panel`: paño plano (vidrio, puerta); `u`, `y` como [desde, hasta]; `rep` repite la textura.
- `toldo`: `u` [desde, hasta], `y` del enganche, `sale`, `cae`, `faldon`, `c2` (faldón), `barra`.
- `maceta`: `u` [centro], `d`, `y` base, `r`, `h`, `redonda`, `planta` (alto), `copa`.
- `texto`: `u` [centro], `y`, `t`, `ancho`, `giro` (grados).
- `calco`: logo de `carteles.json`: `n` (nombre), `u` [centro], `y` del centro, `ancho`, `alto` (si falta, proporcionado), `d`, `luz` (brillo de noche, 0.5), `lado`, `giro`. En `modelos`: `["calco", [x, y, z], nombre, ancho, alto, luz, lado]`.

Con `detalles` completos, el local va con `"frente": "pared"` y el color del frente en su `pared`. Los frentes de Sáenz Peña están a la sombra: usar colores más claros que en la foto. Ejemplo: `lodepablo`.

## `rio_janeiro.json` (Av. Río de Janeiro, lado este)

Mismo formato que `comercios.json`, pero se aplica **al final** de la generación (`comercios.insertar`): saca sólo lo que ocupa su lugar y no
mueve ninguna otra casa. Campos propios, en s/t del predio: `despejar` y `suelo` (rectángulos `[s0, s1, t0, t1]`; `suelo` lleva antes el tipo),
`arboles` y `mesas` (puntos). Un árbol que cae sobre la calle o la vereda se descarta y queda anotado en el reporte.

`obras`: local armado pieza por pieza (`obras_papanato.TODAS`) → id del edificio que le da el frente, o dos puntos `[s, t]`.

Piezas nuevas de `detalles`: `escalera` (sube de `y[0]` en `d[0]` a `y[1]` en `d[1]`, se camina), `techo` (`eje` u/d, `cuatro` = cuatro aguas,
`pared` = color del triángulo), `disco` (`r`, `oval`), `reja` y, en `texto`, `lado` para escribir sobre la pared lateral norte.
El tótem de Shell usa `vieira` con centro `u: [metros]`, altura `y`, semiancho `r`, caras `d: [dorso, frente]` y colores `c` (contorno) y `c2` (interior).

## `alrededores.json` (Sáenz Peña, Santander, Chuii, Shell y plazoleta)

Mismo formato que `rio_janeiro.json`; se aplica después. Suma: `frentes` (`id` de un local de `comercios.json` → aspecto nuevo, misma huella),
`bancos` (`[s, t, giro en grados]`), `ajustes` (claves sueltas para otro edificio, p. ej. `sin_cartel` en la estación: saca el minimercado y el cartel automáticos) y, en `texto`, `cursiva`.

## `recorrido.json` (franja hasta el VAS)

Metros de la zona (x este, z sur). `ruta`: líneas; se generan las celdas a menos de `margen_m`. `raw`: carpeta de `data/raw`. `arroyo`: medio ancho, talud, fondo y nivel del agua. `anchos`: ancho de calzada por calle de OSM. `antes`: ruta y sectores previos a la última ampliación, para no volver a sortear lo terminado (decisión 71).
`edificios`: retoques por id de OSM (`name`, `kind`, `h`, `front`, `sin_cartel`). `nuevos`: edificios a mano (`poly`). `playas`: predios con estacionamiento. `playones` y `sin_casas`: círculos `[centro, radio]`. `totems`: cartel alto (`t` con `|` entre renglones); se corre solo al lugar libre más cercano.

## `rotondas.json` (sector relevado; se nombra en `sectores` de `recorrido.json`)

Metros de la zona. `zona`: polígono sin contenido automático. `aclarar`: exponente que aclara los colores de frentes y piezas (los textos no). `quitar_edificios`: ids de OSM.
`suelo`: en orden de prioridad, `k` (tipo de suelo) con `p` (polígono) o `circulo` + `hueco`; `borde` y `borde_w` = cordón; `tras_vereda` = sólo de la vereda para adentro. `sendas`: `[desde, hasta, ancho]`.
`arboles` `[x, z, tipo]`, `faroles`, `pastos` `[x0, z0, x1, z1, cantidad, alto]`, `muritos` `[línea, alto, ancho, color]`, `estacionados` `[desde, hasta, cantidad, giro]`. `frentes`: como en `comercios.json`; `nuevos`: volúmenes simples.
`piezas`: `pos`, `yaw` en grados y `modelo` (de `modelos`) o `p`. Primitivas (x derecha del que mira, y arriba, z adelante): `caja`, `cil`, `bola`, `perfil`, `techo`, `texto` y `choca` (colisión invisible); ver `game/world/piezas.gd`.

## Obras (`"obra:vas"`, `"obra:vidon"` en `sectores`)

Sectores que devuelve una función de `tools/osm/obras.py`, con las mismas claves que `rotondas.json` más `sin_arboles` (polígonos que se despejan de árboles automáticos).
Piezas nuevas: `cara` (polígono 3D), `piso` (losa) y `choca` con inclinación y giro (rampas y escaleras).
Las obras de Yrigoyen y la costanera están en `tools/osm/obras_yrigoyen.py`. Claves que suman a los sectores:

- `base`: el sector cae en la zona original (z ≤ 500) y reemplaza lo generado ahí. `veredas_auto`: tipos de árbol automático que se conservan dentro de la zona (con eso quedan también autos y carteles).
- `arboles_fijos`: los árboles van donde dice la lista, sin filtrar. `vereda_min`: área mínima de vereda suelta que se conserva (30 m²).
- `borde: null` en un suelo: sin cordón. Quinto valor de `muritos`: capa (`piedra`).
- `barandas`: `{"p": [x, z], "estilo"}` para el borde de puente más cercano (`balaustrada`, `cano_verde`, `panel_verde`, `nada`).
- `asientos`: `[x, z, mira_x, mira_z, piso, alto, llega_x, llega_z]`, cada uno con su orientación.

## `vas_comercios.json` (locales del VAS)

Un renglón por comercio. `"cartel": true` enciende el nombre en la vidriera (todos vienen en `false`); después hay que correr `build.py`. `x`, `y` son metros del plano (este, norte): mover un comercio es cambiar esos números. Los de `sin_posicion` o con `x` nulo no se dibujan.

Pieza `malla` (la escribe `tools/osm/modelo.py` desde un GLB): color, capa y triángulos en base64, int16 en milímetros.

Primitivas de la decisión 81: `cono` (base, radio de abajo y de arriba, alto, lados, giro, color, capa) y `agua` (boquilla, alto). Un objeto con `"hito": 1` va a la malla propia de la celda y sólo choca con sus piezas `choca`; `hito` en un sector es su silueta de lejos.
