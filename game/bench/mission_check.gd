extends SceneTree
## Prueba de las misiones sobre el juego real:
##   Godot --headless --fixed-fps 60 --path game --script res://bench/mission_check.gd
## `-- --solo=viejas|cumple|picada` corre una parte. Con ventana y `--shots=C:/ruta` guarda capturas.
## Sale con código 1 si algo falla.

var _main: Node
var _fails := 0
var _shots := ""
var _only := ""
var _r: MissionRunner
var _p: Player
var _rig: CameraRig


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			_shots = a.get_slice("=", 1)
		if a.begins_with("--solo="):
			_only = a.get_slice("=", 1)
	_run.call_deferred()


func _check(ok: bool, what: String) -> void:
	print(("OK    " if ok else "FALLA ") + what)
	if not ok:
		_fails += 1


func _ticks(n: int) -> void:
	for i in n:
		await physics_frame


## Espera hasta que se cumpla o pasen esos segundos de juego.
func _until(f: Callable, seconds: float) -> bool:
	for i in int(seconds * 60.0):
		if f.call():
			return true
		await physics_frame
	return f.call()


func _look(file: String, from: Vector3, to: Vector3) -> void:
	if _shots == "":
		return
	var cam := Camera3D.new()
	_main.add_child(cam)
	cam.fov = 55.0
	cam.look_at_from_position(from, to)
	cam.current = true
	await _ticks(3)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(_shots.path_join(file + ".jpg"))
	cam.queue_free()
	_rig.camera.current = true


func _put(xz: Vector2, lift := 0.15) -> void:
	_p.global_position = Vector3(xz.x, lift, xz.y)
	_p.velocity = Vector3.ZERO
	(_main.get("streamer") as CellStreamer).load_sync(_p.global_position)


func _press_e() -> void:
	var ev := InputEventAction.new()
	ev.action = "interact"
	ev.pressed = true
	_main.call("_unhandled_input", ev)


func _talk_through() -> void:
	for i in 40:
		if not _r.dialog.waiting():
			return
		_press_e()
		await _ticks(2)


func _def(id: String) -> MissionDef:
	for m in _r.missions:
		if m.id == id:
			return m
	return null


## Personajes y vehículos que cuelgan de las misiones.
func _things() -> int:
	return _r.get_children().filter(func(n: Node) -> bool: return (n is Actor or n is Car) and not n.is_queued_for_deletion()).size()


func _clean(what: String, base: int) -> void:
	await _ticks(20)
	_check(_things() == base and _r.active == null and not _r.dialog.visible and _p.controls_enabled, "%s: mundo limpio (%d de %d)" % [what, _things(), base])
	await _ticks(200)          # se puede volver a empezar


func _old() -> void:
	_put(Vector2(-200, 0))
	await _ticks(5)
	for id: String in ["a_pie_cartel", "en_auto_macro", "en_auto_shopping"]:
		var m := _def(id)
		_put(m.start_xz)
		await _ticks(5)
		if m.require_vehicle:
			_check(_r.active == null and _r.hud_text(Vector3.ZERO, 0.0).contains("auto"), id + ": a pie no arranca y avisa")
			_r.tick(0.0, Vector3(m.start_xz.x, 0, m.start_xz.y), true)
		_check(_r.active == m, id + ": arranca en su marcador")
		if m.require_vehicle:
			_put(m.target_xz)
			await _ticks(5)
			_check(_r.active == m, id + ": a pie no vale")
			_r.tick(0.0, Vector3(m.target_xz.x, 0, m.target_xz.y), true)
		else:
			_put(m.target_xz)
			await _ticks(5)
		_check(_r.active == null and _r.won.has(id), id + ": se gana al llegar")
		await _ticks(190)
	_put(_def("a_pie_cartel").start_xz)
	await _ticks(5)
	_r.knocked_out()
	_check(_r.active == null and _r.last_result.contains("K.O."), "quedar K.O. corta una misión vieja")
	_put(Vector2(-200, 0))
	await _ticks(200)
	_put(_def("a_pie_cartel").start_xz)
	await _ticks(5)
	_r.cancel()
	_check(_r.active == null, "una misión vieja se puede abandonar")
	_put(Vector2(-200, 0))
	await _ticks(200)


