# Relevamiento de la noche

Goycoechea Sur contrastada con la realidad. Están los cinco paquetes, en este orden: 1, 2, 4, 3 y 5. El centro se miró sólo para sendas, semáforos, alturas y algunos carteles.

## Cómo leerlo

- **s**: metros sobre el eje de la mano NE (`NB_LINE`), igual que en `G_ne`. En la vereda SO va además **sS**, el metro sobre `SB_LINE` que usa `G_sw`.
- **dm**: distancia al medio del cantero. Para `G_ne`/`G_sw` restale unos 5 m (media separación entre ejes).
- **Coordenada**: (x, z) del juego, redondeada al metro, en el frente o en el objeto.
- **F66**, etc.: foto 360° de Panoramax, del 17/12/2025 (F6, del 13/12/2025). **SAT**: satélite de Esri, del 29/01/2026.
- **Todo lo de F y SAT lo miré yo. Lo de OSM es leído**, no visto.
- Precisión: ±2 m a lo largo en cordones y techos vistos en SAT, ±4 m en lo ubicado sólo por foto. El GPS de las fotos en marcha venía adelantado hasta 20 m y lo corregí con las bocacalles.
- No hay fotos de calle después de s 800. De ahí a Barceló sólo hay SAT y OSM, sin fachadas.

### Contradicciones con las capturas del usuario

El tramo se armó con 74 capturas del usuario, casi todas de enero de 2026 (decisión 88). No están en la PC, así que no las pude comparar. Son más nuevas que mis fotos y mandan:

- **Lugar, ancho y retiro**: corregir. La decisión 88 dice que eran estimados.
- **Nombre y color ya puestos**: si contradicen mis fotos, no tocar. Están en "No tocar sin confirmar".

## Error de código que mueve toda la vereda SO

`tools/osm/obras_goycoechea_sur.py`, línea 62, en `_at_line`: dice `(-uz, uz)` y debe decir `(-uz, ux)`, como explica su propio comentario. **Arreglarlo antes que nada.**

- Medido con d = 9: en s < 400 los puntos SO quedan 0,6 a 1,6 m más cerca de la calle; en s > 400, 2,7 a 3,1 m más lejos y corridos a lo largo.
- Afecta lotes SO, borde SO del cantero, semáforos y sendas.
- Al arreglarlo se mueve toda la vereda SO. Hay que revisar que nada pise la calzada ni salga de la zona.

## Paquete 1: Goycoechea Sur

### 1A. Lo que más se nota

