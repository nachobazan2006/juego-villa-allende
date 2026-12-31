class_name WalkNet
extends RefCounted
## Red por donde caminan los peatones (veredas, cruces y pisos del predio), generada por tools/osm/walk.py.

var points := PackedVector2Array()
var links: Array[PackedInt32Array] = []
var seats: Array[Seat] = []
var stops: Array = []          ## refugios de colectivo {p: [[x, z]], dir, n} (tools/osm/paradas.py)
var grid := SpotGrid.new()     ## índices de points por zona
var _cross: Dictionary = {}   # Vector2i(menor, mayor) -> true


static func from_dict(d: Dictionary) -> WalkNet:
	var w := WalkNet.new()
	var p: Array = d.get("p", [])
	for i in range(0, p.size(), 2):
		w.points.append(Vector2(float(p[i]), float(p[i + 1])))
		w.grid.add(w.points[-1], w.points.size() - 1)
		w.links.append(PackedInt32Array())
	for key: String in ["e", "cross"]:
		var e: Array = d.get(key, [])
		for i in range(0, e.size(), 2):
			var a := int(e[i])
			var b := int(e[i + 1])
			w.links[a].append(b)
			w.links[b].append(a)
			if key == "cross":
				w._cross[Vector2i(mini(a, b), maxi(a, b))] = true
	return w


func is_crossing(a: int, b: int) -> bool:
	return _cross.has(Vector2i(mini(a, b), maxi(a, b)))


func nearest(p: Vector2) -> int:
	var best := -1
	var bd := INF
	for i in points.size():
		var d := points[i].distance_squared_to(p)
		if d < bd:
			bd = d
			best = i
	return best


## Siguiente punto paseando: prefiere seguir derecho y cruza la calle sólo a veces.
func next_stroll(prev: int, at: int) -> int:
	var opts := links[at]
	var best := prev if prev >= 0 else at
	var best_s := -INF
	var dir := (points[at] - points[prev]).normalized() if prev >= 0 else Vector2.ZERO
	for n in opts:
		if n == prev:
			continue
		var s := dir.dot((points[n] - points[at]).normalized()) + randf() * 0.9
		if is_crossing(at, n):
			s -= 0.75
		if s > best_s:
			best_s = s
			best = n
	return best


## Siguiente punto escapando de `from`.
func next_away(at: int, from: Vector2) -> int:
	var best := at
	var best_s := -INF
	var here := points[at].distance_to(from)
	for n in links[at]:
		var s := points[n].distance_to(from) - here
		if s > best_s:
			best_s = s
			best = n
	return best
