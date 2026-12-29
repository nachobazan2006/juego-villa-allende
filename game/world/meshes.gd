class_name Meshes
extends RefCounted
## Mallas low-poly con textura (arreglo de texturas 64x64 estilo PS1) + color de vértice como tinte.
## Dos materiales compartidos por todo el juego: opaco y recortado (rejas, hojas de palmera).
## Convención Godot: caras frontales en sentido horario; add_tri() corrige el orden según la normal deseada.

const SHADER_OPAQUE := """
shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
uniform sampler2DArray layers : source_color, filter_nearest_mipmap, repeat_enable;
varying flat float layer;
void vertex() { layer = UV2.x; }
void fragment() {
	vec4 t = texture(layers, vec3(UV, layer));
	ALBEDO = t.rgb * (COLOR.rgb * COLOR.rgb);
	ROUGHNESS = 1.0;
}
"""
const SHADER_CUTOUT := """
shader_type spatial;
render_mode diffuse_lambert, specular_disabled, cull_disabled;
uniform sampler2DArray layers : source_color, filter_nearest_mipmap, repeat_enable;
varying flat float layer;
void vertex() { layer = UV2.x; }
void fragment() {
	vec4 t = texture(layers, vec3(UV, layer));
	if (t.a < 0.5) { discard; }
	ALBEDO = t.rgb * (COLOR.rgb * COLOR.rgb);
	ROUGHNESS = 1.0;
}
"""

static var _opaque: ShaderMaterial
static var _cutout: ShaderMaterial
static var _layers: Dictionary = {}
static var _array: Texture2DArray


## Carga res://textures/layers.png (tira vertical) y layers.json. Llamar una vez en el hilo principal.
static func init_textures() -> void:
	if _array != null:
		return
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://textures/layers.json"))
	_layers = meta["layers"]
	var size := int(meta["size"])
	var strip := (load("res://textures/layers.png") as Texture2D).get_image()
	if strip.is_compressed():
		strip.decompress()
	strip.convert(Image.FORMAT_RGBA8)
	var imgs: Array[Image] = []
	for i in strip.get_height() / size:
		var im := strip.get_region(Rect2i(0, i * size, size, size))
		im.generate_mipmaps()
		imgs.append(im)
	_array = Texture2DArray.new()
	_array.create_from_images(imgs)


static func layer(name: String) -> int:
	return int(_layers.get(name, 0))


static func _make(code: String) -> ShaderMaterial:
	init_textures()
	var sh := Shader.new()
	sh.code = code
	var m := ShaderMaterial.new()
	m.shader = sh
	m.set_shader_parameter("layers", _array)
	return m


static func shared_material() -> ShaderMaterial:
	if _opaque == null:
		_opaque = _make(SHADER_OPAQUE)
	return _opaque


static func cutout_material() -> ShaderMaterial:
	if _cutout == null:
		_cutout = _make(SHADER_CUTOUT)
	return _cutout