func _party_start(tag: String) -> void:
	var m := _def("cumple")
	_put(m.giver.xz + Vector2(-0.4, 1.2))
	await _until(func() -> bool: return _r.hint() != "", 4.0)
	_check(_r.hint() == "E: hablar con la Pocha", tag + ": la E habla con la Pocha")
	_press_e()
	await _ticks(2)
	_check(_r.active == m and _r.dialog.waiting() and not _p.controls_enabled, tag + ": arranca hablando")
	await _talk_through()
	_check(_r.active.steps[_r._step] is GoStep, tag + ": manda a entrar")


func _inside(tag: String) -> void:
	# entra caminando por la escalinata y la puerta
	_put(Vector2(243.6, 754.0))
	_rig.yaw = atan2(-(245.86 - 243.6), -(745.6 - 754.0))
	Input.action_press("move_forward")
	var got := await _until(func() -> bool: return _r.active and _r.active.steps[_r._step] is FightStep, 6.0)
	Input.action_release("move_forward")
	_check(got and _p.global_position.y > 0.6, tag + ": entra por la puerta (%s)" % _p.global_position)


func _party() -> void:
	var m := _def("cumple")
	var fight := m.steps[2] as FightStep
	_main.day.hour = 15.0
	_put(m.giver.xz + Vector2(0, 2))
	await _ticks(30)
	_check(_r.actor("pocha") == null and _r.hint() == "", "de día la Pocha no está")
	_main.day.hour = 22.0
	await _ticks(60)
	var base := _things()
	_check(base == 1, "de noche está la Pocha")
	await _party_start("cumple")
	await _look("cumple_pocha", Vector3(247.5, 1.8, 760.5), Vector3(243.8, 1.1, 755.5))
	await _inside("cumple")
	var a := _r.actor("tincho")
	var b := _r.actor("rulo")
	_check(await _until(func() -> bool: return a.health.ratio() < 1.0 and b.health.ratio() < 1.0, 12.0), "se pegan entre ellos (%.2f y %.2f)" % [a.health.ratio(), b.health.ratio()])
	await _ticks(300)
	_check(a.mode == Pedestrian.Mode.FIGHT and a.rival() == b and minf(a.health.ratio(), b.health.ratio()) > 0.55, "solos no se terminan la pelea")
	await _look("cumple_pelea", Vector3(248.6, 2.6, 747.4), Vector3(245.2, 1.6, 742.6))
	var folk: Pedestrians = _main.people
	for s in folk.net.seats:
		if s.is_free() and s.feet.distance_to(a.global_position) < 6.0 and folk.seated() < 12:
			folk.spawn_at(s.node).take_seat(s, true)
	await _ticks(5)
	var guests := folk.seated()
	_p.hit_landed.emit(a)
	a.take_hit(Hit.make(8.0, Vector3.FORWARD, 0.5, _p))
	await _ticks(10)
	_check(a.rival() == _p and b.rival() == _p, "le pegás a uno y los dos van con vos")
	_check(folk.seated() == guests, "los invitados sentados se quedan (%d)" % guests)
	_check(guests > 3, "había invitados sentados")
	_check(await _until(func() -> bool: return _p.health.ratio() < 1.0, 10.0), "te pegan de verdad")
	_p.health.revive()
	for who: Actor in [a, b]:
		for k in 30:
			if who.mode == Pedestrian.Mode.YIELD:
				break
			who.take_hit(Hit.make(14.0, _p.global_position.direction_to(who.global_position), 0.5, _p, k % 3 == 2))
			await _ticks(40)
			_p.health.revive()
		_check(who.mode == Pedestrian.Mode.YIELD and not who.health.is_dead(), who.display_name + " se rinde (%.0f %%)" % (who.health.ratio() * 100.0))
	var hp := a.health.hp
	a.take_hit(Hit.make(20.0, Vector3.FORWARD, 1.0, _p))
	_check(a.health.hp == hp, "al rendido no se le pega")
	await _ticks(90)
	var mid := (a.global_position + b.global_position) * 0.5
	_check(absf(a.global_position.y - 0.75) < 0.1 and absf(b.global_position.y - 0.75) < 0.1, "rendidos sobre el piso del salón (%s, %s)" % [a.global_position, b.global_position])
	await _look("cumple_rendidos", mid + Vector3(1.6, 1.5, 2.2), mid + Vector3.UP * 0.3)
	_check(await _until(func() -> bool: return _r.active.steps[_r._step] is TalkStep, 6.0), "queda avisarle a la Pocha")
	_put(m.giver.xz + Vector2(-0.4, 1.2))
	await _ticks(5)
	_press_e()
	await _talk_through()
	await _ticks(3)
	_check(_r.won.has("cumple"), "cumple ganado")
	await _clean("ganar", 1)

	# otra vez, y perder por K.O.
	await _party_start("repetir")
	await _inside("repetir")
	_check(fight._foes.size() == 2 and _things() == 6, "sin personajes duplicados (%d)" % _things())
	_p.take_hit(Hit.make(500.0, Vector3.ZERO, 0.0, null))
	await _ticks(5)
	_check(_r.active == null, "con K.O. se pierde")
	await _until(func() -> bool: return not _p.health.is_dead(), 6.0)
	_check(Vector2(_p.global_position.x, _p.global_position.z).distance_to(m.ko_xz) < 1.5, "te levantás afuera del salón")
	await _clean("perder", 1)

	# abandonar en cada paso
	for step in 4:
		await _start_at(step)
		_check(_r._step == step, "abandonar en el paso %d" % step)
		_r.cancel()
		await _clean("abandonar %d" % step, 1)
	await _party_start("irse")
	_put(Vector2(100, 700))
	await _ticks(5)
	_check(_r.active == null, "irse lejos la pierde")
	await _ticks(200)


