class_name HudPanel
extends Control
## Lo fijo de la pantalla: hora con su dibujo y saldo (arriba a la derecha) y las dos barras de abajo del radar.
## Todo dibujado por código. Sólo se redibuja cuando cambia algo.

const BAR_X := 52.0
const BAR_W := 141.0
const BAR_H := 11.0
const HEALTH_UP := 54.0            ## del borde de abajo al centro de cada barra
const SECOND_UP := 30.0
const GREEN := Color("8fd05f")
const ORANGE := Color("f2b04a")
const RED := Color("e8583f")
const SUN := Color("f7b53c")
const MOON := Color("dfe6ff")
const BLUE := Color("1fa3e6")

var clock := "":
	set(v):
		if v != clock:
			clock = v
			queue_redraw()
var balance := "":
	set(v):
		if v != balance:
			balance = v
			queue_redraw()
var health := 1.0:
	set(v):
		if absf(v - health) > 0.002 or (v != health and (v <= 0.0 or v >= 1.0)):
			health = v
			queue_redraw()
var second := 1.0:                 ## a pie, siempre llena; estado del auto manejando
	set(v):
		if absf(v - second) > 0.002 or (v != second and (v <= 0.0 or v >= 1.0)):
			second = v
			queue_redraw()
var in_car := false:
	set(v):
		if v != in_car:
			in_car = v
			queue_redraw()
var _font: Font
var _bold: FontVariation


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_font = ThemeDB.fallback_font
	_bold = FontVariation.new()
	_bold.base_font = _font
	_bold.variation_embolden = 0.45
	resized.connect(queue_redraw)


func _draw() -> void:
	_clock_and_money()
	_bar(size.y - HEALTH_UP, health, GREEN if health > 0.25 else RED)
	_bar(size.y - SECOND_UP, second, ORANGE if second > 0.25 or not in_car else RED)
	_heart(Vector2(35, size.y - HEALTH_UP))
	if in_car:
		_car(Vector2(35, size.y - SECOND_UP))
	else:
		_runner(Vector2(35, size.y - SECOND_UP))


