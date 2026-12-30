extends SceneTree
## Prueba de los autos sobre el juego real:
##   Godot --headless --fixed-fps 60 --path game --script res://bench/car_check.gd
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


func _shot(file: String) -> void:
	if _shots != "":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(_shots.path_join(file + ".png"))


## Captura con cámara propia.
func _look(file: String, from: Vector3, to: Vector3) -> void:
	if _shots == "":
		return
	var cam := Camera3D.new()
	_main.add_child(cam)
	cam.fov = 45.0
	cam.look_at_from_position(from, to)
	cam.current = true
	await _ticks(3)
	await _shot(file)
	cam.queue_free()
	((_main.get("rig") as Node).get("camera") as Camera3D).current = true


func _run() -> void:
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(_main)
	(_main.get("traffic") as Traffic).clear()   # el tráfico tiene su propia prueba
	(_main.get("people") as Pedestrians).clear()   # los vecinos tienen su propia prueba
	await _ticks(40)
	var p: Node3D = _main.get("player")
	var s: Node3D = _main.get("sparring")
	var rig: Node3D = _main.get("rig")
	rig.set_process_unhandled_input(false)
	var parked: Array = _main.get_node("Estacionados").get_children()
	_check(parked.size() > 40, "hay autos estacionados (%d)" % parked.size())
	var clash := 0
	for c: Node3D in parked:
		var q := PhysicsShapeQueryParameters3D.new()
		var b := BoxShape3D.new()
		b.size = Vector3(1.8, 0.8, 4.4)
		q.shape = b
		q.transform = Transform3D(c.global_basis, c.global_position + Vector3.UP)
		q.collision_mask = 1 | 4
		q.exclude = [c.get_rid()]
		var hits := c.get_world_3d().direct_space_state.intersect_shape(q, 4)
		if not hits.is_empty():
			clash += 1
			print("  toca algo: ", c.global_position, " ", (hits[0]["collider"] as Node).name)
	_check(clash == 0, "ningún estacionado encima de otra cosa (%d)" % clash)

	# Muestra de los cuatro modelos, uno al lado del otro.
	var floor_y := 40.0
	var ground := StaticBody3D.new()
	var gs := CollisionShape3D.new()
	var gb := BoxShape3D.new()
	gb.size = Vector3(200, 1, 200)
	gs.shape = gb
	ground.add_child(gs)
	ground.position = Vector3(0, floor_y - 0.5, 0)
	var gm := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = gb.size
	gm.mesh = bm
	ground.add_child(gm)
	_main.add_child(ground)
	var cars: Array = []
	var i := 0
	for n: String in ["hatch", "sedan", "pickup", "utilitario"]:
		var c := Car.new()
		c.def = load("res://vehicles/defs/%s.tres" % n)
		c.paint = [Color(0, 0, 0, 0), Color(0.13, 0.2, 0.38), Color(0, 0, 0, 0), Color(0.5, 0.52, 0.55)][i]
		c.parked = true
		_main.add_child(c)
		c.global_position = Vector3(i * 3.2 - 4.8, floor_y + 0.02, 0)
		cars.append(c)
		i += 1
	if _shots != "":
		await _look("a_frente", Vector3(-6, 42.2, -6.5), Vector3(0, floor_y + 0.6, 0))
		await _look("a_atras", Vector3(6, 42.4, 7), Vector3(0, floor_y + 0.6, 0))
		await _look("a_lado", Vector3(-10.5, 40.9, 0.2), Vector3(-4.8, floor_y + 0.6, 0))

	# Subir a uno estacionado cualquiera.
	var mine: Node3D = cars[1]
	p.global_position = mine.global_position + Vector3(-1.5, 0.1, 0)
	await _ticks(3)
	_main.call("_toggle_car")
	_check(_main.get("driving") and _main.get("car") == mine, "sube a un auto estacionado")
	mine.global_position = Vector3(40, floor_y + 0.02, 60)
	Input.action_press("move_forward")
	await _ticks(100)
	_check(mine.call("kmh") > 40.0, "acelera (%.0f km/h)" % mine.call("kmh"))
	Input.action_release("move_forward")

	# Atropello.
	s.global_position = mine.global_position - mine.global_basis.z * 7.0
	var hp0: float = s.get("health").get("hp")
	await _ticks(20)
	await _shot("b_atropello")
	await _ticks(20)
	_check(s.get("health").get("hp") < hp0 - 30.0, "atropellar lastima (vida %.0f)" % s.get("health").get("hp"))
	_check(s.call("is_down"), "el atropellado queda tirado")

	# Choque contra otro auto: lo empuja y los dos se dañan.
	var other: Node3D = cars[2]
	mine.global_position = Vector3(40, floor_y + 0.02, 0)
	mine.set("speed", 15.0)
	mine.set("velocity", -mine.global_basis.z * 15.0)
	other.global_position = Vector3(40, floor_y + 0.02, -8)
	await _ticks(60)
	await _shot("c_choque")
	var moved := other.global_position.distance_to(Vector3(40, floor_y + 0.02, -8))
	_check(moved > 0.5, "el auto chocado se mueve (%.1f m)" % moved)
	_check(mine.get("health").call("ratio") < 1.0 and other.get("health").call("ratio") < 1.0, "los dos quedan dañados")
	_check(absf(mine.global_position.y - floor_y) < 0.04, "el auto apoya en el piso, no se hunde")
	await _ticks(120)
	_check(not other.is_physics_processing(), "el chocado se vuelve a dormir")

	# Pared a fondo hasta fundirlo.
	var wall := StaticBody3D.new()
	var ws := CollisionShape3D.new()
	var wb := BoxShape3D.new()
	wb.size = Vector3(20, 4, 1)
	ws.shape = wb
	wall.add_child(ws)
	_main.add_child(wall)
	wall.global_position = Vector3(-40, floor_y + 2, -20)
	var php: float = p.get("health").get("hp")
	for k in 4:
		mine.rotation = Vector3.ZERO
		mine.global_position = Vector3(-40, floor_y + 0.02, -10)
		mine.set("speed", 18.0)
		mine.set("velocity", Vector3(0, 0, -18.0))
		await _ticks(60)
		if not _main.get("driving"):
			break
	_check(p.get("health").get("hp") < php or not _main.get("driving"), "chocar fuerte lastima al que maneja")
	_check(mine.call("is_wrecked"), "el auto se funde")
	await _ticks(60)
	await _shot("d_fundido")
	await _look("d_abollado", mine.global_position + Vector3(-3.0, 1.6, -4.0), mine.global_position + Vector3.UP * 0.5)
	mine.global_position = Vector3(-40, floor_y + 0.02, 30)
	mine.set("speed", 0.0)
	Input.action_press("move_forward")
	await _ticks(60)
	Input.action_release("move_forward")
	_check(mine.call("kmh") < 1.0, "fundido no acelera")
	if _main.get("driving"):
		_main.call("_toggle_car")
	_check(not _main.get("driving") and p.visible, "se baja")
	_check(mine.call("gap_to", p.global_position) < 1.0, "baja al lado del auto")
	await _ticks(300)

	# Recorrido por la calle para mirar el mapa.
	if _shots != "":
		var k := 0
		for c: Node3D in [parked[2], parked[20], parked[45]]:
			p.global_position = c.global_position + c.global_basis.x * -2.6 + Vector3.UP * 0.2
			rig.set("yaw", c.rotation.y + 0.5)
			await _ticks(60)
			await _shot("e_calle%d" % k)
			k += 1
	print("Fallas: %d" % _fails)
	quit(1 if _fails else 0)
