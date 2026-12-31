class_name Police
extends Node3D
## Búsqueda de tres niveles: denuncia, patrulleros que persiguen, policías que bajan, escape y detención.
## No actúa durante las misiones. main.gd avisa los delitos con crime().

signal level_changed(level: int)
signal arrested(fine: int)
signal escaped

const MODEL := preload("res://vehicles/defs/movil.tres")
const COPS := ["male_09", "male_04", "male_10", "male_02"]
const AGAIN := 5.0               ## s antes de que otro delito igual suba el nivel
const HIDE_S := 9.0              ## s sin que lo vean para perderlos, más HIDE_MORE por nivel
const HIDE_MORE := 5.0
const ARRIVE_S := 55.0           ## s que tardan en aflojar si todavía no lo encontraron
const HOLD_S := 2.2              ## s al alcance de la policía y quieto = detenido
const REACH := 90.0              ## m a los que lo distinguen
const FIND := 45.0               ## m a los que lo dan por encontrado: recién ahí puede perderlos
const SEND_S := 5.0              ## cada cuánto llega otro patrullero

var level := 0
var hidden := 0.0                ## 0 a 1: cuánto falta para perderlos
var on := true
var traffic: Traffic
var player: Player
var missions: MissionRunner
var graph: StreetGraph
var patrols: Array[Car] = []
var cops: Array[Actor] = []
var _body: Node3D
var _cam: Camera3D
var _again := 0.0
var _unseen := 0.0
var _hold := 0.0
var _send := 0.0
var _slow_t := 0.0
var _seen_now := false
var _found := false              ## ya lo vieron alguna vez en esta búsqueda
var _flash := 0.0
var _dropped := {}               ## patrullero -> ya bajó su policía


func setup(t: Traffic, p: Player, m: MissionRunner, g: StreetGraph) -> void:
	traffic = t
	player = p
	missions = m
	graph = g


static func clear_view(from: Node3D, to: Node3D) -> bool:
	var q := PhysicsRayQueryParameters3D.create(from.global_position + Vector3.UP * 1.5, to.global_position + Vector3.UP * 1.1,
		CellBuilder.WORLD_LAYER)
	return from.get_world_3d().direct_space_state.intersect_ray(q).is_empty()


## Un delito: `weight` es el nivel mínimo que provoca; si ya lo buscaban, suma uno cada tanto.
func crime(weight: int) -> void:
	if not on or missions.active or player.health.is_dead():
		return
	var to := maxi(level, weight)
	if weight <= level and _again <= 0.0:
		to = mini(level + 1, 3)
	_unseen = 0.0
	if to != level:
		_again = AGAIN
		if level == 0:
			_send = 1.5
			_found = false
		_set_level(to)


func _set_level(n: int) -> void:
	level = n
	for c in patrols:
		if c.ai is PatrolDriver:
			(c.ai as PatrolDriver).level = n
	level_changed.emit(n)


## Termina la búsqueda: los policías se van y los patrulleros vuelven a circular.
## Hay un policía mirándote en este momento.
func seen() -> bool:
	return level > 0 and _seen_now


func clear(vanish := false) -> void:
	for c in cops:
		if is_instance_valid(c):
			c.queue_free()
	cops.clear()
	for c in patrols:
		if not is_instance_valid(c):
			continue
		_siren(c, false)
		if vanish or not c.ai:
			if vanish and not c.driven:
				c.queue_free()
			continue
		_to_traffic(c)
	patrols.clear()
	_dropped.clear()
	hidden = 0.0
	_unseen = 0.0
	_hold = 0.0
	if level > 0:
		_set_level(0)


