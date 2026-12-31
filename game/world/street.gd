class_name Street
extends RefCounted
## Detalles de calle de barrio que manda tools/osm/calle.py ("calle" de cada celda): cables, cestos, pilares, tapas,
## bocas de tormenta, parches, lomos y entradas de auto. Los postes van como "farol" en MultiMesh.

const SHOW_BUMPS := false      ## eran inventados: el relevamiento vial sólo marca una lomada (RoadDetail)

const SPAN := 5                ## tramos por cable


static func add(ground: Meshes.Builder, det: Detalle, boxes: Array, d: Dictionary, center: Vector2, m: Vector2, L: Dictionary, curb: float) -> void:
	for v: Array in d.get("cable", []):
		var a := Vector3(float(v[0]) * m.x, float(v[1]), float(v[2]) * m.y)
		var b := Vector3(float(v[3]) * m.x, float(v[4]), float(v[5]) * m.y)
		var ga := Terrain.height_at(a.x + center.x, a.z + center.y)
		a.y += ga
		b.y += Terrain.height_at(b.x + center.x, b.z + center.y)
		var cut: Meshes.Builder = det.far((a + b) * 0.5)[1]
		if int(v[6]) == 1:
			_cable(cut, a, b, 0.25, 0.022, L)
			continue
		var side := (b - a).cross(Vector3.UP).normalized() * 0.4
		for k in 3:
			_cable(cut, a + side * (k - 1), b + side * (k - 1), 0.5 + 0.09 * k, 0.026, L)
		_cable(cut, a - Vector3.UP * 1.55, b - Vector3.UP * 1.55, 0.8, 0.04, L)            # teléfono y cable, más gordo y flojo
	for v: Array in d.get("entrada", []):
		_drive(ground, v, center, m, L, curb)
	for v: Array in d.get("parche", []):
		var o := _pos(v, center, m, 0.014)
		var f := _dir(float(v[2]), m)
		var x := f * float(v[3]) * 0.5
		var y := Vector3(-f.z, 0, f.x) * float(v[4]) * 0.5
		var k := float(v[5])
		ground.add_quad(o - x - y, o + x - y, o + x + y, o - x + y, Vector3.UP, Color(0.62, 0.62, 0.64) if k < 0.7 else Color(0.86, 0.85, 0.82), L["asphalt"] if k < 0.85 else L["concrete"], 2.0)
	for v: Array in (d.get("lomo", []) if SHOW_BUMPS else []):
		var o := _pos(v, center, m, 0.0)
		var f := _dir(float(v[2]), m)
		var side := Vector3(-f.z, 0, f.x)
		var w := float(v[3])
		var n := maxi(4, roundi(w / 0.8))
		for i in n:
			var a := o + side * (w * (float(i) / n - 0.5))
			var b := o + side * (w * (float(i + 1) / n - 0.5))
			var col := Color(0.95, 0.78, 0.2) if i % 2 == 0 else Color(0.45, 0.45, 0.47)
			var up := Vector3.UP * 0.055
			ground.add_quad(a - f * 0.75, b - f * 0.75, b - f * 0.25 + up, a - f * 0.25 + up, (Vector3.UP - f * 0.1).normalized(), col, L["concrete"], 2.0)
			ground.add_quad(a - f * 0.25 + up, b - f * 0.25 + up, b + f * 0.25 + up, a + f * 0.25 + up, Vector3.UP, col, L["concrete"], 2.0)
			ground.add_quad(a + f * 0.25 + up, b + f * 0.25 + up, b + f * 0.75, a + f * 0.75, (Vector3.UP + f * 0.1).normalized(), col, L["concrete"], 2.0)
	for v: Array in d.get("tapa", []):
		var o := _pos(v, center, m, 0.018)
		var b: Meshes.Builder = det.near(o)[0]
		_disc(b, o, 0.42, Color(0.72, 0.71, 0.69), L["concrete"])
		_disc(b, o + Vector3.UP * 0.006, 0.31, Color(0.42, 0.4, 0.38), L["metal"])
	for v: Array in d.get("boca", []):
		var o := _pos(v, center, m, 0.02)
		var f := _dir(float(v[2]), m)
		var b: Meshes.Builder = det.near(o)[0]
		var bs := Basis(f, Vector3.UP, f.cross(Vector3.UP))
		b.add_box(o + Vector3.UP * 0.002, Vector3(1.1, 0.02, 0.42), Color(0.24, 0.24, 0.25), bs, L["plain"])
		for i in 7:
			b.add_box(o + f * (-0.45 + 0.15 * i) + Vector3.UP * 0.014, Vector3(0.05, 0.02, 0.42), Color(0.5, 0.48, 0.46), bs, L["metal"], 1.0)
	for v: Array in d.get("cesto", []):
		_basket(det, _pos(v, center, m, curb), _dir(float(v[2]), m), L)
	for v: Array in d.get("pilar", []):
		# pilar de luz y gas en la línea municipal
		var o := _pos(v, center, m, 0.0)
		var f := _dir(float(v[2]), m)
		var b: Meshes.Builder = det.near(o)[0]
		var bs := Basis(Vector3(-f.z, 0, f.x), Vector3.UP, f)
		var brick := absi(hash(v[0])) % 2 == 0
		b.add_box(o + Vector3.UP * 0.85, Vector3(0.5, 1.7, 0.4), Color(0.98, 0.95, 0.92) if brick else Color(0.93, 0.91, 0.87), bs, L["brick"] if brick else L["plaster"], 1.5)
		b.add_box(o + Vector3.UP * 1.3 + f * 0.2, Vector3(0.3, 0.42, 0.05), Color(0.7, 0.71, 0.73), bs, L["plain"])
		b.add_box(o + Vector3.UP * 0.45 + f * 0.2, Vector3(0.38, 0.5, 0.04), Color(0.58, 0.6, 0.62), bs, L["metal"], 1.0)
		b.add_cylinder(o + Vector3.UP * 1.7, 0.03, 1.6, 5, Color(0.55, 0.56, 0.58), L["plain"])
		CellBuilder.maybe_solid(boxes, o + Vector3.UP * 0.85, Vector3(0.4, 1.7, 0.5), atan2(-f.z, f.x), o.y)


