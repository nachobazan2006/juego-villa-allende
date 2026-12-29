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

