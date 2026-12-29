class_name BuildingStyle
extends Resource
## Estilo visual por tipo de edificio (casa_teja, casa_plana, dos_plantas, shop, fuel, yes...).
## "default" se usa si no hay uno específico.

@export var kind: String = "default"
@export var wall_colors: PackedColorArray = PackedColorArray([Color(0.85, 0.82, 0.75)])
@export var roof_colors: PackedColorArray = PackedColorArray([Color(0.5, 0.3, 0.25)])
## Techo a dos aguas cuando la huella es casi rectangular.
@export var gable: bool = false
@export var gable_height: float = 1.8
## Proporción de edificios de este tipo con ladrillo visto (0..1).
@export var brick_ratio: float = 0.0
## Planta baja con vidriera en el frente (locales).
@export var shopfront: bool = false
## Pretil sobre techo plano (m).
@export var parapet: float = 0.4
