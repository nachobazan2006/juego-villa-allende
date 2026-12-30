class_name CarBody
extends RefCounted
## Dibuja la carrocería a partir de un CarDef: secciones que van de la trompa a la cola con pasarruedas recortados,
## cabina con vidrios, paragolpes, ópticas, juntas de puertas y ruedas. Cada combinación modelo + color se arma una sola vez.
## Superficies: 0 chapa, 1 plásticos y gomas, 2 vidrios.

const DARK := Color(0.07, 0.07, 0.075)
const RIM := Color(0.62, 0.63, 0.65)

static var _cache: Dictionary = {}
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
static func get_meshes(def: CarDef, color: Color) -> Dictionary:
	var key := "%s|%s" % [def.resource_path, color.to_html()]
	if not _cache.has(key):
		_cache[key] = _build(def, color)
	return _cache[key]


## 0 chapa brillante, 1 mate, 2 vidrio. Los reflejos son del cielo: no cuestan una pasada extra.
static func materials() -> Array[StandardMaterial3D]:
	if _mats.is_empty():
		for i in 3:
			var m := StandardMaterial3D.new()
			m.vertex_color_use_as_albedo = true
			m.vertex_color_is_srgb = true
			m.roughness = [0.3, 0.85, 0.08][i]
			m.metallic = [0.25, 0.0, 0.5][i]
			m.metallic_specular = [0.6, 0.2, 0.8][i]
			_mats.append(m)
	return _mats


static func to_mesh(parts: Array[Part]) -> ArrayMesh:
	var m := ArrayMesh.new()
	for i in parts.size():
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts[i].arrays())
		m.surface_set_material(i, materials()[i])
	return m


static func wheel_spots(def: CarDef) -> Array[Vector3]:
	var x := def.size.x * 0.5 - 0.13
	var out: Array[Vector3] = []
	for z: float in [def.axle_front * def.size.z, def.axle_rear * def.size.z]:
		for sx: float in [-1.0, 1.0]:
			out.append(Vector3(sx * x, def.wheel_r, z))
	return out


static func _build(d: CarDef, color: Color) -> Dictionary:
	var paint := Part.new()
	var trim := Part.new()
	var glass := Part.new()
	_lower(paint, trim, d, color)
	_cabin(paint, trim, glass, d, color)
	_details(paint, trim, d, color)
	var heads := Part.new()
	var tails := Part.new()
	_lamps(heads, tails, trim, d)
	var wheel := _wheel(d.wheel_r)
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
	trim.box(Vector3(0, 0.44, 0), Vector3(d.size.x - 0.5, 0.46, d.size.z * 0.95), DARK)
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
	var bw := d.size.x * 0.5 * 0.9
	var rw := d.size.x * 0.5 * 0.73
	var by := d.belt_h - 0.02
	var ry := d.size.y - 0.04
	var za := d.cowl * L
	var zb := d.roof_front * L
	var zc := d.roof_rear * L
	var zd := d.rear_base * L
	var g := Color(0.09, 0.11, 0.13)
	var front: Array[Vector3] = [Vector3(-bw, by, za), Vector3(bw, by, za), Vector3(rw, ry, zb), Vector3(-rw, ry, zb)]
	var back: Array[Vector3] = [Vector3(-bw, by, zd), Vector3(bw, by, zd), Vector3(rw, ry, zc), Vector3(-rw, ry, zc)]
	var roof: Array[Vector3] = [Vector3(-rw, ry, zb), Vector3(rw, ry, zb), Vector3(rw, ry, zc), Vector3(-rw, ry, zc)]
	var full := Rect2(0, 0, 1, 1)
	_panel(paint, front, Vector3(0, 0, -0.09), full, 0.0, 6, col, Vector3(0, 0.5, -1))
	_panel(glass, front, Vector3(0, 0, -0.09), Rect2(0.05, 0.05, 0.9, 0.87), 0.006, 6, g, Vector3(0, 0.5, -1))
	_panel(paint, back, Vector3(0, 0, 0.05), full, 0.0, 6, col, Vector3(0, 0.5, 1))
	_panel(glass, back, Vector3(0, 0, 0.05), Rect2(0.09, 0.14, 0.82, 0.74), 0.006, 6, g, Vector3(0, 0.5, 1))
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
		_panel(trim, side, Vector3.ZERO, Rect2(0.055, 0.07, 0.88, 0.83), 0.004, 1, DARK, out)
		var n := maxi(d.windows, 1)
		for i in n:
			var w := 0.86 / n
			_panel(glass, side, Vector3.ZERO, Rect2(0.065 + w * i + 0.01, 0.1, w - 0.02, 0.77), 0.008, 1, g, out)


