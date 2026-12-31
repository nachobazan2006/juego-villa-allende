extends SceneTree
## Misión "El celular robado". -- pie | moto0 | moto1 (cada parte por separado; sin nada, a pie)
## Godot_console --headless --fixed-fps 60 --path game --script res://bench/celular_check.gd -- moto0

var _bad := 0
var _m: Node
var _r: MissionRunner
var _p: Player
var _d: MissionDef


func _initialize() -> void:
	_run.call_deferred()


func _check(ok: bool, what: String) -> void:
	print(("OK    " if ok else "FALLA ") + what)
	if not ok:
		_bad += 1


func _ticks(n: int) -> void:
	for i in n:
		await physics_frame


func _until(f: Callable, seconds: float) -> bool:
	for i in int(seconds * 60.0):
		if f.call():
			return true
		await physics_frame
	return f.call()


func _put(xz: Vector2) -> void:
	_p.global_position = Vector3(xz.x, Terrain.height_at(xz.x, xz.y) + 0.2, xz.y)
	_p.velocity = Vector3.ZERO
	_m.streamer.load_sync(_p.global_position)


func _press() -> void:
	var ev := InputEventAction.new()
	ev.action = "interact"
	ev.pressed = true
	_m.call("_unhandled_input", ev)


## Pasa la charla eligiendo la respuesta número `n`.
func _talk(n := 0) -> void:
	for i in 60:
		if not _r.dialog.waiting():
			return
		if _r.dialog.choosing():
			for k in n:
				_r.dialog.move(1)
			n = 0
		_press()
		await _ticks(3)


func _start(k: int) -> ChaseStep:
	var c := _d.steps[1] as ChaseStep
	c.pick = k
	await _ticks(200)
	_put(_d.giver.xz + Vector2(1.2, 0.3))
	await _until(func() -> bool: return _r.hint() != "", 5.0)
	_check(_r.hint() == "E: hablar con Doña Nelly", "Doña Nelly está en la plaza")
	_press()
	await _ticks(3)
	await _talk()
	await _ticks(5)
	_check(_r.active == _d and _r._step == 1, "acepta y arranca la persecución")
	return c


## Le pega hasta que se rinde.
func _beat(c: ChaseStep) -> void:
	for i in 40:
		if c.foe == null or c.phase == ChaseStep.Phase.OVER:
			break
		if c.foe.is_down():
			await _ticks(30)
			continue
		_put(Vector2(c.foe.global_position.x, c.foe.global_position.z) + Vector2(1.0, 0))
		c.foe.take_hit(Hit.make(14.0, Vector3.RIGHT, 0.5, _p))
		await _ticks(25)
	_check(await _until(func() -> bool: return _r._step == 2, 8.0), "pelea y se rinde")


func _finish(choice: int, had: int, pay: int) -> void:
	var pulga := _r.actor("pulga")
	_put(Vector2(pulga.global_position.x, pulga.global_position.z) + Vector2(0.9, 0))
	await _ticks(20)
	_check(_r.hint() == "E: hablar con el Pulga", "se le puede hablar rendido")
	_press()
	await _ticks(3)
	await _talk(choice)
	await _ticks(5)
	_check(_r._step == 3 and _r.won.has("pulga_apretado") == (choice == 1), "la elección queda anotada")
	_put(_d.giver.xz + Vector2(1.2, 0.3))
	await _ticks(30)
	_press()
	await _ticks(3)
	await _talk()
	await _ticks(10)
	_check(_r.active == null and _r.won.has("celular") and _m.wallet.balance - had == pay, "Doña Nelly paga (%d de %d)" % [_m.wallet.balance - had, pay])
	_check(_r.get_children().filter(func(n: Node) -> bool: return (n is Actor and n.spot.id != "nelly" or n is Car) and not n.is_queued_for_deletion()).is_empty(), "no queda nada tirado")


