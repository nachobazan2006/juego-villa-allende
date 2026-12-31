class_name TalkStep
extends MissionStep
## TALK: hablar con un personaje. Los textos están en res://dialogs/<dialog>.json.

@export var actor := ""
@export var dialog := ""
@export var part := ""
@export var part_again := ""        ## si ya se intentó antes ("" = el mismo)
@export var at_once := false        ## arranca hablando (el primer paso, que se da apretando E)
var _over := false


func begin(r: MissionRunner) -> void:
	_over = false
	if at_once:
		_open(r)


func _open(r: MissionRunner) -> void:
	var p := part_again if part_again != "" and r.tries(r.active) > 1 else part
	r.say(dialog, p, func() -> void: _over = true)


func tick(_r: MissionRunner, _delta: float) -> int:
	return DONE if _over else GOING


func talks_to() -> String:
	return actor


func talk(r: MissionRunner, _who: Actor) -> bool:
	_open(r)
	return true


func objective(r: MissionRunner) -> Vector2:
	var a := r.actor(actor)
	return Vector2(a.global_position.x, a.global_position.z) if a else Vector2.INF
