class_name Pedestrians
extends Node3D
## Mantiene una cantidad fija de vecinos alrededor del jugador: aparecen fuera de la vista y se van al quedar lejos.

## Elenco (28): se recorre en orden, así no salen dos iguales juntos. Marlon tiene cuatro versiones (gorra o rubio, remera blanca o negra).
const CAST := [
	["vecino_02", "Vecino"], ["vecina_12", "Vecina"], ["marlon_garcia", "Marlon García"],
	["vecino_16", "Vecino"], ["vecina_20", "Vecina"],
	["vecino_06", "Vecino"], ["vecina_03", "Vecina"], ["vecino_09", "Vecino"],
	["vecina_22", "Vecina"], ["vecino_18", "Vecino"],
	["vecino_01", "Vecino"], ["vecina_14", "Vecina"], ["marlon_rubio_negra", "Marlon García"],
	["vecina_24", "Vecina"], ["vecino_17", "Vecino"],
	["vecino_04", "Vecino"], ["vecina_07", "Vecina"], ["vecino_08", "Vecino"],
	["vecina_21", "Vecina"], ["vecino_19", "Vecino"],
	["vecina_13", "Vecina"], ["gigante_15", "El Gigante"], ["marlon_negra", "Marlon García"],
	["vecina_23", "Vecina"], ["vecina_25", "Vecina"],
	["vecina_11", "Vecina"], ["vecino_05", "Vecino"], ["marlon_rubio", "Marlon García"],
]
const BRAVE := 0.35          ## proporción que devuelve los golpes
const NEAR := 28.0           ## más cerca que esto sólo aparecen al arrancar
const FAR := 85.0
const GONE := 105.0
const SITTERS := 8           ## sentados en las terrazas del Poli, además de los que caminan
const MAX_SEATED := 14

## Gente en la calle según la hora, como proporción de `count` y de SITTERS: [hora, de cada uno]. En el medio se mezcla.
const BY_HOUR := [[0.0, 0.45, 0.1], [3.0, 0.25, 0.0], [6.0, 0.3, 0.0], [8.0, 0.9, 0.2], [11.0, 1.15, 0.5], [14.0, 0.65, 0.4],
	[16.84, 1.15, 1.0], [19.0, 1.35, 1.25], [21.0, 1.0, 0.6], [24.0, 0.45, 0.1]]
const CHATS := 2             ## grupitos parados a la vez
const PAIRS := 0.4           ## de los que aparecen caminando, cuántas veces vienen de a dos
const WAIT_MAX := 4          ## esperando en cada parada

var count := 16
var day: DayNight            ## sin reloj, la gente de la tarde
var companies: Array[Company] = []
var _stops: Array = []       ## [parada, [quién ocupa cada lugar], segundos hasta que llegue otro]
var enabled := true
var net: WalkNet
var _focus := Vector3.ZERO
var _cam: Camera3D
var _cars: Array[Car] = []   ## autos en movimiento de este cuadro
var _next_t := 0.0
var _cast_i := 0
var _alarm_t := 0.0          ## segundos hasta que alguien nuevo se anime a sentarse


func setup(walk: WalkNet, focus: Vector3) -> void:
	net = walk
	_focus = focus
	_cast_i = randi() % CAST.size()
	for s: Dictionary in walk.stops:
		var who: Array = []
		who.resize((s["p"] as Array).size())
		_stops.append([s, who, 0.0])
	_fill_stops(9.0, true)
	for i in walkers_now() * 2:
		if get_child_count() < walkers_now():
			_bring(9.0)
	for i in sitters_now():
		_spawn_seated(9.0)


## Llamar cada cuadro físico con la posición del jugador o de su auto.
func update_focus(pos: Vector3, cam: Camera3D, delta: float) -> void:
	_focus = pos
	_cam = cam
	_cars.clear()
	for n in get_tree().get_nodes_in_group("cars"):
		var c := n as Car
		if c.is_physics_processing() and c.moving() > 2.5:
			_cars.append(c)
	for g: Company in companies.duplicate():
		if not g.step(delta):
			companies.erase(g)
	if not enabled:
		return
	_next_t -= delta
	_alarm_t -= delta
	if _next_t > 0.0:
		return
	_next_t = 0.25
	var gone := false
	for p: Pedestrian in get_children():
		if p.global_position.distance_to(_focus) > GONE:
			p.queue_free()
			gone = true
	if gone:
		return
	_fill_stops(NEAR)
	var sit := seated()
	var walking := get_child_count() - sit
	if walking < walkers_now():
		_bring(NEAR)
	elif walking > walkers_now() + 2:
		_thin()
	elif _alarm_t <= 0.0 and sit < sitters_now() and get_child_count() < walkers_now() + sitters_now():
		_spawn_seated(NEAR)


