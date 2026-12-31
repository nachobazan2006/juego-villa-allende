# Decisiones

Formato: decisión — motivo — alternativa descartada.

1. **Zona: Polideportivo Villa Allende** (OSM way 157802440, centro −31.28889, −64.29342) — propuesta del usuario; el polígono OSM manda sobre direcciones de sitios no oficiales — descartado: Av. Sáenz Peña 628 (fuente no oficial).
2. **Proyección equirectangular local** — error < 1 cm en 500 m (probado en `test_geo.py`), sin dependencias — descartado: UTM con pyproj (dependencia extra sin beneficio a esta escala).
3. **Intersecciones por unión de "buffers" (shapely `unary_union`) + cierre morfológico de 0,6 m** — las esquinas y T salen solas, sin casos especiales — descartado: modelar cada intersección como nodo con geometría propia (mucho código, frágil).
4. **Puentes a nivel del suelo; túneles ignorados** — el terreno es plano; ignorar puentes dejaba huecos en Av. Sáenz Peña — descartado: puentes elevados (sin relieve no tienen sentido).
5. **Relleno de manzanas con casas inventadas** (decisión del usuario) — OSM tiene sólo 17 edificios en la zona; sin relleno el barrio queda vacío — descartado: dejar baldíos.
6. **[Reemplazada por 18] Un único material con colores por vértice** — Compatibility no tiene instanciado automático (docs oficiales); 1 material = mínimos cambios de estado — descartado: materiales por tipo de edificio/suelo.
7. **Mallas agrupadas por celda (suelo, edificios, árboles en MultiMesh)** — ~3 draw calls por celda + sombras — descartado: un nodo por edificio (cientos de draw calls).
8. **Colisión de edificios con cajas orientadas (OBB)** — mucho más barato que trimesh; las huellas son casi rectangulares — descartado: `ConcavePolygonShape3D` por edificio.
9. **Piso físico único (`WorldBoundaryShape3D`)** — con terreno plano equivale a un piso por celda y nunca deja caer al jugador mientras carga — reemplazar por `HeightMapShape3D` por celda al agregar relieve.
10. **Auto arcade cinemático (CharacterBody3D)** — manejo predecible y barato — descartado: `VehicleBody3D` (física de ruedas, más difícil de ajustar y más cara).
11. **Celdas en JSON leídas y armadas en hilos (WorkerThreadPool), agregadas de a una por cuadro** — simple y medible — descartado: escenas `.tscn` pre-horneadas por celda (más tiempo de export y de carga en disco).
12. **Ciudad simulada por espejado de baldosas** — los bordes coinciden exactamente y las calles continúan; cada celda se lee y arma de cero (no se reutiliza nada) para medir como si fuera única — descartado: repetir sin espejar (calles cortadas en cada borde).
13. **Niebla a 55–95 % del radio de carga (420 m)** — oculta la aparición de celdas — descartado: niveles de detalle lejanos (no hicieron falta por los números medidos).
14. **Sin LOD de mallas ni oclusión** — la documentación 4.8 no confirma soporte en Compatibility y las mediciones muestran pocos triángulos y draw calls; no se probaron — se reconsidera si la ciudad real supera las metas.
15. **[Ajustada a 0,72 en 18] Exposición 0,55 y luz ambiente de color fijo** — con luz ambiente del cielo la imagen salía lavada en Compatibility — comparado visualmente 0,75 vs 0,55.
16. **Zona recentrada para que entren el predio entero del Poli, la Shell y el cartel (punta norte) y los comercios de Av. Sáenz Peña** — con el centro anterior quedaba afuera la punta norte, que es lo más reconocible — descartado: agrandar la zona a 750 m (más datos y celdas sin necesidad para el prototipo).
17. **Segunda descarga OSM** (`osm_20261228_025744.json`, agrega nodos `amenity`/`shop`/`tourism`) — hacían falta los nombres de los comercios; la primera descarga queda guardada con su meta archivada (`meta_osm_20261228_021457.json`) — descartado: cargar los nombres a mano.
18. **Texturas estilo PS1 (64×64, filtro "nearest") en un arreglo de texturas + color de vértice como tinte; dos materiales compartidos (opaco y recortado para rejas y hojas de palmera)** — el usuario pidió un aspecto tipo Tomb Raider y que se reconozca el lugar; con un arreglo de texturas sigue habiendo un solo material opaco por malla, así los draw calls por celda casi no cambian — descartado: un material por textura (multiplica los draw calls).
19. **Hitos del Poli cargados a mano en `data/corrections/polideportivo/landmarks.json`** (canchas, aros, torre de la agencia, torre de agua, calesita, juegos, escalones, cartel VILLA ALLENDE con palmeras, pista para caminar), ubicados en coordenadas relativas al predio (s a lo largo, t a lo ancho) a partir de la descripción y las fotos del usuario — OSM no tiene esos detalles y las fotos sirven sólo de referencia: no se copian ni se distribuyen — descartado: usar Google Maps o Street View (no permitido por las reglas del proyecto ni por los términos de Google).
20. **Estación de servicio genérica** (techo blanco con franja roja y surtidores, nombre de OSM) — no se usan logos ni marcas registradas — descartado: reproducir la identidad de la marca.
21. **Casas por lotes de 9–13 m de frente, con retiro variable, tapia o reja al frente, techo de tejas o plano con tanque de agua** — así se ven los barrios de Villa Allende y evita "casas todas iguales" — descartado: una casa por manzana centrada (lo de antes).
22. **Carteles de calle en esquinas, árboles de vereda y líneas de calzada generados desde OSM** — ayudan a orientarse con nombres reales sin datos extra.
23. **Sierras Chicas como decorado lejano al oeste** (silueta generada por código, sin niebla, sigue a la cámara) — dan la referencia de orientación típica de Villa Allende — no es relieve real ni jugable (fuera del alcance del prototipo).
24. **Ventana maximizada y estiramiento `canvas_items`** — en una pantalla de 768 px de alto la ventana de 1280×720 cortaba el HUD y el crédito de OSM — la medición (`--bench`) sigue usando 1280×720.
25. **Lugares sin datos en OSM como `place` en landmarks.json** (Sport Villa Allende, ubicación aproximada al sur del estacionamiento de la punta sur) — el usuario los nombró como indispensables; quedan marcados como aproximados y se mueven cambiando s/t — descartado: inventar posiciones exactas sin fuente.
26. **Estacionamientos con cajones pintados y autos estacionados** (OSM `amenity=parking` + uno a mano en la punta del cartel) — un gris liso no se reconocía como estacionamiento.
27. **Estación de servicio: el techo de OSM (`building=roof`) con el nodo `amenity=fuel` adentro se arma con islas de surtidores, minimercado y cartel alto con el nombre** — antes era un techo vacío que no se leía como estación; sin logos ni colores de marca.
28. **"Estación Villa Anita" (OSM `shop=mall`) se dibuja como edificio de estación de tren con andén techado** — es la antigua estación; un local genérico no se reconocía.
29. **Locales sin nombre en las cuadras de enfrente del Poli (hasta 48 m): vidriera y toldo, sin cartel** — OSM casi no tiene comercios en Río de Janeiro; no se inventan nombres. El usuario puede pasar los nombres reales.
30. **Capas visuales en `game/config/visual.json` con calidades baja/media** (luz de tarde desde el oeste, sombras cortas de 55 m, niebla por distancia + altura del color del horizonte, ajustes de color, glow sólo en emisivos con umbral HDR 1,4, faroles, ruedas que giran, HUD con velocímetro y distancia). Todas verificadas como soportadas en Compatibility en la documentación 4.8 — descartado: niebla volumétrica, SSR, SDFGI/SSIL (no soportados o caros), esqueleto del personaje (queda pendiente).
31. **Materiales extra justificados**: emisivo para faroles y luces del auto (necesario para que el glow afecte sólo eso).
32. **Zona sur y punta norte rehechas con capturas que mandó el usuario** (zonas de goma con muritos, juegos, calesita enrejada, picnic y mural sobre Río de Janeiro, cartel sobre pasto, cordones amarillos, palmeras en Derqui) — las capturas se usan sólo como referencia para ubicar y modelar a mano; no entran al juego ni al repositorio (son imágenes de Google) — descartado: usarlas como textura.
33. **Mitad norte del Poli rehecha con satélite y capturas del usuario**: una sola cancha de tierra y la de cemento (30 × 28 m, la mitad de antes) dentro de una pista de atletismo con murito de ladrillo (`oval`); óvalo chico pintado amarillo/blanco al oeste de la cancha de cemento (`paint_oval`); Dirección de Deportes al sur de la pista con explanada; vieja estación, ripio y cancha de bochas hacia Río de Janeiro. Los hitos leen los rasgos OSM antes de las correcciones (pueden reusar la forma de uno quitado) — descartado: la interpretación anterior de la pista OSM way/157802432 como líneas pintadas (el usuario aclaró que el óvalo pintado es chico y está al costado de la cancha).
34. **Torres de luz como MultiMesh (tipo "flood", igual que los faroles)**: reflectores emisivos, sin luces reales (Compatibility: máx. 8 luces por malla y costo en GPU integrada) — descartado: OmniLight/SpotLight por torre.
34b. **Ajustes con un video público del Poli (YouTube, sólo como referencia visual; no se guarda en el repo)**: caminos y explanadas de adoquín gris; estación de ladrillo con galería de columnas, salón vidriado y casita blanca; bochas al sur de la estación con piso oscuro, líneas blancas y tabla de madera; red de vóley; murito de ladrillo con baranda sobre Río de Janeiro; baranda de caño junto a la cancha de tierra; terraza del cartel con muro curvo, pérgolas, matas y jacarandás; barras con pasamanos; tachos amarillos — descartado: usar cuadros del video como textura.
35. **Poli rehecho con análisis completo del video + medición sobre foto aérea (v7)** — el usuario marcó que el ovalito pintado y el arenero estaban mal ubicados, que los arcos de la cancha de cemento tenían que enfrentarse "verticalmente", que las rejas de la cancha de tierra no existen y que el norte estaba achicado y el sur agrandado. Se revisaron los 150 cuadros (cada 0,5 s) del video y se midieron las posiciones sobre la foto aérea Esri de enero 2026 con la grilla s/t del juego encima (sólo vista, sin descargar): pista 0,06–0,405 (antes 0,10–0,38), adentro pasto; playón de cemento 32 × 40 m con dos de básquet a lo largo y fútbol de salón a lo ancho (arcos este-oeste); ovalito pintado en el pasto entre el playón y la curva sur; Dirección de Deportes chica al oeste en 0,425; bochas a lo ancho en 0,448 mirando a una casita blanca separada (0,465); estación en 0,50–0,57 con galería al oeste; juegos del lado oeste (0,765–0,89); calesita al este en 0,645; paseos de adoquín según las franjas claras. Lo que no se pudo confirmar queda con "DUDOSO" en la nota y "?" en el plano. Plano para revisar: `python tools/osm/plano.py --zone polideportivo` → `docs/polideportivo/plano.png/.svg`. Análisis: `docs/polideportivo/analisis_video.md` — descartado: seguir corrigiendo de a una cosa sin plano aprobado.
36. **Correcciones del usuario sobre la v7 (v8)**: la casita blanca separada al norte de la estación son los baños; las bochas van al sur de la estación, a lo largo del predio, con la tabla frente a la casita blanca de la estación (que vuelve a su punta sur); el gimnasio (barras con pircas) va a la izquierda (oeste) de las bochas; el tanque naranja va al lado de la calesita, del lado de Sáenz Peña; la calesita está más cerca de Sáenz Peña (s 0,735, t −0,5); se sacaron las pérgolas blancas que cortaban el muro de ladrillo de la terraza del cartel. El rectángulo oscuro de la foto aérea en s 0,44–0,46 queda sin explicar (no son las bochas).
37. **Fuentes cartográficas oficiales (v9)**:
    - **Cobertura.** De IDECOR/MapasCórdoba, sólo la capa CONAE 2022 (Pleiades Neo 30 cm, octubre de 2022) cubre el Poli; 2023 y 2024 no tienen píxeles ahí, y el vuelo de 12 cm de febrero de 2021 es anterior todavía. El geoportal municipal usa esa misma imagen CONAE más Google (descartado) y publica en vectores las parcelas, las manzanas y los ejes de calle con su ancho.
    - **Contorno.** La parcela catastral 01-02-181-001 ("Municipales para equipamiento") coincide con el contorno OSM entre s 0,10 y 0,90, con 0 a 3 m de diferencia. Al norte, el límite catastral corta la punta en diagonal (se mantiene el contorno OSM, que es lo que se ve en el terreno); al sur, la parcela sigue unos 50 m e incluye el estacionamiento, que ya estaba en OSM.
    - **Alineación.** CONAE 2022 y Esri 2026 coinciden entre sí con unos 1,5 m de diferencia.
    - **Correcciones** (nuevas claves `tag_overrides` y `way_shifts` en `corrections.json`):
      - Av. Río de Janeiro corrida 4 m al oeste, con los extremos fijos: el asfalto real va de 0 a unos 9 m del borde del predio, y la línea OSM estaba a 8–11 m.
      - Av. Sáenz Peña con 14 m de cordón a cordón; OSM sólo decía 2 carriles (9 m).
      - Baños 1,7 m al oeste (centro t 0,335).
    - **Sin cambio.** La estación y la Dirección de Deportes ya estaban dentro de ±1 m.
    - **Límite.** La imagen oficial es anterior a la remodelación y no sirve para la pista pintada, la plaza, los juegos, las bochas ni el gimnasio: ahí siguen valiendo las correcciones del usuario, el video y Esri 2026.

