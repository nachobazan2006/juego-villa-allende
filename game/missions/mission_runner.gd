class_name MissionRunner
extends Node3D
## Carga las misiones de la zona (res://missions/defs/*.tres), muestra marcadores y controla el estado.
## Las que no tienen pasos son "ir de A a B"; las otras se dan hablando y avanzan con MissionStep.

signal status_changed(text: String)     ## cartel grande y corto (cuenta regresiva, puesto)
signal started
signal finished(ok: bool)
signal car_leaving(car: Car)            ## se va a borrar un vehículo de la misión: soltarlo antes

const TALK_M := 2.0
const GIVER_NEAR := 110.0               ## m a los que aparece quien da la misión
const GIVER_GONE := 135.0

var missions: Array[MissionDef] = []
var active: MissionDef
var elapsed := 0.0
var last_result := ""
var won: Dictionary = {}                ## id -> true
# lo que las misiones necesitan del juego (lo pone main.gd)
var player: Player
var people: Pedestrians
var traffic: Traffic
var day: DayNight
var dialog: DialogBox
var rig: CameraRig
var wallet := Wallet.new()
var best: Dictionary = {}               ## id -> mejor tiempo, en segundos
var car: Car                            ## el que maneja el jugador (null = a pie)
var at := Vector2.ZERO                  ## dónde está el jugador o su auto
var job_at := Vector2.INF               ## destino del trabajo en curso (Jobs), para el mapa
var _marks: Dictionary = {}             ## MissionDef -> marcador amarillo
var _givers: Dictionary = {}            ## MissionDef -> Array[Node] (quien la da y su moto)
var _target_marker: Node3D
var _cooldown := 0.0
var _step := -1
var _made: Array[Node] = []             ## creado por la misión en curso
var _undo: Array[Callable] = []
var _tries: Dictionary = {}
var _hidden := false
var _respawn := Vector3.INF
var _still := Vector2.INF               ## donde apareció: hasta que no se aleje, no arranca nada solo
var _extra := 0                         ## lo que la charla le sumó o restó a la paga
var _queued := ""                       ## misión que empieza sola cuando termine la charla


func setup(zone_id: String) -> void:
	for f in DirAccess.get_files_at("res://missions/defs"):
		var path := "res://missions/defs/" + f.trim_suffix(".remap")
		if not path.ends_with(".tres") and not path.ends_with(".res"):
			continue
		var m := load(path) as MissionDef
		if m != null and m.zone == zone_id:
			m.id = path.get_file().get_basename()
			missions.append(m)
	for m in missions:
		var mk := Mark.make(GameMap.START, 1.2 if m.giver == null else 0.0)
		mk.position = _pos(m.start_xz) if m.giver == null else m.giver.place() + Vector3.UP * 2.25
		add_child(mk)
		_marks[m] = mk
	_target_marker = Mark.make(GameMap.GOAL, 1.6)
	_target_marker.visible = false
	add_child(_target_marker)


var _on_foot := false      ## parado a pie en el marcador de una misión de auto


func connect_world(p: Player, folk: Pedestrians, t: Traffic, d: DayNight, box: DialogBox, camera: CameraRig) -> void:
	player = p
	people = folk
	traffic = t
	day = d
	dialog = box
	rig = camera
	box.judge = _judge
	box.act = _act
	box.line_shown.connect(_on_line)


func _pos(xz: Vector2) -> Vector3:
	return Vector3(xz.x, Terrain.height_at(xz.x, xz.y), xz.y)


## ¿Se puede empezar ahora? Por horario, misiones previas y porque la zona tenga con qué.
func available(m: MissionDef) -> bool:
	if m.steps.is_empty():
		return true
	if player == null or traffic == null or dialog == null or not m.open_at(day.hour):
		return false
	return m.requires.all(func(id: String) -> bool: return won.has(id))