func clear() -> void:
	enabled = false
	for p in get_children():
		p.queue_free()


## Cuántos por la calle y cuántos en las terrazas a esta hora.
func walkers_now() -> int:
	return roundi(count * _hour_k(1))


func sitters_now() -> int:
	return mini(roundi(SITTERS * _hour_k(2)), MAX_SEATED)


func _hour_k(col: int) -> float:
	var h := day.hour if day else 16.84
	for i in range(1, BY_HOUR.size()):
		if h <= float(BY_HOUR[i][0]):
			var a: Array = BY_HOUR[i - 1]
			var b: Array = BY_HOUR[i]
			return lerpf(a[col], b[col], inverse_lerp(a[0], b[0], h))
	return 1.0


## Bajó la hora de más gente: se va uno que no se ve.
func _thin() -> void:
	for p: Pedestrian in get_children():
		if p.seat or p.company or p.mode == Pedestrian.Mode.FIGHT or p.global_position.distance_to(_focus) < 45.0:
			continue
		if _cam == null or not _cam.is_position_in_frustum(p.global_position + Vector3.UP):
			p.queue_free()
			return


## Llega alguien: solo, de a dos, un grupito que charla o uno parado con el celular.
func _bring(min_d: float) -> void:
	var room := walkers_now() - (get_child_count() - seated())
	var chats := companies.filter(func(g: Company) -> bool: return not g.walking).size()
	var r := randf()
	if room >= 3 and chats < CHATS and r < 0.2:
		_spawn_chat(min_d, randi_range(2, mini(room, 4)))
	elif r < 0.3:
		var i := _free_node(min_d)
		if i >= 0 and _roomy(i):
			var p := spawn_at(i)
			p.hang(p.position, _out_of(i), i, randf_range(25.0, 80.0))
			p.phone = "mirar" if randf() < 0.7 else "hablar"
	elif room >= 2 and r < 0.3 + PAIRS:
		_spawn_pair(min_d)
	else:
		_spawn(min_d)


## Dos que caminan a la par charlando.
func _spawn_pair(min_d: float) -> void:
	var i := _free_node(min_d)
	if i < 0:
		return
	var a := spawn_at(i)
	var b := spawn_at(i)
	a.phone_user = false
	b.phone_user = false
	b.walk_speed = a.walk_speed
	companies.append(Company.walk(a, b))


## Grupito parado en ronda.
func _spawn_chat(min_d: float, n: int) -> void:
	for attempt in 6:
		var i := _free_node(min_d)
		if i < 0 or not _roomy(i):
			continue
		var c := net.points[i]
		var who: Array[Pedestrian] = []
		var turn := randf() * TAU
		for k in n:
			var out := Vector2.from_angle(turn + TAU * k / n + randf_range(-0.15, 0.15)) * (0.5 + 0.07 * n)
			var p := spawn_at(i)
			p.position = Vector3(c.x + out.x, p.position.y, c.y + out.y)
			p.rotation.y = atan2(out.x, out.y)
			p.hang(p.position, Vector3(-out.x, 0, -out.y), i, INF)
			who.append(p)
		companies.append(Company.stand(who, randf_range(60.0, 180.0)))
		return


## Lugar para quedarse parado: lejos de los cruces y sin nada pegado.
func _roomy(i: int) -> bool:
	for n in net.links[i]:
		if net.is_crossing(i, n):
			return false
	var q := PhysicsShapeQueryParameters3D.new()
	var s := SphereShape3D.new()
	s.radius = 0.95
	q.shape = s
	q.collision_mask = CellBuilder.WORLD_LAYER | CellBuilder.TRUNK_LAYER | Car.CAR_LAYER
	q.transform.origin = Vector3(net.points[i].x, Terrain.height_at(net.points[i].x, net.points[i].y) + 1.25, net.points[i].y)
	return get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


## De costado a la vereda, para no quedar mirando a lo largo.
func _out_of(i: int) -> Vector3:
	if net.links[i].is_empty():
		return Vector3.FORWARD
	var along := (net.points[net.links[i][0]] - net.points[i]).normalized() * (1.0 if randf() < 0.5 else -1.0)
	return Vector3(-along.y, 0, along.x)


