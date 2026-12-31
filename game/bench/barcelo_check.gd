extends SceneTree
## Complejo Barceló con el personaje de verdad (decisión 94): entra caminando desde la vereda, recorre todo y vuelve a salir.
##   Godot --headless --fixed-fps 60 --path game --script res://bench/barcelo_check.gd
## Sale con código 1 si algo falla. Los puntos están en los ejes de tools/osm/obras_barcelo.py: x a la derecha y z hacia la calle.

const O := Vector2(1178.3, 1994.9)               # A y B_END de obras_goycoechea_sur.py
const R := Vector2(0.53435848, 0.84525796)
const F := Vector2(-0.84525796, 0.53435848)
const FLOOR := 0.39
const VIP := 3.30

var _main: Node
var _player: Player
var _rig: Node
var _fails := 0
var _base := 0.0
var _cam_min := 99.0


func _initialize() -> void:
	SaveGame.path = "user://prueba_barcelo.json"
	_run.call_deferred()


func _check(ok: bool, what: String) -> void:
	print(("OK    " if ok else "FALLA ") + what)
	if not ok:
		_fails += 1


func _ticks(n: int) -> void:
	for i in n:
		await physics_frame


func _world(x: float, z: float) -> Vector2:
	return O + R * x + F * z


## Dónde está el jugador en los ejes del local: x, alto sobre el terreno de la entrada, z.
func _local() -> Vector3:
	var d := Vector2(_player.global_position.x, _player.global_position.z) - O
	return Vector3(d.dot(R), _player.global_position.y - _base, d.dot(F))


func _aim(x: float, z: float) -> float:
	var to := _world(x, z) - Vector2(_player.global_position.x, _player.global_position.z)
	_rig.set("yaw", atan2(-to.x, -to.y))
	return to.length()


## Camina hasta el punto; devuelve si llegó antes de `secs`.
func _walk(x: float, z: float, secs: float, run: bool = false) -> bool:
	var ok := false
	Input.action_press("move_forward")
	if run:
		Input.action_press("run")
	for i in int(secs * 60.0):
		if _aim(x, z) < 0.3:
			ok = true
			break
		await physics_frame
		_cam_min = minf(_cam_min, ((_rig.get("camera") as Camera3D).global_position - _player.global_position).length())
	Input.action_release("move_forward")
	Input.action_release("run")
	await _ticks(12)
	return ok


func _go(what: String, x: float, z: float, y: float, secs: float = 14.0) -> void:
	var ok := await _walk(x, z, secs)
	var p := _local()
	_check(ok and absf(p.y - y) < 0.12, "%s (quedó en x %.1f, alto %.2f, z %.1f)" % [what, p.x, p.y, p.z])


## Corre y salta contra algo macizo durante 3 s: no tiene que pasar del límite.
func _push(what: String, x: float, z: float, inside: Callable) -> void:
	Input.action_press("move_forward")
	Input.action_press("run")
	var from := Vector2(_local().x, _local().z)
	var dir := (Vector2(x, z) - from).normalized()
	var ok := true
	for i in 180:
		if i % 50 == 20:
			Input.action_press("jump")
		elif i % 50 == 24:
			Input.action_release("jump")
		# contra una pared en diagonal al mapa el jugador patina de costado: se corrige para empujar siempre en el mismo lugar
		var p0 := _local()
		var lane := from + dir * (dir.dot(Vector2(p0.x, p0.z) - from) + 0.8)
		_aim(lane.x, lane.y)
		await physics_frame
		ok = ok and inside.call(_local())
	for a: String in ["move_forward", "run", "jump"]:
		Input.action_release(a)
	await _ticks(50)
	var p := _local()
	_check(ok and inside.call(p), "%s (quedó en x %.1f, alto %.2f, z %.1f)" % [what, p.x, p.y, p.z])


func _put(x: float, z: float, y: float) -> void:
	var q := _world(x, z)
	_player.global_position = Vector3(q.x, _base + y + 0.05, q.y)
	_player.velocity = Vector3.ZERO
	await _ticks(20)


func _within(q: Vector2) -> bool:
	var d := q - O
	var x := d.dot(R)
	var z := d.dot(F)
	return (x > 6.4 and x < 22.8 and z > -24.0 and z < -2.2) or (x > 22.8 and x < 28.3 and z > -8.3 and z < -5.35)


