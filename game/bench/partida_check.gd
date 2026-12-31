extends SceneTree
## Prueba de diálogos, plata, frases sueltas y guardado sobre el juego real:
##   Godot --headless --fixed-fps 60 --path game --script res://bench/partida_check.gd
## `-- --solo=charla|plata|guardado` corre una parte. Con ventana y `--shots=C:/ruta` guarda capturas.
## Usa su propio archivo: no toca la partida del jugador. Sale con código 1 si algo falla.

var _main: Node
var _fails := 0
var _shots := ""
var _only := ""
var _r: MissionRunner
var _p: Player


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


func _until(f: Callable, seconds: float) -> bool:
	for i in int(seconds * 60.0):
		if f.call():
			return true
		await physics_frame
	return f.call()


## Captura de lo que ve el jugador.
func _shot(file: String) -> void:
	if _shots == "":
		return
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(_shots.path_join(file + ".jpg"))


func _press(action: String) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = true
	_main.call("_unhandled_input", ev)


func _put(at: Vector3) -> void:
	_p.global_position = at
	_p.velocity = Vector3.ZERO
	(_main.get("streamer") as CellStreamer).load_sync(at)


func _load() -> void:
	if _main:
		_main.queue_free()
		await _ticks(5)
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(_main)
	_r = _main.get("missions")
	_p = _main.get("player")
	(_main.get("day") as DayNight).minute_s = 0.0
	(_main.get("rig") as CameraRig).set_process_unhandled_input(false)


func _away() -> void:
	_put(Vector3(-200, 0.2, 0))              # donde aparece arranca sola la del cartel
	await _ticks(10)
	_r.cancel()
	await _ticks(200)


func _talk_to(id: String, off: Vector2) -> void:
	for m in _r.missions:
		if m.id == id:
			_put(Vector3(m.giver.xz.x + off.x, 0.2, m.giver.xz.y + off.y))
	await _until(func() -> bool: return _r.hint() != "", 5.0)
	_press("interact")
	await _ticks(2)


## Aprieta E hasta que haya respuestas o se termine.
func _to_choice() -> void:
	for i in 60:
		if not _r.dialog.waiting() or _r.dialog.choosing():
			return
		_press("interact")
		await _ticks(1)


func _choose(text: String) -> bool:
	for i in _r.dialog._choices.size():
		if str(_r.dialog._choices[_r.dialog._pick]["texto"]).contains(text):
			_press("interact")
			await _ticks(1)
			return true
		_press("move_back")
		await _ticks(1)
	return false


