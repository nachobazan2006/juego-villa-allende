class_name Hud
extends CanvasLayer
## Pantalla de juego (decisión 86): hora y saldo arriba a la derecha, radar y dos barras abajo a la izquierda.
## La misión, la tecla útil en ese momento, el velocímetro y el crédito del mapa aparecen sólo cuando hacen falta. F3: métricas.

const CREDIT := "© OpenStreetMap contributors — openstreetmap.org/copyright · Medidas: IDECOR / CONAE"

var mission_label: Label
var status_label: Label
var stats_label: Label
var credit_label: Label
var speed_label: Label  ## velocímetro grande (sólo manejando)
var panel: HudPanel
var ko_label: Label
var map: GameMap         ## radar y mapa grande (null si la zona no tiene plano)
var song_label: Label  ## canción de la radio, unos segundos al cambiar
var dialog: DialogBox
var notice_label: Label  ## cartel grande y corto de las misiones
var _diff_label: Label   ## "+$" o "-$" que se desvanece
var _diff_tw: Tween
var _black: ColorRect
var _song_tw: Tween
var _notice_tw: Tween
var _mission_t := 0.0
var _credit_t := CREDIT_S
var _target_box: Control
var _target_fill: ColorRect
var _target_name: Label
var _flash: ColorRect

const BAR_W := 220.0
const MISSION_S := 7.0
const CREDIT_S := 9.0


func _ready() -> void:
	layer = 10
	process_mode = Node.PROCESS_MODE_ALWAYS
	_flash = ColorRect.new()
	_flash.color = Color(0.7, 0.05, 0.02, 0.0)
	_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_flash)
	_flash.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	panel = HudPanel.new()
	add_child(panel)
	# vida del último golpeado: arriba al centro
	_target_box = _bar(Color(0.85, 0.4, 0.25))
	_target_box.anchor_left = 0.5
	_target_box.anchor_right = 0.5
	_target_box.offset_left = -BAR_W * 0.5
	_target_box.offset_top = 110
	_target_fill = _target_box.get_child(1)
	_target_name = _label(Vector2.ZERO, 16)
	_target_name.reparent(_target_box, false)
	_target_name.position = Vector2(0, -26)
	_target_box.visible = false
	ko_label = _label(Vector2.ZERO, 56)
	ko_label.text = "Quedaste K.O."
	ko_label.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ko_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ko_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	ko_label.visible = false
	notice_label = _label(Vector2.ZERO, 84)
	notice_label.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	notice_label.offset_bottom = -220
	notice_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	notice_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	notice_label.add_theme_color_override("font_color", Color("ffd21f"))
	notice_label.add_theme_constant_override("outline_size", 14)
	notice_label.modulate.a = 0.0
	dialog = DialogBox.new()
	add_child(dialog)
	song_label = _label(Vector2.ZERO, 24)
	song_label.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	song_label.offset_top = 84
	song_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	song_label.add_theme_color_override("font_color", Color(1.0, 0.86, 0.45))
	song_label.modulate.a = 0.0
	mission_label = _label(Vector2(16, 12), 20)
	status_label = _label(Vector2(16, 0), 16)
	status_label.anchor_top = 1.0
	status_label.anchor_bottom = 1.0
	status_label.offset_left = 212
	status_label.offset_top = -40
	_diff_label = _corner(92, 18, Color.WHITE)
	_diff_label.modulate.a = 0.0
	stats_label = _label(Vector2(0, 128), 14)
	stats_label.anchor_left = 1.0
	stats_label.anchor_right = 1.0
	stats_label.offset_left = -330
	stats_label.visible = false
	speed_label = _label(Vector2(0, 0), 40)
	speed_label.anchor_left = 1.0
	speed_label.anchor_right = 1.0
	speed_label.anchor_top = 1.0
	speed_label.anchor_bottom = 1.0
	speed_label.offset_left = -260
	speed_label.offset_right = -16
	speed_label.offset_top = -76
	speed_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	speed_label.visible = false
	credit_label = _label(Vector2(0, 0), 14)
	credit_label.text = CREDIT
	credit_label.anchor_left = 1.0
	credit_label.anchor_right = 1.0
	credit_label.anchor_top = 1.0
	credit_label.anchor_bottom = 1.0
	credit_label.offset_left = -640
	credit_label.offset_top = -28
	credit_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	credit_label.offset_right = -10
	credit_label.grow_horizontal = Control.GROW_DIRECTION_BEGIN


