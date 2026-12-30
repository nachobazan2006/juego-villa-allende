extends SceneTree
## Prueba de los peatones sobre el juego real:
##   Godot --headless --fixed-fps 60 --path game --script res://bench/people_check.gd
## Con ventana y `-- --shots=C:/ruta` guarda capturas. Sale con código 1 si algo falla.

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


func _look(file: String, from: Vector3, to: Vector3) -> void:
	if _shots == "":
		return
	var cam := Camera3D.new()
	_main.add_child(cam)
	cam.fov = 50.0
	cam.look_at_from_position(from, to)
	cam.current = true
	await _ticks(3)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(_shots.path_join(file + ".png"))
	cam.queue_free()
	((_main.get("rig") as Node).get("camera") as Camera3D).current = true


func _run() -> void:
	seed(7)
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(_main)
	(_main.get("traffic") as Traffic).clear()   # el tráfico tiene su propia prueba
	await _ticks(5)
	var rig: Node = _main.get("rig")
	rig.set_process_unhandled_input(false)
	var people: Pedestrians = _main.get("people")
	var net: WalkNet = people.net
	var player: Player = _main.get("player")
	_check(people.get_child_count() >= 12, "aparecen vecinos (%d)" % people.get_child_count())

	var hollow := 0
	for c: Array in Pedestrians.CAST:
		var sk := (load("res://characters/%s.scn" % c[0]) as PackedScene).instantiate()
		if (sk.get_child(0) as MeshInstance3D).mesh.get_surface_count() < 2:
			hollow += 1
		sk.free()
	_check(hollow == 0, "todos los personajes tienen cuerpo")

	# Caminan de verdad, sin meterse en paredes ni quedar trabados.
	var before: Dictionary = {}
	for p: Pedestrian in people.get_children():
		before[p] = p.global_position
	var far_from_net := 0
	var travelled: Dictionary = {}
	for k in 20:
		await _ticks(60)
		for p: Variant in before.keys():
			if not is_instance_valid(p):
				before.erase(p)
				continue
			travelled[p] = float(travelled.get(p, 0.0)) + before[p].distance_to(p.global_position)
			before[p] = p.global_position
			var q := Vector2(p.global_position.x, p.global_position.z)
			if q.distance_to(net.points[net.nearest(q)]) > 14.0:
				far_from_net += 1
	var still := 0
	for p: Variant in before:
		if travelled[p] < 5.0:
			still += 1
			print("  quieto en ", p.global_position, " modo ", p.mode)
	_check(still <= 2, "casi todos avanzan en 20 s (quietos: %d de %d)" % [still, before.size()])
	_check(far_from_net == 0, "nadie se va de las veredas (%d)" % far_from_net)

	if _shots != "":
		var n := 0
		for p: Pedestrian in people.get_children():
			if n < 3 and p.mode == Pedestrian.Mode.WALK:
				var f := -p.global_basis.z
				await _look("c_calle%d" % n, p.global_position + f * 5.0 + p.global_basis.x * 1.5 + Vector3.UP * 1.8, p.global_position + Vector3.UP)
				n += 1

	# Se renuevan al irse lejos.
	var old := player.global_position
	player.global_position = Vector3(-150, 0.2, 150)
	await _ticks(420)
	var close := 0
	for p: Pedestrian in people.get_children():
		if p.global_position.distance_to(player.global_position) < 110.0:
			close += 1
	_check(close >= 10, "siguen al jugador a otra zona (%d cerca)" % close)
	player.global_position = old
	people.clear()
	await _ticks(5)

	# Un lugar despejado para las pruebas de a uno, sobre un piso aparte.
	var y := 40.0
	var floor_b := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(200, 1, 200)
	cs.shape = bs
	floor_b.add_child(cs)
	floor_b.position.y = y - 0.5
	_main.add_child(floor_b)
	var mk := func(pos: Vector3, is_brave: bool) -> Pedestrian:
		var p: Pedestrian = people.spawn_at(net.nearest(Vector2(pos.x, pos.z)))
		p.global_position = pos
		p.brave = is_brave
		return p

	if _shots != "":
		var row: Array = []
		for i in Pedestrians.CAST.size():
			var p: Pedestrian = mk.call(Vector3(i * 1.1 - 3.3, y + 0.05, -30), false)
			p.mode = Pedestrian.Mode.IDLE
			p.set("_mode_t", 60.0)
			p.rotation.y = PI
			row.append(p)
		await _ticks(20)
		await _look("a_elenco", Vector3(0, y + 1.5, -23.5), Vector3(0, y + 0.9, -30))
		for p: Node in row:
			p.queue_free()

	player.global_position = Vector3(0, y + 0.1, 0)
	var calm: Pedestrian = mk.call(Vector3(0, y + 0.1, -1.1), false)
	var witness: Pedestrian = mk.call(Vector3(5, y + 0.1, -4), false)
	await _ticks(10)
	calm.take_hit(Hit.make(8.0, Vector3.FORWARD, 2.0, player))
	player.hit_landed.emit(calm)
	await _ticks(100)
	_check(calm.mode == Pedestrian.Mode.FLEE and calm.global_position.distance_to(player.global_position) > 4.0, "el tranquilo escapa (%.0f m)" % calm.global_position.distance_to(player.global_position))
	_check(witness.mode == Pedestrian.Mode.FLEE, "el testigo escapa")
	calm.queue_free()
	witness.queue_free()

	player.global_position = Vector3(0, y + 0.1, 0)
	player.health.revive()
	var tough: Pedestrian = mk.call(Vector3(0, y + 0.1, -1.6), true)
	await _ticks(5)
	tough.take_hit(Hit.make(8.0, Vector3.FORWARD, 2.0, player))
	for k in 8:
		await _ticks(40)
		if k == 3:
			await _look("b_pelea", Vector3(3.2, y + 1.7, 0.8), Vector3(0, y + 1.0, -0.8))
	_check(player.health.hp < 100.0, "el bravo devuelve (vida del jugador %.0f)" % player.health.hp)
	tough.take_hit(Hit.make(999.0, Vector3.FORWARD, 2.0, player))
	await _ticks(30)
	_check(tough.is_down(), "queda K.O.")
	await _ticks(340)
	_check(not tough.is_down() and tough.mode == Pedestrian.Mode.FLEE, "se levanta y escapa")
	tough.queue_free()

	# Esquivar: el auto viene derecho y él tiene tiempo de correrse.
	var car: Car = _main.get("car")
	car.wake()
	var walker: Pedestrian = mk.call(Vector3(30, y + 0.1, -30), false)
	car.global_position = Vector3(30.4, y + 0.05, 0)
	car.rotation = Vector3.ZERO
	for k in 110:
		car.speed = 9.0
		await physics_frame
	_check(walker.health.hp == walker.health.max_hp, "esquiva un auto a 32 km/h (vida %.0f)" % walker.health.hp)
	walker.queue_free()
	print("Fallas: %d" % _fails)
	quit(1 if _fails else 0)