| Lugar | Hoy en el juego | En la realidad | Link | Fecha | Confianza |
|---|---|---|---|---|---|
| Cantero central, s 20–1190 | 12 pedazos, cortados en cada bocacalle | Continuo. Sólo se corta en Argentina/Lisandro (s 498–540), Alem (803–825) y Del Niágara (1039–1068). No se corta en Lugones, Peñaloza, Storni, Austral, Rolland, Ricardi, Córdoba, Del Cid ni Raúl del Llano | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer), [F88](https://api.panoramax.xyz/?pic=106035cf-3bfc-4aad-b0d1-e86213bd09d9), [F239](https://api.panoramax.xyz/?pic=da9c910f-ce1c-4e3b-8dc6-e41e9f894051), [F418](https://api.panoramax.xyz/?pic=dda0b52f-3f52-4aa6-b6f0-a87969f1ef02), [F663](https://api.panoramax.xyz/?pic=e6d0a9d6-c576-4c48-b7d6-a219be263964) | 01/2026 | alta |
| Cantero, s 468–498 (860, 1512) | Ancho normal hasta 507 | Se angosta hasta ser casi un cordón amarillo: hay un carril extra para doblar a la izquierda en la mano SO | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer), [F498](https://api.panoramax.xyz/?pic=53d97f73-4cb6-42ef-ad82-17d1aca7a96a) | 01/2026 | alta |
| Cantero, s 540–575 (900, 1574) | Ancho normal desde 528 | Cuña angosta que se va ensanchando | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer), [F555](https://api.panoramax.xyz/?pic=2a999de9-cb25-4dd3-a5fb-5bad12bd17b9) | 01/2026 | media |
| Árboles del cantero | Uno cada 19 m, alternando dos tipos | Grupos irregulares; posiciones en 1B. Copa ancha de sombrilla, tronco bajo, abierto en dos e inclinado, hoja fina, 5–7 m (alto a ojo). Especie: sin referencia | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer), [F88](https://api.panoramax.xyz/?pic=106035cf-3bfc-4aad-b0d1-e86213bd09d9), [F263](https://api.panoramax.xyz/?pic=74de8666-3126-46be-b940-b19a6004eaa4), [F335](https://api.panoramax.xyz/?pic=8196ea30-f811-4e86-94e9-6f34068f3fc8) | 01/2026 | alta (lugar), media (forma) |
| Cantero, s 825–1040 (1096, 1891) | Árboles cada 19 m | Casi sin árboles: pasto, farolas y algún arbusto | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 01/2026 | alta |
| Alto Village, NE, s 331–380 (794, 1399) | s 344–380, dm ≈ 24 | Empieza 13 m antes y está 6 m más cerca: frente a dm ≈ 17,5. Dos plantas, alero metálico claro y cinta de ventanas. Tótem alto gris en s ≈ 335 | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer), [F360](https://api.panoramax.xyz/?pic=8c545ac5-7f61-4ba7-94f8-632cb351b57e), [F388](https://api.panoramax.xyz/?pic=e15a2d48-a8bc-4398-ac7b-3d15fcd75d3b) | 01/2026 | alta |
| Disco, NE, s 133–176 (644, 1264) | s 119–181,5, dm ≈ 39 | Nave más angosta (43 m) y unos 8 m más cerca: dm ≈ 31. Blanca, 2–3 franjas negras a la izquierda, alero oscuro. Tótem rojo redondo en s ≈ 126 y acceso de pilares rojos en s 164–170 | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer), [F136](https://api.panoramax.xyz/?pic=b04a3f97-2a54-427a-af98-f6a68ce75350), [F162](https://api.panoramax.xyz/?pic=7866fae9-047e-4d80-8ce4-72ef98e9544b), [F188](https://api.panoramax.xyz/?pic=6a8a6391-2684-45b2-90ce-f2b6c6524780) | 01/2026 | alta |
| Esquina NE de Av. Argentina, s 495–520 (885, 1524) | `esq_1699` en s 493,5–509,5 | El edificio cae sobre la calle: Argentina entra en diagonal y ocupa s 495–520. La casa real está en s 475–487, con muro de piedra y reja | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer), [F498](https://api.panoramax.xyz/?pic=53d97f73-4cb6-42ef-ad82-17d1aca7a96a), [F527](https://api.panoramax.xyz/?pic=43114377-822b-4c27-bc9f-c7d384541f62) | 01/2026 | alta |
| KAPA, SO, s 468–507 (sS 462–501) (846, 1528) | `kapa` en sS 484,5–500,5 (16 m), dm ≈ 15 | Ocupa unos 39 m, a dm ≈ 21. Negro, alto (unos 8 m, en cuña: **corregido**, antes puse "bajo"), alero largo con cielorraso de madera, vidriera corrida con banda amarilla, gris y blanca de marcas. "Marina I" en letras blancas en el extremo NO; logo KAPA en la esquina SE. Vereda ancha de adoquín y escalones en la esquina | [F498](https://api.panoramax.xyz/?pic=53d97f73-4cb6-42ef-ad82-17d1aca7a96a), [F527](https://api.panoramax.xyz/?pic=43114377-822b-4c27-bc9f-c7d384541f62), [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 01/2026 | alta |
| Lubricentro, SO, s ≈ 458–468 (sS 452–462) (835, 1504) | `lubricentro_1681` en sS 467,5–484 | Existe, pero antes de KAPA y más angosto: unos 10 m. Cenefa ancha de chapa blanca, reja negra, playa con tambores naranja y cartel vertical "Baterías" | [F471](https://api.panoramax.xyz/?pic=21cf599f-a101-44f9-b0e5-6cd03a02e8ab), [F498](https://api.panoramax.xyz/?pic=53d97f73-4cb6-42ef-ad82-17d1aca7a96a) | 17/12/2025 | alta (orden), media (metros) |
| Carteleras, SO, s 708–752 (sS 702–746) (980, 1728) | Paredón de 6 afiches en sS 706–737 (unos 31 m) | La fila es más larga, unos 44 m, con pocos carteles grandes y apaisados (unos 2,7 m de alto) en vez de marcos chicos. Marcos blancos y azules, zócalo de chapa y un portón. Atrás, árboles | [F734](https://api.panoramax.xyz/?pic=1dcdff6e-05ea-405f-aa1a-1bf96f845341), [F752](https://api.panoramax.xyz/?pic=f9918a11-e574-433f-b67f-f06c67391219) | 17/12/2025 | alta (carteles), media (metros) |
| Casa de piedra 1821, NE, s 605–622 (939, 1616) | `chalet_1821` en s 635–650; en el lugar real está `chalet_1747` | Está antes de Romano Rolland, no después. Tejas y columnas de piedra | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer), [F637](https://api.panoramax.xyz/?pic=af537bad-605f-4dde-9c81-a06037b4f96d) | 01/2026 | media |
| Monoblock 2, NE, s 636–660 (957, 1646) | s 651,5–664,5, frente a dm ≈ 16 | Arranca en la esquina de Rolland, a dm 11–12. Salmón con ventanas verdes | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer), [F663](https://api.panoramax.xyz/?pic=e6d0a9d6-c576-4c48-b7d6-a219be263964) | 01/2026 | alta |
| Canchas EMUN, NE, s 922–947 (1113, 1886) | Una al lado de la otra, d 4,5–18,5; el lote sigue hasta s 969 | Dos canchas verdes, una detrás de la otra, dm 17–42. Atrás, galpón largo de techo celeste y gris | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 29/01/2026 | alta (lugar), media (color) |
| Calle entre EMUN y el cementerio, NE, s 949–958 (1121, 1903) | No está: lo tapa el lote de EMUN | Calle de asfalto que sale de la avenida hacia el fondo. Nombre no verificado. Antes de EMUN, en s 908–917, hay otra de tierra | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 29/01/2026 | alta |
| Cementerio Parque, NE, s 960–1042 (1146, 1943) | s 970–1038, fila de 10 palmeras al frente | Va de s 960 a 1042. Césped abierto con pocos árboles y edificio blanco largo al fondo, s 970–1027, dm 49–60. Hay una fila de árboles finos en la vereda que puede ser la de palmeras: dejarla | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 29/01/2026 | alta (planta) |

### 1B. Medidas del cantero y del mobiliario

**Tramos sugeridos para `CANTEROS`:** (20, 498), angostando desde 468; isleta (509, 517); (540, 803); (825, 1039); isleta triangular (1051, 1060); (1068, 1190), o hasta donde termine la zona del sector. No invadir los carriles ni `rotondas.json`.

**Dudoso (confianza baja, no implementar):** en F388 parece haber una punta amarilla en s 372–380, como si el cantero se cortara. En SAT no se ve corte.

**Árboles del cantero, s y (x, z), sacados de SAT, ±2 m:**
40 (540, 1213); 53 (549, 1221); 60 (555, 1226); 73 (564, 1235); 87 (574, 1244); 95 (580, 1250); 117 (597, 1264); 184 (649, 1307); 200 (662, 1317); 217 (675, 1327); 226 (682, 1333); 234 (688, 1338); 250 (701, 1348); 268 (715, 1359); 282 (726, 1367); 293 (735, 1374); 302 (742, 1379); 312 (750, 1386); 322 (758, 1392); 334 (767, 1399); 345 (776, 1406); 352 (781, 1410); 360 (787, 1415); 378 (801, 1427); 386 (806, 1432); 396 (813, 1440); 400 (815, 1442); 416 (824, 1456); 431 (832, 1468); 446 (840, 1480); 462 (849, 1494); 577 (910, 1591); 584 (914, 1597); 594 (919, 1606); 605 (925, 1615); 618 (931, 1626); 641 (943, 1646); 650 (948, 1654); 660 (953, 1662); 675 (960, 1675); 688 (967, 1687); 697 (972, 1694); 709 (978, 1704); 718 (983, 1712); 758 (1005, 1746); 774 (1014, 1759); 789 (1022, 1772); 1071 (1171, 2011); 1080 (1176, 2018); 1092 (1182, 2028); 1100 (1187, 2035); 1110 (1192, 2044); 1124 (1199, 2056); 1135 (1205, 2065); 1146 (1211, 2074). Arbolitos jóvenes: 145 (618, 1283); 165 (634, 1295).

| Lugar | Hoy en el juego | En la realidad | Link | Fecha | Confianza |
|---|---|---|---|---|---|
| Cordón y suelo del cantero | Pasto parejo, cordón amarillo | Pasto ralo con tierra. Cordón alto, amarillo desteñido y vivo sólo en las puntas | [F88](https://api.panoramax.xyz/?pic=106035cf-3bfc-4aad-b0d1-e86213bd09d9), [F335](https://api.panoramax.xyz/?pic=8196ea30-f811-4e86-94e9-6f34068f3fc8), [F498](https://api.panoramax.xyz/?pic=53d97f73-4cb6-42ef-ad82-17d1aca7a96a) | 17/12/2025 | alta |
| Farolas del cantero | Doble brazo cada ~42 m | Existen: columna fina gris, dos brazos curvos en Y, luminaria plana. Mantener y repartir en el cantero continuo | [F136](https://api.panoramax.xyz/?pic=b04a3f97-2a54-427a-af98-f6a68ce75350), [F335](https://api.panoramax.xyz/?pic=8196ea30-f811-4e86-94e9-6f34068f3fc8), [F663](https://api.panoramax.xyz/?pic=e6d0a9d6-c576-4c48-b7d6-a219be263964) | 17/12/2025 | alta (forma), media (distancia) |
| Líneas de calzada | Sin verificar en el juego | Mano SO: 3 carriles, dos líneas blancas cortadas, y amarilla continua junto al cantero. Mano NE: 2 carriles, una blanca cortada. Entre s 468 y 498 la SO suma el carril de giro | [F335](https://api.panoramax.xyz/?pic=8196ea30-f811-4e86-94e9-6f34068f3fc8), [F471](https://api.panoramax.xyz/?pic=21cf599f-a101-44f9-b0e5-6cd03a02e8ab), [F498](https://api.panoramax.xyz/?pic=53d97f73-4cb6-42ef-ad82-17d1aca7a96a), [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 17/12/2025 | alta |
| Postes de luz, vereda SO | Sólo hay tendido en la NE | También en la SO: madera y hormigón, con crucetas y cables | [F66](https://api.panoramax.xyz/?pic=015ecabb-85cd-4f5b-aa45-17bb4b3ad2e6), [F471](https://api.panoramax.xyz/?pic=21cf599f-a101-44f9-b0e5-6cd03a02e8ab), [F527](https://api.panoramax.xyz/?pic=43114377-822b-4c27-bc9f-c7d384541f62) | 17/12/2025 | alta |
| Transformadores, NE: s ≈ 32 (543, 1198), 375 (806, 1416), 577 (920, 1585) | No están | Subestaciones de dos postes con transformador | [F47](https://api.panoramax.xyz/?pic=7489a699-b9c1-403c-be46-3cf8a8f3a863), [F388](https://api.panoramax.xyz/?pic=e15a2d48-a8bc-4398-ac7b-3d15fcd75d3b), [F583](https://api.panoramax.xyz/?pic=7505cd71-5a56-4ed1-beb9-7226a04980bd) | 17/12/2025 | media |
| Veredas | Embaldosado parejo | Losa u hormigón, con franja de pasto y tramos de tierra. Cordón blanco, amarillo en esquinas y paradas | [F88](https://api.panoramax.xyz/?pic=106035cf-3bfc-4aad-b0d1-e86213bd09d9), [F239](https://api.panoramax.xyz/?pic=da9c910f-ce1c-4e3b-8dc6-e41e9f894051), [F263](https://api.panoramax.xyz/?pic=74de8666-3126-46be-b940-b19a6004eaa4), [F471](https://api.panoramax.xyz/?pic=21cf599f-a101-44f9-b0e5-6cd03a02e8ab) | 17/12/2025 | alta |
| Cubo de hormigón (658, 1314) y cilindro (958, 1671) | No están | Bases de esculturas de hierro: la primera parece una araña u otro animal; la segunda no se distingue | [F214](https://api.panoramax.xyz/?pic=8b4854aa-b983-4131-aad3-e05b74b7c0ac), [F687](https://api.panoramax.xyz/?pic=909616b5-adae-42c0-aac7-3fad1f251360) | 17/12/2025 | media |
| Ceda el paso (529, 1202) | No verificado | Triángulo en la punta del cantero, junto a la rotonda | [F30](https://api.panoramax.xyz/?pic=06d74fab-5317-4ace-a242-0891ba4241cb) | 17/12/2025 | alta |

### 1C. Vereda NE (impar)

| Lugar | Hoy en el juego | En la realidad | Link | Fecha | Confianza |
|---|---|---|---|---|---|
| GNC La Cañada, s 47–77 (564, 1216) | Marquesina blanca de surtidores sobre 4 columnas e islas, cerca de la calle | Entrada ancha de asfalto que sube al fondo. Sin surtidores al frente; caseta y marquesina baja naranja y roja, atrás. Pilar blanco, murete con flecha "SALIDA", poste blanco con caja roja "GNC". Pasto con muretes en s 57–77 | [F66](https://api.panoramax.xyz/?pic=015ecabb-85cd-4f5b-aa45-17bb4b3ad2e6), [F88](https://api.panoramax.xyz/?pic=106035cf-3bfc-4aad-b0d1-e86213bd09d9) | 17/12/2025 | alta (no se ve marquesina blanca al frente), media (fondo) |
| Baterías Marín, s 79–103 (584, 1240) | s 73,5–102, dm ≈ 14; a la izquierda, un cuerpo de dos plantas (`marin_casa`) | Casi sobre la vereda, dm 9–10. Una planta, blanca y gris claro, con rejas y escalones rojos. Cartel blanco de letras rojas en la esquina del techo. **Corregido:** el cuerpo de dos plantas de la izquierda existe, retirado; `marin_casa` está bien | [F88](https://api.panoramax.xyz/?pic=106035cf-3bfc-4aad-b0d1-e86213bd09d9), [F112](https://api.panoramax.xyz/?pic=e06cc788-5d56-44f6-8584-1e4c8fb23636), [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 01/2026 | alta |
| Casa 1377, s 176–192 (658, 1296) | s 186–203 | Unos 10 m antes. Blanca, tejas a dos aguas, vidrieras con ropa; módulo gris a la derecha. Entrada de autos en s 193–197 | [F188](https://api.panoramax.xyz/?pic=6a8a6391-2684-45b2-90ce-f2b6c6524780), [F214](https://api.panoramax.xyz/?pic=8b4854aa-b983-4131-aad3-e05b74b7c0ac), [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 01/2026 | alta |
| Valkiria, s 197–227 (678, 1315) | s 204–222 | Más larga. Muro blanco bajo con pilares, palmeras altas con hojas secas colgando, techos naranja y santa rita | [F214](https://api.panoramax.xyz/?pic=8b4854aa-b983-4131-aad3-e05b74b7c0ac), [F239](https://api.panoramax.xyz/?pic=da9c910f-ce1c-4e3b-8dc6-e41e9f894051), [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 01/2026 | alta |
| Tira 1401–1459, s 242–327 (744, 1348) | s 236–323 | Correr unos 5 m. Playa al frente, con árboles y pindós en el borde: s 246, 257, 270, 286, 301 y 314 | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer), [F263](https://api.panoramax.xyz/?pic=74de8666-3126-46be-b940-b19a6004eaa4), [F287](https://api.panoramax.xyz/?pic=9d25c647-2489-4d26-9157-20bec9b78962), [F310](https://api.panoramax.xyz/?pic=7a38f0af-d898-496e-9b59-3f515b9d4816) | 01/2026 | alta |
| Bridgestone, s 322–333 (773, 1381) | s 327–342,5 | Unos 5–9 m antes y más angosto. Pared roja y blanca, tótem vertical con "B" | [F335](https://api.panoramax.xyz/?pic=8196ea30-f811-4e86-94e9-6f34068f3fc8), [F360](https://api.panoramax.xyz/?pic=8c545ac5-7f61-4ba7-94f8-632cb351b57e) | 17/12/2025 | alta |
| Alto Village, carteles | Nelson, Abierto, Farmacia, Andreani, iptel | Mismo orden: Nelson (azul, en la esquina), "ABIERTO" y "FARMACIA 24 HS" (fucsia), Andreani (rojo) y otros en naranja y celeste. Mantener | [F360](https://api.panoramax.xyz/?pic=8c545ac5-7f61-4ba7-94f8-632cb351b57e), [F388](https://api.panoramax.xyz/?pic=e15a2d48-a8bc-4398-ac7b-3d15fcd75d3b) | 17/12/2025 | alta |
| Landi y pasaje, s 380–402 (819, 1426) | `landi` bordó en s 380–386,5; pasaje en 389–396 | Edificio oscuro con árboles adelante y frontón rojo. Pasaje de tierra o adoquín en s 395–402 | [F418](https://api.panoramax.xyz/?pic=dda0b52f-3f52-4aa6-b6f0-a87969f1ef02) | 17/12/2025 | media |
| s 403–432 (834, 1448) | `obra_1575` gris y casa 1601 con afiches | Local oscuro de madera (s 403–412), paredón de afiches, casa blanca de losa (415–428), camino (428–432) | [F418](https://api.panoramax.xyz/?pic=dda0b52f-3f52-4aa6-b6f0-a87969f1ef02), [F444](https://api.panoramax.xyz/?pic=063b50f1-3322-4d12-abed-85baa349b3b0) | 17/12/2025 | media |
| Cloro, s 432–450 (846, 1471) | `cloro_super`, s 431,5–449 | Coincide: ladrillo rojizo, cartel azul, pegado a la vereda | [F444](https://api.panoramax.xyz/?pic=063b50f1-3322-4d12-abed-85baa349b3b0), [F471](https://api.panoramax.xyz/?pic=21cf599f-a101-44f9-b0e5-6cd03a02e8ab) | 17/12/2025 | alta |
| Todo Suspensión/Lagarez, s 550–575 (914, 1571) | dm ≈ 18 | dm ≈ 14. Ladrillo, dos plantas, lona azul, blanca y roja en diagonal, puertas amarillas. Cipreses altos en s ≈ 527 y 540 | [F583](https://api.panoramax.xyz/?pic=7505cd71-5a56-4ed1-beb9-7226a04980bd), [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 01/2026 | alta |
| Dúplex, s 663–672 (967, 1662) | `duplex_bicolor` mostaza y `duplex_salvia`, s 665–676 | Uno amarillo vivo y otro verde oscuro | [F687](https://api.panoramax.xyz/?pic=909616b5-adae-42c0-aac7-3fad1f251360) | 17/12/2025 | media |
| Esquina Ricardi, s 692–700 (982, 1687) | `casa_ricardi_se` blanca, dos plantas, s 689,5–700,5 | Casa azul petróleo; siguen casas blancas | [F711](https://api.panoramax.xyz/?pic=c5b4fb3c-47d3-41f0-adb4-a275958618ff) | 17/12/2025 | media |
| Monoblock 1, s 707–728 (992, 1707) | s 713,5–729,5, dm ≈ 16 | Con torre cilíndrica. **Corregido:** en la foto parece retirado, no cerca de la vereda; no mover | [F734](https://api.panoramax.xyz/?pic=1dcdff6e-05ea-405f-aa1a-1bf96f845341), [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 01/2026 | baja (retiro) |
| Local "OBLEAS / GNC", s 755–762 (1014, 1740) | No está; ahí va `radiadores_pino` (s 756,5–764), que en la foto queda en 762–770 | Local chico amarillo y verde, entre El Arriero y Radiadores Pino | [F768](https://api.panoramax.xyz/?pic=cec335ad-18d4-4dfe-8fb8-cbbd19d0294b) | 17/12/2025 | media |
| Pollo a la Leña, s 776–785 (1026, 1758) | `pollo_lena`, s 774–785,5, naranja; la chimenea a franjas está | Frente oscuro con rejas y zócalo rojo anaranjado, chimeneas metálicas. La chimenea alta a franjas coincide | [F784](https://api.panoramax.xyz/?pic=c0f44734-0a4c-4146-bc76-b525f1b80029), [F792](https://api.panoramax.xyz/?pic=08b25aa9-7b4d-42f6-83ad-f6a3164a05ad) | 17/12/2025 | alta |
| Cartelera de Personal, s 786–800 (1033, 1769) | No está; ahí va `salmon_1935` | Cartelera celeste, larga, detrás de la garita | [F792](https://api.panoramax.xyz/?pic=08b25aa9-7b4d-42f6-83ad-f6a3164a05ad), [F799](https://api.panoramax.xyz/?pic=9ed0e9b6-250d-4671-a7ad-3838ce191902) | 17/12/2025 | alta |
| Nuevo Look, s 805–822 (1045, 1785) | `toldo_negro` (s 797,5–805,5) y `ladrillo_1951` (806–817,5) | Un solo local de ladrillo y tejas, cartel negro de letras amarillas | [F799](https://api.panoramax.xyz/?pic=9ed0e9b6-250d-4671-a7ad-3838ce191902) | 17/12/2025 | media (de lejos) |
| Fachadas de s 825 a 920 | Ferremar, Pupy, La Previa, Ferrucci | SAT muestra galpones y locales continuos hasta s ≈ 900, a dm 14–16. Fachadas: sin referencia mía; dejar lo de las capturas | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 29/01/2026 | baja |
| Barceló, techo del salón, s 1062–1082 (1186, 2002) | s 1068–1084, dm 16–38 | Techo blanco, dm 17–40. Coincide dentro del error; no mover | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 29/01/2026 | alta |

### 1D. Vereda SO (par)

| Lugar | Hoy en el juego | En la realidad | Link | Fecha | Confianza |
|---|---|---|---|---|---|
| La Rotonda, s 45–57 (sS 42–54) (539, 1230) | `la_rotonda`, dos plantas, gris, 6,1 m | Local de una planta con frente naranja, banderines y cartel oscuro "Repuestos Motos La Rotonda". Al lado, Texsal (cartel rosa), que sí tiene planta alta gris y medianera sin revocar | [F47](https://api.panoramax.xyz/?pic=7489a699-b9c1-403c-be46-3cf8a8f3a863), [F66](https://api.panoramax.xyz/?pic=015ecabb-85cd-4f5b-aa45-17bb4b3ad2e6) | 17/12/2025 | media |
| Local azul, s ≈ 57–65 (546, 1236) | `azul_1289`, sS 57,5–64,5 | Coincide: azul Francia, una planta. Cartel azul de lotería (lectura parcial) | [F66](https://api.panoramax.xyz/?pic=015ecabb-85cd-4f5b-aa45-17bb4b3ad2e6) | 17/12/2025 | alta |
| Cartelera y portones, s 70–90 (sS 67–87) (560, 1246) | Tapia blanca con afiche de Naranja X, sS 64,5–79 | Cartelera blanca de marco rojo, paño rojo, portones de chapa oxidados y portón de madera | [F88](https://api.panoramax.xyz/?pic=106035cf-3bfc-4aad-b0d1-e86213bd09d9) | 17/12/2025 | alta |
| Monk, s 92–103 (sS 89–100) (574, 1260) | sS 79,5–92 | Unos 12 m más al SE. Frente de cañas en abanico, dos persianas oscuras, cartel negro cuadrado "MONK / TALLER" | [F112](https://api.panoramax.xyz/?pic=e06cc788-5d56-44f6-8584-1e4c8fb23636) | 17/12/2025 | alta |
| Embragues, s 105–112 (sS 102–109) (582, 1267) | `embragues` pegado a Monk, con techo a dos aguas al frente, sS 92,5–105 | Entre Monk y Embragues hay un camino de tierra, con una casa de piedra a dos aguas al fondo. Embragues da a la calle con un paredón bajo pintado "Embragues / Auto Express" | [F112](https://api.panoramax.xyz/?pic=e06cc788-5d56-44f6-8584-1e4c8fb23636) | 17/12/2025 | alta |
| Electro Mundo, s 113–130 (sS 110–127) (592, 1281) | Cochera sS 106–115,5 y edificio 116–126,5 | El orden coincide: cochera del lado NO y edificio después. Dos plantas de ladrillo, persiana, cartel oscuro, rayo en la ventana de arriba, reja baja negra. Correr unos 5 m al SE | [F136](https://api.panoramax.xyz/?pic=b04a3f97-2a54-427a-af98-f6a68ce75350) | 17/12/2025 | alta (aspecto), media (metros) |
| Villa Vet, s 133–143 (sS 130–140) (604, 1288) | `villa_vet`, sS 126,5–138 | Coincide el aspecto. Ladrillo, una planta, cartel blanco largo "Veterinaria / Villa Vet", vidriera con reja blanca | [F162](https://api.panoramax.xyz/?pic=7866fae9-047e-4d80-8ce4-72ef98e9544b) | 17/12/2025 | alta |
| Vidrios Cañete, s 156–168 (sS 154–166) (623, 1304) | `vidrios_dvh`, sS 152,5–164 | Blanco y gris, vidrio espejado verde azulado, chapa blanca arriba. El cartel dice "Vidrios Cañete" | [F188](https://api.panoramax.xyz/?pic=6a8a6391-2684-45b2-90ce-f2b6c6524780) | 17/12/2025 | alta |
| Casa crema, s 168–176 (631, 1311) | `blanco_1363`, local blanco con toldo rojo | Una planta, murete claro con reja y árbol grande en la vereda | [F188](https://api.panoramax.xyz/?pic=6a8a6391-2684-45b2-90ce-f2b6c6524780) | 17/12/2025 | alta |
| Las Piedritas, s 183–197 (sS 181–195) (646, 1321) | `las_piedritas` y Karú, sS 172,5–195,5 | Galería de chapa con postes de madera, cartel negro alto "PARRILLA Las Piedritas", mesas de madera, parrilla negra en la vereda. Karú: no lo vi, dejarlo | [F214](https://api.panoramax.xyz/?pic=8b4854aa-b983-4131-aad3-e05b74b7c0ac) | 17/12/2025 | alta |
| Casa blanca y rosa, s 213–222 (sS 211–220) (664, 1341) | `rustico_1395` y `blanca_1399`, sS 212–231,5 | Baja, blanca, techo a un agua, murete rosa. Del lado NO, entrada de pasto y taller oscuro | [F239](https://api.panoramax.xyz/?pic=da9c910f-ce1c-4e3b-8dc6-e41e9f894051) | 17/12/2025 | alta |
| Cerrajería, s 238–246 (sS 236–244) (687, 1353) | `cerrajeria_1401`, sS 232–241,5, naranja y amarilla | Marcos naranja y cartel alto amarillo verdoso con un auto. Coincide el aspecto; correr unos 4 m al SE | [F239](https://api.panoramax.xyz/?pic=da9c910f-ce1c-4e3b-8dc6-e41e9f894051), [F263](https://api.panoramax.xyz/?pic=74de8666-3126-46be-b940-b19a6004eaa4) | 17/12/2025 | alta |
| Okey, s 252–262 (sS 250–260) (697, 1364) | `okey`, sin escalera exterior | Dos plantas, gris arriba y blanco abajo, cartel negro, escalera metálica negra exterior del lado NO. Antes, jardín con reja (s 246–252) | [F263](https://api.panoramax.xyz/?pic=74de8666-3126-46be-b940-b19a6004eaa4), [F287](https://api.panoramax.xyz/?pic=9d25c647-2489-4d26-9157-20bec9b78962) | 17/12/2025 | alta |
| Akrova, s 264–285 (sS 262–283) (707, 1379) | `galpon_gris` sin nombre, sS 265,5–286, dm ≈ 17 | "AKROVA / Academia de Gimnasia" (la segunda línea, a medias). Chapa gris oscura, alto, letras blancas, tres persianas, vidriera al centro, playa de hormigón. dm ≈ 21 | [F287](https://api.panoramax.xyz/?pic=9d25c647-2489-4d26-9157-20bec9b78962), [F310](https://api.panoramax.xyz/?pic=7a38f0af-d898-496e-9b59-3f515b9d4816) | 17/12/2025 | alta (nombre), media (bajada) |
| Seguros Generales Villa Allende, s 288–300 (sS 286–298) (725, 1388) | `centro_financiero`, sS 286,5–299,5, dos plantas | El cartel dice "Seguros Generales Villa Allende". Dos plantas claras, reja oscura. Dos árboles grandes en la vereda | [F310](https://api.panoramax.xyz/?pic=7a38f0af-d898-496e-9b59-3f515b9d4816) | 17/12/2025 | alta |
| Menzi Almada, s 312–325 (sS 310–323) (744, 1403) | `menzi_race`, sS 310,5–326,5 | Una planta. Cartel blanco con franja roja "Equipamientos" y camionetas, dos carteles rojos "Race Sport", paredón negro al SE | [F310](https://api.panoramax.xyz/?pic=7a38f0af-d898-496e-9b59-3f515b9d4816), [F335](https://api.panoramax.xyz/?pic=8196ea30-f811-4e86-94e9-6f34068f3fc8) | 17/12/2025 | alta |
| Restaurante rojo, s 327–340 (sS 325–338) (757, 1410) | `resto_1499`, sS 327,5–341, con sombrillas y sin el árbol | Planta baja roja con toldos plásticos, planta alta crema. Árbol enorme pegado al cordón. Nombre: sin referencia | [F360](https://api.panoramax.xyz/?pic=8c545ac5-7f61-4ba7-94f8-632cb351b57e) | 17/12/2025 | alta |
| JGL a Seguros, s 341–362 (sS 339–359) (769, 1424) | Tres cajas de 11 m, sS 341,5–374,5 (33 m) | El conjunto mide unos 21 m, no 33. De NO a SE: JGL y Baterías (negro), kinesiología (cartel blanco, "Lic. Pablo Bola…"), Organización (azul oscuro) y Seguros (gris). Dos pindós y playa de adoquín | [F360](https://api.panoramax.xyz/?pic=8c545ac5-7f61-4ba7-94f8-632cb351b57e), [F388](https://api.panoramax.xyz/?pic=e15a2d48-a8bc-4398-ac7b-3d15fcd75d3b) | 17/12/2025 | alta (orden), media (metros) |
| Sepelios, s 364–375 (sS 361–372) (786, 1430) | sS 375,5–402; el cartel en ≈ 381, sin cartel celeste alto | Queda unos 10 m antes. Muros de ladrillo, reja y jardín. Cartel celeste "Salas Velatorias / Sepelios" sobre el muro | [F388](https://api.panoramax.xyz/?pic=e15a2d48-a8bc-4398-ac7b-3d15fcd75d3b) | 17/12/2025 | alta (aspecto), media (metros) |
| Esquina Pje. Austral, s 378–420 (812, 1462) | Jardín de la casa velatoria hasta sS 402; después, nada | Reja negra curva con arbustos; atrás, casa roja descascarada de dos plantas. Pasaje de tierra en diagonal | [F418](https://api.panoramax.xyz/?pic=dda0b52f-3f52-4aa6-b6f0-a87969f1ef02) | 17/12/2025 | media |
| MF/Durlock, s 428–440 (sS 422–434) (821, 1479) | `mf_durlock`, sS 424,5–445,5 (21 m), cuerpo amarillo | Unos 12 m. Chapa negra, "MF" rojo y "Construcción en Seco" blanco; el amarillo Durlock es sólo un paño abajo a la izquierda. Cartel viejo oxidado sobre el techo. Al lado NO, otro local gris con marco amarillo y persiana | [F444](https://api.panoramax.xyz/?pic=063b50f1-3322-4d12-abed-85baa349b3b0) | 17/12/2025 | alta (aspecto), media (metros) |
| Obra, s 443–458 (sS 437–452) (830, 1492) | `obra_1650`, sS 447–466,5 | Obra de hormigón y ladrillo hueco, con muro blanco de bloques y dos árboles podados sin hojas adelante | [F471](https://api.panoramax.xyz/?pic=21cf599f-a101-44f9-b0e5-6cd03a02e8ab) | 17/12/2025 | alta |
| Maderera, s 530–560 (sS 524–554) (881, 1572) | `maderera`, sS 527–543, sin cerco verde | Cerco con media sombra verde, pilas de madera y techo largo de tejas | [F527](https://api.panoramax.xyz/?pic=43114377-822b-4c27-bc9f-c7d384541f62), [F555](https://api.panoramax.xyz/?pic=2a999de9-cb25-4dd3-a5fb-5bad12bd17b9) | 17/12/2025 | alta |
| Predio Deportivo, s 563–571 (sS 557–565) (893, 1590) | Arco centrado en sS ≈ 556,5 (s ≈ 562) | Centro del arco en s ≈ 567. Ladrillo, base azul con triángulos amarillos, letras blancas. A la izquierda, murete azul y cartel celeste "Centro de Desarrollo Deportivo" | [F583](https://api.panoramax.xyz/?pic=7505cd71-5a56-4ed1-beb9-7226a04980bd) | 17/12/2025 | alta |
| Predio, s 575–707 (sS 569–701) (930, 1652) | Postes de hormigón y árboles cada 13 m; sin lonas | Alambrado con lonas (Gimnasio, Folklore), quincho de ladrillo y azul cerca de la calle en s ≈ 617, arboleda mucho más tupida | [F611](https://api.panoramax.xyz/?pic=19eb1dcc-27c8-4fb0-b9b4-1c1d23de6930), [F637](https://api.panoramax.xyz/?pic=af537bad-605f-4dde-9c81-a06037b4f96d), [F687](https://api.panoramax.xyz/?pic=909616b5-adae-42c0-aac7-3fad1f251360) | 17/12/2025 | alta |
| Muro, s 755–790 (sS 749–784) (1003, 1763) | Muro negro con pilastras verde menta, sS 738–780, y pórtico esmeralda en 780–786 | Coincide el muro, con zócalo de piedra. El verde es más esmeralda que menta. El pórtico no lo vi: dejarlo | [F752](https://api.panoramax.xyz/?pic=f9918a11-e574-433f-b67f-f06c67391219), [F768](https://api.panoramax.xyz/?pic=cec335ad-18d4-4dfe-8fb8-cbbd19d0294b), [F777](https://api.panoramax.xyz/?pic=0df98033-9ef7-4bc3-8ec7-a1de07bc8d19) | 17/12/2025 | alta (muro) |
| Canchita, s 820–847 (1019, 1828) | Césped verde, sS 814–856 | Superficie negra, dm 18–50; otra igual atrás | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 29/01/2026 | alta |
| Raúl del Llano, s 928–945 (1082, 1906) | Calle; rotondita no verificada | Calle de asfalto con rotondita de borde amarillo a dm ≈ 48 | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 29/01/2026 | alta |
| s 850–1035, SO | Comedor, Coca-Cola, Algarrobo, tira blanca, La Granja | Locales (852–893, dm 18–20), tira de techo gris y blanco (948–990, dm 23), galpón blanco curvo (990–1009, dm 27), blanco grande (1012–1034, dm 18). Playas anchas de tierra adelante. Fachadas: sin referencia mía | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 29/01/2026 | alta (planta), baja (fachadas) |

### 1E. No tocar sin confirmar

En estos casos mis fotos (17/12/2025) no coinciden con el juego, que salió de capturas en su mayoría más nuevas.

| Lugar | Hoy en el juego | En la realidad | Link | Fecha | Confianza |
|---|---|---|---|---|---|
| Acindar, s ≈ 242–257 (716, 1326) | Cenefa verde azulada | Gris oscuro con cartel rojo | [F263](https://api.panoramax.xyz/?pic=74de8666-3126-46be-b940-b19a6004eaa4) | 17/12/2025 | baja |
| El Arriero, s 744–753 (1009, 1731) | Amarillo pleno | Blanco y crema, muchas pizarras, cartel amarillo arriba | [F752](https://api.panoramax.xyz/?pic=f9918a11-e574-433f-b67f-f06c67391219), [F768](https://api.panoramax.xyz/?pic=cec335ad-18d4-4dfe-8fb8-cbbd19d0294b) | 17/12/2025 | baja |
| Radiadores Pino, s 762–770 (1018, 1746) | Gris | Verde oscuro, portón rojo, cartel blanco de letras bordó | [F768](https://api.panoramax.xyz/?pic=cec335ad-18d4-4dfe-8fb8-cbbd19d0294b), [F777](https://api.panoramax.xyz/?pic=0df98033-9ef7-4bc3-8ec7-a1de07bc8d19) | 17/12/2025 | baja |

## Paquete 2: sendas y semáforos

| Lugar | Hoy en el juego | En la realidad | Link | Fecha | Confianza |
|---|---|---|---|---|---|
| Argentina / Lisandro, isleta s 509–517 (877, 1538) | Dos columnas negras, s 509 y 526, siempre en verde | **El semáforo existe.** Una columna gris con dos brazos en s ≈ 514: un cabezal sobre la mano SO y dos sobre la NE, más otros a media altura. Columna baja con cabezales dobles en s ≈ 510 y farola en s ≈ 512. Isleta ovalada de unos 7 m, cordón amarillo | [F498](https://api.panoramax.xyz/?pic=53d97f73-4cb6-42ef-ad82-17d1aca7a96a), [F527](https://api.panoramax.xyz/?pic=43114377-822b-4c27-bc9f-c7d384541f62), [OSM 925975471](https://www.openstreetmap.org/node/925975471), [OSM 3092553831](https://www.openstreetmap.org/node/3092553831) | 17/12/2025 | alta |
| Misma esquina, vereda SO (867, 1542) | No está | Poste con semáforo en la esquina de KAPA; lo vi en verde junto con el del brazo | [F471](https://api.panoramax.xyz/?pic=21cf599f-a101-44f9-b0e5-6cd03a02e8ab), [F498](https://api.panoramax.xyz/?pic=53d97f73-4cb6-42ef-ad82-17d1aca7a96a) | 17/12/2025 | alta |
| Misma esquina, vereda NE (897, 1549) | No está | Poste con semáforo junto a la garita, para los que vienen del SE | [F527](https://api.panoramax.xyz/?pic=43114377-822b-4c27-bc9f-c7d384541f62), [F555](https://api.panoramax.xyz/?pic=2a999de9-cb25-4dd3-a5fb-5bad12bd17b9) | 17/12/2025 | alta |
| Alem, punta del cantero (1028, 1781) | Dos columnas negras, s 788 y 818, siempre en verde | **El semáforo existe.** Una columna gris con dos brazos en s ≈ 800, un cabezal por mano y otros a media altura. Lo vi pasar de rojo y amarillo a verde. No figura en OSM | [F777](https://api.panoramax.xyz/?pic=0df98033-9ef7-4bc3-8ec7-a1de07bc8d19), [F784](https://api.panoramax.xyz/?pic=c0f44734-0a4c-4146-bc76-b525f1b80029), [F792](https://api.panoramax.xyz/?pic=08b25aa9-7b4d-42f6-83ad-f6a3164a05ad), [F799](https://api.panoramax.xyz/?pic=9ed0e9b6-250d-4671-a7ad-3838ce191902) | 17/12/2025 | alta |
| Alem, vereda NE (1037, 1775) | No está | Cabezal en poste de vereda | [F799](https://api.panoramax.xyz/?pic=9ed0e9b6-250d-4671-a7ad-3838ce191902) | 17/12/2025 | media |
| Cabezales | Negros | Gris claro, tres luces | [F527](https://api.panoramax.xyz/?pic=43114377-822b-4c27-bc9f-c7d384541f62), [F799](https://api.panoramax.xyz/?pic=9ed0e9b6-250d-4671-a7ad-3838ce191902) | 17/12/2025 | alta |
| Sendas de Argentina / Lisandro, s 510 y 525 (879, 1540) | Cebra en las dos manos | No se ve ninguna pintada; tampoco en OSM. Sacarlas | [F498](https://api.panoramax.xyz/?pic=53d97f73-4cb6-42ef-ad82-17d1aca7a96a), [F527](https://api.panoramax.xyz/?pic=43114377-822b-4c27-bc9f-c7d384541f62), [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 01/2026 | media |
| Sendas de Alem, s 789 y 816 (1029, 1782) | Cebra en las dos manos | No se ve ninguna; tampoco en OSM. Sacarlas | [F784](https://api.panoramax.xyz/?pic=c0f44734-0a4c-4146-bc76-b525f1b80029), [F792](https://api.panoramax.xyz/?pic=08b25aa9-7b4d-42f6-83ad-f6a3164a05ad), [F799](https://api.panoramax.xyz/?pic=9ed0e9b6-250d-4671-a7ad-3838ce191902), [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 01/2026 | media |
| Senda de Del Niágara, s 1036 (1153, 1981) | Cebra en las dos manos | No se ve en SAT ni figura en OSM. Sin foto de calle. Sacarla | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 29/01/2026 | media |
| Accesos de la estación AXION, (530, 1185) y (551, 1209) | Sin verificar | Cebras que cruzan la entrada de autos sobre la vereda, no la avenida | [F6](https://api.panoramax.xyz/?pic=a7bd276c-8587-40f7-9e5e-a560fadae085), [OSM 11848066855](https://www.openstreetmap.org/node/11848066855), [OSM 11848066854](https://www.openstreetmap.org/node/11848066854) | 13/12/2025 | alta |
| Pórtico de Del Niágara (1157, 1993) | Cartel verde en s 1032 | Columna con brazo de unos 8 m en s 1047–1051, en la zona de la isleta y sobre la mano SO. No se distingue si es cartel o semáforo: dejar el cartel y, si se quiere, correrlo | [SAT](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) | 29/01/2026 | media (lugar), baja (tipo) |
| Garita NE de Argentina (898, 1548) | En s ≈ 528 | En s ≈ 534. Metálica gris, con vidrio y afiche | [F555](https://api.panoramax.xyz/?pic=2a999de9-cb25-4dd3-a5fb-5bad12bd17b9), OSM (896, 1550) | 2026 | alta |
| Garita SO de Lisandro, (883, 1570) | Está, sS ≈ 532 | Coincide con la parada con refugio de OSM | OSM | 06–08/2026 | media |
| Garita SO de Alem, (1010, 1771) | Está, sS ≈ 771 | Coincide. Refugio de chapa oscura contra el muro negro | [F777](https://api.panoramax.xyz/?pic=0df98033-9ef7-4bc3-8ec7-a1de07bc8d19), OSM | 2026 | alta |
| Garita NE de Alem, (1030, 1768) | No está | Techo amarillo y oscuro, delante de la cartelera celeste | [F792](https://api.panoramax.xyz/?pic=08b25aa9-7b4d-42f6-83ad-f6a3164a05ad), OSM | 2026 | alta |
| Parada "Monolito", junto a Barceló, (1197, 2031) | No está | Parada con refugio según OSM. Forma: sin referencia | OSM | 06–08/2026 | media |

### Para pasar los semáforos al sistema real

- Dos cruces: Argentina/Lisandro (877, 1538) y Alem (1028, 1781). **La existencia está confirmada con confianza alta.**
- Sin referencia: duración de cada luz, giros con flecha y cabezales de las calles laterales. Usar los tiempos que ya usa el juego.
- Línea de frenado: sin referencia; no alcancé a verla pintada. Ubicarla antes de la bocacalle.

### Centro (visto en fotos del 6 y 13/12/2025)

| Lugar | Hoy en el juego | En la realidad | Link | Fecha | Confianza |
|---|---|---|---|---|---|
| Esquina (−513, 608) | Semáforo real y 2 sendas sobre la avenida | Coincide: semáforo con brazo y cebra pintada. También hay cebra cruzando la calle lateral, del lado norte | [C15](https://api.panoramax.xyz/?pic=e5625277-f103-44d9-878f-a7d9dcfb0dbf) | 13/12/2025 | alta |
| Esquina (−420, 643) | 2 sendas sobre la avenida, sin semáforo | Cebras en las bocas laterales norte y sur. No vi semáforo | [C105](https://api.panoramax.xyz/?pic=5d5823c4-68f4-43a7-96cb-1ad997fc1320) | 06/12/2025 | alta (bocas), media (sin semáforo) |
| Esquina (−328, 676) | 2 sendas sobre la avenida | Cebra en la boca lateral norte | [C185](https://api.panoramax.xyz/?pic=f053eba1-87ca-4a01-ae68-d367ededd908) | 06/12/2025 | alta |
| Esquina (−232, 712) | 2 sendas sobre la avenida | Cebras en las bocas laterales norte y sur | [C285](https://api.panoramax.xyz/?pic=d2fc9f9f-d9e8-4488-91dd-5f2729e85024) | 06/12/2025 | alta |
| Esquina (−138, 746) | 2 sendas sobre la avenida | Sin foto mirada | sin referencia | – | baja |
| Esquina (−44, 780) | Semáforo real y 2 sendas | Coincide: semáforos con brazo en verde | [C505](https://api.panoramax.xyz/?pic=82d8faa6-6c4a-4a0f-b5d8-306d6d655c82) | 13/12/2025 | alta |
| Esquina (49, 814) | Semáforo real y 2 sendas | Coincide: semáforos, y cebra en la boca lateral norte | [C600](https://api.panoramax.xyz/?pic=c3caea16-f3ee-42ad-874f-948547dc2c13) | 13/12/2025 | alta |
| Esquina (135, 846) | 1 senda sobre la avenida | No distinguí senda ni semáforo; la foto no muestra bien el asfalto | [C690](https://api.panoramax.xyz/?pic=6368e0c3-bcc5-4fee-8cb7-0d722ad794e8) | 13/12/2025 | baja: no tocar |

- Los tres semáforos del juego en el centro están bien ubicados. No encontré otro en las esquinas que miré.
- `obras_centro.py` (línea 223) sólo define sendas que cruzan la avenida. Las de las bocas laterales existen en la realidad; antes de agregarlas, confirmar que no salgan de otro archivo.
- Leído en OSM y no visto: semáforos del shopping (1464, 1257) y (1461, 1248); cruces con semáforo en (282, 551), (265, 541), (258, 544) y (211, 866); cebras en (−374, 660), (81, 247), (1475, 1249) y (1475, 1258). Confianza media.
- Que OSM no tenga un cruce no prueba que no exista: en Alem le falta el semáforo.

## Paquete 4: Complejo Barceló

**Manda el plano del usuario.** Encontré una sola referencia pública del interior y coincide con él. Es un video distinto del "video A": [sesión en vivo de DJ Nico cappe](https://www.youtube.com/watch?v=xf_cZAGQPio), subido el 29/01/2025 y, según su descripción, grabado el 13/12/2024. Vi las miniaturas y unos seis cuadros, no el video entero. La cámara está detrás del DJ, mirando hacia la pared derecha.

### Exterior

Sin foto de calle: las 360° públicas terminan antes. En la imagen satelital el techo claro ocupa s 1062–1082 y dm 17–40; el juego lo tiene en s 1068–1084 y dm 16–38. La diferencia entra en el error de la imagen. **Mantener el exterior aprobado.**

Ejes verificados en el código: en `_barcelo()`, x crece hacia la derecha mirando desde la calle, como dice el plano.

### Interior

| Elemento | Plano del usuario | Lo que vi en el video | Fecha | Confianza |
|---|---|---|---|---|
| Cabina de DJ | Pared izquierda, al medio, escenario elevado | Coincide. Mesa larga (3–4 m, estimado), tapa de madera rojiza gastada y frente negro; notebooks en atriles; un parlante en trípode a cada lado; pared gris rústica al lado | 12/2024 | alta (lugar), media (detalle) |
| Letras "barceló" | Corpóreas grandes, pared derecha | Coincide. Altas, hacia el lado del fondo, bañadas de azul | 12/2024 | alta |
| VIP | Entrepiso sobre la barra 2, al frente | Coincide. Neón azul "VIP" en mayúsculas de contorno, alto, del lado de la calle | 12/2024 | alta |
| Barra 1 | Fondo, luz blanca y cenefa con letras | Coincide. Luces blanco-azuladas y cartel encima, ilegible | 12/2024 | media |
| Salida | Cartel verde al fondo | Coincide | 12/2024 | media |
| Techo | Negro, vigas a la vista | Coincide. Cabriadas metálicas claras; reticulado plateado triangulado, con un tramo curvo, sobre la pista; 3–5 focos cálidos y cabezales; PAR azules, verdes y rojos; humo | 12/2024 | alta |
| Estructura en forma de cubo | Sí | No la distinguí | – | manda el plano |
| Luz general | – | Azul dominante, con magenta, verde y rojo. Paredes y piso oscuros | 12/2024 | media |
| Cartelitos en la pared derecha | – | Cuatro luminosos en fila, amarillos y blancos, ilegibles. Podrían ser heladeras | 12/2024 | baja: no hacer |
| Barra 2, baños, columnas, listones, pasillo y escalera al VIP | Según plano | No se ven | – | sin referencia: usar el plano |
| Medidas de cada sector | Estimadas | No se pueden medir | – | estimado |

YouTube rechazó los pedidos siguientes (error 403) y no insistí.

## Paquete 3: alturas

**Cómo medí.** Con el ángulo del techo en fotos 360° y la distancia al frente: altura = 1,5 + distancia × tangente. Error típico ±15 %, o sea cerca de 1 m. Todo lo que dice "medida" es eso, no un dato oficial. Regla usada: si la diferencia entra en el error, se mantiene.

"Hoy" es lo que devolvía el código al empezar la noche; el implementador puede haberlo cambiado después.

### 3A. Goycoechea Sur

| Id | Hoy | Propuesta | Pisos | Tipo | Nota |
|---|---|---|---|---|---|
| `gs-kapa` | 5,6 | 8,0 | 1 alto | medida | Es una cuña: cerca de 10 en la punta NO y 7,2 en la SE. Alero a 6,3–6,9; vidrio inferior hasta 2,9 |
| `gs-galpon_gris` (Akrova) | 7,2 | 9,5 | 1 alto | medida | Persianas hasta unos 6 |
| `gs-disco_nave` | 7,6 | 5,2 | 1 | medida | Tótem hasta unos 12,5, con disco de unos 4,2 de diámetro (estimado) |
| `gs-la_rotonda` | 6,1 | 4,0 | 1 | medida | Hoy tiene dos plantas |
| `gs-cerrajeria_1401` | 4,3 | 2,9 | 1 | medida | El cartel sube hasta 5,2 |
| `gs-las_piedritas` | 3,7 | 2,8 | 1 | medida | Galería; el cartel sube hasta 4,6 |
| `gs-embragues` | 3,4 | 2,4 | 1 | medida | Paredón pintado, sin techo a dos aguas al frente |
| `gs-acindar` | 5,4 | 4,3 | 1 | medida | Toda la tira tiene una altura pareja |
| `gs-ferrocons` | 5,6 | 4,3 | 1 | medida | Ídem |
| `gs-amanogar` | 4,9 | 4,3 | 1 | medida | Ídem; dentro del error |
| `gs-buenosdias` | 5,1 | 4,3 | 1 | medida | Ídem |
| `gs-papa_echo` | 5,0 | 4,3 | 1 | medida | Ídem |
| `gs-tira_rojo` | 4,8 | 4,3 | 1 | medida | Ídem; dentro del error |
| `gs-altovillage` | 6,2 | 5,5 | 2 | medida | Dentro del error. Tótem hasta unos 8,1 |
| `gs-landi` | 6,0 | 5,2 | – | medida | Dentro del error |
| `gs-todo_suspension` | 6,7 | 5,8 | 2 | medida | La medición dio 5,0–5,9 |
| `gs-vidrios_dvh` | 4,9 | 5,7 | 1 alto | medida | |
| `gs-electro_mundo` | 6,4 | 6,8 | 2 | medida | Dentro del error |
| `gs-obra_1650` | 3,2 | losa 4,2, total 6,4 | en obra | medida | |
| `gs-seguros` | 5,8 | 5,1 | 2 | medida | Dentro del error |
| `gs-bolanos` | 5,8 | 5,2 | 2 | medida | Dentro del error |
| `gs-autoexpress_1377` | 3,3 | 2,8 | 1 | medida | Cumbrera a 4,5 |
| `gs-afiches_1601` | 3,3 | 2,8 | 1 | medida | |
| `gs-cloro_super` | 3,6 | 3,0 | 1 | medida | |
| `gs-chalet_1821` | 3,3 | 2,7 | 1 | medida | Cumbrera a 3,9 |
| `gs-el_arriero` | 3,8 | 3,2 | 1 | medida | Ver 1E antes de tocar |
| `gs-radiadores_pino` | 3,5 | 2,8 | 1 | medida | Cartel a 3,1. Ver 1E antes de tocar |
| `gs-azul_1289` | 3,5 | 3,0 | 1 | medida | |
| Muros de Sepelios | 2,7 | 2,1 | – | medida | Cartel encima, hasta 2,9 |
| `gs-marin`, `gs-marin_casa` | 3,8 y 6,1 | mantener | 1 y 2 | medida | 3,9 y 5,9 |
| `gs-okey`, `gs-centro_financiero`, `gs-resto_1499` | 6,4, 6,3 y 6,1 | mantener | 2 | medida | Entre 5,8 y 6,4 |
| `gs-monk`, `gs-villa_vet`, `gs-blanca_1399`, `gs-menzi_race`, `gs-jgl`, `gs-mf_durlock`, `gs-lubricentro_1681` | – | mantener | – | medida | Dentro del error |
| `gs-monoblock1`, `gs-monoblock2` | 12,4 | mantener | 4 | estimada | Por pisos. La torre cilíndrica pasa el techo |
| Barceló, salón | 6,6 | mantener | 1 alto | estimada | Sin foto; exterior aprobado |
| Los demás `gs-` | – | mantener | – | estimada | Sin referencia de altura |

### 3B. Centro

Las fotos del 13/12 tienen el GPS corrido unos 2,5 m al costado; ya está descontado. Por eso acá sólo propongo cambios grandes.

| Id | Hoy | Propuesta | Pisos | Tipo | Nota |
|---|---|---|---|---|---|
| `cen-dieguito1` | 6,6 | 9,5 | 3 niveles | medida | Vidriera, piso con ventanas corridas y arriba el cartel con terraza |
| `cen-regina` | 4,2 | 6,4 | 1 | medida | Frontis de ladrillo con hombros a 6,4 y arco hasta 7,2 |
| `cen-indu_casa` | 4,6 | 6,5 | 2 | estimada | Planta alta con balcón y pérgola sobre el local rojo |
| `cen-riling (ERROR: la foto es el Bar Oviedo, enfrente; ver decisión 93)` | 4,2 | 5,8 | 2 | estimada | Esquina blanca y amarilla con ventanas corridas arriba. La medición dio 4,9; subo por pisos. Confirmar que sea ese lote |
| `cen-import` | 3,9 | 4,4 al frente | 2 | medida | Balaustrada sobre el cartel y planta alta retirada hasta unos 6,5 |
| `cen-piedra_baja` | 2,9 | frente 2,9, cuerpo de atrás 5,5 | 1 y 2 | estimada | Casa de piedra; el volumen de atrás asoma arriba |
| `cen-ladoce` | 3,8 | 5,2 | 1 | medida | Esquina con cenefa blanca volada muy alta |
| `cen-laura` | 4,0 | 4,8 | 1 | medida | Detrás hay otro cuerpo blanco, más alto y retirado |
| `cen-vialibre` | 5,4 | 6,0 | 1 alto | medida | Dentro del error. El cartel lateral termina en punta, más arriba |
| `cen-milano0`, `cen-milano1` | 4,2 | 4,8 | 1 | medida | Dentro del error |
| `cen-dieguito_b` | 3,4 | 5,0 | 2 | medida | Planta alta clara sobre el cartel celeste |
| `cen-optica`, `cen-piojo` | 3,6 y 3,4 | 4,2 | 1 | medida | Carteles altos corridos, hasta unos 4,7 en El Piojo |
| `cen-dosniveles` | 3,0 | 4,2 | 1 | medida | Sigue la línea de los vecinos |
| `cen-toldo_azul` | 3,5 | 4,2 | 1 | medida | Frente celeste de "AG" |
| `cen-escuela` | 5,5 | mantener | 2 bajos | medida | Medida: 5,0 |
| `cen-sarmiento2`, `cen-almacen`, `cen-mark`, `cen-grido`, `cen-pagofacil`, `cen-holacasa`, `cen-credicoop`, `cen-vigfarma`, `cen-moderno`, `cen-ergueta`, `cen-libreria`, `cen-rojo6`, `cen-vidriado`, `cen-bazar` | – | mantener | – | medida | Dentro del error |
| `cen-arcos` | 6,0 | mantener | 2 | medida | Medida: 5,7. La foto la muestra más retirada, a unos 19 m de la cámara; en el juego está a 12 |
| Los demás `cen-` | – | mantener | – | estimada | Tapados por árboles, sin medir o sin foto cercana |

### 3C. Desnivel real (sólo informe, no implementar)

Leído en dos modelos de elevación mundiales, Copernicus (90 m) y SRTM (30 m). Error de 3 a 5 m. Metros sobre el mar.

| Tramo | Alturas | Desnivel aproximado |
|---|---|---|
| Goycoechea centro, (−513, 608) a (98, 833) | 508 → 503 | Baja 5 m en 650 m |
| Goycoechea, (98, 833) a la rotonda (520, 1202) | 503 → 509 | Sube 6 m |
| Goycoechea Sur, rotonda a Barceló (1235, 2122) | 509 → 494 | Baja 14–15 m en 1,2 km (1,2 %) |
| Av. Argentina, (550, 136) a (879, 1550) | 529–533 → 505–508 | Baja 21–28 m en 1,4 km: la más empinada |
| Río de Janeiro, (122, 251) a (306, 637) | 509 → 503–506 | Baja 3–6 m |
| Río de Janeiro, tramo este (565, 1080) a (1475, 1258) | 509–514 → 507–508 | Sube hasta 515 y vuelve a bajar |
| Bodereau, (553, 1093) a (488, 2499) | 507–510 → 502 | Baja 5–8 m en 1,4 km |
| Padre Luchesse, (1001, 1205) a (2633, 1338) | 512–515 → 494–496 | Baja 18 m en 1,6 km |
| Mendoza, (551, 198) a (1610, 1811) | 533–536 → 497 | Baja 36–39 m en 1,9 km |
| Balbín, (−513, 608) a (−716, 1187) | 508 → 498 | Baja 10 m en 610 m |
| Hipólito Yrigoyen, (83, 273) a (115, 485) | 508–510 → 503–505 | Baja 5 m |
| Presidente Perón, (602, 1997) a (1242, 2114) | 502 → 495 | Baja 7 m en 650 m |

**Para sumar relieve:**

1. `Terrain.height_at()` (`game/core/terrain.gd`) devuelve siempre 0. Tendría que leer una grilla de alturas suavizada.
2. El piso físico de `game/main.gd` (línea 496) es un plano infinito. El propio código indica reemplazarlo por `HeightMapShape3D` por celda.
3. Ya consultan `height_at`: arranque del jugador y del auto, tránsito, semáforos, peatones, misiones, props, fachadas, piezas y calles. No comprobé que todas sus mallas sigan la pendiente.
4. Riesgos: cada edificio necesita una base nivelada, y las calles, más vértices. Los modelos de elevación son demasiado gruesos para cordones y esquinas.
5. Falta también el lado del mapa: `build.py` escribe el suelo de cada celda sólo en planta (x, z). Tendría que guardar además la grilla de alturas y partir las calles largas en tramos cortos, para que sigan la pendiente.

## Paquete 5: los 20 peores carteles

Las 20 filas son de Goycoechea Sur, donde están las diferencias más grandes. Vistos en fotos del 17/12/2025. Las proporciones (ancho:alto) son a ojo. Los colores cambian con la luz. **Ojo:** los carteles del juego salieron de capturas del usuario de enero de 2026, más nuevas que estas fotos y que no pude ver. "Confianza" mide lo que se ve en mi foto, no que el cartel siga igual. Agregar lo que falta y corregir tipografía, proporción o errores de letra es seguro. Si hay que cambiar el **nombre o el color de fondo** (`gs_larotonda`, `gs_piedritas`, `gs_gnc_box`, `gs_cerrajeria`, `gs_sepelios`, `gs_financiero`), dejarlo pendiente hasta que el usuario lo confirme, igual que en 1E.

| Id | Qué está mal hoy | Cómo es el real | Tipo | Proporción | Foto | Confianza |
|---|---|---|---|---|---|---|
| `gs_kapa` | Barra naranja, "APA" gris | K gigante blanca con barra amarilla a la izquierda, "APA" blanco, "INSTALACIONES SANITARIAS" chico, fondo gris oscuro | vinilo sobre vidrio | vertical | [F498](https://api.panoramax.xyz/?pic=53d97f73-4cb6-42ef-ad82-17d1aca7a96a), [F527](https://api.panoramax.xyz/?pic=43114377-822b-4c27-bc9f-c7d384541f62) | alta |
| No existe: "Marina I" | Falta | Letras blancas con serif, gruesas e inclinadas, de 1,3 m, sobre chapa negra de KAPA | corpóreo | 5:1 | [F498](https://api.panoramax.xyz/?pic=53d97f73-4cb6-42ef-ad82-17d1aca7a96a) | alta |
| No existe: marcas de KAPA | Falta | Banda con Roca, FV, Mozart, Awaduct, Piazza y otras, en gris sobre blanco y amarillo | vinilo | muy larga | [F498](https://api.panoramax.xyz/?pic=53d97f73-4cb6-42ef-ad82-17d1aca7a96a), [F527](https://api.panoramax.xyz/?pic=43114377-822b-4c27-bc9f-c7d384541f62) | media |
| No existe: "AKROVA" | Falta | "AKROVA" y debajo "ACADEMIA DE GIMNASIA" (la segunda línea se lee a medias), blanco, palo seco fino, sobre chapa gris | corpóreo | – | [F287](https://api.panoramax.xyz/?pic=9d25c647-2489-4d26-9157-20bec9b78962) | alta |
| `gs_race` | Todo junto, con franja naranja (3,3:1) | Dos piezas. Arriba "MENZI ALMADA" gris, fina, con serif, un logo "MA" redondo en el medio y franja roja "EQUIPAMIENTOS" en blanco espaciado. Abajo, dos carteles rojos "RACE SPORT" en blanco | lona y chapa | – | [F335](https://api.panoramax.xyz/?pic=8196ea30-f811-4e86-94e9-6f34068f3fc8) | alta |
| `gs_sepelios` | Mitad celeste, mitad blanco, letra azul | Todo celeste o azul medio, letras blancas: "SALAS VELATORIAS" y "SEPELIOS" | chapa sobre el muro | 3,1:1 | [F388](https://api.panoramax.xyz/?pic=e15a2d48-a8bc-4398-ac7b-3d15fcd75d3b) | alta |
| `gs_mf` | Dice "CONSTRUCCIONES" | "MF" rojo grande con serif y "CONSTRUCCION EN SECO" blanco angosto, sobre chapa negra | corpóreo | – | [F444](https://api.panoramax.xyz/?pic=063b50f1-3322-4d12-abed-85baa349b3b0) | alta |
| `gs_durlock` | Sin el logo ni el renglón de abajo | Amarillo, hexágono negro arriba, "DURLOCK" ancho y "MATERIALES Y MANO DE OBRA" | pintado | 1:1 | [F444](https://api.panoramax.xyz/?pic=063b50f1-3322-4d12-abed-85baa349b3b0) | alta |
| `gs_larotonda` | Es rojo | Fondo gris azulado oscuro; "REPUESTOS" y "MOTOS" en blanco; "“LA ROTONDA”" en rojo con borde blanco; renglón "LAMPARAS DE MOTOS Y AUTOMOVILES" | chapa | – | [F66](https://api.panoramax.xyz/?pic=015ecabb-85cd-4f5b-aa45-17bb4b3ad2e6) | alta |
| `gs_piedritas` | Marrón, letra con serif | Negro; "PARRILLA" y "Las Piedritas" en blanco, manuscrita gruesa e irregular | chapa | 3,5:1 | [F214](https://api.panoramax.xyz/?pic=8b4854aa-b983-4131-aad3-e05b74b7c0ac) | alta |
| `gs_electromundo` | Colores y logo distintos | "ELECTRO" blanco y "MUNDO" amarillo verdoso, palo seco ancho, fondo negro, logo a la derecha | chapa | – | [F136](https://api.panoramax.xyz/?pic=b04a3f97-2a54-427a-af98-f6a68ce75350) | alta |
| `gs_vidrios` | Texto suelto; falta el nombre | Panel azul oscuro con foto de edificio: "LAMINADOS", "TEMPLADOS", "MAMPARAS", "ESPEJOS", "FABRICA DVH". Aparte, "VIDRIOS CAÑETE" gris con logo, sobre la chapa | lona | – | [F188](https://api.panoramax.xyz/?pic=6a8a6391-2684-45b2-90ce-f2b6c6524780) | alta |
| `gs_cerrajeria` | Naranja y bajo (3,2:1) | Alto, amarillo verdoso, con auto deportivo amarillo y negro, llaves y "Córdoba" en rojo manuscrito | lona | 2:1 | [F263](https://api.panoramax.xyz/?pic=74de8666-3126-46be-b940-b19a6004eaa4) | alta |
| `gs_monk` | Se lee "MON<" | Cuadrado negro, "MONK", "TALLER" y un punto amarillo | chapa | 1:1 | [F112](https://api.panoramax.xyz/?pic=e06cc788-5d56-44f6-8584-1e4c8fb23636) | alta |
| `gs_deportivo` | Azul liso | Celeste y azul con triángulos de colores a la izquierda, "CENTRO DE DESARROLLO DEPORTIVO" y recuadro "VILLA ALLENDE" | chapa | – | [F583](https://api.panoramax.xyz/?pic=7505cd71-5a56-4ed1-beb9-7226a04980bd) | alta |
| No existe: arco del Predio | Falta el texto | "PREDIO DEPORTIVO" y "Agencia Córdoba Deportes" en blanco, siguiendo la curva | corpóreo | – | [F583](https://api.panoramax.xyz/?pic=7505cd71-5a56-4ed1-beb9-7226a04980bd) | alta |
| `gs_todosusp` | Chico (4:1) y azul | Lona muy grande, blanca, azul y roja en diagonal, de unos 10 × 2,5 m | lona | 4:1 | [F583](https://api.panoramax.xyz/?pic=7505cd71-5a56-4ed1-beb9-7226a04980bd) | media |
| `gs_bolanos` | Sin la figura | Blanco, silueta humana en línea negra y "Lic. Pablo Bola…" (el resto no se lee), con "Kinesiología" y "Fisiatría" | chapa | – | [F360](https://api.panoramax.xyz/?pic=8c545ac5-7f61-4ba7-94f8-632cb351b57e) | media |
| `gs_gnc_box` | Azul | Caja cuadrada bordó o rosada con "GNC" | caja de luz | 1:1 | [F88](https://api.panoramax.xyz/?pic=106035cf-3bfc-4aad-b0d1-e86213bd09d9) | alta |
| `gs_financiero` | Verde, "CENTRO FINANCIERO" | "SEGUROS GENERALES VILLA ALLENDE", azul oscuro sobre blanco, logo a la izquierda | lona | 5:1 | [F310](https://api.panoramax.xyz/?pic=7a38f0af-d898-496e-9b59-3f515b9d4816) | **no tocar:** contradice la captura del usuario |

**Coinciden bien:** `gs_disco_totem`, `gs_embragues`, `gs_villavet`, `gs_okey`, `gs_marin`, `gs_cloro`, `gs_buenosdias`, `gs_andreani`, `gs_nelson`, `gs_seguros_v`.

**En el centro**, los que miré coinciden en general: Carnes Mark, Hola Casa, Western Union, El Piojo, Óptica, Simple, Librería del Centro, La Regina, Milano y Panadería. Diferencias, todas menores:

- `cen_doce`: el real es más grande, en negro sobre cenefa blanca, con la última "e" de "Doce" en rojo, y sigue con "CERDO".
- `cen_import`: los logos de los costados son hexágonos de colores, no círculos.
- `cen_dieguito2`: le falta el pato de historieta a la izquierda.
- `cen-toldo_azul`: falta el cartel "AG" (A roja, G azul y blanca) seguido de letras rojas manuscritas, sobre fondo oscuro. No leí bien el nombre.

## Fuentes

- **Panoramax** (CC-BY-SA), colección `6661b8aa-3f74-4ca6-9d91-2d1ecdbc93dc`. Fotos miradas, no guardadas en el repo.
- **Esri World Imagery** (Vantor), 0,5 m por píxel. Respecto de OSM parece corrida 1,5–2 m al SO.
- **OSM**, base del 31/12/2026 05:50 UTC: `data/raw/noche/osm_20261231_cruces.json` y `data/raw/noche/osm_20261231_goycoechea_sur.json`.
- **No sirvieron:** KartaView (sin fotos acá) y la búsqueda web (nada sobre obras, semáforos, KAPA, EMUN ni Akrova). Mapillary no lo probé: pide registro. IDECOR responde, pero no lo usé.
- **Panoramax, centro:** fotos 360° del 6 y 13/12/2025, enlazadas en cada fila.
- **Interior de Barceló:** video de YouTube enlazado en el paquete 4. Después YouTube respondió 403 y no insistí.
- **Elevación:** Copernicus (vía Open-Meteo) y SRTM (vía OpenTopoData).

## Fotos que harían falta

1. Vereda SO de Alem a Del Niágara (s 820–1040), de frente.
2. Vereda NE de Nuevo Look a EMUN (s 805–920).
3. Del Niágara desde la avenida: qué es el pórtico y si hay senda.
4. Acindar, El Arriero y Radiadores Pino, para resolver 1E.
5. Los cruces de Argentina y Alem, mirando el asfalto.
6. Barceló de frente, desde la vereda de enfrente. Adentro: barra 2, escalera al VIP y puertas de los baños.
7. Monoblock 1 de frente, para ver el retiro.
8. KAPA entero desde enfrente, para confirmar la altura.