func _clock_and_money() -> void:
	var w := _bold.get_string_size(clock, HORIZONTAL_ALIGNMENT_LEFT, -1, 37).x
	_text(_bold, Vector2(size.x - 18 - w, 49), clock, 37, Color.WHITE, 7)
	_sky_icon(Vector2(size.x - 18 - w - 33, 36))
	w = _bold.get_string_size(balance, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x
	var x := size.x - 18 - w
	_text(_font, Vector2(x, 69), "Saldo", 12, Color("62cbff"), 2)
	_text(_bold, Vector2(x, 88), balance, 18, Color.WHITE, 5)
	_hands(Vector2(x - 22, 75.5))


func _text(f: Font, at: Vector2, t: String, s: int, col: Color, edge: int) -> void:
	draw_string_outline(f, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, s, edge, Color(0, 0, 0, 0.75))
	draw_string(f, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, s, col)


func _bar(y: float, k: float, col: Color) -> void:
	var r := Rect2(BAR_X, y - BAR_H * 0.5, BAR_W, BAR_H)
	draw_rect(r.grow(2.0), Color(0, 0, 0, 0.8))
	draw_rect(r, Color(0.16, 0.16, 0.15, 0.9))
	r.size.x *= clampf(k, 0.0, 1.0)
	draw_rect(r, col)


## Línea con borde negro.
func _line(pts: PackedVector2Array, w: float, col: Color) -> void:
	draw_polyline(pts, col, w, true)
	for p in pts:
		draw_circle(p, w * 0.5, col, true, -1.0, true)


func _heart(c: Vector2) -> void:
	for k: Array in [[9.6, Color(0, 0, 0, 0.8)], [7.4, Color.WHITE]]:
		var pts := PackedVector2Array()
		for i in 28:
			var t := TAU * i / 28.0
			pts.append(c + Vector2(16.0 * pow(sin(t), 3.0), -(13.0 * cos(t) - 5.0 * cos(2.0 * t) - 2.0 * cos(3.0 * t) - cos(4.0 * t)) - 1.5) / 16.0 * float(k[0]))
		draw_colored_polygon(pts, k[1])


func _runner(c: Vector2) -> void:
	for k: Array in [[2.4, Color(0, 0, 0, 0.8)], [0.0, ORANGE]]:
		var g: float = k[0]
		var col: Color = k[1]
		draw_circle(c + Vector2(3.4, -7.0), 2.0 + g * 0.5, col, true, -1.0, true)
		_line(PackedVector2Array([c + Vector2(1.6, -3.4), c + Vector2(-0.6, 1.4)]), 3.4 + g, col)                        # tronco
		_line(PackedVector2Array([c + Vector2(1.4, -3.6), c + Vector2(4.0, -0.6), c + Vector2(7.0, -1.8)]), 1.8 + g, col)      # brazo de adelante
		_line(PackedVector2Array([c + Vector2(1.0, -3.8), c + Vector2(-3.6, -4.0), c + Vector2(-5.4, -1.2)]), 1.8 + g, col)    # brazo de atrás
		_line(PackedVector2Array([c + Vector2(-0.4, 1.6), c + Vector2(3.4, 3.6), c + Vector2(2.4, 8.0)]), 2.1 + g, col)        # pierna de adelante
		_line(PackedVector2Array([c + Vector2(-0.8, 1.6), c + Vector2(-3.0, 5.0), c + Vector2(-7.4, 5.2)]), 2.1 + g, col)      # pierna de atrás


func _car(c: Vector2) -> void:
	for k: Array in [[1.4, Color(0, 0, 0, 0.8)], [0.0, ORANGE]]:
		var g: float = k[0]
		draw_rect(Rect2(c + Vector2(-8, -2), Vector2(16, 6)).grow(g), k[1])
		draw_colored_polygon(PackedVector2Array([c + Vector2(-5.5 - g, -1.5), c + Vector2(-3.5 - g, -6.5 - g), c + Vector2(3.5 + g, -6.5 - g), c + Vector2(5.5 + g, -1.5)]), k[1])
		for x: float in [-4.6, 4.6]:
			draw_circle(c + Vector2(x, 4.4), 2.4 + g, k[1], true, -1.0, true)
	for x: float in [-4.6, 4.6]:
		draw_circle(c + Vector2(x, 4.4), 1.1, Color.BLACK, true, -1.0, true)


## Medio sol al amanecer y al atardecer, sol entero de día, luna de noche.
func _sky_icon(c: Vector2) -> void:
	var h := clock.get_slice(":", 0).to_int() + clock.get_slice(":", 1).to_int() / 60.0
	var low := (h >= 5.5 and h < 8.0) or (h >= 18.5 and h < 20.5)
	var up := h >= 8.0 and h < 18.5
	for k: Array in [[3.0, Color(0, 0, 0, 0.55)], [0.0, SUN if low or up else MOON]]:
		var g: float = k[0]
		var col: Color = k[1]
		if low:
			var o := c + Vector2(0, 10)
			_line(PackedVector2Array([o + Vector2(-20, 0), o + Vector2(20, 0)]), 2.4 + g, col)
			draw_arc(o, 10.0, PI, TAU, 24, col, 2.4 + g, true)
			for i in 5:
				var v := Vector2.from_angle(PI + PI * (i + 0.5) / 5.0)
				_line(PackedVector2Array([o + v * 14.5, o + v * 19.5]), 2.4 + g, col)
		elif up:
			draw_arc(c, 7.0, 0.0, TAU, 28, col, 2.4 + g, true)
			for i in 8:
				var v := Vector2.from_angle(TAU * i / 8.0)
				_line(PackedVector2Array([c + v * 11.5, c + v * 16.0]), 2.4 + g, col)
		else:
			var pts := PackedVector2Array()
			for i in 17:
				pts.append(c + Vector2.from_angle(lerpf(-1.9, 2.8, i / 16.0)) * 11.5)
			for i in range(1, 12):
				pts.append(c + Vector2(-5.0, -4.2) + Vector2.from_angle(lerpf(2.25, -1.35, i / 12.0)) * 8.6)
			pts.append(pts[0])
			draw_polyline(pts, col, 2.4 + g, true)


## Apretón de manos en un óvalo celeste.
func _hands(c: Vector2) -> void:
	for k: Array in [[1.5, Color(0, 0, 0, 0.6)], [0.0, BLUE]]:
		draw_set_transform(c, 0.0, Vector2(1.0, 0.71))
		draw_circle(Vector2.ZERO, 17.0 + float(k[0]), k[1], true, -1.0, true)
	draw_set_transform(Vector2.ZERO)
	var w := Color.WHITE
	# antebrazos, palmas y el pulgar que cruza
	draw_colored_polygon(PackedVector2Array([c + Vector2(-15.6, -4.2), c + Vector2(-8.0, -5.6), c + Vector2(-1.0, -4.6), c + Vector2(4.0, -5.8), c + Vector2(9.0, -5.4), c + Vector2(15.6, -4.2),
		c + Vector2(15.8, 1.4), c + Vector2(10.0, 2.4), c + Vector2(6.6, 5.6), c + Vector2(2.0, 8.0), c + Vector2(-2.0, 7.4), c + Vector2(-8.0, 3.4), c + Vector2(-15.8, 1.4)]), w)
	_line(PackedVector2Array([c + Vector2(4.0, -4.2), c + Vector2(-1.6, -1.4), c + Vector2(-3.0, 0.6), c + Vector2(0.4, 0.8), c + Vector2(3.4, -1.0), c + Vector2(9.6, 2.6)]), 1.0, BLUE)
	for q: Array in [[Vector2(-4.4, 5.4), Vector2(-2.6, 3.4)], [Vector2(-0.8, 7.2), Vector2(0.8, 5.0)], [Vector2(3.4, 6.8), Vector2(1.8, 4.2)], [Vector2(6.4, 5.2), Vector2(4.0, 2.4)]]:
		_line(PackedVector2Array([c + q[0], c + q[1]]), 1.0, BLUE)
