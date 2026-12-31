class_name Piezas
extends RefCounted
## Objetos armados con formas simples definidas en los datos (data/corrections/<zona>/rotondas.json, "modelos"):
## techos de estación, surtidores, tótems, esculturas. Van a la malla compartida de la celda, sin materiales nuevos.
## Ejes del modelo: x = derecha de quien lo mira de frente, y = arriba, z = hacia adelante ('yaw' del objeto).


static func add(bld: Meshes.Builder, boxes: Array, labels: Array, p: Dictionary, center: Vector2, m: Vector2, cut: Meshes.Builder = null) -> void:
	var pa: Array = p["pos"]
	var q := Vector2(float(pa[0]), float(pa[1])) * m
	var o := Vector3(q.x, Terrain.height_at(q.x + center.x, q.y + center.y), q.y)
	var yaw := float(p.get("yaw", 0.0))
	var bs := CellBuilder.basis_to(Vector2(cos(yaw), sin(yaw)) * m)
	var turn := atan2(-bs.x.z, bs.x.x)
	var auto: Array = [] if p.has("hito") else boxes      # un hito trae sus choques propios: sus molduras no frenan a nadie
	for v: Array in p["p"]:
		match str(v[0]):
			"caja":       # centro, tamaño, color, capa, giro en grados alrededor de z y de x
				var r := Basis(Vector3.BACK, deg_to_rad(float(v[5]) if v.size() > 5 else 0.0)) * Basis(Vector3.RIGHT, deg_to_rad(float(v[6]) if v.size() > 6 else 0.0))
				if cut and str(v[4]) == "reja":
					_bars(cut, o + bs * _v(v[1]), _v(v[2]), Color.html(str(v[3])), bs * r)
				else:
					bld.add_box(o + bs * _v(v[1]), _v(v[2]), Color.html(str(v[3])), bs * r, Meshes.layer(str(v[4])), float({"brick": 2.6, "piedra": 2.2, "ladrillo_viejo": 2.0}.get(str(v[4]), 1.0)))
				if r.y.y > 0.95:
					CellBuilder.maybe_solid(auto, o + bs * _v(v[1]), _v(v[2]), turn, o.y)
			"cono":       # centro de la base, radio de abajo y de arriba, alto, lados, giro, color, capa
				_cone(bld, o + bs * _v(v[1]), bs, float(v[2]), float(v[3]), float(v[4]), int(v[5]), deg_to_rad(float(v[6])), Color.html(str(v[7])), Meshes.layer(str(v[8])))
			"agua":       # boquilla, alto: surtidor de seis hilos que se abren y caen
				_jet(bld, o + bs * _v(v[1]), float(v[2]))
			"cil":        # base, radio, alto, color, capa
				bld.add_cylinder(o + bs * _v(v[1]), float(v[2]), float(v[3]), 8, Color.html(str(v[4])), Meshes.layer(str(v[5])))
				CellBuilder.maybe_solid(auto, o + bs * (_v(v[1]) + Vector3.UP * float(v[3]) * 0.5), Vector3(float(v[2]) * 1.8, float(v[3]), float(v[2]) * 1.8), turn, o.y)
			"luz":        # centro, radio, color, fuerza, halo (de noche; el resplandor en el suelo lo pinta tools/osm/luces.py)
				if float(v[5]) > 0.0:
					labels.append({"kind": "halo", "pos": o + bs * _v(v[1]), "color": Color.html(str(v[3])), "size": float(v[5])})
			"calco":      # centro, nombre en carteles.json, ancho, alto (0 = proporción), brillo de noche, lado
				labels.append({"kind": "calco", "pos": o + bs * _v(v[1]), "basis": bs * Basis(Vector3.UP, 0.0 if float(v[6]) > 0.0 else PI),
					"name": str(v[2]), "w": float(v[3]), "h": float(v[4]), "luz": float(v[5])})
			"bola":       # centro, radio, color, capa
				var rings: Array = []
				var rad := float(v[2])
				for k in 7:
					var a := -PI * 0.5 + PI * k / 6.0
					rings.append(Vector4(sin(a) * rad, cos(a) * rad, cos(a) * rad, 0.0))
				bld.add_lathe(rings, 10, Color.html(str(v[3])), Meshes.layer(str(v[4])), 2.0, 1.0, 0.0, TAU, Transform3D(bs, o + bs * _v(v[1])))
			"perfil":     # contorno [x, y], z desde y hasta, color, capa
				_slab(bld, o, bs, _pts(v[1]), float(v[2]), float(v[3]), Color.html(str(v[4])), Meshes.layer(str(v[5])))
				var side: Array[Vector3] = []
				for q2 in _pts(v[1]):
					side.append(o + bs * Vector3(q2.x, q2.y, (float(v[2]) + float(v[3])) * 0.5))
				CellBuilder.maybe_solid_face(auto, side, absf(float(v[3]) - float(v[2])), o.y)
			"techo":      # contorno [x, z], y desde y hasta, color del borde, color de abajo, cuánto se achica abajo
				_roof(bld, o, bs, _pts(v[1]), float(v[2]), float(v[3]), Color.html(str(v[4])), Color.html(str(v[5])), float(v[6]))
			"texto":      # posición, texto, ancho, color, lado (1 adelante, -1 atrás), grados que se acuesta hacia atrás
				var t := str(v[2])
				var s := float(v[5]) if v.size() > 5 else 1.0
				var lean := Basis(Vector3.RIGHT, -deg_to_rad(float(v[6]) if v.size() > 6 else 0.0))
				labels.append({"text": t, "size": 96, "color": Color.html(str(v[4])), "pos": o + bs * _v(v[1]),
					"basis": bs * Basis(Vector3.UP, 0.0 if s > 0.0 else PI) * lean, "px": float(v[3]) / (0.56 * 96.0 * t.length())})
			"cara":       # polígono plano en 3D, visto de los dos lados: puntos, color, capa, escala
				var c3: Array[Vector3] = []
				for q3: Array in v[1]:
					c3.append(o + bs * _v(q3))
				var nn := (c3[1] - c3[0]).cross(c3[2] - c3[0]).normalized()
				if absf(nn.y) < 0.35:
					CellBuilder.maybe_solid_face(auto, c3, 0.12, o.y)
				for k in range(1, c3.size() - 1):
					for sg: float in [1.0, -1.0]:
						bld.add_tri(c3[0], c3[k], c3[k + 1], nn * sg, Color.html(str(v[2])), Meshes.layer(str(v[3])), float(v[4]))
			"piso":       # losa [x, z], y de abajo y de arriba, color de arriba, color de abajo, capa, escala
				var pp := _pts(v[1])
				var ix := Geometry2D.triangulate_polygon(pp)
				for k in range(0, ix.size(), 3):
					for up: bool in [true, false]:
						var t3: Array[Vector3] = []
						for j in 3:
							t3.append(o + bs * Vector3(pp[ix[k + j]].x, float(v[3] if up else v[2]), pp[ix[k + j]].y))
						bld.add_tri(t3[0], t3[1], t3[2], Vector3.UP if up else Vector3.DOWN, Color.html(str(v[4] if up else v[5])), Meshes.layer(str(v[6]) if up else "plain"), float(v[7]))
			"malla":      # color, capa, triángulos en base64 (int16 en milímetros; tools/osm/modelo.py)
				_mesh(bld, o, bs, Color.html(str(v[1])), Meshes.layer(str(v[2])), Marshalls.base64_to_raw(str(v[3])))
			"choca":      # centro, tamaño, grados de inclinación (rampas) y de giro
				boxes.append([o + bs * _v(v[1]), _v(v[2]), turn + deg_to_rad(float(v[4]) if v.size() > 4 else 0.0), deg_to_rad(float(v[3]) if v.size() > 3 else 0.0)])
				CellBuilder.fill_ramp(boxes, boxes[-1], o.y, 2.2)      # más arriba se pasa por debajo


