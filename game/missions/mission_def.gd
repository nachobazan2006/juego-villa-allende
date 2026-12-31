class_name MissionDef
extends Resource
## Misión como datos. Sin `steps` es "ir de A a B"; con `steps`, se da hablando con `giver` y avanza paso a paso.
## Coordenadas (x, z) en metros de la zona.

@export var zone := "polideportivo"
@export var title := "Misión"
@export_multiline var description := ""

@export_group("De A a B")
@export var start_xz := Vector2.ZERO
@export var target_xz := Vector2.ZERO
@export var target_label := ""
@export var radius := 6.0
@export var require_vehicle := false
@export var time_limit := 90.0

@export_group("Por pasos")
@export var steps: Array[MissionStep] = []
@export var giver: ActorSpot
@export var pay := ""                         ## qué paga al ganarla: nombre del monto en config/economia.json
@export var hours := Vector2.ZERO             ## de qué hora a qué hora aparece (puede cruzar la medianoche); iguales = siempre
@export var requires: Array[String] = []      ## misiones ganadas antes (nombre del archivo, sin .tres)
@export var leash := 0.0                      ## m desde quien la da: más lejos se pierde (0 = sin límite)
@export var ko_xz := Vector2.INF              ## dónde se levanta el jugador si pierde por K.O.

var id := ""


func start() -> Vector2:
	return giver.xz if giver else start_xz


func open_at(hour: float) -> bool:
	if hours.x == hours.y:
		return true
	return hour >= hours.x and hour < hours.y if hours.x < hours.y else hour >= hours.x or hour < hours.y
