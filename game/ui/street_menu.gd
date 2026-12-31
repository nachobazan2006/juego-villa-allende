class_name StreetMenu
extends Node
## Menú pintado en el asfalto. Al empezar, frente al cartel VILLA ALLENDE (que hace de título);
## al pausar, en la calle más cercana al jugador. Flechas o W/S, Enter, Esc; también mouse.

signal closed
signal started(fresh: bool)     ## se eligió seguir la partida (false) o empezar otra (true)

const CAL := Color(0.93, 0.91, 0.85)
const CELESTE := Color(0.36, 0.72, 0.95)
const START_AXIS := Vector3(-72.3, 7.0, -206.4)  ## sobre el eje de la calle
const START_SIDE := 1.7            ## la cámara va corrida: así la palmera no tapa el cartel
const START_DIR := Vector2(0.304, 0.953)
const PX_M := 118.0            ## píxeles de textura por metro de ancho
const PAGES := {
	"inicio": ["Jugar", "Ajustes", "Controles", "Salir"],
	"pausa": ["Seguir", "Ajustes", "Controles", "Ir al inicio"],
	"ajustes": ["Pantalla", "Sombras", "Hora", "Volver"],
	"controles": ["WASD caminar", "Shift correr", "E subir, hablar", "F pegar", "M mapa", "X dejar misión", "Volver"],
	"otra": ["No, volver", "Sí, empezar otra"],
	"irse": ["No, seguir", "Sí, ir al inicio"],
}
const SHADER := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled, cull_disabled;
uniform sampler2D text : filter_linear_mipmap;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform vec3 cal : source_color;
uniform vec3 celeste : source_color;
uniform float fill = 0.0;   // avance del rodillo
uniform float glow = 0.0;   // de noche
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float a = texture(text, UV).a;
	float g = texture(grain, w.xz * 0.55).r;
	float wet = 1.0 - step(fill * 1.12, UV.x + (texture(grain, vec2(0.3, UV.y * 0.8)).r - 0.5) * 0.12);
	float worn = mix(smoothstep(0.24, 0.40, g), 1.0, wet * 0.85);
	ALBEDO = mix(cal * 0.86, celeste, wet);
	EMISSION = ALBEDO * (glow + wet * 0.10);
	ALPHA = a * mix(0.38, 1.0, worn);
}
"""

var main: Node
var page := ""
var root_page := "inicio"
var save: Dictionary = {}        ## lo que devolvió SaveGame.read()
var items: Array = []            ## renglones de la página actual
var _note: Label
var _wide := 8.4               ## m de calle para escribir la pausa
var index := 0
var _eye := START_AXIS          ## punto del eje desde donde se miden los renglones
var _dir := START_DIR
var _cam: Camera3D
var _rows: Array[MeshInstance3D] = []
var _tops: Array[float] = []     ## borde lejano de cada renglón
var _shader: Shader
var _grain: NoiseTexture2D
var _font: Font
var _help: CanvasLayer
var _hidden: Array[Node3D] = []


func setup(m: Node) -> void:
	main = m
	process_mode = Node.PROCESS_MODE_ALWAYS
	_font = load("res://ui/fonts/reforma1969negra.otf")
	_shader = Shader.new()
	_shader.code = SHADER
	_grain = NoiseTexture2D.new()
	_grain.seamless = true
	_grain.width = 256
	_grain.height = 256
	var n := FastNoiseLite.new()
	n.frequency = 0.035
	n.fractal_octaves = 5
	_grain.noise = n
	_cam = Camera3D.new()
	_cam.fov = 45.0
	_cam.far = 700.0
	add_child(_cam)
	_help = CanvasLayer.new()
	_help.layer = 11
	add_child(_help)
	_help.add_child(_small("Flechas o W/S: elegir     E o Enter: aceptar     Esc: volver", 28, HORIZONTAL_ALIGNMENT_LEFT))
	_help.add_child(_small("© OpenStreetMap contributors, openstreetmap.org/copyright. Medidas: IDECOR / CONAE", -28, HORIZONTAL_ALIGNMENT_RIGHT))
	_note = _small("", 0, HORIZONTAL_ALIGNMENT_CENTER)
	_note.add_theme_font_size_override("font_size", 22)
	_note.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	_note.offset_top = 26
	_note.offset_bottom = 60
	_help.add_child(_note)
	_help.visible = false


func _small(t: String, x: float, align: HorizontalAlignment) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_override("font", load("res://ui/fonts/reforma2018gris.otf"))
	l.add_theme_font_size_override("font_size", 16)
	l.add_theme_color_override("font_color", CAL)
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	l.add_theme_constant_override("outline_size", 4)
	l.horizontal_alignment = align
	l.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	l.offset_left = maxf(x, 0.0)
	l.offset_right = minf(x, 0.0)
	l.offset_top = -40
	l.offset_bottom = -16
	return l


func is_open() -> bool:
	return page != ""


func open_start(found: Dictionary) -> void:
	save = found
	root_page = "inicio"
	_eye = START_AXIS
	_dir = START_DIR
	_open()


## Pausa: busca el carril más cercano y pinta ahí, mirando hacia donde miraba el jugador.
func _items(p: String) -> Array:
	if p == "inicio" and int(save["state"]) == SaveGame.FINE:
		return ["Seguir", "Partida nueva"] + PAGES[p].slice(1)
	return PAGES[p]


func _note_for(p: String) -> String:
	match p:
		"inicio":
			if int(save["state"]) == SaveGame.BROKEN:
				return "La partida guardada está dañada. Si jugás, empieza una nueva y el archivo dañado queda aparte."
			if int(save["state"]) == SaveGame.FINE:
				var d: Dictionary = save["data"]
				var m := int(float(d["hora"]) * 60.0)
				return "Tu partida: %s · %02d:%02d · misiones hechas: %d" % [Wallet.text(int(d["plata"])), m / 60, m % 60, (d["hechas"] as Array).size()]
		"otra": return "Ya tenés una partida. Si empezás otra, se pierde."
		"irse": return "Se pierde lo que hiciste en esta misión."
	return ""


func open_pause(pos: Vector3, look: Vector2) -> void:
	root_page = "pausa"
	var here := Vector2(pos.x, pos.z)
	var net: TrafficNet = main.zone.traffic
	var best := INF
	var spot := here
	for p in net.points:
		for i in range(2, p.size() - 2):
			var d := p[i].distance_squared_to(here)
			if d < best:
				best = d
				spot = p[i]
				_dir = (p[i + 1] - p[i - 1]).normalized()
	# al eje de la calle: promedio con el carril de enfrente
	var side := Vector2(-_dir.y, _dir.x)
	var opp := INF
	var axis := spot
	for p in net.points:
		for q in p:
			var off := q - spot
			if absf(off.dot(_dir)) < 2.0 and absf(off.dot(side)) > 1.5 and absf(off.dot(side)) < 9.0 and off.length() < opp:
				opp = off.length()
				axis = spot + side * off.dot(side) * 0.5
	_wide = clampf(opp * 2.0 - 0.4, 5.2, 8.4) if opp < INF else 5.2      # que no se meta debajo de la vereda
	if _dir.dot(look) < 0.0:
		_dir = -_dir
	_eye = Vector3(axis.x, 15.0, axis.y) - Vector3(_dir.x, 0, _dir.y) * 21.0
	get_tree().paused = true
	for c in get_tree().get_nodes_in_group("cars"):
		var car := c as Node3D
		var rel := Vector2(car.global_position.x - axis.x, car.global_position.z - axis.y)
		if car.visible and absf(rel.dot(_dir) + 8.0) < 10.0 and absf(rel.dot(Vector2(-_dir.y, _dir.x))) < 4.5:
			car.visible = false      # no tapa las opciones
			_hidden.append(car)
	_open()


func _open() -> void:
	main.hud.visible = false
	_show_world_marks(false)
	_help.visible = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var f := Vector3(_dir.x, 0, _dir.y)
	_cam.position = _eye
	if root_page == "inicio":
		_cam.position += Vector3(-_dir.y, 0, _dir.x) * START_SIDE
	_cam.look_at(_cam.position + f * 10.0 + Vector3.DOWN * (2.05 if root_page == "inicio" else 10.5), Vector3.UP)
	_cam.make_current()
	show_page(root_page)


func close() -> void:
	_clear()
	page = ""
	for c in _hidden:
		if is_instance_valid(c):
			c.visible = true
	_hidden.clear()
	get_tree().paused = false
	_help.visible = false
	main.hud.visible = true
	_show_world_marks(true)
	main.rig.camera.make_current()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	closed.emit()


func _show_world_marks(on: bool) -> void:
	main.missions.visible = on
	main.barks.visible = on
	if main.places:
		main.places.visible = on


func _clear() -> void:
	for r in _rows:
		r.queue_free()
	_rows.clear()
	_tops.clear()


func _caption(i: int) -> String:
	var t: String = items[i]
	if page == "ajustes":
		match i:
			0: return t + ("  completa" if DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN else "  ventana")
			1: return t + ("  sí" if main._sun.shadow_enabled else "  no")
			2: return t + "  " + main.day.clock()
	return t


func show_page(p: String, keep := 0) -> void:
	_clear()
	page = p
	index = keep
	items = _items(p)
	_note.text = _note_for(p)
	var n := items.size()
	var start := root_page == "inicio"
	# distancias sobre la calle: el primero es el más lejano; el alto crece con la distancia para leerse parejo
	var near := 11.6 if start else 7.6
	var far := 26.0 if start else 18.5
	var u0 := 1.0 / near
	var u1 := 1.0 / far
	var f := Vector3(_dir.x, 0, _dir.y)
	var right := Vector3(-_dir.y, 0, _dir.x)
	for i in n:
		var a := 1.0 / lerpf(u1, u0, float(i) / n) if start else lerpf(far, near, float(i) / n)
		var b := 1.0 / lerpf(u1, u0, (i + 0.95) / n) if start else lerpf(far, near, (i + 0.95) / n)
		var row := _row(_caption(i), a - b, 7.0 if start else _wide)
		row.basis = Basis(right, Vector3.UP, -f)
		var mid := _eye + f * (a + b) * 0.5
		row.position = Vector3(mid.x, Terrain.height_at(mid.x, mid.z) + 0.035, mid.z)
		_rows.append(row)
		_tops.append(a)
	_select(keep)


func _row(t: String, depth: float, width: float) -> MeshInstance3D:
	var vp := SubViewport.new()
	vp.transparent_bg = true
	vp.size = Vector2i(int(width * PX_M), 270)
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	var l := Label.new()
	l.text = t
	l.add_theme_font_override("font", _font)
	var size := 190
	while _font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x > vp.size.x - 20:
		size -= 4
	l.add_theme_font_size_override("font_size", size)
	l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	if root_page == "pausa":
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vp.add_child(l)
	var mi := MeshInstance3D.new()
	mi.add_child(vp)
	var q := PlaneMesh.new()
	q.size = Vector2(width, depth)
	mi.mesh = q
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := ShaderMaterial.new()
	m.shader = _shader
	m.set_shader_parameter("text", vp.get_texture())
	m.set_shader_parameter("grain", _grain)
	m.set_shader_parameter("cal", CAL)
	m.set_shader_parameter("celeste", CELESTE)
	mi.material_override = m
	add_child(mi)
	return mi


## La opción elegida se repinta de celeste, de izquierda a derecha.
func _select(i: int) -> void:
	index = wrapi(i, 0, _rows.size())
	for k in _rows.size():
		var m := _rows[k].material_override as ShaderMaterial
		var from: float = m.get_shader_parameter("fill") if m.get_shader_parameter("fill") != null else 0.0
		var to := 1.0 if k == index else 0.0
		if _rows[k].has_meta("tw"):
			(_rows[k].get_meta("tw") as Tween).kill()
			_rows[k].remove_meta("tw")
		if from != to:
			var tw := create_tween()
			_rows[k].set_meta("tw", tw)
			tw.tween_method(func(v: float) -> void: m.set_shader_parameter("fill", v), from, to, 0.22 if to > 0.5 else 0.1)


func _process(_d: float) -> void:
	for r in _rows:
		(r.material_override as ShaderMaterial).set_shader_parameter("glow", main.day.night * 0.5)


func _input(e: InputEvent) -> void:
	if not is_open():
		return
	if e is InputEventMouseMotion or (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT):
		var hit := _under((e as InputEventMouse).position)
		if hit >= 0 and hit != index:
			_select(hit)
		if hit >= 0 and e is InputEventMouseButton:
			accept()
	elif e.is_action_pressed("move_back"):
		_select(index + 1)
	elif e.is_action_pressed("move_forward"):
		_select(index - 1)
	elif (e.is_action_pressed("ui_accept") or e.is_action_pressed("interact")) and not e.is_echo():
		accept()
	elif e.is_action_pressed("toggle_mouse"):
		if page != root_page:
			show_page(root_page)
		elif page == "pausa":
			close()
	get_viewport().set_input_as_handled()


func _under(at: Vector2) -> int:
	var d := _cam.project_ray_normal(at)
	if d.y > -0.01:
		return -1
	var p := _cam.position + d * (_cam.position.y / -d.y)
	var t := Vector2(p.x - _eye.x, p.z - _eye.z).dot(_dir)
	for i in range(_rows.size() - 1, -1, -1):
		if t < _tops[i]:
			return i
	return -1


func accept() -> void:
	match items[index]:
		"Jugar": _start(true)
		"Seguir":
			if root_page == "inicio":
				_start(false)
			else:
				close()
		"Partida nueva": show_page("otra")
		"Sí, empezar otra": _start(true)
		"No, volver", "No, seguir": show_page(root_page)
		"Ajustes": show_page("ajustes")
		"Controles": show_page("controles", 6)
		"Volver": show_page(root_page)
		"Salir": get_tree().quit()
		"Ir al inicio":
			if main.missions.active:
				show_page("irse")
			else:
				main._save()
				_home()
		"Sí, ir al inicio": _home()
		"Pantalla":
			var full := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MAXIMIZED if full else DisplayServer.WINDOW_MODE_FULLSCREEN)
			show_page(page, index)
		"Sombras":
			main._sun.shadow_enabled = not main._sun.shadow_enabled
			show_page(page, index)
		"Hora":
			main.day.skip(1.0)
			show_page(page, index)


func _start(fresh: bool) -> void:
	close()
	started.emit(fresh)


func _home() -> void:
	get_tree().paused = false
	get_tree().reload_current_scene()
