class_name CarBody
extends RefCounted
## Dibuja la carrocería a partir de un CarDef: secciones que van de la trompa a la cola con pasarruedas recortados,
## cabina con vidrios, paragolpes, ópticas, juntas de puertas y ruedas. Una sola geometría por modelo.
## Superficies: 0 chapa, 1 plásticos y gomas, 2 vidrios.

const DARK := Color(0.07, 0.07, 0.075)
const RIM := Color(0.62, 0.63, 0.65)

static var _cache: Dictionary = {}
static var _paints: Dictionary = {}
static var _mats: Array[StandardMaterial3D] = []


class Part:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()

	## Triángulo con normales por vértice; se ordena solo para mirar hacia ellas.
	func tri(a: Vector3, b: Vector3, d: Vector3, na: Vector3, nb: Vector3, nd: Vector3, col: Color) -> void:
		if (b - a).cross(d - a).dot(na + nb + nd) > 0.0:
			v.append_array([a, d, b])
			n.append_array([na, nd, nb])
		else:
			v.append_array([a, b, d])
			n.append_array([na, nb, nd])
		c.append_array([col, col, col])

	func quad(a: Vector3, b: Vector3, d: Vector3, e: Vector3, nn: Vector3, col: Color) -> void:
		tri(a, b, d, nn, nn, nn, col)
		tri(a, d, e, nn, nn, nn, col)

	func box(o: Vector3, s: Vector3, col: Color) -> void:
		var h := s * 0.5
		for ax in 3:
			for sg: float in [-1.0, 1.0]:
				var nn := Vector3.ZERO
				nn[ax] = sg
				var p := Vector3.ZERO
				var q := Vector3.ZERO
				p[(ax + 1) % 3] = h[(ax + 1) % 3]
				q[(ax + 2) % 3] = h[(ax + 2) % 3]
				var m := o + nn * h[ax]
				quad(m - p - q, m + p - q, m + p + q, m - p + q, nn, col)

	func append(o: Part, t: Transform3D) -> void:
		for i in o.v.size():
			v.append(t * o.v[i])
			n.append((t.basis * o.n[i]).normalized())
		c.append_array(o.c)

	func arrays() -> Array:
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = v
		a[Mesh.ARRAY_NORMAL] = n
		a[Mesh.ARRAY_COLOR] = c
		return a


## {"parked": malla completa con ruedas, "body": sin ruedas, "wheel": rueda, "heads"/"tails": ópticas}
static func get_meshes(def: CarDef) -> Dictionary:
	if def.bike:
		return MotoBody.get_meshes(def)
	if not _cache.has(def):
		_cache[def] = _build(def)
	return _cache[def]


## Se aplica sólo a la superficie 0. Las abolladuras conservan el color de cada instancia.
static func paint_material(color: Color) -> StandardMaterial3D:
	if not _paints.has(color):
		var mat := materials()[0].duplicate() as StandardMaterial3D
		mat.albedo_color = color
		for n: String in ParkedCars.WORN:
			if ParkedCars.PAINTS[n] == color:
				mat.roughness = 0.68
				mat.metallic_specular = 0.25
		_paints[color] = mat
	return _paints[color]


## 0 chapa brillante, 1 mate, 2 vidrio. Los reflejos son del cielo: no cuestan una pasada extra.
static func materials() -> Array[StandardMaterial3D]:
	if _mats.is_empty():
		for i in 3:
			var m := StandardMaterial3D.new()
			m.vertex_color_use_as_albedo = true
			m.vertex_color_is_srgb = true
			m.roughness = [0.32, 0.77, 0.18][i]
			m.metallic = [0.18, 0.0, 0.22][i]
			m.metallic_specular = [0.55, 0.2, 0.55][i]
			_mats.append(m)
	return _mats


static func to_mesh(parts: Array[Part]) -> ArrayMesh:
	var m := ArrayMesh.new()
	for i in parts.size():
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts[i].arrays())
		m.surface_set_material(i, materials()[i])
	return m


static func wheel_spots(def: CarDef) -> Array[Vector3]:
	if def.bike:
		return [Vector3(0, def.wheel_r, def.axle_front * def.size.z), Vector3(0, def.wheel_r, def.axle_rear * def.size.z)]
	var x := def.size.x * 0.5 - 0.13
	var out: Array[Vector3] = []
	for z: float in [def.axle_front * def.size.z, def.axle_rear * def.size.z]:
		for sx: float in [-1.0, 1.0]:
			out.append(Vector3(sx * x, def.wheel_r, z))
	return out


## Posición a lo largo (m) de la bisagra y del cierre de la puerta delantera.
static func door_span(d: CarDef) -> Vector2:
	var t0 := d.cowl + 0.035
	var t1 := 0.05 if d.cargo else minf(d.roof_rear + 0.045, d.axle_rear - 0.055)
	return Vector2(t0, t1 if (d.windows < 2 or d.open_bed) else (t0 + t1) * 0.5) * d.size.z


