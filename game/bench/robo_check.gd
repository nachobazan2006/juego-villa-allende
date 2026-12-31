extends SceneTree
## Prueba de motos, piñas a vehículos y robo con animación, en una calle del juego real:
##   Godot --headless --fixed-fps 60 --path game --script res://bench/robo_check.gd
## Con ventana y `-- --shots=C:/ruta` guarda capturas. Sale con código 1 si algo falla.

var _main: Node
var _fails := 0
var _shots := ""
var _lane := -1
var _traffic: Traffic
var _player: Player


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


## Captura con cámara propia: `from` en coordenadas del vehículo.
func _look(file: String, c: Car, from: Vector3, to := Vector3(0, 0.8, 0)) -> void:
	if _shots == "":
		return
	var cam := Camera3D.new()
	_main.add_child(cam)
	cam.fov = 45.0
	cam.look_at_from_position(c.global_transform * from, c.global_transform * to)
	cam.current = true
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(_shots.path_join(file + ".jpg"))
	cam.queue_free()
	((_main.get("rig") as Node).get("camera") as Camera3D).current = true


## Vehículo del tránsito, quieto y con conductor.
func _victim(def: CarDef) -> Car:
	_traffic.clear()
	await _ticks(3)
	var c := _traffic.spawn_at(_lane, 6, def)
	c.speed = 0.0
	c.ai.shock_t = 99.0
	await _ticks(20)
	return c


## Deja el último vehículo lejos, para que no tape la calle.
func _away() -> void:
	(_main.get("car") as Car).global_position = Vector3(0, 80, 0)


func _steal(def: CarDef, side: float, tag: String) -> Car:
	var c := await _victim(def)
	var folk: Pedestrians = _main.get("people")
	var before := folk.get_child_count()
	_player.global_position = c.global_transform * Vector3(side * (def.size.x * 0.5 + 0.8), 0.1, 0.6)
	await _ticks(3)
	_main.call("_toggle_car")
	_check(not _main.get("driving") and _main.get("jack") != null, tag + ": empieza el robo")
	var who := folk.get_child(before) as Pedestrian
	var t := 0
	while _main.get("jack") != null and t < 400:
		await _ticks(1)
		t += 1
		if t % 12 == 0 and t < 150:
			await _look("%s_%03d" % [tag, t], c, Vector3(-4.2, 2.0, -2.6), Vector3(-0.6, 0.8, 0.2))
	_check(_main.get("driving") and _main.get("car") == c, "%s: termina arriba (%.1f s)" % [tag, t / 60.0])
	_check(who.is_down() and c.gap_to(who.global_position) < 2.5, tag + ": el conductor queda tirado al lado")
	await _ticks(20)
	await _look(tag + "_fin", c, Vector3(-4.2, 2.0, -2.6), Vector3(-0.6, 0.8, 0.2))
	Input.action_press("move_forward")
	await _ticks(50)
	Input.action_release("move_forward")
	if c.kmh() < 12.0:
		print("  frenado: ", c.get_slide_collision_count(), " ", c.get_last_slide_collision().get_collider() if c.get_slide_collision_count() else null, " ", c.get_last_slide_collision().get_normal() if c.get_slide_collision_count() else null, " fundido ", c.is_wrecked(), " maneja ", c.driven, " ", c.is_physics_processing(), " v ", c.velocity)
	_check(c.kmh() > 12.0, "%s: arranca (%.0f km/h)" % [tag, c.kmh()])
	await _ticks(150)
	_check(not who.is_down() and who.visible, tag + ": el conductor se levanta")
	return c


func _run() -> void:
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(_main)
	if _main.get("police"):
		_main.police.on = false      # se prueba aparte (policia_check)
	_traffic = _main.get("traffic")
	_player = _main.get("player")
	(_main.get("rig") as Node).set_process_unhandled_input(false)
	_traffic.clear()
	(_main.get("people") as Pedestrians).clear()
	await _ticks(40)
	var net := _traffic.net
	for l in net.points.size():
		if net.points[l].size() > 14 and not net.narrow[l].has(1) and net.points[l][2].length() < 300.0:
			_lane = l
			break
	var sedan := load("res://vehicles/defs/sedan.tres") as CarDef
	var bikes: Array = ParkedCars.BIKES

	# Robo de auto por la izquierda, de camioneta por la derecha y de moto.
	await _steal(sedan, -1.0, "auto")
	_main.call("_set_driving", false)
	_away()
	await _steal(load("res://vehicles/defs/pickup.tres"), 1.0, "camioneta")
	_main.call("_set_driving", false)
	_away()
	var m := await _steal(bikes[0], -1.0, "moto")
	_check(m.rider != null and m.def.bike, "la moto lleva al jugador a la vista")
	await _look("moto_yo", m, Vector3(-2.2, 1.3, -2.0))
	Input.action_press("move_forward")
	Input.action_press("move_left")
	await _ticks(40)
	_check(m._tilt.rotation.z > 0.1, "se inclina al doblar (%.2f)" % m._tilt.rotation.z)
	await _look("moto_dobla", m, Vector3(0.6, 1.5, 3.6))
	Input.action_release("move_left")
	Input.action_release("move_forward")
	# choque fuerte: se cae
	var hp := _player.health.hp
	m.crash(9.0, m.global_transform * Vector3(0, 0, -1))
	await _ticks(10)
	_check(not _main.get("driving") and _player.health.hp < hp and m.rider == null, "un choque fuerte lo tira de la moto")
	await _look("moto_caida", m, Vector3(-3.5, 2.0, -3.0))
	await _ticks(200)
	_check(_player.can_act(), "se levanta y sigue")

	_away()

	# Piñas al auto y al de la moto.
	var c := await _victim(sedan)
	_player.global_position = c.global_transform * Vector3(-sedan.size.x * 0.5 - 0.75, 0.1, 0.2)
	(_main.get("rig") as CameraRig).yaw = c.rotation.y - PI * 0.5
	await _ticks(10)
	for k in 3:
		_player._queued = true
		await _ticks(22)
	_check(c.health.ratio() < 1.0, "las piñas dañan el auto (%.0f %%)" % (c.health.ratio() * 100.0))
	_check(c.ai == null or c.ai.rush_t > 0.0, "el conductor reacciona")
	await _look("pina", c, Vector3(-4.0, 1.8, 2.6))
	var r := await _victim(bikes[1])
	await _look("moto_otro", r, Vector3(-2.2, 1.2, -1.6))
	await _look("moto_otro2", r, Vector3(2.4, 1.2, 1.2))
	r.take_hit(Hit.make(22.0, r.global_basis.x, 6.0, _player, true))
	await _ticks(10)
	_check(r.ai == null and r.rider == null, "un gancho baja al de la moto")

	# Las motos estacionadas también andan.
	var parked := 0
	for p: Car in _main.get_node("Estacionados").get_children():
		if p.def.bike:
			parked += 1
			if parked == 1:
				await _look("moto_parada", p, Vector3(-3.0, 1.5, -2.2))
	_check(parked > 0, "hay motos estacionadas (%d)" % parked)
	print("Fallas: %d" % _fails)
	quit(1 if _fails else 0)
