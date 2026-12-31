# Licencias y origen de recursos

| Recurso | Origen | Licencia | Notas |
|---|---|---|---|
| Datos de mapa (`data/raw/`, y derivados en `game/generated/`) | OpenStreetMap vía Overpass API (`overpass-api.de`), descarga única registrada en `data/raw/<zona>/meta.json` (fecha y consulta) | **ODbL 1.0** — © OpenStreetMap contributors — https://www.openstreetmap.org/copyright | Crédito visible en el juego (abajo a la derecha). Si se distribuye públicamente, la base derivada (`game/generated/`) debe ofrecerse bajo ODbL. |
| Edificios "inventados" | Generados por `tools/osm/buildings.py` (relleno de manzanas sin datos) | Propios del proyecto | Marcados `invented=true` en los datos. No son edificios reales. |
| Motor Godot 4.8 (incluido en el `.exe`) | godotengine.org / github.com/godotengine/godot, release `4.8-stable`, SHA512 verificado | MIT (+ licencias de terceros del motor: ver `COPYRIGHT.txt` de Godot) | |
| Fuente de la interfaz | Fuente por defecto incluida en Godot | Ver `COPYRIGHT.txt` de Godot | El menú usa Reforma (fila siguiente). |
| Fuente del menú `Reforma` (`game/ui/fonts/`) | Universidad Nacional de Córdoba / PampaType, https://pampatype.com/reforma | **CC BY-ND 4.0** | Sin modificar. Atribución obligatoria. |
| Modelos 3D (casas, árboles, auto, personaje, hitos del Poli, sierras) y colores | Generados por código en este proyecto (`game/world/`, `game/vehicles/`, `game/player/`) | Propios del proyecto | No se usan modelos ni texturas externos. |
| Texturas (`game/textures/layers.png`) | Generadas por `tools/textures/make_textures.py` (Pillow) | Propias del proyecto | Dibujadas por código; no derivan de fotos. |
| Sonidos (`game/audio/*.wav`) | Generados por `tools/audio/make_sounds.py` | Propios del proyecto | Sintetizados por código; sin grabaciones externas. |
| Hitos del Poli (`data/corrections/polideportivo/landmarks.json`) | Ubicación aproximada cargada a mano a partir de la descripción y fotos del usuario | Propios del proyecto | Las fotos fueron sólo referencia: no están en el repositorio ni se distribuyen. |
| Herramientas (no se distribuyen con el juego) | Python 3.12, shapely 2.2 (BSD-3), pytest 9 (MIT), Pillow (MIT-CMU) | — | Sólo para preparar el mapa y las texturas. |

No se usan tiles, APIs pagas ni datos de Google.

