class_name GameMap
extends Control
## Mapa: radar redondo abajo a la izquierda (gira con la cámara) y, con M, el plano grande con calles y lugares.
## El dibujo es mapa.dat (tools/osm/mapa.py), 1 píxel = 1 m; nombres y lugares vienen en zone.json.

const R := 98.0                     ## radio del radar en píxeles
const SIDES := 48
const KINDS := {
	"comida": [Color("e8743b"), "Comida"], "compras": [Color("4f9be0"), "Compras"], "nafta": [Color("b05fd0"), "Nafta"],
	"servicio": [Color("e05050"), "Servicios"], "deporte": [Color("56b84a"), "Deporte"], "casa": [Color("ffffff"), "Mi casa"],
}
const START := Color("ffd21f")
const GOAL := Color("39e06a")

var zone: ZoneData
var missions: MissionRunner
var pos := Vector2.ZERO
var facing := 0.0                    ## giro del cuerpo
var view := 0.0                      ## giro de la cámara
var speed := 0.0
var parked := Vector2.INF            ## último auto que usó el jugador
var opened := false
var _tex: Texture2D
var _px := 1.15                      ## píxeles por metro del radar
var _big_px := 1.0
var _center := Vector2.ZERO
var _mouse_was := Input.MOUSE_MODE_CAPTURED
var _font: Font


func setup(z: ZoneData, m: MissionRunner) -> void:
	zone = z
	missions = m
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	process_mode = Node.PROCESS_MODE_ALWAYS      # el mapa grande pausa el juego
	_font = ThemeDB.fallback_font
	var path := z.dir + "/mapa.dat"
	var img := Image.new()
	if FileAccess.file_exists(path) and img.load_png_from_buffer(FileAccess.get_file_as_bytes(path)) == OK:
		img.generate_mipmaps()
		_tex = ImageTexture.create_from_image(img)
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


## Llamar cada cuadro.
func follow(body: Node3D, cam_yaw: float, v: float, delta: float) -> void:
	pos = Vector2(body.global_position.x, body.global_position.z)
	facing = body.global_rotation.y
	view = cam_yaw
	speed = v
	_px = lerpf(_px, lerpf(1.15, 0.62, clampf(v / 22.0, 0.0, 1.0)), clampf(delta * 1.5, 0.0, 1.0))
	queue_redraw()


func toggle() -> void:
	if _tex == null:
		return
	opened = not opened
	get_tree().paused = opened
	if opened:
		_mouse_was = Input.mouse_mode
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		_center = pos
		_big_px = 1.0
	else:
		Input.mouse_mode = _mouse_was
	queue_redraw()


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("map") or (opened and event.is_action_pressed("toggle_mouse")):
		toggle()
		get_viewport().set_input_as_handled()
		return
	if not opened:
		return
	if event is InputEventMouseMotion and (event as InputEventMouseMotion).button_mask != 0:
		_center -= (event as InputEventMouseMotion).relative / _big_px
	elif event is InputEventMouseButton and event.is_pressed():
		var b := event as InputEventMouseButton
		var k := 1.2 if b.button_index == MOUSE_BUTTON_WHEEL_UP else (1.0 / 1.2 if b.button_index == MOUSE_BUTTON_WHEEL_DOWN else 1.0)
		if k != 1.0:
			var under := _center + (b.position - size * 0.5) / _big_px
			_big_px = clampf(_big_px * k, 0.35, 4.0)
			_center = under - (b.position - size * 0.5) / _big_px
	var box := _box()
	_center = _center.clamp(box.position, box.end)
	queue_redraw()
	if event is InputEventMouse:
		get_viewport().set_input_as_handled()


func _box() -> Rect2:
	var b := zone.light_box
	return Rect2(float(b["x"]), float(b["z"]), float(b["w"]), float(b["h"]))


func _draw() -> void:
	if _tex == null:
		return
	if opened:
		_draw_big()
	else:
		_draw_radar()


func _draw_radar() -> void:
	var c := Vector2(18.0 + R, size.y - 128.0 - R)
	draw_circle(c, R + 5.0, Color(0, 0, 0, 0.75), true, -1.0, true)
	var box := _box()
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	for i in SIDES:
		var v := Vector2.from_angle(TAU * i / SIDES) * R
		pts.append(c + v)
		uvs.append((pos + v.rotated(-view) / _px - box.position) / box.size)
	draw_colored_polygon(pts, Color(1, 1, 1, 0.94), uvs, _tex)
	for p: Array in zone.places:
		var s := _on_radar(Vector2(float(p[1]), float(p[2])))
		if s.length() < R - 6.0:
			_place(c + s, str(p[3]), 5.0)
	if parked != Vector2.INF and parked.distance_to(pos) > 6.0:
		var s := _on_radar(parked).limit_length(R - 4.0)
		draw_rect(Rect2(c + s - Vector2(5, 5), Vector2(10, 10)), Color.BLACK)
		draw_rect(Rect2(c + s - Vector2(3.5, 3.5), Vector2(7, 7)), Color.WHITE)
	for m: Array in _marks():
		_diamond(c + _on_radar(m[0]).limit_length(R - 2.0), 7.0, m[1])
	_arrow(c, view - facing, 9.0)
	draw_arc(c, R + 2.0, 0.0, TAU, 64, Color(0.05, 0.05, 0.05), 5.0, true)
	var n := c + Vector2.UP.rotated(view) * (R + 2.0)
	draw_circle(n, 9.0, Color.BLACK, true, -1.0, true)
	draw_string(_font, n + Vector2(-12, 5), "N", HORIZONTAL_ALIGNMENT_CENTER, 24, 14, Color.WHITE)


