class_name Houses
extends RefCounted
## Casas de barrio generadas (invented): ladrillo o revoque, techo de teja, chapa o losa, portón, rejas, persianas, tanque,
## aire, medidores y chimenea. Misma huella, alto y choque que antes; lo relevado con fotos no pasa por acá.

const KINDS := ["casa_teja", "casa_plana", "dos_plantas"]
const COCHERA := 1.75          ## del borde del frente al centro del portón (igual que tools/osm/calle.py)
const WALLS := [Color(0.97, 0.96, 0.93), Color(0.98, 0.94, 0.84), Color(0.96, 0.89, 0.75), Color(0.95, 0.85, 0.77), Color(0.91, 0.94, 0.88),
	Color(0.9, 0.93, 0.95), Color(0.88, 0.87, 0.85), Color(0.88, 0.72, 0.62), Color(0.99, 0.97, 0.9)]
const TILES := [Color(1.0, 1.0, 1.0), Color(0.95, 0.88, 0.84), Color(0.86, 0.78, 0.74), Color(1.0, 0.94, 0.86)]
const SHEETS := [Color(0.86, 0.88, 0.9), Color(0.92, 0.93, 0.93), Color(0.52, 0.64, 0.56), Color(0.76, 0.46, 0.4)]
const SLABS := [Color(0.97, 0.98, 1.0), Color(0.84, 0.58, 0.5), Color(0.86, 0.85, 0.82)]
const GATES := [Color(1.0, 1.0, 1.0), Color(0.72, 0.6, 0.48), Color(0.62, 0.7, 0.66), Color(0.8, 0.8, 0.84), Color(0.5, 0.5, 0.53)]
const WINDOW := [0.265, 0.735, 0.2, 0.765]     ## la abertura dentro de cada textura
const DOOR := [0.31, 0.7, 0.12, 1.0]
const GATE := [0.07, 0.94, 0.165, 0.99]


static func add(bld: Meshes.Builder, det: Detalle, boxes: Array, b: Dictionary, ring: Array[Vector2], base: float, m: Vector2, L: Dictionary) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(str(b["id"]))
	var h := float(b["h"])
	var kind := str(b["kind"])
	var top := base + h
	var floors := 2 if kind == "dos_plantas" else 1
	var look := rng.randf()                      # < 0.34 ladrillo a la vista; < 0.5 frente revocado y costados de ladrillo
	var wall: Color = WALLS[rng.randi() % WALLS.size()]
	var trim := Color(0.97, 0.96, 0.94) if rng.randf() < 0.6 else wall.darkened(0.25)
	var plinth := rng.randf() < 0.55
	var bars := rng.randf() < 0.62
	var gate: Color = GATES[rng.randi() % GATES.size()]
	var front := Vector2.ZERO
	if b.has("front"):
		front = Vector2(float(b["front"][0]), float(b["front"][1])) * m
	var area2 := 0.0
	for k in ring.size():
		area2 += ring[k].x * ring[(k + 1) % ring.size()].y - ring[(k + 1) % ring.size()].x * ring[k].y
	var s := 1.0 if area2 > 0.0 else -1.0
	var face := -1
	var face_len := 0.0
	for k in ring.size():
		var d := ring[(k + 1) % ring.size()] - ring[k]
		if Vector2(d.y, -d.x).normalized().dot(front) * s > 0.7 and d.length() > face_len:
			face = k
			face_len = d.length()
	for k in ring.size():
		var p := ring[k]
		var q := ring[(k + 1) % ring.size()]
		var dir := q - p
		var ln := dir.length()
		if ln < 0.05:
			continue
		var n2 := Vector2(dir.y, -dir.x).normalized() * s
		var n := Vector3(n2.x, 0, n2.y)
		var u := Vector3(dir.x, 0, dir.y) / ln
		var parts := ceili(ln / 2.0)
		for sg in parts:
			var wm := p.lerp(q, (sg + 0.5) / parts) - n2 * 0.1
			CellBuilder.maybe_solid(boxes, Vector3(wm.x, base + h * 0.5, wm.y), Vector3(ln / parts, h, 0.2), atan2(-dir.y, dir.x), base)
		var brick := look < 0.34 or look < 0.5 and k != face
		var o := Vector3(p.x, base, p.y)
		var e := Vector3(q.x, base, q.y)
		var up := Vector3.UP * h
		bld.add_quad(o, e, e + up, o + up, n, (Color(0.98, 0.95, 0.92) if brick else wall) * (0.96 + 0.04 * n2.x), L["brick"] if brick else L["plaster"], 1.5 if brick else 3.0)
		if plinth and not brick:
			var pu := Vector3.UP * 0.55
			bld.add_quad(o + n * 0.03, e + n * 0.03, e + n * 0.03 + pu, o + n * 0.03 + pu, n, trim.darkened(0.3), Meshes.layer("piedra") if rng.randf() < 0.4 else L["concrete"], 1.6)
		if k == face:
			_front(bld, det, boxes, rng, b, o, u, n, ln, h, floors, bars, gate, trim, L)
		else:
			var count := int(ln / 3.6)
			for f in floors:
				for i in count:
					if rng.randf() < 0.55:
						_window(bld, det, rng, o + u * (ln * (i + 0.5) / count) + Vector3.UP * (f * h / floors + 1.65), u, n, 1.1, 1.0, bars and f == 0, trim, L)
		if k != face and ln > 5.0 and rng.randf() < 0.42:
			_split_unit(det, o + u * rng.randf_range(0.8, ln - 0.8) + n * 0.2 + Vector3.UP * (h - 0.75), u, n, L)
	_roof(bld, det, boxes, rng, b, base, top, front, s, ring, wall, trim, look < 0.34, m, L)