38. **Estética "retro realista" (v10)** — el usuario mandó dos videos de referencia (personajes estilo PS2/juegos de los 2000 con luz de atardecer), vistos sólo como referencia y no guardados:
    - **Texturas sin efecto Minecraft.** Capas de 128 × 128 (antes 64 × 64) con interpolación, suavizado y variación tonal suave en lugar de ruido por píxel; filtrado lineal con mipmaps anisotrópicos (antes `nearest`). Los recortes (reja, palmera) mantienen el borde nítido.
    - **Luz de atardecer.** Sol bajo (21°) dorado, ambiente cálido, cielo lavanda y horizonte durazno, difuso `lambert_wrap` (sombras más suaves), un poco de bloom (glow suave sólo en calidad media).
    - **Personaje nuevo** (`game/player/human.gd`): 1,79 m, unas 7,5 cabezas, hecho con superficies de revolución con sombreado suave (`Builder.add_lathe`); camisa gris carbón arremangada, jean con costuras, cinturón, zapatillas blancas, pelo castaño y cara pintada en la textura. Animación procedural sobre un esqueleto de nodos (caminar, correr con inclinación, respirar quieto, pose de salto) según la velocidad real. Un solo material compartido.
    - **Árboles** con copas de tres bultos redondeados con sombreado suave; **auto** con carrocería de hatchback por perfil (capot, parabrisas, techo, portón, vidrios laterales, paragolpes) en lugar de dos cajas.
    - **Crédito en pantalla:** se agregó "Medidas: IDECOR / CONAE".
    - Descartado: modelos o texturas descargados (licencias, peso), esqueleto importado con animaciones (requiere herramientas externas), post-proceso de pixelado o dithering (es lo que el usuario pidió evitar).

39. **Comercios de Av. Sáenz Peña frente al Poli (v11)**. El usuario mandó 28 capturas numeradas de sur a norte (Street View), vistas sólo como referencia; no entran al juego ni al repositorio.
    - **Ubicación y anchos.** Se cruzaron cuatro fuentes:
      - el catastro municipal (parcelas y ejes del geoportal de la Municipalidad, que da el frente de cada lote al metro);
      - los nodos de comercios de OSM (coinciden con ±10 m);
      - la numeración de las capturas;
      - el ancho estimado en cada foto.
      La línea de edificación oficial queda a 51 m del eje del predio, a ±1 m del borde de vereda del juego.
    - **Datos.** Están en `data/corrections/polideportivo/comercios.json`: 36 edificios y 53 locales, de Wonder (s 0,08) al Sport Club (s 1,09). Por cada edificio hay frente, fondo, alto, plantas, material, remate y locales, y por cada local vidriera, cartel, toldo y escalones. `tools/osm/comercios.py` arma huellas y fachadas, y saca los nodos OSM que reemplaza, para que no haya duplicados. El dibujo está en `game/world/facades.gd`, con un solo material compartido y cuatro capas de textura pintadas nuevas: chapa, listones, vidrio y cortina.
    - **Nombres y colores.** Los nombres van en texto liso, sin logos ni tipografía de marca. Cuando el nombre no se lee completo, el cartel va sin texto. Se respetan los colores de pintura que se ven en las fachadas: es parte de la fidelidad del entorno que pidió el usuario y difiere de la decisión 27, que usaba la estación de servicio sin colores de marca.
    - **Sin inventar.** No se modeló lo que no aparece en las capturas: al norte de Wonder (Pizza R, Vadín…) queda lo de antes. Los casos dudosos llevan `"dudoso": true` y salen en rojo en el plano:
      - el orden de Panicafé;
      - hasta dónde llega el Sport Club;
      - los nombres cortados: Las Leñ…, …a Familia y Área Deportes.
    - **Estación Villa Anita.** El edificio genérico de la decisión 28 se reemplaza por el real, de ladrillo con listones, techo verde, pasarela de reticulado, patio con palmera y canteros, y las letras de la marquesina.
    - **Revisión.** El plano para revisar se genera con `python tools/osm/plano_comercios.py --zone polideportivo` y queda en `docs/polideportivo/comercios_plano.png`.
    - **Descartado:** usar las capturas como textura, y los anchos "a ojo" sin el catastro.

40. **Poli desde la maqueta del usuario (Minoldo-V4, v12)** y correcciones a los comercios:
    - **Maqueta.** `data/corrections/polideportivo/maqueta/Minoldo-V4.glb` ("plano corregido por Nacho") es la referencia geométrica principal del predio y prevalece sobre la distribución anterior. Está georreferenciada (origen −31.28942, −64.29302, +X este, −Z norte), así que entra sin ajuste a ojo. `tools/osm/maqueta.py`:
      - lo plano (pisos, senderos, líneas) va al suelo recortado al predio y sin pisar veredas;
      - lo que tiene volumen (terrazas de ladrillo y cemento, arcos, aros, baños, edificio de chapa, bochas, calistenia, juegos, calesita, muro y baranda, cartel norte, faroles, bancos) se importa tal cual con el material compartido y una capa de textura por color (`maqueta.json`, editable);
      - las copas de árboles y las palmeras se cambian por los árboles del juego en el mismo lugar;
      - la colisión se arma con una caja por nivel de superficie, así los escalones se suben de a uno.
    - **Qué reemplaza.** Dentro del predio se dejan de usar los hitos de `landmarks.json` (siguen en el archivo; el listado está en `reports/polideportivo_maqueta.md`), el suelo OSM y los árboles OSM o dispersos. La "tribuna" de cemento que cortaba la calle era un hito viejo (escalones en s 0,07) y desaparece. Las pocas piezas de la maqueta que caen fuera del predio, sobre la vereda, no se importan.
    - **Comercios.**
      - El frente retrocede hasta detrás de la vereda real del mapa: antes la tapaba en 0,5 a 2,8 m.
      - Los extremos se recortan para no pisar calles transversales: la esquina de Azcuénaga quedaba atravesada.
      - Estación Villa Anita pasa a ser un cuerpo sur con letras y la terraza de Panicafé, el patio con palmera y pasarela, la esquina con BRISKBOX y un ala de 37 m sobre Azcuénaga con letras (captura 014 y vértice catastral de la parcela 056-100).
      - La lona del patio de 398 es Rancho Tucumano: lo indicó el usuario; va en texto liso, sin logo.
      - "Área Deportes" no va en ese local, según el usuario; queda sin nombre hasta saber dónde va.
    - **Descartado:** rehacer la maqueta a mano con primitivas del juego (se perdería fidelidad) y mezclar los hitos viejos con la maqueta (duplicados y posiciones en conflicto).

41. **Pelea y vida (MVP "onda GTA", etapa 1)** — el usuario amplió el alcance: peatones, pelea a piñas, manejar cualquier auto y tráfico pasan a estar dentro (antes figuraban fuera de alcance). Violencia arcade, sin sangre.
    - **Vida.** Nodo reutilizable `game/combat/health.gd`. Quien puede recibir golpes tiene `take_hit(hit: Hit)`; los peatones van a usar lo mismo.
    - **Golpes como datos** (`game/combat/defs/*.tres`): jab, directo y gancho encadenados. El gancho tumba. Zona de golpe esférica con control de paredes (`melee.gd`) y puntería que se corrige hacia el blanco cercano.
    - **Animación** por código sobre el mismo esqueleto de nodos de `human.gd` — descartado: animaciones importadas (ver 38).
    - **Sparring** de práctica (`sparring_pos` en `game.json`; no aparece en las mediciones, para que sigan siendo comparables). No devuelve golpes.
    - **Jugador:** 100 de vida, se recupera a los 6 s sin recibir daño, se lastima al caer de más de unos 3 m, y al quedar K.O. reaparece en el inicio a los 4 s.
    - **Prueba automática:** `game/bench/combat_check.gd`.

