class_name Hud
extends CanvasLayer
## HUD: misión (arriba izq.), estado y ayuda (abajo izq.), métricas F3 (arriba der.)
## y crédito de OpenStreetMap SIEMPRE visible (abajo der.).

const CREDIT := "© OpenStreetMap contributors — openstreetmap.org/copyright · Medidas: IDECOR / CONAE"

var mission_label: Label
var status_label: Label
var stats_label: Label
var credit_label: Label
var speed_label: Label  ## velocímetro grande (sólo manejando)
var distance_label: Label  ## distancia recorrida
var ko_label: Label
var map: GameMap         ## radar y mapa grande (null si la zona no tiene plano)
var clock_label: Label  ## hora del juego, arriba a la derecha
var song_label: Label  ## canción de la radio, unos segundos al cambiar
var _song_tw: Tween
var _health_fill: ColorRect
var _car_box: Control
var _target_box: Control
var _target_fill: ColorRect
var _target_name: Label
var _flash: ColorRect

const BAR_W := 220.0


func _ready() -> void:
	layer = 10
	_flash = ColorRect.new()
	_flash.color = Color(0.7, 0.05, 0.02, 0.0)
	_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_flash)
	_flash.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	# vida propia: abajo a la izquierda, arriba de la ayuda
	var own := _bar(Color(0.35, 0.75, 0.35))
	own.anchor_top = 1.0
	own.anchor_bottom = 1.0
	own.offset_left = 16
	own.offset_top = -90
	_health_fill = own.get_child(1)
	# estado del auto: arriba de la vida, sólo manejando
	_car_box = _bar(Color(0.8, 0.65, 0.25))
	_car_box.anchor_top = 1.0
	_car_box.anchor_bottom = 1.0
	_car_box.offset_left = 16
	_car_box.offset_top = -114
	_car_box.visible = false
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
	status_label.offset_top = -64
	clock_label = _label(Vector2.ZERO, 38)
	clock_label.anchor_left = 1.0
	clock_label.anchor_right = 1.0
	clock_label.offset_left = -200
	clock_label.offset_right = -18
	clock_label.offset_top = 8
	clock_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	clock_label.add_theme_constant_override("outline_size", 9)
	stats_label = _label(Vector2(0, 66), 14)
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
	speed_label.offset_top = -96
	speed_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	speed_label.visible = false
	distance_label = _label(Vector2(0, 0), 16)
	distance_label.anchor_left = 1.0
	distance_label.anchor_right = 1.0
	distance_label.anchor_top = 1.0
	distance_label.anchor_bottom = 1.0
	distance_label.offset_left = -260
	distance_label.offset_right = -16
	distance_label.offset_top = -50
	distance_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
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


## Radar y mapa. El crédito de OpenStreetMap queda siempre encima.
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


func set_health(ratio: float) -> void:
	_health_fill.size.x = BAR_W * ratio


## Negativo = a pie, no se muestra.
func set_car(ratio: float) -> void:
	_car_box.visible = ratio >= 0.0
	(_car_box.get_child(1) as ColorRect).size.x = BAR_W * maxf(ratio, 0.0)


## Nombre vacío = ocultar.
func set_target(who: String, ratio: float) -> void:
	_target_box.visible = who != ""
	_target_name.text = who
	_target_fill.size.x = BAR_W * ratio


## Destello rojo al recibir daño.
func flash() -> void:
	_flash.color.a = 0.35
	create_tween().tween_property(_flash, "color:a", 0.0, 0.4)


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