func _chat() -> void:
	var box := _r.dialog
	_main.day.hour = 23.5
	await _talk_to("picada", Vector2(1.3, 0.9))
	_check(box.waiting() and box.typing(), "el texto aparece de a poco")
	await _ticks(50)
	var chispa := _r.actor("chispa")
	var to := chispa.global_position - _p.global_position
	_check((-_p.global_basis.z).dot(Vector3(to.x, 0, to.z).normalized()) > 0.9, "el jugador mira al que le habla")
	_check(_main.rig._close_k > 0.5 and chispa.body()._gest_t > 0.0, "la cámara se arrima y el Chispa mueve las manos")
	await _shot("charla")
	var before := _p.global_position
	Input.action_press("move_forward")
	await _ticks(30)
	Input.action_release("move_forward")
	_check(_p.global_position.distance_to(before) < 0.1, "mientras habla no se mueve")
	if box.typing():
		_press("interact")
		_check(not box.typing() and box._i == 0, "E completa el texto sin pasar de línea")
	_press("interact")
	await _ticks(1)
	_check(box._i == 1, "otra E pasa a la siguiente")
	await _to_choice()
	_check(box.choosing() and box._choices.size() == 2, "con plata: dos respuestas")
	_check(box._text.text.contains(Wallet.text(Wallet.price("picada_inscripcion"))) and box._text.text.contains(Wallet.text(Wallet.price("picada_premio"))), "los montos salen de la configuración")
	await _ticks(50)
	await _shot("respuestas")
	_check(await _choose("Hoy no"), "W/S elige")
	await _to_choice()
	await _ticks(5)
	_check(_r.active == null and not box.visible and _p.controls_enabled and _main.wallet.balance == Wallet.price("inicial"), "decir que no la deja sin costo")
	await _ticks(200)
	_main.wallet.spend(4000)
	await _talk_to("picada", Vector2(1.3, 0.9))
	await _to_choice()
	_check(str(box._choices[0]["texto"]).contains("No me alcanza"), "sin plata cambia la respuesta")
	_press("interact")
	await _to_choice()
	await _ticks(200)
	_check(_r.active == null, "sin plata no se corre")
	_r._act({"mision": "picada"})
	await _ticks(5)
	_check(_r.active != null and _r.active.id == "picada", "un diálogo puede empezar una misión")
	_r.cancel()
	_check(_r._judge({"hora": [21, 4], "sin_plata": "picada_inscripcion", "no_hecha": "cumple"}) and not _r._judge({"hecha": "cumple"}), "condiciones")

	# cada parte de cada archivo se puede leer y lo que nombra existe
	for f: String in ["cumple", "picada"]:
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://dialogs/%s.json" % f))
		for part: String in d:
			for l: Dictionary in DialogBox.load_part(f, part):
				var ok := not DialogBox.fill(l["texto"]).contains("{")
				for o: Dictionary in l.get("opciones", []):
					ok = ok and d.has(o.get("ir", part)) and DialogBox.fill(o["texto"]).length() < 60
				_check(ok, "diálogo %s/%s" % [f, part])

	# gestos, y frases sueltas
	var folk: Pedestrians = _main.people
	folk.enabled = false
	_put(Vector3(-200, 0.2, 0))
	await _ticks(10)
	var barks: Barks = _main.barks
	var said: Array[String] = []
	var most := 0
	for i in 60:
		if folk.get_child_count() < 4:
			folk.spawn_at(folk.net.nearest(Vector2(-200, 0)))
		for k: String in barks._cool:
			barks._cool[k] = 0.0
		if barks.say(["choque", "bocina", "empujon", "pelea", "pasar"][i % 2], folk.get_child(i % folk.get_child_count())):
			if barks.last in said.slice(-5):
				_check(false, "frase repetida: " + barks.last)
			said.append(barks.last)
		most = maxi(most, barks.count())
		await _ticks(40)
	_check(said.size() > 15 and most == 2, "frases sueltas: %d dichas, %d a la vez como máximo" % [said.size(), most])
	await _until(func() -> bool: return barks.count() == 0, 8.0)
	_check(barks.count() == 0, "los globitos se van")
	for p in folk.get_children():
		p.queue_free()
	await _ticks(3)
	for k: String in barks._cool:
		barks._cool[k] = 0.0
	var who := folk.spawn_at(folk.net.nearest(Vector2(-200, 0)))
	who.global_position = _p.global_position + Vector3(0, 0, -1.6)
	who.held = true
	_main.rig.yaw = 0.0
	Input.action_press("move_forward")
	var pushed := await _until(func() -> bool: return barks.count() > 0, 3.0)
	Input.action_release("move_forward")
	_check(pushed, "si lo llevás por delante, se queja: " + barks.last)
	await _ticks(20)
	await _shot("globito")
	for k: String in barks._cool:
		barks._cool[k] = 0.0
	await _until(func() -> bool: return barks.count() == 0, 6.0)
	_main.car.global_position = _p.global_position + Vector3(3, 0, 3)
	_main.call("_set_driving", true)
	_press("horn")
	_check(barks.count() == 1, "la bocina también: " + barks.last)
	_main.call("_set_driving", false)


