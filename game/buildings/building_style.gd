class_name BuildingStyle
extends Resource
## Estilo visual por tipo de edificio (building=*). "default" se usa si no hay uno específico.

@export var kind: String = "default"
@export var wall_colors: PackedColorArray = PackedColorArray([Color(0.85, 0.82, 0.75)])
@export var roof_colors: PackedColorArray = PackedColorArray([Color(0.5, 0.3, 0.25)])
## Techo a dos aguas cuando la huella es casi rectangular (casas).
@export var gable: bool = false
@export var gable_height: float = 1.8
