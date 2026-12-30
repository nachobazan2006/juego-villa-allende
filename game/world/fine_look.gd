class_name FineLook
extends RefCounted
## Gráfica predeterminada (calidad "experimental" en config/visual.json): estética de mediados de los 2000, más cuidada.
## Sólo cambia cómo se ve: mapa, colisiones y datos son los mismos. La anterior: `-- --calidad=media`.
## Todo entra por Meshes.fine; con otra calidad este archivo no hace nada.

## Igual que Meshes.SHADER_OPAQUE, más relieve sacado de la propia textura y césped sin repetición visible.
const SHADER_OPAQUE := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled;
uniform sampler2DArray layers : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying flat float layer;
varying vec4 wpos;  // xyz mundo, w = cuánto es pared (0 piso, 1 pared)
varying flat float lit;
varying float under;
//NOCHE_DATOS
void vertex() {
	lit = step(99.5, UV2.x);
	layer = UV2.x - lit * 100.0;
	under = step((MODEL_MATRIX * vec4(NORMAL, 0.0)).y, -0.5);
	wpos = vec4((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz, 1.0 - abs(normalize(mat3(MODEL_MATRIX) * NORMAL).y));
}
void fragment() {
	vec3 t = texture(layers, vec3(UV, layer)).rgb;
	float broad = dot(texture(layers, vec3(wpos.xz * 0.019 + wpos.y * 0.03, 10.0)).rgb, vec3(1.0));
	float shade = clamp(0.7 + broad * 0.5, 0.82, 1.16);
	// Relieve barato: la luminosidad de la textura hace de altura (derivadas de pantalla, sin más lecturas).
	float near = 1.0 - smoothstep(6.0, 26.0, -VERTEX.z);
	if (near > 0.0) {
		float h = dot(t, vec3(0.33)) * 0.022 * near;
		vec3 dx = dFdx(VERTEX);
		vec3 dy = dFdy(VERTEX);
		vec3 r1 = cross(dy, NORMAL);
		vec3 r2 = cross(NORMAL, dx);
		float det = dot(dx, r1);
		vec3 g = sign(det) * (dFdx(h) * r1 + dFdy(h) * r2);
		vec3 bumped = normalize(abs(det) * NORMAL - g);
		NORMAL = normalize(mix(NORMAL, bumped, step(1e-9, abs(det)) * 0.75));
	}
	// Sombra de contacto angosta al pie de las paredes.
	float foot = mix(1.0, mix(0.74, 1.0, smoothstep(0.0, 0.55, wpos.y)), clamp(wpos.w, 0.0, 1.0));
	ALBEDO = t * (COLOR.rgb * COLOR.rgb) * foot * shade;
	ROUGHNESS = 1.0;
//NOCHE_LUZ
}
"""
## Follaje: COLOR.a menor que 1 = cuánto lo mueve el viento.
const SHADER_CUTOUT := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled, cull_disabled;
uniform sampler2DArray layers : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying flat float layer;
varying vec3 lamp;
//NOCHE_DATOS
void vertex() {
	layer = UV2.x;
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	lamp = noche.x > 0.001 ? luz_en(w) * noche.x * 0.8 : vec3(0.0);
	float s = 1.0 - COLOR.a;
	VERTEX.x += s * sin(TIME * 1.3 + w.x * 0.35 + w.z * 0.2) * 0.22;
	VERTEX.y += s * sin(TIME * 1.9 + w.x * 0.6 + w.z * 0.5) * 0.1;
}
void fragment() {
	vec4 t = texture(layers, vec3(UV, layer));
	// Los mipmaps adelgazan las hojas: a lo lejos se afloja el corte.
	if (t.a < mix(0.42, 0.24, smoothstep(12.0, 70.0, -VERTEX.z))) { discard; }
	// Un ramillete visto de canto se ve como rayas: no se dibuja.
	if (layer == 33.0 && abs(dot(normalize(cross(dFdx(VERTEX), dFdy(VERTEX))), normalize(VERTEX))) < 0.3) { discard; }
	if (!FRONT_FACING) { NORMAL = -NORMAL; }  // las hojas usan siempre la normal de la copa
	ALBEDO = t.rgb * (COLOR.rgb * COLOR.rgb);
	ROUGHNESS = 1.0;
	EMISSION = ALBEDO * lamp;
}
"""
const SKY := """
shader_type sky;
uniform sampler2D clouds : filter_linear_mipmap, repeat_enable;
uniform vec3 top : source_color = vec3(0.2, 0.42, 0.78);
uniform vec3 mid : source_color = vec3(0.5, 0.69, 0.9);
uniform vec3 horizon : source_color = vec3(0.86, 0.87, 0.85);
uniform vec3 ground : source_color = vec3(0.42, 0.42, 0.34);
// Los mueve DayNight; los valores de acá son los de las 16:50, la gráfica aprobada.
uniform vec3 cloud_lit : source_color = vec3(1.0, 0.96, 0.9);
uniform vec3 cloud_dark : source_color = vec3(0.7, 0.73, 0.8);
uniform vec3 sun_color : source_color = vec3(1.0, 0.89, 0.72);
uniform vec3 sun_dir = vec3(-0.741, 0.545, -0.391);
uniform vec3 moon_dir = vec3(0.4, 0.8, -0.4);
uniform float dark = 0.0;
float dice(vec3 p) { return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
void sky() {
	float y = EYEDIR.y;
	vec3 c = mix(horizon, mid, smoothstep(0.0, 0.22, y));
	c = mix(c, top, smoothstep(0.15, 0.8, y));
	float light = 1.0 - dark;
	float sun = max(dot(EYEDIR, sun_dir), 0.0) * light;
	float moon = max(dot(EYEDIR, moon_dir), 0.0);
	float veil = 0.0;
	c += vec3(1.0, 0.74, 0.42) * (pow(sun, 6.0) * 0.16 + pow(sun, 90.0) * 0.35);
	if (y > 0.015) {
		vec2 uv = EYEDIR.xz / (y + 0.16) * 0.15;
		float d = texture(clouds, uv).r * 0.68 + texture(clouds, uv * 3.1 + 0.37).r * 0.32;
		float lit = d - (texture(clouds, uv + sun_dir.xz * 0.018).r * 0.68 + texture(clouds, uv * 3.1 + 0.37).r * 0.32);
		float a = smoothstep(0.53, 0.7, d) * smoothstep(0.015, 0.16, y);
		vec3 cc = mix(cloud_dark, cloud_lit, clamp(0.62 + lit * 4.5, 0.0, 1.0));
		c = mix(c, cc + vec3(0.2, 0.12, 0.04) * pow(sun, 5.0), a * 0.88);
		veil = a;
	}
	COLOR = mix(c, ground, smoothstep(0.0, -0.12, y));
	COLOR += vec3(1.0, 0.9, 0.7) * smoothstep(0.9993, 0.9997, sun) * 2.0 * step(-0.02, y);
	if (dark > 0.01 && y > 0.0) {
		// estrellas en una grilla de direcciones, y la luna con su resplandor
		vec3 g = floor(EYEDIR * 95.0);
		vec3 q = fract(EYEDIR * 95.0) - 0.5;
		float s = dice(g);
		float star = step(0.985, s) * smoothstep(0.32, 0.05, length(q - (vec3(dice(g + 1.0), dice(g + 2.0), dice(g + 3.0)) - 0.5) * 0.4));
		COLOR += vec3(0.8, 0.87, 1.0) * star * fract(s * 517.0) * dark * (1.0 - veil) * smoothstep(0.03, 0.25, y) * 0.8;
		float spots = texture(clouds, EYEDIR.xy * 9.0).r;
		COLOR += vec3(0.9, 0.93, 1.0) * (smoothstep(0.99962, 0.9997, moon) * (0.55 + 0.6 * spots) + pow(moon, 700.0) * 0.12 + pow(moon, 24.0) * 0.05) * dark * (1.0 - veil * 0.7);
	}
}
"""

## Cartel de la punta (coordenadas del juego): extremos de la línea de letras, medidos en la maqueta.
const SIGN_LEFT := Vector2(-47.03, -159.93)
const SIGN_RIGHT := Vector2(-60.55, -153.20)
const SIGN_Y := 0.29
const SIGN_H := 1.3


# ---------------- luz y cielo ----------------

static func light(env: Environment, sun: DirectionalLight3D, radius: float) -> void:
	var noise := FastNoiseLite.new()
	noise.seed = 12
	noise.noise_type = FastNoiseLite.TYPE_PERLIN
	noise.frequency = 0.014
	noise.fractal_octaves = 5
	var img := noise.get_seamless_image(256, 256)
	img.generate_mipmaps()
	var sh := Shader.new()
	sh.code = SKY
	var sm := ShaderMaterial.new()
	sm.shader = sh
	sm.set_shader_parameter("clouds", ImageTexture.create_from_image(img))
	env.sky.sky_material = sm
	# La luz ambiente sale del cielo: celeste desde arriba, cálida desde el piso.
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_color = Color(0.86, 0.84, 0.8)
	env.ambient_light_sky_contribution = 0.65
	env.ambient_light_energy = 0.72
	env.tonemap_exposure = 0.74
	env.tonemap_white = 1.9
	env.adjustment_brightness = 1.0
	env.adjustment_contrast = 1.06
	env.adjustment_saturation = 1.0
	env.fog_light_color = Color(0.76, 0.81, 0.85)
	env.fog_depth_begin = radius * 0.16
	env.fog_depth_curve = 1.5
	sun.rotation_degrees = Vector3(-33, -118, 0)
	sun.light_color = Color(1.0, 0.89, 0.72)
	sun.light_energy = 1.4
	sun.shadow_opacity = 0.92
	sun.shadow_blur = 1.0
	sun.directional_shadow_max_distance = 60.0
	sun.directional_shadow_split_1 = 0.22
	sun.directional_shadow_fade_start = 0.75


## Sierras con filo irregular y laderas sombreadas, en el mismo arco que Backdrop.
static func hills(b: Meshes.Builder, dist: float) -> void:
	var noise := FastNoiseLite.new()
	noise.seed = 4
	noise.fractal_octaves = 4
	noise.frequency = 1.0
	for lay: Array in [[dist, 62.0, 116.0, Color(0.5, 0.6, 0.72), 0.0], [dist * 0.86, 26.0, 62.0, Color(0.4, 0.5, 0.45), 9.0]]:
		var r: float = lay[0]
		var n := 150
		var rows := 4
		var pts: Array = []
		for i in n + 1:
			var t := float(i) / n
			var a := lerpf(deg_to_rad(120.0), deg_to_rad(250.0), t)
			var h := lerpf(float(lay[1]), float(lay[2]), 0.5 + 0.75 * noise.get_noise_1d(t * 7.0 + float(lay[4]))) * (0.3 + 0.7 * sin(t * PI))
			var col: Array[Vector3] = []
			for k in rows + 1:
				var f := float(k) / rows
				var spur := noise.get_noise_2d(t * 34.0, f * 1.4 + float(lay[4])) * 46.0 * f * (1.0 - f) * 2.0
				var rr := r - (1.0 - f) * 40.0 + spur
				col.append(Vector3(cos(a) * rr, -14.0 + (h + 14.0) * f, -sin(a) * rr))
			pts.append(col)
		for i in n:
			for k in rows:
				var p: Vector3 = pts[i][k]
				var q: Vector3 = pts[i + 1][k]
				var q2: Vector3 = pts[i + 1][k + 1]
				var p2: Vector3 = pts[i][k + 1]
				var nn := (q - p).cross(p2 - p).normalized()
				var side := nn.dot(Vector3(0.5, 0.45, 0.74))
				var c: Color = lay[3]
				b.add_quad(p, q, q2, p2, -(p + q).normalized(), c.darkened(clampf(0.16 - side * 0.2, 0.0, 0.3)).lerp(Color(0.76, 0.81, 0.85), 0.3 * (1.0 - float(k) / rows)))


# ---------------- texturas ----------------

## Pasa todas las capas a 512 y pone las de layers_fino.png en el lugar de las que se llaman igual (o al final).
static func upgrade_layers(imgs: Array[Image], names: Dictionary) -> void:
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://textures/layers_fino.json"))
	var size := int(meta["size"])
	var strip := (load("res://textures/layers_fino.png") as Texture2D).get_image()
	if strip.is_compressed():
		strip.decompress()
	strip.convert(Image.FORMAT_RGBA8)
	var fresh: Dictionary = meta["layers"]
	var kept := {}
	for n: String in fresh:
		var im := strip.get_region(Rect2i(0, int(fresh[n]) * size, size, size))
		im.generate_mipmaps()
		if names.has(n):
			imgs[int(names[n])] = im
			kept[int(names[n])] = true
		else:
			names[n] = imgs.size()
			kept[imgs.size()] = true
			imgs.append(im)
	for i in imgs.size():
		if not kept.has(i):
			imgs[i].clear_mipmaps()
			imgs[i].resize(size, size, Image.INTERPOLATE_BILINEAR)
			imgs[i].generate_mipmaps()


## Piedra del cordón: franja de cemento más clara en el borde de la vereda, apenas redondeada hacia la calle.
static func curb_top(ground: Meshes.Builder, a: Vector3, b: Vector3, outward: Vector2) -> void:
	var o := Vector3(outward.x, 0, outward.y)
	var up := Vector3.UP * 0.006
	var lay := Meshes.layer("concrete")
	ground.add_quad(a + up, b + up, b - o * 0.17 + up, a - o * 0.17 + up, Vector3.UP, Color(0.94, 0.93, 0.92), lay, 1.0)
	ground.add_quad(a + o * 0.035 - Vector3.UP * 0.035, b + o * 0.035 - Vector3.UP * 0.035, b + up, a + up, (o + Vector3.UP).normalized(),
		Color(1.0, 0.99, 0.97), lay, 1.0)
	ground.add_quad(a + o * 0.035 - Vector3.UP * 0.12, b + o * 0.035 - Vector3.UP * 0.12, b + o * 0.035 - Vector3.UP * 0.035,
		a + o * 0.035 - Vector3.UP * 0.035, o, Color(0.88, 0.87, 0.85), lay, 1.0)


# ---------------- carteles ----------------

static func is_city_letter(w: Vector3) -> bool:
	if w.y < SIGN_Y - 0.02 or w.y > 1.7:
		return false
	var q := Vector2(w.x, w.z)
	return Geometry2D.get_closest_point_to_segment(q, SIGN_LEFT, SIGN_RIGHT).distance_to(q) < 1.0


## Letras macizas del cartel, armadas con trazos rectos (van a la malla de la celda, sin nodos ni materiales extra).
static func city_sign(bld: Meshes.Builder, center: Vector2, m: Vector2) -> void:
	var c := (SIGN_LEFT + SIGN_RIGHT) * 0.5
	if m != Vector2.ONE or absf(c.x - center.x) > 125.0 or absf(c.y - center.y) > 125.0:
		return
	const TEXT := "VILLA ALLENDE"
	const GAP := 0.24
	var wide := {"I": 0.3, " ": 0.55, "L": 0.8, "E": 0.84, "N": 1.02, "D": 1.0, "A": 1.14, "V": 1.14}
	var total := -GAP
	for ch in TEXT:
		total += float(wide[ch]) + GAP
	var d := SIGN_RIGHT - SIGN_LEFT
	var k := d.length() / total
	var u := Vector3(d.x, 0, d.y).normalized() * k
	var out := Vector3(u.z, 0, -u.x).normalized()
	if out.z > 0.0:
		out = -out          # se lee desde el norte
	var o := Vector3(SIGN_LEFT.x - center.x, Terrain.height_at(c.x, c.y) + SIGN_Y, SIGN_LEFT.y - center.y)
	var x := 0.0
	for ch in TEXT:
		var w: float = wide[ch]
		for q: PackedVector2Array in _strokes(ch, w):
			_slab(bld, o + u * x, u, out, q)
		x += w + GAP


## Trazos de una letra: cuadriláteros [abajo-izq, abajo-der, arriba-der, arriba-izq], ancho w y alto SIGN_H.
static func _strokes(ch: String, w: float) -> Array[PackedVector2Array]:
	const S := 0.3
	const H := SIGN_H
	var out: Array[PackedVector2Array] = []
	var bar := func(x0: float, y0: float, x1: float, y1: float) -> void:
		out.append(PackedVector2Array([Vector2(x0, y0), Vector2(x1, y0), Vector2(x1, y1), Vector2(x0, y1)]))
	match ch:
		"I":
			bar.call(0.0, 0.0, S, H)
		"L":
			bar.call(0.0, 0.0, S, H)
			bar.call(S, 0.0, w, 0.27)
		"E":
			bar.call(0.0, 0.0, S, H)
			bar.call(S, 0.0, w, 0.26)
			bar.call(S, H * 0.5 - 0.12, w * 0.92, H * 0.5 + 0.12)
			bar.call(S, H - 0.26, w, H)
		"N":
			bar.call(0.0, 0.0, 0.28, H)
			bar.call(w - 0.28, 0.0, w, H)
			out.append(PackedVector2Array([Vector2(w - 0.34, 0), Vector2(w - 0.02, 0), Vector2(0.34, H), Vector2(0.02, H)]))
		"A", "V":
			var mid := w * 0.5
			var legs: Array[PackedVector2Array] = [
				PackedVector2Array([Vector2(0, 0), Vector2(0.31, 0), Vector2(mid + 0.12, H), Vector2(mid - 0.17, H)]),
				PackedVector2Array([Vector2(w - 0.31, 0), Vector2(w, 0), Vector2(mid + 0.17, H), Vector2(mid - 0.12, H)])]
			for q in legs:
				if ch == "V":
					q = PackedVector2Array([Vector2(q[3].x, 0), Vector2(q[2].x, 0), Vector2(q[1].x, H), Vector2(q[0].x, H)])
				out.append(q)
			if ch == "A":
				bar.call(0.3, 0.26, w - 0.3, 0.48)
		"D":
			bar.call(0.0, 0.0, S, H)
			var r := w - S
			for i in 8:
				var a0 := -PI * 0.5 + PI * i / 8.0
				var a1 := -PI * 0.5 + PI * (i + 1) / 8.0
				var e0 := Vector2(cos(a0), sin(a0))
				var e1 := Vector2(cos(a1), sin(a1))
				var big := Vector2(r, H * 0.5)
				var small := Vector2(r - 0.3, H * 0.5 - 0.26)
				var cc := Vector2(S, H * 0.5)
				out.append(PackedVector2Array([cc + e0 * small, cc + e0 * big, cc + e1 * big, cc + e1 * small]))
	return out


## Cuadrilátero con espesor: frente, fondo y cantos.
static func _slab(bld: Meshes.Builder, o: Vector3, u: Vector3, out: Vector3, q: PackedVector2Array) -> void:
	const DEEP := 0.17
	var lay := Meshes.layer("plaster")
	var col := Color(0.99, 0.98, 0.95)
	var f: Array[Vector3] = []
	var mid := Vector3.ZERO
	for v in q:
		f.append(o + u * v.x + Vector3.UP * v.y)
		mid += f[-1] * 0.25
	var t := out * DEEP
	bld.add_quad(f[0] + t, f[1] + t, f[2] + t, f[3] + t, out, col, lay, 3.0)
	bld.add_quad(f[0] - t, f[1] - t, f[2] - t, f[3] - t, -out, col, lay, 3.0)
	for i in 4:
		var a := f[i]
		var b := f[(i + 1) % 4]
		var n := (b - a).cross(out).normalized()
		if n.dot((a + b) * 0.5 - mid) < 0.0:
			n = -n
		bld.add_quad(a + t, b + t, b - t, a - t, n, col * Color(0.93, 0.93, 0.93), lay, 3.0)


## Cartel de esquina: chapas finas con borde blanco apiladas sobre un caño redondo; el poste ya no tapa el nombre.
static func corner_sign(bld: Meshes.Builder, labels: Array, sg: Dictionary, o: Vector3, m: Vector2) -> void:
	var blades: Array = sg["blades"]
	var metal := Meshes.layer("metal")
	var plain := Meshes.layer("plain")
	bld.add_cylinder(o, 0.034, 2.42, 8, Color(0.74, 0.76, 0.78), metal)
	bld.add_cylinder(o, 0.075, 0.05, 8, Color(0.6, 0.62, 0.64), metal)
	for k in blades.size():
		var bl: Dictionary = blades[k]
		var ang := float(bl["angle"])
		var dir := Vector2(cos(ang), sin(ang)) * m
		var normal := Vector2(-dir.y, dir.x)
		var bs := CellBuilder.basis_to(normal)
		var txt := str(bl["text"]).to_upper()
		var pos := o + Vector3.UP * (2.52 + 0.215 * (blades.size() - 1 - k))
		var wide := clampf(0.2 + txt.length() * 0.074, 0.75, 1.5)
		bld.add_box(pos, Vector3(wide, 0.2, 0.016), Color(0.93, 0.94, 0.95), bs, plain)
		bld.add_box(pos, Vector3(wide - 0.03, 0.17, 0.022), Color(0.2, 0.36, 0.62), bs, plain)
		for s: float in [1.0, -1.0]:
			labels.append({"pos": pos + Vector3(normal.x, 0, normal.y) * 0.016 * s, "basis": CellBuilder.basis_to(normal * s), "text": txt,
				"size": 64, "px": minf(0.0019, (wide - 0.1) / (txt.length() * 42.0)), "color": Color(0.97, 0.97, 0.97)})


# ---------------- vegetación ----------------

static func replace_trees(out: Dictionary) -> void:
	out["palm"] = _palm()
	# [semilla, radio y alto del tronco, alto donde abre, centro y radio de la copa, bultos, planos por bulto, color, capa]
	out["round"] = _tree(21, 0.21, 2.3, Vector3(0, 4.7, 0), Vector3(2.7, 1.9, 2.7), 7, 10, Color(1.0, 1.0, 0.94), "leaf_clump")
	out["street"] = _tree(22, 0.14, 2.0, Vector3(0, 3.7, 0), Vector3(1.9, 1.4, 1.9), 6, 7, Color(1.04, 1.03, 0.9), "leaf_clump")
	out["tall"] = _tree(23, 0.32, 5.5, Vector3(0, 10.4, 0), Vector3(2.9, 4.6, 2.9), 9, 8, Color(0.93, 0.99, 0.95), "leaf_clump")
	out["ramificado"] = _tree(24, 0.27, 1.5, Vector3(0, 5.5, 0), Vector3(3.3, 1.9, 3.3), 9, 11, Color(1.0, 1.06, 0.9), "leaf_clump", Color(0.8, 0.8, 0.82))
	out["tipa"] = _tree(25, 0.36, 2.4, Vector3(0, 6.9, 0), Vector3(4.9, 3.1, 4.9), 12, 12, Color(0.98, 1.05, 0.86), "leaf_clump", Color(0.62, 0.58, 0.55))
	out["pindo"] = _palm(6.6, 0.5, 0.62)
	# costanera: eucaliptos viejos de tronco claro, sauces y los cedros del Maluf
	out["eucalipto"] = _tree(26, 0.56, 6.2, Vector3(0, 13.2, 0), Vector3(6.4, 5.4, 6.4), 17, 11, Color(0.9, 0.97, 0.84), "leaf_clump", Color(0.97, 0.93, 0.86), "concrete", 0.55)
	out["sauce"] = _tree(27, 0.3, 2.2, Vector3(0, 4.4, 0), Vector3(3.6, 3.3, 3.6), 11, 12, Color(1.04, 1.12, 0.78), "leaf_clump", Color(0.8, 0.76, 0.7))
	out["cedro"] = _tree(28, 0.42, 3.4, Vector3(0, 9.4, 0), Vector3(4.6, 6.8, 4.6), 16, 11, Color(0.62, 0.76, 0.66), "leaf_clump", Color(0.7, 0.62, 0.56))
	# crespón: arbolito de vereda de tronco claro y flor rosada
	out["crespon"] = _tree(29, 0.09, 1.5, Vector3(0, 3.0, 0), Vector3(1.4, 1.2, 1.4), 6, 6, Color(1.25, 0.72, 0.85), "blossom_clump", Color(0.95, 0.88, 0.8))
	out["bush"] = _bush()


## Un plano de hojas en 'p' con normales redondeadas desde 'c'.
static func _card(cut: Meshes.Builder, rng: RandomNumberGenerator, p: Vector3, c: Vector3, rad: Vector3, s: float, tint: Color, lay: int) -> void:
	var out := ((p - c) / rad).normalized()
	var face := (out + Vector3(rng.randf_range(-0.8, 0.8), rng.randf_range(-0.3, 0.7), rng.randf_range(-0.8, 0.8))).normalized()
	var bs := Basis.looking_at(face, Vector3.UP if absf(face.y) < 0.95 else Vector3.RIGHT) * Basis(Vector3.BACK, rng.randf() * TAU)
	var q: Array[Vector3] = [p + bs * Vector3(-s, s, 0), p + bs * Vector3(s, s, 0), p + bs * Vector3(s, -s, 0), p + bs * Vector3(-s, -s, 0)]
	var n: Array[Vector3] = []
	for v in q:
		n.append(((v - c) / rad + Vector3.UP * 0.3).normalized())
	var a := Vector2(0.01, 0.01)
	var b := Vector2(0.99, 0.99)
	cut.add_tri_smooth(q[0], q[1], q[2], n[0], n[1], n[2], tint, lay, a, Vector2(b.x, a.y), b)
	cut.add_tri_smooth(q[0], q[2], q[3], n[0], n[2], n[3], tint, lay, a, b, Vector2(a.x, b.y))


## Árbol de copa irregular: ramas que llegan a varios bultos de hojas, oscuros por dentro y abajo.
static func _tree(sd: int, tr: float, th: float, c: Vector3, rad: Vector3, lumps: int, cards: int, col: Color, lay_name: String,
		wood := Color(0.92, 0.92, 0.92), wood_layer := "bark", fork := 0.82) -> ArrayMesh:
	var b := Meshes.Builder.new()
	var cut := Meshes.Builder.new()
	var bark := Meshes.layer(wood_layer)
	var lay := Meshes.layer(lay_name)
	var rng := RandomNumberGenerator.new()
	rng.seed = sd
	b.add_lathe([Vector4(-0.05, tr * 1.9, tr * 1.7, 0), Vector4(0.12, tr * 1.35, tr * 1.3, 0), Vector4(0.5, tr * 1.05, tr * 1.05, 0),
		Vector4(th, tr * 0.86, tr * 0.86, 0), Vector4(th + 0.25, tr * 0.5, tr * 0.5, 0)], 8, wood, bark, 1.0, 1.4)
	for k in lumps:
		# espiral: el último bulto queda arriba en el centro
		var f := float(k) / maxf(lumps - 1, 1)
		var a := k * 2.39996 + rng.randf_range(-0.3, 0.3)
		var flat := sqrt(1.0 - f * f) * 0.62
		var lc := c + Vector3(cos(a) * flat, lerpf(-0.42, 0.5, f) + rng.randf_range(-0.08, 0.08), sin(a) * flat) * rad
		var lr := minf(rad.x, rad.y * 1.4) * rng.randf_range(0.4, 0.5)
		var from := Vector3(0, th * rng.randf_range(fork, 1.0), 0)
		var knee := from.lerp(lc, 0.5) + Vector3(0, -0.12 * rad.y, 0)
		Meshes._limb(b, from, knee, tr * 0.5, tr * 0.33, wood, bark)
		Meshes._limb(b, knee, lc, tr * 0.33, tr * 0.1, wood, bark)
		for i in cards:
			var y := 1.0 - 2.0 * (i + 0.5) / cards
			var aa := i * 2.39996 + rng.randf() * 0.8
			var ff := sqrt(1.0 - y * y)
			var p := lc + Vector3(cos(aa) * ff, y * 0.8, sin(aa) * ff) * lr * rng.randf_range(0.5, 0.95)
			var up := clampf((p.y - (c.y - rad.y)) / (2.0 * rad.y), 0.0, 1.0)
			var tint := col.darkened(clampf(0.34 - up * 0.36 + rng.randf_range(-0.05, 0.05), 0.0, 0.5))
			tint.a = 0.75
			_card(cut, rng, p, c + Vector3.DOWN * rad.y * 0.3, rad, lr * rng.randf_range(0.6, 0.85), tint, lay)
	return b.to_mesh(cut)


static func _bush() -> ArrayMesh:
	var cut := Meshes.Builder.new()
	var lay := Meshes.layer("leaf_clump")
	var rng := RandomNumberGenerator.new()
	rng.seed = 31
	for i in 16:
		var a := i * 2.39996
		var f := sqrt((i + 0.5) / 16.0)
		var p := Vector3(cos(a) * f * 0.55, 0.62 - f * 0.38, sin(a) * f * 0.55)
		var tint := Color(0.98, 1.0, 0.9).darkened(0.22 * f)
		tint.a = 0.95
		_card(cut, rng, p, Vector3(0, 0.1, 0), Vector3(0.8, 0.8, 0.8), rng.randf_range(0.3, 0.42), tint, lay)
	return Meshes.Builder.new().to_mesh(cut)


## Palmera de Canarias: tronco grueso con cicatrices en rombo, copa llena de hojas arqueadas y pollera seca.
## 'k' afina el tronco y 'full' ralea la copa (pindó).
static func _palm(h := 5.9, k_r := 1.0, full := 1.0) -> ArrayMesh:
	var b := Meshes.Builder.new()
	var cut := Meshes.Builder.new()
	var trunk := Meshes.layer("tronco_palmera")
	var leaf := Meshes.layer("hoja_palmera")
	var prof: Array = []
	for v: Vector2 in [Vector2(-0.05, 0.56), Vector2(0.2, 0.44), Vector2(0.9, 0.35), Vector2(h * 0.6, 0.32), Vector2(h - 0.7, 0.35),
			Vector2(h - 0.15, 0.5), Vector2(h + 0.25, 0.4), Vector2(h + 0.6, 0.12)]:
		prof.append(Vector4(v.x, v.y * k_r, v.y * k_r, 0))
	b.add_lathe(prof,
		12, Color(0.94, 0.92, 0.9), trunk, 2.0, 1.25)
	var rng := RandomNumberGenerator.new()
	rng.seed = 41
	# [cantidad, inclinación de salida (grados), caída, largo, color, alto]
	for ring: Array in [[9, 72.0, 62.0, 2.9, Color(1.1, 1.1, 0.95), 0.45], [13, 48.0, 78.0, 3.4, Color(1.04, 1.06, 0.92), 0.3],
			[14, 20.0, 76.0, 3.5, Color(0.96, 0.99, 0.88), 0.12], [11, -8.0, 62.0, 3.1, Color(0.86, 0.88, 0.76), 0.0],
			[11, -42.0, 42.0, 2.2, Color(1.16, 0.88, 0.62), -0.12]]:
		var n := maxi(3, roundi(int(ring[0]) * full))
		for k in n:
			var a := TAU * (k + rng.randf_range(-0.25, 0.25)) / n + float(ring[1])
			_frond(cut, Vector3(0, h + float(ring[5]), 0), a, deg_to_rad(float(ring[1]) + rng.randf_range(-7, 7)), deg_to_rad(float(ring[2])),
				float(ring[3]) * rng.randf_range(0.9, 1.1), (ring[4] as Color).darkened(rng.randf_range(0.0, 0.14)), leaf)
	return b.to_mesh(cut)


## Hoja de 5 tramos que se arquea, doblada en V sobre el nervio.
static func _frond(cut: Meshes.Builder, o: Vector3, a: float, pitch: float, drop: float, ln: float, col: Color, lay: int) -> void:
	const SEG := 5
	var out := Vector3(cos(a), 0, sin(a))
	var side := Vector3(-out.z, 0, out.x)
	var p := o + out * 0.22
	var rows: Array = []
	for i in SEG + 1:
		var t := float(i) / SEG
		var ang := pitch - drop * t * t - drop * 0.25 * t
		var dir := out * cos(ang) + Vector3.UP * sin(ang)
		var nrm := (Vector3.UP * cos(ang) - out * sin(ang)).normalized()
		var w := 0.74 * ln / 3.4
		rows.append([p, p + side * w - nrm * w * 0.42, p - side * w - nrm * w * 0.42, (nrm + out * 0.3 + Vector3.UP * 0.35).normalized()])
		p += dir * ln / SEG
	for i in SEG:
		var r0: Array = rows[i]
		var r1: Array = rows[i + 1]
		var v0 := 1.0 - float(i) / SEG
		var v1 := 1.0 - float(i + 1) / SEG
		var c0 := col.darkened(0.3 * (1.0 - minf(1.0, float(i) / 2.0)))       # más oscura junto al tronco
		c0.a = 1.0 - 0.5 * float(i) / SEG * 0.6
		for s: int in [1, 2]:
			var e := 1.0 if s == 1 else 0.0
			var n0: Vector3 = ((r0[3] as Vector3) + side * (0.35 if s == 1 else -0.35)).normalized()
			var n1: Vector3 = ((r1[3] as Vector3) + side * (0.35 if s == 1 else -0.35)).normalized()
			cut.add_tri_smooth(r0[0], r0[s], r1[s], n0, n0, n1, c0, lay, Vector2(0.5, v0), Vector2(e, v0), Vector2(e, v1))
			cut.add_tri_smooth(r0[0], r1[s], r1[0], n0, n1, n1, c0, lay, Vector2(0.5, v0), Vector2(e, v1), Vector2(0.5, v1))
