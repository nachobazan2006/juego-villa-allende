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
//VIDRIO
void vertex() {
	lit = step(99.5, UV2.x);
	layer = UV2.x - lit * 100.0;
	under = step((MODEL_MATRIX * vec4(NORMAL, 0.0)).y, -0.5);
	//LOD
	wpos = vec4((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz, 1.0 - abs(normalize(mat3(MODEL_MATRIX) * NORMAL).y));
}
void fragment() {
	vec3 t = texture(layers, vec3(UV, layer)).rgb;
	vec3 face = NORMAL;
	// Manchas anchas del mundo: brillo, pasto seco o asfalto gastado, y tierra. Rompen la repetición y lo parejo.
	vec3 spot = texture(layers, vec3(wpos.xz * 0.0117 + wpos.y * 0.021, SPOTS)).rgb;
	float shade = 0.86 + 0.26 * spot.r;
	if (layer == GRASS || layer == WORN) {
		float lum = dot(t, vec3(0.4, 0.5, 0.1));
		float fine_spot = texture(layers, vec3(wpos.zx * 0.083, SPOTS)).b;
		t = mix(t, lum * vec3(1.95, 1.56, 0.82), 0.16 + smoothstep(0.36, 0.9, spot.g * 0.72 + fine_spot * 0.28) * 0.6);
		t = mix(t, vec3(0.5, 0.43, 0.32) * (0.6 + lum * 2.0), smoothstep(0.8, 0.95, spot.b * 0.6 + fine_spot * 0.4) * 0.75);
	} else if (layer == TAR) {
		float worn = texture(layers, vec3(wpos.zx * 0.061, SPOTS)).g;
		shade *= 0.84 + 0.3 * worn;
		shade = mix(0.97, shade, 0.4);                           // a media distancia parecían sombras de nubes
		t *= mix(vec3(1.0), vec3(1.05, 1.0, 0.92), spot.g);      // polvo de tierra
	}
	// Relieve barato: la luminosidad de la textura hace de altura (derivadas de pantalla, sin más lecturas).
	float near = 1.0 - smoothstep(6.0, 26.0, -VERTEX.z);
	if (near > 0.0) {
		float h = dot(t, vec3(0.33)) * 0.03 * near;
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
	float flat_k = 1.0 - smoothstep(0.02, 0.2, wpos.w);
	ALBEDO *= 1.0 - mojado * mix(0.14, layer == GRASS || layer == WORN ? 0.14 : 0.27, flat_k);
	ROUGHNESS = 1.0;
	// Vidrios: reflejan cielo y la vereda de enfrente, y las vidrieras tienen un local adentro. Asfalto: brillo rasante.
	vec3 shine = vec3(0.0);
	float room = 1.0;
	bool shop = layer == GLASS_S || layer == GLASS_G;
	bool tar = layer == TAR_A || layer == TAR_B || layer == TAR_C;
	if (shop || layer == GLASS_W || tar) {
		vec3 look = normalize((INV_VIEW_MATRIX * vec4(VERTEX, 0.0)).xyz);
		vec3 n = normalize((INV_VIEW_MATRIX * vec4(tar ? NORMAL : face, 0.0)).xyz);
		vec3 r = reflect(look, n);
		float graze = 1.0 - clamp(abs(dot(look, n)), 0.0, 1.0);
		if (tar) {
			shine = mix(horizonte, sol_col * 0.5, pow(max(dot(r, sol_dir), 0.0), 10.0)) * pow(graze, 5.0) * 0.16 * (0.5 + spot.g);
			if (mojado > 0.0) {
				float pool = smoothstep(0.62, 0.74, texture(layers, vec3(wpos.xz * 0.045, SPOTS)).g) * mojado;
				vec3 above = mix(horizonte, cielo, smoothstep(0.05, 0.7, r.y));
				shine += above * mojado * mix(0.04, 0.6, pow(graze, 3.0)) * mix(0.45, 1.9, pool);
				ALBEDO *= 1.0 - 0.25 * pool;
			}
		} else {
			float pane = layer == GLASS_G ? 1.0 : smoothstep(1.12, 1.35, t.b / max(t.r, 0.02));
			if (shop && -VERTEX.z < 45.0) {
				vec3 inside = local_adentro(wpos.xyz, look, n);
				room = mix(1.0, 0.35 + 2.2 * dot(inside, vec3(0.33)), pane);
				ALBEDO = mix(ALBEDO, inside * 0.55 * (0.45 + COLOR.rgb), pane * 0.8 * smoothstep(45.0, 25.0, -VERTEX.z));
			}
			vec3 hit = wpos.xyz + r * 16.0 / max(length(r.xz), 0.15);
			float roof = 2.0 + 7.0 * texture(layers, vec3((hit.xz + hit.zx * 0.3) * 0.009, SPOTS)).g;
			vec3 sky = mix(horizonte, cielo, smoothstep(0.05, 0.6, r.y));
			vec3 seen = mix(horizonte * vec3(0.20, 0.23, 0.19), sky, smoothstep(-0.5, 0.5, hit.y - roof));
			shine = seen * pane * mix(0.24, 0.85, pow(graze, 3.0));
			shine += sol_col * pane * smoothstep(0.996, 0.9995, dot(r, sol_dir)) * 1.5;
		}
	}
//NOCHE_LUZ
	EMISSION = EMISSION * (shop ? room : 1.0) + shine;
}
"""
## Cielo que se refleja (DayNight) y un local de mentira detrás de cada vidriera: tres paredes, piso, techo y estanterías.
const GLASS_CODE := """
uniform float mojado = 0.0;
uniform vec3 cielo = vec3(0.12, 0.3, 0.7);
uniform vec3 horizonte = vec3(0.6, 0.7, 0.75);
uniform vec3 sol_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 sol_col = vec3(0.0);
float al_azar(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
vec3 local_adentro(vec3 p, vec3 look, vec3 n) {
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), n));
	vec3 size = vec3(4.6, 3.1, 3.4);
	float along = dot(p, side);
	float id = floor(along / size.x);
	vec3 o = vec3(along - id * size.x, clamp(p.y, 0.02, 60.0), 0.0);
	float level = floor(o.y / size.y);
	o.y -= level * size.y;
	vec3 d = vec3(dot(look, side), look.y, max(-dot(look, n), 0.02));
	d += vec3(equal(d, vec3(0.0))) * 0.0001;
	vec3 k = (step(vec3(0.0), d) * size - o) / d;
	float m = min(min(k.x, k.y), k.z);
	vec3 h = o + d * m;
	float tone = al_azar(vec2(id, level + floor(dot(p, n) / 3.0)));
	vec3 wall = mix(vec3(0.62, 0.55, 0.45), vec3(0.5, 0.56, 0.58), tone);
	vec3 c = wall * 0.75;
	if (m == k.y) {
		c = d.y > 0.0 ? vec3(0.75) + 1.2 * step(abs(h.x - 2.3), 0.9) * step(abs(h.z - 1.7), 0.15) : vec3(0.34, 0.27, 0.21);
	} else {
		float run = m == k.z ? h.x : h.z;
		vec2 cell = vec2(floor(run / 0.17), floor(h.y / 0.45));
		float good = step(0.2, al_azar(cell + id * 7.0)) * step(h.y, 2.2) * step(0.1, fract(h.y / 0.45)) * step(fract(h.y / 0.45), 0.45 + 0.45 * al_azar(cell + 3.3)) * step(0.12, fract(run / 0.17));
		vec3 item = 0.2 + 0.5 * vec3(al_azar(cell + 1.7), al_azar(cell + 5.1), al_azar(cell + 9.4));
		item = mix(vec3(dot(item, vec3(0.33))) * vec3(1.1, 1.0, 0.86), item, 0.3 + 0.35 * step(0.85, al_azar(cell + 6.6)));
		c = mix(h.y < 2.2 ? wall * 0.4 : c, item, good);
	}
	return c * mix(1.0, 0.45, h.z / size.z);
}
"""
## Follaje: COLOR.a menor que 1 = cuánto lo mueve el viento.
const SHADER_CUTOUT := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled, cull_disabled;
uniform sampler2DArray layers : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying flat float layer;
varying flat float fade;  // 0 = se ve entero; si no, cuánto falta de la versión completa (+) o cuánto hay de la simple (-)
varying vec3 lamp;
//NOCHE_DATOS
void vertex() {
	layer = UV2.x;
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	lamp = noche.x > 0.001 ? luz_en(w) * noche.x * 0.8 : vec3(0.0);
	//FUNDIDO
	float s = 1.0 - COLOR.a;
	VERTEX.x += s * sin(TIME * 1.3 + w.x * 0.35 + w.z * 0.2) * 0.22;
	VERTEX.y += s * sin(TIME * 1.9 + w.x * 0.6 + w.z * 0.5) * 0.1;
}
void fragment() {
	if (fade != 0.0) {
		float grain = fract(52.9829189 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))));
		if (fade > 0.0 ? grain < fade : grain >= -fade) { discard; }
	}
	vec4 t = texture(layers, vec3(UV, layer));
	// Los mipmaps adelgazan las hojas: a lo lejos se afloja el corte.
	if (t.a < mix(0.42, 0.24, smoothstep(12.0, 70.0, -VERTEX.z))) { discard; }
	// Un ramillete visto de canto se ve como rayas: no se dibuja.
	if (layer == 33.0 && abs(dot(normalize(cross(dFdx(VERTEX), dFdy(VERTEX))), normalize(VERTEX))) < 0.3) { discard; }
	if (!FRONT_FACING) { NORMAL = -NORMAL; }  // las hojas usan siempre la normal de la copa
	// La copa es más oscura abajo y deja pasar algo de sol.
	float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
	ALBEDO = t.rgb * (COLOR.rgb * COLOR.rgb) * mix(0.84, 1.14, smoothstep(-0.7, 0.8, up));
	ROUGHNESS = 1.0;
	BACKLIGHT = ALBEDO * vec3(0.42, 0.45, 0.18);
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
uniform vec2 drift = vec2(0.0);
float dice(vec3 p) { return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
void sky() {
	float y = EYEDIR.y;
	vec3 c = mix(horizon, mid, smoothstep(-0.01, 0.17, y));
	c = mix(c, top, smoothstep(0.08, 0.62, y));
	float light = 1.0 - dark;
	float sun = max(dot(EYEDIR, sun_dir), 0.0) * light;
	float moon = max(dot(EYEDIR, moon_dir), 0.0);
	float veil = 0.0;
	c += vec3(1.0, 0.74, 0.42) * (pow(sun, 6.0) * 0.16 + pow(sun, 90.0) * 0.35);
	if (y > 0.012) {
		// Nubes de buen tiempo: bancos alargados cerca del horizonte, algunos cúmulos y velos altos casi transparentes.
		vec2 uv = EYEDIR.xz / (y + 0.13) * vec2(0.11, 0.17) + drift;
		float d = texture(clouds, uv).r * 0.66 + texture(clouds, uv * 3.1 + 0.37).r * 0.24 + texture(clouds, uv * 8.3 + 0.11).r * 0.1;
		float to_light = d - (texture(clouds, uv + sun_dir.xz * 0.02).r * 0.66 + texture(clouds, uv * 3.1 + 0.37 + sun_dir.xz * 0.03).r * 0.24 + 0.05);
		float a = smoothstep(0.555, 0.665, d) * smoothstep(0.012, 0.11, y);
		vec3 cc = mix(cloud_dark, cloud_lit, clamp(0.72 + to_light * 5.0 - smoothstep(0.62, 0.8, d) * 0.25, 0.0, 1.0));
		float wisp = smoothstep(0.5, 0.78, texture(clouds, vec2(EYEDIR.x * 0.8 + EYEDIR.z * 0.5, EYEDIR.z * 0.8 - EYEDIR.x * 0.5) / (y + 0.6) * vec2(0.32, 0.12) + 0.6).r) * smoothstep(0.12, 0.45, y) * 0.22;
		c = mix(c, cloud_lit, wisp);
		c = mix(c, cc + vec3(0.22, 0.13, 0.04) * pow(sun, 5.0), a * 0.92);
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

## Entre LOD y LOD_END metros cada árbol se funde de la malla completa a la simple. En las mallas con dos versiones UV2.y dice
## cuál es: 1 completa, 2 simple. Fuera de su tramo se junta en un punto y no pinta nada: cada árbol cambia solo, sin nodos de más.
## Lo opaco (tronco y ramas de la completa) no se funde, para no poner 'discard' en todo el mapa: dura hasta LOD_END.
const LOD := 48.0
const LOD_END := 74.0
const LOD_CODE := """if (UV2.y > 0.5 && (UV2.y < 1.5) == (distance(MODEL_MATRIX[3].xz, foco.xz) > LOD_B)) { VERTEX = vec3(0.0); }"""
const FADE_CODE := """fade = 0.0;
	if (UV2.y > 2.5) {        // mata de pasto: se achica hasta desaparecer, sin salto
		VERTEX *= 1.0 - smoothstep(44.0, 62.0, distance(MODEL_MATRIX[3].xz, foco.xz));
	} else if (UV2.y > 0.5) {
		float k = clamp((distance(MODEL_MATRIX[3].xz, foco.xz) - LOD_A) / (LOD_B - LOD_A), 0.0, 1.0);
		if (UV2.y < 1.5) { fade = k; } else { fade = k < 1.0 ? -k : 0.0; }
		if ((UV2.y < 1.5) ? k >= 1.0 : k <= 0.0) { VERTEX = vec3(0.0); }
	}"""


static func with_layers(code: String) -> String:
	code = code.replace("//VIDRIO", GLASS_CODE).replace("GLASS_W", "%d.0" % Meshes.layer("window")).replace("GLASS_S", "%d.0" % Meshes.layer("shopfront")).replace("GLASS_G", "%d.0" % Meshes.layer("glass")).replace("TAR_A", "%d.0" % Meshes.layer("asphalt")).replace("TAR_B", "%d.0" % Meshes.layer("asfalto_viejo")).replace("TAR_C", "%d.0" % Meshes.layer("asfalto_nuevo"))
	return code.replace("//LOD", LOD_CODE).replace("//FUNDIDO", FADE_CODE).replace("LOD_A", "%.1f" % LOD).replace("LOD_B", "%.1f" % LOD_END).replace("uniform vec3 noche", "uniform vec3 foco = vec3(0.0);\nuniform vec3 noche") \
		.replace("SPOTS", "%d.0" % Meshes.layer("manchas")).replace("GRASS", "%d.0" % Meshes.layer("grass")).replace("WORN", "%d.0" % Meshes.layer("pasto_gastado")) \
		.replace("TAR)", "%d.0)" % Meshes.layer("asphalt"))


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
	env.adjustment_contrast = 1.05      # con más, los colores oscuros se aplastan a negro puro
	env.adjustment_saturation = 1.06
	env.fog_light_color = Color(0.76, 0.81, 0.85)
	env.fog_depth_begin = radius * 0.2
	env.fog_depth_curve = 1.5
	sun.rotation_degrees = Vector3(-33, -118, 0)
	sun.light_color = Color(1.0, 0.89, 0.72)
	sun.light_energy = 1.4
	sun.shadow_opacity = 0.92
	sun.shadow_blur = 1.0
	sun.directional_shadow_max_distance = 64.0
	sun.directional_shadow_split_1 = 0.18
	sun.directional_shadow_fade_start = 0.75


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

## Especies: semilla, radio y alto del tronco, centro y radio de la copa, bultos, planos por bulto, color, capa, color y capa del tronco,
## altura donde abre y, si cuelga, [ramas, largo].
const SPECIES := {
	"round": [21, 0.21, 2.3, Vector3(0, 4.7, 0), Vector3(2.7, 1.9, 2.7), 7, 10, Color(0.98, 0.96, 0.86), "leaf_clump", Color(0.92, 0.92, 0.92), "bark", 0.82],
	"street": [22, 0.14, 2.0, Vector3(0, 3.7, 0), Vector3(1.9, 1.4, 1.9), 6, 7, Color(1.0, 0.98, 0.82), "leaf_clump", Color(0.92, 0.92, 0.92), "bark", 0.82],
	"tall": [23, 0.32, 5.5, Vector3(0, 10.4, 0), Vector3(2.9, 4.6, 2.9), 9, 8, Color(0.9, 0.95, 0.88), "leaf_clump", Color(0.92, 0.92, 0.92), "bark", 0.82],
	"ramificado": [24, 0.27, 1.5, Vector3(0, 5.5, 0), Vector3(3.3, 1.9, 3.3), 9, 11, Color(1.0, 1.0, 0.86), "leaf_clump", Color(0.8, 0.8, 0.82), "bark", 0.82],
	"tipa": [25, 0.36, 2.4, Vector3(0, 6.9, 0), Vector3(4.9, 3.1, 4.9), 12, 12, Color(0.98, 1.0, 0.8), "leaf_clump", Color(0.62, 0.58, 0.55), "bark", 0.82],
	# costanera: eucaliptos viejos de tronco claro, sauces y los cedros del Maluf
	"eucalipto": [26, 0.56, 6.2, Vector3(0, 13.2, 0), Vector3(6.4, 5.4, 6.4), 17, 11, Color(0.88, 0.94, 0.82), "leaf_clump", Color(0.97, 0.93, 0.86), "concrete", 0.55],
	"sauce": [27, 0.3, 2.2, Vector3(0, 4.6, 0), Vector3(3.5, 2.6, 3.5), 9, 7, Color(1.0, 1.0, 0.76), "leaf_clump", Color(0.8, 0.76, 0.7), "bark", 0.82, [44, 3.1]],
	"cedro": [28, 0.42, 3.4, Vector3(0, 9.4, 0), Vector3(4.6, 6.8, 4.6), 16, 11, Color(0.62, 0.76, 0.66), "leaf_clump", Color(0.7, 0.62, 0.56), "bark", 0.82],
	# crespón: arbolito de vereda de tronco claro y flor rosada
	"crespon": [29, 0.09, 1.5, Vector3(0, 3.0, 0), Vector3(1.4, 1.2, 1.4), 6, 6, Color(1.0, 0.62, 0.74), "blossom_clump", Color(0.95, 0.88, 0.8), "bark", 0.82],
	"jacaranda": [32, 0.2, 2.5, Vector3(0, 5.0, 0), Vector3(3.2, 1.8, 3.2), 9, 9, Color(1.0, 0.98, 1.0), "blossom_clump", Color(0.8, 0.76, 0.74), "bark", 0.7],
	# barrio: paraíso (sombrilla densa), ligustro (chico y oscuro), aguaribay (cuelga), espinillo (bajo, ralo y chato) y casuarina (alta y gris)
	"paraiso": [33, 0.2, 2.4, Vector3(0, 4.4, 0), Vector3(2.7, 1.45, 2.7), 8, 9, Color(0.86, 0.97, 0.72), "leaf_clump", Color(0.72, 0.68, 0.66), "bark", 0.75],
	"ligustro": [34, 0.13, 1.7, Vector3(0, 3.2, 0), Vector3(1.6, 1.4, 1.6), 6, 9, Color(0.68, 0.82, 0.62), "leaf_clump", Color(0.86, 0.84, 0.82), "bark", 0.7],
	"aguaribay": [35, 0.3, 1.9, Vector3(0, 4.5, 0), Vector3(3.0, 1.9, 3.0), 8, 6, Color(0.92, 0.95, 0.74), "leaf_clump", Color(0.76, 0.66, 0.58), "bark", 0.7, [38, 2.3]],
	"espinillo": [36, 0.15, 0.8, Vector3(0, 2.7, 0), Vector3(2.1, 0.85, 2.1), 8, 6, Color(1.0, 0.98, 0.72), "hoja_fina", Color(0.52, 0.46, 0.42), "bark", 0.4],
	# cantero de Goycoechea Sur: tronco bajo y copa ancha de sombrilla, de hoja fina (5 a 6 m)
	"sombrilla": [41, 0.2, 1.5, Vector3(0, 4.7, 0), Vector3(3.6, 1.05, 3.6), 10, 8, Color(0.9, 0.98, 0.72), "hoja_fina", Color(0.6, 0.54, 0.5), "bark", 0.5],
	"pine": [38, 0.24, 1.6, Vector3(0, 6.4, 0), Vector3(2.2, 5.0, 2.2), 12, 9, Color(0.62, 0.76, 0.6), "hoja_fina", Color(0.7, 0.6, 0.54), "bark", 0.9],
	# iglesia y plaza Belgrano: cipreses columnares de 13 m y lapacho rosado
	"cipres": [39, 0.17, 1.4, Vector3(0, 6.8, 0), Vector3(1.5, 12.6, 1.5), 34, 10, Color(0.5, 0.66, 0.5), "leaf_clump", Color(0.62, 0.55, 0.5), "bark", 0.95],
	"lapacho": [40, 0.2, 2.4, Vector3(0, 5.2, 0), Vector3(2.7, 1.9, 2.7), 9, 9, Color(1.0, 0.56, 0.78), "blossom_clump", Color(0.74, 0.7, 0.68), "bark", 0.75],
	"casuarina": [37, 0.27, 2.6, Vector3(0, 8.6, 0), Vector3(1.9, 5.8, 1.9), 13, 7, Color(0.74, 0.82, 0.74), "hoja_fina", Color(0.62, 0.58, 0.56), "bark", 0.9],
}


const FAR_CARDS := 27.0     ## planos de hojas, a lo sumo, en la versión de lejos


static func replace_trees(out: Dictionary) -> void:
	out["palm"] = _palm()
	for ty: String in SPECIES:
		var k: Array = SPECIES[ty]
		var hang: Array = k[12] if k.size() > 12 else []
		out[ty] = _tree(k[0], k[1], k[2], k[3], k[4], k[5], k[6], k[7], k[8], k[9], k[10], k[11], hang)
		out[ty + "~"] = _tree(k[0], k[1], k[2], k[3], k[4], k[5], k[6], k[7], k[8], k[9], k[10], k[11], hang, true)
	out["pindo"] = _palm(6.6, 0.5, 0.62)
	out["canaria"] = _palm(7.6, 1.45, 1.5)
	out["washingtonia"] = _palm(12.5, 0.55, 0.7)
	out["palma_vestida"] = _palm(7.6, 0.85, 0.8, 2.4)      # jardín de Valkiria
	out["santarita"] = _bush("blossom_clump", Color(1.0, 0.36, 0.62), 0.85)
	out["cortadera"] = _pampas()
	out["farol"] = _street_pole()
	out["bush"] = _bush()


## Un plano de hojas en 'p' con normales redondeadas desde 'c'.
static func _card(cut: Meshes.Builder, rng: RandomNumberGenerator, p: Vector3, c: Vector3, rad: Vector3, s: float, tint: Color, lay: int, skip := false) -> void:
	var out := ((p - c) / rad).normalized()
	var face := (out + Vector3(rng.randf_range(-0.8, 0.8), rng.randf_range(-0.3, 0.7), rng.randf_range(-0.8, 0.8))).normalized()
	var bs := Basis.looking_at(face, Vector3.UP if absf(face.y) < 0.95 else Vector3.RIGHT) * Basis(Vector3.BACK, rng.randf() * TAU)
	if skip:                    # gasta el mismo azar que si lo dibujara
		return
	var q: Array[Vector3] = [p + bs * Vector3(-s, s, 0), p + bs * Vector3(s, s, 0), p + bs * Vector3(s, -s, 0), p + bs * Vector3(-s, -s, 0)]
	var n: Array[Vector3] = []
	for v in q:
		n.append(((v - c) / rad + Vector3.UP * 0.3).normalized())
	var a := Vector2(0.01, 0.01)
	var b := Vector2(0.99, 0.99)
	cut.add_tri_smooth(q[0], q[1], q[2], n[0], n[1], n[2], tint, lay, a, Vector2(b.x, a.y), b)
	cut.add_tri_smooth(q[0], q[2], q[3], n[0], n[2], n[3], tint, lay, a, b, Vector2(a.x, b.y))


## Árbol de copa irregular: ramas que llegan a varios bultos de hojas, oscuros por dentro y abajo.
## far: la versión de lejos. Mismo azar, misma forma: uno de cada tantos planos, más grandes, y la madera en tiras de dos caras.
static func _tree(sd: int, tr: float, th: float, c: Vector3, rad: Vector3, lumps: int, cards: int, col: Color, lay_name: String,
		wood: Color, wood_layer: String, fork: float, hang: Array, far := false) -> ArrayMesh:
	var b := Meshes.Builder.new()
	var cut := Meshes.Builder.new()
	var bark := Meshes.layer(wood_layer)
	var lay := Meshes.layer(lay_name)
	var rng := RandomNumberGenerator.new()
	rng.seed = sd
	var step := ceili(lumps * cards / FAR_CARDS) if far else 1
	var grow := pow(step, 0.36)
	var strip := func(p: Vector3, q: Vector3, r0: float, r1: float, side: Vector3) -> void:
		cut.add_quad_uv(p - side * r0, p + side * r0, q + side * r1, q - side * r1, side.cross(q - p).normalized(), wood.darkened(0.1), bark, 0.0, 0.5, 0.0, 2.0)
	if far:
		for d: Vector3 in [Vector3.RIGHT, Vector3.BACK]:
			strip.call(Vector3.ZERO, Vector3.UP * (th + 0.2), tr * 1.3, tr * 0.8, d)
	else:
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
		if far:
			strip.call(from, lc, tr * 0.5, tr * 0.2, Vector3(-sin(a), 0, cos(a)))
		else:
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
			var skip := (k * cards + i) % step != 0
			_card(cut, rng, p.lerp(lc, 0.12 * (grow - 1.0)), c + Vector3.DOWN * rad.y * 0.3, rad, lr * rng.randf_range(0.6, 0.85) * grow, tint, lay, skip)
	if not hang.is_empty():
		_hang(cut, rng, c, rad, hang, 3.6 if far else 1.0, col)
	return _version(b, cut, 2.0 if far else 1.0)


## Marca la malla como completa (1) o simple (2) para LOD_CODE.
static func _version(b: Meshes.Builder, cut: Meshes.Builder, v: float) -> ArrayMesh:
	for q: Meshes.Builder in [b, cut]:
		for i in q.uv2s.size():
			q.uv2s[i].y = v
	return b.to_mesh(cut)


## Ramas que cuelgan del borde de la copa. 'thin' > 1: menos y más anchas (de lejos).
static func _hang(cut: Meshes.Builder, rng: RandomNumberGenerator, c: Vector3, rad: Vector3, hang: Array, thin: float, col: Color) -> void:
	var lay := Meshes.layer("rama_colgante")
	var n := int(float(hang[0]) / thin)
	for i in n:
		var a := i * 2.39996 + rng.randf_range(-0.2, 0.2)
		var out := Vector3(cos(a), 0, sin(a))
		var side := out.cross(Vector3.UP).rotated(Vector3.UP, rng.randf_range(-0.6, 0.6)) * (0.62 * sqrt(thin))
		var top := c + out * rad.x * rng.randf_range(0.6, 0.98) + Vector3.UP * rad.y * rng.randf_range(-0.1, 0.55)
		var down := Vector3.DOWN * minf(float(hang[1]) * rng.randf_range(0.7, 1.0), top.y - 0.7) + out * 0.25
		var tint := col.darkened(rng.randf_range(0.0, 0.22))
		tint.a = 0.7
		var nn := (out + Vector3.UP * 0.4).normalized()
		cut.add_tri_smooth(top - side, top + side, top + side + down, nn, nn, out, tint, lay, Vector2(0, 0), Vector2(1, 0), Vector2(1, 1))
		cut.add_tri_smooth(top - side, top + side + down, top - side + down, nn, out, out, tint, lay, Vector2(0, 0), Vector2(1, 1), Vector2(0, 1))


## Mata de cortadera: cuatro planos en estrella.
static func _pampas() -> ArrayMesh:
	var cut := Meshes.Builder.new()
	var lay := Meshes.layer("cortadera")
	for i in 4:
		var d := Vector3(cos(i * PI / 4.0), 0, sin(i * PI / 4.0)) * 1.15
		var up := Vector3.UP * 2.3
		var n := Vector3.UP
		var tint := Color(1.0, 1.0, 1.0, 0.9)
		cut.add_tri_smooth(up - d, up + d, d, n, n, n, tint, lay, Vector2(0, 0.01), Vector2(1, 0.01), Vector2(1, 1))
		cut.add_tri_smooth(up - d, d, -d, n, n, n, tint, lay, Vector2(0, 0.01), Vector2(1, 1), Vector2(0, 1))
	return Meshes.Builder.new().to_mesh(cut)


## Poste de hormigón con cruceta, aisladores y un brazo con el foco hacia +X. Los cables los tiende Street.
static func _street_pole() -> ArrayMesh:
	var b := Meshes.Builder.new()
	var conc := Meshes.layer("concrete")
	var metal := Meshes.layer("metal")
	var plain := Meshes.layer("plain")
	var gray := Color(0.62, 0.63, 0.65)
	b.add_lathe([Vector4(-0.1, 0.17, 0.17, 0), Vector4(7.75, 0.095, 0.095, 0), Vector4(7.78, 0.01, 0.01, 0)], 8, Color(0.84, 0.83, 0.8), conc, 1.0, 3.0)
	b.add_box(Vector3(0, 7.2, 0), Vector3(0.98, 0.1, 0.09), Color(0.78, 0.77, 0.74), Basis.IDENTITY, conc, 1.0)
	for x: float in [-0.4, 0.0, 0.4]:
		b.add_cylinder(Vector3(x, 7.22 if x != 0.0 else 7.74, 0), 0.045, 0.14, 5, Color(0.42, 0.24, 0.18), plain)
	b.add_box(Vector3(0.12, 5.75, 0), Vector3(0.12, 0.3, 0.2), gray, Basis.IDENTITY, plain)
	Meshes._limb(b, Vector3(0.08, 5.75, 0), Vector3(1.35, 6.3, 0), 0.035, 0.03, gray, metal)
	b.add_box(Vector3(1.62, 6.32, 0), Vector3(0.66, 0.11, 0.24), gray, Basis(Vector3.BACK, 0.12), plain)
	var m := b.to_mesh()
	var head := Meshes.Builder.new()
	head.add_box(Vector3(1.66, 6.25, 0), Vector3(0.44, 0.05, 0.18), Color.WHITE, Basis(Vector3.BACK, 0.12))
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, head.arrays())
	m.surface_set_material(m.get_surface_count() - 1, Meshes.lamp_material(Color(1.0, 0.85, 0.6), 0.15, 3.0))
	var glow := Meshes.Builder.new()
	glow.add_corona(Vector3(1.66, 6.2, 0), Color(1.0, 0.72, 0.4), 1.5)
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, glow.arrays())
	m.surface_set_material(m.get_surface_count() - 1, Meshes.corona_material())
	return m


static func _bush(lay_name := "leaf_clump", col := Color(0.98, 1.0, 0.9), wide := 1.0) -> ArrayMesh:
	var cut := Meshes.Builder.new()
	var lay := Meshes.layer(lay_name)
	var rng := RandomNumberGenerator.new()
	rng.seed = 31
	for i in 16:
		var a := i * 2.39996
		var f := sqrt((i + 0.5) / 16.0)
		var p := Vector3(cos(a) * f * 0.55 * wide, 0.62 / wide - f * 0.38, sin(a) * f * 0.55 * wide)
		var tint := col.darkened(0.22 * f)
		tint.a = 0.95
		_card(cut, rng, p, Vector3(0, 0.1, 0), Vector3(0.8, 0.8, 0.8), rng.randf_range(0.3, 0.42), tint, lay)
	return Meshes.Builder.new().to_mesh(cut)


## Palmera de Canarias: tronco grueso con cicatrices en rombo, copa llena de hojas arqueadas y pollera seca.
## 'k' afina el tronco, 'full' ralea la copa (pindó) y 'pollera' son los metros de hojas secas colgadas del tronco.
static func _palm(h := 5.9, k_r := 1.0, full := 1.0, pollera := 0.0) -> ArrayMesh:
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
	var rows := ceili(pollera / 0.6)
	for i in rows:
		for k in 9:
			var a := TAU * (k + 0.5 * (i % 2) + rng.randf_range(-0.2, 0.2)) / 9.0
			_frond(cut, Vector3(0, h - 0.1 - pollera * i / rows, 0), a, deg_to_rad(-62.0 + rng.randf_range(-8, 8)), deg_to_rad(24.0),
				rng.randf_range(1.3, 1.8), Color(1.0, 0.76, 0.5).darkened(rng.randf_range(0.05, 0.3)), leaf)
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
