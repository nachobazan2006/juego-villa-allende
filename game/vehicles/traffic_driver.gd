class_name TrafficDriver
extends RefCounted
## Conductor de un auto de la calle: sigue su carril, frena por lo que tenga adelante, cede en los cruces y donde
## los estacionados dejan lugar para uno solo. Maneja con los mismos mandos que el jugador (acelerador y volante).

const LOOK := 26.0          ## m de camino que mira hacia adelante
const COMFORT := 4.0        ## m/s² de frenada normal
const LATERAL := 3.0        ## m/s² cómodos en las curvas

var car: Car
var traffic: Traffic
var net: TrafficNet
var lane := -1              ## último carril agregado al camino
var throttle := 0.0
var steer := 0.0
var limit := 0.0            ## velocidad a la que quiere ir ahora
var pace := 1.0             ## apurado o tranquilo
var still_t := 0.0          ## segundos parado
var rush_t := 0.0           ## asustado: acelera para irse
var shock_t := 0.0          ## quedó duro después de un choque
var _pts := PackedVector2Array()
var _nar := PackedByteArray()
var _spd := PackedFloat32Array()
var _stops: Array[Vector2i] = []   ## (índice de la línea de pare, cruce)
var _i := 0                 ## próximo punto del camino
var _held := -1             ## cruce que tiene tomado
var _inside := -1             # cruce con semáforo que ya empezó a pasar: la luz no lo frena más
var _held_until := 0        ## índice donde lo suelta
var _wait_t := 0.0          ## segundos esperando turno
var _think_t := 0.0
var _blocker: Node3D
var _block_d := INF         ## m hasta lo que lo frena
var _detour := -1           ## índice donde termina el rodeo
var way := PackedVector2Array()       ## por dónde va a pasar, cada 1,6 m desde donde está
var way_box := Rect2()
var waiting := false        ## parado por un semáforo, o en la fila de uno
var _back_t := 0.0          ## marcha atrás para tener lugar


func start(c: Car, t: Traffic, lane_id: int, at: int) -> void:
	car = c
	traffic = t
	net = t.net
	pace = randf_range(0.85, 1.08)
	_think_t = randf() * 0.1
	lane = lane_id
	for k in range(at, net.points[lane].size()):
		_add(net.points[lane][k], net.narrow[lane][k], net.speed[lane])
	_mark_stop()
	_extend()
	_i = 1


func _add(p: Vector2, n: int, v: float) -> void:
	_pts.append(p)
	_nar.append(n)
	_spd.append(v)


func _mark_stop() -> void:
	if net.node[lane] >= 0:
		_stops.append(Vector2i(_pts.size() - 1, net.node[lane]))


func _extend() -> void:
	while _pts.size() - _i < 16:
		var opts := net.next[lane]
		var to := opts[randi() % opts.size()]
		var j := net.join(lane, to)
		if j.drop > 0 and _pts.size() - _i > 4:
			_pts.resize(_pts.size() - j.drop)
			_nar.resize(_pts.size())
			_spd.resize(_pts.size())
			if not _stops.is_empty() and _stops.back().x >= _pts.size():
				var last: Vector2i = _stops.pop_back()
				_stops.append(Vector2i(_pts.size() - 1, last.y))
		for p in j.curve:
			_add(p, 0, net.speed[to])
		lane = to
		for k in range(j.skip, net.points[to].size()):
			_add(net.points[to][k], net.narrow[to][k], net.speed[to])
		_mark_stop()
	if _i > 40:
		var cut := _i - 4
		_pts = _pts.slice(cut)
		_nar = _nar.slice(cut)
		_spd = _spd.slice(cut)
		_i -= cut
		_held_until -= cut
		_detour -= cut
		for k in _stops.size():
			_stops[k].x -= cut


func release() -> void:
	if _held >= 0:
		traffic.leave(_held, self)
		_held = -1
	_inside = -1


## Toma el turno de un cruce; si venía con el de otro pegado, ese lo suelta.
func _hold(node: int) -> void:
	if _held != node:
		release()
	_held = node