static func _seam(trim: Part, d: CarDef, t: float, y0: float, y1: float) -> void:
	for sx: float in [-1.0, 1.0]:
		for k in 4:
			var a := lerpf(y0, y1, k / 4.0)
			var b := lerpf(y0, y1, (k + 1) / 4.0)
			var xa := (_side_x(d, t, a) + 0.003) * sx
			var xb := (_side_x(d, t, b) + 0.003) * sx
			var z := t * d.size.z
			trim.quad(Vector3(xa, a, z - 0.007), Vector3(xa, a, z + 0.007), Vector3(xb, b, z + 0.007), Vector3(xb, b, z - 0.007), Vector3(sx, 0, 0), DARK)


static func _bumper(out: Part, d: CarDef, front: bool, col: Color) -> void:
	var s := -1.0 if front else 1.0
	var hw := _half_w(d, 0.5 * s) + 0.045
	var z0 := s * d.size.z * 0.5
	var y0 := 0.25
	var y1 := 0.47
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
		var xb := (_half_w(d, zb / d.size.z) + 0.012) * sx
		out.quad(Vector3(sx * hw, y0, zf), Vector3(xb, y0, zb), Vector3(xb, y1, zb), Vector3(sx * hw, y1, zf), Vector3(sx, 0, s * 0.2).normalized(), col)


static func _details(paint: Part, trim: Part, d: CarDef, col: Color) -> void:
	var L := d.size.z
	var bc := Color(0.13, 0.13, 0.14) if d.dark_bumpers else col
	var where := trim if d.dark_bumpers else paint
	_bumper(where, d, true, bc)
	_bumper(where, d, false, bc)
	# puertas: juntas, manijas y moldura
	var doors: Array[float] = []
	var t0 := d.cowl + 0.035
	var t1 := minf(d.roof_rear, d.axle_rear - 0.03)
	var n := 1 if (d.windows < 2 or d.open_bed) else 2
	for i in n + 1:
		doors.append(lerpf(t0, t1, float(i) / n))
	for t in doors:
		_seam(trim, d, t, 0.3 if absf(t - d.axle_rear) * L > d.wheel_r + 0.12 else 0.75, d.belt_h - 0.03)
	for i in n:
		var t := doors[i + 1] - 0.045
		for sx: float in [-1.0, 1.0]:
			trim.box(Vector3(sx * (_side_x(d, t, d.belt_h - 0.14) + 0.012), d.belt_h - 0.14, t * L), Vector3(0.03, 0.03, 0.16), DARK)
	var za := (d.axle_front * L) + d.wheel_r + 0.12
	var zb := (d.axle_rear * L) - d.wheel_r - 0.12
	for sx: float in [-1.0, 1.0]:
		trim.box(Vector3(sx * (d.size.x * 0.5 + 0.004), 0.5, (za + zb) * 0.5), Vector3(0.025, 0.055, zb - za), Color(0.13, 0.13, 0.14))
		var zm := (d.cowl + 0.055) * L
		paint.box(Vector3(sx * (d.size.x * 0.5 + 0.06), d.belt_h + 0.07, zm), Vector3(0.17, 0.12, 0.08), col)
		trim.box(Vector3(sx * (d.size.x * 0.5 + 0.06), d.belt_h + 0.07, zm + 0.042), Vector3(0.14, 0.09, 0.005), Color(0.5, 0.55, 0.6))
	# parrilla, patentes y junta de capot y baúl
	var zf := -L * 0.5 - 0.004
	var zr := L * 0.5 + 0.004
	trim.box(Vector3(0, d.nose_h - 0.145, zf), Vector3(d.size.x * 0.44, 0.11, 0.012), DARK)
	for k in 2:
		trim.box(Vector3(0, d.nose_h - 0.125 - 0.04 * k, zf - 0.008), Vector3(d.size.x * 0.43, 0.01, 0.01), Color(0.4, 0.4, 0.42))
	trim.box(Vector3(0, 0.36, -L * 0.5 - 0.105), Vector3(0.4, 0.13, 0.012), Color(0.85, 0.86, 0.85))
	trim.box(Vector3(0, 0.36, -L * 0.5 - 0.112), Vector3(0.3, 0.05, 0.004), Color(0.12, 0.13, 0.2))
	var py := maxf(0.6, d.deck_h - 0.27)
	trim.box(Vector3(0, py, zr), Vector3(0.4, 0.13, 0.014), Color(0.85, 0.86, 0.85))
	trim.box(Vector3(0, py, zr + 0.008), Vector3(0.3, 0.05, 0.004), Color(0.12, 0.13, 0.2))
	trim.box(Vector3(d.size.x * 0.28, 0.24, zr + 0.02), Vector3(0.06, 0.05, 0.16), Color(0.35, 0.34, 0.33))
	if d.open_bed:
		# caja abierta: fondo oscuro hundido visto desde arriba, con borde de chapa
		var z0 := (d.rear_base + 0.025) * L
		var z1 := 0.475 * L
		trim.box(Vector3(0, d.deck_h + 0.012, (z0 + z1) * 0.5), Vector3(d.size.x * 0.78, 0.05, z1 - z0), Color(0.1, 0.1, 0.105))
		for k in 5:
			trim.box(Vector3(lerpf(-0.32, 0.32, k / 4.0) * d.size.x, d.deck_h + 0.04, (z0 + z1) * 0.5), Vector3(0.05, 0.012, z1 - z0 - 0.06), Color(0.16, 0.16, 0.17))