func _on_radar(p: Vector2) -> Vector2:
	return (p - pos).rotated(view) * _px


## [lugar, color] de lo que marca la misión.
func _marks() -> Array:
	if missions.active:
		return [[missions.active.target_xz, GOAL]]
	return missions.missions.map(func(m: MissionDef) -> Array: return [m.start_xz, START])


func _place(at: Vector2, kind: String, r: float) -> void:
	draw_circle(at, r + 1.5, Color(0, 0, 0, 0.85), true, -1.0, true)
	draw_circle(at, r, KINDS[kind][0] if KINDS.has(kind) else Color.GRAY, true, -1.0, true)


func _diamond(at: Vector2, r: float, col: Color) -> void:
	for k: Array in [[r + 2.5, Color.BLACK], [r, col]]:
		var q: float = k[0]
		draw_colored_polygon(PackedVector2Array([at + Vector2(0, -q), at + Vector2(q, 0), at + Vector2(0, q), at + Vector2(-q, 0)]), k[1])


## Flecha del jugador; `turn` = giro horario respecto de "arriba".
func _arrow(at: Vector2, turn: float, r: float) -> void:
	for k: Array in [[r + 3.0, Color.BLACK], [r, Color.WHITE]]:
		var q: float = k[0]
		var a := PackedVector2Array()
		for v: Vector2 in [Vector2(0, -1), Vector2(0.75, 0.85), Vector2(0, 0.45), Vector2(-0.75, 0.85)]:
			a.append(at + (v * q).rotated(turn))
		draw_colored_polygon(a, k[1])


func _draw_big() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("59663f"))
	var box := _box()
	draw_texture_rect(_tex, Rect2(_to_big(box.position), box.size * _big_px), false)
	var taken: Array[Rect2] = []
	for p: Array in zone.places:
		var s := _to_big(Vector2(float(p[1]), float(p[2])))
		if not Rect2(Vector2.ZERO, size).has_point(s):
			continue
		_place(s, str(p[3]), 7.0)
		var w := _font.get_string_size(str(p[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x
		for at: Vector2 in [s + Vector2(12, 5), s + Vector2(-12 - w, 5), s + Vector2(-w * 0.5, 24), s + Vector2(-w * 0.5, -13)]:
			var r := Rect2(at - Vector2(3, 15), Vector2(w + 6, 20))
			if taken.any(func(q: Rect2) -> bool: return q.intersects(r)):
				continue
			taken.append(r)
			_text(at, str(p[0]), 15, Color.WHITE)
			break
	for st: Array in zone.streets:
		var w := _font.get_string_size(str(st[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
		var s := _to_big(Vector2(float(st[1]), float(st[2])))
		if float(st[4]) * _big_px < w * 1.15 or not Rect2(Vector2.ZERO, size).has_point(s):
			continue
		var a := float(st[3])
		var half := Vector2(absf(cos(a)) * w + absf(sin(a)) * 15.0, absf(sin(a)) * w + absf(cos(a)) * 15.0) * 0.5
		var r := Rect2(s - half, half * 2.0)
		if taken.any(func(q: Rect2) -> bool: return q.intersects(r)):
			continue
		taken.append(r)
		draw_set_transform(s, a)
		_text(Vector2(-w * 0.5, 5), str(st[0]), 13, Color("f0e6c8"))
		draw_set_transform(Vector2.ZERO)
	if parked != Vector2.INF and parked.distance_to(pos) > 6.0:
		draw_rect(Rect2(_to_big(parked) - Vector2(6, 6), Vector2(12, 12)), Color.BLACK)
		draw_rect(Rect2(_to_big(parked) - Vector2(4, 4), Vector2(8, 8)), Color.WHITE)
	for m: Array in _marks():
		_diamond(_to_big(m[0]), 9.0, m[1])
	_arrow(_to_big(pos), -facing, 13.0)
	# referencias
	var x := 24.0
	draw_rect(Rect2(0, 0, size.x, 44), Color(0, 0, 0, 0.72))
	for k: String in KINDS:
		_place(Vector2(x, 22), k, 7.0)
		x = _legend(x, KINDS[k][1])
	_diamond(Vector2(x, 22), 7.0, START)
	x = _legend(x, "Misión")
	draw_rect(Rect2(x - 6, 16, 12, 12), Color.WHITE)
	x = _legend(x, "Tu auto")
	draw_string(_font, Vector2(size.x - 420, 28), "Rueda: acercar · Arrastrar: mover · M: cerrar", HORIZONTAL_ALIGNMENT_RIGHT, 400, 16, Color.WHITE)


func _legend(x: float, text: String) -> float:
	draw_string(_font, Vector2(x + 13, 28), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color.WHITE)
	return x + 36.0 + _font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x


func _to_big(p: Vector2) -> Vector2:
	return (p - _center) * _big_px + size * 0.5


func _text(at: Vector2, text: String, s: int, col: Color) -> void:
	draw_string_outline(_font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, s, 5, Color(0, 0, 0, 0.9))
	draw_string(_font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, s, col)