func _start_at(step: int) -> void:
	var m := _def("cumple")
	_put(m.giver.xz + Vector2(-0.4, 1.2))
	await _until(func() -> bool: return _r.hint() != "", 4.0)
	_press_e()
	await _ticks(3)
	if step > 0:
		await _talk_through()
	if step > 1:
		_put(Vector2(245.86, 746.5), 0.85)
		await _ticks(5)
	if step > 2:
		for a in (m.steps[2] as FightStep)._foes:
			a.surrender()
		await _ticks(200)


## Maneja la moto del jugador con el mismo conductor que los rivales. `k` = qué tan rápido.
func _race(n: int, k: float) -> void:
	var m := _def("picada")
	var race := m.steps[2] as RaceStep
	_put(m.giver.xz + Vector2(0.9, 0.9))
	await _until(func() -> bool: return _r.hint() != "", 4.0)
	_check(_r.hint() == "E: hablar con el Chispa", "picada %d: la E habla con el Chispa" % n)
	if n == 1:
		await _look("picada_chispa", Vector3(28.0, 1.9, 146.5), Vector3(22.6, 0.9, 144.6))
	_press_e()
	await _talk_through()
	_check(_r.active == m and race.drivers.size() == 3, "picada %d: rivales en la largada" % n)
	var loan: Car
	for c in _r.get_children():
		if c is Car and (c as Car).ai == null and not c.is_in_group("mision"):
			loan = c
	_p.global_position = loan.global_position + loan.global_basis.x * 0.9
	await _ticks(5)
	_check(_main.call("_near_car") == loan, "picada %d: la 110 prestada está al alcance" % n)
	_press_e()
	await _ticks(2)
	_check(_main.driving and _main.car == loan, "picada %d: arriba de la prestada" % n)
	RaceDriver.set_on(loan, race.route, 28.0, race._slot(0).y)
	await _ticks(4)
	_check(race.phase == RaceStep.Phase.COUNT, "picada %d: cuenta regresiva" % n)
	await _ticks(20)
	await _look("picada_largada_%d" % n, Vector3(39.0, 2.6, 160.5), Vector3(30.0, 0.8, 149.0))
	_check(await _until(func() -> bool: return race.phase == RaceStep.Phase.RUN, 4.0), "picada %d: larga" % n)
	var me := RaceDriver.new()
	me.ride(loan, _main.traffic, race.route, race.player_s, race._slot(0).y)
	me.go()
	loan.driven = false
	loan.ai = me
	loan.crashed.disconnect(_main._on_crash)      # caerse se prueba aparte
	var t := 0.0
	var spread := 0.0
	while race.phase == RaceStep.Phase.RUN and t < 150.0 and _r.active:
		me.cruise = 19.0 * k
		await physics_frame
		t += 1.0 / 60.0
		for d in race.drivers:
			spread = maxf(spread, absf(d.s - race.player_s))
		if n == 1 and absf(t - 14.0) < 0.005:
			var h := race.route.heading(race.player_s)
			var c := loan.global_position
			await _look("picada_curso", c - Vector3(h.x, 0, h.y) * 9.0 + Vector3.UP * 3.5, c + Vector3(h.x, 0, h.y) * 14.0)
		if not _main.driving:
			loan.ai = null
			break
	_check(race.phase == RaceStep.Phase.OVER, "picada %d: llega a la meta en %.0f s, %d.º (separación máxima %.0f m, destrabes propios %d)" % [n, t, race.place, spread, me.rescues])
	await _until(func() -> bool: return race.arrived.size() == 3, 40.0)
	var helped := 0
	for d in race.drivers:
		helped += d.rescues
	_check(race.arrived.size() == 3, "picada %d: llegan los tres rivales %s (destrabes %d)" % [n, race.arrived, helped])
	if n == 1:
		await _ticks(120)
		var g := race.route.at(race.marks[-1] + 20.0)
		var h := race.route.heading(race.marks[-1])
		await _look("picada_meta", Vector3(g.x - h.x * 24, 4.0, g.y - h.y * 24), Vector3(g.x, 0.6, g.y))
	loan.ai = null
	loan.driven = true
	loan.crashed.connect(_main._on_crash)
	var first := race.place == 1
	await _talk_through()
	await _ticks(5)
	_check(_r.active == null and not _main.driving and _main.car == _main._first_car, "picada %d: termina y la prestada se devuelve" % n)
	_check(_r.won.has("picada") or not first, "picada %d: ganar cuenta sólo si llegás primero" % n)
	_check(_main.traffic.count == _traffic_n, "picada %d: el tránsito vuelve a lo normal" % n)
	_check(helped <= 1, "picada %d: los rivales no quedan trabados (destrabes %d)" % [n, helped])
	await _clean("picada %d" % n, 0)


