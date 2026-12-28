class_name Meshes
extends RefCounted
## Utilidades de mallas low-poly con colores por vértice y UN material compartido por todo el juego.
## Convención Godot: caras frontales en sentido horario; add_tri() corrige el orden según la normal deseada.

static var _material: StandardMaterial3D
static var _tree_mesh: ArrayMesh


static func shared_material() -> StandardMaterial3D:
	if _material == null:
		_material = StandardMaterial3D.new()
		_material.vertex_color_use_as_albedo = true
		_material.vertex_color_is_srgb = true
		_material.roughness = 1.0
		_material.metallic_specular = 0.2
	return _material


class Builder:
	var verts := PackedVector3Array()
	var norms := PackedVector3Array()
	var cols := PackedColorArray()

	func add_tri(a: Vector3, b: Vector3, c: Vector3, n: Vector3, col: Color) -> void:
		if (b - a).cross(c - a).dot(n) > 0.0:
			var t := b
			b = c
			c = t
		verts.append(a)
		verts.append(b)
		verts.append(c)
		norms.append(n)
		norms.append(n)
		norms.append(n)
		cols.append(col)
		cols.append(col)
		cols.append(col)

	func add_quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, col: Color) -> void:
		add_tri(a, b, c, n, col)
		add_tri(a, c, d, n, col)

	func add_box(center: Vector3, size: Vector3, col: Color, basis: Basis = Basis.IDENTITY) -> void:
		var h := size * 0.5
		var faces := [
			[Vector3(1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, 1)],
			[Vector3(-1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, 1)],
			[Vector3(0, 1, 0), Vector3(1, 0, 0), Vector3(0, 0, 1)],
			[Vector3(0, -1, 0), Vector3(1, 0, 0), Vector3(0, 0, 1)],
			[Vector3(0, 0, 1), Vector3(1, 0, 0), Vector3(0, 1, 0)],
			[Vector3(0, 0, -1), Vector3(1, 0, 0), Vector3(0, 1, 0)],
		]
		for f: Array in faces:
			var n: Vector3 = f[0]
			var u: Vector3 = f[1]
			var v: Vector3 = f[2]
			var cn := center + basis * (n * h)
			var uu := basis * (u * h)
			var vv := basis * (v * h)
			var nn := basis * n
			add_quad(cn - uu - vv, cn + uu - vv, cn + uu + vv, cn - uu + vv, nn, col)

	func is_empty() -> bool:
		return verts.is_empty()

	func arrays() -> Array:
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = verts
		a[Mesh.ARRAY_NORMAL] = norms
		a[Mesh.ARRAY_COLOR] = cols
		return a

	func to_mesh() -> ArrayMesh:
		var m := ArrayMesh.new()
		if not verts.is_empty():
			m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays())
			m.surface_set_material(0, Meshes.shared_material())
		return m


## Árbol low-poly (tronco + copa octaédrica): 8 + 8 triángulos.
static func tree_mesh(trunk: Color, leaves: Color) -> ArrayMesh:
	if _tree_mesh != null:
		return _tree_mesh
	var b := Builder.new()
	b.add_box(Vector3(0, 1.2, 0), Vector3(0.35, 2.4, 0.35), trunk)
	var top := Vector3(0, 6.5, 0)
	var bot := Vector3(0, 2.0, 0)
	var mid := 4.0
	var r := 2.4
	var ring: Array[Vector3] = []
	for k in 6:
		var a := TAU * k / 6.0
		ring.append(Vector3(cos(a) * r, mid, sin(a) * r))
	for k in 6:
		var p := ring[k]
		var q := ring[(k + 1) % 6]
		var n_up := (p - top).cross(q - top).normalized()
		if n_up.y < 0:
			n_up = -n_up
		b.add_tri(top, p, q, n_up, leaves)
		var n_dn := (p - bot).cross(q - bot).normalized()
		if n_dn.y > 0:
			n_dn = -n_dn
		b.add_tri(bot, p, q, n_dn, leaves.darkened(0.15))
	_tree_mesh = b.to_mesh()
	return _tree_mesh
