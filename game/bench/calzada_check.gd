extends "res://bench/barcelo_check.gd"
## La lomada de Estación Villa Anita (decisión 101): la cruzan a pie, en auto a varias velocidades y manejados por la calle, sin trabarse ni dañarse.
##   Godot --headless --fixed-fps 60 --path game --script res://bench/calzada_check.gd
## Lee la lomada del mapa generado: si se corre en data/corrections/.../calzada.json, la prueba la sigue.

var _mid := Vector2.ZERO
var _x := Vector2.ZERO        # a lo ancho de la calle
var _f := Vector2.ZERO        # a lo largo
var _h := 0.0
var _len := 0.0


func _world(x: float, z: float) -> Vector2:
	return _mid + _x * x + _f * z


func _local() -> Vector3:
	return _where(_player.global_position)


func _where(p: Vector3) -> Vector3:
	var d := Vector2(p.x, p.z) - _mid
	return Vector3(d.dot(_x), p.y - _base, d.dot(_f))


func _find() -> int:
	var n := 0
	for file in DirAccess.get_files_at("res://generated/polideportivo"):
		if not file.begins_with("cell_"):
			continue
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://generated/polideportivo/" + file))
		for v: Dictionary in (d.get("calzada", {}) as Dictionary).get("lomada", []):
			n += 1
			var c := Vector2(d["center"][0], d["center"][1])
			var a := Vector2(v["de"][0], v["de"][1]) + c
			var b := Vector2(v["a"][0], v["a"][1]) + c
			_mid = (a + b) * 0.5
			_x = (b - a).normalized()
			_f = Vector2(-_x.y, _x.x)
			_h = float(v["alto"])
			_len = float(v["meseta"]) + 2.0 * float(v["rampa"])
	return n


func _run() -> void:
	seed(7)
	_check(_find() == 1, "hay una sola lomada en todo el mapa")
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(_main)
	await _ticks(5)
	var traffic: Traffic = _main.get("traffic")
	var people: Pedestrians = _main.get("people")
	traffic.clear()
	people.clear()
	_player = _main.get("player")
	_rig = _main.get("rig")
	_rig.set_process_unhandled_input(false)
	_base = Terrain.height_at(_mid.x, _mid.y)
	_main.get("streamer").load_sync(Vector3(_mid.x, _base, _mid.y))
	await _put(0.0, 5.0, 0.0)
	_main.get("missions").settle(_player.global_position)
	await _ticks(40)

	# a pie, en los dos sentidos, y a lo largo por encima
	await _go("sube a la lomada", 0.0, 0.0, _h)
	await _go("y baja del otro lado", 0.0, -5.0, 0.0)
	await _go("vuelve corriendo", 1.5, 5.0, 0.0)
	await _go("camina a lo largo, por la senda", -4.0, 0.0, _h)
	await _go("hasta el otro lado de la calle", 4.0, 0.0, _h)

	# el jugador en auto
	var car: Car = _main.get("car")
	for kmh: float in [15.0, 35.0, 60.0]:
		for side: float in [1.0, -1.0]:
			await _drive(car, kmh, side)

	# vecinos y tránsito de verdad, con la gente y los autos de la calle
	_player.invulnerable = true
	await _put(5.0, 14.0, 0.0)
	await _traffic(traffic)
	await _walker(people)
	print("Fallas: %d" % _fails)
	quit(1 if _fails > 0 else 0)


func _drive(car: Car, kmh: float, side: float) -> void:
	var from := _world(1.5, 9.0 * side)
	var dir := -_f * side
	car.wake()
	car.health.revive()
	car.rotation = Vector3(0, atan2(-dir.x, -dir.y), 0)
	car.global_position = Vector3(from.x, _base + 0.05, from.y)
	car.velocity = Vector3.ZERO
	car.speed = 0.0
	await _ticks(5)
	car.wake()                          # quieto se vuelve a dormir solo
	car.speed = kmh / 3.6
	car.velocity = Vector3(dir.x, 0, dir.y) * car.speed
	var top := 0.0
	var over := 0.0
	var slowest := INF
	for i in 400:
		car.speed = maxf(car.speed, kmh / 3.6 * 0.6)      # sin pie en el acelerador, que no se frene antes de llegar
		await physics_frame
		var p := _where(car.global_position)
		top = maxf(top, p.y)
		if absf(p.z) < _len * 0.5:
			over = maxf(over, p.y)
			slowest = minf(slowest, car.speed)
		if p.z * side < -6.0:
			break
	var q := _where(car.global_position)
	_check(q.z * side < -5.5 and over > _h * 0.5 and top < _h + 0.35 and car.health.ratio() > 0.99,
		"auto a %.0f km/h: cruza (z %.1f), sube %.2f m, tope %.2f, velocidad mínima %.0f, vida %.2f" % [kmh, q.z, over, top, slowest * 3.6, car.health.ratio()])
	car.speed = 0.0
	car.velocity = Vector3.ZERO


## Autos con conductor por el carril que pasa por la lomada.
func _traffic(t: Traffic) -> void:
	var lane := -1
	var at := 0
	for l in t.net.points.size():
		var p := t.net.points[l]
		for i in p.size():
			var w := _where(Vector3(p[i].x, 0, p[i].y))
			if absf(w.x) < 6.5 and absf(w.z) < 3.0 and lane < 0:
				lane = l
				at = i
	_check(lane >= 0, "hay un carril que pasa por la lomada")
	if lane < 0:
		return
	var crossed := 0
	for k in 2:
		t.clear()
		await _ticks(5)
		var i := at
		while i > 0 and t.net.points[lane][i].distance_to(t.net.points[lane][at]) < 9.0:
			i -= 1
		var c := t.spawn_at(lane, i)
		var side := signf(_where(c.global_position).z)
		var high := 0.0
		for n in 1200:
			await physics_frame
			if not is_instance_valid(c):
				break
			var w := _where(c.global_position)
			if absf(w.x) < 8.0:
				high = maxf(high, w.y)
			if w.z * side < -4.0 and high > _h * 0.4:
				crossed += 1
				break
	_check(crossed == 2, "el tránsito la cruza (%d de 2)" % crossed)
	t.clear()


## Un vecino de verdad, con su física: se le pide que vaya a pararse del otro lado.
func _walker(people: Pedestrians) -> void:
	people.clear()
	var from := _world(-1.0, 4.0)
	var to := _world(-1.0, -4.0)
	var p := people.spawn_at(0)
	p.global_position = Vector3(from.x, _base + 0.1, from.y)
	p.hang(Vector3(to.x, _base, to.y), Vector3(-_f.x, 0, -_f.y), 0, 60.0)
	var top := 0.0
	for i in 600:
		await physics_frame
		if i > 40:
			top = maxf(top, _where(p.global_position).y)
	var q := _where(p.global_position)
	_check(q.z < -3.4 and top > _h * 0.8 and absf(q.y) < 0.05, "un vecino la cruza caminando (z %.1f, sube %.2f m)" % [q.z, top])
	people.clear()
