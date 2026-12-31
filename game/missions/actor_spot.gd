class_name ActorSpot
extends Resource
## Un personaje de misión: quién es y dónde se para. Coordenadas (x, z) en metros de la zona.

@export var id := ""
@export var display_name := ""
@export var called := ""            ## para el cartel de la E: "la Pocha"
@export var model := "vecino_01"
@export var xz := Vector2.ZERO
@export var lift := 0.0             ## m sobre el terreno (pisos elevados)
@export var yaw_deg := 0.0          ## 0 = mira al norte (-z)
@export var bike: CarDef            ## moto de adorno al lado (null = nada)


func place() -> Vector3:
	return Vector3(xz.x, Terrain.height_at(xz.x, xz.y) + lift, xz.y)