static func _pos(v: Array, center: Vector2, m: Vector2, lift: float) -> Vector3:
	var p := Vector2(float(v[0]), float(v[1])) * m
	return Vector3(p.x, Terrain.height_at(p.x + center.x, p.y + center.y) + lift, p.y)


static func _dir(a: float, m: Vector2) -> Vector3:
	return Vector3(cos(a) * m.x, 0, sin(a) * m.y)


## Cable con comba: dos cintas cruzadas, para que se vea igual de costado que de abajo.
static func _cable(cut: Meshes.Builder, a: Vector3, b: Vector3, sag: float, thick: float, L: Dictionary) -> void:
	var col := Color(0.16, 0.16, 0.17)
	var side := (b - a).cross(Vector3.UP).normalized() * thick * 0.5
	var up := Vector3.UP * thick * 0.5
	var p := a
	for i in SPAN:
		var t := float(i + 1) / SPAN
		var q := a.lerp(b, t) - Vector3.UP * sag * 4.0 * t * (1.0 - t)
		cut.add_quad(p - side, q - side, q + side, p + side, Vector3.UP, col, L["plain"])
		cut.add_quad(p - up, q - up, q + up, p + up, side.normalized(), col, L["plain"])
		p = q


static func _disc(b: Meshes.Builder, o: Vector3, r: float, col: Color, lay: int) -> void:
	for i in 10:
		var a := TAU * i / 10.0
		var c := TAU * (i + 1) / 10.0
		b.add_tri(o, o + Vector3(cos(a), 0, sin(a)) * r, o + Vector3(cos(c), 0, sin(c)) * r, Vector3.UP, col, lay, 1.0)


## Huella de cemento de la casa al cordón, con la rampita sobre la cuneta.
static func _drive(ground: Meshes.Builder, v: Array, center: Vector2, m: Vector2, L: Dictionary, curb: float) -> void:
	var o := _pos(v, center, m, 0.0)
	var n := Vector3(float(v[2]) * m.x, 0, float(v[3]) * m.y)
	var side := Vector3(-n.z, 0, n.x) * 1.3
	var d0 := float(v[4])
	var d1 := float(v[5])
	var col := Color(0.82, 0.81, 0.78)
	var pts := [[0.0, 0.02], [d0, 0.02], [d0 + 0.02, curb + 0.012], [d1 - 0.5, curb + 0.012], [d1 + 0.3, 0.012]]
	for i in pts.size() - 1:
		var a := o + n * float(pts[i][0]) + Vector3.UP * float(pts[i][1])
		var b := o + n * float(pts[i + 1][0]) + Vector3.UP * float(pts[i + 1][1])
		if a.distance_to(b) > 0.03:
			ground.add_quad(a - side, a + side, b + side, b - side, Vector3.UP, col, L["concrete"], 3.0)


## Cesto elevado de hierro para las bolsas, a veces con una bolsa adentro.
static func _basket(det: Detalle, o: Vector3, f: Vector3, L: Dictionary) -> void:
	var near := det.near(o)
	var b: Meshes.Builder = near[0]
	var x := Vector3(-f.z, 0, f.x)
	var pick := absi(hash(Vector2i(roundi(o.x * 10), roundi(o.z * 10))))
	var col: Color = [Color(0.3, 0.38, 0.32), Color(0.62, 0.62, 0.62), Color(0.26, 0.26, 0.28), Color(0.55, 0.3, 0.22)][pick % 4]
	b.add_box(o + Vector3.UP * 0.5, Vector3(0.05, 1.0, 0.05), col, Basis.IDENTITY, L["plain"])
	var bs := Basis(x, Vector3.UP, f)
	b.add_box(o + Vector3.UP * 1.0, Vector3(0.7, 0.03, 0.45), col, bs, L["plain"])
	var c := o + Vector3.UP * 1.19
	for s: Array in [[f, 0.225, x, 0.7], [-f, 0.225, x, 0.7], [x, 0.35, f, 0.45], [-x, 0.35, f, 0.45]]:
		Detalle.sticker(near[1], c + (s[0] as Vector3) * float(s[1]), s[0], s[2], s[3], 0.38, Color.WHITE, L["reja"], [0.0, float(s[3]) * 1.6, 0.0, 1.0])
	if pick % 5 < 2:
		b.add_lathe([Vector4(0, 0.14, 0.12, 0), Vector4(0.16, 0.2, 0.17, 0), Vector4(0.34, 0.07, 0.07, 0), Vector4(0.42, 0.1, 0.1, 0)], 6,
			Color(0.13, 0.13, 0.15) if pick % 2 == 0 else Color(0.86, 0.87, 0.88), L["plain"], 1.0, 1.0, 0.0, TAU, Transform3D(Basis.IDENTITY, o + Vector3.UP * 1.02))
