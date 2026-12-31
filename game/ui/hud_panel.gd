class_name HudPanel
extends Control
## Lo fijo de la pantalla: hora con su dibujo y saldo (arriba a la derecha) y las dos barras de abajo del radar.
## Sólo se redibuja cuando cambia algo.

const BAR_X := 52.0
const BAR_W := 141.0
const BAR_H := 11.0
const HEALTH_UP := 54.0            ## del borde de abajo al centro de cada barra
const SECOND_UP := 30.0
const GREEN := Color("8fd05f")
const ORANGE := Color("f2b04a")
const RED := Color("e8583f")
## Los dibujos van en una sola lámina (iconos.dat, un PNG): trazo por trazo eran un tercio de lo que se mandaba a dibujar.
## Se rehacen con bench/iconos.gd.
const ICONS := ["corazon", "corredor", "auto", "medio_sol", "sol", "luna", "manos"]
const ICON := 48.0                 ## lado de cada uno en pantalla
const FINE := 4.0                  ## cuántas veces más grande está en la lámina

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
var _icons: ImageTexture
var _font: Font
var _bold: FontVariation


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var img := Image.new()
	img.load_png_from_buffer(FileAccess.get_file_as_bytes("res://ui/iconos.dat"))
	img.generate_mipmaps()
	_icons = ImageTexture.create_from_image(img)
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_font = ThemeDB.fallback_font
	_bold = FontVariation.new()
	_bold.base_font = _font
	_bold.variation_embolden = 0.45
	resized.connect(queue_redraw)


func _draw() -> void:
	_clock_and_money()
	_bar(size.y - HEALTH_UP, health, GREEN if health > 0.25 else RED)
	_bar(size.y - SECOND_UP, second, ORANGE if second > 0.25 or not in_car else RED)
	_icon("corazon", Vector2(35, size.y - HEALTH_UP))
	_icon("auto" if in_car else "corredor", Vector2(35, size.y - SECOND_UP))


func _clock_and_money() -> void:
	var w := _bold.get_string_size(clock, HORIZONTAL_ALIGNMENT_LEFT, -1, 37).x
	_text(_bold, Vector2(size.x - 18 - w, 49), clock, 37, Color.WHITE, 7)
	_icon(_sky(), Vector2(size.x - 18 - w - 33, 36))
	w = _bold.get_string_size(balance, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x
	var x := size.x - 18 - w
	_text(_font, Vector2(x, 69), "Saldo", 12, Color("62cbff"), 2)
	_text(_bold, Vector2(x, 88), balance, 18, Color.WHITE, 5)
	_icon("manos", Vector2(x - 22, 75.5))


func _text(f: Font, at: Vector2, t: String, s: int, col: Color, edge: int) -> void:
	draw_string_outline(f, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, s, edge, Color(0, 0, 0, 0.75))
	draw_string(f, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, s, col)


func _bar(y: float, k: float, col: Color) -> void:
	var r := Rect2(BAR_X, y - BAR_H * 0.5, BAR_W, BAR_H)
	draw_rect(r.grow(2.0), Color(0, 0, 0, 0.8))
	draw_rect(r, Color(0.16, 0.16, 0.15, 0.9))
	r.size.x *= clampf(k, 0.0, 1.0)
	draw_rect(r, col)


## Medio sol al amanecer y al atardecer, sol entero de día, luna de noche.
func _sky() -> String:
	var h := clock.get_slice(":", 0).to_int() + clock.get_slice(":", 1).to_int() / 60.0
	if (h >= 5.5 and h < 8.0) or (h >= 18.5 and h < 20.5):
		return "medio_sol"
	return "sol" if h >= 8.0 and h < 18.5 else "luna"


func _icon(which: String, c: Vector2) -> void:
	draw_texture_rect_region(_icons, Rect2(c - Vector2.ONE * ICON * 0.5, Vector2.ONE * ICON), Rect2(ICONS.find(which) * ICON * FINE, 0, ICON * FINE, ICON * FINE))
