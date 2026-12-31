class_name StreetGraph
extends RefCounted
## Camino más corto por las calles, sobre los carriles del tránsito (se puede ir en los dos sentidos).

var net: TrafficNet
var _star := AStar2D.new()
var _first := PackedInt32Array()      ## primer id de cada carril


static func make(n: TrafficNet) -> StreetGraph:
	var g := StreetGraph.new()
	g.net = n
	var id := 0
	for l in n.points.size():
		g._first.append(id)
		for k in n.points[l].size():
			g._star.add_point(id, n.points[l][k])
			if k > 0:
				g._star.connect_points(id - 1, id)
			id += 1
	for l in n.points.size():
		for to in n.next[l]:
			g._star.connect_points(g._first[l] + n.points[l].size() - 1, g._first[to])
	return g


func nearest(p: Vector2) -> Vector2:
	return _star.get_point_position(_star.get_closest_point(p))


func path(from: Vector2, to: Vector2) -> PackedVector2Array:
	return _star.get_point_path(_star.get_closest_point(from), _star.get_closest_point(to))


static func length(p: PackedVector2Array) -> float:
	var d := 0.0
	for i in range(1, p.size()):
		d += p[i].distance_to(p[i - 1])
	return d