## Llamar cada cuadro con la posición del jugador (o del auto) y si va manejando.
func tick(delta: float, pos: Vector3, driving: bool) -> void:
	_cooldown = maxf(0.0, _cooldown - delta)
	at = Vector2(pos.x, pos.z)
	_update_givers()
	if active == null:
		if _queued != "" and not dialog.visible:
			var next := _queued
			_queued = ""
			for m in missions:
				if m.id == next and available(m):
					_begin(m)
			return
		if _cooldown > 0.0:
			return
		if _still != Vector2.INF:
			if at.distance_to(_still) < 5.0:
				return
			_still = Vector2.INF
		_on_foot = false
		for m in missions:
			if m.steps.is_empty() and at.distance_to(m.start_xz) < 3.0:
				if m.require_vehicle and not driving:      # a pie no arranca: avisa que hace falta un auto
					_on_foot = true
					last_result = ""
					return
				_begin(m)
				return
		return
	elapsed += delta
	if not active.steps.is_empty():
		_tick_step(delta)
		return
	if at.distance_to(active.target_xz) < active.radius:
		if active.require_vehicle and not driving:
			return
		record(elapsed)
		_finish("¡Llegaste! %s en %.1f s" % [active.target_label, elapsed], true)
	elif elapsed > active.time_limit:
		_finish("Se acabó el tiempo. Volvé al marcador amarillo para reintentar.", false)


func _tick_step(delta: float) -> void:
	if active.leash > 0.0 and at.distance_to(active.start()) > active.leash:
		_finish("Te fuiste. Para reintentar, volvé a hablar con %s." % active.giver.called, false)
		return
	var st := active.steps[_step]
	var n := next_step()
	if n is FightStep:
		(n as FightStep).brawl(self)
	match st.tick(self, delta):
		MissionStep.DONE:
			_go_to(_step + 1)
		MissionStep.FAILED:
			_finish(st.fail_text, false)
	if active:
		var o := active.steps[_step].objective(self)
		_target_marker.visible = o != Vector2.INF and not active.steps[_step] is FightStep and not active.steps[_step] is TalkStep
		if o != Vector2.INF:
			_target_marker.position = _pos(o)


func _go_to(i: int) -> void:
	if i >= active.steps.size():
		_finish("Misión cumplida: %s" % active.title, true)
		return
	_step = i
	if i + 1 < active.steps.size():
		active.steps[i + 1].prepare(self)
	active.steps[i].begin(self)


func next_step() -> MissionStep:
	return active.steps[_step + 1] if active and _step + 1 < active.steps.size() else null


func _begin(m: MissionDef) -> void:
	active = m
	elapsed = 0.0
	last_result = ""
	_respawn = Vector3.INF
	_hidden = false
	_extra = 0
	for mk: Node3D in _marks.values():
		mk.visible = false
	started.emit()
	if m.steps.is_empty():
		_target_marker.position = _pos(m.target_xz)
		_target_marker.visible = true
		return
	_tries[m] = tries(m) + 1
	m.steps[0].prepare(self)
	_go_to(0)


func _finish(text: String, ok: bool) -> void:
	last_result = text
	if ok:
		won[active.id] = true
		if active.pay != "":
			wallet.add(Wallet.price(active.pay) + _extra)
	active = null
	_step = -1
	_hidden = false
	_cooldown = 3.0
	_target_marker.visible = false
	for m: MissionDef in _marks:
		(_marks[m] as Node3D).visible = m.giver == null
	_clean()
	finished.emit(ok)


## Deja el mundo como estaba: lo creado desaparece y lo cambiado vuelve atrás.
func _clean() -> void:
	if dialog and dialog.visible:
		dialog.close()
	_free_player()
	for f in _undo:
		f.call()
	_undo.clear()
	for n in _made:
		_remove(n)
	_made.clear()


func _remove(n: Node) -> void:
	if not is_instance_valid(n):
		return
	if n is Car:
		car_leaving.emit(n)
	n.remove_from_group("cars")
	n.queue_free()


## Abandona la misión en curso (tecla X).
func cancel() -> void:
	if active:
		_finish("Dejaste la misión: %s." % active.title, false)


## El jugador quedó K.O.
func knocked_out() -> void:
	if active == null:
		return
	if active.steps.is_empty():
		_finish("Quedaste K.O. Volvé al marcador amarillo para reintentar.", false)
		return
	if active.steps[_step].knocked_out(self):
		_respawn = _pos(active.ko_xz) + Vector3.UP * 0.1 if active.ko_xz != Vector2.INF else Vector3.INF
		_finish("Quedaste K.O. Para reintentar, volvé a hablar con %s." % active.giver.called, false)


## El jugador acaba de aparecer ahí.
func settle(p: Vector3) -> void:
	_still = Vector2(p.x, p.z)


