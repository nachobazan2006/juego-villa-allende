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

Después de editar: `python tools/osm/build.py --zone <zona>` y volver a exportar.