## Sigue como un auto más de la calle, que lo borra cuando queda lejos.
func _to_traffic(c: Car) -> void:
	var p := Vector2(c.global_position.x, c.global_position.z)
	var best := -1
	var best_d := INF
	for s in traffic.net.grid.around(p, 30.0):
		var d := traffic.net.points[s / TrafficNet.LANE][s % TrafficNet.LANE].distance_to(p)
		if d < best_d:
			best_d = d
			best = s
	c.reparent(traffic)
	c.ai = null
	if best >= 0 and not c.is_wrecked():
		var d := TrafficDriver.new()
		c.ai = d
		d.start(c, traffic, best / TrafficNet.LANE, best % TrafficNet.LANE)
		c.crashed.connect(traffic._on_crashed.bind(c))
		c.punched.connect(traffic._on_punched.bind(c))


## Llamar cada cuadro físico con el jugador o su auto.
func tick(body: Node3D, cam: Camera3D, delta: float) -> void:
	_body = body
	_cam = cam
	_again -= delta
	if level == 0:
		return
	if missions.active:
		clear()
		return
	_flash += delta
	var v3: Vector3 = (body as CharacterBody3D).velocity
	var v := Vector2(v3.x, v3.z)
	for c: Car in patrols.duplicate():
		if not is_instance_valid(c) or c.driven or c.ai == null:
			if is_instance_valid(c):
				_siren(c, false)
			patrols.erase(c)
			continue
		var d := c.ai as PatrolDriver
		d.target = body
		d.target_v = v
		var phase := fmod(_flash * 2.6, 1.0) < 0.5
		for i in 2:
			var m := (c.beacon[i] as MeshInstance3D).material_override as StandardMaterial3D
			m.emission_energy_multiplier = 7.0 if phase == (i == 0) else 0.3
		if c.is_wrecked():
			_siren(c, false)
			patrols.erase(c)
			c.reparent(traffic)
			c.ai = null
		elif (d.stuck > 2 or d.blind > 20.0 or c.global_position.distance_to(body.global_position) > 230.0) and not _in_sight(c):
			patrols.erase(c)
			c.queue_free()
	_slow_t -= delta
	if _slow_t <= 0.0:
		_slow_t = 0.25
		_look()
	_unseen = 0.0 if _seen_now else _unseen + delta
	var need := HIDE_S + HIDE_MORE * level if _found else ARRIVE_S
	hidden = clampf(_unseen / need, 0.0, 1.0) if _found else 0.0
	if _unseen >= need:
		clear()
		escaped.emit()
		return
	_send -= delta
	if _send <= 0.0 and patrols.size() < level:
		_send = SEND_S if _bring() else 0.5
	_get_out(body, v)
	_catch(body, v, delta)


func _in_sight(c: Car) -> bool:
	return _cam.is_position_in_frustum(c.global_position) and c.global_position.distance_to(_cam.global_position) < 140.0


func _look() -> void:
	_seen_now = false
	for n: Node3D in patrols + cops:
		if is_instance_valid(n) and n.global_position.distance_to(_body.global_position) < REACH and clear_view(n, _body):
			_seen_now = true
			_found = _found or n.global_position.distance_to(_body.global_position) < FIND


## Un patrullero nuevo, fuera de la vista y mirando para donde tiene que ir.
func _bring() -> bool:
	var at := Vector2(_body.global_position.x, _body.global_position.z)
	var spots := traffic.net.grid.around(at, 190.0)
	if spots.is_empty():
		return false
	var best := PackedVector2Array()
	var best_m := INF
	var tries := 0
	for k in 90:
		if tries >= 8:
			break
		var s := spots[randi() % spots.size()]
		var pts := traffic.net.points[s / TrafficNet.LANE]
		var i := s % TrafficNet.LANE
		var p := pts[i]
		var d := p.distance_to(at)
		if d < 60.0 or (d < 135.0 and _cam.is_position_in_frustum(Vector3(p.x, _body.global_position.y + 1.0, p.y))):
			continue
		if traffic._around.any(func(o: Traffic.Obstacle) -> bool: return o.is_car and o.pos.distance_to(p) < 9.0):
			continue
		var way := graph.path(p, at)
		if way.size() < 3:
			continue
		tries += 1
		var m := StreetGraph.length(way)      # de los lugares posibles, el de camino más corto
		if m < best_m:
			best_m = m
			best = way
	if best.is_empty():
		return false
	send(Vector3(best[0].x, Terrain.height_at(best[0].x, best[0].y) + 0.05, best[0].y), (best[1] - best[0]).normalized())
	return true


