class_name PoliceKit
extends RefCounted
## Lo que hace móvil de la Policía de Córdoba a una doble cabina: gráfica, barra de luces y barral. Y el uniforme.

static var _side: StandardMaterial3D
static var _bar: Array[StandardMaterial3D] = []
static var _cloth: StandardMaterial3D


static func _flat(col: Color, rough := 0.6) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	m.roughness = rough
	return m


static func _box(root: Node3D, at: Vector3, size: Vector3, mat: Material, tilt := 0.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = size
	mi.mesh = b
	mi.material_override = mat
	mi.position = at
	mi.rotation.x = tilt
	mi.layers = 1 | DayNight.BODY_LAYER
	mi.visibility_range_end = 170.0
	root.add_child(mi)
	return mi


## Devuelve las dos mitades de la barra de luces.
static func dress(chassis: Node3D, d: CarDef) -> Array[MeshInstance3D]:
	if _side == null:
		_side = StandardMaterial3D.new()
		_side.albedo_texture = load("res://textures/movil_policia.png")
		_side.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		_side.alpha_scissor_threshold = 0.5
		_side.roughness = 0.34
		_side.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	const N := 64
	var ys: Array[float] = [0.36, 0.62, d.deck_h - 0.21, d.deck_h - 0.07]
	for sx: float in [-1.0, 1.0]:
		for i in N:
			for j in ys.size() - 1:
				var q: Array = []
				for c: Vector2i in [Vector2i(i, j), Vector2i(i + 1, j), Vector2i(i + 1, j + 1), Vector2i(i, j + 1)]:
					var t := lerpf(-0.485, 0.485, float(c.x) / N)
					var y := ys[c.y]
					var u := t + 0.5
					# la lámina está dibujada con la trompa a la izquierda; del otro lado va el dibujo de abajo
					q.append([Vector3(sx * (CarBody._side_x(d, t, y) + 0.018), y, t * d.size.z),
						Vector2(u if sx < 0.0 else 1.0 - u, (0.0 if sx < 0.0 else 0.5) + 0.5 * (1.0 - (y - 0.3) / 0.9))])
				for k: int in ([0, 1, 2, 0, 2, 3] if sx > 0.0 else [0, 2, 1, 0, 3, 2]):
					st.set_normal(Vector3(sx, 0.08, 0).normalized())
					st.set_uv(q[k][1])
					st.add_vertex(q[k][0])
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = _side
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.layers = 1 | DayNight.BODY_LAYER
	mi.visibility_range_end = 150.0
	chassis.add_child(mi)
	var black := _flat(Color(0.03, 0.03, 0.035), 0.5)
	var top := d.size.y - 0.1
	var mid := lerpf(d.roof_front, d.roof_rear, 0.32) * d.size.z
	_box(chassis, Vector3(0, top + 0.035, mid), Vector3(1.16, 0.05, 0.2), black)
	# barral de la caja
	var rz := (d.roof_rear + 0.055) * d.size.z
	for sx: float in [-1.0, 1.0]:
		_box(chassis, Vector3(sx * 0.7, d.deck_h + 0.3, rz), Vector3(0.07, 0.62, 0.07), black)
		_box(chassis, Vector3(sx * 0.7, d.deck_h + 0.3, rz + 0.3), Vector3(0.06, 0.78, 0.06), black, -0.72)
	_box(chassis, Vector3(0, d.deck_h + 0.6, rz), Vector3(1.47, 0.07, 0.07), black)
	var out: Array[MeshInstance3D] = []
	for sx: float in [-1.0, 1.0]:
		var m := Meshes.emissive_material(Color(0.05, 0.25, 1.0), 0.5).duplicate() as StandardMaterial3D
		var half := _box(chassis, Vector3(sx * 0.3, top + 0.12, mid), Vector3(0.54, 0.12, 0.24), m)
		half.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		out.append(half)
	return out


## Gorra y chaleco azules sobre un modelo común, pegados a sus huesos.
static func uniform(h: Human) -> void:
	var sk := h.skeleton()
	if sk == null:
		return
	if _cloth == null:
		_cloth = _flat(Color(0.045, 0.07, 0.2), 0.85)
	var head := -1
	var chest := -1
	for i in sk.get_bone_count():
		var n := sk.get_bone_name(i).to_lower()
		if head < 0 and n.ends_with("head"):
			head = i
		if n.ends_with("spine2") or n.ends_with("chest") or n.ends_with("spine_03"):
			chest = i
	for b: Array in [[head, "gorra"], [chest, "chaleco"]]:
		if b[0] < 0:
			continue
		var at := BoneAttachment3D.new()
		sk.add_child(at)
		at.bone_idx = b[0]
		# las piezas se arman derechas, en la pose de descanso
		var fix := Node3D.new()
		var rest := sk.get_bone_global_rest(b[0])
		fix.transform = Transform3D(rest.basis.orthonormalized().inverse(), Vector3.ZERO)
		at.add_child(fix)
		if b[1] == "gorra":
			var c := MeshInstance3D.new()
			var cy := CylinderMesh.new()
			cy.top_radius = 0.118
			cy.bottom_radius = 0.112
			cy.height = 0.085
			cy.radial_segments = 14
			c.mesh = cy
			c.material_override = _cloth
			c.position = Vector3(0, 0.185, 0.01)
			fix.add_child(c)
			_box(fix, Vector3(0, 0.15, 0.14), Vector3(0.17, 0.014, 0.12), _cloth)
		else:
			_box(fix, Vector3(0, -0.04, 0.01), Vector3(0.355, 0.38, 0.275), _cloth)
			for s: float in [-1.0, 1.0]:
				var l := Label3D.new()
				l.text = "POLICIA"
				l.font_size = 40
				l.pixel_size = 0.0016
				l.outline_size = 0
				l.modulate = Color(0.95, 0.95, 0.95)
				l.position = Vector3(0, 0.05, 0.01 + s * 0.14)
				l.rotation.y = 0.0 if s > 0.0 else PI
				l.visibility_range_end = 40.0
				fix.add_child(l)
