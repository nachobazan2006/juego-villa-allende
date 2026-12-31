class_name DayNight
extends Node
## Ciclo día/noche al ritmo del San Andreas: un minuto del juego por segundo real (24 minutos el día entero).
## Mueve sol y luna, colorea cielo, niebla, ambiente y sierras, y prende las luces (decisión 66).
## Las luces del mapa no son luces de Godot: están pintadas en luz.dat y las suma el sombreador (Meshes.NIGHT_*).
## Sólo son de verdad el faro del auto del jugador y unas pocas bombitas que siguen al jugador y alumbran gente y autos.

signal minute_changed(text: String)

const START_HOUR := 16.84      ## a esta hora el sol queda igual que en la gráfica aprobada (decisión 53)
const TILT := 0.9475           ## inclinación del recorrido del sol hacia el norte (radianes)
const SUNRISE := 6.5
const SUNSET := 20.0
const BODY_LAYER := 2          ## capa visual de gente y autos: sólo a ellos los alumbran las bombitas
const BULBS := 5
const BULB_REACH := 26.0
const GRID := 24.0

## Colores por hora. Entre una fila y otra se mezcla. Las filas de 9 a 17.4 son la gráfica aprobada.
## [hora, cielo alto, medio, horizonte, piso, nube clara, nube oscura, sol, fuerza del sol, ambiente, fuerza, cuánto sale del cielo, niebla, sierras, exposición]
const KEYS := [
	[0.0, "#0a1024", "#101a36", "#262b45", "#0d0f14", "#2a3048", "#11162a", "#9db4ff", 0.3, "#7f93d6", 0.5, 0.25, "#151a2b", "#3a4668", 0.92],
	[4.8, "#0a1024", "#121c3a", "#2c2f4a", "#0d0f14", "#2c3250", "#12172c", "#9db4ff", 0.3, "#7f93d6", 0.5, 0.25, "#171c2e", "#3d496c", 0.92],
	[6.3, "#2c4a8c", "#8a83a8", "#ffab78", "#4a4038", "#ffb096", "#7a6a88", "#ffab70", 1.2, "#b9b0cc", 0.72, 0.5, "#b59a98", "#9c94a8", 0.86],
	[6.9, "#2c58a6", "#86a0cf", "#ffc094", "#5c5048", "#ffc4a4", "#8e86a4", "#ffb47c", 1.9, "#c8c0d8", 0.8, 0.55, "#c8aca4", "#b4acbc", 0.9],
	[7.6, "#2a60b4", "#7fabdc", "#f6d6ae", "#665f4c", "#ffe2c0", "#a8a4b4", "#ffcc94", 1.6, "#d6cfcc", 0.76, 0.62, "#c4beb8", "#d8d6d8", 0.82],
	[9.5, "#1f5cc4", "#5f9fe6", "#cfdde4", "#7a7356", "#fffaf0", "#b9c3d6", "#ffefd8", 1.3, "#dbd8d2", 0.72, 0.62, "#bfd0dd", "#ffffff", 0.74],
	[13.0, "#1a57c2", "#559ae6", "#cadbe6", "#7a7356", "#ffffff", "#bcc6d8", "#fff3dc", 1.35, "#dbd8d2", 0.72, 0.6, "#bcd0e0", "#ffffff", 0.74],
	[16.84, "#1f5ac0", "#64a2e4", "#dcdfd8", "#7a7050", "#fff6e2", "#b6bccd", "#ffe0ae", 1.5, "#dbd6cc", 0.71, 0.62, "#c6d0d6", "#fffaf0", 0.74],
	[17.8, "#2659b4", "#7fa9d8", "#f4d8aa", "#78694a", "#ffecc8", "#b4aebc", "#ffcc86", 1.7, "#d8cdc4", 0.72, 0.62, "#d2c9b8", "#fbeedd", 0.78],
	[18.9, "#2b5cb0", "#94a3c8", "#ffba78", "#6c5840", "#ffc896", "#9a8a9c", "#ffab62", 2.0, "#c8bfd2", 0.76, 0.6, "#d0b09a", "#d0bcb8", 0.86],
	[19.7, "#2a3f7c", "#8f6f96", "#ff8a50", "#4a3b34", "#ff9a72", "#66506e", "#ff8e50", 1.4, "#b4a4c0", 0.68, 0.5, "#a4766c", "#a08290", 0.88],
	[20.5, "#141c3e", "#45365e", "#a8566a", "#241f24", "#a0607a", "#2f2744", "#9db4ff", 0.0, "#8e86b4", 0.55, 0.35, "#4a3a4e", "#5f5674", 0.87],
	[21.6, "#0a1024", "#121b38", "#30304c", "#0d0f14", "#2e3350", "#12172c", "#9db4ff", 0.3, "#7f93d6", 0.5, 0.25, "#181d30", "#3d486c", 0.92],
	[24.0, "#0a1024", "#101a36", "#262b45", "#0d0f14", "#2a3048", "#11162a", "#9db4ff", 0.3, "#7f93d6", 0.5, 0.25, "#151a2b", "#3a4668", 0.92],
]