## Dónde se levanta después de un K.O.
func respawn_spot(usual: Vector3) -> Vector3:
	var p := _respawn
	_respawn = Vector3.INF
	if active and not active.steps.is_empty():
		p = active.steps[_step].respawn(self)
	return p if p != Vector3.INF else usual


# ---- lo que usan los pasos

func tries(m: MissionDef) -> int:
	return _tries.get(m, 0)


func undo(f: Callable) -> void:
	_undo.append(f)


func cast(s: ActorSpot) -> Actor:
	var a := Actor.from_spot(s)
	add_child(a)
	_made.append(a)
	return a


## Suma un personaje armado aparte: se borra con la misión.
func adopt(a: Actor) -> void:
	add_child(a)
	_made.append(a)


## Saca algo antes de que termine.
func discard(n: Node) -> void:
	_made.erase(n)
	_remove(n)


## Moto o auto de la misión, sin conductor.
func vehicle(def: CarDef, paint: Color) -> Car:
	var c := Car.new()
	c.def = def
	c.paint = paint
	add_child(c)
	c.touched = true
	_made.append(c)
	return c


func say(file: String, part: String, done: Callable) -> void:
	if car == null:
		player.controls_enabled = false
	dialog.open(file, part, func() -> void:
		_free_player()
		done.call())


func shout(file: String, part: String) -> void:
	dialog.shout(file, part)


func _free_player() -> void:
	if rig:
		rig.closeup = null
	if player:
		player.face = Vector3.INF
		player.body().gaze = Vector3.INF
		if player.visible:
			player.controls_enabled = true


## Cada línea: quien habla mueve las manos, los dos se miran y la cámara se arrima.
func _on_line(l: Dictionary) -> void:
	var who: Actor = null
	for a in _actors():
		if a.display_name == str(l.get("quien", "")):
			who = a
	if who == null:
		return
	who.body().gesture(str(l.get("gesto", ["manos", "manos2", "manos3"].pick_random())), clampf(str(l["texto"]).length() / 26.0, 1.2, 3.6))
	if dialog.waiting() and car == null and player.global_position.distance_to(who.global_position) < 5.0:
		player.face = who.global_position
		player.body().gaze = who.global_position
		who.stare(player.global_position, 6.0)
		rig.closeup = who


## ¿Se cumplen las condiciones de una línea? (ver dialogs/LEEME.md)
func _judge(c: Dictionary) -> bool:
	for k: String in c:
		var ok := true
		match k:
			"hecha": ok = won.has(c[k])
			"no_hecha": ok = not won.has(c[k])
			"plata": ok = wallet.balance >= _money(c[k])
			"sin_plata": ok = wallet.balance < _money(c[k])
			"hora":
				var a := float(c[k][0])
				var b := float(c[k][1])
				ok = day.hour >= a and day.hour < b if a < b else day.hour >= a or day.hour < b
			_: push_error("Condición desconocida en un diálogo: " + k)
		if not ok:
			return false
	return true


func _act(e: Dictionary) -> void:
	for k: String in e:
		match k:
			"dar": wallet.add(_money(e[k]))
			"cobrar": wallet.spend(mini(_money(e[k]), wallet.balance))
			"extra": _extra += _money(e[k])
			"mision": _queued = str(e[k])
			"marca": won[str(e[k])] = true            # algo que el barrio recuerda; se guarda con la partida
			"borrar_marca": won.erase(str(e[k]))
			"cancelar":
				if active:
					_finish(str(e[k]), false)
				else:
					dialog.close()
			_: push_error("Efecto desconocido en un diálogo: " + k)


func _money(v: Variant) -> int:
	return Wallet.price(v) if v is String else int(v)


## Anota el tiempo si es el mejor de esta misión.
func record(seconds: float) -> void:
	if active and seconds < float(best.get(active.id, INF)):
		best[active.id] = snappedf(seconds, 0.1)


func actor(id: String) -> Actor:
	for a in _actors():
		if a.spot.id == id:
			return a
	return null


func _actors() -> Array[Actor]:
	var out: Array[Actor] = []
	for n in get_children():
		if n is Actor and not n.is_queued_for_deletion():
			out.append(n)
	return out


## Quien dio la misión se va mientras dura (corre la picada, por ejemplo).
func hide_giver() -> void:
	_hidden = true
	_drop_giver(active)


func _drop_giver(m: MissionDef) -> void:
	for n: Node in _givers.get(m, []):
		_remove(n)
	_givers.erase(m)


