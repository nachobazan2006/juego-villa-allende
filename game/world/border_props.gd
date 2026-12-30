class_name BorderProps
extends RefCounted
## Piezas del borde del Poli (data/corrections/<zona>/punta_norte.json): muros continuos, barandas de caño con
## puntas redondeadas, postes, piedra y pastos altos. Van a las mallas compartidas de la celda.

const PIPE := Color(0.62, 0.65, 0.68)


static func add(bld: Meshes.Builder, cut: Meshes.Builder, boxes: Array, p: Dictionary, center: Vector2, m: Vector2) -> void:
	var pa: Array = p["pos"]
	var o := _at(Vector2(float(pa[0]), float(pa[1])) * m, center, float(p.get("base", 0.0)))
	var pts := PackedVector2Array()
	for v: Array in p.get("ring", []):
		pts.append(Vector2(float(v[0]), float(v[1])) * m)
	match str(p["type"]):
		"strip":
			_strip(bld, boxes, pts, p, center)
		"loop_rail":
			_loop_rail(bld, boxes, pts, p, center)
		"post":
			_post(bld, boxes, o, p, m)
		"rock":
			var r := float(p["r"])
			var h := float(p["h"])
			Meshes._lump(bld, o + Vector3(0, -0.1, 0), h * 0.4, h, r, 6, Color(0.66, 0.64, 0.62), "concrete")
			Meshes._lump(bld, o + Vector3(r * 0.7, -0.1, r * 0.35), h * 0.25, h * 0.6, r * 0.6, 5, Color(0.6, 0.58, 0.56), "concrete")
			boxes.append([o + Vector3(0, h * 0.45, 0), Vector3(r * 1.6, h * 0.9, r * 1.6), 0.0])
		"tall_grass":
			_tall_grass(cut, pts, p, center)


static func _at(q: Vector2, center: Vector2, lift: float) -> Vector3:
	return Vector3(q.x, Terrain.height_at(q.x + center.x, q.y + center.y) + lift, q.y)


## Muro o cordón continuo que sigue una línea, con las esquinas en inglete y una tapa opcional.
static func _strip(bld: Meshes.Builder, boxes: Array, pts: PackedVector2Array, p: Dictionary, center: Vector2) -> void:
	var h := float(p["h"])
	var w := float(p["w"])
	var base := float(p.get("base", 0.0))
	_band(bld, pts, center, base, h, w, Meshes.layer(str(p["capa"])), Color.html(str(p["c"])), float(p.get("escala", 2.0)), bool(p.get("vueltas", false)))
	if p.has("tapa"):
		var t: Dictionary = p["tapa"]
		_band(bld, pts, center, base + h, float(t["h"]), float(t["w"]), Meshes.layer(str(t["capa"])), Color.html(str(t["c"])),
			float(p.get("escala", 2.0)), false)
		h += float(t["h"])
	if not bool(p.get("solido", true)):
		return
	for i in pts.size() - 1:
		var d := pts[i + 1] - pts[i]
		var hc := float(p.get("choca_h", h))       # pared invisible más alta que lo que se ve
		var c := _at((pts[i] + pts[i + 1]) * 0.5, center, base + hc * 0.5)
		boxes.append([c, Vector3(d.length(), hc, w), atan2(-d.y, d.x)])


static func _band(bld: Meshes.Builder, pts: PackedVector2Array, center: Vector2, y0: float, h: float, w: float, lay: int, col: Color,
		scale: float, laps: bool) -> void:
	var n := pts.size()
	var off := PackedVector2Array()
	for i in n:
		var a := (pts[i] - pts[maxi(i - 1, 0)]).normalized()
		var b := (pts[mini(i + 1, n - 1)] - pts[i]).normalized()
		if i == 0:
			a = b
		elif i == n - 1:
			b = a
		var t := (a + b).normalized()
		off.append(Vector2(-t.y, t.x) * w * 0.5 / maxf(t.dot(a), 0.5))
	var u := 0.0
	var up := Vector3.UP * h
	for i in n - 1:
		var d := pts[i + 1] - pts[i]
		var side := Vector3(-d.y, 0, d.x).normalized()
		var u1 := u + d.length() / scale
		var v0 := 0.45 * (i % 2) if laps else 0.0     # alterna dos franjas de la textura para que no se note la repetición
		var l0 := _at(pts[i] + off[i], center, y0)
		var l1 := _at(pts[i + 1] + off[i + 1], center, y0)
		var r0 := _at(pts[i] - off[i], center, y0)
		var r1 := _at(pts[i + 1] - off[i + 1], center, y0)
		bld.add_quad_uv(l0, l1, l1 + up, l0 + up, side, col, lay, u, u1, v0, v0 + h / scale)
		bld.add_quad_uv(r0, r1, r1 + up, r0 + up, -side, col, lay, u, u1, v0, v0 + h / scale)
		bld.add_quad_uv(l0 + up, l1 + up, r1 + up, r0 + up, Vector3.UP, col, lay, u, u1, 0.0, w / scale)
		u = u1
		for e: int in [0, 1]:
			if (e == 0 and i == 0) or (e == 1 and i == n - 2):
				var q0 := l0 if e == 0 else l1
				var q1 := r0 if e == 0 else r1
				var nn := Vector3(d.x, 0, d.y).normalized() * (-1.0 if e == 0 else 1.0)
				bld.add_quad_uv(q0, q1, q1 + up, q0 + up, nn, col, lay, 0.0, w / scale, 0.0, h / scale)


