class_name CellBuilder
extends RefCounted
## Convierte el JSON de una celda en datos de malla (en un hilo) y luego en nodos (en el hilo principal).
## Las coordenadas del JSON son locales al centro de la celda; el espejado permite la ciudad simulada.

const WORLD_LAYER := 1


## Copia de estilos en estructuras simples, para leer sin riesgo desde otros hilos.
class Styles:
	var ground: Dictionary = {}  # kind -> Color
	var curb: float = 0.12
	var walls: Dictionary = {}  # kind -> PackedColorArray
	var roofs: Dictionary = {}
	var gable: Dictionary = {}  # kind -> float (0 = techo plano)
	var trunk: Color
	var leaves: PackedColorArray

	static func from_resources(pal: GroundPalette, styles: Array[BuildingStyle]) -> Styles:
		var s := Styles.new()
		s.ground = pal.colors.duplicate()
		s.curb = pal.curb_height
		s.trunk = pal.tree_trunk
		s.leaves = pal.tree_leaves
		for st in styles:
			s.walls[st.kind] = st.wall_colors
			s.roofs[st.kind] = st.roof_colors
			s.gable[st.kind] = st.gable_height if st.gable else 0.0
		return s

	func pick(table: Dictionary, kind: String, key: String) -> Color:
		var arr: PackedColorArray = table.get(kind, table.get("default", PackedColorArray([Color.WHITE])))
		return arr[absi(key.hash()) % arr.size()]

	func gable_of(kind: String) -> float:
		return float(gable.get(kind, gable.get("default", 0.0)))


static func build(path: String, styles: Styles, center: Vector2, mirror_x: bool, mirror_z: bool) -> Dictionary:
	var t0 := Time.get_ticks_usec()
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var m := Vector2(-1.0 if mirror_x else 1.0, -1.0 if mirror_z else 1.0)
	var ground := Meshes.Builder.new()
	var gd: Dictionary = d["ground"]
	for kind: String in gd:
		var tris: Array = gd[kind]
		var col: Color = styles.ground.get(kind, Color.MAGENTA)
		var lift := styles.curb if kind == "sidewalk" else 0.0
		var edges := {}
		var k := 0
		while k + 5 < tris.size():
			var p := [Vector2(float(tris[k]), float(tris[k + 1])) * m,
				Vector2(float(tris[k + 2]), float(tris[k + 3])) * m,
				Vector2(float(tris[k + 4]), float(tris[k + 5])) * m]
			var a := _v3(p[0], center, lift)
			var b := _v3(p[1], center, lift)
			var c := _v3(p[2], center, lift)
			ground.add_tri(a, b, c, Vector3.UP, col)
			if lift > 0.0:
				for e in 3:
					var p1: Vector2 = p[e]
					var p2: Vector2 = p[(e + 1) % 3]
					var key := _edge_key(p1, p2)
					if edges.has(key):
						edges[key] = null
					else:
						edges[key] = [p1, p2, p[(e + 2) % 3]]
			k += 6
		# Cordón: paredes en los bordes que pertenecen a un solo triángulo.
		for key: Vector4i in edges:
			var e: Variant = edges[key]
			if e == null:
				continue
			var ea: Array = e
			var p1: Vector2 = ea[0]
			var p2: Vector2 = ea[1]
			var inner: Vector2 = ea[2]
			var dir := (p2 - p1)
			var n2 := Vector2(dir.y, -dir.x).normalized()
			if n2.dot(inner - p1) > 0.0:
				n2 = -n2
			var n := Vector3(n2.x, 0, n2.y)
			ground.add_quad(_v3(p1, center, 0.0), _v3(p2, center, 0.0), _v3(p2, center, lift), _v3(p1, center, lift),
				n, col.darkened(0.2))

	var bld := Meshes.Builder.new()
	var boxes: Array = []
	for bv: Variant in d["buildings"]:
		var b: Dictionary = bv
		_add_building(bld, boxes, b, styles, center, m)

	var trees: Array[Transform3D] = []
	var tl: Array = d["trees"]
	var t := 0
	while t + 1 < tl.size():
		var lp := Vector2(float(tl[t]), float(tl[t + 1])) * m
		var w := lp + center
		var hh := float(absi(hash(Vector2i(roundi(w.x * 10), roundi(w.y * 10)))) % 1000) / 1000.0
		var basis := Basis(Vector3.UP, hh * TAU).scaled(Vector3.ONE * (0.75 + hh * 0.6))
		trees.append(Transform3D(basis, Vector3(lp.x, Terrain.height_at(w.x, w.y), lp.y)))
		t += 2
	return {
		"ground": ground.arrays(), "buildings": bld.arrays() if not bld.is_empty() else [],
		"boxes": boxes, "trees": trees, "tris": (ground.verts.size() + bld.verts.size()) / 3,
		"build_ms": (Time.get_ticks_usec() - t0) / 1000.0,
	}


