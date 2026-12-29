# Polideportivo: análisis del video y medición sobre foto aérea (2026-12-29)

Fuentes, sólo como referencia (nada se copia al juego ni al repositorio):
- Video público de YouTube sobre el Polideportivo (2 min 19 s). Se revisaron 150 cuadros, uno cada 0,5 s, del tramo 0:03,5–1:18,5. Desde 1:20 es una entrevista y no aporta al plano.
- Foto aérea Esri World Imagery (Vantor/WorldView-2, tomada el 29-01-2026, 0,5 m por píxel). Se miró en el navegador con la grilla s/t del juego y los contornos OSM encima. No se descargó ninguna imagen.
- Datos OSM ya guardados en `data/raw/` y fotos y videos anteriores del usuario.

Coordenadas del predio:
- **s** va a lo largo del predio: 0 es la punta norte (cartel, Shell) y 1 es la punta sur. El predio mide 404 m, así que 0,01 s ≈ 4 m.
- **t** va a lo ancho: −1 es el oeste (Av. Sáenz Peña) y +1 el este (Río de Janeiro). El ancho total es 67 m, así que 0,1 t ≈ 3,4 m.

## 1. Tomas del video

| Tiempo | Dónde está la cámara / hacia dónde mira | Qué se ve | Qué aporta |
|---|---|---|---|
| 0:03,5–0:05,5 | Calle, al norte de la punta, mirando al sur | Letras VILLA ALLENDE sobre pasto con tira blanca baja; dos palmeras a cada lado; cartel azul de sentido único; faroles | Punta norte (ya estaba) |
| 0:06–0:11,5 | Borde este del playón de cemento, mirando al oeste | Chicos jugando al fútbol con arcos chicos: uno pegado a la cámara (borde este) y otro enfrente (borde oeste). Aros blancos de cuello de cisne a izquierda y derecha (puntas norte y sur). Detrás: Sáenz Peña, casas blancas en la loma, cipreses, torres de luz | **Los arcos se enfrentan de este a oeste y los aros de norte a sur.** Esto confirma "arcos verticales" |
| 0:12–0:16 | Plaza de adoquín al sur de la estación, mirando al noreste | Isla de pasto con bancos de cemento, cesto amarillo y pampas. Al fondo la vieja estación: galería de columnas, techo blanco y "VILLA ALLENDE". La casita blanca a dos aguas queda a su izquierda (al norte) | Estación con galería al oeste; casita al norte, separada |
| 0:16,5–0:17,5 | Paseo recto con bicisenda (línea blanca discontinua), mirando al norte | A la izquierda, un edificio blanco de 2 plantas (Dirección de Deportes). En el centro, la casita blanca. Autos al fondo | Paseo de adoquín a lo largo; la Dirección queda al oeste |
| 0:18–0:21 | Pista, en la punta del playón | Playón con red de vóley en el medio, arcos a izquierda y derecha y un aro cerca | Red de vóley cruzada en el centro |
| 0:21,5–0:22,5 | Pista de tierra junto al playón (cordón blanco) | Pista que sigue curvando; al fondo un edificio beige con arco y una casa de 2 plantas | Edificio beige sin ubicar (ver dudas) |
| 0:22,5–0:30 | Caminando por la recta este de la pista, mirando al sur | Murito de ladrillo (~0,8 m) con baranda de caño gris sobre Río de Janeiro; fresnos entre el murito y la pista; autos y casas enfrente | Murito con baranda en el borde este (ya estaba) |
| 0:30,5–0:34 | Pista, mirando el playón a contraluz | Arcos, red de vóley y torres de luz | — |
| 0:34,5–0:39 | Pasto con árboles jóvenes junto a la vereda | Un local "DRINK'S" enfrente, autos estacionados, bolardos negros, un arco suelto cerca de la vereda, rampa de vereda | Lado sin confirmar (ver dudas) |
| 0:39,5–0:44 | Pasto con gente en sillas, mirando al sur/sureste | Mesas de picnic, un arce rojo, paseo con muro bajo; al fondo la calesita y la casilla turquesa | Picnic en el pasto al norte de la calesita |
| 0:44,5–0:48,5 | Paseo de adoquín ancho, mirando al este | Calesita con reja negra y borde rojo y blanco; casilla con dibujos turquesa a la izquierda y caja gris oscura a la derecha; atrás la calle con autos | Calesita al este, frente al paseo |
| 0:49–0:51,5 | Paseo curvo de dos tonos (bicisenda lisa y adoquín) con bolardos | Pasto, muro bajo largo, casitas amarillas de juego al fondo | Paseo diagonal hacia los juegos |
| 0:52–0:57 | Paseo recto de adoquín, mirando al sur | Carrito "Pinceladas" con caballetes y chicos pintando; bancos y cestos; enfrente un edificio blanco con franja roja | Paseo recto entre el pasto (este) y los juegos (oeste) |
| 0:57,5–1:02 | Junto a los juegos | Goma azul y salmón, muros bajos curvos de cemento, tubos violetas, torre de colores, hamacas amarillo-verdes; atrás edificios blancos y la calle | Zona de juegos (formas, ya estaba) |
| 1:02,5–1:08 | Punta oeste de las bochas, junto a un plátano, mirando al este | Piso oscuro con líneas blancas, bordes de cemento en bisel, tabla de madera al fondo. Detrás, la casita blanca con puerta y ventanas verdes. A la izquierda mesas de cemento y una pérgola oscura; a la derecha vereda de adoquín | **Las bochas van a lo ancho del predio y terminan en la casita blanca** |
| 1:08,5–1:12,5 | Borde de la cancha de tierra, mirando al oeste | Chicos de azul entrenando con conos, vistos por encima de una baranda baja de caño. Enfrente Sáenz Peña, un comercio con logo verde redondo, casas blancas en la loma, palmeras y pinos | Cancha de tierra; la baranda la sacamos porque el usuario dice que no existe (ver dudas) |
| 1:13–1:14,5 | Gimnasio al aire libre | Piso de goma azul con barras grises y pasto sintético con huellas pintadas; atrás una calle con autos | Lugar sin confirmar |
| 1:15–1:18 | Barras sobre ripio | Escalera horizontal, barras y pircas de piedra; atrás pasto, un estacionamiento y un edificio blanco | Lugar sin confirmar |