static func _pipe(bld: Meshes.Builder, a: Vector3, b: Vector3, w: float, col := PIPE) -> void:
	var d := b - a
	if d.length() < 0.01:
		return
	var z := d.normalized()
	var x := (Vector3.UP if absf(z.y) < 0.95 else Vector3.RIGHT).cross(z).normalized()
	bld.add_box((a + b) * 0.5, Vector3(w, w, d.length()), col, Basis(x, z.cross(x), z), Meshes.layer("metal"), 1.0)


## Dos caños unidos en las puntas por medio círculo, sobre postes.
static func _loop_rail(bld: Meshes.Builder, boxes: Array, pts: PackedVector2Array, p: Dictionary, center: Vector2) -> void:
	var base := float(p.get("base", 0.0))
	var a := _at(pts[0], center, base)
	var b := _at(pts[1], center, base)
	var y0 := float(p["y0"])
	var y1 := float(p["y1"])
	var r := (y1 - y0) * 0.5
	var u := (b - a).normalized()
	var ym := Vector3.UP * (y0 + r)
	var ca := a + u * r + ym
	var cb := b - u * r + ym
	for s: float in [-1.0, 1.0]:
		_pipe(bld, ca + Vector3.UP * r * s, cb + Vector3.UP * r * s, 0.055)
	for k in 5:
		var t0 := -PI * 0.5 + PI * k / 5.0
		var t1 := -PI * 0.5 + PI * (k + 1) / 5.0
		_pipe(bld, ca + (-u * cos(t0) + Vector3.UP * sin(t0)) * r, ca + (-u * cos(t1) + Vector3.UP * sin(t1)) * r, 0.055)
		_pipe(bld, cb + (u * cos(t0) + Vector3.UP * sin(t0)) * r, cb + (u * cos(t1) + Vector3.UP * sin(t1)) * r, 0.055)
	var n := int(p.get("postes", 2))
	var solid := bool(p.get("solido", false))
	for k in n:
		var q := a.lerp(b, (k + 0.5) / n)
		var foot := 0.0 if solid else y0 - 0.02       # las de arriba del muro apoyan en la tapa
		_pipe(bld, q + Vector3.UP * foot, q + Vector3.UP * (y1 + 0.03), 0.1 if solid else 0.05)
	if solid:
		boxes.append([(a + b) * 0.5 + Vector3.UP * y1 * 0.5, Vector3(a.distance_to(b), y1, 0.1), atan2(-u.z, u.x)])


static func _post(bld: Meshes.Builder, boxes: Array, o: Vector3, p: Dictionary, m: Vector2) -> void:
	var h := float(p["h"])
	var r := float(p["r"])
	var wood := bool(p.get("madera", false))
	bld.add_cylinder(o, r, h, 6, Color(0.8, 0.76, 0.72) if wood else PIPE, Meshes.layer("bark" if wood else "metal"))
	boxes.append([o + Vector3.UP * h * 0.5, Vector3(r * 2.0, h, r * 2.0), 0.0])
	if bool(p.get("farol", false)):
		bld.add_cylinder(o + Vector3.UP * h, 0.16, 0.34, 6, Color(0.95, 0.93, 0.85), Meshes.layer("plain"), Color(0.35, 0.36, 0.38))
	if bool(p.get("rombo", false)):
		# señal en rombo: en la foto sólo se ve de atrás, así que las dos caras son grises
		var yaw := float(p.get("yaw", 0.0))
		var bs := CellBuilder.basis_to(Vector2(cos(yaw), sin(yaw)) * m)
		bld.add_box(o + Vector3.UP * (h - 0.1) + bs * Vector3(0, 0, r + 0.02), Vector3(0.62, 0.62, 0.03), Color(0.8, 0.82, 0.83),
			bs * Basis(Vector3.BACK, PI * 0.25), Meshes.layer("metal"), 1.0)


static func _tall_grass(cut: Meshes.Builder, pts: PackedVector2Array, p: Dictionary, center: Vector2) -> void:
	var n := int(p["n"])
	var h := float(p["h"]) * (0.62 if Meshes.fine else 1.0)      # en la experimental no tapan las letras
	var lay := Meshes.layer("grass_tuft")
	var rng := RandomNumberGenerator.new()
	rng.seed = n
	for k in n:
		var c := _at(pts[0].lerp(pts[1], (k + 0.5) / n) + Vector2(rng.randf_range(-0.25, 0.25), rng.randf_range(-0.25, 0.25)), center, 0.0)
		var up := Vector3.UP * h * rng.randf_range(0.75, 1.1)
		var a0 := rng.randf() * PI
		for q in 3:
			var side := Vector3(cos(a0 + q * PI / 3.0), 0, sin(a0 + q * PI / 3.0)) * h * 0.36
			cut.add_quad_uv(c - side, c + side, c + side + up, c - side + up, Vector3.UP, Color(1.0, 0.98, 0.8), lay, 0.0, 1.0, 0.02, 1.0)