static func _lamps(heads: Part, tails: Part, trim: Part, d: CarDef) -> void:
	var zf := -d.size.z * 0.5
	var zr := d.size.z * 0.5
	var xf := _half_w(d, -0.5) - 0.2
	var xr := _half_w(d, 0.5) - 0.13
	for sx: float in [-1.0, 1.0]:
		trim.box(Vector3(sx * xf, d.nose_h - 0.145, zf - 0.004), Vector3(0.36, 0.15, 0.02), DARK)
		heads.box(Vector3(sx * (xf - 0.03), d.nose_h - 0.145, zf - 0.014), Vector3(0.26, 0.12, 0.02), Color(0.9, 0.9, 0.86))
		trim.box(Vector3(sx * (xf + 0.14), d.nose_h - 0.145, zf - 0.014), Vector3(0.06, 0.12, 0.02), Color(0.85, 0.45, 0.1))
		var y := d.deck_h - 0.22
		tails.box(Vector3(sx * xr, y, zr + 0.006), Vector3(0.22, 0.17, 0.025), Color(0.55, 0.05, 0.04))
		trim.box(Vector3(sx * xr, y - 0.055, zr + 0.012), Vector3(0.2, 0.045, 0.025), Color(0.8, 0.78, 0.74))


static func _wheel(r: float) -> Part:
	var p := Part.new()
	var n := 16
	var tyre := Color(0.06, 0.06, 0.065)
	var w := 0.11
	for i in n:
		var a := TAU * i / n
		var b := TAU * (i + 1) / n
		var da := Vector3(0, cos(a), sin(a))
		var db := Vector3(0, cos(b), sin(b))
		var out := Vector3.RIGHT
		var rr := r * 0.93
		p.tri(da * r + out * (w - 0.03), db * r + out * (w - 0.03), db * r - out * w, da, db, db, tyre)
		p.tri(da * r + out * (w - 0.03), db * r - out * w, da * r - out * w, da, db, da, tyre)
		p.quad(da * r + out * (w - 0.03), db * r + out * (w - 0.03), db * rr + out * w, da * rr + out * w, (out + da).normalized(), tyre)
		p.quad(da * rr + out * w, db * rr + out * w, db * r * 0.66 + out * (w - 0.005), da * r * 0.66 + out * (w - 0.005), out, tyre)
		# llanta: aro claro, rayos y fondo oscuro
		p.quad(da * r * 0.66 + out * w, db * r * 0.66 + out * w, db * r * 0.56 + out * (w - 0.02), da * r * 0.56 + out * (w - 0.02), (out + da * 0.3).normalized(), RIM)
		p.tri(da * r * 0.56 + out * (w - 0.02), db * r * 0.56 + out * (w - 0.02), out * (w - 0.005), out, out, out, RIM * 0.92 if i % 2 == 0 else Color(0.14, 0.14, 0.15))
		p.quad(da * r - out * w, db * r - out * w, Vector3.ZERO - out * w, Vector3.ZERO - out * w, -out, DARK)
	return p