## 2. Medidas sobre la foto aérea (enero 2026)

| Elemento | s (a lo largo) | t (a lo ancho) | Medida aprox. | Juego v6 → v7 |
|---|---|---|---|---|
| Pista de tierra (borde exterior) | 0,06 – 0,405 | −0,82 … +0,78 | 139 × 54 m, anillo de ~6 m | 0,10–0,38 y 46 m de ancho → **medida real, pasto adentro** |
| Cancha de tierra | 0,115 – 0,275 | −0,53 … +0,48 | 64 × 34 m (coincide con OSM) | Igual, centrada |
| Playón de cemento | 0,285 – 0,365 | −0,62 … +0,58 | 32 × 40 m (el lado largo va a lo ancho) | Antes 30 × 28 m → **32 × 40 m** |
| Franja pintada (ovalito) | 0,372 – 0,380 | −0,5 … +0,4 | 3 × 30 m, en el pasto | Antes al oeste del playón → **al sur del playón** |
| Curva sur de la pista | ~0,40 | — | — | — |
| Dirección de Deportes | 0,415 – 0,435 | −0,45 … −0,72 | ~6 × 9 m | Antes 0,405 / t −0,2 → **0,425 / t −0,6** |
| Camino de ladrillo a lo ancho | ~0,425 | −0,55 … +0,1 | 4 m de ancho | Nuevo |
| Bochas (rectángulo oscuro) | 0,44 – 0,46 | −0,55 … +0,25 | cancha de 24 × 4 m más veredas | Antes al sur de la estación → **entre la pista y la casita, a lo ancho** |
| Casita blanca | 0,449 – 0,480 | +0,24 … +0,53 | 12,5 × 10 m | Antes pegada al sur de la estación → **separada, al norte** |
| Vieja estación (techo blanco) | 0,501 – 0,570 | +0,31 … +0,66 | 28 × 12 m | Antes 0,41–0,47 → **0,50–0,57** |
| Galería de la estación | 0,50 – 0,57 | +0,14 … +0,31 | ~5,7 m de fondo | Fondo 2,6 m → 4 m |
| Semicírculo claro frente a la galería | 0,542 – 0,556 | +0,05 … +0,14 | ~5,5 m | Círculo blanco movido acá |
| Zona clara / plaza al sur de la estación | 0,58 – 0,64 | −0,6 … −0,2 | — | Plaza de adoquín nueva |
| Paseo ancho en diagonal | 0,635 → 0,80 | −0,77 → +0,13 | 73 × 9 m | Nuevo |
| Techo redondo gris (probable calesita) | 0,635 – 0,654 | +0,36 … +0,76 | ~8 m | Antes 0,66 / t 0,05 → **0,645 / t +0,5** |
| Goma de los juegos (azul, rojo y salmón) | 0,765 – 0,89 | −0,1 … −0,85 | — | Antes en el centro y el este → **lado oeste** |
| Paseo recto | 0,70 – 0,90 | ~+0,1 | 4 m | Antes en t −0,42 → **t +0,12** |
| Estacionamiento sur | 0,90 – 1,0 | — | Coincide con OSM | Igual |

