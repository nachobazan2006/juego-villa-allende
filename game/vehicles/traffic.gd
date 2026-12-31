class_name Traffic
extends Node3D
## Mantiene una cantidad fija de autos circulando alrededor del jugador: aparecen fuera de la vista y se van al
## quedar lejos. También reparte los turnos en los cruces.

const NEAR := 65.0           ## más cerca que esto sólo aparecen al arrancar
const FAR := 150.0
const HIDDEN := 135.0        ## desde acá la bruma tapa la aparición aunque esté en cámara
const GONE := 180.0
const WRECK_GONE := 120.0
const SEE := 34.0            ## m a la redonda que mira cada conductor


## Algo que puede estar en el camino de un auto.
class Obstacle:
	var body: Node3D
	var is_car := false
	var velocity := Vector2.ZERO
	var pos := Vector2.ZERO
	var axis := Vector2.RIGHT       ## hacia adelante (autos)
	var half := Vector2(0.35, 0.35) ## medio ancho y medio largo

	## Distancia desde un punto hasta el borde.
	func gap(p: Vector2) -> float:
		var q := p - pos
		if not is_car:
			return maxf(q.length() - half.x, 0.0)
		return Vector2(maxf(absf(q.cross(axis)) - half.x, 0.0), maxf(absf(q.dot(axis)) - half.y, 0.0)).length()


const FALL_OFF := 6.0              ## m/s de choque que tiran al de la moto
var bikes := 0.2                   ## proporción de motos
var count := 10
var enabled := true
var net: TrafficNet
var people: Pedestrians
var walker: Player
var lights: TrafficLights       ## null = sin semáforos
var others: Array[Node3D] = []   ## más gente a tener en cuenta
var keep: Car                    ## el último que usó el jugador: no se borra
var _focus := Vector3.ZERO
var _cam: Camera3D
var _next_t := 0.0
var _scan_t := 0.0
var _around: Array[Obstacle] = []
var _turns: Dictionary = {}      # cruce -> [TrafficDriver] que lo tienen (más de uno sólo si alguien entró por la fuerza)
var _crossing: Dictionary = {}   # cruce con semáforo -> [TrafficDriver] que lo están pasando
var _through: Array = []         # [auto, auto, segundos]


func setup(n: TrafficNet, focus: Vector3, neighbours: Pedestrians, player: Player) -> void:
	net = n
	people = neighbours
	walker = player
	_focus = focus
	for i in count:
		_spawn(22.0)


## Llamar cada cuadro físico con la posición del jugador o de su auto.
func update_focus(pos: Vector3, cam: Camera3D, delta: float) -> void:
	_focus = pos
	_cam = cam
	_scan_t -= delta
	if _scan_t <= 0.0:
		_scan_t = 0.05
		_scan()
	for k in range(_through.size() - 1, -1, -1):
		var t: Array = _through[k]
		t[2] -= delta
		if t[2] <= 0.0 or not is_instance_valid(t[0]) or not is_instance_valid(t[1]):
			_end_pass(k)
	if not enabled:
		return
	_next_t -= delta
	if _next_t > 0.0:
		return
	_next_t = 0.3
	var going := 0
	for c: Car in get_children():
		if c.is_queued_for_deletion() or c.driven:
			continue
		var d := c.global_position.distance_to(_focus)
		var seen := _seen(c.global_position, d)
		if c.ai == null:
			if c != keep and not seen and d > (WRECK_GONE if c.is_wrecked() else GONE):
				_drop(c)
			continue
		if d > GONE or (d > 95.0 and not seen and going >= count) or (c.ai.still_t > 14.0 and not seen and d > 25.0):
			c.ai.release()
			_drop(c)
			continue
		going += 1
	if going < count:
		_spawn(NEAR)


func _seen(p: Vector3, d: float) -> bool:
	return _cam != null and d < HIDDEN and (_cam.is_position_in_frustum(p + Vector3.UP) or d < 12.0)


func clear() -> void:
	enabled = false
	for c: Car in get_children():
		if c != keep:
			_drop(c)
	_turns.clear()
	_crossing.clear()


## Saca los autos con conductor que estén a menos de `r` metros de esos lugares.
func clear_around(spots: PackedVector2Array, r: float) -> void:
	for c: Car in get_children():
		if c.ai == null or c.is_queued_for_deletion():
			continue
		for p in spots:
			if Vector2(c.global_position.x, c.global_position.z).distance_to(p) < r:
				c.ai.release()
				_drop(c)
				break


