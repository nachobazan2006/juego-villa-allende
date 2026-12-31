class_name RaceDriver
extends TrafficDriver
## Conductor de carrera: sigue un RaceRoute en vez de los carriles, va fuerte, no mira semáforos ni turnos y se corre
## al costado para pasar a los demás.

const SHIFT := 3.6             ## m/s con los que cambia de línea
const SEE := 34.0

var route: RaceRoute
var s := 0.0                   ## metros recorridos
var cruise := 20.0
var rubber := 1.0              ## velocidad elástica: la pone RaceStep
var hold := true               ## esperando la largada
var stop_at := INF             ## m donde se detiene después de la meta
var rescues := 0               ## veces que hubo que destrabarlo (para las pruebas)
var _off := 0.0
var _want_off := 0.0
var _far := 0.0                ## lo más lejos que llegó
var _jam_t := 0.0
var _backed := false


func ride(c: Car, t: Traffic, r: RaceRoute, at: float, off: float) -> void:
	car = c
	traffic = t
	route = r
	s = at
	_far = at
	_off = off
	_want_off = off
	_think_t = randf() * 0.1


func in_narrow() -> bool:
	return false


func go() -> void:
	hold = false
	_far = s


## Pasó la meta: frena sobre la derecha.
func park(at: float) -> void:
	stop_at = at
	_want_off = route.room(at).y + 0.6


func tick(delta: float) -> void:
	var pos := Vector2(car.global_position.x, car.global_position.z)
	if hold:
		throttle = 0.0
		steer = 0.0
		limit = 0.0
		car.speed = 0.0
		return
	s = route.project(pos, s).x
	_think_t -= delta
	if _think_t <= 0.0:
		_think_t += 0.08
		_think(pos)
	_unjam(delta)
	_off = move_toward(_off, _want_off, SHIFT * delta * clampf(car.speed / 7.0, 0.15, 1.0))
	var goal := route.at(s + 3.5 + car.speed * 0.42, _off)
	var fwd := -car.global_basis.z
	steer = clampf(-Vector2(fwd.x, fwd.z).angle_to(goal - pos) * 2.8, -1.0, 1.0)
	if _back_t > 0.0:
		_back_t -= delta
		steer = -steer
		throttle = -0.8 if car.speed > -2.0 else 0.0
	elif limit < 0.3:
		throttle = -1.0 if car.speed > 0.4 else 0.0
		if car.speed <= 0.4:
			car.speed = 0.0
	else:
		throttle = clampf((limit - car.speed) * 0.9, -1.0, 1.0)