## Texto a la derecha, arriba.
func _corner(top: float, s: int, col: Color) -> Label:
	var l := _label(Vector2.ZERO, s)
	l.anchor_left = 1.0
	l.anchor_right = 1.0
	l.offset_left = -300
	l.offset_right = -18
	l.offset_top = top
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	l.add_theme_color_override("font_color", col)
	return l


## Saldo y, si cambió, cuánto entró o salió.
func show_money(balance: int, diff := 0) -> void:
	panel.balance = Wallet.text(balance)
	if diff == 0:
		return
	if _diff_tw:
		_diff_tw.kill()
	_diff_label.text = ("+" if diff > 0 else "-") + Wallet.text(diff)
	_diff_label.add_theme_color_override("font_color", Color("9be27a") if diff > 0 else Color("ff7b61"))
	_diff_label.modulate.a = 1.0
	_diff_tw = create_tween()
	_diff_tw.tween_interval(1.8)
	_diff_tw.tween_property(_diff_label, "modulate:a", 0.0, 0.8)


## Funde a negro, hace algo y vuelve.
func fade(between: Callable) -> void:
	if _black == null:
		_black = ColorRect.new()
		_black.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_black.color = Color(0, 0, 0, 0)
		add_child(_black)
		_black.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		move_child(credit_label, -1)
	var tw := create_tween()
	tw.tween_property(_black, "color:a", 1.0, 0.7)
	tw.tween_callback(between)
	tw.tween_interval(0.5)
	tw.tween_property(_black, "color:a", 0.0, 0.8)


## Radar y mapa. El crédito de OpenStreetMap va encima.
func add_map(z: ZoneData, m: MissionRunner) -> void:
	map = GameMap.new()
	add_child(map)
	map.setup(z, m)
	move_child(credit_label, -1)


## Barra: fondo oscuro (hijo 0) y relleno (hijo 1).
func _bar(col: Color) -> Control:
	var box := Control.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(box)
	for i in 2:
		var r := ColorRect.new()
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		r.color = Color(0, 0, 0, 0.6) if i == 0 else col
		r.position = Vector2(-2, -2) if i == 0 else Vector2.ZERO
		r.size = Vector2(BAR_W + 4, 16) if i == 0 else Vector2(BAR_W, 12)
		box.add_child(r)
	return box


## `car_state` negativo = a pie: la segunda barra queda llena (no hay cansancio, por pedido del usuario).
func set_bars(health: float, car_state: float) -> void:
	panel.health = health
	panel.in_car = car_state >= 0.0
	panel.second = car_state if panel.in_car else 1.0


## Con misión queda fijo; sin misión, el último aviso se va solo.
func set_mission(text: String, active: bool, delta: float) -> void:
	if text != mission_label.text or active:
		mission_label.text = text
		_mission_t = MISSION_S
	_mission_t -= delta
	mission_label.modulate.a = clampf(_mission_t, 0.0, 1.0)


## El crédito de OpenStreetMap: unos segundos al empezar a jugar, y siempre en el menú y en el mapa grande.
func show_credit() -> void:
	_credit_t = CREDIT_S


func _process(delta: float) -> void:
	_credit_t -= delta
	credit_label.modulate.a = 1.0 if map and map.opened else clampf(_credit_t, 0.0, 1.0)


## Nombre vacío = ocultar.
func set_target(who: String, ratio: float) -> void:
	_target_box.visible = who != ""
	_target_name.text = who
	_target_fill.size.x = BAR_W * ratio


## Destello rojo al recibir daño.
func flash() -> void:
	_flash.color.a = 0.35
	create_tween().tween_property(_flash, "color:a", 0.0, 0.4)


func show_notice(text: String) -> void:
	if _notice_tw:
		_notice_tw.kill()
	notice_label.text = text
	notice_label.modulate.a = 1.0
	_notice_tw = create_tween()
	_notice_tw.tween_interval(0.7)
	_notice_tw.tween_property(notice_label, "modulate:a", 0.0, 0.35)


## Nombre de la canción arriba al centro, estilo GTA. Vacío = ocultar.
func show_song(title: String) -> void:
	if _song_tw:
		_song_tw.kill()
	song_label.text = title
	song_label.modulate.a = 1.0 if title != "" else 0.0
	if title != "":
		_song_tw = create_tween()
		_song_tw.tween_interval(4.0)
		_song_tw.tween_property(song_label, "modulate:a", 0.0, 0.8)


func _label(pos: Vector2, size: int) -> Label:
	var l := Label.new()
	l.position = pos
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	l.add_theme_constant_override("outline_size", 5)
	add_child(l)
	return l


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_stats"):
		stats_label.visible = not stats_label.visible
