class_name Health
extends Node
## Vida reutilizable (jugador, sparring y, más adelante, peatones y autos).
## Quien recibe golpes tiene un hijo Health y un método take_hit(hit: Hit) que lo usa.

signal damaged(hit: Hit)
signal died(hit: Hit)
signal revived

@export var max_hp := 100.0
## Segundos sin recibir daño antes de empezar a recuperarse; 0 = no se recupera solo.
@export var regen_delay := 6.0
@export var regen_per_s := 6.0
var hp := 100.0
var _since_hit := 0.0


func _ready() -> void:
	hp = max_hp


func is_dead() -> bool:
	return hp <= 0.0


func ratio() -> float:
	return clampf(hp / max_hp, 0.0, 1.0)


## Resta vida y avisa. Devuelve true si este golpe lo dejó K.O.
func apply(hit: Hit) -> bool:
	if is_dead():
		return false
	hp = maxf(0.0, hp - hit.damage)
	_since_hit = 0.0
	damaged.emit(hit)
	if is_dead():
		died.emit(hit)
		return true
	return false


func revive(fraction := 1.0) -> void:
	hp = max_hp * fraction
	_since_hit = 0.0
	revived.emit()


func _process(delta: float) -> void:
	if is_dead() or regen_delay <= 0.0 or hp >= max_hp:
		return
	_since_hit += delta
	if _since_hit >= regen_delay:
		hp = minf(max_hp, hp + regen_per_s * delta)