var hour := START_HOUR
var minute_s := 1.0            ## segundos reales por minuto del juego (0 = detenido)
var storm := 0.0               ## 0 despejado, 1 tormenta (Weather)
var night := 0.0               ## 0 luces apagadas, 1 prendidas
var env: Environment
var sun: DirectionalLight3D
var sky: Material
var hills: StandardMaterial3D
var focus := Vector3.ZERO      ## dónde está el jugador
var _keys: Array = []
var _shown := -1
var _sky_t := 0.0
var _bulbs: Array[OmniLight3D] = []
var _bulb_t := 0.0
var _grid: Dictionary = {}     ## Vector2i -> Array de [posición, color]


func setup(e: Environment, s: DirectionalLight3D, hills_mat: StandardMaterial3D) -> void:
	env = e
	sun = s
	sky = e.sky.sky_material
	hills = hills_mat
	for k: Array in KEYS:
		var r: Array = []
		for v: Variant in k:
			r.append(Color.html(v) if v is String else v)
		_keys.append(r)
	env.sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL      # el reflejo del cielo se rehace de a poco, no de golpe
	for i in BULBS:
		var b := OmniLight3D.new()
		b.light_cull_mask = BODY_LAYER
		b.omni_range = 15.0
		b.omni_attenuation = 0.5
		b.light_specular = 0.4
		b.visible = false
		add_child(b)
		_bulbs.append(b)
	apply(true)


## Fuentes de luz de la zona: [x, z, alto, color].
func set_lights(list: Array) -> void:
	for v: Array in list:
		var p := Vector3(float(v[0]), float(v[2]), float(v[1]))
		var key := Vector2i(floori(p.x / GRID), floori(p.z / GRID))
		if not _grid.has(key):
			_grid[key] = []
		(_grid[key] as Array).append([p, Color.html(str(v[3]))])


func _process(delta: float) -> void:
	if minute_s > 0.0:
		hour = fposmod(hour + delta / minute_s / 60.0, 24.0)
		_sky_t -= delta
		if _sky_t <= 0.0:
			_sky_t = 0.5
			apply()
	_bulb_t -= delta
	if _bulb_t <= 0.0:
		_bulb_t = 0.2
		_place_bulbs()


## Adelanta el reloj (tecla T).
func skip(hours: float) -> void:
	hour = fposmod(hour + hours, 24.0)
	apply(true)


func clock() -> String:
	var m := int(hour * 60.0) % 1440
	return "%02d:%02d" % [m / 60, m % 60]


static func ramp(h: float, a: float, b: float) -> float:
	return clampf((h - a) / (b - a), 0.0, 1.0)