func _run() -> void:
	seed(7)
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(_main)
	await _ticks(5)
	(_main.get("traffic") as Traffic).clear()
	_player = _main.get("player")
	_rig = _main.get("rig")
	_rig.set_process_unhandled_input(false)
	_base = Terrain.height_at(O.x, O.y)
	var start := _world(26.0, 8.0)
	_main.get("streamer").load_sync(Vector3(start.x, _base, start.y))
	_player.global_position = Vector3(start.x, _base + 0.3, start.y)
	_main.get("missions").settle(_player.global_position)
	await _ticks(60)
	_check(_local().y < 0.35, "arranca en la vereda (alto %.2f)" % _local().y)

	# 1. recorrido completo, siempre caminando
	await _go("sube la rampa", 25.9, -1.0, 0.38)
	await _go("cruza la puerta", 26.1, -7.0, FLOOR)
	await _go("sigue el pasillo y entra al salón", 21.0, -7.4, FLOOR)
	await _go("llega a la pista", 15.0, -14.0, FLOOR)
	await _go("llega a la barra 1", 16.0, -20.2, FLOOR)
	await _go("llega a los baños", 9.4, -20.7, FLOOR)
	await _go("vuelve a la pista", 12.6, -14.0, FLOOR)
	await _go("llega a la cabina de DJ", 10.7, -15.6, FLOOR)
	await _go("pasa entre la pista y la escalera", 9.6, -10.6, FLOOR)
	await _go("llega a la barra 2, debajo del VIP", 14.0, -5.4, FLOOR)
	await _go("vuelve al pie de la escalera", 9.4, -11.6, FLOOR)
	await _go("se pone frente a la escalera", 7.35, -11.9, FLOOR)
	await _go("sube la escalera al VIP", 7.35, -5.9, VIP)
	await _go("recorre el VIP hasta la otra punta", 21.6, -5.9, VIP)

	# 2. arriba: ni la baranda ni el piso ceden
	await _push("la baranda frena corriendo y saltando", 21.6, -20.0, func(p: Vector3) -> bool: return p.z > -6.8 and p.y > VIP - 0.1)
	await _go("vuelve por el VIP", 7.35, -5.9, VIP)
	await _go("baja la escalera", 7.35, -11.9, FLOOR)
	await _go("sale a la pista", 12.0, -11.5, FLOOR)
	await _go("vuelve al pasillo", 21.0, -7.2, FLOOR)
	await _go("vuelve a la puerta", 26.1, -7.0, FLOOR)
	await _go("sale a la explanada", 25.9, -1.0, 0.38)
	var ok := await _walk(26.0, 8.0, 10.0)
	_check(ok and _local().y < 0.35, "vuelve a la vereda (alto %.2f)" % _local().y)
	_check(_cam_min > 0.9, "la cámara nunca se le mete encima (lo más cerca: %.2f m)" % _cam_min)

	# 3. lo macizo frena, corriendo y saltando
	var hall := func(p: Vector3) -> bool: return p.x > 6.6 and p.x < 22.6 and p.z > -23.8 and p.z < -2.4 and p.y > FLOOR - 0.1
	await _put(21.4, -12.0, FLOOR)
	await _push("frena la pared derecha", 40.0, -12.0, hall)
	await _put(8.0, -19.6, FLOOR)
	await _push("frena la pared izquierda", -10.0, -19.6, hall)
	await _put(9.4, -20.0, FLOOR)
	await _push("los baños están cerrados", 9.4, -40.0, func(p: Vector3) -> bool: return p.z > -21.3)
	await _put(16.0, -19.6, FLOOR)
	await _push("no se pasa la barra 1", 16.0, -40.0, func(p: Vector3) -> bool: return p.z > -20.9)
	await _put(14.0, -6.0, FLOOR)
	await _push("no se pasa la barra 2", 14.0, 20.0, func(p: Vector3) -> bool: return p.z < -4.6)
	await _put(11.6, -15.7, FLOOR)
	await _push("al escenario se sube sólo de un salto y no se traspasa", -10.0, -15.7, func(p: Vector3) -> bool: return p.x > 6.6 and p.y < 2.0)
	await _go("del escenario se baja caminando", 12.6, -15.7, FLOOR)
	await _put(26.1, -7.0, FLOOR)
	await _push("frena el fondo del pasillo", 26.1, -30.0, func(p: Vector3) -> bool: return p.z > -8.35)
	await _put(24.9, -6.6, FLOOR)
	await _push("frena el paño fijo de la puerta", 24.9, 20.0, func(p: Vector3) -> bool: return p.z < -5.0)
	await _put(9.2, -8.6, FLOOR)
	await _push("la escalera no se atraviesa de costado", -10.0, -8.6, func(p: Vector3) -> bool: return p.x > 8.0)
	await _put(7.35, -7.4, 2.95)
	await _push("el pasamanos frena a mitad de la escalera", 30.0, -7.4, func(p: Vector3) -> bool: return p.x < 8.2 or p.y > VIP - 0.1)

	# 4. la gente y los autos no pasan por adentro
	var net: WalkNet = (_main.get("people") as Pedestrians).net
	var walk := 0
	for q: Vector2 in net.points:
		walk += int(_within(q))
	_check(walk == 0, "ningún punto de caminata adentro (%d)" % walk)
	var zone: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://generated/polideportivo/zone.json"))
	var road := [0]
	var seek := func(v: Variant, me: Callable) -> void:
		if v is Dictionary:
			for k: Variant in v:
				me.call(v[k], me)
		elif v is Array:
			if v.size() >= 2 and (v[0] is float) and (v[1] is float):
				road[0] += int(_within(Vector2(v[0], v[1])))
			else:
				for e: Variant in v:
					me.call(e, me)
	seek.call(zone["traffic"], seek)
	_check(road[0] == 0, "ningún carril ni auto adentro (%d)" % road[0])
	await _put(15.0, -14.0, FLOOR)
	await _ticks(900)
	var near := 0
	for p: Node3D in _main.get("people").get_children():
		near += int(_within(Vector2(p.global_position.x, p.global_position.z)))
	_check(near == 0, "con el jugador adentro 15 s no aparece nadie en el salón (%d)" % near)
	print("Fallas: %d" % _fails)
	quit(1 if _fails else 0)