42. **Pasada estética PS2** — pedida por el usuario antes de sumar autos y peatones, para que lo nuevo ya nazca con este estilo. Reemplaza de la 38 el descarte de modelos descargados y las texturas de 128 px.
    - **Personajes** con esqueleto: Microsoft Rocketbox (MIT), convertidos con `tools/characters/build_characters.gd`. Caminar, correr y quieto son animaciones; pelea y salto se suman por código (`human.gd`) — descartado: Quaternius (CC0), más caricaturesco.
    - **Materiales:** cada avatar trae los suyos (cuerpo, cabeza, pelo), excepción a los dos compartidos.
    - **Texturas** de 256 px con manchas, grano y grietas pintados; el shader compartido suma mugre al pie de las paredes y rompe la repetición a lo lejos.
    - **Árboles** de planos de hojas recortadas con normales de copa redonda.
    - **Relleno** sin colisión: matas de pasto (visibles hasta 70 m), arbustos y tachos (`CellBuilder._scatter`).
    - **Luz:** menos saturación, sombras más suaves y bruma desde cerca — descartado: PBR, reflejos planares y luz volumétrica (esta última no existe en Compatibility).
    - Rendimiento **no medido** (el usuario pidió no medir en esta pasada).

43. **Nada sólido sobre calles ni senderos** (`tools/osm/clean.py`, última pasada de `build.py`) — árboles y postes se corren hasta 6 m o se sacan; frentes de comercios se achican o corren; huellas de OSM se recortan; gradas y carteles de esquina se acomodan. Lo que cambió queda listado en `reports/<zona>_calidad.md`. Dentro del predio valen los senderos de la maqueta, no los de OSM (se dibujaban superpuestos).
    - El relevamiento de comercios queda intacto en `comercios.json`; "esquina_vende" no se dibuja porque la calzada ocupa su lugar, y "resto_318" y el ala Azcuénaga de la estación quedan corridos 20 y 11 m.
44. **Autos** (etapa 2) — cuatro modelos sin marca (hatchback, sedán, camioneta, utilitario) dibujados por código desde `CarDef` (`car_body.gd`). Se puede subir a cualquiera.
    - Tres materiales compartidos nuevos (chapa, plásticos, vidrio) para tener reflejo de cielo: excepción a los dos del mapa.
    - Estacionados: una sola malla y sin procesar hasta que alguien se sube o los choca (`ParkedCars`, por celda). Los de la calle los ubica `streets.parked_cars`; son inventados.
    - Choques: daño según los m/s perdidos, abolladura en la malla, humo y motor fundido — descartado: explosiones y físicas de ruedas.
    - Atropellos: usan el mismo `take_hit` de las piñas, así sirven para los peatones de la etapa 3.
    - Rendimiento **no medido**.

45. **Peatones** (etapa 3) — 16 vecinos alrededor del jugador, siete personajes adultos de Rocketbox. Aparecen fuera de la vista y se van a más de 105 m (`Pedestrians`).
    - **Red propia** (`tools/osm/walk.py` → `walk` en `zone.json`): línea a mitad de vereda, cruces en las esquinas y pisos del predio — descartado: NavigationServer (hornear toda la zona para seguir veredas).
    - **Conducta** (`Pedestrian`, hereda del sparring): pasean, esperan antes de cruzar si viene un auto, lo esquivan, escapan de peleas y atropellos; 35 % devuelve las piñas. El K.O. no es muerte: se levantan y se van.
    - De lejos se animan cada 2 o 4 cuadros. Rendimiento **no medido**.
46. **Sin árboles en las veredas de enfrente del Poli** (pedido del usuario) — `clean.far_side_trees`; los faroles quedan.

47. **Mapa de 1 km de lado** (etapa 4; antes 500 m) — mismo centro, `size_m: 1000`, 16 celdas de 250 m y descarga OSM nueva (las anteriores se conservan en `data/raw`). Calles, plazas y 98 edificios salen de OSM y del relevamiento; 1.564 casas son inventadas (`fill_blocks`).
    - Las celdas se cargan y descargan al moverse, con el mismo radio de antes (420 m); el arranque carga sólo las cercanas.
    - Borde: vallas de calle cortada (`clean.road_ends`) y pared invisible (`main._setup_edges`) — descartado: seguir con campo abierto, el jugador salía del mapa.
    - Las huellas de OSM también se recortan sobre veredas y senderos.
    - Edificios de planta irregular: la colisión son varias cajas que siguen la huella (`cells.solids`); una sola tapaba calles.

48. **Piloto de fachada fiel: Lo de Pablo** — piezas sueltas en metros (`detalles` en `comercios.json`, dibujadas por `Facades._detail`) con los materiales de siempre. Escala por el ancho del lote (12,1 m); alturas estimadas sobre una captura de ene-2026. Rendimiento no medido.
49. **Av. Río de Janeiro, lado este** — 21 frentes a mano en `rio_janeiro.json`, aplicados al final de la generación para no mover el resto. Ubicación: OSM hasta la casa amarilla (~X 117 m); de ahí al sur, contrastada con huellas de Overture. Alturas, desniveles y divisiones: estimados sobre 18 capturas de ene-2026. Rendimiento sin medir.
50. **Alrededores del Poli** (Av. Sáenz Peña de sur a norte, Santander, Chuii, Shell) — `alrededores.json`, aplicado al final como el de Río. Los locales ya ubicados conservan su huella (`frentes`); sólo se rehacen los que estaban mal situados. Santander, Chuii y Shell: coordenadas de OSM. Alturas y divisiones estimadas sobre 43 capturas de ene-2026. Rendimiento sin medir.
51. **Tráfico** (etapa 5) — 14 autos alrededor del jugador (`traffic_cars` en `game.json`; 0 = sin tráfico), con la misma física que maneja el jugador, así chocan, atropellan y se pueden robar.
    - **Carriles** (`tools/osm/traffic.py` → `traffic` en `zone.json`): mano derecha, manos únicas y anchos de OSM, corridos donde hay estacionados. Sólo tramos desde los que siempre se puede seguir.
    - **Conducta** (`TrafficDriver`): frena por autos y personas, dobla despacio, cruza de a uno por orden de llegada, cede en pasos angostos, rodea autos abandonados. Al robarle el auto el conductor escapa o pelea. No hay semáforos ni bocinas.
    - Prueba: `res://bench/traffic_check.gd`. Rendimiento **no medido**.
52. **Punta norte del Poli y comienzo de la vereda de Sáenz Peña** — `punta_norte.json`, aplicado después de la maqueta por `tools/osm/punta_norte.py`; el GLB no se toca.
    - Hasta X 80,3 m saca terrazas, reja, gradas y árboles de vereda, y pone muros de mosaico, caño, murete curvo y árboles ramificados. De ahí al sur sigue la maqueta: las fotos no lo muestran.
    - La pista se redondea al importar (cortes de esquina de hasta 7 m, 5 m de ancho). Medidas estimadas a ojo sobre 2 capturas (sep-2024 y ene-2026). Rendimiento sin medir.
53. **Calidad "experimental"** — aprobada por el usuario el 30/12/2026: es la predeterminada. La gráfica anterior queda en `-- --calidad=media`. Todo vive en `game/world/fine_look.gd` y entra por `Meshes.fine`; mapa, colisiones y datos no cambian.
    - Cielo con nubes, sol más alto, texturas de 512 (`layers_fino`), relieve sacado de la textura, palmeras y árboles nuevos, letras VILLA ALLENDE macizas y carteles de calle con el poste por debajo.
    - Sin MSAA: costaba unos 3 ms por cuadro. Medido en Ryzen 5 5600GT (4 vistas fijas junto al cartel, con otra copia del juego abierta): `media` ~15,6 ms y `experimental` ~16,9 ms de promedio; +45 MB de video. En la PC objetivo (7520U), sin probar.
54. **Terrazas del Poli sobre Sáenz Peña** — quedan sólo las de la maqueta; se sacó de `landmarks.json` la grada a mano que las pisaba y tapaba la pista.
    - La maqueta trae cada copa en pedazos y salían 3 o 4 árboles por tronco, encima de los escalones: en ese tramo va uno por cantero (`quitar_arboles` y `arboles` en `punta_norte.json`). En el resto del predio sigue igual.
    - **Vecinos sentados:** `punta_norte.seats` saca los lugares de los niveles de la maqueta → `seats` en `zone.json` → `Seat`. 8 sentados además de los 16 que caminan; llegan, se paran y se asustan solos. La pose es por código (`Human.sit`), sin animaciones nuevas.
    - Los vecinos lejanos se borran todos juntos (antes de a uno: tardaban en aparecer en la zona nueva).
55. **Cartel de Shell** — por pedido del usuario se reemplazan los dos discos por una vieira en ambas caras del tótem. Va en la malla de la celda, con el material existente. Excepción puntual al criterio de carteles sin logos.
56. **Autos de los 2000** — siete modelos y nueve pinturas en estacionados y tránsito. Se suman rural, cupé y todoterreno. La camioneta larga conserva sus lugares. Los modelos comparten geometría entre colores y cambian sólo el material de la chapa por instancia. Se mantienen las abolladuras individuales y la cantidad de autos. Rendimiento sin medir.
57. **Recorrido Poli–costanera–Goycoechea–rotonda–VAS (versión simple)** — 22 celdas nuevas en franja, fuera del cuadrado de 1 km (`tools/osm/recorrido.py` + `recorrido.json`), con calles y huellas de OSM a distancia real. Agrandar todo el cuadrado sumaba más del doble de celdas.
    - Las celdas originales se generan igual; el arroyo Saldán también las cruza y ahí sólo reemplaza casas de relleno.
    - Arroyo: cauce hundido (`relieve` en la celda) con murete y pared invisible de 2,2 m. No se baja: el piso físico sigue plano. Ancho (13 m) y profundidad (1,9 m) estimados.
    - Estaciones, VAS, Disco y Carrefour: posición y huella de OSM; alturas, colores y carteles provisorios hasta tener fotos.
    - Peatones y tráfico aparecen buscando sólo cerca del jugador (`SpotGrid`): con el mapa grande el sorteo global casi nunca acertaba.
