extends SceneTree
## Dibuja los iconos de la pantalla y los guarda en ui/iconos.dat (PNG). Necesita ventana, no anda con --headless:
##   godot --path game --script res://bench/iconos.gd

class Lamina extends Control:
	const ORANGE := HudPanel.ORANGE
	const SUN := Color("f7b53c")
	const MOON := Color("dfe6ff")
	const BLUE := Color("1fa3e6")

	func _draw() -> void:
		for i in HudPanel.ICONS.size():
			var c := Vector2((i + 0.5) * HudPanel.ICON, HudPanel.ICON * 0.5)
			match HudPanel.ICONS[i]:
				"corazon": _heart(c)
				"corredor": _runner(c)
				"auto": _car(c)
				"medio_sol": _sky_icon(c, true, false)
				"sol": _sky_icon(c, false, true)
				"luna": _sky_icon(c, false, false)
				"manos": _hands(c)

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


	func _sky_icon(c: Vector2, low: bool, up: bool) -> void:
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


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var view := SubViewport.new()
	view.size = Vector2i(int(HudPanel.ICON * HudPanel.ICONS.size() * HudPanel.FINE), int(HudPanel.ICON * HudPanel.FINE))
	view.size_2d_override = Vector2i(int(HudPanel.ICON * HudPanel.ICONS.size()), int(HudPanel.ICON))
	view.size_2d_override_stretch = true
	view.transparent_bg = true
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	view.add_child(Lamina.new())
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	var img := view.get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	for y in img.get_height():             # sale con el color ya multiplicado por la transparencia: se deshace
		for x in img.get_width():
			var c := img.get_pixel(x, y)
			if c.a > 0.0:
				img.set_pixel(x, y, Color(minf(c.r / c.a, 1.0), minf(c.g / c.a, 1.0), minf(c.b / c.a, 1.0), c.a))
	var f := FileAccess.open("res://ui/iconos.dat", FileAccess.WRITE)
	f.store_buffer(img.save_png_to_buffer())
	f.close()
	quit(0)
