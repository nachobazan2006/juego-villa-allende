class_name MotoBody
extends RefCounted
## Dibuja las motos a partir de un CarDef con bike = true. Mismas claves y superficies que CarBody.get_meshes().
## Dos formas: ciclomotor de 110 con escudo (cub) y moto de calle.

const DARK := Color(0.07, 0.07, 0.075)
const METAL := Color(0.55, 0.56, 0.58)
const ENGINE := Color(0.3, 0.3, 0.31)

static var _cache: Dictionary = {}


static func get_meshes(def: CarDef) -> Dictionary:
	if not _cache.has(def):
		_cache[def] = _build(def)
	return _cache[def]


static func _build(d: CarDef) -> Dictionary:
	var paint := CarBody.Part.new()
	var trim := CarBody.Part.new()
	var glass := CarBody.Part.new()
	var heads := CarBody.Part.new()
	var tails := CarBody.Part.new()
	if d.cub:
		_cub(paint, trim, d)
	else:
		_street(paint, trim, d)
	_common(paint, trim, glass, heads, tails, d)
	var wheel := _wheel(d)
	var wm := ArrayMesh.new()
	wm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, wheel.arrays())
	wm.surface_set_material(0, CarBody.materials()[1])
	var still := CarBody.Part.new()
	for p: CarBody.Part in [trim, heads, tails]:
		still.append(p, Transform3D.IDENTITY)
	for p in CarBody.wheel_spots(d):
		still.append(wheel, Transform3D(Basis.IDENTITY, p))
	return {"body": CarBody.to_mesh([paint, trim, glass]), "heads": heads.arrays(), "tails": tails.arrays(), "wheel": wm,
		"parked": CarBody.to_mesh([paint, still, glass])}


static func _tube(p: CarBody.Part, a: Vector3, b: Vector3, r: float, col: Color, r2 := -1.0) -> void:
	var ax := (b - a).normalized()
	var u := ax.cross(Vector3.UP if absf(ax.y) < 0.9 else Vector3.RIGHT).normalized()
	var w := ax.cross(u)
	var e := r if r2 < 0.0 else r2
	const N := 7
	for i in N:
		var n0 := u * cos(TAU * i / N) + w * sin(TAU * i / N)
		var n1 := u * cos(TAU * (i + 1) / N) + w * sin(TAU * (i + 1) / N)
		p.tri(a + n0 * r, a + n1 * r, b + n1 * e, n0, n1, n1, col)
		p.tri(a + n0 * r, b + n1 * e, b + n0 * e, n0, n1, n0, col)
		p.tri(a, a + n0 * r, a + n1 * r, -ax, -ax, -ax, col)
		p.tri(b, b + n0 * e, b + n1 * e, ax, ax, ax, col)


## Bulto redondeado; pitch inclina la punta de adelante hacia arriba.
static func _blob(p: CarBody.Part, c: Vector3, r: Vector3, col: Color, pitch := 0.0) -> void:
	const N := 12
	const M := 7
	var bs := Basis(Vector3.RIGHT, pitch)
	var at := func(i: int, j: int) -> Vector3:
		var a := TAU * i / N
		var b := PI * j / M - PI * 0.5
		return Vector3(cos(a) * cos(b), sin(b), sin(a) * cos(b))
	for i in N:
		for j in M:
			var q: Array[Vector3] = [at.call(i, j), at.call(i + 1, j), at.call(i + 1, j + 1), at.call(i, j + 1)]
			var v: Array[Vector3] = []
			var n: Array[Vector3] = []
			for s in q:
				v.append(c + bs * (s * r))
				n.append((bs * (s / r)).normalized())
			p.tri(v[0], v[1], v[2], n[0], n[1], n[2], col)
			p.tri(v[0], v[2], v[3], n[0], n[2], n[3], col)


## Guardabarros: arco sobre la rueda, entre dos ángulos (0 = adelante, PI/2 = arriba).
static func _fender(p: CarBody.Part, c: Vector3, r: float, a0: float, a1: float, w: float, col: Color) -> void:
	const N := 8
	for i in N:
		var s := lerpf(a0, a1, float(i) / N)
		var t := lerpf(a0, a1, float(i + 1) / N)
		var n0 := Vector3(0, sin(s), -cos(s))
		var n1 := Vector3(0, sin(t), -cos(t))
		var x := Vector3.RIGHT * w
		for k: float in [1.0, -1.0]:
			var o := r + (0.008 if k > 0.0 else 0.0)
			p.tri(c + n0 * o - x, c + n0 * o + x, c + n1 * o + x, n0 * k, n0 * k, n1 * k, col)
			p.tri(c + n0 * o - x, c + n1 * o + x, c + n1 * o - x, n0 * k, n1 * k, n1 * k, col)
			var y := x * k
			p.quad(c + n0 * r + y, c + n1 * r + y, c + n1 * (r - 0.05) + y * 1.05, c + n0 * (r - 0.05) + y * 1.05, Vector3(k, 0, 0), col)


