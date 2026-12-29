class_name Props
extends RefCounted
## Objetos de hitos cargados a mano (data/corrections/<zona>/landmarks.json): arcos, aros, torres,
## calesita, juegos, escalones y el cartel de la ciudad. Todos low-poly en la malla de la celda.
## 'yaw' (de los datos) es el ángulo de la dirección "adelante" en el plano (x, z).

static func add(bld: Meshes.Builder, cut: Meshes.Builder, boxes: Array, labels: Array, p: Dictionary,
		styles: CellBuilder.Styles, center: Vector2, m: Vector2) -> void:
	var L := styles.L
	var ty := str(p["type"])
	if ty == "steps":
		_steps(bld, boxes, p, center, m, L)
		return
	var pa: Array = p["pos"]
	var pos2 := Vector2(float(pa[0]), float(pa[1])) * m
	var y := Terrain.height_at(pos2.x + center.x, pos2.y + center.y)
	var yaw := float(p.get("yaw", 0.0))
	var fwd := Vector2(cos(yaw), sin(yaw)) * m
	var bs := CellBuilder.basis_to(fwd)
	var o := Vector3(pos2.x, y, pos2.y)
	var white := Color(0.95, 0.95, 0.95)
	match ty:
		"goal":
			var small := bool(p.get("small", false))
			var w := 3.0 if small else 7.3
			var h := 2.0 if small else 2.44
			for sx: float in [-0.5, 0.5]:
				bld.add_box(o + bs * Vector3(w * sx, h * 0.5, 0), Vector3(0.12, h, 0.12), white, bs, L["metal"], 1.0)
				bld.add_box(o + bs * Vector3(w * sx, 0.06, -1.0), Vector3(0.08, 0.08, 2.0), white, bs, L["metal"], 1.0)
			bld.add_box(o + bs * Vector3(0, h, 0), Vector3(w + 0.12, 0.12, 0.12), white, bs, L["metal"], 1.0)
		"hoop":
			# poste detrás del tablero, brazo y tablero blanco con aro naranja (como en la foto)
			bld.add_box(o + bs * Vector3(0, 1.6, -1.3), Vector3(0.18, 3.2, 0.18), white, bs, L["metal"], 1.0)
			bld.add_box(o + bs * Vector3(0, 3.1, -0.65), Vector3(0.12, 0.12, 1.3), white, bs, L["metal"], 1.0)
			bld.add_box(o + bs * Vector3(0, 3.35, 0), Vector3(1.8, 1.05, 0.06), white, bs, L["plain"])
			bld.add_box(o + bs * Vector3(0, 3.2, 0.04), Vector3(0.6, 0.45, 0.02), Color(0.2, 0.2, 0.2), bs, L["plain"])
			var r := o + bs * Vector3(0, 3.05, 0.3)
			for k in 4:
				var a := TAU * k / 4.0
				bld.add_box(r + bs * Vector3(cos(a) * 0.22, 0, sin(a) * 0.22), Vector3(0.3, 0.03, 0.03),
					Color(0.95, 0.45, 0.1), bs * Basis(Vector3.UP, a + PI * 0.5), L["plain"])
		"agency_tower":
			var h := float(p.get("h", 4.0))
			bld.add_box(o + Vector3(0, h * 0.5, 0), Vector3(1.8, h, 1.8), Color(0.2, 0.4, 0.75), bs, L["plaster"], 2.0)
			bld.add_box(o + Vector3(0, h + 0.15, 0), Vector3(2.2, 0.3, 2.2), white, bs, L["plain"])
			boxes.append([o + Vector3(0, h * 0.5, 0), Vector3(1.8, h, 1.8), atan2(-fwd.y, fwd.x)])
			var txt := str(p.get("text", ""))
			for k in 4:
				var dir := fwd.rotated(PI * 0.5 * k)
				var b2 := CellBuilder.basis_to(dir)
				labels.append({"pos": o + Vector3(0, h - 0.6, 0) + Vector3(dir.x, 0, dir.y) * 0.92, "basis": b2,
					"text": txt.replace(" ", "\n"), "size": 40, "px": 0.008, "color": Color.WHITE})
		"water_tower":
			var h := float(p.get("h", 6.0))
			var leg_h := h - 1.8
			var black := Color(0.12, 0.12, 0.13)
			for sx: float in [-0.8, 0.8]:
				for sz: float in [-0.6, 0.6]:
					bld.add_box(o + bs * Vector3(sx, leg_h * 0.5, sz), Vector3(0.14, leg_h, 0.14), black, bs, L["metal"], 1.0)
			for yy: float in [leg_h * 0.35, leg_h * 0.7]:
				bld.add_box(o + bs * Vector3(0, yy, -0.6), Vector3(1.6, 0.08, 0.08), black, bs, L["metal"], 1.0)
				bld.add_box(o + bs * Vector3(0, yy, 0.6), Vector3(1.6, 0.08, 0.08), black, bs, L["metal"], 1.0)
			bld.add_box(o + bs * Vector3(0, leg_h + 0.9, 0), Vector3(2.6, 1.8, 1.9), Color(0.95, 0.35, 0.12), bs, L["metal"], 1.0)
			boxes.append([o + Vector3(0, leg_h * 0.5, 0), Vector3(1.8, leg_h, 1.4), atan2(-fwd.y, fwd.x)])
		"carousel":
			var r := float(p.get("r", 5.0))
			bld.add_cylinder(o, r, 0.4, 12, Color(0.9, 0.8, 0.6), L["concrete"])
			bld.add_cylinder(o + Vector3(0, 0.4, 0), 0.25, 3.2, 6, Color(0.95, 0.85, 0.3), L["metal"])
			var top := o + Vector3(0, 5.2, 0)
			var cols := [Color(0.9, 0.2, 0.2), Color(1, 1, 1), Color(0.95, 0.8, 0.2), Color(1, 1, 1)]
			for k in 12:
				var a0 := TAU * k / 12.0
				var a1 := TAU * (k + 1) / 12.0
				var p0 := o + Vector3(cos(a0) * (r + 0.3), 3.6, sin(a0) * (r + 0.3))
				var p1 := o + Vector3(cos(a1) * (r + 0.3), 3.6, sin(a1) * (r + 0.3))
				var n := (p1 - top).cross(p0 - top).normalized()
				if n.y < 0:
					n = -n
				bld.add_tri(top, p0, p1, n, cols[k % 4], L["plain"])
				bld.add_quad(p0, p1, p1 + Vector3.DOWN * 0.5, p0 + Vector3.DOWN * 0.5,
					Vector3(cos((a0 + a1) / 2), 0, sin((a0 + a1) / 2)), cols[(k + 1) % 4], L["plain"])
			for k in 6:
				var a := TAU * k / 6.0
				var hp := o + Vector3(cos(a) * r * 0.7, 0.4, sin(a) * r * 0.7)
				bld.add_box(hp + Vector3(0, 1.6, 0), Vector3(0.06, 3.2, 0.06), Color(0.95, 0.85, 0.3), Basis.IDENTITY, L["metal"], 1.0)
				var hb := CellBuilder.basis_to(Vector2(-sin(a), cos(a)))
				bld.add_box(hp + Vector3(0, 1.0, 0), Vector3(0.3, 0.55, 1.1), [Color(0.95, 0.95, 0.9), Color(0.5, 0.3, 0.2), Color(0.3, 0.3, 0.3)][k % 3], hb, L["plain"])
			boxes.append([o + Vector3(0, 1.5, 0), Vector3(r * 1.6, 3.0, r * 1.6), 0.0])
		"playground_set":
			var yel := Color(0.98, 0.82, 0.15)
			var grn := Color(0.25, 0.7, 0.45)
			# torre con tobogán
			var t := o + bs * Vector3(-6, 0, 0)
			for sx: float in [-0.9, 0.9]:
				for sz: float in [-0.9, 0.9]:
					bld.add_box(t + bs * Vector3(sx, 1.4, sz), Vector3(0.12, 2.8, 0.12), grn, bs, L["metal"], 1.0)
			bld.add_box(t + bs * Vector3(0, 1.5, 0), Vector3(2.0, 0.12, 2.0), Color(0.6, 0.4, 0.25), bs, L["plain"])
			var roof_top := t + Vector3(0, 3.6, 0)
			for k in 4:
				var a0 := PI * 0.5 * k + PI * 0.25
				var a1 := a0 + PI * 0.5
				var p0 := t + bs * Vector3(cos(a0) * 1.5, 2.8, sin(a0) * 1.5)
				var p1 := t + bs * Vector3(cos(a1) * 1.5, 2.8, sin(a1) * 1.5)
				var n := (p1 - roof_top).cross(p0 - roof_top).normalized()
				if n.y < 0:
					n = -n
				bld.add_tri(roof_top, p0, p1, n, yel, L["plain"])
			var s0 := t + bs * Vector3(1.0, 1.5, 0)
			var s1 := t + bs * Vector3(4.2, 0.2, 0)
			var sw := bs * Vector3(0, 0, 0.45)
			var sn := (s1 - s0).cross(sw).normalized()
			if sn.y < 0:
				sn = -sn
			bld.add_quad(s0 - sw, s1 - sw, s1 + sw, s0 + sw, sn, Color(0.2, 0.6, 0.85), L["plain"])
			# hamacas
			var hm := o + bs * Vector3(5, 0, 3)
			for sx: float in [-1.6, 1.6]:
				bld.add_box(hm + bs * Vector3(sx, 1.25, 0), Vector3(0.1, 2.5, 0.1), yel, bs, L["metal"], 1.0)
			bld.add_box(hm + bs * Vector3(0, 2.5, 0), Vector3(3.4, 0.1, 0.1), yel, bs, L["metal"], 1.0)
			for sx: float in [-0.7, 0.7]:
				bld.add_box(hm + bs * Vector3(sx, 1.5, 0), Vector3(0.03, 2.0, 0.03), Color(0.3, 0.3, 0.3), bs, L["plain"])
				bld.add_box(hm + bs * Vector3(sx, 0.5, 0), Vector3(0.5, 0.05, 0.25), Color(0.9, 0.3, 0.2), bs, L["plain"])
			# sube y baja
			var sb := o + bs * Vector3(3, 0, -5)
			bld.add_box(sb + Vector3(0, 0.25, 0), Vector3(0.3, 0.5, 0.3), grn, bs, L["metal"], 1.0)
			bld.add_box(sb + Vector3(0, 0.55, 0), Vector3(0.25, 0.08, 3.6), Color(0.9, 0.3, 0.2), bs * Basis(Vector3.RIGHT, 0.12), L["plain"])
		"city_sign":
			var fd: Array = p.get("face_dir", [0.0, -1.0])
			var face := Vector2(float(fd[0]), float(fd[1])) * m
			var fb := CellBuilder.basis_to(face)
			bld.add_box(o + Vector3(0, 0.3, 0), Vector3(15.0, 0.6, 2.4), Color(0.85, 0.85, 0.85), fb, L["concrete"], 2.0)
			bld.add_box(o + Vector3(0, 0.75, 0), Vector3(13.0, 0.3, 1.2), Color(0.3, 0.3, 0.32), fb, L["plain"])
			labels.append({"kind": "text3d", "pos": o + Vector3(0, 1.85, 0), "basis": fb, "text": str(p.get("text", "")),
				"size": 128, "px": 0.016, "depth": 0.35, "color": Color(0.97, 0.97, 0.95)})
			boxes.append([o + Vector3(0, 0.6, 0), Vector3(15.0, 1.2, 2.4), atan2(-face.y, face.x)])
		"parked_car":
			var cols := {"blanco": Color(0.95, 0.95, 0.95), "gris": Color(0.6, 0.62, 0.65), "rojo": Color(0.75, 0.12, 0.1),
				"azul": Color(0.15, 0.25, 0.55), "negro": Color(0.12, 0.12, 0.14)}
			var c: Color = cols.get(str(p.get("color", "gris")), Color.GRAY)
			bld.add_box(o + bs * Vector3(0, 0.6, 0), Vector3(1.75, 0.65, 4.1), c, bs, L["plain"])
			bld.add_box(o + bs * Vector3(0, 1.15, -0.2), Vector3(1.55, 0.5, 2.1), c * 0.9, bs, L["plain"])
			bld.add_box(o + bs * Vector3(0, 1.15, -0.2), Vector3(1.57, 0.36, 1.7), Color(0.2, 0.25, 0.3), bs, L["plain"])
			for wx: float in [-0.8, 0.8]:
				for wz: float in [-1.3, 1.3]:
					bld.add_box(o + bs * Vector3(wx, 0.3, wz), Vector3(0.24, 0.6, 0.6), Color(0.08, 0.08, 0.08), bs, L["plain"])
			boxes.append([o + Vector3(0, 0.75, 0), Vector3(1.75, 1.5, 4.1), atan2(-fwd.y, fwd.x) + PI * 0.5])
		_:
			bld.add_box(o + Vector3(0, 0.5, 0), Vector3(1, 1, 1), Color.MAGENTA, bs, L["plain"])


static func _steps(bld: Meshes.Builder, boxes: Array, p: Dictionary, center: Vector2, m: Vector2, L: Dictionary) -> void:
	var aa: Array = p["a"]
	var ba: Array = p["b"]
	var ta: Array = p["toward"]
	var a := Vector2(float(aa[0]), float(aa[1])) * m
	var b := Vector2(float(ba[0]), float(ba[1])) * m
	var tw := Vector2(float(ta[0]), float(ta[1])) * m
	var count := int(p["count"])
	var depth := float(p["depth"])
	var rise := float(p["rise"])
	var dir := b - a
	var len := dir.length()
	var bs := CellBuilder.basis_to(tw)
	var y := Terrain.height_at(a.x + center.x, a.y + center.y)
	for k in count:
		var h := (count - k) * rise
		var c := (a + b) * 0.5 + tw * ((k + 0.5) * depth)
		bld.add_box(Vector3(c.x, y + h * 0.5, c.y), Vector3(len, h, depth), Color(0.88, 0.87, 0.84), bs, L["concrete"], 2.0)
		boxes.append([Vector3(c.x, y + h * 0.5, c.y), Vector3(depth, h, len), atan2(-tw.y, tw.x)])
