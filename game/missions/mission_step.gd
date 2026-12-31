class_name MissionStep
extends Resource
## Un paso de una misión. Cada tipo vive en missions/steps/ y sobrescribe lo que necesita.
## Lo que un paso crea lo anota en el runner (own / undo): se borra solo al ganar, fallar o cancelar.

enum { GOING, DONE, FAILED }

@export var text := ""              ## qué hay que hacer, para el HUD
var fail_text := ""


## Se llama cuando arranca el paso anterior: para que el jugador ya encuentre todo armado.
func prepare(_r: MissionRunner) -> void:
	pass


func begin(_r: MissionRunner) -> void:
	pass


func tick(_r: MissionRunner, _delta: float) -> int:
	return DONE


## E cerca de un personaje. true = el paso lo usó.
func talk(_r: MissionRunner, _who: Actor) -> bool:
	return false


## Con quién sirve hablar ahora ("" = con nadie).
func talks_to() -> String:
	return ""


## Punto que marcan el radar, el mapa y la flecha (INF = ninguno).
func objective(_r: MissionRunner) -> Vector2:
	return Vector2.INF


## Dónde conviene esperar este paso; lo usa el GO de antes si no tiene lugar propio.
func entry(_r: MissionRunner) -> Vector2:
	return Vector2.INF


func hud(_r: MissionRunner) -> String:
	return text


## El jugador quedó K.O. true = la misión se pierde.
func knocked_out(_r: MissionRunner) -> bool:
	return true


## Dónde se levanta después del K.O. si la misión sigue (INF = donde siempre).
func respawn(_r: MissionRunner) -> Vector3:
	return Vector3.INF
