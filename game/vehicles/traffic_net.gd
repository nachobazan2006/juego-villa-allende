class_name TrafficNet
extends RefCounted
## Carriles por donde circulan los autos (generados por tools/osm/traffic.py): mano derecha y sentidos de OSM.

var points: Array[PackedVector2Array] = []
var narrow: Array[PackedByteArray] = []   ## 1 = hay un estacionado al lado: entra un solo auto
var next: Array[PackedInt32Array] = []
var node := PackedInt32Array()            ## cruce al final del carril (-1 = sigue sin cruce)
var grid := SpotGrid.new()                 ## carril * LANE + punto, por zona
const LANE := 4096
var speed := PackedFloat32Array()         ## m/s


static func from_dict(d: Dictionary) -> TrafficNet:
	var t := TrafficNet.new()
	for l: Dictionary in d.get("lanes", []):
		var raw: Array = l["p"]
		var p := PackedVector2Array()
		for i in range(0, raw.size(), 2):
			p.append(Vector2(float(raw[i]), float(raw[i + 1])))
		for i in range(1, p.size() - 2):
			t.grid.add(p[i], t.points.size() * LANE + i)
		t.points.append(p)
		var n := PackedByteArray()
		for v: Variant in l["n"]:
			n.append(int(v))
		t.narrow.append(n)
		var to := PackedInt32Array()
		for v: Variant in l["to"]:
			to.append(int(v))
		t.next.append(to)
		t.node.append(int(l["node"]))
		t.speed.append(float(l["v"]))
	return t


## Lugar contra el cordón, a la derecha de un carril de avenida, para dejar un auto sin tapar el paso.
## Devuelve [posición, dirección] o vacío.
func curb(near: Vector2, min_d := 4.0, max_d := 30.0) -> PackedVector2Array:
	var best := PackedVector2Array()
	var best_d := max_d
	for l in points.size():
		if speed[l] < 11.0:
			continue
		var p := points[l]
		for i in range(2, p.size() - 2):
			var dir := (p[i + 1] - p[i - 1]).normalized()
			var c := p[i] + Vector2(-dir.y, dir.x) * 2.15
			var d := c.distance_to(near)
			if d < min_d or d >= best_d:
				continue
			var free := true
			for o in points.size():
				if o != l:
					for q in points[o]:
						if q.distance_squared_to(c) < 16.0:
							free = false
							break
			if free:
				best_d = d
				best = PackedVector2Array([c, dir])
	return best


## Cómo se pasa de un carril al siguiente: puntos que se saltean al final de `a` y al principio de `b`, y la curva del medio.
class Join:
	var drop := 0
	var skip := 0
	var curve := PackedVector2Array()


func join(a: int, b: int) -> Join:
	var j := Join.new()
	var pa := points[a]
	var pb := points[b]
	var d0 := (pa[pa.size() - 1] - pa[pa.size() - 2]).normalized()
	var d1 := (pb[1] - pb[0]).normalized()
	var turn := absf(d0.angle_to(d1))
	var p0 := pa[pa.size() - 1]
	var p3 := pb[0]
	# doblar pide lugar: si los carriles se tocan, la curva empieza antes y termina después
	if turn > 0.8 and p0.distance_to(p3) < 4.5:
		if pa.size() > 3:
			j.drop = 1
			p0 = pa[pa.size() - 2]
			d0 = (p0 - pa[pa.size() - 3]).normalized()
		j.skip = 1
		p3 = pb[1]
		if pb.size() > 2:
			d1 = (pb[2] - pb[1]).normalized()
	var d := p0.distance_to(p3)
	if d < 2.5:
		return j
	var back := d0.dot(d1) < -0.5
	var h := maxf(d * 0.6, 5.0) if back else d * 0.4
	var n := maxi(2, int(d / 2.0)) if not back else 6
	for k in range(1, n):
		j.curve.append(p0.bezier_interpolate(p0 + d0 * h, p3 - d1 * h, p3, float(k) / n))
	return j