static func _v3(local: Vector2, center: Vector2, lift: float) -> Vector3:
	var w := local + center
	return Vector3(local.x, Terrain.height_at(w.x, w.y) + lift, local.y)


static func _edge_key(a: Vector2, b: Vector2) -> Vector4i:
	var ia := Vector2i(roundi(a.x * 100), roundi(a.y * 100))
	var ib := Vector2i(roundi(b.x * 100), roundi(b.y * 100))
	if ia.x > ib.x or (ia.x == ib.x and ia.y > ib.y):
		var tmp := ia
		ia = ib
		ib = tmp
	return Vector4i(ia.x, ia.y, ib.x, ib.y)


static func _add_building(bld: Meshes.Builder, boxes: Array, b: Dictionary, styles: Styles, center: Vector2, m: Vector2) -> void:
	var id := str(b["id"])
	var kind := str(b["kind"])
	var h := float(b["h"])
	var ring_raw: Array = b["ring"]
	var ring: Array[Vector2] = []
	var base := INF
	var i := 0
	while i + 1 < ring_raw.size():
		var p := Vector2(float(ring_raw[i]), float(ring_raw[i + 1])) * m
		ring.append(p)
		var w := p + center
		base = minf(base, Terrain.height_at(w.x, w.y))
		i += 2
	if ring.size() < 3:
		return
	var style_kind := kind if styles.walls.has(kind) else ("house" if bool(b["invented"]) else "default")
	var wall := styles.pick(styles.walls, style_kind, id)
	var roof := styles.pick(styles.roofs, style_kind, id)
	var top := base + h
	# Orientación del anillo (fórmula del área) para saber hacia dónde mira cada pared.
	var area2 := 0.0
	for k in ring.size():
		var p := ring[k]
		var q := ring[(k + 1) % ring.size()]
		area2 += p.x * q.y - q.x * p.y
	var s := 1.0 if area2 > 0.0 else -1.0
	for k in ring.size():
		var p := ring[k]
		var q := ring[(k + 1) % ring.size()]
		var dir := q - p
		if dir.length_squared() < 0.0001:
			continue
		var n2 := Vector2(dir.y, -dir.x).normalized() * s
		var shade := 0.92 + 0.08 * n2.x  # leve variación por orientación
		bld.add_quad(Vector3(p.x, base, p.y), Vector3(q.x, base, q.y), Vector3(q.x, top, q.y), Vector3(p.x, top, p.y),
			Vector3(n2.x, 0, n2.y), wall * shade)
	var bx: Array = b["box"]
	var bc := Vector2(float(bx[0]), float(bx[1])) * m
	var bw := float(bx[2])
	var bd := float(bx[3])
	var ang := float(bx[4])
	var u := Vector2(cos(ang), sin(ang)) * m
	var v := Vector2(-u.y, u.x)
	var gh := styles.gable_of(style_kind)
	var foot_area := absf(area2) * 0.5
	if gh > 0.0 and foot_area > 0.85 * bw * bd:
		_add_gable(bld, bc, u, v, bw, bd, top, gh, roof, wall)
	else:
		var rt: Array = b["roof"]
		var k2 := 0
		while k2 + 5 < rt.size():
			var a := Vector2(float(rt[k2]), float(rt[k2 + 1])) * m
			var bb := Vector2(float(rt[k2 + 2]), float(rt[k2 + 3])) * m
			var c := Vector2(float(rt[k2 + 4]), float(rt[k2 + 5])) * m
			bld.add_tri(Vector3(a.x, top, a.y), Vector3(bb.x, top, bb.y), Vector3(c.x, top, c.y), Vector3.UP, roof)
			k2 += 6
	var yaw := atan2(-u.y, u.x)
	boxes.append([Vector3(bc.x, base + h * 0.5, bc.y), Vector3(bw, h, bd), yaw])