## Los que esperan el colectivo. Al arrancar ya están; después llegan de a uno, si nadie está mirando.
func _fill_stops(min_d: float, now := false) -> void:
	var want := mini(roundi(WAIT_MAX * 0.75 * _hour_k(1)), WAIT_MAX)
	for s: Array in _stops:
		var d: Dictionary = s[0]
		var who: Array = s[1]
		s[2] = float(s[2]) - 0.25
		var first := Vector2(float(d["p"][0][0]), float(d["p"][0][1]))
		var far := first.distance_to(Vector2(_focus.x, _focus.z))
		if far < min_d or far > FAR or not now and float(s[2]) > 0.0:
			continue
		if _cam and far < 60.0 and _cam.is_position_in_frustum(Vector3(first.x, Terrain.height_at(first.x, first.y) + 1.0, first.y)):
			continue
		var here := who.filter(func(p: Variant) -> bool: return _waiting(p, d)).size()
		var free: Array = range(who.size()).filter(func(k: int) -> bool: return not _waiting(who[k], d))
		free.shuffle()
		while here < want and not free.is_empty():
			var k: int = free.pop_back()
			who[k] = _wait_at(d, k)
			here += 1
			if not now and randf() < 0.5:
				break
		s[2] = randf_range(6.0, 20.0)


func _waiting(p: Variant, stop: Dictionary) -> bool:
	return is_instance_valid(p) and not (p as Node).is_queued_for_deletion() and (p as Pedestrian).stop == stop


func _wait_at(d: Dictionary, k: int) -> Pedestrian:
	var p := spawn_at(int(d["n"]))
	var at := Vector2(float(d["p"][k][0]), float(d["p"][k][1]))
	p.position = Vector3(at.x, Terrain.height_at(at.x, at.y) + 0.15, at.y)
	var dir := Vector3(float(d["dir"][0]), 0, float(d["dir"][1]))
	p.rotation.y = atan2(-dir.x, -dir.z)
	p.hang(p.position, dir.rotated(Vector3.UP, randf_range(-0.35, 0.35)), int(d["n"]), randf_range(60.0, 240.0))
	p.stop = d
	return p


## Cuánto correrse al costado para no pasar por adentro de los que están parados.
func step_aside(who: Pedestrian, dir: Vector2) -> float:
	for o: Pedestrian in get_children():
		if o.mode != Pedestrian.Mode.HANG or o == who:
			continue
		var to := Vector2(o.global_position.x - who.global_position.x, o.global_position.z - who.global_position.z)
		if to.length_squared() > 9.0 or to.dot(dir) < 0.0:
			continue
		var side := to.dot(Vector2(-dir.y, dir.x))
		if absf(side) < 0.75:
			return -0.7 if side > 0.0 else 0.7
	return 0.0


func _spawn(min_d: float) -> void:
	var i := _free_node(min_d)
	if i >= 0:
		spawn_at(i)


## Un punto de la red a distancia, sin nadie cerca y fuera de la vista (-1 = no encontró).
func _free_node(min_d: float) -> int:
	if net == null or net.points.is_empty():
		return -1
	var f := Vector2(_focus.x, _focus.z)
	var spots := net.grid.around(f, FAR)
	if spots.is_empty():
		return -1
	for attempt in 60:
		var i := spots[randi() % spots.size()]
		var q := net.points[i]
		var d := q.distance_to(f)
		if d < min_d or d > FAR:
			continue
		# las canchas tienen los puntos mucho más juntos que las veredas: que no se llenen
		if net.links[i].size() > 3 and randf() < 0.85:
			continue
		var pos := Vector3(q.x, Terrain.height_at(q.x, q.y) + 0.1, q.y)
		if _cam and d < 60.0 and _cam.is_position_in_frustum(pos + Vector3.UP):
			continue
		var crowded := false
		for o: Node3D in get_children():
			if o.global_position.distance_to(pos) < 6.0:
				crowded = true
		if crowded:
			continue
		return i
	return -1


func seated() -> int:
	var n := 0
	for p: Pedestrian in get_children():
		if p.seat:
			n += 1
	return n


## Un asiento libre al que se llega desde ese punto de la red.
func seat_near(node: int) -> Seat:
	if seated() >= MAX_SEATED:
		return null
	var free: Array[Seat] = []
	for s in net.seats:
		if s.node == node and s.is_free():
			free.append(s)
	return free.pick_random() if not free.is_empty() else null