## Quien da cada misión aparece a su hora y sólo si el jugador anda cerca.
func _update_givers() -> void:
	for m in missions:
		if m.giver == null:
			continue
		var d := at.distance_to(m.giver.xz)
		var on := _givers.has(m)
		if active == m:
			continue
		var open := active == null and available(m)
		(_marks[m] as Node3D).visible = open and on
		if on and (not available(m) or d > GIVER_GONE):
			_drop_giver(m)
		elif not on and open and d < GIVER_NEAR:
			var list: Array[Node] = []
			var a := Actor.from_spot(m.giver)
			add_child(a)
			list.append(a)
			if m.giver.bike:
				var c := Car.new()
				c.def = m.giver.bike
				c.paint = Color(0.62, 0.07, 0.08)
				c.parked = true
				add_child(c)
				c.add_to_group("mision")
				var side := Vector3(cos(a.rotation.y), 0.0, -sin(a.rotation.y))
				c.position = m.giver.place() + side * 1.1
				c.rotation.y = a.rotation.y + 0.35
				list.append(c)
			_givers[m] = list


# ---- tecla E

## Con quién se puede hablar ahora mismo.
func _listener() -> Actor:
	if player == null or car != null or player.health.is_dead():
		return null
	var best: Actor = null
	var bd := TALK_M
	for a in _actors():
		var d := a.global_position.distance_to(player.global_position)
		if d >= bd:
			continue
		var useful := false
		if active == null:
			useful = _cooldown <= 0.0 and _mission_of(a) != null
		elif not active.steps.is_empty():
			useful = active.steps[_step].talks_to() == a.spot.id
		if useful:
			best = a
			bd = d
	return best


func _mission_of(a: Actor) -> MissionDef:
	for m: MissionDef in _givers:
		if a in _givers[m]:
			return m
	return null


## Qué haría la E ("" = nada de misiones: queda para el auto).
func hint() -> String:
	if dialog and dialog.waiting():
		return "W/S: elegir · E: contestar" if dialog.choosing() else "E: seguir"
	var a := _listener()
	return "E: hablar con %s" % a.spot.called if a else ""


## La E, antes que el auto. true = la usó.
func interact() -> bool:
	if dialog and dialog.waiting():
		dialog.advance()
		return true
	var a := _listener()
	if a == null:
		return false
	if active:
		return active.steps[_step].talk(self, a)
	_begin(_mission_of(a))
	return true


# ---- HUD y mapa

## [lugar, ¿es el objetivo?] de lo que hay que marcar.
func map_marks() -> Array:
	if active:
		var o := active.target_xz if active.steps.is_empty() else active.steps[_step].objective(self)
		return [[o, true]] if o != Vector2.INF else []
	if job_at != Vector2.INF:
		return [[job_at, true]]
	return missions.filter(available).map(func(m: MissionDef) -> Array: return [m.start(), false])


func _arrow(to: Vector2, cam_yaw: float) -> String:
	var ang := wrapf(atan2(-to.x, -to.y) - cam_yaw, -PI, PI)
	return ["↑", "↖", "←", "↙", "↓", "↘", "→", "↗"][wrapi(roundi(ang / (TAU / 8.0)), 0, 8)]


## Texto para el HUD. 'cam_yaw' para la flecha relativa a la cámara.
func hud_text(pos: Vector3, cam_yaw: float) -> String:
	if active == null:
		if _on_foot:
			return "Para esta misión necesitás un auto o una moto."
		if last_result != "":
			return last_result
		return "Misiones: buscá las marcas amarillas (%d)." % missions.filter(available).size()
	if not active.steps.is_empty():
		var st := active.steps[_step]
		var o := st.objective(self)
		var way := ""
		if o != Vector2.INF:
			var d := o - Vector2(pos.x, pos.z)
			way = "  %s  %.0f m" % [_arrow(d, cam_yaw), d.length()]
		return "%s   (X: abandonar)\n%s%s" % [active.title, st.hud(self), way]
	var to := active.target_xz - Vector2(pos.x, pos.z)
	var need := " (en auto)" if active.require_vehicle else ""
	return "%s%s   (X: abandonar)\n%s  %s  %.0f m   ⏱ %.1f / %.0f s" % [active.title, need, active.description, _arrow(to, cam_yaw),
		to.length(), elapsed, active.time_limit]
