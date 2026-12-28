class_name Autopilot
extends RefCounted
## Recorrido automático sobre el grafo vial. En modo simulado el grafo se replica en cada baldosa
## (espejado) y se une en los bordes. Elige destinos lejanos al azar (semilla fija) y va por BFS.

var nodes: Dictionary = {}  # String -> Vector2
var adj: Dictionary = {}  # String -> Array[String]
var rng := RandomNumberGenerator.new()
var path: Array[Vector2] = []
var pos := Vector2.ZERO
var heading := Vector2(0, -1)
var _current := ""


func setup(zone: ZoneData, streamer: CellStreamer, seed_value: int) -> void:
	rng.seed = seed_value
	var n := zone.cells_per_side
	var tiles := Vector2i(1, 1)
	var t0 := Vector2i.ZERO
	if streamer.simulated:
		tiles = Vector2i(streamer.grid.x / n, streamer.grid.y / n)
		t0 = -Vector2i(streamer.offset_cells.x / n, streamer.offset_cells.y / n)
	var half := zone.size_m * 0.5
	for ty in range(t0.y, t0.y + tiles.y):
		for tx in range(t0.x, t0.x + tiles.x):
			var mx := absi(tx) % 2 == 1
			var mz := absi(ty) % 2 == 1
			var off := Vector2(tx * zone.size_m, ty * zone.size_m)
			for k: String in zone.graph_nodes:
				var p: Vector2 = zone.graph_nodes[k]
				var q := Vector2(-p.x if mx else p.x, -p.y if mz else p.y) + off
				var id := "%d,%d,%s" % [tx, ty, k]
				nodes[id] = q
				adj[id] = []
			for e: Variant in zone.graph_edges:
				var ea: Array = e
				var a := "%d,%d,%s" % [tx, ty, ea[0]]
				var b := "%d,%d,%s" % [tx, ty, ea[1]]
				(adj[a] as Array).append(b)
				(adj[b] as Array).append(a)
			# Unión con la baldosa vecina (+x y +z): el mismo nodo de borde en la copia espejada.
			for k: String in zone.border_nodes:
				if not zone.graph_nodes.has(k):
					continue
				var p: Vector2 = zone.graph_nodes[k]
				var q := Vector2(-p.x if mx else p.x, -p.y if mz else p.y)
				var id := "%d,%d,%s" % [tx, ty, k]
				if q.x > half - 40.0 and tx + 1 < t0.x + tiles.x:
					_link(id, "%d,%d,%s" % [tx + 1, ty, k])
				if q.y > half - 40.0 and ty + 1 < t0.y + tiles.y:
					_link(id, "%d,%d,%s" % [tx, ty + 1, k])


func _link(a: String, b: String) -> void:
	if adj.has(a) and adj.has(b):
		(adj[a] as Array).append(b)
		(adj[b] as Array).append(a)


func start_near(p: Vector2) -> void:
	var best := ""
	var bd := INF
	for k: String in nodes:
		var d: float = (nodes[k] as Vector2).distance_squared_to(p)
		if d < bd and not (adj[k] as Array).is_empty():
			bd = d
			best = k
	_current = best
	pos = nodes[best]
	_new_route()


func _new_route() -> void:
	var keys := nodes.keys()
	for attempt in 30:
		var goal: String = keys[rng.randi() % keys.size()]
		if (nodes[goal] as Vector2).distance_to(pos) < 300.0:
			continue
		var route := _bfs(_current, goal)
		if route.size() > 2:
			path.clear()
			for id: String in route:
				path.append(nodes[id])
			_current = goal
			return
	# sin ruta: dar media vuelta por un vecino
	var nb: Array = adj[_current]
	if not nb.is_empty():
		_current = nb[0]
		path = [nodes[_current]]


func _bfs(a: String, b: String) -> Array[String]:
	var prev := {a: ""}
	var queue: Array[String] = [a]
	var head := 0
	while head < queue.size():
		var cur := queue[head]
		head += 1
		if cur == b:
			break
		for nb: String in adj[cur]:
			if not prev.has(nb):
				prev[nb] = cur
				queue.append(nb)
	var out: Array[String] = []
	if not prev.has(b):
		return out
	var c := b
	while c != "":
		out.push_front(c)
		c = prev[c]
	return out


## Avanza 'dist' metros por la ruta; devuelve la posición nueva.
func advance(dist: float) -> Vector2:
	while dist > 0.0:
		if path.is_empty():
			_new_route()
			if path.is_empty():
				return pos
		var to := path[0] - pos
		var l := to.length()
		if l <= dist:
			pos = path[0]
			path.pop_front()
			dist -= l
		else:
			pos += to / l * dist
			dist = 0.0
	if not path.is_empty() and path[0].distance_to(pos) > 0.5:
		heading = heading.lerp((path[0] - pos).normalized(), 0.15).normalized()
	return pos
