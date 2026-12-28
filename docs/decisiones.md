# Decisiones

Formato: decisión — motivo — alternativa descartada.

1. **Zona: Polideportivo Villa Allende** (OSM way 157802440, centro −31.28889, −64.29342) — propuesta del usuario; el polígono OSM manda sobre direcciones de sitios no oficiales — descartado: Av. Sáenz Peña 628 (fuente no oficial).
2. **Proyección equirectangular local** — error < 1 cm en 500 m (probado en `test_geo.py`), sin dependencias — descartado: UTM con pyproj (dependencia extra sin beneficio a esta escala).
3. **Intersecciones por unión de "buffers" (shapely `unary_union`) + cierre morfológico de 0,6 m** — las esquinas y T salen solas, sin casos especiales — descartado: modelar cada intersección como nodo con geometría propia (mucho código, frágil).
4. **Puentes a nivel del suelo; túneles ignorados** — el terreno es plano; ignorar puentes dejaba huecos en Av. Sáenz Peña — descartado: puentes elevados (sin relieve no tienen sentido).
5. **Relleno de manzanas con casas inventadas** (decisión del usuario) — OSM tiene sólo 17 edificios en la zona; sin relleno el barrio queda vacío — descartado: dejar baldíos.
6. **Un único material con colores por vértice** — Compatibility no tiene instanciado automático (docs oficiales); 1 material = mínimos cambios de estado — descartado: materiales por tipo de edificio/suelo.
7. **Mallas agrupadas por celda (suelo, edificios, árboles en MultiMesh)** — ~3 draw calls por celda + sombras — descartado: un nodo por edificio (cientos de draw calls).
8. **Colisión de edificios con cajas orientadas (OBB)** — mucho más barato que trimesh; las huellas son casi rectangulares — descartado: `ConcavePolygonShape3D` por edificio.
9. **Piso físico único (`WorldBoundaryShape3D`)** — con terreno plano equivale a un piso por celda y nunca deja caer al jugador mientras carga — reemplazar por `HeightMapShape3D` por celda al agregar relieve.
10. **Auto arcade cinemático (CharacterBody3D)** — manejo predecible y barato — descartado: `VehicleBody3D` (física de ruedas, más difícil de ajustar y más cara).
11. **Celdas en JSON leídas y armadas en hilos (WorkerThreadPool), agregadas de a una por cuadro** — simple y medible — descartado: escenas `.tscn` pre-horneadas por celda (más tiempo de export y de carga en disco).
12. **Ciudad simulada por espejado de baldosas** — los bordes coinciden exactamente y las calles continúan; cada celda se lee y arma de cero (no se reutiliza nada) para medir como si fuera única — descartado: repetir sin espejar (calles cortadas en cada borde).
13. **Niebla a 55–95 % del radio de carga (420 m)** — oculta la aparición de celdas — descartado: niveles de detalle lejanos (no hicieron falta por los números medidos).
14. **Sin LOD de mallas ni oclusión** — la documentación 4.8 no confirma soporte en Compatibility y las mediciones muestran pocos triángulos y draw calls; no se probaron — se reconsidera si la ciudad real supera las metas.
15. **Exposición 0,55 y luz ambiente de color fijo** — con luz ambiente del cielo la imagen salía lavada en Compatibility — comparado visualmente 0,75 vs 0,55.