## Horquilla, manubrio, espejos, luces, patente y pedalines.
static func _common(paint: CarBody.Part, trim: CarBody.Part, glass: CarBody.Part, heads: CarBody.Part, tails: CarBody.Part, d: CarDef) -> void:
	var zf := d.axle_front * d.size.z
	var zr := d.axle_rear * d.size.z
	var bar := Vector3(0, d.belt_h, d.seat_z - 0.56)
	for sx: float in [-1.0, 1.0]:
		_tube(trim, Vector3(sx * 0.085, d.belt_h - 0.1, zf + 0.25), Vector3(sx * 0.085, d.wheel_r, zf), 0.026, METAL if not d.cub else ENGINE)
		_tube(trim, bar + Vector3(sx * 0.05, -0.06, 0.0), bar + Vector3(sx * 0.2, 0.02, 0.0), 0.013, METAL)
		_tube(trim, bar + Vector3(sx * 0.2, 0.02, 0.0), bar + Vector3(sx * 0.35, 0.02, 0.06), 0.013, METAL)
		_tube(trim, bar + Vector3(sx * 0.24, 0.02, 0.015), bar + Vector3(sx * 0.36, 0.02, 0.065), 0.021, DARK)
		_tube(trim, bar + Vector3(sx * 0.22, 0.02, -0.02), bar + Vector3(sx * 0.29, 0.2, -0.02), 0.008, DARK)
		_blob(trim, bar + Vector3(sx * 0.3, 0.23, -0.02), Vector3(0.065, 0.045, 0.02), DARK)
		glass.box(bar + Vector3(sx * 0.3, 0.23, 0.002), Vector3(0.085, 0.052, 0.004), Color(0.34, 0.46, 0.55))
		_tube(trim, Vector3(sx * 0.1, 0.31, d.seat_z - 0.14), Vector3(sx * 0.25, 0.31, d.seat_z - 0.14), 0.016, DARK)
		_tube(trim, Vector3(sx * 0.09, 0.36, zr - 0.42), Vector3(sx * 0.09, d.wheel_r, zr), 0.024, ENGINE)
		_tube(trim, Vector3(sx * 0.12, d.wheel_r + 0.05, zr - 0.02), Vector3(sx * 0.12, d.seat_h - 0.08, zr - 0.16), 0.022, METAL)
		trim.box(Vector3(sx * 0.17, d.deck_h - 0.07, zr + 0.24), Vector3(0.07, 0.04, 0.04), Color(1.0, 0.51, 0.08))
	_tube(trim, Vector3(0, d.belt_h - 0.04, bar.z), Vector3(0, d.belt_h - 0.3, zf + 0.33), 0.035, DARK)
	_fender(paint, Vector3(0, d.wheel_r, zf), d.wheel_r + 0.035, 0.75, 2.5, 0.06, Color.WHITE)
	_fender(trim if not d.cub else paint, Vector3(0, d.wheel_r, zr), d.wheel_r + 0.05, 1.3, 2.75, 0.07, DARK if not d.cub else Color.WHITE)
	# faro redondo con su carcasa
	var h := Vector3(0, d.nose_h, zf + (0.12 if not d.cub else 0.17))
	_blob(paint, h, Vector3(0.105, 0.105, 0.12), Color.WHITE)
	for i in 14:
		var a := Vector3(cos(TAU * i / 14), sin(TAU * i / 14), 0) * 0.085
		var b := Vector3(cos(TAU * (i + 1) / 14), sin(TAU * (i + 1) / 14), 0) * 0.085
		var o := h + Vector3.FORWARD * 0.112
		heads.tri(o, o + a, o + b, Vector3.FORWARD, Vector3.FORWARD, Vector3.FORWARD, Color(0.91, 0.93, 0.89))
		trim.quad(o + a, o + b, o + b * 1.12 - Vector3.FORWARD * 0.05, o + a * 1.12 - Vector3.FORWARD * 0.05, (a.normalized() + Vector3.FORWARD * 0.6).normalized(), METAL)
	trim.box(h + Vector3(0, 0.13, 0.08), Vector3(0.15, 0.05, 0.09), DARK)
	tails.box(Vector3(0, d.deck_h - 0.03, zr + 0.27), Vector3(0.12, 0.06, 0.03), Color(0.69, 0.055, 0.035))
	trim.box(Vector3(0, d.deck_h - 0.2, zr + 0.3), Vector3(0.2, 0.14, 0.012), DARK)
	for k in 6:
		trim.box(Vector3((k % 3 - 1) * 0.052, d.deck_h - (0.17 if k < 3 else 0.225), zr + 0.308), Vector3(0.03, 0.035, 0.004), Color(0.82, 0.83, 0.81))