## Autos y personas cerca, en datos simples: se arma pocas veces por segundo y lo usan todos los conductores.
func _scan() -> void:
	_around.clear()
	for n in get_tree().get_nodes_in_group("cars"):
		var c := n as Car
		# los estacionados sin tocar ya están contemplados en el dibujo de los carriles
		if (c.parked and not c.touched) or c.is_queued_for_deletion():
			continue
		var o := Obstacle.new()
		o.body = c
		o.is_car = true
		o.pos = Vector2(c.global_position.x, c.global_position.z)
		o.velocity = Vector2(c.velocity.x, c.velocity.z)
		var f := -c.global_basis.z
		o.axis = Vector2(f.x, f.z).normalized()
		o.half = Vector2(c.def.size.x, c.def.size.z) * 0.5
		_around.append(o)
	var folk: Array[Node] = []
	if people:
		folk.append_array(people.get_children())
	if walker and walker.visible:
		folk.append(walker)
	folk.append_array(others)
	for n in folk:
		var b := n as CharacterBody3D
		var o := Obstacle.new()
		o.body = b
		o.pos = Vector2(b.global_position.x, b.global_position.z)
		o.velocity = Vector2(b.velocity.x, b.velocity.z)
		_around.append(o)


func obstacles(me: Car, pos: Vector2) -> Array[Obstacle]:
	var out: Array[Obstacle] = []
	for o in _around:
		if o.body != me and o.pos.distance_squared_to(pos) < SEE * SEE and is_instance_valid(o.body):
			if o.is_car and _passing(me, o.body):
				continue
			out.append(o)
	return out


## Pide el turno en un cruce. Si ya esperó (`waited`) más de 7 s pasa igual, salvo que se le cruce uno en marcha.
func take(node: int, who: TrafficDriver, waited: float) -> bool:
	var has := _present(_turns, node)
	if has.has(who):
		return true
	if not has.is_empty() and (waited < 7.0 or (waited < 20.0 and _cut_off(node, who, has))):
		return false
	has.append(who)
	return true


## Primer punto del camino de `me` (índice de `way`) donde se corta con el de otro que llega antes; -1 = libre.
## No cuentan el que va detrás o adelante por el mismo carril, el que está frenado ni el que viene de frente.
func conflict(me: TrafficDriver) -> int:
	var best := -1
	var a := me.way
	if a.size() < 3:
		return -1
	var da := (a[1] - a[0]).normalized()
	for o in _around:
		if not o.is_car or o.body == me.car or not is_instance_valid(o.body):
			continue
		var d := (o.body as Car).ai
		if d == null or d.limit < 0.3 or d.way.size() < 3 or not me.way_box.grow(2.0).intersects(d.way_box) or _passing(me.car, o.body):
			continue
		var b := d.way
		var db := (b[1] - b[0]).normalized()
		var hit := Vector2i(-1, -1)
		var same := false
		for i in a.size():
			for j in b.size():
				if a[i].distance_squared_to(b[j]) > 4.0:
					continue
				if (j == 0 and db.dot((a[mini(i + 1, a.size() - 1)] - a[maxi(i - 1, 0)]).normalized()) > 0.8) \
						or (i == 0 and da.dot((b[mini(j + 1, b.size() - 1)] - b[maxi(j - 1, 0)]).normalized()) > 0.8):
					same = true
					break
				if hit.x < 0:
					hit = Vector2i(i, j)
			if same or hit.x >= 0:
				break
		if same or hit.x < 0:
			continue
		var ta := (a[mini(hit.x + 1, a.size() - 1)] - a[maxi(hit.x - 1, 0)]).normalized()
		var tb := (b[mini(hit.y + 1, b.size() - 1)] - b[maxi(hit.y - 1, 0)]).normalized()
		if ta.dot(tb) < -0.8:
			continue
		if hit.y < hit.x or (hit.y == hit.x and d.get_instance_id() < me.get_instance_id()):
			if best < 0 or hit.x < best:
				best = hit.x
	return best


## ¿Alguno de los que cruzan le corta el paso? No cuenta el que está trabado; el que recién arranca, sí.
func _cut_off(node: int, who: TrafficDriver, there: Array) -> bool:
	var mine := who.crossing_path(node, 5)
	for d: TrafficDriver in there:
		if (d.car.moving() > 0.5 or d.limit > 0.3) and _cross(mine, d.crossing_path(node, 5)):
			return true
	return false


## Los que tienen ese cruce, sin los autos que ya no están.
func _present(from: Dictionary, node: int) -> Array:
	var there: Array = from.get_or_add(node, [])
	for k in range(there.size() - 1, -1, -1):
		var d: TrafficDriver = there[k]
		if not is_instance_valid(d.car) or d.car.is_queued_for_deletion() or d.car.ai != d:
			there.remove_at(k)
	return there