func apply(full: bool = false) -> void:
	var i := 0
	while i < _keys.size() - 2 and float(_keys[i + 1][0]) <= hour:
		i += 1
	var a: Array = _keys[i]
	var b: Array = _keys[i + 1]
	var t := (hour - float(a[0])) / (float(b[0]) - float(a[0]))
	var v: Array = []
	for k in a.size():
		v.append((a[k] as Color).lerp(b[k], t) if a[k] is Color else lerpf(a[k], b[k], t))
	if storm > 0.0:
		_overcast(v)
	# sol de este a oeste pasando por el norte; de noche el mismo camino lo hace la luna, más alta
	var day := hour > SUNRISE and hour < SUNSET
	var ang := PI * (hour - SUNRISE) / (SUNSET - SUNRISE)
	var to_sun := Vector3(cos(ang), sin(ang) * sin(TILT), -sin(ang) * cos(TILT))
	var ma := PI * clampf(fposmod(hour - SUNSET, 24.0) / (24.0 - SUNSET + SUNRISE), 0.0, 1.0)
	var to_moon := Vector3(cos(ma) * 0.75, 0.62 + 0.3 * sin(ma), -0.55).normalized()
	var dir := to_sun if day else to_moon
	sun.look_at_from_position(Vector3.ZERO, -dir, Vector3.UP if absf(dir.y) < 0.99 else Vector3.RIGHT)
	sun.light_color = v[7]
	# cerca del horizonte se apaga: ahí cambia el sol por la luna sin que se note
	var fade := smoothstep(0.0, 0.08, to_sun.y) if day else ramp(fposmod(hour - SUNSET, 24.0), 0.5, 1.6) * (1.0 - ramp(fposmod(hour - SUNSET, 24.0), 9.2, 10.4))
	sun.light_energy = float(v[8]) * fade
	sun.visible = sun.light_energy > 0.005
	env.ambient_light_color = v[9]
	env.ambient_light_energy = float(v[10])
	if Meshes.fine:
		env.ambient_light_sky_contribution = float(v[11])
		env.tonemap_exposure = float(v[14])
	env.fog_light_color = v[12]
	Landmark.set_haze(v[12])
	if hills:
		hills.albedo_color = v[13]
	night = ramp(hour, 19.6, 20.2) if hour > 12.0 else 1.0 - ramp(hour, 6.2, 6.8)
	if sky is ShaderMaterial:
		var sm := sky as ShaderMaterial
		sm.set_shader_parameter("top", v[1])
		sm.set_shader_parameter("mid", v[2])
		sm.set_shader_parameter("horizon", v[3])
		sm.set_shader_parameter("ground", v[4])
		sm.set_shader_parameter("cloud_lit", v[5])
		sm.set_shader_parameter("cloud_dark", v[6])
		sm.set_shader_parameter("sun_color", v[7])
		sm.set_shader_parameter("sun_dir", to_sun)
		sm.set_shader_parameter("moon_dir", to_moon)
		sm.set_shader_parameter("drift", Vector2(hour * 0.012, hour * 0.004))
		sm.set_shader_parameter("dark", 1.0 - smoothstep(-0.28, 0.02, to_sun.y) if day or hour > 12.0 else 1.0 - ramp(hour, 5.0, 6.4))
	elif sky is ProceduralSkyMaterial:
		var pm := sky as ProceduralSkyMaterial
		pm.sky_top_color = v[1]
		pm.sky_horizon_color = v[3]
		pm.ground_horizon_color = v[3]
		pm.ground_bottom_color = v[4]
	# ventanas de casas (de madrugada quedan pocas) y vidrieras
	var homes := 0.55 * (1.0 - ramp(hour, 0.0, 1.5) * 0.85) if hour < 12.0 else 0.6 * ramp(hour, 19.3, 20.6)
	var shops := 1.0 - 0.45 * ramp(hour, 0.0, 0.5) if hour < 12.0 else 1.0
	Meshes.set_night(night, homes, shops)
	Meshes.set_sky(v[2], v[3], to_sun, (v[7] as Color) * clampf(sun.light_energy, 0.0, 1.0) if day else Color.BLACK)
	var m := int(hour * 60.0)
	if m != _shown or full:
		_shown = m
		minute_changed.emit(clock())


## Nublado: cielo gris parejo, sol tapado y todo un poco más apagado.
func _overcast(v: Array) -> void:
	for k: Array in [[1, 1.5], [2, 1.15], [3, 0.85], [5, 0.75], [6, 0.8], [9, 1.0], [12, 0.85], [13, 0.8]]:
		var c: Color = v[k[0]]
		var g := c.get_luminance() * float(k[1])
		v[k[0]] = c.lerp(Color(g * 0.95, g, g * 1.07), storm * 0.88)
	v[8] = float(v[8]) * (1.0 - 0.8 * storm)
	v[10] = float(v[10]) * (1.0 + 0.55 * storm)


## Lleva las bombitas a las luces más cercanas al jugador. Se apagan con la distancia: el cambio no se ve.
func _place_bulbs() -> void:
	if night <= 0.01:
		for b in _bulbs:
			b.visible = false
		return
	var near: Array = []
	var c := Vector2i(floori(focus.x / GRID), floori(focus.z / GRID))
	for j in range(-2, 3):
		for i in range(-2, 3):
			for l: Array in _grid.get(c + Vector2i(i, j), []):
				var d := Vector2(l[0].x - focus.x, l[0].z - focus.z).length()
				if d < BULB_REACH * 1.6:
					near.append([d, l])
	near.sort_custom(func(p: Array, q: Array) -> bool: return float(p[0]) < float(q[0]))
	for i in BULBS:
		var b := _bulbs[i]
		b.visible = i < near.size()
		if b.visible:
			var l: Array = near[i][1]
			b.position = (l[0] as Vector3).max(Vector3(-INF, 2.5, -INF))
			b.light_color = l[1]
			b.light_energy = 3.2 * night * (1.0 - smoothstep(BULB_REACH * 0.6, BULB_REACH * 1.6, float(near[i][0])))