## Puerta del conductor para la animación del robo: {"door": hoja con origen en la bisagra, "hole": hueco oscuro}.
static func door_meshes(d: CarDef) -> Dictionary:
	var paint := Part.new()
	var trim := Part.new()
	var glass := Part.new()
	var hole := Part.new()
	var span := door_span(d)
	var out := Vector3.LEFT
	var hinge := Vector3(-d.size.x * 0.5, 0, span.x)
	const N := 5
	for i in N:
		var a := _section(d, lerpf(span.x, span.y, float(i) / N) / d.size.z)
		var b := _section(d, lerpf(span.x, span.y, float(i + 1) / N) / d.size.z)
		for j in 4:
			var q: Array[Vector3] = [a[j], b[j], b[j + 1], a[j + 1]]
			for k in 4:
				q[k] = Vector3(-q[k].x - 0.028, q[k].y, q[k].z)
			paint.quad(q[0] - hinge, q[1] - hinge, q[2] - hinge, q[3] - hinge, out, Color.WHITE)
			var x := Vector3(0.05, 0, 0)
			trim.quad(q[0] - hinge + x, q[1] - hinge + x, q[2] - hinge + x, q[3] - hinge + x, -out, Color(0.2, 0.2, 0.21))
			x.x = 0.012
			hole.quad(q[0] + x, q[1] + x, q[2] + x, q[3] + x, out, Color(0.02, 0.02, 0.025))
	# vidrio: sigue la caída del parabrisas
	var by := d.belt_h - 0.06
	var ry := d.size.y - 0.1
	var xb := -d.size.x * 0.45 - 0.035
	var xt := -d.size.x * (0.405 if d.cargo or d.spare else 0.365) - 0.045
	var w: Array[Vector3] = [Vector3(xb, by, span.x), Vector3(xb, by, span.y), Vector3(xt, ry, span.y), Vector3(xt, ry, clampf(d.roof_front * d.size.z + 0.05, span.x, span.y - 0.15))]
	hole.quad(w[0], w[1], w[2], w[3], out, Color(0.02, 0.02, 0.025))
	for k in 4:
		w[k] += Vector3(-0.012, 0, 0) - hinge
	var mid := (w[0] + w[1] + w[2] + w[3]) * 0.25
	for s: float in [-1.0, 1.0]:
		var o := Vector3(s * 0.006, 0, 0)
		for k in 4:
			var e := w[(k + 1) % 4]
			trim.quad(w[k] + o, e + o, e.lerp(mid, 0.13) + o, w[k].lerp(mid, 0.13) + o, Vector3(s, 0, 0), DARK)
		glass.quad(w[0].lerp(mid, 0.13) + o, w[1].lerp(mid, 0.13) + o, w[2].lerp(mid, 0.13) + o, w[3].lerp(mid, 0.13) + o, Vector3(s, 0, 0), Color(0.2, 0.28, 0.34))
	var hm := ArrayMesh.new()
	hm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, hole.arrays())
	hm.surface_set_material(0, materials()[1])
	return {"door": to_mesh([paint, trim, glass]), "hole": hm, "hinge": hinge}


static func _build(d: CarDef) -> Dictionary:
	var paint := Part.new()
	var trim := Part.new()
	var glass := Part.new()
	_lower(paint, trim, d, Color.WHITE)
	_cabin(paint, trim, glass, d, Color.WHITE)
	_details(paint, trim, d, Color.WHITE)
	var heads := Part.new()
	var tails := Part.new()
	_lamps(heads, tails, trim, d)
	var wheel := _wheel(d)
	if d.spare:
		trim.append(wheel, Transform3D(Basis(Vector3.UP, -PI / 2), Vector3(0, d.deck_h, d.size.z * 0.5 + 0.07)))
	var out := {"body": to_mesh([paint, trim, glass]), "heads": heads.arrays(), "tails": tails.arrays()}
	var wm := ArrayMesh.new()
	wm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, wheel.arrays())
	wm.surface_set_material(0, materials()[1])
	out["wheel"] = wm
	# estacionado: todo junto en tres superficies
	var still := Part.new()
	still.append(trim, Transform3D.IDENTITY)
	still.append(heads, Transform3D.IDENTITY)
	still.append(tails, Transform3D.IDENTITY)
	for p in wheel_spots(d):
		still.append(wheel, Transform3D(wheel_basis(signf(p.x)), p))
	out["parked"] = to_mesh([paint, still, glass])
	return out


## La rueda se modela con la cara hacia +X.
static func wheel_basis(side: float) -> Basis:
	return Basis.IDENTITY if side > 0.0 else Basis(Vector3.UP, PI)


static func _pw(pts: Array, x: float) -> float:
	for i in pts.size() - 1:
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[i + 1]
		if x <= b.x:
			return lerpf(a.y, b.y, clampf((x - a.x) / maxf(b.x - a.x, 0.0001), 0.0, 1.0))
	return (pts[-1] as Vector2).y


