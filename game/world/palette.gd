class_name GroundPalette
extends Resource
## Suelos por tipo: textura (nombre de capa), tinte y tamaño en metros de cada repetición.
## Tipos generados por tools/osm: base, road, sidewalk, path, marking, water, rubber, concrete, dirt,
## plaza, walkway, pitch, parking, forest, green.

@export var kinds: Dictionary = {}  ## kind -> [capa: String, tinte: Color, escala_m: float]
@export var curb_height: float = 0.12
## Colores del piso de goma (se alternan por manchas).
@export var rubber_colors: PackedColorArray = PackedColorArray([Color(0.3, 0.7, 0.7)])


func layer_of(kind: String) -> String:
	var k: Array = kinds.get(kind, ["plain", Color.MAGENTA, 2.0])
	return str(k[0])


func tint_of(kind: String) -> Color:
	var k: Array = kinds.get(kind, ["plain", Color.MAGENTA, 2.0])
	return k[1]


func scale_of(kind: String) -> float:
	var k: Array = kinds.get(kind, ["plain", Color.MAGENTA, 2.0])
	return float(k[2])
