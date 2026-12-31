extends "res://bench/barcelo_check.gd"
## Valkiria con el personaje de verdad (decisión 99): entra por el portón, recorre galería, salón, vestíbulo, casona y baños, y ni el cerco ni las paredes se atraviesan.
##   Godot --headless --fixed-fps 60 --path game --script res://bench/valkiria_check.gd
## Los puntos están en metros del predio (tools/osm/obras_valkiria.py): x a la derecha desde la medianera y z hacia la avenida, con 0 en el cerco.

const VO := Vector2(666.358, 1302.736)
const VR := Vector2(0.785311, 0.619102)
const VF := Vector2(-0.619102, 0.785311)


func _world(x: float, z: float) -> Vector2:
	return VO + VR * x + VF * z


func _local() -> Vector3:
	var d := Vector2(_player.global_position.x, _player.global_position.z) - VO
	return Vector3(d.dot(VR), _player.global_position.y - _base, d.dot(VF))


func _run() -> void:
	seed(7)
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(_main)
	await _ticks(5)
	(_main.get("traffic") as Traffic).clear()
	(_main.get("people") as Pedestrians).clear()
	_player = _main.get("player")
	_rig = _main.get("rig")
	_rig.set_process_unhandled_input(false)
	_base = Terrain.height_at(VO.x, VO.y)
	var start := _world(27.0, 1.2)
	_main.get("streamer").load_sync(Vector3(start.x, _base, start.y))
	_player.global_position = Vector3(start.x, _base + 0.3, start.y)
	_main.get("missions").settle(_player.global_position)
	await _ticks(60)
	await _go("cruza el portón", 22.6, -4.6, 0.0)
	await _go("camina por el pedregullo", 24.0, -8.6, 0.0)
	await _go("sube a la galería", 24.0, -11.6, 0.36)
	await _go("entra al salón", 24.2, -14.6, 0.3)
	await _go("pasa detrás de las mesas", 24.2, -16.75, 0.3)
	await _go("camina entre dos filas de mesas", 19.55, -16.78, 0.3)
	await _go("pasa entre dos mesas hacia la pista", 19.55, -20.6, 0.3)
	await _go("cruza la pista", 23.7, -21.4, 0.3)
	await _go("llega a la barra", 18.65, -22.5, 0.3)
	await _go("va a la puerta del pasillo", 16.9, -21.35, 0.3)
	await _go("pasa por la puerta de madera", 14.6, -21.35, 0.3)
	await _go("sube a la casona", 11.2, -21.35, 0.78)
	await _go("cruza la sala", 9.95, -20.2, 0.78)
	await _go("sale a la recova", 9.95, -17.6, 0.78)
	await _go("va hasta los baños", 4.18, -17.6, 0.78)
	await _go("entra a un baño", 4.18, -20.5, 0.78)
	await _go("sale", 4.18, -17.6, 0.78)
	await _go("va al otro", 2.38, -17.6, 0.78)
	await _go("entra", 2.38, -20.5, 0.78)
	await _push("el fondo no se atraviesa", 2.38, -28.0, func(p: Vector3) -> bool: return p.z > -23.3)
	await _put(9.95, -17.4, 0.8)
	await _go("baja la escalinata", 9.95, -13.4, 0.0)
	await _go("va a la puerta del costado", 11.2, -14.9, 0.0)
	await _go("entra al vestíbulo", 13.6, -14.9, 0.3)
	await _go("pasa al salón", 16.75, -14.95, 0.3)
	await _put(24.4, -14.6, 0.32)
	await _push("la pared del costado no se atraviesa", 29.0, -14.6, func(p: Vector3) -> bool: return p.x < 25.7)
	await _put(20.0, -11.5, 0.38)
	await _push("por los ventanales no se entra", 20.0, -18.0, func(p: Vector3) -> bool: return p.z > -13.3)
	await _put(7.8, -4.4, 0.0)
	await _push("el cerco no se atraviesa", 7.8, 4.0, func(p: Vector3) -> bool: return p.z < 0.0)
	await _put(28.4, -15.0, 0.15)
	await _push("ni desde Storni", 20.0, -15.0, func(p: Vector3) -> bool: return p.x > 26.6)
	print("Fallas: %d" % _fails)
	quit(1 if _fails > 0 else 0)