## Cruce con semáforo en verde: entran varios a la vez, mientras sus recorridos no se corten. Al que esperó más de 12 s ya no lo frena uno parado.
func enter(node: int, who: TrafficDriver, waited: float) -> bool:
	var there := _present(_crossing, node)
	if there.has(who):
		return true
	if waited > 12.0:
		if waited < 25.0 and _cut_off(node, who, there):
			return false
	else:
		var mine := who.crossing_path(node)
		for d: TrafficDriver in there:
			if _cross(mine, d.crossing_path(node)):
				return false
	there.append(who)
	return true


## ¿Se cortan esos dos recorridos? Si uno va detrás del otro por el mismo carril no cuenta: ya lo sigue a distancia.
static func _cross(a: PackedVector2Array, b: PackedVector2Array) -> bool:
	if a.size() < 2 or b.size() < 2:
		return false
	for pair: Array in [[a, b], [b, a]]:
		var way: PackedVector2Array = pair[0]
		var other: PackedVector2Array = pair[1]
		for k in way.size() - 1:
			if Geometry2D.get_closest_point_to_segment(other[0], way[k], way[k + 1]).distance_to(other[0]) < 1.0 \
					and (way[k + 1] - way[k]).normalized().dot((other[1] - other[0]).normalized()) > 0.8:
				return false
	for k in a.size() - 1:
		for j in b.size() - 1:
			var c := Geometry2D.get_closest_points_between_segments(a[k], a[k + 1], b[j], b[j + 1])
			if c[0].distance_to(c[1]) < 2.3:
				return true
	return false


func leave(node: int, who: TrafficDriver) -> void:
	if _crossing.has(node):
		(_crossing[node] as Array).erase(who)
	if _turns.has(node):
		(_turns[node] as Array).erase(who)


## ¿Viene alguien de frente que ya está en el paso angosto o llega con prioridad?
func oncoming(me: TrafficDriver, way: PackedVector2Array) -> bool:
	for o in _around:
		if not o.is_car or o.body == me.car or not is_instance_valid(o.body):
			continue
		# siguiendo la calle, no en línea recta: en una curva el que viene no está "adelante"
		var facing := false
		for k in way.size() - 1:
			var dir := (way[k + 1] - way[k]).normalized()
			if o.axis.dot(dir) < -0.7 and (o.pos - way[0]).length_squared() > 1.0 \
					and Geometry2D.get_closest_point_to_segment(o.pos, way[k], way[k + 1]).distance_to(o.pos) < 4.5:
				facing = true
				break
		if not facing:
			continue
		var c := o.body as Car
		if c.ai == null:
			if c.moving() > 1.0:
				return true
		elif c.ai.in_narrow() or c.ai.get_instance_id() < me.get_instance_id():
			return true
	return false


## ¿Hay pared, árbol o estacionado sobre ese desvío?
func blocked(pts: PackedVector2Array, from: int, to: int, me: Car) -> bool:
	var box := BoxShape3D.new()
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	q.collision_mask = CellBuilder.WORLD_LAYER | CellBuilder.TRUNK_LAYER | Car.CAR_LAYER
	q.exclude = [me.get_rid()]
	for k in range(from, to - 1):
		var seg := pts[k + 1] - pts[k]
		var mid := (pts[k] + pts[k + 1]) * 0.5
		box.size = Vector3(me.def.size.x + 0.1, 0.8, seg.length())
		q.transform = Transform3D(Basis(Vector3.UP, atan2(-seg.x, -seg.y)), Vector3(mid.x, 0.9, mid.y))
		if not get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty():
			return true
	return false


## ¿Hay lugar para retroceder unos metros?
func clear_behind(me: Car, pos: Vector2) -> bool:
	var b := me.global_basis.z
	var back := Vector2(b.x, b.z).normalized()
	var way := PackedVector2Array([pos + back * (me.def.size.z * 0.5 + 0.4), pos + back * (me.def.size.z * 0.5 + 3.2), pos])
	for o in obstacles(me, pos):
		if o.gap(way[0]) < 1.1 or o.gap(way[1]) < 1.5:
			return false
	return not blocked(way, 0, 2, me)


func pass_through(a: Car, b: Car) -> void:
	a.add_collision_exception_with(b)
	b.add_collision_exception_with(a)
	_through.append([a, b, 6.0])


func _passing(a: Node3D, b: Node3D) -> bool:
	for t: Array in _through:
		if (t[0] == a and t[1] == b) or (t[0] == b and t[1] == a):
			return true
	return false


func _end_pass(k: int) -> void:
	var t: Array = _through[k]
	_through.remove_at(k)
	if is_instance_valid(t[0]) and is_instance_valid(t[1]):
		(t[0] as Car).remove_collision_exception_with(t[1])
		(t[1] as Car).remove_collision_exception_with(t[0])