func _money() -> void:
	var w: Wallet = _main.wallet
	var ini := Wallet.price("inicial")
	var picada := Wallet.price("picada_inscripcion")
	var burger := Wallet.price("comida")
	_check(w.balance == ini and _main.hud.panel.balance == Wallet.text(ini), "arranca con lo inicial (%s)" % Wallet.text(ini))
	_check(not w.spend(ini + 1) and w.balance == ini, "no se puede gastar de más")
	_check(not w.spend(-10) and Wallet.text(1234567) == "$1.234.567", "montos")
	_p.take_hit(Hit.make(500.0, Vector3.ZERO, 0.0, null))
	await _ticks(3)
	_check(w.balance == ini - ini / 10 and _main.hud._diff_label.text == "-" + Wallet.text(ini / 10), "K.O.: se pierde el 10 %")
	await _until(func() -> bool: return not _p.health.is_dead(), 6.0)
	w.add(2000000)
	_check(w.ko_loss() == Wallet.price("ko_tope"), "con tope")
	w.spend(w.balance)
	_p.take_hit(Hit.make(500.0, Vector3.ZERO, 0.0, null))
	await _ticks(3)
	_check(w.balance == 0, "sin plata no queda en rojo")
	await _until(func() -> bool: return not _p.health.is_dead(), 6.0)

	# Hoppiness: entra caminando desde la vereda
	_put(Vector3(39.72, 0.3, -69.94))
	await _ticks(20)
	var goal: Vector3 = _main.COUNTER
	_main.rig.yaw = atan2(-(goal.x - 39.72), -(goal.z + 69.94))
	Input.action_press("move_forward")
	var got := await _until(func() -> bool: return _main.places.hint(_p) != "", 6.0)
	Input.action_release("move_forward")
	_check(got, "se llega caminando al mostrador (%s)" % _p.global_position)
	await _ticks(20)
	await _shot("hoppiness")
	_p.health.apply(Hit.make(60.0, Vector3.ZERO, 0.0, null))
	_press("interact")
	_check(_p.health.ratio() < 0.5 and w.balance == 0, "sin plata no hay hamburguesa")
	w.add(burger + 500)
	_press("interact")
	_check(_p.health.ratio() == 1.0 and w.balance == 500, "comer cura y cuesta %s" % Wallet.text(burger))
	w.add(picada)
	_press("interact")
	_check(w.balance == 500 + picada, "sano no se gasta")

	# la paga del cumple según la respuesta, y la inscripción
	_main.day.hour = 22.0
	for c: Array in [["Un placer", 0], ["extra", 3000], ["torta", -13000]]:
		await _ticks(200)
		await _talk_to("cumple", Vector2(-0.4, 1.2))
		await _to_choice()
		_r._go_to(3)
		await _ticks(2)
		_press("interact")
		await _to_choice()
		var had := w.balance
		if not _r.dialog.choosing():
			print("      sin respuestas: %s, %d, activa=%s paso=%d pista=%s jugador=%s vida=%.0f" % [_r.last_result, _main.wallet.balance, _r.active, _r._step, _r.hint(), _p.global_position, _p.health.hp])
		_check(await _choose(c[0]), "respuesta: " + c[0])
		await _to_choice()
		await _ticks(5)
		_check(_r.active == null and w.balance - had == Wallet.price("cumple") + int(c[1]), "la Pocha paga %s" % Wallet.text(w.balance - had))
	_main.day.hour = 23.5
	await _ticks(200)
	await _talk_to("picada", Vector2(1.3, 0.9))
	await _to_choice()
	await _choose("De una")
	await _to_choice()
	await _ticks(2)
	var race := _r.active.steps[2] as RaceStep
	var had2 := w.balance
	_main.car = _r._made.back()
	_main.call("_set_driving", true)
	RaceDriver.set_on(_main.car, race.route, 28.0, race._slot(0).y)
	await _ticks(5)
	_check(had2 - w.balance == Wallet.price("picada_inscripcion") and race.phase == RaceStep.Phase.COUNT, "la inscripción se cobra en la largada")
	race.phase = RaceStep.Phase.RUN
	race._time = 61.0
	race.next_mark = race.marks.size() - 1
	race._arrive(_r)
	await _to_choice()
	await _ticks(5)
	_check(_r.active == null and w.balance == had2 + Wallet.price("picada_premio") - Wallet.price("picada_inscripcion") and _r.best["picada"] == 61.0, "el primero cobra el premio y queda el tiempo")