## Pirámide o cono trunco de caras planas; arriba se tapa si no termina en punta.
static func _cone(bld: Meshes.Builder, c: Vector3, bs: Basis, r0: float, r1: float, h: float, n: int, giro: float, col: Color, lay: int) -> void:
	var up := Vector3.UP * h
	for k in n:
		var a := giro + TAU * k / n
		var b := giro + TAU * (k + 1) / n
		var da := bs * Vector3(cos(a), 0, sin(a))
		var db := bs * Vector3(cos(b), 0, sin(b))
		var nn := ((da + db).normalized() * h + Vector3.UP * (r0 - r1)).normalized()
		if r1 < 0.06:
			bld.add_tri(c + da * r0, c + db * r0, c + up, nn, col, lay)
			continue
		bld.add_quad(c + da * r0, c + db * r0, c + db * r1 + up, c + da * r1 + up, nn, col, lay)
		bld.add_tri(c + up, c + da * r1 + up, c + db * r1 + up, Vector3.UP, col, lay)


static func _jet(bld: Meshes.Builder, c: Vector3, h: float) -> void:
	var lay := Meshes.layer("plain")
	for k in 6:
		var out := Vector3(cos(TAU * k / 6.0), 0, sin(TAU * k / 6.0))
		var side := Vector3(-out.z, 0, out.x)
		var last := c
		var w0 := 0.02
		for i in range(1, 7):
			var t := i / 6.0
			var p := c + out * 0.42 * t + Vector3.UP * h * 4.0 * t * (1.0 - t)
			var w1 := 0.02 + 0.035 * t
			for s: float in [1.0, -1.0]:
				bld.add_quad(last - side * w0, last + side * w0, p + side * w1, p - side * w1, out * s, Color(0.9, 0.96, 0.98), lay)
			last = p
			w0 = w1


