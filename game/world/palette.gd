class_name GroundPalette
extends Resource
## Colores de suelo por tipo (base, road, sidewalk, path, green, pitch, parking, water, forest).

@export var colors: Dictionary = {}
@export var curb_height: float = 0.12
@export var tree_trunk: Color = Color(0.36, 0.26, 0.18)
@export var tree_leaves: PackedColorArray = PackedColorArray([Color(0.25, 0.45, 0.2)])


func color_of(kind: String) -> Color:
	return colors.get(kind, Color(1, 0, 1))