static func _half_w(d: CarDef, t: float) -> float:
	var k := clampf((absf(t) - 0.28) / 0.22, 0.0, 1.0)
	return d.size.x * 0.5 * (1.0 - (0.13 if t < 0.0 else 0.08) * k * k)


static func _top(d: CarDef, t: float) -> float:
	return _pw([Vector2(-0.5, d.nose_h - 0.07), Vector2(-0.475, d.nose_h), Vector2(-0.4, lerpf(d.nose_h, d.hood_h, 0.5)),
		Vector2(d.cowl, d.hood_h), Vector2(d.cowl + 0.03, d.belt_h), Vector2(d.rear_base - 0.02, d.belt_h),
		Vector2(minf(d.rear_base + 0.01, 0.47), d.deck_h), Vector2(0.48, d.deck_h - 0.01), Vector2(0.5, d.deck_h - 0.07)], t)


## Media sección en t: puntos de abajo hacia el centro del techo de la carrocería.
static func _section(d: CarDef, t: float) -> Array[Vector3]:
	var z := t * d.size.z
	var hw := _half_w(d, t)
	var top := _top(d, t)
	var bot := 0.23 + 0.08 * clampf((absf(t) - 0.42) / 0.08, 0.0, 1.0)
	for ax: float in [d.axle_front, d.axle_rear]:
		var dz := z - ax * d.size.z
		var r := d.wheel_r + 0.065
		if absf(dz) < r:
			bot = maxf(bot, d.wheel_r + sqrt(r * r - dz * dz) - 0.01)
	var pts: Array[Vector3] = [Vector3(hw * 0.965, bot, z), Vector3(hw, 0.46, z), Vector3(hw, top - 0.2, z),
		Vector3(hw * 0.97, top - 0.06, z), Vector3(hw * 0.89, top, z), Vector3(hw * 0.45, top + 0.02, z), Vector3(0, top + 0.03, z)]
	for i in range(1, pts.size()):
		pts[i].y = maxf(pts[i].y, bot + 0.012 * i)
	return pts


static func _side_x(d: CarDef, t: float, y: float) -> float:
	var s := _section(d, t)
	for i in s.size() - 1:
		if y <= s[i + 1].y:
			return lerpf(s[i].x, s[i + 1].x, clampf((y - s[i].y) / maxf(s[i + 1].y - s[i].y, 0.001), 0.0, 1.0))
	return s[0].x


static func _lower(paint: Part, trim: Part, d: CarDef, col: Color) -> void:
	var ts: Array[float] = [-0.5, -0.49, -0.475, -0.44, -0.4, d.cowl, d.cowl + 0.03, 0.0, d.rear_base - 0.02,
		minf(d.rear_base + 0.01, 0.47), 0.44, 0.48, 0.5]
	var r := (d.wheel_r + 0.065) / d.size.z
	for ax: float in [d.axle_front, d.axle_rear]:
		for k in 11:
			ts.append(ax - r * cos(PI * k / 10.0))
		ts.append_array([ax - r - 0.004, ax + r + 0.004])
	ts.sort()
	var secs: Array = []
	for i in ts.size():
		if i == 0 or ts[i] - ts[i - 1] > 0.0005:
			secs.append(_section(d, ts[i]))
	var m: int = (secs[0] as Array).size()
	# normales suaves de la grilla (lado derecho; el izquierdo es el espejo)
	var nrm: Array = []
	for i in secs.size():
		var row: Array[Vector3] = []
		for j in m:
			var a: Vector3 = secs[mini(i + 1, secs.size() - 1)][j] - secs[maxi(i - 1, 0)][j]
			var b: Vector3 = secs[i][mini(j + 1, m - 1)] - secs[i][maxi(j - 1, 0)]
			var nn := b.cross(a).normalized()
			if j < 3:
				nn = Vector3(maxf(nn.x, 0.5), clampf(nn.y, -0.3, 0.3), clampf(nn.z, -0.6, 0.6)).normalized()  # el recorte del pasarruedas no tuerce la chapa
			elif nn.y < 0.0:
				nn = -nn
			if j == m - 1:
				nn = Vector3(0, nn.y, nn.z).normalized()
			row.append(nn)
		nrm.append(row)
	for sx: float in [-1.0, 1.0]:
		var f := Vector3(sx, 1, 1)
		for i in secs.size() - 1:
			for j in m - 1:
				var p: Array = [secs[i][j] * f, secs[i + 1][j] * f, secs[i + 1][j + 1] * f, secs[i][j + 1] * f]
				var q: Array = [nrm[i][j] * f, nrm[i + 1][j] * f, nrm[i + 1][j + 1] * f, nrm[i][j + 1] * f]
				paint.tri(p[0], p[1], p[2], q[0], q[1], q[2], col)
				paint.tri(p[0], p[2], p[3], q[0], q[2], q[3], col)
		for e: int in [0, secs.size() - 1]:       # tapas de trompa y cola
			var nz := Vector3(0, 0, -1 if e == 0 else 1)
			for j in m - 1:
				paint.quad(secs[e][j] * f, secs[e][j + 1] * f, Vector3(0, secs[e][j + 1].y, secs[e][0].z), Vector3(0, secs[e][j].y, secs[e][0].z), nz, col)
	# interior oscuro: tapa el hueco de los pasarruedas y el piso
	# Por debajo del capó incluso en la cupé.
	trim.box(Vector3(0, 0.388, 0), Vector3(d.size.x - 0.5, 0.356, d.size.z * 0.95), DARK)
	trim.box(Vector3(0, 0.3, 0), Vector3(d.size.x - 0.12, 0.12, (d.axle_rear - d.axle_front) * d.size.z - d.wheel_r * 2.0 - 0.16), DARK)