class Builder:
	var verts := PackedVector3Array()
	var norms := PackedVector3Array()
	var cols := PackedColorArray()
	var uvs := PackedVector2Array()
	var uv2s := PackedVector2Array()
	## Desplazamiento para calcular UV en coordenadas de mundo (sin cortes entre celdas).
	var uv_origin := Vector3.ZERO

	func add_tri_uv(a: Vector3, b: Vector3, c: Vector3, n: Vector3, col: Color, lay: int,
			ua: Vector2, ub: Vector2, uc: Vector2) -> void:
		if (b - a).cross(c - a).dot(n) > 0.0:
			var t := b
			b = c
			c = t
			var tu := ub
			ub = uc
			uc = tu
		var l := Vector2(lay, 0)
		verts.append(a)
		verts.append(b)
		verts.append(c)
		uvs.append(ua)
		uvs.append(ub)
		uvs.append(uc)
		for i in 3:
			norms.append(n)
			cols.append(col)
			uv2s.append(l)

	func planar_uv(p: Vector3, n: Vector3, scale: float) -> Vector2:
		var w := p + uv_origin
		if absf(n.y) > 0.6:
			return Vector2(w.x, w.z) / scale
		var t := Vector3(-n.z, 0, n.x).normalized()
		return Vector2(w.dot(t), -w.y) / scale

	func add_tri(a: Vector3, b: Vector3, c: Vector3, n: Vector3, col: Color, lay: int = 0, scale: float = 2.0) -> void:
		add_tri_uv(a, b, c, n, col, lay, planar_uv(a, n, scale), planar_uv(b, n, scale), planar_uv(c, n, scale))

	func add_quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, col: Color, lay: int = 0, scale: float = 2.0) -> void:
		add_tri(a, b, c, n, col, lay, scale)
		add_tri(a, c, d, n, col, lay, scale)

	## Cuadrilátero con UV explícitas (a=abajo-izq, b=abajo-der, c=arriba-der, d=arriba-izq).
	func add_quad_uv(a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, col: Color, lay: int,
			u0: float, u1: float, v0: float, v1: float) -> void:
		add_tri_uv(a, b, c, n, col, lay, Vector2(u0, v1), Vector2(u1, v1), Vector2(u1, v0))
		add_tri_uv(a, c, d, n, col, lay, Vector2(u0, v1), Vector2(u1, v0), Vector2(u0, v0))

	func add_box(center: Vector3, size: Vector3, col: Color, basis: Basis = Basis.IDENTITY, lay: int = 0, scale: float = 1.0) -> void:
		var h := size * 0.5
		for f: Array in [[Vector3.RIGHT, Vector3.UP, Vector3.BACK], [Vector3.LEFT, Vector3.UP, Vector3.BACK],
				[Vector3.UP, Vector3.RIGHT, Vector3.BACK], [Vector3.DOWN, Vector3.RIGHT, Vector3.BACK],
				[Vector3.BACK, Vector3.RIGHT, Vector3.UP], [Vector3.FORWARD, Vector3.RIGHT, Vector3.UP]]:
			var n: Vector3 = f[0]
			var u: Vector3 = f[1]
			var v: Vector3 = f[2]
			var cn := center + basis * (n * h)
			var uu := basis * (u * h)
			var vv := basis * (v * h)
			add_quad(cn - uu - vv, cn + uu - vv, cn + uu + vv, cn - uu + vv, basis * n, col, lay, scale)

	## Cilindro low-poly vertical (sides lados), con tapa.
	func add_cylinder(base: Vector3, r: float, h: float, sides: int, col: Color, lay: int = 0, top_col: Color = Color(0, 0, 0, 0)) -> void:
		var tc := col if top_col.a == 0.0 else top_col
		for k in sides:
			var a0 := TAU * k / sides
			var a1 := TAU * (k + 1) / sides
			var p0 := base + Vector3(cos(a0) * r, 0, sin(a0) * r)
			var p1 := base + Vector3(cos(a1) * r, 0, sin(a1) * r)
			var n := Vector3(cos((a0 + a1) * 0.5), 0, sin((a0 + a1) * 0.5))
			add_quad_uv(p0, p1, p1 + Vector3.UP * h, p0 + Vector3.UP * h, n, col, lay,
				float(k) / sides * 2.0, float(k + 1) / sides * 2.0, 0.0, h / 2.0)
			add_tri(base + Vector3.UP * h, p0 + Vector3.UP * h, p1 + Vector3.UP * h, Vector3.UP, tc, lay)

	func is_empty() -> bool:
		return verts.is_empty()

	func arrays() -> Array:
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = verts
		a[Mesh.ARRAY_NORMAL] = norms
		a[Mesh.ARRAY_COLOR] = cols
		a[Mesh.ARRAY_TEX_UV] = uvs
		a[Mesh.ARRAY_TEX_UV2] = uv2s
		return a

	func to_mesh(cutout: Builder = null) -> ArrayMesh:
		var m := ArrayMesh.new()
		if not verts.is_empty():
			m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays())
			m.surface_set_material(m.get_surface_count() - 1, Meshes.shared_material())
		if cutout != null and not cutout.is_empty():
			m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, cutout.arrays())
			m.surface_set_material(m.get_surface_count() - 1, Meshes.cutout_material())
		return m


## Copa low-poly (doble pirámide de 'sides' lados) con textura de hojas.
static func _crown(b: Builder, bot: Vector3, mid_y: float, top: Vector3, r: float, sides: int, col: Color, lay_name := "leaves") -> void:
	var lay := layer(lay_name)
	var y1 := lerpf(bot.y, mid_y, 0.55)
	var y2 := lerpf(mid_y, top.y, 0.5)
	var r1: Array[Vector3] = []
	var r2: Array[Vector3] = []
	for k in sides:
		var a := TAU * k / sides + 0.3
		var a2 := a + PI / sides
		r1.append(Vector3(cos(a) * r, y1, sin(a) * r))
		r2.append(Vector3(cos(a2) * r * 0.85, y2, sin(a2) * r * 0.85))
	var c := (bot + top) * 0.5
	for k in sides:
		var k1 := (k + 1) % sides
		_ctri(b, bot, r1[k], r1[k1], c, col.darkened(0.25), lay)
		_ctri(b, r1[k], r1[k1], r2[k], c, col, lay)
		_ctri(b, r2[k], r1[k1], r2[k1], c, col, lay)
		_ctri(b, top, r2[k], r2[k1], c, col.lightened(0.08), lay)


## Triángulo con normal hacia afuera del centro c.
static func _ctri(b: Builder, p: Vector3, q: Vector3, s: Vector3, c: Vector3, col: Color, lay: int) -> void:
	var n := (q - p).cross(s - p).normalized()
	if n.dot((p + q + s) / 3.0 - c) < 0:
		n = -n
	b.add_tri(p, q, s, n, col, lay, 2.5)