58. **Rotondas de Bodereau/Goycoechea y Río de Janeiro, con ACA/YPF y Axion** — `rotondas.json`, un "sector" relevado a mano (`tools/osm/sector.py`) que entra en `recorrido.py`: adentro de su `zona` no se inventa nada.
    - Canteros, isletas y playas calcados de la vista satelital del usuario sobre las calles de OSM; los carriles siempre ganan y recortan el cantero. Lo demás, mirado en 19 capturas de 2026: alturas y divisiones estimadas.
    - Monumentos, surtidores, techos y tótems son `piezas` (`game/world/piezas.gd`): primitivas en la malla de la celda, sin materiales nuevos. Suelo nuevo `ladrillo`, árboles nuevos `tipa` y `pindo`.
    - Afuera a propósito: obras viales (temporales) y cantero angosto de Goycoechea hacia el noroeste. Letras VILLA ALLENDE en el pasto de la isla norte: texto confirmado por el usuario, renglón único supuesto.
    - Donde un frente calcado llega más cerca de la calle que la vereda automática, se angosta la vereda. El edificio de Baterías está ubicado a ojo: queda fuera de la satelital.
    - Rendimiento sin medir.
59. **Radio del auto** (`game/vehicles/car_radio.gd`) — al manejar suenan al azar, sin repetir hasta dar la vuelta, los mp3 de la carpeta indicada en `game/config/radio.json`. R: otra canción; Q: apagar o prender.
    - Son temas con derechos elegidos por el usuario: ni los mp3 ni `radio.json` van a git (`.gitignore`). Sin ese archivo no hay radio y el juego funciona igual.
    - Cada mp3 se lee en otro hilo antes de su turno, para no trabar el cuadro.

## 60. VAS y Vidón Bar

Se arman con código en metros (`tools/osm/obras.py`), no con JSON a mano: son edificios donde se entra y necesitan pisos, rampas y paredes sueltas. Usan el mismo formato de sector y los dos materiales de siempre.
De OSM salen huellas y calles; de 20 capturas, las fachadas. Estimado: alturas (piso del shopping a 3,4 m sobre terreno plano), división interior y lugar del patio de comidas. Vidón no figura en OSM: la esquina (Av. Argentina, Guadalupe y Río de Janeiro) se dedujo de los rótulos de las capturas.
Los locales del patio de comidas quedan vacíos y sin marca hasta que el usuario elija. El mural de Maradona está hecho con figuras planas, sin foto.

## 61. Hipólito Yrigoyen, costanera, puentes, salón de piedra y Maluf

En `tools/osm/obras_yrigoyen.py`, igual que las obras de la 60. Calles, arroyo y senderos son de OSM; el aspecto sale de 33 capturas del usuario (las de 2013, sólo la forma) y 5 fotos del salón.
Estimado: largo, alto y reparto de los frentes de Yrigoyen, altura del Maluf, fondos que no se ven. El Maluf sigue la mitad de abajo de la imagen de referencia: blanco, sin grafitis y con las aberturas tapiadas.
El salón de fiestas es la casa de piedra (confirmado por el usuario). Está en la esquina noroeste de Yrigoyen y Alsina por la brújula de las capturas. Se puede entrar; los invitados usan el sistema de asientos del Poli.
Al arroyo no se puede bajar: los puentes se cruzan a nivel y el del peatonal Alsina es colgante, con torres, cables y cartel.
Capas nuevas `piedra` y `lajas` (hechas por código) dentro del arreglo de texturas que ya existía: no hay materiales nuevos. Árboles nuevos: `eucalipto`, `sauce` y `cedro`.
**PENDIENTE con el ciclo día/noche** (pedido del usuario): luces azules alrededor de la estructura del salón, reflectores cálidos sobre la piedra, esferas del jardín encendidas y guirnaldas entre las palmeras. Las esferas y las guirnaldas ya están puestas, apagadas.

## 62. VAS por dentro: dos niveles, vidrieras y estacionamientos

En `tools/osm/obras_vas.py`; los comercios salen de `vas_comercios.json` (plano y lista del usuario, escala 1:1: x = 1426,9 + X, z = 1257,9 − Y).
Sólo se entra a la galería, el patio de comidas, los juegos, el hall bajo y las cocheras; los locales, Carrefour y los cines son frente. Los comercios sin ubicar no se dibujan.
Entre pisos hay 3,4 m. El piso físico del juego es único: el estacionamiento "subterráneo" es el nivel 0, debajo de la planta alta, con entrada por el cubo negro y salida a la calle interna. No hay ascensor.
El puesto Sweet Sweet Way está corrido unos metros porque la calle interna del juego es más ancha que la del plano.
Estimado: anchos y fondos de vidrieras, mercadería, hall bajo, juegos y todo el estacionamiento cubierto.
Los arcos del cartel de McDonald's son un pedido expreso del usuario, como el tótem de Shell (decisión 55).

## 63. Vecinos propios (catálogo del usuario)

Los peatones genéricos se reemplazan por 18 modelos armados con piezas intercambiables de Rocketbox (`tools/characters/vecinos.json`): una sola malla y un atlas de 1536 × 1024 cada uno, mismo esqueleto y animaciones.
Marlon García no es único: tiene cuatro versiones (con y sin gorra, remera blanca o negra). El Gigante mide 2,00 m. Las seis mujeres salen de las mismas piezas, sin modelos externos.
Las caras son las disponibles en Rocketbox: se parecen, no son retratos. Marcas y escudos de la ropa van como dibujos genéricos. Los modelos viejos quedan para el jugador y el sparring.
Medido (Ryzen 5 5600GT, 16 personajes a la vista): 14,1 ms antes y 14,4 ms ahora; +11 MB de video.

## 64. Yrigoyen entre Maipú y Alsina (capturas 20 a 40)

En `tools/osm/obras_costanera.py`: comercios de la vereda oeste, casas con jardín y la orilla del mural. El orden sale de los vecinos que se repiten entre capturas; largos, alturas y posición exacta son estimados. Estado de las 53 capturas: `docs/yrigoyen_53.md`.
El mural pasa de la versión corta (CLUB BELGRANO) a la completa; los escudos van lisos. La frase final se escribe como se ve en la 22 y la 30: «Pensando en Bos / Siempre».
La manzana de los galpones termina en punta contra Saavedra: el local rosa tiene sólo 4,6 m de fondo. En esas dos cuadras no hay árboles automáticos de vereda, porque tapaban los frentes.

## 65. Logos y escudos permitidos

Por pedido del usuario se levanta el criterio de carteles sin logos: es un juego personal. Reemplaza lo dicho en las decisiones anteriores (55, 62, 63 y 64). Sigue vigente no usar las fotos como textura. Son marcas ajenas: revisar si algún día se publica.

## 66. Ciclo día/noche

`game/world/day_night.gd`: 1 minuto del juego = 1 segundo real (24 min por día, el ritmo de GTA San Andreas). Arranca 16:50, con el sol exactamente en el aspecto ya aprobado. T adelanta una hora; `-- --hora=22` la deja fija; se ajusta en `game.json`.
De noche no hay cientos de luces reales: `tools/osm/luces.py` hornea un mapa de luz (`luz.dat`, 1 px = 1 m) que los materiales suman, más halos en cada foco y vidrios que se encienden. Luces reales, sólo seis: el faro del auto del jugador y cinco que siguen al jugador para iluminar personas y autos.
Luces a mano en `luces.json` (Poli) y con `Obra.luz()` en las obras. Incluye lo pendiente de la decisión 61: azul alrededor del salón, reflectores cálidos, esferas y guirnaldas.
Vuelven las cuatro torres de la canchita de tierra, con las posiciones relevadas antes (no estaban en la maqueta).
Intensidades, colores y horarios de encendido: estimados. Medido a 1280 × 720 en Ryzen 5 5600GT: 18,9 ms de promedio de día y 18,7 de noche (18,6 antes del cambio); +37 MB de video. No probado en el 7520U.

## 67. Carteles y murales como calcomanías

Los logos armados con piezas geométricas quedaban mal. Ahora se dibujan aparte (`tools/textures/carteles.py`) mirando la foto ampliada, van en una sola lámina con transparencia y se pegan con `Obra.calco()`. Un material más para todos.
Prueba con Victoria (frente y medallón), ¡Qué Pollo!, el pirata y el emblema de Belgrano. En las fotos el emblema está gastado: el monograma C A B es lo que se adivina, no un escudo oficial copiado.
Aprobada la prueba, se pasaron así todos los carteles relevados (220 dibujos: Poli, Río de Janeiro, Yrigoyen, costanera, rotondas, VAS y Vidón). Los dibujos están en `carteles_saenz.py` y `carteles_barrio.py`, con la pluma y las marcas repetidas en `carteles_base.py`; la lámina se acomoda sola. Quedan como texto simple o renglones de color los que en la foto no se leen. La vieira 3D de Shell sigue igual.

## 68. Papanato y Hoppiness

Rehechos con 14 fotos del usuario, pieza por pieza: `tools/osm/obras_papanato.py` (escalinata, porche al que se puede subir, patio, guirnaldas, cerco y muro) y `tools/osm/obras_hoppiness.py` (terraza e interior recorrible: salón rojo con la barra y salón azul). Se nombran en `"obras"` de `rio_janeiro.json`.
Medidas y divisiones interiores estimadas. El lote de Hoppiness termina en la vereda de la esquina, así que el salón azul es más angosto que el real. Los precios de las pantallas no se leen: van renglones lisos.

## 69. Estación Villa Anita y Betos

Rehechos con diez capturas del usuario en `tools/osm/obras_estacion.py` (`"obras"` de `alrededores.json`). De la estación, los cuerpos norte y sur siguen siendo edificios de fachada (choque) y las piezas van encima; el patio, la escalinata, la terraza y la pasarela baja se recorren. Betos es todo piezas. El cartel de la esquina es Portho (antes Pan Plano y, en el juego, Dorita).
Medidas y fondo del patio estimados. La terraza de Betos es más chica que la real para que los peatones pasen por la vereda. El medallón de la pasarela no se lee: va el dibujo sin texto.

## 70. Avenida Goycoechea hasta las rotondas

Tramo del puente de Hipólito Yrigoyen a las rotondas, con 49 fotos del usuario (enero de 2026) y las anclas de su CSV, en `tools/osm/obras_goycochea.py` (`"obra:goycochea"` en `recorrido.json`). El orden de los locales sale de las fotos solapadas; las anclas 1000, 1071, 1168 y 1186 cayeron sobre su comercio. Anchos, fondos y alturas estimados.
Las calzadas de OSM mandan: el cantero central queda de 1,4 m, con tierra y cordón amarillo. El playón que OSM marca detrás de Hugo Wast va como lote verde, según la foto 29. Terreno plano: los desniveles son gradas, terrazas y rampas.
LTO by littio reemplaza a Menzi Almada y se recorre por dentro; Pintecord queda igual. De `rotondas.json` se tocó sólo lo que este tramo rehace: farmacia (ahora Red, en su lugar real), frente del FULL, galpón de Humo y autos delante de LTO.
Sin nombre porque no se lee o lo tapa un árbol: el local a la derecha de Federico, dos de Villa Norte y uno junto a Borja. El muro pintado de la foto 15 es un dibujo libre.
Corrección del 30/12 con fotos del usuario: sin cantero en la esquina de LTO (cordón amarillo y bajada rayada), Cima de dos pisos, galería del 887 con pilares claros al ras y seis locales, Bodega con playón de 9 m, y cochera con portón en la casa rosa (la parada pasa a la derecha). La Pescadería y su acceso se corrieron 3 m hacia Yrigoyen para hacerle lugar a la Bodega.