## Panel curvo entre cuatro esquinas (u a lo ancho, v hacia arriba), recortado a un rango y separado de la chapa.
static func _panel(out: Part, c: Array[Vector3], bulge: Vector3, r: Rect2, lift: float, nu: int, col: Color, hint: Vector3) -> void:
	var at := func(u: float, v: float) -> Vector3:
		return c[0].lerp(c[1], u).lerp(c[3].lerp(c[2], u), v) + bulge * (1.0 - pow(2.0 * u - 1.0, 2.0))
	var pos: Array = []
	var nor: Array = []
	for i in nu + 1:
		var u := lerpf(r.position.x, r.end.x, float(i) / nu)
		for v: float in [r.position.y, r.end.y]:
			var du: Vector3 = at.call(u + 0.01, v) - at.call(u - 0.01, v)
			var dv: Vector3 = at.call(u, v + 0.01) - at.call(u, v - 0.01)
			var nn := du.cross(dv).normalized()
			if nn.dot(hint) < 0.0:
				nn = -nn
			nor.append(nn)
			pos.append((at.call(u, v) as Vector3) + nn * lift)
	for i in nu:
		var k := i * 2
		out.tri(pos[k], pos[k + 2], pos[k + 3], nor[k], nor[k + 2], nor[k + 3], col)
		out.tri(pos[k], pos[k + 3], pos[k + 1], nor[k], nor[k + 3], nor[k + 1], col)