static func _street(paint: CarBody.Part, trim: CarBody.Part, d: CarDef) -> void:
	var s := d.seat_z
	var zr := d.axle_rear * d.size.z
	_blob(paint, Vector3(0, d.seat_h + 0.05, s - 0.34), Vector3(0.155, 0.125, 0.25), Color.WHITE, 0.16)      # tanque
	for sx: float in [-1.0, 1.0]:
		_blob(paint, Vector3(sx * 0.1, d.seat_h - 0.17, s + 0.04), Vector3(0.045, 0.1, 0.17), Color.WHITE)       # cachas
		_tube(trim, Vector3(sx * 0.03, d.seat_h - 0.02, s - 0.5), Vector3(sx * 0.1, 0.36, s - 0.3), 0.02, DARK)
		_tube(trim, Vector3(sx * 0.1, 0.36, s - 0.3), Vector3(sx * 0.11, 0.36, zr - 0.42), 0.02, DARK)
		_tube(trim, Vector3(sx * 0.11, 0.36, zr - 0.42), Vector3(sx * 0.1, d.seat_h - 0.06, zr), 0.018, DARK)
		_tube(trim, Vector3(sx * 0.1, d.seat_h - 0.07, s - 0.1), Vector3(sx * 0.09, d.deck_h, zr + 0.2), 0.018, DARK)
	_blob(paint, Vector3(0, d.deck_h - 0.01, zr + 0.1), Vector3(0.105, 0.055, 0.2), Color.WHITE, -0.12)       # colín
	_blob(trim, Vector3(0, d.seat_h - 0.005, s + 0.1), Vector3(0.14, 0.06, 0.36), DARK, -0.05)                # asiento
	trim.box(Vector3(0, 0.4, s - 0.2), Vector3(0.25, 0.22, 0.32), ENGINE)
	for i in 5:
		trim.box(Vector3(0, 0.54 + i * 0.035, s - 0.27), Vector3(0.21, 0.018, 0.2), METAL)
	for sx: float in [-1.0, 1.0]:
		_tube(trim, Vector3(sx * 0.12, 0.4, s - 0.16), Vector3(sx * 0.155, 0.4, s - 0.16), 0.085, METAL)
	_exhaust(trim, Vector3(0.1, 0.56, s - 0.38), Vector3(0.13, 0.3, s - 0.24), Vector3(0.17, 0.42, zr + 0.16), 0.045)


