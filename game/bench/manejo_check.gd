extends SceneTree
## Manejo del jugador (decisión 102), en una explanada vacía:
##   Godot --headless --fixed-fps 60 --path game --script res://bench/manejo_check.gd

var _car: Car
var _fails := 0


func _initialize() -> void:
	_run.call_deferred()


func _check(ok: bool, what: String) -> void:
	print(("OK    " if ok else "FALLA ") + what)
	if not ok:
		_fails += 1


func _hold(names: Array, on: bool) -> void:
	for n: String in names:
		if on:
			Input.action_press(n)
		else:
			Input.action_release(n)


func _ticks(n: int) -> void:
	for i in n:
		await physics_frame


func _put(model: String, kmh := 0.0) -> void:
	if _car:
		_car.free()
	_car = Car.new()
	_car.def = load("res://vehicles/defs/%s.tres" % model)
	root.add_child(_car)
	_car.position = Vector3(0, 0.02, 0)
	_car.set_driven(true)
	await _ticks(5)
	_car.speed = kmh / 3.6
	_car.velocity = Vector3(0, 0, -kmh / 3.6)


## Grados que dobla en un segundo.
func _turn(kmh: float, handbrake: bool) -> float:
	await _put("sedan", kmh)
	var keys := ["move_left", "jump"] if handbrake else ["move_left"]
	var y := _car.rotation.y
	_hold(keys, true)
	await _ticks(60)
	_hold(keys, false)
	return rad_to_deg(wrapf(_car.rotation.y - y, -PI, PI))


func _run() -> void:
	for a in ["move_forward", "move_back", "move_left", "move_right", "jump"]:
		if not InputMap.has_action(a):
			InputMap.add_action(a)
	var ground := StaticBody3D.new()
	ground.collision_layer = CellBuilder.WORLD_LAYER
	var cs := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(6000, 1, 6000)
	cs.shape = b
	cs.position.y = -0.5
	ground.add_child(cs)
	root.add_child(ground)

	await _put("sedan")
	_hold(["move_forward"], true)
	var t := 0
	while _car.kmh() < 100.0 and t < 900:
		await physics_frame
		t += 1
	_check(t > 240 and t < 480, "sedán: 0 a 100 en %.1f s" % (t / 60.0))
	await _ticks(600)
	_check(_car.kmh() > 110.0 and _car.kmh() < 140.0, "sedán: tope %.0f km/h" % _car.kmh())
	_hold(["move_forward"], false)
	var slow := await _turn(30.0, false)
	var fast := await _turn(90.0, false)
	_check(slow > fast * 1.8, "rápido dobla menos (%.0f° a 30, %.0f° a 90)" % [slow, fast])
	var grip := await _turn(50.0, false)
	var loose := await _turn(50.0, true)
	_check(loose > grip * 1.25, "el freno de mano suelta la cola (%.0f° contra %.0f°)" % [loose, grip])
	await _ticks(150)
	_check(_car._slide < 0.01, "al soltarlo vuelve a agarrar")
	await _put("sedan", 60.0)
	_hold(["move_left"], true)
	await _ticks(45)
	_car._process(0.016)
	_check(_car._wheel > 0.9 and _car._turn_v > 0.0, "el volante llega al tope de a poco")
	_hold(["move_left"], false)
	print("Fallas: %d" % _fails)
	quit(1 if _fails > 0 else 0)
