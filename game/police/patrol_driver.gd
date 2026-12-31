class_name PatrolDriver
extends TrafficDriver
## Conductor del patrullero: va por la calle más corta hasta el buscado y, si lo ve cerca, le va derecho.

const CLOSE := 45.0
const THINK := 0.4

var graph: StreetGraph
var target: Node3D
var target_v := Vector2.ZERO
var sees := false
var level := 1
var blind := 0.0                 ## s sin verlo
var stuck := 0                   ## veces seguidas que se trabó
var _k := 0
var _jam_t := 0.0
var _side := 0.0
var _by_road := 0.0              ## se trabó yendo derecho: un rato va por la calle
var _ahead_car: Car


func chase(c: Car, t: Traffic, g: StreetGraph, who: Node3D) -> void:
	car = c
	traffic = t
	net = t.net
	graph = g
	target = who
	_think_t = randf() * THINK


func release() -> void:
	pass


## El tránsito le pregunta estas dos cosas a cualquier conductor.
func in_narrow() -> bool:
	return false


func crossing_path(_node: int, _more := 0) -> PackedVector2Array:
	return way


func tick(delta: float) -> void:
	if not is_instance_valid(target):
		throttle = 0.0
		return
	var pos := Vector2(car.global_position.x, car.global_position.z)
	var to := Vector2(target.global_position.x, target.global_position.z)
	var dist := pos.distance_to(to)
	blind = 0.0 if sees else blind + delta
	_by_road -= delta
	_think_t -= delta
	if _think_t <= 0.0:
		_think_t += THINK
		sees = Police.clear_view(car, target)
		if not (_straight(dist)):
			_pts = graph.path(pos, to)
			_k = 0
		_look_out(pos)
	var goal := to
	if _straight(dist):
		goal += target_v * clampf(dist / 30.0, 0.0, 0.7)
	elif _pts.size() > 1:
		while _k < _pts.size() - 1 and pos.distance_to(_pts[_k]) < 4.5 + car.speed * 0.42:
			_k += 1
		goal = _pts[_k]
	var f3 := -car.global_basis.z
	var fwd := Vector2(f3.x, f3.z)
	goal += Vector2(-fwd.y, fwd.x) * _side
	var ang := fwd.angle_to(goal - pos)
	steer = clampf(-ang * 2.6, -1.0, 1.0)
	limit = lerpf(car.def.max_speed, 6.0, clampf(absf(ang) / 0.9, 0.0, 1.0))
	if _side != 0.0:
		limit = minf(limit, 13.0)
	# frena al llegar: con poca búsqueda no choca a propósito
	var near := dist - car.def.size.z * 0.5
	if sees and (level < 2 or target_v.length() < 3.0):
		limit = minf(limit, sqrt(maxf(0.0, near - 4.0) * 12.0) + target_v.length())
	if _back_t > 0.0:
		_back_t -= delta
		throttle = -0.8
		steer = -steer
		return
	if limit < 0.6:
		throttle = -1.0 if car.speed > 0.4 else 0.0
		_jam_t = 0.0
		return
	throttle = clampf((limit - car.speed) * 0.8, -1.0, 1.0)
	_jam_t = _jam_t + delta if car.moving() < 0.8 else 0.0
	# un auto de la calle le tapa el paso: se dejan pasar, como hace el tránsito cuando se bloquea
	if is_instance_valid(_ahead_car) and _ahead_car.ai and (_jam_t > 0.4 or car.moving() < 5.0) \
			and car.global_position.distance_to(_ahead_car.global_position) < 8.0:
		traffic.pass_through(car, _ahead_car)
	if car.moving() > 6.0:
		stuck = 0
	if _jam_t > 1.2:
		_jam_t = 0.0
		_back_t = 1.3
		stuck += 1
		_by_road = 5.0


## Lo ve cerca y tiene el paso libre: le va derecho.
func _straight(dist: float) -> bool:
	return sees and dist < CLOSE and _by_road <= 0.0


## Si hay un auto o alguien en el medio, se abre para el lado más libre.
func _look_out(pos: Vector2) -> void:
	_side = 0.0
	_ahead_car = null
	var f3 := -car.global_basis.z
	var fwd := Vector2(f3.x, f3.z)
	var right := Vector2(-fwd.y, fwd.x)
	var best := 8.0 + car.speed
	for o: Traffic.Obstacle in traffic.obstacles(car, pos):
		if o.body == target:
			continue
		var d := o.pos - pos
		var ahead := d.dot(fwd)
		var off := d.dot(right)
		if ahead > 1.0 and ahead < best and absf(off) < 2.1:
			best = ahead
			_ahead_car = o.body as Car
			_side = -3.0 if off > 0.0 else 3.0