static func _cub(paint: CarBody.Part, trim: CarBody.Part, d: CarDef) -> void:
	var s := d.seat_z
	var zr := d.axle_rear * d.size.z
	_blob(paint, Vector3(0, d.seat_h - 0.16, s + 0.12), Vector3(0.135, 0.17, 0.38), Color.WHITE, -0.12)       # cuerpo bajo el asiento
	_blob(trim, Vector3(0, d.seat_h - 0.01, s + 0.08), Vector3(0.145, 0.065, 0.34), DARK, -0.05)
	_blob(paint, Vector3(0, d.belt_h - 0.02, s - 0.56), Vector3(0.15, 0.07, 0.09), Color.WHITE)                 # cubremanubrio
	_tube(paint, Vector3(0, d.belt_h - 0.1, s - 0.55), Vector3(0, 0.5, s - 0.42), 0.06, Color.WHITE)
	_tube(paint, Vector3(0, 0.5, s - 0.42), Vector3(0, 0.46, s - 0.05), 0.06, Color.WHITE, 0.09)
	# escudo cubrepiernas, curvo hacia los costados
	for sx: float in [-1.0, 1.0]:
		var pts := [Vector3(0.03, 0.8, -0.56), Vector3(0.15, 0.78, -0.52), Vector3(0.21, 0.6, -0.42), Vector3(0.2, 0.36, -0.36), Vector3(0.1, 0.34, -0.42), Vector3(0.03, 0.45, -0.5)]
		for i in range(1, pts.size() - 1):
			var a: Vector3 = pts[0] * Vector3(sx, 1, 1) + Vector3(0, 0, s)
			var b: Vector3 = pts[i] * Vector3(sx, 1, 1) + Vector3(0, 0, s)
			var c: Vector3 = pts[i + 1] * Vector3(sx, 1, 1) + Vector3(0, 0, s)
			var n := Vector3(sx * 0.45, 0.1, -1).normalized()
			paint.tri(a, b, c, n, n, n, Color.WHITE)
			trim.tri(a - n * 0.012, b - n * 0.012, c - n * 0.012, -n, -n, -n, ENGINE)
		_tube(trim, Vector3(sx * 0.1, d.seat_h + 0.01, s + 0.38), Vector3(sx * 0.1, d.seat_h + 0.03, zr + 0.28), 0.011, METAL)   # parrilla
	for k in 3:
		_tube(trim, Vector3(-0.1, d.seat_h + 0.03, zr + 0.06 + k * 0.1), Vector3(0.1, d.seat_h + 0.03, zr + 0.06 + k * 0.1), 0.009, METAL)
	trim.box(Vector3(0, 0.36, s - 0.14), Vector3(0.2, 0.17, 0.3), ENGINE)
	_tube(trim, Vector3(0, 0.38, s - 0.25), Vector3(0, 0.4, s - 0.4), 0.07, METAL)
	_exhaust(trim, Vector3(0.06, 0.32, s - 0.34), Vector3(0.12, 0.24, s - 0.1), Vector3(0.16, 0.32, zr + 0.14), 0.04)


static func _exhaust(trim: CarBody.Part, a: Vector3, b: Vector3, c: Vector3, r: float) -> void:
	var m := b.lerp(c, 0.45)
	_tube(trim, a, b, 0.019, METAL)
	_tube(trim, b, m, 0.019, METAL, r)
	_tube(trim, m, c, r, METAL)
	_tube(trim, c, c + (c - m).normalized() * 0.02, r * 0.6, DARK)


## Rueda fina con rayos; eje a lo largo de X.
static func _wheel(d: CarDef) -> CarBody.Part:
	var p := CarBody.Part.new()
	var r := d.wheel_r
	var w := 0.045 if d.cub else 0.058
	var tyre := Color(0.085, 0.085, 0.09)
	const N := 18
	for i in N:
		var a := Vector3(0, cos(TAU * i / N), sin(TAU * i / N))
		var b := Vector3(0, cos(TAU * (i + 1) / N), sin(TAU * (i + 1) / N))
		p.quad(a * r - Vector3.RIGHT * w * 0.5, b * r - Vector3.RIGHT * w * 0.5, b * r + Vector3.RIGHT * w * 0.5, a * r + Vector3.RIGHT * w * 0.5, a, tyre)
		for sx: float in [-1.0, 1.0]:
			var x := Vector3.RIGHT * sx
			p.quad(a * r + x * w * 0.5, b * r + x * w * 0.5, b * r * 0.9 + x * w, a * r * 0.9 + x * w, (x + a).normalized(), tyre)
			p.quad(a * r * 0.9 + x * w, b * r * 0.9 + x * w, b * r * 0.76 + x * w * 0.8, a * r * 0.76 + x * w * 0.8, x, tyre)
			p.quad(a * r * 0.76 + x * w * 0.8, b * r * 0.76 + x * w * 0.8, b * r * 0.68 + x * w * 0.6, a * r * 0.68 + x * w * 0.6, x, METAL)
		p.quad(a * r * 0.68 - Vector3.RIGHT * w * 0.6, b * r * 0.68 - Vector3.RIGHT * w * 0.6, b * r * 0.68 + Vector3.RIGHT * w * 0.6, a * r * 0.68 + Vector3.RIGHT * w * 0.6, -a, METAL)
	for i in d.spokes:
		var a := TAU * i / d.spokes
		_tube(p, Vector3.ZERO, Vector3(0, cos(a), sin(a)) * r * 0.7, 0.006 if d.cub else 0.014, METAL)
	_tube(p, Vector3(-0.06, 0, 0), Vector3(0.06, 0, 0), 0.05, ENGINE)
	return p
