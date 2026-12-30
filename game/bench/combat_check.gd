extends SceneTree
## Prueba de la pelea sobre el juego real, con teclas simuladas:
##   Godot --headless --fixed-fps 60 --path game --script res://bench/combat_check.gd
## Sin --headless y con `-- --shots=C:/ruta` guarda capturas. Sale con código 1 si algo falla.

var _main: Node
var _fails := 0
var _shots := ""


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			_shots = a.get_slice("=", 1)
	_run.call_deferred()


func _check(ok: bool, what: String) -> void:
	print(("OK    " if ok else "FALLA ") + what)
	if not ok:
		_fails += 1


func _ticks(n: int) -> void:
	for i in n:
		await physics_frame


func _shot(file: String) -> void:
	if _shots != "":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(_shots.path_join(file + ".png"))


func _key(code: Key) -> void:
	for on: bool in [true, false]:
		var ev := InputEventKey.new()
		ev.physical_keycode = code
		ev.pressed = on
		Input.parse_input_event(ev)
	Input.flush_buffered_events()


func _run() -> void:
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(_main)
	(_main.get("traffic") as Traffic).clear()   # el tráfico tiene su propia prueba
	(_main.get("people") as Pedestrians).clear()   # los vecinos tienen su propia prueba
	await _ticks(60)
	var p: Node3D = _main.get("player")
	var s: Node3D = _main.get("sparring")
	var hp: Node = p.get("health")
	var shp: Node = s.get("health")
	var rig: Node3D = _main.get("rig")
	rig.set_process_unhandled_input(false)  # que el mouse real no mueva la cámara durante la prueba
	var spot: Array = [s.global_position.x, s.global_position.z]
	var want: Vector2 = (_main.get("cfg") as RefCounted).get("sparring_pos")
	_check(Vector2(spot[0], spot[1]).distance_to(want) < 0.3, "el sparring aparece en un lugar libre")
	await _shot("0_inicio")

	# Al aire: lejos del sparring no le saca vida.
	_key(KEY_F)
	await _ticks(40)
	_check(shp.get("hp") == 80.0, "piña lejos no pega")

	# Frente al sparring: combinación completa.
	var front := -s.global_basis.z
	p.global_position = s.global_position + front * 1.2
	# cámara de costado (la puntería se corrige sola hacia el blanco)
	rig.set("yaw", atan2(front.x, front.z) + 1.0)
	rig.set("arm_length", 3.0)
	await _ticks(50)
	await _shot("1_frente")
	_key(KEY_F)
	await _ticks(7)
	await _shot("2_jab")
	_check(shp.get("hp") == 72.0, "jab saca 8 una sola vez (vida %.0f)" % shp.get("hp"))
	await _ticks(17)
	_key(KEY_F)
	await _ticks(9)
	await _shot("3_directo")
	_check(shp.get("hp") == 60.0, "directo saca 12 (vida %.0f)" % shp.get("hp"))
	await _ticks(20)
	_key(KEY_F)
	await _ticks(14)
	await _shot("4_gancho")
	_check(shp.get("hp") == 38.0, "gancho saca 22 (vida %.0f)" % shp.get("hp"))
	_check(s.call("is_down"), "el gancho lo tumba")
	await _ticks(35)
	await _shot("5_tumbado")
	await _ticks(170)
	_check(not s.call("is_down"), "se levanta")

	# K.O. y recuperación.
	s.call("take_hit", Hit.make(999.0, -front, 1.0, p))
	_check(shp.call("is_dead"), "queda K.O. sin vida")
	await _ticks(330)
	_check(not shp.call("is_dead") and shp.get("hp") == 80.0, "revive con la vida completa")

	# Pared de por medio.
	var wall := StaticBody3D.new()
	var col := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(3, 3, 0.05)
	col.shape = box
	wall.add_child(col)
	_main.add_child(wall)
	front = -s.global_basis.z
	p.global_position = s.global_position + front * 1.1
	wall.global_transform = Transform3D(s.global_basis, s.global_position + front * 0.55 + Vector3.UP)
	rig.set("yaw", atan2(front.x, front.z))
	await _ticks(10)
	_key(KEY_F)
	await _ticks(30)
	_check(shp.get("hp") == 80.0, "no pega a través de una pared")
	wall.queue_free()

	# Jugador: salto normal, caída alta, K.O. y reaparición.
	_key(KEY_SPACE)
	await _ticks(60)
	_check(hp.get("hp") == 100.0, "un salto no lastima")
	p.global_position = (_main.get("_spawn_pos") as Vector3) + Vector3.UP * 6.0
	await _ticks(80)
	_check(hp.get("hp") < 100.0 and hp.get("hp") > 0.0, "caer 6 m lastima (vida %.0f)" % hp.get("hp"))
	p.call("take_hit", Hit.make(999.0, Vector3.ZERO, 0.0, null))
	await _ticks(4)
	await _shot("6_golpe_recibido")
	await _ticks(56)
	await _shot("7_ko")
	_main.call("_toggle_car")
	_check(not _main.get("driving"), "K.O. no puede subir al auto")
	await _ticks(200)
	_check(hp.get("hp") == 100.0, "reaparece con la vida completa")

	# El auto sigue andando igual.
	p.global_position = (_main.get("car") as Node3D).global_position + Vector3(2.2, 0.2, 0)
	await _ticks(5)
	_main.call("_toggle_car")
	_check(_main.get("driving"), "sube al auto")
	_key(KEY_F)
	await _ticks(20)
	_main.call("_toggle_car")
	await _ticks(20)
	_check(not _main.get("driving") and p.visible, "baja del auto")
	print("Fallas: %d" % _fails)
	quit(1 if _fails else 0)