func send(at: Vector3, dir: Vector2) -> Car:
	var c := Car.new()
	c.def = MODEL
	c.position = at
	c.rotation.y = atan2(-dir.x, -dir.y)
	c.who = [COPS.pick_random(), "Policía"]
	var d := PatrolDriver.new()
	d.level = level
	c.ai = d
	add_child(c)
	d.chase(c, traffic, graph, _body)
	c.punched.connect(func(h: Hit) -> void:
		if h.source is Player:
			crime(2))
	patrols.append(c)
	_siren(c, true)
	return c


func _siren(c: Car, sound: bool) -> void:
	var s := c.get_node_or_null("Sirena") as AudioStreamPlayer3D
	if sound and s == null:
		s = AudioStreamPlayer3D.new()
		s.name = "Sirena"
		var w := load("res://audio/sirena.wav") as AudioStreamWAV
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD
		w.loop_end = roundi(w.get_length() * w.mix_rate)
		s.stream = w
		s.unit_size = 14.0
		s.max_distance = 260.0
		s.volume_db = -5.0
		s.position.y = 1.9
		c.add_child(s)
		s.play(randf() * w.get_length())
	elif not sound:
		if s:
			s.queue_free()
		for b in c.beacon:
			((b as MeshInstance3D).material_override as StandardMaterial3D).emission_energy_multiplier = 0.5


## A pie: el patrullero frena cerca y baja un policía que lo corre.
func _get_out(body: Node3D, v: Vector2) -> void:
	for a: Actor in cops.duplicate():
		if not is_instance_valid(a) or a.mode == Pedestrian.Mode.YIELD or a.global_position.distance_to(body.global_position) > 60.0:
			cops.erase(a)
			if is_instance_valid(a) and a.mode != Pedestrian.Mode.YIELD:
				a.queue_free()
			elif is_instance_valid(a):
				get_tree().create_timer(12.0).timeout.connect(func() -> void:
					if is_instance_valid(a):
						a.queue_free())
			continue
		if body == player and a.mode != Pedestrian.Mode.FIGHT and not a.is_down():
			a.provoke(player)
	if body != player:
		return
	for c in patrols:
		if _dropped.has(c) or c.moving() > 2.0 or c.global_position.distance_to(body.global_position) > 18.0:
			continue
		_dropped[c] = true
		var door := c.global_position - c.global_basis.x * (c.def.size.x * 0.5 + 0.6)
		var spot := ActorSpot.new()
		spot.id = "Policia"
		spot.model = c.who[0]
		spot.display_name = "Policía"
		spot.xz = Vector2(door.x, door.z)
		spot.yaw_deg = rad_to_deg(c.rotation.y)
		var a := Actor.from_spot(spot)
		a.fighter = true
		a.brave = true
		a.run_speed = 5.6
		a.lose_dist = 45.0
		add_child(a)
		PoliceKit.uniform(a._visual)
		a.struck.connect(func() -> void: crime(2))
		a.provoke(player)
		cops.append(a)


## Quieto y con la policía encima: detenido.
func _catch(body: Node3D, v: Vector2, delta: float) -> void:
	var near := false
	if v.length() < 1.5:
		if body is Car:
			for c in patrols:
				near = near or (c.moving() < 3.0 and c.gap_to(body.global_position) < 5.5)
		else:
			for a in cops:
				near = near or (a.mode == Pedestrian.Mode.FIGHT and not a.is_down() and a.global_position.distance_to(body.global_position) < 1.9)
	_hold = _hold + delta if near else maxf(0.0, _hold - delta * 0.5)
	if _hold >= HOLD_S:
		_hold = -100.0
		arrested.emit(fine())


## Multa: 20 unidades fijas por nivel, el mínimo de la escala de Córdoba.
func fine() -> int:
	return Wallet.price("unidad_fija") * Wallet.price("multa_uf") * level