## 71. Centro: Avenida Goycoechea hasta Ricardo Balbín y primera cuadra de Rivadavia

Con las 100 capturas del usuario (casi todas de enero de 2026), en `tools/osm/obras_centro.py` (ejes, suelo, autos), `obras_centro_norte.py` (vereda norte, La Veleta, Cordiez y Rivadavia) y `obras_centro_sur.py`; carteles en `carteles_centro.py`. Orden, esquinas y carteles salen de las fotos y de OSM; anchos, alturas y fondos son estimados. La calzada pasa a 11 m (`"anchos"`). Termina en Rivadavia y Alsina: la plaza Manuel Belgrano no se tocó.
La Veleta se recorre con sus dos entradas; el interior es provisorio (el usuario va a pasar un GLB). Cordiez va con sus dos playas abiertas. Los semáforos son sólo decorado. Lo ilegible o tapado va sin nombre, y en Rivadavia lo que ninguna foto muestra se completa con casas neutras.
El recorrido ahora puede crecer hacia el oeste (celdas con índice negativo). Para que las casas, árboles y autos sorteados de lo ya terminado no cambien, `"antes"` en `recorrido.json` guarda la ruta y los sectores previos: se genera dos veces y afuera de lo nuevo queda lo de antes. `centro_antes.json` es la vieja esquina ocre, sólo para ese cálculo (la reemplaza la Galería Casona).

## 72. La Veleta desde el GLB del usuario

El local entero (fachada, terraza e interior) es `maqueta/La-Veleta.glb`; `tools/osm/modelo.py` lo pone en el lote, guarda sólo las caras visibles y arma los choques. Sirve para otros locales en GLB con el frente hacia +Z. Cambios sobre el modelo: los nombres del frente van con los logos dibujados (decisión 65), los vidrios quedan invisibles pero chocan, y los colores se aclaran. El modelo no tiene puerta al estacionamiento, así que esa entrada se sacó.

## 73. Semáforos, sonidos y mapa en pantalla

- **Semáforos:** funcionan los tres cruces de la Goycoechea (`game/vehicles/traffic_lights.gd`, posiciones en `zone.json`): verde 15 s para la avenida y 10 s para la calle, amarillo 3 s, todo rojo 1,5 s, desfasados para ir en onda. El tráfico los respeta; el jugador hace lo que quiere. Tiempos inventados.
- **Sonidos:** los 16 `.wav` de `game/audio/` los genera `tools/audio/make_sounds.py` (sin grabaciones ajenas) y los maneja `Sounds`: motor, frenada, bocina (H), choque, piñas, pasos, puerta, misiones, pájaros de día y grillos de noche.
- **Mapa:** radar abajo a la izquierda y mapa grande con M (rueda = zoom, arrastrar = mover; pausa el juego). El plano `mapa.dat` sale de `tools/osm/mapa.py`, un píxel por metro; los lugares con nombre están en `data/corrections/polideportivo/mapa.json`.

## 74. Correcciones de la Goycoechea entre Sargento Cabral y Maipú

Con el PDF del usuario (16 páginas), en `tools/osm/obras_centro_paseo.py` y `obras_centro_sur.py`: Bar Oviedo y Life Music, Grido, El Almacén Natural, Municipalidad, Paseo La Villa, Playa del Centro y Seguridad Ciudadana. Los dos espacios peatonales pedidos se caminan: el pasaje entre la galería de ladrillo y Pago Fácil, que lleva al patio, y el del Paseo La Villa entre sus dos frentes.
**Inventado a pedido:** los cuatro locales entre el Paseo y la playa (Celu Sierra, La Espiga, Punto y Coma, Calma); no hay foto ni se encontró dato público. Medidas estimadas; Seguridad Ciudadana quedó más angosta que la real. Árbol nuevo: `crespon` (flor rosada).

## 75. Motos, piñas a vehículos y robo con animación (30/12/2026)

- **Motos:** un `Car` con `CarDef.bike`, sin clase propia; las dibuja `MotoBody` (110 con escudo y 250). El conductor es un `Human` en pose fija, armada una sola vez para que no cueste por cuadro. Son el 20 % del tránsito y ocupan uno de cada ocho lugares de estacionamiento, de a dos. Un choque de más de 7 m/s tira al jugador (6 m/s al resto).
- **Piñas a vehículos:** `Car.take_hit()` con el 35 % del daño y una abolladura chica. La gente tiene prioridad: el auto recibe sólo si el golpe no alcanza a nadie. El conductor toca bocina y se va; parado, a veces se baja a pelear. Un golpe fuerte tira al de la moto.
- **Robo:** `Carjack` mueve al jugador y al conductor por código (ir a la puerta, abrir, sacar, subir; entre 1,5 y 3 s). La puerta es una hoja suelta que aparece sólo durante la animación, porque la carrocería es una sola malla. Los vehículos vacíos se abordan al instante, como antes.
- **Caídas:** posturas clave en `game/player/human_fall.gd`; `Human` apoya en el piso el tronco o las piernas en cada cuadro y corrige manos y pies. Nadie se mueve hasta terminar de pararse. `Human.LIFT` compensa los modelos cuya suela no quedaba en el piso (El Gigante, Marlon y un vecino).
- Chequeo: `game/bench/robo_check.gd`. Rendimiento sin medir.

## 76. Choque en árboles, tapias y paredes sueltas (30/12/2026)

- **Troncos, palmeras, faroles y tachos:** un cilindro fino por especie (`CellBuilder.TRUNKS`) en una capa aparte (`TRUNK_LAYER`), que frena a personas y autos pero no a la cámara. Las copas, matas, plantas y arbustos se atraviesan.
- **Tapias y rejas** entre casas: chocan siempre.
- **Paredes dibujadas sin choque:** cada pieza parada a la altura de la cintura se anota con `maybe_solid` y, al terminar la celda, `_settle` le pone una caja sólo si ahí no había otra. Así lo nuevo sale sólido sin marcarlo a mano; un hueco se deja no dibujando nada. Las escaleras quedan macizas por debajo (`fill_ramp`).

## 77. Río de Janeiro entre el Poli y la rotonda (30/12/2026)

Lo empezó Codex y se terminó acá. Fuente: 24 capturas del usuario, sólo como referencia visual. Generador: `tools/osm/obras_rio_corredor.py`; carteles: `tools/textures/carteles_rio.py`.

- **Con foto:** Zoom (869), paseo de Mapfre a Wöllen (1025 a 1047), Copello (1008), Eyro, Pet One (1070) y Text Text, Bonafide con terraza (1107), Agofa, Numen y Consultorios Médicos. Conde y Cremolatti ya estaban.
- **Simulado, para reemplazar cuando haya fotos:** las casas (`casas()`), los taludes de tierra y su arbolado (`banquinas()`) y todo el tramo desde el 786 hasta el Poli.
- **Estimado:** alturas, anchos, plataformas y desniveles. La calzada sigue plana; el relieve está en terrazas, taludes y banquinas. Constanza se dejó como en enero de 2026, aunque figura cerrada desde marzo. El renglón ilegible del cartel de odontología quedó liso.
- **`antes` por etapas:** `recorrido.json` ahora admite un `antes` dentro de otro, así cada ampliación conserva el relleno que ya estaba dibujado afuera de su zona. Sirve también para juntar ramas.
- El murito viejo frente a Bonafide se acortó: con la decisión 76 pasó a ser sólido y tapaba la escalera.
- Chequeo: `tools/osm/tests/recorrer_rio.gd` maneja los 916 m; con `-- --pie` sube la escalera y la rampa de Zoom y la escalera de Bonafide. Rendimiento sin medir.

## 78. Pelea fluida (30/12/2026)

Opción `fluid` (en `Player`, `Sparring` y `Human`), **encendida para el jugador y la gente** desde que el usuario la aprobó. Se prueba en `bench/pelea.tscn` (Tab cambia entre la de antes y la nueva).

- `game/player/human_fight.gd`: nueve golpes como posturas de cuerpo entero (dato), con anticipación, contacto y vuelta. Los pies van clavados con IK y los puños siguen una trayectoria. Cada golpe arranca desde la postura que haya, así se encadenan sin saltos.
- Tres variantes por `AttackDef`, sin repetir la última; la patada sale sólo con el otro a más de 1,25 m. Daño y tiempos siguen saliendo del `AttackDef`.
- Freno de impacto de 60 ms (90 el fuerte) sólo en los dos cuerpos, no en `Engine.time_scale`: el tránsito sigue. Sacudida de cámara y reacción con resortes según el golpe (`Hit.kind`).
- El clic vale hasta 0,18 s antes y la vuelta se puede cortar al 45 %.
- Chequeo: `--headless --fixed-fps 60 res://bench/pelea.tscn -- --chequeo`. Sin capturas de movimiento ni recursos nuevos. Falta: esquive y bloqueo.
- **Brazos:** la mano que cubre acompaña el giro del pecho (`COVER`), `_arm` corre el codo o el puño si quedaron adentro del torso y `_hinge` hace que el codo doble como bisagra.

## 79. Golpear al que está en el piso (30/12/2026)

- Con alguien tirado a menos de 1,5 m y nadie de pie adelante, el mismo botón patea (`patada_piso` y `pisoton`, alternadas; `combat/defs/4_piso.tres`, 9 de daño). Lo demora en levantarse, pero no lo mueve.
- Tirado no choca con nadie (`Sparring._solid`): antes el cuerpo seguía chocando con el jugador y se corría. Ahora se le pasa por encima.
- Si al levantarse quedaron encimados, se separan despacio (`_part`) en vez de saltar.
- `Hit.ground` marca esas patadas; los demás golpes siguen sin efecto sobre un caído.

## 80. Dirección artística: juego de 2005 en Villa Allende (30/12/2026)

