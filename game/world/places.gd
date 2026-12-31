class_name Places
extends Node3D
## Lugares donde la E hace algo a pie (comprar comida, dormir).

const REACH := 2.2
var _list: Array[Dictionary] = []


## `hint` devuelve lo que se lee en la ayuda; `use` es lo que pasa al apretar E.
func add(at: Vector3, mark: Node3D, hint: Callable, use: Callable) -> void:
	add_child(mark)
	mark.position = at + Vector3.UP * 2.1
	_list.append({"at": at, "hint": hint, "use": use})


func _here(p: Player) -> Dictionary:
	if p.visible and p.can_act():
		for d in _list:
			if (d["at"] as Vector3).distance_to(p.global_position) < REACH:
				return d
	return {}


func hint(p: Player) -> String:
	var d := _here(p)
	return "" if d.is_empty() else (d["hint"] as Callable).call()


## true = usó la E.
func interact(p: Player) -> bool:
	var d := _here(p)
	if d.is_empty():
		return false
	(d["use"] as Callable).call()
	return true
