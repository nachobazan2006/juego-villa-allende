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

var count := 16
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
	for i in count:
		_spawn(9.0)
	for i in SITTERS:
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
	if get_child_count() - seated() < count:
		_spawn(NEAR)
	elif _alarm_t <= 0.0 and seated() < SITTERS and get_child_count() < count + SITTERS:
		_spawn_seated(NEAR)


func clear() -> void:
	enabled = false
	for p in get_children():
		p.queue_free()


func _spawn(min_d: float) -> void:
	if net == null or net.points.is_empty():
		return
	var f := Vector2(_focus.x, _focus.z)
	var spots := net.grid.around(f, FAR)
	if spots.is_empty():
		return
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
		spawn_at(i)
		return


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