static func _cabin(paint: Part, trim: Part, glass: Part, d: CarDef, col: Color) -> void:
	var L := d.size.z
	var bw := d.size.x * 0.45
	var rw := d.size.x * (0.405 if d.cargo or d.spare else 0.365)
	var by := minf(d.hood_h, d.belt_h) - 0.018
	var ry := d.size.y - 0.04
	var za := d.cowl * L
	var zb := d.roof_front * L
	var zc := d.roof_rear * L
	var zd := d.rear_base * L
	var g := Color(0.18, 0.25, 0.29)
	var front: Array[Vector3] = [Vector3(-bw, by, za), Vector3(bw, by, za), Vector3(rw, ry, zb), Vector3(-rw, ry, zb)]
	var back: Array[Vector3] = [Vector3(-bw, by, zd), Vector3(bw, by, zd), Vector3(rw, ry, zc), Vector3(-rw, ry, zc)]
	var roof: Array[Vector3] = [Vector3(-rw, ry, zb), Vector3(rw, ry, zb), Vector3(rw, ry, zc), Vector3(-rw, ry, zc)]
	var full := Rect2(0, 0, 1, 1)
	_panel(paint, front, Vector3(0, 0, -0.09), full, 0.0, 6, col, Vector3(0, 0.5, -1))
	_panel(trim, front, Vector3(0, 0, -0.09), Rect2(0.035, 0.02, 0.93, 0.94), 0.006, 6, DARK, Vector3.FORWARD)
	_panel(glass, front, Vector3(0, 0, -0.09), Rect2(0.055, 0.1, 0.89, 0.82), 0.013, 6, g, Vector3.FORWARD)
	_panel(paint, back, Vector3(0, 0, 0.05), full, 0.0, 6, col, Vector3(0, 0.5, 1))
	_panel(trim, back, Vector3(0, 0, 0.05), Rect2(0.065, 0.10, 0.87, 0.81), 0.006, 6, DARK, Vector3.BACK)
	_panel(glass, back, Vector3(0, 0, 0.05), Rect2(0.085, 0.14, 0.83, 0.73), 0.013, 6, g, Vector3.BACK)
	if d.cargo:
		_panel(trim, back, Vector3(0, 0, 0.05), Rect2(0.48, 0.0, 0.04, 1.0), 0.018, 1, DARK, Vector3.BACK)
	_panel(paint, roof, Vector3(0, 0.04, 0), full, 0.0, 6, col, Vector3.UP)
	# el techo es curvo: tapa el borde contra parabrisas y luneta
	for z: float in [zb, zc]:
		var dz := -0.09 if z == zb else 0.05
		for i in 6:
			var u0 := i / 6.0
			var u1 := (i + 1) / 6.0
			var k0 := 1.0 - pow(2.0 * u0 - 1.0, 2.0)
			var k1 := 1.0 - pow(2.0 * u1 - 1.0, 2.0)
			var x0 := lerpf(-rw, rw, u0)
			var x1 := lerpf(-rw, rw, u1)
			paint.quad(Vector3(x0, ry, z + dz * k0), Vector3(x1, ry, z + dz * k1), Vector3(x1, ry + 0.04 * k1, z),
				Vector3(x0, ry + 0.04 * k0, z), Vector3(0, 0.8, signf(dz) * 0.6), col)
	for sx: float in [-1.0, 1.0]:
		var side: Array[Vector3] = [Vector3(sx * bw, by, za), Vector3(sx * bw, by, zd), Vector3(sx * rw, ry, zc), Vector3(sx * rw, ry, zb)]
		var out := Vector3(sx, 0.3, 0)
		_panel(paint, side, Vector3.ZERO, full, 0.0, 1, col, out)
		var span := 0.385 if d.cargo else 0.89
		_panel(trim, side, Vector3.ZERO, Rect2(0.035, 0.05, span, 0.88), 0.006, 1, DARK, out)
		var w := span / d.windows
		for i in d.windows:
			_panel(glass, side, Vector3.ZERO, Rect2(0.052 + w * i, 0.11, w - 0.034, 0.76), 0.014, 1, g, out)
		if d.cargo:
			_panel(paint, side, Vector3.ZERO, Rect2(0.46, 0.09, 0.48, 0.79), 0.008, 1, col.darkened(0.18), out)
			_panel(paint, side, Vector3.ZERO, Rect2(0.475, 0.12, 0.45, 0.73), 0.016, 1, col, out)
		if d.roof_rails:
			var x := sx * rw * 0.84
			for z: float in [zb + 0.16, zc - 0.16]:
				trim.box(Vector3(x, ry + 0.04, z), Vector3(0.075, 0.09, 0.16), DARK)
			trim.box(Vector3(x, ry + 0.09, (zb + zc) * 0.5), Vector3(0.06, 0.045, zc - zb - 0.15), Color(0.25, 0.26, 0.27))
	# Reflejo frío pintado por vértice, sin transparencias ni sondas por auto.
	for i in glass.v.size():
		var h := clampf((glass.v[i].y - by) / (ry - by), 0.0, 1.0)
		glass.c[i] = Color(0.075, 0.10, 0.135).lerp(Color(0.34, 0.46, 0.55), h)


static func _seam(trim: Part, d: CarDef, t: float, y0: float, y1: float) -> void:
	# Seguir los pliegues reales de la chapa, en especial al pie del vidrio.
	var section := _section(d, t)
	for k in section.size() - 1:
		var a := section[k]
		var b := section[k + 1]
		if b.y <= y0 or a.y >= y1 or b.y <= a.y:
			continue
		var p := a.lerp(b, maxf(0.0, (y0 - a.y) / (b.y - a.y)))
		var q := a.lerp(b, minf(1.0, (y1 - a.y) / (b.y - a.y)))
		var off := Vector3.BACK * 0.006
		for sx: float in [-1.0, 1.0]:
			var start := Vector3((p.x + 0.006) * sx, p.y, p.z)
			var end := Vector3((q.x + 0.006) * sx, q.y, q.z)
			trim.quad(start - off, start + off, end + off, end - off, Vector3(sx, 0, 0), DARK)