## Frente: portón o cochera a un costado, puerta y ventanas en lo que queda.
static func _front(bld: Meshes.Builder, det: Detalle, boxes: Array, rng: RandomNumberGenerator, b: Dictionary, o: Vector3, u: Vector3, n: Vector3, ln: float,
		h: float, floors: int, bars: bool, gate: Color, trim: Color, L: Dictionary) -> void:
	var fh := h / floors
	var s0 := 0.4
	var near := det.near(o)
	var fine: Meshes.Builder = near[0]
	if b.has("cochera"):
		s0 = COCHERA + 1.55
		var c := o + u * COCHERA + n * 0.035 + Vector3.UP * 1.14
		Detalle.sticker(bld, c, n, u, 2.7, 2.28, gate, L["garage"], GATE)
		if b.has("alero"):
			var deep := float(b["alero"])
			var sheet := rng.randf() < 0.5
			var bs := Basis(u, Vector3.UP, u.cross(Vector3.UP)) * Basis(Vector3.RIGHT, 0.0)
			var far: Meshes.Builder = det.far(o)[0]
			far.add_box(o + u * COCHERA + n * deep * 0.5 + Vector3.UP * 2.58, Vector3(3.2, 0.09 if sheet else 0.16, deep),
				Color(0.86, 0.88, 0.9) if sheet else trim, bs, Meshes.layer("corrugated") if sheet else L["plaster"], 1.5)
			for x: float in [-1.45, 1.45]:
				var pp := o + u * (COCHERA + x) + n * (deep - 0.15) + Vector3.UP * 1.26
				far.add_box(pp, Vector3(0.1, 2.52, 0.1) if sheet else Vector3(0.28, 2.52, 0.28), Color(0.4, 0.4, 0.42) if sheet else Color(0.98, 0.95, 0.92), bs,
					L["metal"] if sheet else L["brick"], 1.5)
				CellBuilder.maybe_solid(boxes, pp, Vector3(0.28, 2.52, 0.28), atan2(-u.z, u.x), o.y)
	var room := ln - 0.4 - s0
	if room < 1.2:
		return
	var door := s0 + (0.75 if b.has("cochera") or rng.randf() < 0.5 else room - 0.75)
	Detalle.sticker(bld, o + u * door + n * 0.03 + Vector3.UP * 1.08, n, u, 0.98, 2.16, Color(1.0, 0.96, 0.92).darkened(rng.randf_range(0.0, 0.25)), L["door"], DOOR)
	var bs2 := Basis(u, Vector3.UP, u.cross(Vector3.UP))
	fine.add_box(o + u * door + n * 0.3 + Vector3.UP * 0.07, Vector3(1.3, 0.14, 0.6), Color(0.8, 0.79, 0.77), bs2, L["concrete"], 1.0)
	if not b.has("alero") and rng.randf() < 0.45:      # alerito sobre la puerta
		fine.add_box(o + u * door + n * 0.4 + Vector3.UP * 2.38, Vector3(1.6, 0.1, 0.8), trim, bs2, L["plaster"], 2.0)
	var a := s0 if door > s0 + room * 0.5 else door + 0.7
	var z := door - 0.7 if door > s0 + room * 0.5 else s0 + room
	var count := clampi(int((z - a) / 2.2), 0, 3)
	for i in count:
		_window(bld, det, rng, o + u * lerpf(a, z, (i + 0.5) / count) + Vector3.UP * 1.62, u, n, 1.5, 1.25, bars, trim, L)
	if floors > 1:
		var upper := maxi(2, int(ln / 2.8))
		for i in upper:
			_window(bld, det, rng, o + u * (ln * (i + 0.5) / upper) + Vector3.UP * (fh + 1.55), u, n, 1.4, 1.25, false, trim, L)
		if rng.randf() < 0.5:
			var w := ln / upper * 1.6
			var c := o + u * (ln - w * 0.5 - 0.3) + Vector3.UP * (fh + 0.1)
			bld.add_box(c + n * 0.45, Vector3(w, 0.14, 0.9), trim, bs2, L["plaster"], 2.0)
			var cut: Meshes.Builder = near[1]
			Detalle.sticker(cut, c + n * 0.88 + Vector3.UP * 0.5, n, u, w, 0.9, Color.WHITE, L["reja"], [0.0, w * 1.4, 0.0, 1.0])
	# medidores en la pared: luz arriba, gas abajo
	var mx := ln - 0.32
	fine.add_box(o + u * mx + n * 0.05 + Vector3.UP * 1.5, Vector3(0.28, 0.4, 0.14), Color(0.72, 0.73, 0.74), bs2, L["plain"])
	fine.add_box(o + u * mx + n * 0.03 + Vector3.UP * 0.45, Vector3(0.42, 0.55, 0.08), Color(0.62, 0.64, 0.66), bs2, L["metal"], 1.0)