## Saca un auto. Antes deshace los pasos pendientes: si no, el otro queda apuntando a un cuerpo que ya no existe.
func _drop(c: Car) -> void:
	for k in range(_through.size() - 1, -1, -1):
		if _through[k][0] == c or _through[k][1] == c:
			_end_pass(k)
	c.queue_free()


func _spawn(min_d: float) -> void:
	if net == null or net.points.is_empty():
		return
	var f := Vector2(_focus.x, _focus.z)
	var spots := net.grid.around(f, FAR)
	if spots.is_empty():
		return
	for attempt in 60:
		var spot := spots[randi() % spots.size()]
		var l := spot / TrafficNet.LANE
		var p := net.points[l]
		# más movimiento en las avenidas que en las calles de barrio
		if p.size() < 5 or (net.speed[l] < 9.0 and randf() < 0.7):
			continue
		var i := spot % TrafficNet.LANE
		var d := p[i].distance_to(f)
		if d < min_d or d > FAR or net.narrow[l][i] == 1 or net.narrow[l][i + 1] == 1:
			continue
		if _cam and _seen(Vector3(p[i].x, 0, p[i].y), d):
			continue
		var crowded := false
		for n in get_tree().get_nodes_in_group("cars"):
			var c := n as Car
			if (not c.parked or c.touched) and Vector2(c.global_position.x, c.global_position.z).distance_to(p[i]) < 16.0:
				crowded = true
				break
		if crowded:
			continue
		spawn_at(l, i)
		return


## `model` null = al azar.
func spawn_at(lane: int, i: int, model: CarDef = null) -> Car:
	var p := net.points[lane]
	var dir := (p[i + 1] - p[i]).normalized()
	var c := Car.new()
	c.def = model if model else ParkedCars.BIKES.pick_random() if randf() < bikes else ParkedCars.DEFS[ParkedCars.FLEET.pick_random()]
	c.paint = ParkedCars.PAINTS.values().pick_random()
	c.position = Vector3(p[i].x, Terrain.height_at(p[i].x, p[i].y) + 0.03, p[i].y)
	c.rotation.y = atan2(-dir.x, -dir.y)
	if model == null and not c.def.bike and randf() < 0.05:      # de vez en cuando, uno de recorrida
		c.def = Police.MODEL
	if c.def.police:
		c.paint = Color(0, 0, 0, 0)
	var who := TrafficDriver.new()
	c.ai = who
	c.who = Pedestrians.CAST.pick_random()
	add_child(c)
	c.set_rider(c.who[0])
	who.start(c, self, lane, i)
	c.speed = 4.0
	c.crashed.connect(_on_crashed.bind(c))
	c.punched.connect(_on_punched.bind(c))
	return c


func _on_crashed(impact: float, c: Car) -> void:
	if c.ai == null:
		return
	if c.def.bike and impact > FALL_OFF:
		throw_rider(c, c.throw_velocity(), true)
	elif c.is_wrecked():
		evict(c, null)
	else:
		c.ai.shock_t = clampf(impact * 0.25, 1.5, 4.0)


## Le pegan al vehículo: el que va en moto se cae con un golpe fuerte; en auto, algunos se bajan a pelear y otros se van.
func _on_punched(hit: Hit, c: Car) -> void:
	if c.ai == null:
		return
	if c.def.bike and hit.heavy:
		throw_rider(c, hit.dir * 3.0 + Vector3.UP * 2.0)
	elif c.is_wrecked() or (hit.source is Player and randf() < 0.2 and c.speed < 1.5):
		var p := evict(c, null)
		if p and hit.source is Player and not c.is_wrecked():
			p.provoke(hit.source)
	else:
		c.ai.shock_t = 0.0
		c.ai.rush_t = 7.0


## El de la moto sale despedido y queda en el piso un rato.
## over = sale para adelante desde el asiento, no para el costado.
func throw_rider(c: Car, v: Vector3, over := false) -> void:
	c.fallen = true
	var p := evict(c, null)
	if p:
		if over:
			p.global_position = c.global_position + Vector3.UP * 0.4
		p.rotation.y = c.rotation.y
		p.fall(v, 3.2)


## El conductor se baja (le roban el auto o quedó fundido): escapa o, si es bravo, encara al ladrón.
func evict(c: Car, thief: Player) -> Pedestrian:
	if c.ai == null:
		return null
	c.ai.release()
	c.ai = null
	c.touched = true
	c.set_rider("")
	if people == null:
		return null
	return people.step_out(c.global_position - c.global_basis.x * (c.def.size.x * 0.5 + 0.55), c.global_position, thief, c.who)