static func _mesh(bld: Meshes.Builder, o: Vector3, bs: Basis, col: Color, lay: int, raw: PackedByteArray) -> void:
	var t: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]
	for k in range(0, raw.size() - 17, 18):
		for j in 3:
			var i := k + j * 6
			t[j] = o + bs * (Vector3(raw.decode_s16(i), raw.decode_s16(i + 2), raw.decode_s16(i + 4)) * 0.001)
		var n := (t[1] - t[0]).cross(t[2] - t[0]).normalized()
		if n != Vector3.ZERO:
			bld.add_tri(t[0], t[1], t[2], n, col, lay)


static func _v(a: Array) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))


static func _pts(a: Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	for q: Array in a:
		out.append(Vector2(float(q[0]), float(q[1])))
	return out


static func _slab(bld: Meshes.Builder, o: Vector3, bs: Basis, pts: PackedVector2Array, z0: float, z1: float, col: Color, lay: int) -> void:
	var idx := Geometry2D.triangulate_polygon(pts)
	for k in range(0, idx.size(), 3):
		for z: float in [z0, z1]:
			var t: Array[Vector3] = []
			for j in 3:
				var q := pts[idx[k + j]]
				t.append(o + bs * Vector3(q.x, q.y, z))
			bld.add_tri(t[0], t[1], t[2], bs.z * (1.0 if z == z1 else -1.0), col, lay)
	var s := -1.0 if Geometry2D.is_polygon_clockwise(pts) else 1.0
	for k in pts.size():
		var a := pts[k]
		var b := pts[(k + 1) % pts.size()]
		var n := Vector2(b.y - a.y, a.x - b.x).normalized() * s
		bld.add_quad(o + bs * Vector3(a.x, a.y, z0), o + bs * Vector3(b.x, b.y, z0), o + bs * Vector3(b.x, b.y, z1), o + bs * Vector3(a.x, a.y, z1),
			bs * Vector3(n.x, n.y, 0), col * (0.9 + 0.1 * n.y), lay)


## Losa horizontal; con 'inset' el borde se cierra hacia abajo (marquesinas redondeadas).
static func _roof(bld: Meshes.Builder, o: Vector3, bs: Basis, pts: PackedVector2Array, y0: float, y1: float, side: Color, under: Color, inset: float) -> void:
	var c := Vector2.ZERO
	for q in pts:
		c += q / pts.size()
	var low := PackedVector2Array()
	for q in pts:
		low.append(q - (q - c).normalized() * inset)
	var idx := Geometry2D.triangulate_polygon(pts)
	for k in range(0, idx.size(), 3):
		var t: Array[Vector3] = []
		var d: Array[Vector3] = []
		for j in 3:
			t.append(o + bs * Vector3(pts[idx[k + j]].x, y1, pts[idx[k + j]].y))
			d.append(o + bs * Vector3(low[idx[k + j]].x, y0, low[idx[k + j]].y))
		bld.add_tri(t[0], t[1], t[2], Vector3.UP, Color(0.72, 0.71, 0.69), Meshes.layer("roof_flat"), 3.0)
		bld.add_tri(d[0], d[1], d[2], Vector3.DOWN, under, Meshes.layer("plain"))
	for k in pts.size():
		var j := (k + 1) % pts.size()
		var mid := (pts[k] + pts[j]) * 0.5 - c
		var e := (pts[j] - pts[k]).normalized()
		var n := Vector2(e.y, -e.x)
		if n.dot(mid) < 0.0:
			n = -n
		bld.add_quad(o + bs * Vector3(low[k].x, y0, low[k].y), o + bs * Vector3(low[j].x, y0, low[j].y), o + bs * Vector3(pts[j].x, y1, pts[j].y),
			o + bs * Vector3(pts[k].x, y1, pts[k].y), bs * Vector3(n.x, -0.3 if inset > 0.0 else 0.0, n.y).normalized(), side, Meshes.layer("plain"))


## Reja: barrotes calados (material recortado). Fina es una sola lámina; con cuerpo, las cuatro caras.
static func _bars(cut: Meshes.Builder, c: Vector3, size: Vector3, col: Color, b: Basis) -> void:
	var h := size * 0.5
	var up := b * Vector3(0, h.y, 0)
	var x := b * Vector3(h.x, 0, 0)
	var z := b * Vector3(0, 0, h.z)
	var faces: Array = [[z, x], [-z, x], [x, z], [-x, z]]      # [del centro a la cara, medio ancho]
	if minf(size.x, size.z) < 0.15:
		faces = [[Vector3.ZERO, x if size.x > size.z else z]]
	for f: Array in faces:
		var o := c + (f[0] as Vector3)
		var u: Vector3 = f[1]
		cut.add_quad_uv(o - u - up, o + u - up, o + u + up, o - u + up, u.cross(up).normalized(), Color.WHITE.lerp(col, 0.4), Meshes.layer("reja"),
			0.0, u.length() * 2.0, 0.0, maxf(1.0, roundf(size.y / 1.2)))