func _think(pos: Vector2) -> void:
	var v := minf(cruise * rubber, route.speed(s + 2.0))
	if stop_at < INF:
		limit = minf(v, sqrt(2.0 * 7.0 * maxf(stop_at - s, 0.0)))
		return
	# lo que haya adelante, en metros a lo largo y a lo ancho del recorrido, donde va a estar cuando lo alcance
	var ahead: Array[Vector4] = []           # [distancia, costado, medio ancho, velocidad a lo largo]
	for o: Traffic.Obstacle in traffic.obstacles(car, pos):
		var pr := route.project(o.pos, s, SEE + 6.0)
		var d := pr.x - s
		if d < -1.0 or d > SEE or pr.y > 9.0:
			continue
		var h := route.heading(pr.x)
		var along := o.velocity.dot(h)
		var t := clampf(d / maxf(car.speed - along, 3.0), 0.0, 2.0)
		var cs := absf(h.dot(o.axis)) if o.is_car else 1.0
		var wide := o.half.x * cs + o.half.y * sqrt(1.0 - cs * cs) if o.is_car else 0.4
		var deep := o.half.y if o.is_car else 0.4
		var side := route.side(o.pos, pr.x)
		var cross := h.cross(o.velocity)
		ahead.append(Vector4(d - deep, side + cross * t, wide, along))
		if absf(cross) > 1.0 or o.is_car and cs < 0.8:      # cruza: puede frenarse justo en el medio
			ahead.append(Vector4(d - deep, side, wide, along))
	var room := route.room(s + car.speed * 0.6)
	if _jam_t > 1.0:                         # atascado: se mete por donde pueda
		room += Vector2(-1.8, 1.8)
	var mine := car.def.size.x * 0.5 + (0.35 if _jam_t < 1.0 else 0.15)
	var best := INF
	var clear := INF
	var pace_ahead := 0.0
	for k in 9:
		var off := lerpf(room.x, room.y, k / 8.0)
		var cost := absf(off - _off) * 0.5
		var near := INF
		var their := 0.0
		for a in ahead:
			# choca si está sobre esa línea, o sobre la de ahora y no llega a correrse
			var shift_d := absf(off - _off) / SHIFT * maxf(car.speed - a.w, 1.0)
			var on_it := absf(a.y - off) < a.z + mine
			var on_way := absf(a.y - _off) < a.z + mine and a.x < shift_d
			if (on_it or on_way) and a.x < near:
				near = a.x
				their = a.w
		if near < INF:
			cost += 40.0 - near + maxf(0.0, v - their)
		if cost < best:
			best = cost
			_want_off = off
			clear = near
			pace_ahead = their
	if clear < INF:
		v = minf(v, sqrt(maxf(pace_ahead, 0.0) ** 2 + 2.0 * 9.0 * maxf(clear - car.def.size.z * 0.5 - 1.2, 0.0)))
	limit = maxf(v, 2.5) if _jam_t > 1.2 else v      # atascado: avanza despacio, aunque roce


## Si no avanza: marcha atrás una vez y, si sigue igual, vuelve al recorrido unos metros más adelante.
func _unjam(delta: float) -> void:
	still_t = still_t + delta if car.moving() < 0.4 else 0.0
	if stop_at < INF or s > _far + 1.5:
		_far = maxf(_far, s)
		_jam_t = 0.0
		_backed = false
		return
	_jam_t += delta
	if _jam_t > 1.4:
		_squeeze()
	if _jam_t > 2.0 and not _backed:
		_backed = true
		_back_t = 0.9
	elif _jam_t > 4.0:
		rescue()


## Trabado contra un auto del tránsito: los dos se dejan pasar, igual que en los atascos de todos los días.
func _squeeze() -> void:
	var pos := Vector2(car.global_position.x, car.global_position.z)
	for o: Traffic.Obstacle in traffic.obstacles(car, pos):
		if o.is_car and (o.body as Car).ai and o.gap(pos) < 2.6:
			traffic.pass_through(car, o.body)


func rescue() -> void:
	rescues += 1
	var pos := Vector2(car.global_position.x, car.global_position.z)
	var solids := traffic.obstacles(car, pos)
	for d in range(6, 31, 4):
		var room := route.room(_far + d)
		for off: float in [0.0, room.x, room.y]:
			var p := route.at(_far + d, off)
			if solids.any(func(o: Traffic.Obstacle) -> bool: return o.gap(p) < 2.2):
				continue
			put(_far + d, off)
			return


## Lo pone en ese lugar del recorrido, mirando para adelante.
func put(at: float, off: float) -> void:
	RaceDriver.set_on(car, route, at, off)
	s = at
	_far = at
	_off = off
	_want_off = off
	_jam_t = 0.0
	_back_t = 0.0
	_backed = false


static func set_on(c: Car, r: RaceRoute, at: float, off: float) -> void:
	var p := r.at(at, off)
	var h := r.heading(at)
	c.global_position = Vector3(p.x, Terrain.height_at(p.x, p.y) + 0.05, p.y)
	c.rotation = Vector3(0.0, atan2(-h.x, -h.y), 0.0)
	c.velocity = Vector3.ZERO
	c.speed = 0.0
