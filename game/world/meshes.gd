class_name Meshes
extends RefCounted
## Mallas low-poly con textura (arreglo de texturas 256x256 pintadas, filtrado lineal, estilo retro realista) + color de vértice como tinte.
## Dos materiales compartidos por todo el juego: opaco y recortado (rejas, hojas de palmera).
## Convención Godot: caras frontales en sentido horario; add_tri() corrige el orden según la normal deseada.

const SHADER_OPAQUE := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled;
uniform sampler2DArray layers : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying flat float layer;
varying vec4 wpos;  // xyz mundo, w = cuánto es pared (0 piso, 1 pared)
void vertex() {
	layer = UV2.x;
	wpos = vec4((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz, 1.0 - abs(normalize(mat3(MODEL_MATRIX) * NORMAL).y));
}
void fragment() {
	vec4 t = texture(layers, vec3(UV, layer));
	// La misma textura muy estirada rompe la repetición a lo lejos.
	float broad = dot(texture(layers, vec3(wpos.xz * 0.023 + wpos.y * 0.03, 8.0)).rgb, vec3(1.0));
	// Mugre y sombra de contacto al pie de las paredes.
	float foot = mix(1.0, mix(0.62, 1.0, smoothstep(0.0, 1.3, wpos.y)), clamp(wpos.w, 0.0, 1.0));
	ALBEDO = t.rgb * (COLOR.rgb * COLOR.rgb) * foot * clamp(0.62 + broad * 0.466, 0.78, 1.18);
	ROUGHNESS = 1.0;
}
"""
const SHADER_CUTOUT := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled, cull_disabled;
uniform sampler2DArray layers : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying flat float layer;
void vertex() { layer = UV2.x; }
void fragment() {
	vec4 t = texture(layers, vec3(UV, layer));
	if (t.a < 0.4) { discard; }
	if (!FRONT_FACING) { NORMAL = -NORMAL; }  // las hojas usan siempre la normal de la copa
	ALBEDO = t.rgb * (COLOR.rgb * COLOR.rgb);
	ROUGHNESS = 1.0;
}
"""

static var fine := false        ## calidad experimental (ver FineLook); se fija una vez al arrancar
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
	if fine:
		FineLook.upgrade_layers(imgs, _layers)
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
		_opaque = _make(FineLook.SHADER_OPAQUE if fine else SHADER_OPAQUE)
	return _opaque


static func cutout_material() -> ShaderMaterial:
	if _cutout == null:
		_cutout = _make(FineLook.SHADER_CUTOUT if fine else SHADER_CUTOUT)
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

	## Triángulo con normal por vértice (sombreado suave, sin facetas). El orden se corrige con la normal media.
	func add_tri_smooth(a: Vector3, b: Vector3, c: Vector3, na: Vector3, nb: Vector3, nc: Vector3, col: Color,
			lay: int, ua: Vector2, ub: Vector2, uc: Vector2) -> void:
		if (b - a).cross(c - a).dot(na + nb + nc) > 0.0:
			var t := b
			b = c
			c = t
			var tn := nb
			nb = nc
			nc = tn
			var tu := ub
			ub = uc
			uc = tu
		var l := Vector2(lay, 0)
		verts.append_array([a, b, c])
		norms.append_array([na, nb, nc])
		uvs.append_array([ua, ub, uc])
		for i in 3:
			cols.append(col)
			uv2s.append(l)

	## Superficie de revolución low-poly con sombreado suave. rings: Vector4(y, radio_x, radio_z, desplazamiento_z).
	## u da la vuelta (0..u_rep, el frente -Z queda en u = 0.5 * u_rep); v baja a lo largo (v_len metros = 1).
	## a0..a1 limita el arco (para pelo, cuellos abiertos). xf transforma el resultado (ej. pies acostados).
	func add_lathe(rings: Array, sides: int, col: Color, lay: int, u_rep: float = 1.0, v_len: float = 1.0,
			a0: float = 0.0, a1: float = TAU, xf: Transform3D = Transform3D.IDENTITY) -> void:
		var full := is_equal_approx(a1 - a0, TAU)
		var nr := rings.size()
		var y_top: float = (rings[nr - 1] as Vector4).x
		var P: Array = []
		var N: Array = []
		var U: Array = []
		for i in nr:
			var r: Vector4 = rings[i]
			var rp: Vector4 = rings[maxi(i - 1, 0)]
			var rn: Vector4 = rings[mini(i + 1, nr - 1)]
			var dy := maxf(absf(rn.x - rp.x), 0.0001)
			var slope := -(((rn.y + rn.z) - (rp.y + rp.z)) * 0.5) / dy
			var pr: Array[Vector3] = []
			var nrm: Array[Vector3] = []
			var ur: Array[Vector2] = []
			for k in sides + 1:
				var f := float(k) / sides
				var a := lerpf(a0, a1, f)
				# frente (-Z) en f = 0.5 cuando el arco es completo
				var ang := a - PI * 0.5 - PI if full else a
				var p := Vector3(cos(ang) * r.y, r.x, sin(ang) * r.z + r.w)
				var n := Vector3(cos(ang) / maxf(r.y, 0.001), 0.0, sin(ang) / maxf(r.z, 0.001)).normalized()
				n = Vector3(n.x, slope * 0.8, n.z).normalized()
				if r.y < 0.004:
					n = Vector3.UP if i == nr - 1 else Vector3.DOWN
				pr.append(xf * p)
				nrm.append((xf.basis * n).normalized())
				ur.append(Vector2(f * u_rep, (y_top - r.x) / v_len))
			P.append(pr)
			N.append(nrm)
			U.append(ur)
		for i in nr - 1:
			for k in sides:
				var p00: Vector3 = P[i][k]
				var p01: Vector3 = P[i][k + 1]
				var p10: Vector3 = P[i + 1][k]
				var p11: Vector3 = P[i + 1][k + 1]
				add_tri_smooth(p00, p01, p11, N[i][k], N[i][k + 1], N[i + 1][k + 1], col, lay, U[i][k], U[i][k + 1], U[i + 1][k + 1])
				add_tri_smooth(p00, p11, p10, N[i][k], N[i + 1][k + 1], N[i + 1][k], col, lay, U[i][k], U[i + 1][k + 1], U[i + 1][k])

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


## Copa estilo PS2: relleno oscuro chico + planos de hojas recortadas repartidos en tres bultos.
## Las normales salen del centro de la copa: se sombrea como una masa redonda.
static func _crown(b: Builder, cut: Builder, bot: Vector3, mid_y: float, top: Vector3, r: float, col: Color,
		lay_name := "leaf_clump", cards := 30) -> void:
	var h := top.y - bot.y
	var fill := "blossom" if lay_name == "blossom_clump" else "leaves"
	_lump(b, Vector3(0, bot.y + h * 0.18, 0), (mid_y - bot.y) * 0.8, h * 0.62, r * 0.55, 7, col.darkened(0.45), fill)
	var c := Vector3(0, bot.y + h * 0.5, 0)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(Vector3(r, h, cards))
	var lay := layer(lay_name)
	for i in cards:
		# espiral de Fibonacci: reparto parejo en el elipsoide, con algo de desorden
		var y := 1.0 - 2.0 * (i + 0.5) / cards
		var a := i * 2.39996 + rng.randf_range(-0.3, 0.3)
		var flat := sqrt(1.0 - y * y)
		var dir := Vector3(cos(a) * flat, y, sin(a) * flat)
		var bulge := rng.randf_range(0.62, 0.92)
		var p := c + Vector3(dir.x * r, dir.y * h * 0.5, dir.z * r) * bulge
		var face := (dir + Vector3(rng.randf_range(-0.6, 0.6), rng.randf_range(-0.2, 0.6), rng.randf_range(-0.6, 0.6))).normalized()
		var bs := Basis.looking_at(face, Vector3.UP if absf(face.y) < 0.95 else Vector3.RIGHT)
		var s := r * rng.randf_range(0.42, 0.6)
		var pts: Array[Vector3] = [p + bs * Vector3(-s, s, 0), p + bs * Vector3(s, s, 0), p + bs * Vector3(s, -s, 0), p + bs * Vector3(-s, -s, 0)]
		var ns: Array[Vector3] = []
		for q in pts:
			ns.append(((q - c) / Vector3(r, h * 0.5, r) + Vector3.UP * 0.25).normalized())
		var tint := col.darkened(clampf(0.28 - y * 0.28 + rng.randf_range(-0.05, 0.05), 0.0, 0.5))
		var uv: Array[Vector2] = [Vector2(0.01, 0.01), Vector2(0.99, 0.01), Vector2(0.99, 0.99), Vector2(0.01, 0.99)]
		cut.add_tri_smooth(pts[0], pts[1], pts[2], ns[0], ns[1], ns[2], tint, lay, uv[0], uv[1], uv[2])
		cut.add_tri_smooth(pts[0], pts[2], pts[3], ns[0], ns[2], ns[3], tint, lay, uv[0], uv[2], uv[3])


## Tronco que se afina, con ramas que entran en la copa.
static func _trunk(b: Builder, r: float, h: float, spread: float, col := Color.WHITE) -> void:
	var bark := layer("bark")
	b.add_lathe([Vector4(0, r * 1.45, r * 1.45, 0), Vector4(0.25, r * 1.05, r * 1.05, 0), Vector4(h, r * 0.7, r * 0.7, 0)], 7, col, bark, 1.0, 1.6)
	for k in 3:
		var a := TAU * k / 3.0 + 0.5
		var tilt := Basis(Vector3(cos(a), 0, sin(a)), 0.65)
		b.add_lathe([Vector4(0, r * 0.6, r * 0.6, 0), Vector4(spread, r * 0.2, r * 0.2, 0)], 5, col, bark, 1.0, 1.6,
			0.0, TAU, Transform3D(tilt, Vector3(0, h * 0.86, 0)))


## Árbol de tronco oscuro que se abre desde abajo en ramas gruesas, con copa alta y liviana (sin relleno).
static func _branchy() -> ArrayMesh:
	var b := Builder.new()
	var cut := Builder.new()
	var bark := layer("bark")
	var leaf := layer("leaf_clump")
	var dark := Color(0.7, 0.72, 0.74)
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	b.add_lathe([Vector4(0, 0.36, 0.36, 0), Vector4(0.3, 0.26, 0.26, 0), Vector4(1.7, 0.22, 0.22, 0)], 7, dark, bark, 1.0, 1.6)
	var tips: Array[Vector3] = []
	for k in 4:
		var a := TAU * k / 4.0 + rng.randf_range(-0.3, 0.3)
		var out := Vector3(cos(a), 0, sin(a))
		var p0 := Vector3(0, 1.35 + 0.12 * k, 0)
		var p1 := p0 + out * rng.randf_range(0.9, 1.3) + Vector3.UP * rng.randf_range(1.5, 1.9)
		_limb(b, p0, p1, 0.17, 0.12, dark, bark)
		for j in 2:
			var side := out.rotated(Vector3.UP, -0.6 + 1.2 * j)
			var p2 := p1 + side * rng.randf_range(1.0, 1.6) + Vector3.UP * rng.randf_range(1.3, 2.3)
			_limb(b, p1, p2, 0.11, 0.04, dark, bark)
			tips.append(p2)
	tips.append(Vector3(0, 6.4, 0))
	var c := Vector3(0, 5.6, 0)
	for t in tips:
		for i in 5:
			var p := t + Vector3(rng.randf_range(-1.0, 1.0), rng.randf_range(-0.5, 0.9), rng.randf_range(-1.0, 1.0))
			var bs := Basis.looking_at(Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.3, 0.8), rng.randf_range(-1, 1)).normalized(), Vector3.UP)
			var s := rng.randf_range(0.75, 1.1)
			var q: Array[Vector3] = [p + bs * Vector3(-s, s, 0), p + bs * Vector3(s, s, 0), p + bs * Vector3(s, -s, 0), p + bs * Vector3(-s, -s, 0)]
			var n: Array[Vector3] = []
			for v in q:
				n.append(((v - c) / 3.0 + Vector3.UP * 0.4).normalized())
			var tint := Color(0.98, 1.0, 0.86).darkened(rng.randf_range(0.0, 0.2))
			cut.add_tri_smooth(q[0], q[1], q[2], n[0], n[1], n[2], tint, leaf, Vector2(0.01, 0.01), Vector2(0.99, 0.01), Vector2(0.99, 0.99))
			cut.add_tri_smooth(q[0], q[2], q[3], n[0], n[2], n[3], tint, leaf, Vector2(0.01, 0.01), Vector2(0.99, 0.99), Vector2(0.01, 0.99))
	return b.to_mesh(cut)