## Alguien que ya estaba sentado; más de la mitad de las veces, al lado de otro.
func _spawn_seated(min_d: float) -> void:
	if net == null or net.seats.is_empty():
		return
	var company := randf() < 0.65 and seated() > 0
	for attempt in 40:
		var i := randi() % net.seats.size()
		var s := net.seats[i]
		var d := s.feet.distance_to(_focus)
		if not s.is_free() or d < min_d or d > FAR:
			continue
		if company and attempt < 30 and (i == 0 or net.seats[i - 1].is_free()) and (i + 1 >= net.seats.size() or net.seats[i + 1].is_free()):
			continue
		if _cam and d < 60.0 and _cam.is_position_in_frustum(s.feet + Vector3.UP):
			continue
		spawn_at(s.node).take_seat(s, true)
		return


func spawn_at(node: int, who: Array = []) -> Pedestrian:
	if who.is_empty():
		who = CAST[_cast_i % CAST.size()]
		_cast_i += 1
	var p := Pedestrian.new()
	p.net = net
	p.crowd = self
	p.model = who[0]
	p.display_name = who[1]
	p.brave = randf() < BRAVE
	p.walk_speed = randf_range(1.2, 1.65)
	p.run_speed = randf_range(4.2, 5.6)
	p.phone_user = randf() < 0.3
	var q := net.points[node]
	p.position = Vector3(q.x, Terrain.height_at(q.x, q.y) + 0.1, q.y)
	p.rotation.y = randf() * TAU
	add_child(p)
	p.start_at(node)
	return p


## Alguien que se baja de un auto en `pos`: escapa de `from` o, si es bravo y hay ladrón, lo encara.
func step_out(pos: Vector3, from: Vector3, thief: Player, who: Array = []) -> Pedestrian:
	var node := net.nearest(Vector2(pos.x, pos.z))
	if node < 0:
		return null
	var p := spawn_at(node, who)
	p.global_position = Vector3(pos.x, Terrain.height_at(pos.x, pos.z) + 0.1, pos.z)
	if thief and p.brave:
		p.provoke(thief)
	else:
		p.scare(from, randf_range(8.0, 14.0))
	return p


## Los que están cerca de una pelea o un atropello se asustan (los que ya pelean, no).
func alarm(at: Vector3, radius := 13.0) -> void:
	_alarm_t = 15.0
	for p: Pedestrian in get_children():
		if p.mode != Pedestrian.Mode.FIGHT and not p.is_down() and p.global_position.distance_to(at) < radius:
			p.scare(at, randf_range(6.0, 11.0))


## Pelea de una misión: los de alrededor miran y alguno se aparta un rato, pero nadie se va del todo.
func gawk(at: Vector3, radius := 12.0) -> void:
	for p: Pedestrian in get_children():
		if p.mode == Pedestrian.Mode.FIGHT or p.is_down() or p.global_position.distance_to(at) > radius:
			continue
		if p.seat == null and p.mode == Pedestrian.Mode.WALK and randf() < 0.3:
			p.scare(at, 2.5)
		elif p.mode != Pedestrian.Mode.FLEE:
			p.stare(at, 5.0)


## Cada cuántos cuadros animar según la distancia.
func anim_step(p: Vector3) -> int:
	var d := p.distance_squared_to(_focus)
	return 1 if d < 625.0 else (2 if d < 2500.0 else 4)


func car_near(p: Vector3, r: float) -> bool:
	for c in _cars:
		var to := p - c.global_position
		if to.length() < r and to.dot(c.velocity) > 0.0:
			return true
	return false


## Si un auto está por pasarle por encima, hacia dónde saltar (cero = nada que esquivar).
func car_dodge(p: Vector3) -> Vector3:
	for c in _cars:
		var to := p - c.global_position
		to.y = 0.0
		var v := Vector3(c.velocity.x, 0, c.velocity.z)
		var sp := v.length()
		var dir := v / sp
		var ahead := to.dot(dir)
		# los del tráfico doblan por su carril: sólo se esquivan si ya están encima
		if ahead < 0.0 or ahead > (2.5 + sp * 0.25 if c.ai else 2.0 + sp * 0.9):
			continue
		var side := to - dir * ahead
		if side.length() < c.def.size.x * 0.5 + (0.45 if c.ai else 0.8):
			return side.normalized() if side.length() > 0.05 else Vector3(-dir.z, 0, dir.x)
	return Vector3.ZERO