## Cada cuadro físico: deja listos `throttle` y `steer` para el auto.
func tick(delta: float) -> void:
	var p3 := car.global_position
	var pos := Vector2(p3.x, p3.z)
	while _i < _pts.size() - 2 and (_pts[_i] - pos).dot(_pts[_i + 1] - _pts[_i - 1]) < 0.0:
		_i += 1
	if _held >= 0 and _i > _held_until:
		release()
	while not _stops.is_empty() and _i > _stops[0].x:
		_stops.pop_front()
	_extend()
	shock_t = maxf(0.0, shock_t - delta)
	rush_t = maxf(0.0, rush_t - delta)
	_think_t -= delta
	if _think_t <= 0.0:
		_think_t += 0.1
		_think(pos)
		var h2 := -car.global_basis.z
		if rush_t <= 0.0 and limit > 3.6 and RoadDetail.hump_near(pos, Vector2(h2.x, h2.z), 11.0):
			limit = 3.6
	still_t = still_t + delta if car.moving() < 0.4 else 0.0
	# volante: apunta a un punto un poco más adelante
	var ahead := 3.0 + car.speed * 0.38
	var goal := _pts[_i]
	var left := ahead - pos.distance_to(goal)
	var k := _i
	while left > 0.0 and k < _pts.size() - 1:
		var seg := _pts[k + 1] - _pts[k]
		var l := seg.length()
		goal = _pts[k] + seg * minf(1.0, left / maxf(l, 0.01))
		left -= l
		k += 1
	var to := goal - pos
	var fwd := -car.global_basis.z
	steer = clampf(-Vector2(fwd.x, fwd.z).angle_to(to) * 2.6, -1.0, 1.0)
	if _back_t > 0.0:
		_back_t -= delta
		steer = 0.0
		throttle = -0.35 if car.speed > -1.8 else 0.0
	elif limit < 0.3:
		throttle = -1.0 if car.speed > 0.4 else 0.0
		if car.speed <= 0.4:
			car.speed = 0.0
	else:
		throttle = clampf((limit - car.speed) * 0.7, -1.0, 1.0 if rush_t > 0.0 else 0.45)
		if throttle < 0.0:
			throttle = maxf(throttle, -0.45) if limit > car.speed - 5.0 else -1.0


static func _vmax(v_end: float, dist: float) -> float:
	return sqrt(v_end * v_end + 2.0 * COMFORT * maxf(dist, 0.0))


