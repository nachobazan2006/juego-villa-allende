class_name CarDef
extends Resource
## Definición de un auto arcade (datos, no código). Velocidades en m/s.

@export var display_name := "Auto"
@export var max_speed := 24.0
@export var reverse_speed := 7.0
@export var acceleration := 9.0
@export var brake := 20.0
@export var drag := 1.5
@export var steer_rate := 2.2  ## rad/s a baja velocidad
@export var grip := 6.0  ## qué tan rápido la velocidad se alinea con la trompa (menos = derrapa)
@export var size := Vector3(1.8, 1.45, 4.0)
@export var body_color := Color(0.75, 0.15, 0.12)
@export var cabin_color := Color(0.2, 0.25, 0.3)
