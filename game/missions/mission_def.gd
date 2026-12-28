class_name MissionDef
extends Resource
## Misión "ir de A a B" definida como datos. Coordenadas (x, z) en metros de la zona.

@export var zone := "polideportivo"
@export var title := "Misión"
@export_multiline var description := ""
@export var start_xz := Vector2.ZERO
@export var target_xz := Vector2.ZERO
@export var target_label := ""
@export var radius := 6.0
@export var require_vehicle := false
@export var time_limit := 90.0