## 3. Las cuatro correcciones del usuario

1. **Ovalito amarillo/blanco y arenero:** ahora están en el pasto entre el borde sur del playón y la curva sur de la pista, que es el lugar de tu captura. El ovalito tiene 30 × 3 m y cruza de punta a punta del playón. El arenero va al lado y su posición exacta es dudosa.
2. **Arcos de la cancha de cemento "verticales":** se enfrentan de este a oeste, sobre los bordes largos del playón. Los aros siguen de norte a sur, que estaba bien. El video lo confirma (0:06–0:11).
3. **Rejas de la cancha de tierra:** se sacaron las dos barandas de caño.
4. **Norte achicado y sur agrandado:** la pista pasó de 113 a 139 m de largo y de 46 a 54 m de ancho, con pasto adentro. La estación, la casita y las bochas bajaron a su lugar real. Los juegos ocupan sólo el lado oeste, entre 0,765 y 0,89.

## 4. Dudas para que corrijas

Están marcadas con "?" naranja en `plano.png` y con "DUDOSO" en `landmarks.json`.

1. **Baranda baja de caño:** en 1:08 se ve una baranda frente a una cancha de tierra con chicos de azul. ¿Es otra cancha, o está en otro borde?
2. **Arenero:** ¿dónde está exactamente respecto del ovalito pintado?
3. **Barras sobre ripio con pircas** y **gimnasio de goma azul con pasto sintético** (1:13–1:18): ¿dónde están? Por ahora van al sur de las bochas, del lado oeste.
4. **Edificio beige con arco** que se ve al final de la pista (0:21,5 y 0:29): ¿qué es y dónde está?
5. **Pasto con el local DRINK'S enfrente** (0:34,5–0:39): ¿es sobre Sáenz Peña o sobre Río de Janeiro, y a qué altura?
6. **Calesita:** la foto aérea muestra un techo redondo gris en 0,645, del lado de Río de Janeiro. ¿Es ahí?
7. **Tanque de agua naranja** (0,585): no aparece en el video y en la foto aérea no se distingue. ¿Existe y dónde está?
8. **Tamaño del playón:** la foto aérea da 32 × 40 m. Antes dijiste "la cancha de cemento es a la mitad". ¿Querías decir "en el medio"?
9. **Pérgola oscura junto a las mesas de las bochas:** posición aproximada.

## 5. Correcciones del usuario sobre la v7

- La casita blanca separada al norte de la estación son los **baños**.
- **Bochas:** al sur de la estación, donde estaba el tanque. Van a lo largo del predio, con la tabla al norte frente a la casita blanca de la estación.
- **Gimnasio:** a la izquierda (oeste) de las bochas.
- **Tanque:** al lado de la calesita, del lado de Sáenz Peña.
- **Calesita:** más cerca de Sáenz Peña que de Río de Janeiro.
- Las pérgolas blancas de la terraza del cartel no existen. El cartel está bien.