static func _window(bld: Meshes.Builder, det: Detalle, rng: RandomNumberGenerator, c: Vector3, u: Vector3, n: Vector3, w: float, h: float, bars: bool, trim: Color, L: Dictionary) -> void:
	var k := float(rng.randi() % 9)                 # cada ventana decide sola si de noche tiene luz
	Detalle.sticker(bld, c + n * 0.03, n, u, w, h, Color.WHITE, L["window"], [WINDOW[0] + k, WINDOW[1] + k, WINDOW[2], WINDOW[3]])
	var near := det.near(c)
	var fine: Meshes.Builder = near[0]
	var shut := rng.randf()
	if shut < 0.5:                                   # persiana a medio bajar
		var sh := h * (0.22 if shut < 0.3 else 0.62)
		Detalle.sticker(fine, c + n * 0.05 + Vector3.UP * (h - sh) * 0.5, n, u, w * 0.94, sh, Color(0.96, 0.95, 0.92), Meshes.layer("shutter"), [0.0, 1.0, 0.0, sh])
	fine.add_box(c + n * 0.07 - Vector3.UP * (h * 0.5 + 0.03), Vector3(w + 0.16, 0.06, 0.16), trim, Basis(u, Vector3.UP, u.cross(Vector3.UP)), L["concrete"], 1.0)
	if bars:
		Detalle.sticker(near[1], c + n * 0.1, n, u, w + 0.06, h + 0.06, Color.WHITE, L["reja"], [0.0, w, 0.0, 1.0])