func _think(pos: Vector2) -> void:
	if shock_t > 0.0:
		limit = 0.0
		return
	var v := _spd[_i] * pace * (1.5 if rush_t > 0.0 else 1.0)
	# curvas y puntos del camino que siguen
	var samples := PackedVector2Array()
	var dists := PackedFloat32Array()
	var d := pos.distance_to(_pts[_i])
	var prev := pos
	var nar_d := INF
	var here_narrow := _nar[_i] == 1 or _nar[_i - 1] == 1
	var stop_d := INF
	var k := _i
	var walked := 0.0
	while k < _pts.size() - 1 and d < LOOK:
		var a := (_pts[k] - _pts[k - 1]).angle_to(_pts[k + 1] - _pts[k])
		var ds := (_pts[k].distance_to(_pts[k - 1]) + _pts[k + 1].distance_to(_pts[k])) * 0.5
		if absf(a) > 0.03:
			v = minf(v, _vmax(maxf(2.6, sqrt(LATERAL * ds / absf(a))), d - 2.0))
		if _nar[k] == 1 and nar_d == INF:
			nar_d = d
		if not _stops.is_empty() and k == _stops[0].x:
			stop_d = d
		var seg := _pts[k] - prev
		var l := seg.length()
		while walked < d:
			samples.append(prev + seg * clampf((walked - (d - l)) / maxf(l, 0.01), 0.0, 1.0))
			dists.append(walked)
			walked += 1.6
		prev = _pts[k]
		k += 1
		d += _pts[k].distance_to(_pts[k - 1])
	way = samples
	way_box = Rect2(pos, Vector2.ZERO)
	for s in samples:
		way_box = way_box.expand(s)
	# lo que haya adelante
	var nose := car.def.size.z * 0.5
	_blocker = null
	_block_d = INF
	var need := nose + 4.0 + car.speed * car.speed / (2.0 * COMFORT) + 4.0
	for o: Traffic.Obstacle in traffic.obstacles(car, pos):
		var closing := 0.0       # m que el otro necesita para frenar, si viene de frente
		for s in samples.size():
			if dists[s] > need + o.velocity.length_squared() / (2.0 * COMFORT):
				break
			if o.gap(samples[s]) < car.def.size.x * 0.5 + 0.18:
				var dir := (samples[mini(s + 1, samples.size() - 1)] - samples[maxi(s - 1, 0)]).normalized()
				var along := o.velocity.dot(dir)
				if o.is_car and along < 0.0:
					closing = along * along / (2.0 * COMFORT)
				var lim := _vmax(maxf(0.0, along), dists[s] - nose - closing - (1.6 if o.is_car else 2.2))
				if dists[s] - nose < 1.4:
					lim = 0.0
				if lim < v:
					v = lim
					_blocker = o.body
					_block_d = dists[s] - nose
				break
	# recorridos que se cortan: pasa primero el que está más cerca de ese punto
	var cut := traffic.conflict(self)
	if cut >= 0:
		var gap := dists[cut] - nose - 1.8
		v = minf(v, _vmax(0.0, gap) if gap > 0.3 else 0.0)
	# cruce: pasa de a uno, por orden de llegada; con semáforo, según la luz
	var red := false
	if _held >= 0 and not _stops.is_empty() and _stops[0].y == _held and (_inside == _held or _light(_stops[0]) < 0):
		_held_until = _stops[0].x + 4      # dos cruces pegados: sigue con el mismo turno
	elif stop_d < 8.0 + car.speed * 1.3 and _light(_stops[0]) >= 0:
		# semáforo: el amarillo frena sólo al que llega con distancia; el que ya pisó la línea sigue
		var l := _light(_stops[0])
		var room := stop_d - nose - 0.6
		if (l == TrafficLights.RED and room > -1.5) or (l == TrafficLights.YELLOW and room > car.speed * car.speed / (2.0 * COMFORT)):
			v = minf(v, _vmax(0.0, room) if room > 0.3 else 0.0)
			red = true
			_wait_t = 0.0
			release()
		elif traffic.enter(_stops[0].y, self, _wait_t):
			_hold(_stops[0].y)
			_held_until = _stops[0].x + 4
			if stop_d < 3.0:
				_inside = _held
				_wait_t = 0.0
		else:
			# en verde, pero alguien que ya cruza le corta el paso (dobla desde la otra mano)
			v = minf(v, _vmax(0.0, room) if room > 0.3 else 0.0)
			red = true
			_wait_t += 0.1
	elif stop_d < 8.0 + car.speed * 1.3 and _held != _stops[0].y:
		var n := _stops[0].y
		if traffic.take(n, self, _wait_t):
			_hold(n)
			_held_until = _stops[0].x + 4
			_wait_t = 0.0
		else:
			v = minf(v, _vmax(0.0, stop_d - nose - 0.6) if stop_d - nose > 0.9 else 0.0)
			if car.speed < 0.5:
				_wait_t += 0.1
	# paso angosto: si viene alguien de frente, espera antes de meterse
	if not here_narrow and nar_d < 16.0 and still_t < 12.0 and traffic.oncoming(self, _ahead(pos, 42.0)):
		v = minf(v, _vmax(0.0, nar_d - nose - 2.5) if nar_d - nose > 2.8 else 0.0)
	limit = v
	var other := _blocker as Car
	# en la fila del semáforo: el que viene de frente por esa calle no está en la fila
	if not red and other and other.ai and other.ai.waiting and _block_d < 9.0 \
			and other.global_basis.z.dot(car.global_basis.z) > 0.3:
		red = true
	waiting = red
	if waiting:
		still_t = 0.0
		return
	if other and _back_t <= 0.0:
		var left := other.ai == null and not other.driven and other.moving() < 0.3
		if (left and _detour < _i) or still_t > 4.0:
			_unstick(pos, other)