var _traffic_n := 0


func _night_race() -> void:
	var m := _def("picada")
	var race := m.steps[2] as RaceStep
	_traffic_n = _main.traffic.count
	_r.wallet.add(100000)
	_main.day.hour = 23.5
	_put(m.giver.xz + Vector2(0.9, 0.9))
	await _ticks(200)
	await _race(1, 1.2)
	print("      recorrido: %.0f m, puntos cada %.0f m" % [race.marks[-1] - RaceStep.LINE, race.marks[1] - race.marks[0]])
	await _race(2, 0.7)
	await _race(3, 1.0)

	# abandonar en cada paso, y caerse sin perder
	for step in 3:
		_put(m.giver.xz + Vector2(0.9, 0.9))
		await _until(func() -> bool: return _r.hint() != "", 4.0)
		_press_e()
		await _ticks(2)
		if step > 0:
			await _talk_through()
		if step > 1:
			var loan := _r._made.back() as Car
			_main.car = loan
			_main.call("_set_driving", true)
			RaceDriver.set_on(loan, race.route, 28.0, race._slot(0).y)
			await _until(func() -> bool: return race.phase == RaceStep.Phase.RUN, 5.0)
			await _ticks(60)
			loan.crash(9.0, loan.global_position)
			await _ticks(5)
			_check(not _main.driving and _r.active == m, "caerse de la moto no la pierde")
			await _ticks(200)
			_p.take_hit(Hit.make(500.0, Vector3.ZERO, 0.0, null))
			await _ticks(5)
			await _until(func() -> bool: return not _p.health.is_dead(), 6.0)
			await _ticks(3)
			_check(_r.active == m and loan.gap_to(_p.global_position) < 1.8, "después de un K.O. sigue, con la moto al lado (a %.1f m)" % loan.gap_to(_p.global_position))
			_put(Vector2(-200, 0))
			await _ticks(60 * 5)
			_check(_r.active == m, "lejos del recorrido, avisa")
			_put(race.route.at(60.0))
			await _ticks(10)
		_check(_r._step == step, "abandonar en el paso %d" % step)
		_r.cancel()
		await _clean("abandonar la picada en %d" % step, 2)       # el Chispa y su moto
		_check(_main.traffic.count == _traffic_n, "el tránsito vuelve a lo normal")


func _run() -> void:
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(_main)
	_r = _main.get("missions")
	_p = _main.get("player")
	_rig = _main.get("rig")
	_rig.set_process_unhandled_input(false)
	(_main.get("day") as DayNight).minute_s = 0.0
	_put(Vector2(-200, 0))              # donde aparece arranca sola la del cartel
	await _ticks(20)
	_r.cancel()
	await _ticks(200)
	if _only in ["", "viejas"]:
		await _old()
	if _only in ["", "cumple"]:
		await _party()
	if _only in ["", "picada"]:
		await _night_race()
	print("Fallas: %d" % _fails)
	quit(1 if _fails else 0)