## Unidad exterior de aire: caja blanca con la rejilla del ventilador y sus dos ménsulas.
static func _split_unit(det: Detalle, c: Vector3, u: Vector3, n: Vector3, L: Dictionary) -> void:
	var fine: Meshes.Builder = det.near(c)[0]
	var bs := Basis(u, Vector3.UP, u.cross(Vector3.UP))
	fine.add_box(c, Vector3(0.8, 0.55, 0.3), Color(0.93, 0.93, 0.91), bs, L["plain"])
	for ring: Array in [[0.21, Color(0.35, 0.36, 0.38), 0.156], [0.07, Color(0.75, 0.75, 0.75), 0.16]]:
		var o := c - u * 0.14 + n * float(ring[2])
		for i in 8:
			var a := TAU * i / 8.0
			var b := TAU * (i + 1) / 8.0
			fine.add_tri(o, o + (u * cos(a) + Vector3.UP * sin(a)) * float(ring[0]), o + (u * cos(b) + Vector3.UP * sin(b)) * float(ring[0]), n, ring[1], L["plain"])
	fine.add_box(c - Vector3.UP * 0.31, Vector3(0.7, 0.04, 0.4), Color(0.4, 0.4, 0.42), bs, L["plain"])


static func _roof(bld: Meshes.Builder, det: Detalle, boxes: Array, rng: RandomNumberGenerator, b: Dictionary, base: float, top: float, front: Vector2, _s: float,
		ring: Array[Vector2], wall: Color, trim: Color, brick: bool, m: Vector2, L: Dictionary) -> void:
	var bx: Array = b["box"]
	var c := Vector2(float(bx[0]), float(bx[1])) * m
	var w := float(bx[2])
	var d := float(bx[3])
	var ang := float(bx[4])
	var u := Vector2(cos(ang), sin(ang)) * m
	var v := Vector2(-u.y, u.x)
	var h := top - base
	var yaw := atan2(-u.y, u.x)
	if b.has("solids"):
		for sv: Array in b["solids"]:
			var sc := Vector2(float(sv[0]), float(sv[1])) * m
			boxes.append([Vector3(sc.x, base + h * 0.5, sc.y), Vector3(float(sv[2]), h, float(sv[3])), yaw])
	else:
		boxes.append([Vector3(c.x, base + h * 0.5, c.y), Vector3(w, h, d), yaw])
	var area := 0.0
	for k in ring.size():
		area += ring[k].x * ring[(k + 1) % ring.size()].y - ring[(k + 1) % ring.size()].x * ring[k].y
	var whole := absf(area) * 0.5 > 0.85 * w * d
	var chimney := rng.randf() < 0.45
	if str(b["kind"]) == "casa_teja" and whole:
		var sheet := rng.randf() < 0.3
		_pitched(bld, c, u, v, w, d, top, rng.randf_range(0.9, 1.3) if sheet else rng.randf_range(1.5, 2.0), rng.randf() < 0.35,
			(SHEETS if sheet else TILES)[rng.randi() % 4], Meshes.layer("corrugated") if sheet else int(L["roof_tiles"]), wall if not brick else Color(0.98, 0.95, 0.92),
			int(L["brick"] if brick else L["plaster"]), trim, L)
		if chimney:
			var cp := c + u * w * 0.22 + v * d * 0.2
			bld.add_box(Vector3(cp.x, top + 1.25, cp.y), Vector3(0.5, 1.9, 0.5), Color(0.98, 0.95, 0.92), Basis(Vector3.UP, yaw), L["brick"], 1.5)
			bld.add_box(Vector3(cp.x, top + 2.25, cp.y), Vector3(0.66, 0.08, 0.66), Color(0.7, 0.69, 0.67), Basis(Vector3.UP, yaw), L["concrete"], 1.0)
	else:
		var rt: Array = b["roof"]
		var slab: Color = SLABS[rng.randi() % SLABS.size()]
		for k in range(0, rt.size() - 5, 6):
			var t: Array[Vector3] = []
			for i in 3:
				t.append(Vector3(float(rt[k + i * 2]) * m.x, top, float(rt[k + i * 2 + 1]) * m.y))
			bld.add_tri(t[0], t[1], t[2], Vector3.UP, slab, L["roof_flat"], 3.0)
		var up := Vector3.UP * (0.55 if rng.randf() < 0.7 else 0.2)
		for k in ring.size():
			var p := Vector3(ring[k].x, top, ring[k].y)
			var q3 := ring[(k + 1) % ring.size()]
			var q := Vector3(q3.x, top, q3.y)
			var n := Vector3(q.z - p.z, 0, p.x - q.x).normalized() * signf(area)
			var col := (Color(0.98, 0.95, 0.92) if brick else wall) * 0.98
			bld.add_quad(p, q, q + up, p + up, n, col, L["brick"] if brick else L["plaster"], 1.5 if brick else 3.0)
			bld.add_quad(p - n * 0.14, q - n * 0.14, q - n * 0.14 + up, p - n * 0.14 + up, -n, col * 0.9, L["plaster"], 3.0)
			bld.add_quad(p + n * 0.05 + up, q + n * 0.05 + up, q - n * 0.18 + up, p - n * 0.18 + up, Vector3.UP, trim, L["concrete"], 1.5)
			bld.add_quad(p + n * 0.05 + up * 0.8, q + n * 0.05 + up * 0.8, q + n * 0.05 + up, p + n * 0.05 + up, n, trim, L["concrete"], 1.5)
		if bool(b.get("tank", false)):
			_tank(bld, rng, c, front if front != Vector2.ZERO else v, minf(w, d), top, L)
	if rng.randf() < 0.28:                           # antena satelital
		var a := c + u * w * rng.randf_range(-0.3, 0.3) + v * d * 0.3
		var y := top + (1.5 if str(b["kind"]) == "casa_teja" else 0.5)
		var fine: Meshes.Builder = det.far(Vector3(a.x, 0, a.y))[0]
		var o := Vector3(a.x, y + 0.75, a.y)
		fine.add_box(o - Vector3.UP * 0.5, Vector3(0.05, 1.1, 0.05), Color(0.6, 0.6, 0.62), Basis.IDENTITY, L["plain"])
		var look := Vector3(0.15, 0.55, -0.85).normalized()      # apuntan al norte
		var bs := Basis.looking_at(-look, Vector3.UP)
		var red := Color(0.78, 0.2, 0.16) if rng.randf() < 0.5 else Color(0.88, 0.88, 0.86)
		for i in 8:
			var p0 := o + bs * Vector3(cos(TAU * i / 8.0) * 0.38, sin(TAU * i / 8.0) * 0.38, 0) + look * 0.1
			var p1 := o + bs * Vector3(cos(TAU * (i + 1) / 8.0) * 0.38, sin(TAU * (i + 1) / 8.0) * 0.38, 0) + look * 0.1
			fine.add_tri(o, p0, p1, look, red, L["plain"])
			fine.add_tri(o, p0, p1, -look, red.darkened(0.3), L["plain"])