func _run() -> void:
	seed(4)
	_m = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(_m)
	await _ticks(20)
	_r = _m.missions
	_p = _m.player
	_p.invulnerable = true
	_m.police.on = false
	_m.day.hour = 11.0
	_m.day.minute_s = 0.0
	for m in _r.missions:
		if m.id == "celular":
			_d = m
	var pay := Wallet.price("celular_robado")
	var args := OS.get_cmdline_user_args()
	var what: String = args[0] if args.size() else "pie"
	if what == "pie":
		for choice in 2:
			var had: int = _m.wallet.balance
			var c := await _start(0)
			_check(await _until(func() -> bool: return c.phase == ChaseStep.Phase.FOOT, 6.0), "el Pulga sale corriendo")
			await _ticks(240)
			var at := Vector2(c.runner.global_position.x, c.runner.global_position.z)
			_check(at.distance_to(c.thief.xz) > 10.0, "corre (%.0f m en 4 s)" % at.distance_to(c.thief.xz))
			_put(at + Vector2(1, 0))
			c.runner.take_hit(Hit.make(8.0, Vector3.RIGHT, 1.0, _p))
			await _ticks(3)
			_check(c.phase == ChaseStep.Phase.DOWN, "una piña lo frena")
			await _beat(c)
			await _finish(choice, had, pay if choice == 0 else pay + 1000)
		var c2 := await _start(1)
		await _until(func() -> bool: return c2.phase == ChaseStep.Phase.FOOT, 6.0)
		_put(Vector2(-200, 0))
		_check(await _until(func() -> bool: return _r.active == null, 20.0) and _r.last_result.contains("escapó"), "si te alejás se escapa")
		var c3 := await _start(1)
		_check(c3.phase <= ChaseStep.Phase.FOOT, "se reintenta enseguida")
		_r.cancel()
		await _ticks(5)
		_check(_r.active == null and _p.controls_enabled, "se puede abandonar")
	else:
		var had: int = _m.wallet.balance
		var k := int(what.right(1))
		var c := await _start(k)
		var t := 0.0
		while c.phase < ChaseStep.Phase.RIDE and t < 60.0:
			_put(Vector2(c.runner.global_position.x, c.runner.global_position.z) + Vector2(12, 0))
			await _ticks(20)
			t += 1.0 / 3.0
			if c.runner and fmod(t, 4.0) < 0.3:
				print("      %.0f s: %s punto %d de %d, siguiente %s, v %.1f, modo %d" % [t, c.runner._pos2(), c.runner._k, c.runner.path.size(), c.runner.path[mini(c.runner._k, c.runner.path.size() - 1)], c.runner.velocity.length(), c.runner.mode])
		if c.phase != ChaseStep.Phase.RIDE:
			print("camino ", c.runner.path)
			quit(1)
			return
		_check(c.phase == ChaseStep.Phase.RIDE, "llega a la moto en %.0f s" % t)
		t = 0.0
		while c.phase == ChaseStep.Phase.RIDE and t < 150.0:
			var s := maxf(c.driver.s - 22.0, 0.0)
			_put(c.route.at(s, c.route.room(s).y + 4.5))
			await _ticks(15)
			t += 0.25
		_check(c.phase == ChaseStep.Phase.DOWN and t > 45.0 and t < 110.0, "ruta %d: %.0f m en %.0f s, %d rescates" % [k, c.route.length(), t, c.driver.rescues])
		_check(c.driver.rescues <= 1, "sin trabarse")
		await _beat(c)
		await _finish(0, had, pay)
		# de nuevo, chocándolo en la moto
		had = _m.wallet.balance
		c = await _start(k)
		while c.phase < ChaseStep.Phase.RIDE:
			_put(Vector2(c.runner.global_position.x, c.runner.global_position.z) + Vector2(12, 0))
			await _ticks(20)
		await _ticks(300)
		c._bike.punched.emit(Hit.make(5.0, Vector3.RIGHT, 0.0, _p))
		await _ticks(5)
		_check(c.phase == ChaseStep.Phase.DOWN and c._bike.fallen, "un golpe lo tira de la moto")
		await _beat(c)
		await _finish(0, had, pay)
	print("Fallas: ", _bad)
	quit(_bad)