static func _bumper(out: Part, d: CarDef, front: bool, col: Color) -> void:
	var s := -1.0 if front else 1.0
	var hw := _half_w(d, 0.5 * s) + 0.032
	var z0 := s * d.size.z * 0.5
	var y0 := 0.25
	var y1 := minf(0.47, d.nose_h - 0.20) if front else 0.47
	var n := 8
	var prev: Array = []
	for i in n + 1:
		var u := 2.0 * i / n - 1.0
		var x := u * hw
		var z := z0 + s * (0.1 - 0.12 * pow(absf(u), 3.0))
		var nn := Vector3(0.7 * pow(absf(u), 3.0) * signf(u), 0, s).normalized()
		var cur := [Vector3(x, y0, z - s * 0.03), Vector3(x, (y0 + y1) * 0.5, z), Vector3(x, y1, z - s * 0.02), Vector3(x, y1 + 0.015, z0 - s * 0.05), nn]
		if i > 0:
			for j in 3:
				var tilt: Vector3 = [Vector3(0, -0.35, 0), Vector3(0, 0.25, 0), Vector3(0, 2.5, 0)][j]
				var na := ((prev[4] as Vector3) + tilt).normalized()
				var nb := (nn + tilt).normalized()
				out.tri(prev[j], cur[j], cur[j + 1], na, nb, nb, col)
				out.tri(prev[j], cur[j + 1], prev[j + 1], na, nb, na, col)
		prev = cur
	for sx: float in [-1.0, 1.0]:        # puntas que doblan hacia el costado
		var zf := z0 - s * 0.02
		var zb := z0 - s * d.size.z * 0.075
		var xb := (_half_w(d, zb / d.size.z) + 0.017) * sx
		var nn := Vector3(sx, 0, s * 0.2).normalized()
		var tip := Vector3(sx * hw, (y0 + y1) * 0.5, zf)
		var foot := Vector3(sx * hw, y0, zf - s * 0.03)
		var top := Vector3(sx * hw, y1, zf - s * 0.02)
		var end := Vector3(xb, tip.y, zb)
		out.quad(foot, Vector3(xb, y0, zb), end, tip, nn, col)
		out.quad(tip, end, Vector3(xb, y1, zb), top, nn, col)
		out.quad(top, Vector3(xb, y1, zb), Vector3(xb * 0.9, y1, zb), Vector3(sx * hw * 0.9, y1, zf - s * 0.02), Vector3.UP, col)
		out.quad(Vector3(xb, y0, zb), Vector3(xb * 0.9, y0, zb), Vector3(xb * 0.9, y1, zb), Vector3(xb, y1, zb), Vector3(0, 0, -s), col)


static func _details(paint: Part, trim: Part, d: CarDef, col: Color) -> void:
	var L := d.size.z
	var bc := Color(0.13, 0.13, 0.14) if d.dark_bumpers else col
	var where := trim if d.dark_bumpers else paint
	_bumper(where, d, true, bc)
	_bumper(where, d, false, bc)
	# puertas: juntas, manijas y moldura
	var doors: Array[float] = []
	var t0 := d.cowl + 0.035
	var t1 := 0.05 if d.cargo else minf(d.roof_rear + 0.045, d.axle_rear - 0.055)
	var n := 1 if (d.windows < 2 or d.open_bed) else 2
	for i in n + 1:
		doors.append(lerpf(t0, t1, float(i) / n))
	for t in doors:
		_seam(trim, d, t, 0.27, d.belt_h - 0.03)
	for i in n:
		var t := doors[i + 1] - 0.045
		for sx: float in [-1.0, 1.0]:
			trim.box(Vector3(sx * (_side_x(d, t, d.belt_h - 0.14) + 0.012), d.belt_h - 0.14, t * L), Vector3(0.03, 0.03, 0.16), DARK)
	var za := (d.axle_front * L) + d.wheel_r + 0.12
	var zb := (d.axle_rear * L) - d.wheel_r - 0.12
	for sx: float in [-1.0, 1.0]:
		trim.box(Vector3(sx * (d.size.x * 0.5 + 0.004), 0.5, (za + zb) * 0.5), Vector3(0.025, 0.055, zb - za), Color(0.13, 0.13, 0.14))
		_mirror(paint, trim, d, sx)
	# Parrilla y paragolpes.
	var zf := -L * 0.5
	var zr := L * 0.5
	var gh := clampf(d.nose_h - 0.56, 0.085, 0.21)
	var gy := d.nose_h - 0.085 - gh * 0.5
	var gw := d.size.x * (0.35 if d.headlights == CarDef.Lights.TWIN else 0.405)
	trim.box(Vector3(0, gy, zf - 0.006), Vector3(gw, gh, 0.026), DARK)
	for k in 3:
		trim.box(Vector3(0, gy + (k - 1) * gh * 0.29, zf - 0.023), Vector3(gw * 0.95, 0.012, 0.012), RIM.darkened(0.33))
	trim.box(Vector3(0, gy, zf - 0.033), Vector3(0.083, gh * 0.65, 0.018), RIM)
	# Tomas de aire a los lados de la patente, siguiendo la curva del paragolpes.
	for sx: float in [-1.0, 1.0]:
		var a := Vector3(sx * 0.235, 0.35, zf - 0.104)
		var b := Vector3(sx * 0.495, 0.35, zf - 0.079)
		var c := Vector3(sx * 0.635, 0.35, zf - 0.052)
		var h := Vector3.UP * (0.048 if d.spoiler else 0.037)
		trim.quad(a - h, b - h, b + h, a + h, Vector3.FORWARD, DARK)
		trim.quad(b - h, c - h, c + h, b + h, Vector3.FORWARD, DARK)
		if not d.cargo:
			b.z -= 0.005
			c.z -= 0.005
			trim.quad(b - h * 0.68, c - h * 0.68, c + h * 0.68, b + h * 0.68, Vector3.FORWARD, Color(0.69, 0.71, 0.65))
	_plate(trim, Vector3(0, 0.36, zf - 0.105), -1.0)
	_plate(trim, Vector3(0, 0.6 if d.spare else d.deck_h - 0.275, zr + 0.008), 1.0)
	trim.box(Vector3(d.size.x * 0.28, 0.24, zr + 0.02), Vector3(0.065, 0.05, 0.16), Color(0.35, 0.34, 0.33))
	if not d.spare:
		trim.box(Vector3(0, d.deck_h - 0.133, zr + 0.012), Vector3(0.24, 0.036, 0.035), DARK)
	if d.spoiler:
		for sx: float in [-1.0, 1.0]:
			paint.box(Vector3(0.48 * sx, d.deck_h + 0.08, zr - 0.18), Vector3(0.05, 0.14, 0.12), col)
		paint.box(Vector3(0, d.deck_h + 0.16, zr - 0.18), Vector3(d.size.x * 0.88, 0.048, 0.19), col)
	if d.open_bed:
		# caja abierta: fondo oscuro hundido visto desde arriba, con borde de chapa
		var z0 := (d.rear_base + 0.025) * L
		var z1 := 0.475 * L
		trim.box(Vector3(0, d.deck_h + 0.012, (z0 + z1) * 0.5), Vector3(d.size.x * 0.78, 0.05, z1 - z0), Color(0.1, 0.1, 0.105))
		for k in 5:
			trim.box(Vector3(lerpf(-0.32, 0.32, k / 4.0) * d.size.x, d.deck_h + 0.04, (z0 + z1) * 0.5), Vector3(0.05, 0.012, z1 - z0 - 0.06), Color(0.16, 0.16, 0.17))