func _disk() -> void:
	for f: String in ["", ".tmp", ".bak"]:
		DirAccess.remove_absolute(SaveGame.path + f)
	_check(SaveGame.read()["state"] == SaveGame.NONE, "sin partida")
	_main.saves = true
	_main.wallet.add(12345)
	_r.won["cumple"] = true
	_r.best["picada"] = 58.3
	_main.day.hour = 22.25
	_p.health.hp = 40.0
	var home := Vector3(_main.HOME.x, 0, _main.HOME.y)
	home.y = Terrain.height_at(home.x, home.z)
	_put(Vector3(244.0, 0.2, 757.0))
	await _ticks(30)
	var was := _p.global_position
	_main.notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	_check(SaveGame.read()["state"] == SaveGame.FINE, "al cerrar la ventana, guarda")

	await _load()
	_main.saves = true
	_main.call("_show_menu")
	var menu: StreetMenu = _main.menu
	await _ticks(40)
	await _shot("menu")
	_check(menu.is_open() and menu.items[0] == "Seguir" and menu.items.size() == 5 and not _p.controls_enabled, "el menú ofrece seguir")
	_main.notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	_check(int(SaveGame.read()["data"]["plata"]) == Wallet.price("inicial") + 12345, "cerrar desde el menú no pisa la partida")
	menu.show_page("controles", 6)
	await _ticks(30)
	await _shot("menu_controles")
	menu.show_page("inicio")
	menu.accept()
	await _ticks(10)
	_check(not menu.is_open() and _p.controls_enabled and _main.wallet.balance == Wallet.price("inicial") + 12345 and absf(_main.day.hour - 22.25) < 0.01, "sigue con la misma plata y hora (%s, %s)" % [Wallet.text(_main.wallet.balance), _main.day.clock()])
	_check(_r.won.has("cumple") and _r.best["picada"] == 58.3 and _p.health.hp < 45.0, "misiones, tiempos y vida")
	_check(_p.global_position.distance_to(was) < 0.5, "en el mismo lugar (%s)" % _p.global_position)

	# en medio de una misión no guarda; al terminar, sí
	await _away()
	var old := FileAccess.get_file_as_string(SaveGame.path)
	_main.day.hour = 22.0
	await _talk_to("cumple", Vector2(-0.4, 1.2))
	_main.wallet.add(1)
	_main.notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	_check(_r.active != null and FileAccess.get_file_as_string(SaveGame.path) == old, "en medio de una misión no se guarda")
	# pausa en medio de la charla: al volver, sigue hablando
	_press("toggle_mouse")
	await _ticks(40)
	await _shot("menu_pausa")
	_check(paused and menu.page == "pausa" and menu.items[0] == "Seguir", "Esc pausa")
	menu.index = 3
	menu.accept()
	_check(menu.page == "irse", "ir al inicio en medio de una misión pide confirmación")
	menu.accept()
	menu.accept()
	await _ticks(3)
	_check(not paused and _r.dialog.waiting() and not _p.controls_enabled and _main.hud.visible, "al seguir, la charla continúa")
	_r.cancel()
	await _ticks(3)
	_check(int(SaveGame.read()["data"]["plata"]) == _main.wallet.balance, "al terminarla, guarda sola")

	# dormir en casa
	_put(home + Vector3(0.5, 0.2, 0.5))
	_p.health.hp = 30.0
	await _ticks(20)
	_check(_main.places.hint(_p) == "E: dormir y guardar", "en casa se puede dormir")
	_main.rig.yaw = -1.92             # de frente a la casa
	await _ticks(60)
	await _shot("casa")
	_press("interact")
	await _ticks(150)
	var d: Dictionary = SaveGame.read()["data"]
	_check(absf(_main.day.hour - 8.0) < 0.01 and _p.health.ratio() == 1.0 and absf(float(d["hora"]) - 8.0) < 0.01 and _p.controls_enabled, "dormir: 8 de la mañana, curado y guardado")

	# archivo dañado: avisa, no lo borra y deja empezar
	var f := FileAccess.open(SaveGame.path, FileAccess.WRITE)
	f.store_string("{\"version\": 1, \"plata\": 9")
	f.close()
	_check(SaveGame.read()["state"] == SaveGame.BROKEN, "se da cuenta de que está dañado")
	await _load()
	_main.saves = true
	_main.call("_show_menu")
	menu = _main.menu
	_check(menu.items[0] == "Jugar" and menu._note.text.contains("dañada"), "avisa y ofrece empezar de nuevo")
	menu.accept()
	await _ticks(5)
	var kept := Array(DirAccess.get_files_at("user://")).filter(func(n: String) -> bool: return n.begins_with("prueba_partida_rota_"))
	_check(kept.size() == 1 and FileAccess.get_file_as_string("user://" + kept[0]).ends_with("9"), "el dañado queda aparte")
	_check(int(SaveGame.read()["data"].get("plata", -1)) == Wallet.price("inicial"), "partida nueva guardada")

	# con partida, empezar de nuevo pide confirmación
	_main.call("_show_menu")
	menu.index = 1
	menu.accept()
	_check(menu.page == "otra" and menu.items[0] == "No, volver", "partida nueva pide confirmación")
	menu.accept()
	_check(menu.page == "inicio", "y se puede volver atrás")
	for n: String in kept:
		DirAccess.remove_absolute("user://" + n)
	for x: String in ["", ".tmp", ".bak"]:
		DirAccess.remove_absolute(SaveGame.path + x)


func _run() -> void:
	SaveGame.path = "user://prueba_partida.json"
	await _load()
	await _ticks(60)
	_check(_r.active == null, "al aparecer no arranca ninguna misión sola")
	_check(not _main.saves and _main._playing, "en las pruebas no guarda ni muestra el menú")
	await _away()
	if _only in ["", "charla"]:
		await _chat()
	if _only == "":
		await _load()
		await _away()
	if _only in ["", "plata"]:
		await _money()
	if _only == "":
		await _load()
		await _away()
	if _only in ["", "guardado"]:
		await _disk()
	print("Fallas: %d" % _fails)
	quit(1 if _fails else 0)