## Tanque de agua sobre su base: negro, beige tricapa o de fibrocemento.
static func _tank(bld: Meshes.Builder, rng: RandomNumberGenerator, c: Vector2, front: Vector2, reach: float, top: float, L: Dictionary) -> void:
	var p := c - front * reach * 0.25
	var o := Vector3(p.x, top, p.y)
	var rise := 0.5 if rng.randf() < 0.6 else 1.3
	var bs := CellBuilder.basis_to(front)
	bld.add_box(o + Vector3.UP * rise * 0.5, Vector3(1.5, rise, 1.5), Color(0.92, 0.9, 0.86), bs, L["brick"] if rise > 1.0 else L["concrete"], 1.5)
	var col: Color = [Color(0.2, 0.2, 0.22), Color(0.83, 0.77, 0.64), Color(0.72, 0.72, 0.7), Color(0.2, 0.2, 0.22)][rng.randi() % 4]
	bld.add_lathe([Vector4(0, 0.55, 0.55, 0), Vector4(0.95, 0.57, 0.57, 0), Vector4(1.2, 0.4, 0.4, 0), Vector4(1.27, 0.18, 0.18, 0), Vector4(1.33, 0.17, 0.17, 0), Vector4(1.34, 0.0, 0.0, 0)],
		9, col, L["plain"], 1.0, 1.0, 0.0, TAU, Transform3D(Basis.IDENTITY, o + Vector3.UP * rise))


