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


func _ready() -> void:
	layer = 10
	mission_label = _label(Vector2(16, 12), 20)
	status_label = _label(Vector2(16, 0), 16)
	status_label.anchor_top = 1.0
	status_label.anchor_bottom = 1.0
	status_label.offset_top = -64
	stats_label = _label(Vector2(0, 12), 14)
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