- **Cielo:** azul de verano, nubes alargadas en el sombreador y atardeceres más cálidos (`FineLook`, claves de `DayNight`).
- **Sierras reales:** `tools/osm/sierras.py` lee el relieve SRTM y arma `world/sierras.dat` (sin choque). Hacia el oeste se acercan 1,5 veces a lo ancho y a lo alto, para compensar el lente del juego: conservan proporciones, no el tamaño aparente exacto.
- **Barrio por reglas** (`tools/osm/calle.py`): especie por calle, vereda de cemento, baldosa vieja o tierra, cuneta, postes con cables, cestos, pilares de luz, bocas, tapas, parches, lomos y entradas de auto. Es inventado y con semilla fija; lo relevado (`hechos` en `build.py`) no se toca.
- **Dibujo:** `Street`, `Houses` (sólo casas `invented`), `Shops` (sólo `local` inventado, sin choque y a 0,75 m de la pared) y `Detalle`, que reparte lo chico en baldosas que no se dibujan de lejos.
- **Árboles con dos mallas:** entre 62 y 92 m cada uno se funde solo de una a otra en el sombreador (`FineLook.LOD` y `LOD_END`, marca en UV2.y). La simple sale del mismo armado con menos planos: antes era otra forma, cambiaba de golpe y se notaba al manejar. Las especies son datos (`SPECIES`).
- **Suelo:** la capa `manchas` mete pasto seco, tierra y asfalto gastado sin repetición.
- **Autos:** siete siluetas más, sólo datos (`CarDef`), y pinturas viejas sin brillo. **Sonido:** benteveo, torcaza, chicharras, perro, moto, colectivo, cortadora, campana y silbato, hechos por código; tres voces como máximo.

## 81. Iglesia del Carmen, plaza Belgrano y Rivadavia (30/12/2026)

- **Hito:** la iglesia (`tools/osm/obras_iglesia.py`) es una sola malla con sombra y con sus choques propios; se dibuja completa hasta 235 m (`Detalle.hito`). Más lejos queda una silueta de unos 900 triángulos, `Landmark`, siempre cargada desde `hitos` en `zone.json` y con la bruma limitada para que la torre se vea desde lejos.
- **Medido:** planta de la iglesia y trazado de la plaza (senderos, canteros, fuente, surtidores, árboles), de OSM. **De prensa:** torre de 28 m. **Estimado por foto:** el resto de las alturas, muros, casas y especies. Sin interior: no hay referencias. El proyecto del concurso de 2022 no se usó.
- **Sectores partidos:** la zona cruza el borde del cuadrado original; `partir()` en `obras_carmen.py` reparte cada cosa de un solo lado.
- **Nuevo:** piezas `cono` y `agua`, capa `ladrillo_viejo`, árboles `cipres`, `lapacho`, `canaria` y `washingtonia`, y el cartel `car_supermax`.

## 82. Rivadavia 254, la casa del personaje (30/12/2026)

- `tools/osm/obras_casa.py`: frente, techos, cochera, jardín y patio con pileta; reemplaza a la inmobiliaria simple de la decisión 81. Por ahora no se entra. En el mapa figura como "Mi casa" (tipo `casa`).
- **Estimado** con tres capturas de 2024 y una satelital: 12,4 × 38,5 m, tamaño y lugar de la pileta, chimenea y techos.
- **Supuesto**, porque no se ve: contrafrente, pasillo lateral para llegar al patio, altura de las medianeras y muebles.
- El suelo es plano: la pileta va en un solado de 30 cm y no se puede entrar al agua.

## 83. Diez vecinos más (láminas del usuario)

Se suman `vecino_16` a `vecino_19` y `vecina_20` a `vecina_25` a los 18 de la decisión 63, sin sacar ninguno; la cantidad en la calle no cambia. Salen de las mismas piezas de Rocketbox, con piezas nuevas en `build_vecinos.gd`: rulos, rodete, cola, trenzas, moño, ojotas, cinturón y pulseras.
Las caras son las de Rocketbox: no son retratos. Simplificado: tatuajes abstractos, sin el rapado al costado de la 22 ni el logo chico de la chomba. Las láminas no van al repo.

## 84. Misiones por pasos: el cumple y la picada

`MissionDef` suma `steps`; vacío, sigue siendo "ir de A a B". Cada tipo de paso es un `MissionStep` en `missions/steps/`, y lo que crea lo anota en `MissionRunner` (`cast`, `vehicle`, `undo`), que lo borra por una única salida al ganar, fallar o abandonar (X). `Actor` cuelga de la misión y no de `Pedestrians`: no cuenta, no se recicla ni lo espanta `alarm()`.
La picada va por los carriles de `TrafficNet` (`RaceRoute`, camino más corto) y no por puntos a mano, así aguanta que se regenere el mapa. `RaceDriver` extiende `TrafficDriver`; si se atasca avanza rozando y, como último recurso, reaparece unos metros más adelante. "Viaje en auto" corrió su marcador 8 m: compartía lugar con "Hasta el cartel" y no arrancaba nunca.

## 85. Diálogos, plata y guardado

Los diálogos son datos (`dialogs/*.json`, formato en `dialogs/LEEME.md`): condiciones, efectos y respuestas los resuelve `MissionRunner`, el cuadro sólo los muestra. Los montos viven en `config/economia.json` y sólo `Wallet` cambia el saldo. La inscripción de la picada se cobra en la largada, no al aceptar, así abandonar antes no necesita devolución.
`SaveGame` escribe en `.tmp`, relee lo escrito y recién ahí reemplaza; si se corta entre los dos cambios de nombre queda el `.bak`. Un archivo dañado se aparta con otro nombre. Se guarda al terminar una misión, al dormir y al cerrar la ventana, nunca en medio de una misión. Las pruebas (`--script`) y mediciones no guardan ni muestran el menú.
Las misiones de marcador ya no arrancan solas donde aparece el jugador: primero hay que alejarse 5 m. Un rival de la picada trabado contra un auto usa el mismo `pass_through` del tránsito.
El menú es `StreetMenu`, pintado en el asfalto (parche del usuario): al empezar, frente al cartel, con "Seguir" y "Partida nueva" si hay partida; con Esc, en la calle más cercana. "Ir al inicio" guarda antes, salvo en medio de una misión, que pide confirmación.

86. **Pantalla de juego limpia, según la imagen del usuario** (`ui/hud_panel.gd`, `ui/mark.gd`) — hora con sol o luna, saldo, radar chico y dos barras; en el piso, aro de luz y rombo. La segunda barra queda llena a pie (el usuario no quiere cansancio) y en auto es su estado. La ayuda fija de teclas pasó al menú; queda sólo la tecla útil en el momento. El crédito de OSM ya no está fijo: menú, primeros segundos y mapa grande, lugares que admite la guía de atribución de la OSMF para juegos. Los locales se ven en el mapa grande, no en el radar.

87. **Luz de amanecer y atardecer rehecha** (`DayNight.KEYS`, `FineLook.light`) — cielo más azul, horizonte durazno, sol más fuerte y sombra lavanda en vez de marrón; algo más de color y contraste a toda hora. El mediodía y la noche casi no cambian. Sombras: borde más suave y hasta 80 m, cerca de +0,5 ms de placa — descartado, medido en la Radeon integrada a 1920×1009: sombras de 4096 con 4 tramos hasta 110 m (+4 a 7 ms, casi no se distinguen) y MSAA 2× (+3 a 5 ms más); el FXAA no existe en el renderizador Compatibility.

## 88. Avenida Goycoechea Sur: rotonda de Bodereau hasta Barceló