## Carcasa facetada con pie, burlete e inserto reflectante en la cara trasera.
static func _mirror(paint: Part, trim: Part, d: CarDef, sx: float) -> void:
	var mount := Vector3(sx * (d.size.x * 0.5 - 0.06), d.belt_h + 0.034, (d.cowl + 0.06) * d.size.z)
	trim.box(mount, Vector3(0.22, 0.058, 0.074), DARK)
	var center := mount + Vector3(0.149 * sx, 0.05, 0.015)
	var edge := [Vector2(-0.1, -0.043), Vector2(0.068, -0.060), Vector2(0.108, -0.034),
		Vector2(0.108, 0.034), Vector2(0.073, 0.065), Vector2(-0.088, 0.05)]
	for i in edge.size():
		var a := Vector3(sx * edge[i].x, edge[i].y, 0)
		var b := Vector3(sx * edge[(i + 1) % edge.size()].x, edge[(i + 1) % edge.size()].y, 0)
		var side := Vector3((b.y - a.y) * sx, -(b.x - a.x) * sx, 0).normalized()
		var tip := center + Vector3.FORWARD * 0.092
		paint.tri(center + a, center + b, tip, side, side, Vector3.FORWARD, Color.WHITE)
		trim.quad(center + a, center + b, center + b * 0.8, center + a * 0.8, Vector3.BACK, DARK)
		trim.tri(center + a * 0.8, center + b * 0.8, center, Vector3.BACK, Vector3.BACK, Vector3.BACK, Color(0.62, 0.74, 0.8))


## Patente oscura de época con dos grupos de marcas claras.
static func _plate(trim: Part, center: Vector3, side: float) -> void:
	var n := Vector3.BACK * side
	var x := Vector3.RIGHT
	var y := Vector3.UP
	trim.box(center, Vector3(0.405, 0.133, 0.017), RIM)
	var o := center + n * 0.011
	trim.quad(o - x * 0.19 - y * 0.057, o + x * 0.19 - y * 0.057, o + x * 0.19 + y * 0.057, o - x * 0.19 + y * 0.057, n, DARK)
	for k in 6:
		var p := o + x * ((k - 2.5) * 0.05 + (-0.012 if k < 3 else 0.012)) + n * 0.003
		var w := x * (0.009 if k == 4 else 0.016)
		var h := y * 0.033
		trim.quad(p - w - h, p + w - h, p + w + h, p - w + h, n, Color(0.82, 0.83, 0.81))