## Mallas de árboles por tipo: round (copa redonda), street (más chico, de vereda), tall (eucalipto), palm.
## Material emisivo compartido (faroles, luces del auto): con glow encendido, sólo esto brilla.
static func emissive_material(col: Color, energy: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = col
	m.emission_enabled = true
	m.emission = col
	m.emission_energy_multiplier = energy
	return m


static func tree_meshes(lamps: bool = true) -> Dictionary:
	var out := {}
	var bark := layer("bark")
	var b := Builder.new()
	b.add_cylinder(Vector3.ZERO, 0.22, 2.6, 5, Color.WHITE, bark)
	_crown(b, Vector3(0, 2.0, 0), 4.2, Vector3(0, 6.8, 0), 2.6, 7, Color(0.9, 1.0, 0.85))
	out["round"] = b.to_mesh()
	b = Builder.new()
	b.add_cylinder(Vector3.ZERO, 0.16, 2.2, 5, Color.WHITE, bark)
	_crown(b, Vector3(0, 1.9, 0), 3.4, Vector3(0, 5.2, 0), 2.0, 6, Color(1.0, 1.0, 0.8))
	out["street"] = b.to_mesh()
	# jacarandá en flor: tronco torcido corto y copa ancha y chata, lila
	b = Builder.new()
	b.add_cylinder(Vector3.ZERO, 0.2, 2.8, 5, Color(0.9, 0.85, 0.8), bark)
	_crown(b, Vector3(0, 2.4, 0), 4.6, Vector3(0, 6.6, 0), 3.4, 7, Color.WHITE, "blossom")
	out["jacaranda"] = b.to_mesh()
	b = Builder.new()
	b.add_cylinder(Vector3.ZERO, 0.3, 7.0, 5, Color(1.1, 1.05, 1.0), bark)
	_crown(b, Vector3(0, 5.0, 0), 10.0, Vector3(0, 15.5, 0), 3.0, 6, Color(0.75, 0.9, 0.8))
	out["tall"] = b.to_mesh()
	b = Builder.new()
	var cut := Builder.new()
	b.add_cylinder(Vector3.ZERO, 0.28, 7.5, 6, Color(0.95, 0.9, 0.8), bark)
	var leaf := layer("palm_leaf")
	for k in 8:
		var a := TAU * k / 8.0
		var dir := Vector3(cos(a), 0, sin(a))
		var side := Vector3(-dir.z, 0, dir.x) * 0.7
		var top := Vector3(0, 7.5, 0)
		var tip := top + dir * 3.6 + Vector3.DOWN * 1.4
		var n := side.cross(tip - top).normalized()
		if n.y < 0:
			n = -n
		cut.add_quad_uv(top - side, top + side, tip + side, tip - side, n, Color.WHITE, leaf, 0.0, 1.0, 0.0, 1.0)
	out["palm"] = b.to_mesh(cut)
	if lamps:
		# Farol: poste y brazo doble con la textura compartida + cabezal emisivo (segunda superficie).
		b = Builder.new()
		var met := layer("metal")
		var gray := Color(0.45, 0.47, 0.5)
		b.add_cylinder(Vector3.ZERO, 0.09, 7.0, 6, gray, met)
		b.add_box(Vector3(0, 6.9, 0), Vector3(2.6, 0.1, 0.1), gray, Basis.IDENTITY, met, 1.0)
		var head := Builder.new()
		for sx: float in [-1.25, 1.25]:
			b.add_box(Vector3(sx, 6.82, 0), Vector3(0.6, 0.14, 0.32), gray, Basis.IDENTITY, met, 1.0)
			head.add_box(Vector3(sx, 6.72, 0), Vector3(0.5, 0.06, 0.26), Color.WHITE)
		var lm := b.to_mesh()
		lm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, head.arrays())
		lm.surface_set_material(lm.get_surface_count() - 1, emissive_material(Color(1.0, 0.85, 0.6), 3.0))
		out["lamp"] = lm
	# Torre de luz de cancha: poste alto gris con un marco de 4 reflectores (simétrico: sirve sin rotar).
	b = Builder.new()
	var met2 := layer("metal")
	var g2 := Color(0.9, 0.92, 0.95)
	b.add_cylinder(Vector3.ZERO, 0.22, 15.0, 6, g2, met2)
	b.add_box(Vector3(0, 15.1, 0), Vector3(2.4, 0.12, 0.12), g2, Basis.IDENTITY, met2, 1.0)
	b.add_box(Vector3(0, 15.1, 0), Vector3(0.12, 0.12, 2.4), g2, Basis.IDENTITY, met2, 1.0)
	var fh := Builder.new()
	for k in 4:
		var a := PI * 0.5 * k
		var c := Vector3(cos(a) * 1.0, 15.45, sin(a) * 1.0)
		var tilt := Basis(Vector3.UP, -a) * Basis(Vector3.FORWARD, -0.6)
		b.add_box(c, Vector3(0.75, 0.6, 0.25), Color(0.75, 0.77, 0.8), tilt, met2, 1.0)
		var face := c + Vector3(cos(a), -0.35, sin(a)) * 0.15
		(fh if lamps else b).add_box(face, Vector3(0.6, 0.48, 0.06), Color.WHITE if lamps else Color(0.95, 0.95, 0.9), tilt)
	var fm := b.to_mesh()
	if lamps:
		fm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, fh.arrays())
		fm.surface_set_material(fm.get_surface_count() - 1, emissive_material(Color(0.95, 0.97, 1.0), 2.5))
	out["flood"] = fm
	return out