Tramo de 1,1 km desde la salida sudeste de la rotonda de Av. Bodereau (~1267) hasta Complejo Barceló (~2160, pasando Del Niágara), relevado con 74 capturas del usuario (casi todas de enero de 2026), trazas de OSM (`data/raw/recorrido_sur`, que conserva intacto `data/raw/recorrido` para `"antes"`) y parcelas catastrales de IDECOR: `tools/osm/obras_goycoechea_sur.py` (ejes curvilíneos sobre cada mano de OSM, cantero central con cordón amarillo, alumbrado, semáforos, carteles viales y Barceló), `obras_goycoechea_sur_este.py` (vereda impar NE: GNC La Cañada, Baterías Marín, Disco, Auto Express, Valkiria, Ferrocons, Bridgestone, Alto Village, Cloro Super, Lagarez/Todo Suspensión, monoblocks, El Arriero, Taller Allocco, Ferremar, Pupy/Nutribon, La Previa, Ferrucci, EMUN y Cementerio Parque) y `obras_goycoechea_sur_oeste.py` (vereda par SO: La Rotonda, Naranja X, Monk, Electro Mundo, Villa Vet, Las Piedritas/Karú, Okey, Menzi Almada, JGL, Bolaños, Seguros, Casa D'Agostino, MF/Durlock, Kapa, Predio Deportivo, canchas, Algarrobo, tira blanca con escalinata y La Granja); 64 carteles en `carteles_goycoechea_sur.py`. Calzadas de 7 m (`"anchos"`) para respetar el cantero central; lo tapado por árboles o ilegible va sin nombre; anchos finos, alturas y retiros interiores son estimados. En `recorrido.json` (`"sin_trafico"`, que vale sólo para su etapa) se marcan sin tráfico dos derivadores cortos de la rotonda de Bodereau que partían el anillo por debajo del largo mínimo de `traffic.py`.
Al integrarlo en `misiones`, el mapa anterior completo (con Río, iglesia y plaza Belgrano) pasó a ser la etapa `"antes"` del sector: `recorrido.json` queda con tres etapas encadenadas. Comparado celda por celda: fuera del sector, casas y árboles quedan idénticos.

## 89. Choques y atropellos

- **Autos:** el choque se calcula con la velocidad de uno respecto del otro y se reparte según el peso. Hay rebote, trompo si el golpe es lejos del centro y cabeceo. Rozar una pared acomoda el auto a lo largo en vez de frenarlo.
- **Atropellos** (`Car._body_hit`): hasta 15 km/h empuja; más rápido sale volando para adelante; desde 47 km/h pasa por arriba del auto y cae a un costado. `Hit.lift` marca que sale por el aire, y sirve igual para gente y jugador. `Human.launch` lo deja atravesado y lo hace girar y rodar hasta frenar; con poca fuerza sólo cae de espaldas.
- **Tirado, el jugador no choca con el auto que lo tiró** ni con los que le pasan por encima (`Player._loose`), ni recibe otro atropello. Si uno frena encima, rueda al costado antes de pararse.
- **Paredes:** el cuerpo acostado mide el triple que la cápsula que choca; `Human.keep_out` tira tres rayos (cabeza y pies) y corre a la persona lo que se haya metido.
- **Moto:** el conductor sale desde el asiento con la velocidad que traía (`last_v`) y la moto queda volcada (`fallen`) hasta que alguien la use.
- **Chispas:** un solo emisor para todos los autos, colgado de la raíz. No va dentro de `Traffic`, que espera que todos sus hijos sean autos.
- El humo necesita `preprocess`: en Compatibility las partículas que no nacieron se ven como una bola negra.

## 90. Arreglos de imagen y de misiones viejas

- **Iconos de la pantalla:** en una sola lámina (`ui/iconos.dat`, se rehace con `bench/iconos.gd`). Trazo por trazo eran hasta 265 llamadas de dibujo, un tercio del total; ahora el panel entero son 10.
- **Contraste 1.0** (era 1.09): aplastaba a negro puro las paredes y maderas oscuras.
- **Faroles `#ffdb66`:** con el naranja anterior, asfalto y vereda quedaban violeta al sumarse el azul de la noche. Está pintado en `luz.dat`: cambiarlo obliga a rehacerlo.
- **Matas de pasto** teñidas y achicadas entre 44 y 62 m (`UV2.y` = 3); el fundido de Godot no anda en Compatibility. **Asfalto** con las manchas al 40 %.
- **Misiones de ir de un lugar a otro:** las de auto no arrancan a pie (avisan), y quedar K.O. las corta.

Sigue la 90 (mapa): el pórtico de Alem son dos pilares y un dintel (era un bloque verde macizo); las rejas dibujadas con piezas van al material recortado (`piezas.gd`, `cut`) y las canchas de EMUN se ven por dentro; las ranuras de hasta 5 cm entre pisos toman la capa vecina (`cells.py`, `slits`); y la clave `entradas` de un sector corta la vereda y deja asfalto. `entradas` se aplica al final de `build.py`: si actúa antes, se vuelven a sortear casas y árboles de zonas terminadas.

## 91. Goycoechea Sur corregida con el relevamiento de noche

Con `docs/relevamiento_noche.md` (sólo confianza alta o media) se corrigió `_at_line`: a 10 m pedidos daba 8,6 u 11,7. Se rehicieron el cantero central (cortes, cuñas, árboles y farolas en su lugar) y la ubicación, el ancho o el aspecto de unos 50 frentes. Quedan abiertos los cortes del cantero que usa el tránsito (s ≈ 517–523, 796–802, 810–814 y 1043–1060).
`ZONA` quedó escrita fija en `obras_goycoechea_sur.py`, porque si cambia se mueven las casas de alrededor. Además, `recorrido.json` suma la clave `"sorteo"`, que vale sólo para la etapa final: las casas, árboles, cercos, autos y carteles de esquina sorteados en la ampliación sur, fuera de los sectores hechos a mano, se leen de `sorteo_ampliacion_sur.json`. Sin eso, mover un edificio del sector volvía a sortear cientos de casas de los barrios vecinos. Para sortear de nuevo a propósito (por ejemplo, si se suma otro sector en esa parte), se borra el archivo y el próximo `build.py` lo escribe.
Error viejo que queda anotado: en `data/raw/recorrido_sur` hay calles repetidas sin etiquetas que pisan a las buenas (24, entre ellas el último tramo de Av. Argentina). Corregirlo cambia el mapa fuera del sector; por ahora ese tramo es sólo asfalto de suelo, sin tránsito.

## 92. Semáforos reales en Goycoechea Sur

Argentina/Lisandro y Alem pasaron de columnas decorativas a la clave `"semaforos"` (mismos tiempos que el centro): columna gris de dos brazos en el cantero y postes de vereda. El poste acepta un cuarto dato opcional con la lista de cabezas. Se quitaron las sendas s 510, 525, 789, 816 y 1036, que no se ven en las referencias; los autos frenan por el nodo del cruce, no por la pintura.
Al probar varios ciclos con tránsito, los autos se chocaban o se trababan en verde, también en el centro: con semáforo nadie cedía al doblar. Ahora entran varios a la vez sólo si sus recorridos no se cortan (`traffic.enter`), y quien ya cruza no vuelve a mirar la luz. `traffic_check` prueba todos los carriles que llegan a cada semáforo y cuatro ciclos seguidos.
Claves nuevas del sector: `"sin_estacionar"` (un estacionado sorteado en la boca de Lisandro la dejaba de una sola mano), `"sin_carteles"` y `"carteles"` (postes de esquina que quedaban sobre el asfalto).

## 93. Alturas de edificios

Salen de fotos 360° con un error de ±15 %; ninguna es un dato oficial. En el centro cambiaron `cen-dieguito1` (9,5 m, tres niveles) y `cen-regina` (frontis a 6,4 y arco a 7,2; el salón de atrás queda en 4,6), las dos medidas, y `cen-indu_casa` (6,5 m), estimada por pisos. En el Sur, KAPA, el galpón gris, Disco, La Rotonda y la cerrajería se corrigieron con la decisión 91.
`cen-riling` no se tocó: la esquina blanca y amarilla de la foto es el Bar Oviedo, del otro lado de la calle, que ya tiene dos plantas (6,5 m). El terreno sigue plano.

## 94. Complejo Barceló por dentro

El salón dejó de ser una caja maciza: `tools/osm/obras_barcelo.py` arma paredes, piso, techo, puerta y todo lo de adentro; el exterior aprobado sigue en `obras_goycoechea_sur.py` y sólo cambió que las dos hojas del medio de la puerta están abiertas.
**Confirmado por el plano del usuario** (manda sobre los videos): entrada a la derecha con pasillo que entra por la pared derecha; cabina de DJ en la pared izquierda; baño de hombres en la esquina izquierda del fondo y el de mujeres al lado; barra 1 en el resto del fondo; barra 2 contra la calle con el VIP encima; pista libre con columnas finas; "COMPLEJO barceló" en la pared derecha, panel de listones, vigas, estructura curva y en cubo, cartel verde de salida.
**Del video público:** mesa de DJ rojiza con frente negro, parlantes en trípode, neón azul "VIP" del lado de la calle y azul dominante con toques magenta, verde y rojo.
**Estimado:** todas las medidas, el lugar y la forma de la escalera (contra la pared izquierda), cantidad y lugar de columnas, mesas, cabezales y parlantes, y el dibujo de los LED. La cenefa de la barra 1 no se lee en el video: lleva el logo de Barceló. Los cartelitos luminosos de la pared derecha no se hicieron (confianza baja).
La luz es la pintada de siempre (decisión 66), con radios que terminan antes de la pared, más piezas de capa `"luz"`; no hay luces nuevas de Godot. En una escalera dibujada con cajas, los escalones de menos de 30 cm de fondo y las tiras de más de 1 m frenan al jugador, porque el juego los toma por barandas. `game/bench/barcelo_check.gd` recorre todo caminando.

## 95. Carteles de Goycoechea Sur

Los 20 del relevamiento se rehicieron mirando las fotos citadas ahí. Tres formas de volumen (`tools/osm/volumen.py`): letras corpóreas, chapa con marco y lona sobre bastidor. Las letras corpóreas salen de `tools/textures/letras_gs.py`, que se corre a mano y deja los triángulos en `tools/osm/letras_gs.json`; `build.py` no necesita las fuentes.
**Sin cambiar nombre ni fondo** (la foto contradice las capturas del usuario): La Rotonda, Las Piedritas, GNC, Cerrajería Córdoba, Sepelios y Centro Financiero.
**Estimado:** el reparto de colores de Todo Suspensión (la foto está a contraluz) y "Fisiatría" en Lic. Bolaños. **Sin leyenda, porque no se lee:** dos marcas de la banda de KAPA, el tercer renglón de Bolaños y los renglones chicos de Race Sport y del Centro Deportivo. El punto amarillo de Monk no se puso: en la foto parece un reflejo del sol.
"Marina I" necesitó un frente de chapa en el alero de KAPA, que sube con el techo. La resolución se sube cartel por cartel con `ppm=`; después de regenerar la lámina hay que importar el proyecto una vez.
En Barceló, "COMPLEJO" también es corpóreo, y el pasillo y la barra 2 son `CLARO` veces más claros con sus luces bajadas a mano, midiendo capturas: de noche el brillo queda a menos del 4 % del anterior.

## 96. Choques entre autos del tránsito

`bench/choques_bench.gd` cuenta los choques en ocho zonas y dice qué hacía cada auto. Causas encontradas y corregidas:

- **Paso angosto de una sola mano:** `"n"` se marcaba sólo en el carril que se corre por un estacionado; el que venía de frente no lo sabía y nadie cedía. `traffic.py` (`_share`) lo marca en los dos cuando pasan a menos de 2,2 m. También cubre los carriles que se cruzan donde una avenida de dos calzadas pasa a una sola.
- **Curvas:** `Traffic.oncoming` buscaba al que viene en línea recta; ahora sigue el camino del auto.
- **De frente:** cada uno frenaba como si el otro estuviera quieto; ahora descuenta lo que el otro necesita para parar.
- **Turnos:** el que entraba por la fuerza le borraba el turno al que seguía cruzando (`_turns` ahora es una lista), y quien todavía tenía el turno de un cruce no miraba el siguiente, ni su semáforo. Además, el que esperó demasiado sólo entra por la fuerza si ninguno en marcha le corta el paso.
- **Recorridos que se cortan** (`Traffic.conflict`): los turnos van por cruce y no cubrían cruces pegados, incorporaciones ni vueltas en U. Cada conductor publica por dónde va a pasar (`way`) y frena antes del punto donde se corta con otro que está más cerca. No cuentan el del mismo carril, el frenado ni el que viene de frente.

## 97. Zonas de Goycoechea Sur del documento del 31/12/2026

`tools/osm/obras_goycoechea_sur_zonas.py` rehace por fuera El Motel, las dos canchas Doble 5, Sentiloco, Constantina con sus vecinos, Mi Gorda Bella y su tira, el frente oxidado con bananeros, El Gera, EMUN y el costado de Barceló sobre Del Niágara. El Motel y la segunda cancha son sectores nuevos (`obra:goycoechea_sur_motel` y `obra:goycoechea_sur_alem`); `recorrido.py` descarta del sorteo guardado lo que cae adentro, sin volver a sortear los barrios.
**De las capturas y el satélite:** ubicación de cada predio (±2 m), colores, carteles y orden de los locales. El galpón de tejas del cementerio y el pórtico verde de Alem estaban mal: eran El Motel y Sentiloco.
**Pedido del usuario:** mesas con sillas desde Mi Gorda Bella hasta el local de su derecha y mesas con sombrilla en la vereda; en la foto no están.
**Estimado:** alturas, medidas chicas, la distribución interna del motel que no se ve desde la calle, el lugar exacto de El Gera y del quincho, y el verde del césped (el satélite lo muestra negro). Los cuerpos de Sentiloco van en gris oscuro, como en enero de 2026.
**No se hizo:** la pendiente de EMUN (el juego es plano) y el interior del motel. **Sin leyenda, porque no se lee:** el cartel oxidado y el nombre en cursiva de la bijou.
Las calcomanías no tienen semitransparencia: las redes necesitan hilos de 4 cm para no cortarse y el vidrio de EMUN se insinúa con reflejos.

## 98. Gente que se junta, espera y usa el celular (31/12/2026)

Primer paso para darle vida a la calle, pedido por el usuario. Queda para después el fútbol y el boliche.
- **Parejas y grupitos** (`npc/company.gd`): dos caminan a la par sobre el mismo tramo de la red, uno a cada lado del eje; si algo tapa el paso, el que acompaña va atrás. Los grupitos (2 a 4) se paran en ronda donde hay lugar. Se turnan para hablar con los gestos de `Human.gesture`. Un susto o un golpe los separa.
- **`Mode.HANG`:** parado en un lugar fijo. Ya apoyado no mueve el cuerpo físico, así que cuesta menos que uno que camina. Los que caminan se abren para no atravesarlo.
- **Celular** (`Human.phone`): pose por código, mirando la pantalla o en la oreja. Descartado por ahora: bajar los clips de Rocketbox.
- **Paradas:** `tools/osm/paradas.py` busca los refugios en las celdas ya armadas y deja en `zone.json` dónde se espera (`paradas`) y el banco (`seats`). El que no tiene vereda cerca se saltea. Los colectivos no paran: no hay en el tránsito.
- **Cantidad según la hora:** `Pedestrians.BY_HOUR`. De madrugada casi nadie, siesta tranquila, pico a las 19. Los que esperan y los grupitos entran en el mismo total.
Las mallas ya bajan solas de unos 10.000 triángulos a 1.300 a 40 m (`generate_lods`): no hizo falta otra versión liviana.

## 99. Valkiria, por fuera y por dentro (31/12/2026)

Se arma a mano en `tools/osm/obras_valkiria.py`, en metros reales. El GLB del usuario (`maqueta/Valkiria.glb`) sirve de plano y sólo se dibuja su cartel; puesto entero quedaba al 73 %, chico y sin texturas, y no gustó. El aspecto sale de cuatro fotos del usuario, que no están en el repo.
- **De las fotos:** casona de piedra con dos arcos, escalinata y sala naranja con puerta doble; pedregullo; guirnaldas; palmeras con hojas secas colgando (`palma_vestida`, en `fine_look.gd`); salón blanco con zócalo oscuro, piso de cemento con juntas, calefactor, sillas con funda y moño lila, y cortinas de lucecitas.
- **Del modelo:** la distribución, el salón naranja con galería, la barra, la cabina, el puente de luces y los baños.
- **Inventado:** medidas, heladera, botellas, cuadros, espejos, sillón, puffs y bola de espejos.
- **Herramientas:** `malla.py` hace telas, sillas y tubos como piezas `"malla"` (no chocan solas). Lo fino lleva `"cerca"`: va a `Detalle.near` y no se dibuja a más de 90 m. `pedregullo` es una textura nueva de `make_textures_fino.py`, dibujada por código.
- **Lote:** la entrada de autos de Auto Express pasó de 4,2 a 2,5 m. El fondo del cerco es medio metro más angosto, porque Storni no es perpendicular.
- **Choques** simples, escaleras como rampas; los vidrios no se dibujan pero chocan. Se prueba caminando con `bench/valkiria_check.gd`. Sin gente ni música todavía.

## 100. Fiestas en los salones (31/12/2026)

Barceló, Valkiria y el salón de piedra de Yrigoyen tienen gente y música según la hora (`npc/party.gd`, lugares en `PLACES`).
- **Horario:** de 20 a 22, todos sentados y sin música; de 22 a 6, música, la mayoría bailando y algunos sentados; después se vacían. En Barceló se sientan en los sillones del VIP, que son los únicos asientos.
- **Gente:** `Guest` no cuenta como vecino ni usa la red de veredas; sólo existe la del salón a menos de 75 m. Aparecen y se van sin que se vea. El que baila le hace lugar al jugador. Si les pegan se quejan, pero no pelean ni escapan.
- **Baile:** por código en `Human._dance`, cinco estilos a 96 tiempos por minuto; no sigue el ritmo real de cada canción.
- **Música:** la misma carpeta que la radio del auto (`SongBox`), por los parlantes de cada lugar. Llega a unas dos cuadras (se corta a 300 m; la gente sólo aparece a menos de 75), y desde afuera se oye tapada (canal "Fiesta" con filtro). Con la radio del auto prendida baja. Yrigoyen no tenía parlantes: se agregaron dos.
- **Prueba:** `bench/salones_check.gd`.

## 101. Estado de las calles según el relevamiento vial (31/12/2026)

Una tabla, `data/corrections/polideportivo/calzada.json`, con los 53 tramos del relevamiento del usuario y las fotos que los respaldan. `tools/osm/calzada.py` la aplica al final del armado y `game/world/road_detail.gd` la dibuja. El trazado, las veredas y el grafo no cambian.
- **Superficies:** la calzada se reparte en tipos de suelo (`road_vieja`, `road_nueva`, `road_hormigon`, `road_adoquin`...). El código que busque calzada tiene que mirar `road` y todo lo que empiece con `road_`.
- **Detalles** (grietas, juntas, parches, pintura gastada, cordón pintado): una malla por celda con una sola lámina, dibujada por código en `tools/textures/make_calzada.py`. Se recortan contra la calzada y no chocan.
- **Lomada:** una sola, frente a Estación Villa Anita, confirmada por el usuario. Alto 8 cm, rampas de 1 m y meseta de 2,4 m son estimados; se cambian en la tabla. Prueba: `bench/calzada_check.gd`.
- **Sin evidencia no se dibuja:** los tramos pendientes quedan como estaban y la tabla dice por qué. La doble amarilla está sólo en Río de Janeiro 786.
- **Estimado:** límites de cada superficie, lugar exacto de grietas y de los paños nuevos de hormigón. La banquina de tierra de Río 786 ocupa el borde de la calzada que ya había.
- **Queda en contra del relevamiento:** los lomos y parches al azar de la decisión 80 siguen en las calles de barrio sin relevar.

## 102. Manejo con peso (31/12/2026)

Sólo el auto del jugador (`Car._heavy_drive`); el tránsito y las carreras rivales siguen con el simple (`_light_drive`).
- **Volante** progresivo y curva limitada por agarre (`CORNER`): hay que frenar para doblar. **Motor** que pierde empuje cerca del tope; tope 30 % más alto (moto, 10 %).
- **Freno de mano:** suelta la cola y dobla más; el agarre vuelve en menos de un segundo.
- **Carrocería:** cabecea y se inclina con un resorte; las ruedas quedan apoyadas. Es dibujo, no cambia los choques.
- **Cámara del auto:** se abre con la velocidad, mira hacia la curva, se da vuelta marcha atrás, respeta 1,6 s el mouse; C mira atrás.
- **F4** vuelve al manejo anterior, para comparar. Sacarlo cuando se decida. Prueba: `bench/manejo_check.gd`.

## 103. Vidrios, suavizado y copas (31/12/2026)

En el material de todo el mapa (`FineLook`), sin tocar el mapa: los vidrios reflejan cielo, sol y la vereda de enfrente; las vidrieras a menos de 45 m muestran un local con estanterías calculado por pixel (inventado, igual para todos los comercios); el asfalto brilla a contraluz; las copas dejan pasar sol. Bordes suavizados con MSAA 2x. Costo medido con otro juego abierto: 2 a 4 ms por cuadro. La sombra de 4096 se probó y se sacó.

Ajuste de la 102: quedaba duro al doblar; `CORNER` pasó de 14 a 23 y el volante responde más del doble de rápido.

## 104. Policía, remis y reparto (31/12/2026)

- **Policía** (`game/police/`): tres estrellas. Suman pegarle a un vecino, robar un auto con gente y atropellar (1), pegarle a un policía (2) y robar un móvil (3). Subirse a un estacionado no cuenta. Los patrulleros buscan camino con `StreetGraph` y, a pie, bajan un policía. Se los pierde sin que te vean 14 a 24 s. Detenido: multa de 20 unidades fijas por estrella (a lo sumo la mitad del saldo), dos horas menos y se vuelve al punto de partida. En las misiones no actúa. El móvil es la doble cabina con `PoliceKit` y una lámina propia (`movil_policia.png`), hecha mirando una foto del usuario. El uniforme es gorra y chaleco sobre un modelo común.
- **Trabajos** (`game/jobs/jobs.gd`, tecla J): remis en auto, reparto en moto. Propina de hasta el 25 %, menos demora y choques.
- **Precios** (`economia.json`, `_fuentes`): reales de 2026 donde hay fuente; estimados los metros por ficha, el km de envío y lo que pagan las misiones.
- **Imagen:** árboles completos hasta 48-74 m (antes 62-92) y sombras hasta 64 m (antes 80).
- Prueba: `bench/policia_check.gd` (acepta otra semilla con `-- N`).

## 105. Taller, lluvia, golpes y lomada (31/12/2026)

`Workshop`: frente a la Gomería y a Taller Allocco (locales que ya estaban) la G arregla o pinta; pintarse sin que te vean borra la búsqueda; precio por debajo del real a propósito. `Weather`: llueve cada 5 a 14 h del juego, moja el asfalto y saca agarre sólo al jugador; en las pruebas (headless) no llueve solo. Golpes: polvo, sacudón al recibir, cámara lenta en el K.O. y pedazos de chapa al chocar. Los 67 lomos inventados no se dibujan más (`Street.SHOW_BUMPS`); los autos frenan en la única lomada relevada. Las medianeras de los locales suman humedad, bajada de agua, aire y ventiluz: son detalles genéricos, no relevados.

## 106. Misión C: el celular robado (31/12/2026)

`celular.tres`, de 9 a 21 en plaza Belgrano. Paso nuevo `ChaseStep` (a pie con `Runaway` sobre `WalkNet`, después en moto con `RaceDriver` por una de dos rutas) que sirve para cualquier persecución. Los diálogos suman `marca` y `borrar_marca`: el barrio recuerda si apretaste al Pulga. No hay modelo de señora mayor: Doña Nelly usa `vecina_21`. Quedaron afuera del plan el celular en la mano, levantarlo del piso y la animación de entregarlo. Prueba: `celular_check` con `pie`, `moto0` o `moto1`.