static func _add_gable(bld: Meshes.Builder, c: Vector2, u: Vector2, v: Vector2, w: float, d: float,
		top: float, gh: float, roof: Color, wall: Color) -> void:
	# Cumbrera a lo largo del lado más largo.
	if d > w:
		var tu := u
		u = v
		v = tu
		var tw := w
		w = d
		d = tw
	var hu := u * (w * 0.5)
	var hv := v * (d * 0.5)
	var e1a := c - hu - hv
	var e1b := c + hu - hv
	var e2a := c - hu + hv
	var e2b := c + hu + hv
	var ra := c - hu
	var rb := c + hu
	var y_r := top + gh
	var A := Vector3(e1a.x, top, e1a.y)
	var B := Vector3(e1b.x, top, e1b.y)
	var C := Vector3(e2a.x, top, e2a.y)
	var D := Vector3(e2b.x, top, e2b.y)
	var R1 := Vector3(ra.x, y_r, ra.y)
	var R2 := Vector3(rb.x, y_r, rb.y)
	var n1 := (B - A).cross(R1 - A).normalized()
	if n1.y < 0:
		n1 = -n1
	bld.add_quad(A, B, R2, R1, n1, roof)
	var n2 := (D - C).cross(R1 - C).normalized()
	if n2.y < 0:
		n2 = -n2
	bld.add_quad(C, D, R2, R1, n2, roof.darkened(0.1))
	# Hastiales (triángulos de pared) en las puntas.
	var wa := c - u * (w * 0.5)
	var wb := c + u * (w * 0.5)
	var hv2 := v * (d * 0.5)
	bld.add_tri(Vector3(wa.x - hv2.x, top, wa.y - hv2.y), Vector3(wa.x + hv2.x, top, wa.y + hv2.y), Vector3(wa.x, y_r, wa.y),
		Vector3(-u.x, 0, -u.y), wall)
	bld.add_tri(Vector3(wb.x - hv2.x, top, wb.y - hv2.y), Vector3(wb.x + hv2.x, top, wb.y + hv2.y), Vector3(wb.x, y_r, wb.y),
		Vector3(u.x, 0, u.y), wall)


## Hilo principal: crea los nodos de la celda a partir del resultado de build().
static func attach(result: Dictionary, parent: Node3D, center: Vector2, tree_mesh: Mesh) -> Node3D:
	var root := Node3D.new()
	root.position = Vector3(center.x, 0, center.y)
	var gmi := MeshInstance3D.new()
	var gm := ArrayMesh.new()
	gm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, result["ground"])
	gm.surface_set_material(0, Meshes.shared_material())
	gmi.mesh = gm
	gmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(gmi)
	var barr: Array = result["buildings"]
	if not barr.is_empty():
		var bmi := MeshInstance3D.new()
		var bm := ArrayMesh.new()
		bm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, barr)
		bm.surface_set_material(0, Meshes.shared_material())
		bmi.mesh = bm
		root.add_child(bmi)
	var trees: Array[Transform3D] = result["trees"]
	if not trees.is_empty():
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = tree_mesh
		mm.instance_count = trees.size()
		for i in trees.size():
			mm.set_instance_transform(i, trees[i])
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		root.add_child(mmi)
	var boxes: Array = result["boxes"]
	if not boxes.is_empty():
		var body := StaticBody3D.new()
		body.collision_layer = WORLD_LAYER
		body.collision_mask = 0
		for bv: Variant in boxes:
			var b: Array = bv
			var shape := BoxShape3D.new()
			shape.size = b[1]
			var owner_id := body.create_shape_owner(body)
			body.shape_owner_add_shape(owner_id, shape)
			body.shape_owner_set_transform(owner_id, Transform3D(Basis(Vector3.UP, float(b[2])), b[0]))
		root.add_child(body)
	parent.add_child(root)
	return root
