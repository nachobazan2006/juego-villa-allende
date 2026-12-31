class_name RaceRoute
extends RefCounted
## Recorrido de una carrera sobre los carriles de TrafficNet: el camino más corto entre dos puntos, en tramos de STEP
## metros, con el lugar que hay a cada costado y la velocidad que aguanta cada curva.

const STEP := 3.0
const LANE_MIN := 3.0          ## m entre los dos carriles de una mano: de 4,5 a 7 según la calle
const LANE_MAX := 8.0
const LATERAL := 7.0           ## m/s² en las curvas (el tránsito común usa 3)
const BRAKE := 8.0

var pts := PackedVector2Array()
var left := PackedFloat32Array()     ## m libres a la izquierda y a la derecha del camino
var right := PackedFloat32Array()
var fast := PackedFloat32Array()     ## m/s máximos en cada punto


static func build(net: TrafficNet, from: Vector2, to: Vector2) -> RaceRoute:
	var a := _nearest(net, from)
	var b := _nearest(net, to)
	var lanes := _path(net, a.x, b.x)
	if lanes.is_empty():
		push_error("No hay camino para la carrera de %s a %s" % [from, to])
		return null
	var raw := PackedVector2Array()
	for k in lanes.size():
		var l := lanes[k]
		var p := net.points[l]
		var i0 := a.y if k == 0 else 0
		if k > 0:
			var j := net.join(lanes[k - 1], l)
			raw.resize(maxi(1, raw.size() - j.drop))
			raw.append_array(j.curve)
			i0 = j.skip
		var i1 := b.y + 1 if k == lanes.size() - 1 else p.size()
		for i in range(i0, i1):
			raw.append(p[i])
	var r := RaceRoute.new()
	r._resample(raw)
	r._measure(net)
	return r


static func _nearest(net: TrafficNet, p: Vector2) -> Vector2i:
	var best := Vector2i.ZERO
	var bd := INF
	for l in net.points.size():
		for i in net.points[l].size():
			var d := net.points[l][i].distance_squared_to(p)
			if d < bd:
				bd = d
				best = Vector2i(l, i)
	return best


static func _path(net: TrafficNet, a: int, b: int) -> PackedInt32Array:
	var cost := {a: 0.0}
	var from := {}
	var todo := [a]
	while not todo.is_empty():
		var at: int = todo[0]
		for l: int in todo:
			if cost[l] < cost[at]:
				at = l
		if at == b:
			break
		todo.erase(at)
		for n in net.next[at]:
			var c: float = cost[at] + _long(net.points[n]) + net.points[at][-1].distance_to(net.points[n][0])
			if not cost.has(n) or c < cost[n]:
				cost[n] = c
				from[n] = at
				if n not in todo:
					todo.append(n)
	var out := PackedInt32Array()
	if a != b and not from.has(b):
		return out
	var k := b
	while k != a:
		out.append(k)
		k = from[k]
	out.append(a)
	out.reverse()
	return out


static func _long(p: PackedVector2Array) -> float:
	var d := 0.0
	for i in range(1, p.size()):
		d += p[i].distance_to(p[i - 1])
	return d


func _resample(raw: PackedVector2Array) -> void:
	for pass_i in 2:
		var s := raw.duplicate()
		for i in range(1, raw.size() - 1):
			s[i] = raw[i] * 0.5 + (raw[i - 1] + raw[i + 1]) * 0.25
		raw = s
	pts.append(raw[0])
	var left_over := STEP
	for i in range(1, raw.size()):
		var d := raw[i].distance_to(raw[i - 1])
		var at := left_over
		while at <= d:
			pts.append(raw[i - 1].lerp(raw[i], at / d))
			at += STEP
		left_over = at - d


func _measure(net: TrafficNet) -> void:
	var n := pts.size()
	for i in n:
		var side := _right(i)
		var dir := heading(i * STEP)
		var room := [0.0, 0.0]
		for spot: int in net.grid.around(pts[i], LANE_MAX):
			var l := spot / TrafficNet.LANE
			var k := spot % TrafficNet.LANE
			var q := net.points[l][k]
			if (net.points[l][k + 1] - net.points[l][k - 1]).normalized().dot(dir) < 0.8:
				continue
			var to := q - pts[i]
			var w := absf(to.dot(side))
			if absf(to.dot(dir)) < 2.4 and w > LANE_MIN and w < LANE_MAX:
				room[1 if to.dot(side) > 0.0 else 0] = w
		left.append(room[0])
		right.append(room[1])
		var a := (pts[i] - pts[maxi(i - 2, 0)]).angle_to(pts[mini(i + 2, n - 1)] - pts[i])
		fast.append(sqrt(LATERAL * STEP * 2.0 / maxf(absf(a), 0.02)))
	for side_room: PackedFloat32Array in [left, right]:
		_fill(side_room)
	for i in range(n - 2, -1, -1):
		fast[i] = minf(fast[i], sqrt(fast[i + 1] * fast[i + 1] + 2.0 * BRAKE * STEP))


## En los cruces los carriles se cortan: si hay lugar antes y después, también en el medio.
func _fill(a: PackedFloat32Array) -> void:
	var last := -1
	for i in a.size():
		if a[i] > 0.0:
			if last >= 0 and i - last <= 14:
				for k in range(last + 1, i):
					a[k] = lerpf(a[last], a[i], float(k - last) / (i - last))
			last = i


func length() -> float:
	return (pts.size() - 1) * STEP


func heading(s: float) -> Vector2:
	var i := clampi(int(s / STEP), 0, pts.size() - 2)
	return (pts[i + 1] - pts[i]).normalized()


func _right(i: int) -> Vector2:
	var d := heading(i * STEP)
	return Vector2(-d.y, d.x)


## Punto a `s` metros de la largada, corrido `off` metros a la derecha.
func at(s: float, off := 0.0) -> Vector2:
	var f := clampf(s / STEP, 0.0, pts.size() - 1.001)
	var i := int(f)
	return pts[i].lerp(pts[i + 1], f - i) + _right(i) * off


## Cuánto se puede correr a los costados: (mínimo, máximo).
func room(s: float) -> Vector2:
	var i := clampi(int(s / STEP), 0, pts.size() - 1)
	return Vector2(-left[i] - 1.1, right[i] + 1.1)


func speed(s: float) -> float:
	return fast[clampi(int(s / STEP), 0, pts.size() - 1)]


## (metros recorridos, distancia al camino) buscando cerca de `hint`; con hint < 0 busca en todo.
func project(p: Vector2, hint := -1.0, reach := 45.0) -> Vector2:
	var i0 := 0
	var i1 := pts.size() - 1
	if hint >= 0.0:
		i0 = clampi(int((hint - reach) / STEP), 0, i1 - 1)
		i1 = clampi(int((hint + reach) / STEP), i0 + 1, i1)
	var best := Vector2(0.0, INF)
	for i in range(i0, i1):
		var q := Geometry2D.get_closest_point_to_segment(p, pts[i], pts[i + 1])
		var d := q.distance_to(p)
		if d < best.y:
			best = Vector2(i * STEP + q.distance_to(pts[i]), d)
	return best


## Corrimiento con signo de un punto respecto del camino, a la altura `s`.
func side(p: Vector2, s: float) -> float:
	return (p - at(s)).dot(_right(clampi(int(s / STEP), 0, pts.size() - 2)))