## Techo a dos aguas (o cuatro, 'hip') con alero, cara de abajo y frontón.
static func _pitched(bld: Meshes.Builder, c: Vector2, u: Vector2, v: Vector2, w: float, d: float, top: float, gh: float, hip: bool, col: Color, lay: int,
		wall: Color, wall_lay: int, trim: Color, L: Dictionary) -> void:
	if d > w:
		var t := u
		u = v
		v = t
		var tw := w
		w = d
		d = tw
	const OUT := 0.42
	var low := top - gh * OUT / (d * 0.5)
	var hu := w * 0.5 + OUT
	var hv := d * 0.5 + OUT
	var at := func(a: float, b: float, y: float) -> Vector3:
		var q := c + u * a + v * b
		return Vector3(q.x, y, q.y)
	var ru := hu - (d * 0.42 if hip else 0.0)
	var r0: Vector3 = at.call(-ru, 0.0, top + gh)
	var r1: Vector3 = at.call(ru, 0.0, top + gh)
	var slope := Vector2(hv, gh + top - low).length()
	for s: float in [-1.0, 1.0]:
		var a: Vector3 = at.call(-hu, hv * s, low)
		var b: Vector3 = at.call(hu, hv * s, low)
		var n := (b - a).cross(r0 - a).normalized()
		n = -n if n.y < 0.0 else n
		var tint := col * (0.95 + 0.05 * s)
		var cut := hu - ru
		bld.add_tri_uv(a, b, r1, n, tint, lay, Vector2(0, slope / 1.5), Vector2(hu * 2.0 / 1.5, slope / 1.5), Vector2((hu * 2.0 - cut) / 1.5, 0))
		bld.add_tri_uv(a, r1, r0, n, tint, lay, Vector2(0, slope / 1.5), Vector2((hu * 2.0 - cut) / 1.5, 0), Vector2(cut / 1.5, 0))
		var dn := Vector3.DOWN * 0.13
		var side := Vector3(v.x, 0, v.y) * s
		bld.add_quad(a, b, b + dn, a + dn, side, trim, L["plaster"], 3.0)                         # frentín y cielorraso del alero
		var ia: Vector3 = at.call(-hu, d * 0.5 * s, low - 0.13)
		var ib: Vector3 = at.call(hu, d * 0.5 * s, low - 0.13)
		bld.add_quad(a + dn, b + dn, ib, ia, Vector3.DOWN, trim, L["plaster"], 3.0)
		var e0: Vector3 = at.call(hu * s, -hv, low)
		var e1: Vector3 = at.call(hu * s, hv, low)
		var end := r1 if s > 0.0 else r0
		if hip:
			var hn := (e1 - e0).cross(end - e0).normalized()
			hn = -hn if hn.y < 0.0 else hn
			bld.add_tri_uv(e0, e1, end, hn, col * 0.97, lay, Vector2(0, slope / 1.5), Vector2(hv * 2.0 / 1.5, slope / 1.5), Vector2(hv / 1.5, 0))
			bld.add_quad(e0, e1, e1 + dn, e0 + dn, Vector3(u.x, 0, u.y) * s, trim, L["plaster"], 3.0)
		else:
			var g0: Vector3 = at.call(w * 0.5 * s, -d * 0.5, top)
			var g1: Vector3 = at.call(w * 0.5 * s, d * 0.5, top)
			var g2: Vector3 = at.call(w * 0.5 * s, 0.0, top + gh)
			bld.add_tri(g0, g1, g2, Vector3(u.x, 0, u.y) * s, wall, wall_lay, 1.5 if wall_lay == int(L["brick"]) else 3.0)
			for f: Array in [[e0, end], [e1, end]]:                                                # canto y cara de abajo del faldón que vuela
				var x := Vector3(u.x, 0, u.y) * s
				bld.add_quad(f[0], f[1], f[1] + dn, f[0] + dn, x, trim, L["plaster"], 3.0)
				bld.add_quad(f[0] + dn, f[1] + dn, f[1] + dn - x * OUT, f[0] + dn - x * OUT, Vector3.DOWN, trim, L["plaster"], 3.0)
