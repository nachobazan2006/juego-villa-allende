class_name TrafficLights
extends Node3D
## Semáforos (zone.json, "semaforos"): prende las luces y le dice al tráfico si puede pasar. Los postes son parte del mapa.
## Cada cruce alterna la avenida y la transversal: verde, amarillo y un momento todo en rojo.

const GREEN_MAIN := 15.0
const GREEN_SIDE := 10.0
const AMBER := 3.0
const CLEAR := 1.5
const CYCLE := GREEN_MAIN + GREEN_SIDE + 2.0 * (AMBER + CLEAR)
const REACH := 17.0            ## m del centro del cruce al final de un carril que le toca
enum { GREEN, YELLOW, RED }
const COLORS := [Color(0.25, 1.0, 0.45), Color(1.0, 0.72, 0.15), Color(1.0, 0.14, 0.1)]


class Crossing:
	var center := Vector2.ZERO
	var axis := Vector2.RIGHT
	var shift := 0.0
	var lamps: Array = [[], []]     ## [avenida, transversal] -> [verde, amarillo, rojo]
	var shown := [-1, -1]


var crossings: Array[Crossing] = []
var _t := 0.0
var _by_node: Dictionary = {}       ## cruce del tráfico -> Crossing
var _off: Array[StandardMaterial3D] = []
var _on: Array[StandardMaterial3D] = []


func setup(list: Array, net: TrafficNet) -> void:
	for c in COLORS:
		_on.append(Meshes.emissive_material(c, 2.6))
		_off.append(Meshes.emissive_material(c * 0.16, 0.0))
	for d: Dictionary in list:
		var x := Crossing.new()
		x.center = Vector2(float(d["centro"][0]), float(d["centro"][1]))
		x.axis = Vector2(float(d["eje"][0]), float(d["eje"][1])).normalized()
		x.shift = float(d["desfase"])
		_build(x, d["postes"])
		crossings.append(x)
		for l in net.points.size():
			if net.node[l] >= 0 and net.points[l][-1].distance_to(x.center) < REACH:
				_by_node[net.node[l]] = x
	_refresh()


func _build(x: Crossing, posts: Array) -> void:
	for phase in 2:
		for k in 3:
			var b := Meshes.Builder.new()
			for p: Array in posts:
				var r := x.axis * float(p[2])
				var f := Vector2(-r.y, r.x)
				var o := Vector3(float(p[0]), Terrain.height_at(float(p[0]), float(p[1])), float(p[1])) - Vector3(x.center.x, 0.0, x.center.y)
				var right := Vector3(r.x, 0.0, r.y)
				var front := Vector3(f.x, 0.0, f.y)
				# [z hacia la calzada, y de abajo]: caja de la columna y caja del brazo, o las que diga el poste
				for h: Array in (p[3] if p.size() > 3 else [[0.0, 2.6], [3.0, 4.6]]):
					if phase == 1 and float(h[0]) > 0.0:
						continue       # la del brazo sólo mira a la avenida
					var at := o + front * float(h[0]) + Vector3.UP * (float(h[1]) + 0.19 + k * 0.29)
					var n := right if phase == 0 else front
					b.add_box(at, Vector3(0.38, 0.19, 0.19), Color.WHITE, Basis(n, Vector3.UP, n.cross(Vector3.UP)))
			var m := ArrayMesh.new()
			m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b.arrays())
			var mi := MeshInstance3D.new()
			mi.mesh = m
			mi.position = Vector3(x.center.x, 0.0, x.center.y)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = 220.0
			mi.material_override = _off[k]
			add_child(mi)
			(x.lamps[phase] as Array).append(mi)


func _physics_process(delta: float) -> void:
	_t = fposmod(_t + delta, CYCLE)
	_refresh()


func _refresh() -> void:
	for x in crossings:
		for phase in 2:
			var s := state(x, phase)
			if s == x.shown[phase]:
				continue
			x.shown[phase] = s
			for k in 3:
				(x.lamps[phase][k] as MeshInstance3D).material_override = _on[k] if k == s else _off[k]


## Luz de la avenida (0) o de la transversal (1).
func state(x: Crossing, phase: int) -> int:
	var t := fposmod(_t - x.shift, CYCLE)
	if phase == 1:
		t = fposmod(t - GREEN_MAIN - AMBER - CLEAR, CYCLE)
	var g := GREEN_MAIN if phase == 0 else GREEN_SIDE
	return GREEN if t < g else (YELLOW if t < g + AMBER else RED)


## Luz para el que llega a ese cruce en esa dirección; -1 = no hay semáforo.
func light(node: int, dir: Vector2) -> int:
	var x: Crossing = _by_node.get(node)
	return -1 if x == null else state(x, 0 if absf(dir.dot(x.axis)) > 0.7 else 1)