static func _limb(b: Builder, p0: Vector3, p1: Vector3, r0: float, r1: float, col: Color, lay: int) -> void:
	var d := p1 - p0
	b.add_lathe([Vector4(0, r0, r0, 0), Vector4(d.length(), r1, r1, 0)], 5, col, lay, 1.0, 1.6, 0.0, TAU,
		Transform3D(Basis(Quaternion(Vector3.UP, d.normalized())), p0))


## Bulto elipsoidal: base, panza ancha a 'wide_y', techo redondeado. Altura h desde 'base'.
static func _lump(b: Builder, base: Vector3, wide_y: float, h: float, r: float, sides: int, col: Color, lay_name: String) -> void:
	var w := clampf(wide_y / h, 0.3, 0.7)
	var rings := [Vector4(0.0, r * 0.05, r * 0.05, 0.0), Vector4(h * w * 0.35, r * 0.72, r * 0.72, 0.0),
		Vector4(h * w, r, r, 0.0), Vector4(h * (w + (1.0 - w) * 0.5), r * 0.86, r * 0.86, 0.0),
		Vector4(h * 0.93, r * 0.45, r * 0.45, 0.0), Vector4(h, r * 0.04, r * 0.04, 0.0)]
	b.add_lathe(rings, sides, col, layer(lay_name), maxf(1.0, r * 1.2), maxf(1.0, h * 0.5), 0.0, TAU,
		Transform3D(Basis(Vector3.UP, base.x * 1.7 + base.z), base))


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
	# tipo: [radio tronco, alto tronco, ramas, base copa, panza, techo copa, radio copa, color, capa, planos]
	var kinds := {
		"round": [0.22, 2.7, 1.8, 2.0, 4.2, 6.8, 2.7, Color(0.94, 0.97, 0.88), "leaf_clump", 34],
		"street": [0.15, 2.3, 1.3, 1.9, 3.4, 5.2, 2.0, Color(1.02, 0.98, 0.84), "leaf_clump", 26],
		"jacaranda": [0.2, 2.9, 2.2, 2.4, 4.6, 6.4, 3.4, Color(1.0, 1.0, 1.0), "blossom_clump", 36],
		"tall": [0.32, 7.5, 3.0, 5.0, 10.0, 15.5, 3.0, Color(0.86, 0.94, 0.9), "leaf_clump", 40],
	}
	for ty: String in kinds:
		var k: Array = kinds[ty]
		var tb := Builder.new()
		var tc := Builder.new()
		_trunk(tb, k[0], k[1], k[2])
		_crown(tb, tc, Vector3(0, k[3], 0), k[4], Vector3(0, k[5], 0), k[6], k[7], k[8], k[9])
		out[ty] = tb.to_mesh(tc)
	out["ramificado"] = _branchy()
	# arbusto, mata de pasto y tacho de basura: relleno (ver CellBuilder._scatter)
	var sb := Builder.new()
	var sc := Builder.new()
	_crown(sb, sc, Vector3(0, -0.25, 0), 0.4, Vector3(0, 1.0, 0), 0.75, Color(0.9, 0.95, 0.85), "leaf_clump", 12)
	out["bush"] = sb.to_mesh(sc)
	var tuft := Builder.new()
	for q in 2:
		var side := Vector3(cos(q * 1.57 + 0.4), 0, sin(q * 1.57 + 0.4)) * 0.28
		var up := Vector3.UP * 0.34
		var lay := layer("grass_tuft")
		tuft.add_tri_smooth(up - side, up + side, side, Vector3.UP, Vector3.UP, Vector3.UP, Color.WHITE, lay, Vector2(0, 0.02), Vector2(1, 0.02), Vector2(1, 1))
		tuft.add_tri_smooth(up - side, side, -side, Vector3.UP, Vector3.UP, Vector3.UP, Color.WHITE, lay, Vector2(0, 0.02), Vector2(1, 1), Vector2(0, 1))
	out["tuft"] = Builder.new().to_mesh(tuft)
	var bin := Builder.new()
	var green := Color(0.35, 0.48, 0.38)
	bin.add_lathe([Vector4(0.08, 0.2, 0.2, 0), Vector4(0.8, 0.27, 0.27, 0), Vector4(0.84, 0.29, 0.29, 0), Vector4(0.9, 0.28, 0.28, 0), Vector4(0.98, 0.1, 0.1, 0)],
		8, green, layer("metal"), 1.0, 1.0)
	out["bin"] = bin.to_mesh()
	var b: Builder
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
	if fine:
		FineLook.replace_trees(out)
	return out
