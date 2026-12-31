class_name RoadDetail
extends RefCounted
## Estado de las calles (decisión 101): grietas, juntas, parches, pintura vial gastada, cordón pintado y la lomada.
## Los datos llegan en "calzada" de cada celda (tools/osm/calzada.py) y la lámina sale de tools/textures/make_calzada.py.
## Todo lo plano de una celda es una sola malla con un material compartido: no choca ni levanta la calle.

const SHADER := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled, blend_mix, depth_draw_never, cull_back;
uniform sampler2D hoja : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying vec3 wp;
varying float cerca;
//NOCHE_DATOS
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec4 c = VIEW_MATRIX * vec4(wp, 1.0);
	float d = length(c.xyz);
	cerca = 1.0 - smoothstep(UV2.x * 0.7, UV2.x, d);      // lo fino se funde antes que la pintura
	c.xyz *= 1.0 - max(0.0012, 0.012 / max(d, 0.5));       // apenas hacia la cámara: no pelea con el asfalto
	POSITION = PROJECTION_MATRIX * c;
}
void fragment() {
	vec4 t = texture(hoja, UV);
	ALBEDO = t.rgb * COLOR.rgb;
	ALPHA = t.a * cerca;
	ROUGHNESS = 1.0;
	EMISSION = noche.x > 0.001 ? ALBEDO * luz_en(wp) * noche.x : vec3(0.0);
}
"""
## Hasta dónde se dibuja cada cosa, en metros. Las de pintura llegan más lejos.
const REACH := {"linea_blanca": 230.0, "linea_amarilla": 230.0, "baston": 230.0, "baston_b": 230.0, "parche_oscuro": 190.0, "parche_claro": 190.0, "junta": 120.0, "junta_placa": 110.0}
const LIFT := 0.011
const TOP := 0.155                ## ancho pintado arriba del cordón

static var _mat: ShaderMaterial
static var _rects: Dictionary = {}      # nombre -> Rect2 en la lámina, de 0 a 1


## La lámina y sus recortes. Se llama desde el hilo principal antes de armar celdas (CellBuilder lee _rects en otros hilos).
static func material() -> ShaderMaterial:
	if _mat == null:
		var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://textures/calzada.json"))
		var size := float(meta["size"])
		var rects := {}
		for n: String in meta["rects"]:
			var r: Array = meta["rects"][n]
			rects[n] = Rect2(Vector2(r[0], r[1]) / size, Vector2(r[2], r[3]) / size)
		_rects = rects
		var img := (load("res://textures/calzada.png") as Texture2D).get_image()
		if img.is_compressed():
			img.decompress()
		img.generate_mipmaps()
		_mat = Meshes.make(SHADER)
		_mat.set_shader_parameter("hoja", ImageTexture.create_from_image(img))
		_mat.render_priority = -1            # antes que destellos y vidrios
		Meshes.twins.append(_mat)
	return _mat


static func build(ground: Meshes.Builder, boxes: Array, d: Dictionary, center: Vector2, m: Vector2, curb: float) -> Meshes.Builder:
	var out := Meshes.Builder.new()
	for group: Array in d.get("detalle", []):
		var r: Rect2 = _rects.get(group[0], Rect2())
		var far := int(REACH.get(group[0], 75.0))
		var t: Array = group[1]
		for k in range(0, t.size() - 11, 12):
			var p: Array[Vector3] = []
			var uv: Array[Vector2] = []
			for i in range(k, k + 12, 4):
				p.append(CellBuilder._v3(Vector2(float(t[i]), float(t[i + 1])) * m, center, LIFT))
				uv.append(r.position + Vector2(clampf(float(t[i + 2]), 0.002, 0.998), clampf(float(t[i + 3]), 0.004, 0.996)) * r.size)
			out.add_tri_uv(p[0], p[1], p[2], Vector3.UP, Color.WHITE, far, uv[0], uv[1], uv[2])
	for v: Array in d.get("cordon", []):
		_kerb(out, v, center, m, curb)
	for v: Dictionary in d.get("lomada", []):
		_hump(ground, out, boxes, v, center, m)
	return out


## Pintura del cordón: cara, canto y borde de arriba, sobre la piedra que ya dibuja FineLook.curb_top.
static func _kerb(out: Meshes.Builder, v: Array, center: Vector2, m: Vector2, curb: float) -> void:
	var a := CellBuilder._v3(Vector2(float(v[0]), float(v[1])) * m, center, curb)
	var b := CellBuilder._v3(Vector2(float(v[2]), float(v[3])) * m, center, curb)
	var o := Vector3(float(v[4]) * m.x, 0.0, float(v[5]) * m.y)
	var r: Rect2 = _rects["linea_blanca" if int(v[6]) == 1 else "linea_amarilla"]
	var up := Vector3.UP
	var lines := [a - o * TOP + up * 0.007, a + up * 0.007, a + o * 0.037 - up * 0.035, a + o * 0.037 - up * 0.112]
	var normals := [up, (o + up).normalized(), o]
	var ln := a.distance_to(b)
	var side := (b - a) / maxf(ln, 0.001)
	var start := fposmod(a.x + center.x + a.z + center.y, 6.0)      # el gastado no arranca igual en cada tramo
	var s := 0.0
	while s < ln - 0.001:
		var u0 := fposmod(start + s, 6.0) / 6.0
		var step := minf(ln - s, (1.0 - u0) * 6.0)
		if step < 0.002:
			s += 0.002
			continue
		var u1 := u0 + step / 6.0
		for k in 3:
			var p: Vector3 = lines[k]
			var q: Vector3 = lines[k + 1]
			var v0 := r.position.y + r.size.y * (0.12 + 0.25 * k)
			out.add_quad_uv(q + side * s, q + side * (s + step), p + side * (s + step), p + side * s, normals[k], Color.WHITE, 230,
				r.position.x + u0 * r.size.x, r.position.x + u1 * r.size.x, v0, v0 + r.size.y * 0.25)
		s += step


## Lomada con meseta: rampas amarillas gastadas y bastones blancos arriba. El choque sigue la misma forma que la malla.
static var humps := {}               ## id -> [punta, punta] de cada lomada, en el mundo
static var _lock := Mutex.new()


## Alguna lomada a menos de `reach` m adelante.
static func hump_near(p: Vector2, dir: Vector2, reach: float) -> bool:
	_lock.lock()
	var found := false
	for h: Array in humps.values():
		var q := Geometry2D.get_closest_point_to_segment(p, h[0], h[1])
		var to := q - p
		found = found or (to.length() < 2.0 or (to.length() < reach and to.normalized().dot(dir) > 0.85))
	_lock.unlock()
	return found


static func _hump(ground: Meshes.Builder, out: Meshes.Builder, boxes: Array, v: Dictionary, center: Vector2, m: Vector2) -> void:
	var a2 := Vector2(float(v["de"][0]), float(v["de"][1])) * m
	var b2 := Vector2(float(v["a"][0]), float(v["a"][1])) * m
	_lock.lock()
	humps[str(v["id"])] = [a2 + center, b2 + center]
	_lock.unlock()
	var h := float(v["alto"])
	var ramp := float(v["rampa"])
	var flat := float(v["meseta"]) * 0.5
	var a := CellBuilder._v3(a2, center, 0.0)
	var b := CellBuilder._v3(b2, center, 0.0)
	var ln := a.distance_to(b)
	var x := (b - a) / ln
	var f := Vector3(-x.z, 0.0, x.x)
	var up := Vector3.UP
	var grey := Color(0.84, 0.83, 0.8)
	var lay := Meshes.layer("concrete")
	var end := b + x * 0.9                 # las puntas se meten bajo la vereda, que es más alta
	var ini := a - x * 0.9
	ground.add_quad(ini - f * flat + up * h, end - f * flat + up * h, end + f * flat + up * h, ini + f * flat + up * h, up, grey, lay, 4.0)
	for s: float in [-1.0, 1.0]:
		var o := f * s
		var n := (up * ramp + o * h).normalized()
		ground.add_quad(ini + o * (flat + ramp), end + o * (flat + ramp), end + o * flat + up * h, ini + o * flat + up * h, n, grey, lay, 4.0)
		var r: Rect2 = _rects["linea_amarilla"]
		var k := 0.0
		while k < ln - 0.01:
			var e := minf(k + 6.0, ln)
			out.add_quad_uv(a + x * k + o * (flat + ramp * 0.96) + n * 0.008 + up * h * 0.04, a + x * e + o * (flat + ramp * 0.96) + n * 0.008 + up * h * 0.04,
				a + x * e + o * (flat - 0.04) + up * (h + 0.008), a + x * k + o * (flat - 0.04) + up * (h + 0.008), n, Color.WHITE, 230,
				r.position.x, r.position.x + r.size.x * (e - k) / 6.0, r.position.y, r.end.y)
			k = e
	var bars := roundi(ln / 1.05)
	for i in bars:
		var c := a + x * (ln * (i + 0.5) / bars) + up * (h + 0.008)
		var r: Rect2 = _rects["baston" if i % 3 else "baston_b"]
		var w := x * 0.26
		var l := f * (flat - 0.2)
		out.add_quad_uv(c - w - l, c + w - l, c + w + l, c - w + l, up, Color.WHITE, 230, r.position.x, r.end.x, r.position.y, r.end.y)
	var yaw := atan2(-x.z, x.x)
	var mid := (a + b) * 0.5
	var wide := ln + 1.8
	const THICK := 0.3
	boxes.append([mid + up * (h - THICK * 0.5), Vector3(wide, THICK, flat * 2.0), yaw])
	var tilt := atan2(h, ramp)
	for s: float in [-1.0, 1.0]:
		var n := (up * ramp + f * s * h).normalized()
		var c := mid + f * s * (flat + ramp * 0.5) + up * h * 0.5 - n * THICK * 0.5
		# Basis(UP, yaw) lleva +Z a f: del lado +f la rampa baja hacia +Z
		boxes.append([c, Vector3(wide, THICK, Vector2(ramp, h).length()), yaw, tilt * s])