static func _lamps(heads: Part, tails: Part, trim: Part, d: CarDef) -> void:
	var zf := -d.size.z * 0.5
	var zr := d.size.z * 0.5
	var amber := Color(1.0, 0.51, 0.08)
	var lens := Color(0.91, 0.93, 0.89)
	var red := Color(0.69, 0.055, 0.035)
	for sx: float in [-1.0, 1.0]:
		var x := Vector3.RIGHT * sx
		var up := Vector3.UP
		var o := Vector3(sx * (_half_w(d, -0.5) - 0.19), d.nose_h - 0.136, zf - 0.013)
		if d.headlights == CarDef.Lights.TWIN:
			for k in 2:
				var lamp := o + x * (k * 0.185 - 0.092)
				for i in 10:
					var a := Vector3(cos(TAU * i / 10), sin(TAU * i / 10), 0)
					var b := Vector3(cos(TAU * (i + 1) / 10), sin(TAU * (i + 1) / 10), 0)
					trim.quad(lamp + a * 0.096, lamp + b * 0.096, lamp + b * 0.073, lamp + a * 0.073, Vector3.FORWARD, DARK)
					heads.tri(lamp, lamp + a * 0.073, lamp + b * 0.073, Vector3.FORWARD, Vector3.FORWARD, Vector3.FORWARD, lens)
		else:
			var swept := d.headlights == CarDef.Lights.SWEPT
			var a := o - x * 0.185 - up * (0.016 if swept else 0.045)
			var b := o + x * 0.17 - up * 0.045
			var c := o + x * 0.18 + up * 0.060
			var e := o - x * (0.12 if swept else 0.185) + up * 0.05
			var f := Vector3.FORWARD
			trim.quad(a, b, c, e, f, DARK)
			var low := a.lerp(b, 0.8) + up * 0.009
			var high := e.lerp(c, 0.8) - up * 0.009
			heads.quad(a.lerp(o, 0.13) + f * 0.009, low + f * 0.009, high + f * 0.009, e.lerp(o, 0.13) + f * 0.009, f, lens)
			trim.quad(low + f * 0.009, b.lerp(o, 0.09) + f * 0.009, c.lerp(o, 0.09) + f * 0.009, high + f * 0.009, f, amber)
		var vertical := d.cargo or d.open_bed or d.spare
		var width := 0.165 if vertical else (0.43 if d.spoiler else 0.32)
		var height := 0.29 if vertical else 0.15
		var rear := Vector3(sx * (_half_w(d, 0.5) - width * 0.5 - 0.045), d.deck_h - 0.115 - height * 0.5, zr + 0.008)
		trim.box(rear, Vector3(width + 0.026, height + 0.026, 0.024), DARK)
		tails.box(rear + Vector3.BACK * 0.014, Vector3(width, height, 0.021), red)
		trim.box(rear + Vector3.BACK * 0.026 - up * height * 0.22, Vector3(width, height * 0.22, 0.008), lens)
		trim.box(rear + Vector3.BACK * 0.027 - up * height * 0.22 + x * width * 0.30, Vector3(width * 0.4, height * 0.22, 0.01), amber)


static func _wheel(d: CarDef) -> Part:
	var p := Part.new()
	var r := d.wheel_r
	var n := 16
	var tyre := Color(0.085, 0.085, 0.09)
	var rim := r * (0.715 if d.spoiler else (0.57 if d.spare or d.open_bed else 0.64))
	var lip := Vector3.RIGHT * 0.11
	var hub := Vector3.RIGHT * 0.116
	var disc := Vector3.RIGHT * 0.087
	for i in n:
		var a := Vector3(0, cos(TAU * i / n), sin(TAU * i / n))
		var b := Vector3(0, cos(TAU * (i + 1) / n), sin(TAU * (i + 1) / n))
		var edge := Vector3.RIGHT * 0.087
		p.tri(a * r + edge, b * r + edge, b * r - lip, a, b, b, tyre)
		p.tri(a * r + edge, b * r - lip, a * r - lip, a, b, a, tyre)
		p.tri(a * r - lip, b * r - lip, -lip, -Vector3.RIGHT, -Vector3.RIGHT, -Vector3.RIGHT, DARK)
		p.quad(a * r + edge, b * r + edge, b * r * 0.91 + lip, a * r * 0.91 + lip, (Vector3.RIGHT + a).normalized(), tyre)
		p.quad(a * r * 0.91 + lip, b * r * 0.91 + lip, b * rim + lip, a * rim + lip, Vector3.RIGHT, tyre)
		p.quad(a * rim + lip, b * rim + lip, b * rim * 0.86 + disc, a * rim * 0.86 + disc, (Vector3.RIGHT - a * 0.4).normalized(), RIM)
		p.tri(a * rim * 0.86 + disc, b * rim * 0.86 + disc, disc, Vector3.RIGHT, Vector3.RIGHT, Vector3.RIGHT, Color(0.17, 0.17, 0.18))
		p.quad(a * rim * 0.35 + hub, b * rim * 0.35 + hub, b * rim * 0.18 + hub, a * rim * 0.18 + hub, Vector3.RIGHT, RIM)
		p.tri(a * rim * 0.18 + hub, b * rim * 0.18 + hub, hub, Vector3.RIGHT, Vector3.RIGHT, Vector3.RIGHT, RIM.darkened(0.44))
	# Rayos separados, montados sobre el disco oscuro.
	for i in d.spokes:
		var a := TAU * i / d.spokes
		var axis := Vector3(0, cos(a), sin(a)) * rim
		var side := Vector3.RIGHT.cross(axis) * (0.82 / d.spokes)
		var inner := lip + axis * 0.22
		var outer := lip + axis * 0.93
		p.quad(inner - side, inner + side, outer + side * 0.75, outer - side * 0.75, Vector3.RIGHT, RIM)
	return p