## Referencias visuales (no incluidas)
- Capturas de Google Street View, fotos/videos del usuario y un video público de YouTube sobre el Polideportivo: usados sólo para ubicar y modelar a mano. Ninguna imagen ni cuadro entra al juego ni al repositorio.
- Foto aérea Esri World Imagery (fuente Vantor/WorldView-2, toma del 29-01-2026, servicio services.arcgisonline.com): mirada en el navegador sólo para medir posiciones en el predio (2026-12-29). No se descargó ni se guarda ninguna tesela; el plano `docs/polideportivo/plano.*` se dibuja únicamente con datos OSM y `landmarks.json`.
- Imagen satelital oficial CONAE/IDECOR (capa `vuelos_conae_ign`, Pleiades Neo 30 cm, tomas 23/28-10-2022 y 25-11-2022, geoservicio WMS `gn-idecor.mapascordoba.gob.ar`, visor https://mapascordoba.gob.ar/viewer/mapa/357): mirada en el navegador sólo para medir (2026-12-29). Licencia de los datos de IDECOR: CC BY-SA 4.0 (https://www.idecor.gob.ar/terminos-y-condiciones/, versión 16.05.2023); la imagen es de un tercero (CONAE) y sigue su propia política, por eso no se descargó ni se guarda ninguna imagen. Las capas 2023 y 2024 no cubren el Poli.
- Catastro de la Municipalidad de Villa Allende (https://mapas.villaallende.gov.ar, capas `parcelas` y `ejes_calles` del servidor `mvtserver.villaallende.gov.ar`, "© Mun. Villa Allende"): consultado sólo para comparar el contorno del predio (parcela 01-02-181-001) y los ejes de Sáenz Peña y Río de Janeiro (2026-12-29). Licencia no publicada: no se guarda ninguna geometría; en el repo quedan sólo dos medidas derivadas (ancho y corrimiento de calle) en `data/corrections/polideportivo/corrections.json`, con su fuente.
- Las correcciones medidas con la imagen CONAE/IDECOR se atribuyen en ese archivo. El crédito en pantalla incluye "Medidas: IDECOR / CONAE" (`game/ui/hud.gd`).

## Frentes de comercios de Av. Sáenz Peña (v11)
- Capturas de Street View enviadas por el usuario: usadas sólo como referencia visual para modelar a mano. No se guardan en el repositorio ni se usan como textura.
- Anchos de lote y línea de edificación: catastro del geoportal de la Municipalidad de Villa Allende (mvtserver.villaallende.gov.ar), usado como medida. No se redistribuye la geometría.
- Nombres de comercios: texto liso tal como se lee en la vía pública, sin logos ni tipografías de marca.
- Texturas nuevas (`corrugated`, `slats`, `glass`, `shutter`): pintadas por código en `tools/textures/make_textures.py`; son de producción propia.

## Frentes de Av. Río de Janeiro
- Capturas de Street View enviadas por el usuario: sólo referencia visual para modelar a mano. No se guardan en el repositorio ni se usan como textura. Textos lisos, sin logos.
- Ubicación contrastada con huellas de Overture Maps (tema buildings, ODbL; © OpenStreetMap contributors, Overture Maps Foundation). No se copiaron polígonos: se usaron para situar los frentes de `rio_janeiro.json`.

## Alrededores del Polideportivo (`alrededores.json`)
- 43 capturas de Street View enviadas por el usuario: sólo referencia visual, no se guardan ni se usan como textura. Textos lisos.
- Tótem de Shell: representación estilizada del emblema de Shell, marca de su titular. Geometría trazada por código en `Facades._shell`, sin imágenes externas.
- Ubicaciones: OpenStreetMap (ODbL) y contraste con huellas de Overture Maps, sin copiar polígonos.

## Maqueta del Polideportivo (v12)
- `data/corrections/polideportivo/maqueta/La-Veleta.glb`: modelo de La Veleta / Comité Bar aportado por el usuario; se usa como geometría del juego.
- `data/corrections/polideportivo/maqueta/Minoldo-V4.glb`: maqueta hecha y corregida por el usuario ("Minoldo V4"). El contorno del parque viene de OpenStreetMap (© colaboradores de OpenStreetMap, ODbL, way 157802440), así que el archivo lleva esa atribución. Se usa como geometría del juego. El visor HTML que la acompaña no se guarda en el repositorio.

## Personajes y animaciones: Microsoft Rocketbox (MIT)

`game/characters/*` deriva de Male_Adult_02, 04, 09, 10 y 14, Female_Adult_01, 03 y 05, y las animaciones idle_neutral_01, walk_neutral y run_neutral (m_ y f_) de
https://github.com/microsoft/Microsoft-Rocketbox (texturas reducidas a 256 px, animaciones remuestreadas).
Los vecinos `marlon_*`, `vecino_*`, `vecina_*` y `gigante_15` combinan piezas de Male_Adult y Female_Adult de la misma biblioteca, con ropa pintada por `tools/characters/atlas_vecinos.py`.
El juego distribuido tiene que incluir este aviso:

```
MIT License

Copyright (c) 2020 Microsoft

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Punta norte del Poli
- Capturas de Street View enviadas por el usuario: sólo referencia visual. No se guardan en el repositorio ni se usan como textura.
- Texturas nuevas (`mosaico_terracota`, `mosaico_celeste`, `tierra_clara`, `pasto_gastado`): pintadas por código en `tools/textures/make_textures.py`; producción propia.

## Calidad experimental
- `game/textures/layers_fino.png`: texturas pintadas por código en `tools/textures/make_textures_fino.py`; producción propia, sin fotos.

## Recorrido hasta el VAS (`data/raw/recorrido`)
- OpenStreetMap (ODbL), descarga del 30/12/2026. Carteles con nombres en texto simple, sin logos.
- Texturas nuevas (`piedra`, `lajas`): pintadas por código en `tools/textures/make_textures_fino.py`; producción propia.

## Carteles y murales (`game/textures/carteles.png`)
- Dibujos propios hechos por código (`tools/textures/carteles*.py`) mirando fotos, sin usar sus píxeles. Letras rasterizadas con tipografías instaladas en Windows. Las marcas, los logos y el mural originales son de sus dueños: uso personal, revisar antes de publicar.

## Sierras (`game/world/sierras.dat`)

Relieve derivado de SRTM (NASA/USGS, dominio público), tesela S32W065 tomada de los Terrain Tiles públicos de AWS. La tesela no está en el repositorio: sólo el horizonte simplificado que hace `tools/osm/sierras.py`.