## Lo que le falta recorrer del cruce que tiene adelante o está pasando, y `more` puntos después.
func crossing_path(node: int, more := 0) -> PackedVector2Array:
	var to := _held_until if _held == node else _i
	for s in _stops:
		if s.y != node:
			break
		to = s.x + 4
	return _pts.slice(maxi(_i - 1, 0), mini(to + 1 + more, _pts.size()))


## Luz del cruce que viene (-1 = sin semáforo).
func _light(stop: Vector2i) -> int:
	if traffic.lights == null:
		return -1
	return traffic.lights.light(stop.y, (_pts[stop.x] - _pts[maxi(stop.x - 1, 0)]).normalized())


## Los próximos `reach` metros de camino.
func _ahead(pos: Vector2, reach: float) -> PackedVector2Array:
	var out := PackedVector2Array([pos])
	var d := 0.0
	for k in range(_i, _pts.size()):
		d += out[-1].distance_to(_pts[k])
		out.append(_pts[k])
		if d > reach:
			break
	return out


func in_narrow() -> bool:
	return _nar[_i] == 1 or _nar[_i - 1] == 1


## Detrás de un auto que no se mueve: si está abandonado lo rodea; si es otro del tráfico, al final se dejan pasar.
func _unstick(pos: Vector2, other: Car) -> void:
	if other.ai:
		if still_t > 8.0 and (other.ai.waiting or (other.ai.still_t > 5.0 and get_instance_id() < other.ai.get_instance_id())):
			traffic.pass_through(car, other)
		return
	if other.driven and still_t < 6.0:
		return
	if _block_d < 3.5 and car.speed < 0.5:
		if traffic.clear_behind(car, pos):
			_back_t = 1.6
			still_t = 0.0
			return
	var solids := traffic.obstacles(car, pos)
	var reach := _block_d + car.def.size.z * 0.5 + other.def.size.z + 4.0
	var lead := maxf(_block_d - 0.5, 2.0)
	for side: float in [-1.0, 1.0]:
		for shift: float in [2.4, 3.2]:
			var trial := PackedVector2Array([pos])
			# puntos cada 2 m: sale de a poco, pasa y vuelve a su carril
			var walked := 0.0
			var k := _i
			var from := pos
			var next_at := 2.0
			while k < _pts.size() - 1 and walked < reach + 5.0:
				var seg := _pts[k] - from
				var l := seg.length()
				while next_at <= walked + l and next_at < reach + 5.0:
					var w := smoothstep(0.0, lead, next_at) * (1.0 - smoothstep(reach, reach + 5.0, next_at))
					var dir := seg / maxf(l, 0.01)
					trial.append(from + dir * (next_at - walked) + Vector2(-dir.y, dir.x) * side * shift * w)
					next_at += 2.0
				walked += l
				from = _pts[k]
				k += 1
			var ok := trial.size() > 3
			for j in range(1, trial.size()):
				for o: Traffic.Obstacle in solids:
					if o.gap(trial[j]) < car.def.size.x * 0.5 + 0.2:
						ok = false
			if ok and not traffic.blocked(trial, 1, trial.size(), car):
				_splice(trial, k)
				still_t = 0.0
				return


## Cambia el camino entre donde está y el punto `k` por el desvío.
func _splice(way: PackedVector2Array, k: int) -> void:
	var grow := way.size() - k
	var n := PackedByteArray()
	var v := PackedFloat32Array()
	for j in way.size():
		n.append(0)
		v.append(4.5)
	_pts = way + _pts.slice(k)
	_nar = n + _nar.slice(k)
	_spd = v + _spd.slice(k)
	var keep: Array[Vector2i] = []
	for s in _stops:
		if s.x >= k:
			keep.append(Vector2i(s.x + grow, s.y))
	_stops = keep
	_held_until += grow
	_detour = way.size() - 1
	_i = 1
