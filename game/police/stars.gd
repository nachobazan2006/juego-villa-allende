class_name Stars
extends Control
## Tres estrellas de búsqueda debajo del saldo. Titilan cuando la policía te perdió de vista.

var level := 0:
	set(v):
		level = v
		visible = v > 0
		queue_redraw()
var lost := 0.0:
	set(v):
		if (v > 0.0) != (lost > 0.0):
			modulate.a = 1.0
		lost = v


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	resized.connect(queue_redraw)
	visible = false


func _process(_d: float) -> void:
	if visible and lost > 0.0:
		modulate.a = 0.35 + 0.65 * absf(sin(Time.get_ticks_msec() * 0.005))


func _draw() -> void:
	for i in 3:
		var pts := PackedVector2Array()
		for k in 10:
			pts.append(Vector2(size.x - 32 - 31 * i, 116) + Vector2.UP.rotated(TAU * k / 10.0) * (13.0 if k % 2 == 0 else 5.6))
		draw_colored_polygon(pts, Color("ffd23c") if i < level else Color(0, 0, 0, 0.45))
		pts.append(pts[0])
		draw_polyline(pts, Color(0, 0, 0, 0.85), 2.0, true)
