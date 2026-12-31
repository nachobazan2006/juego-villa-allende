class_name Barks
extends CanvasLayer
## Frases sueltas de los vecinos, en un globito sobre la cabeza. Los textos están en res://dialogs/frases.json, por motivo.

const MAX := 2                ## globitos a la vez
const REMEMBER := 5           ## no repite las últimas
const SEE_M := 26.0
const PAUSE := {"choque": 2.5, "bocina": 2.5, "empujon": 3.0, "pelea": 5.0, "pasar": 25.0}

var people: Pedestrians
var cam: Camera3D
var last := ""                ## la última que se dijo (para las pruebas)
var _phrases: Dictionary = {}
var _recent: Array[String] = []
var _cool: Dictionary = {}
var _live: Array[Array] = []  ## [globito, quién habla, segundos que le quedan]


func setup(folk: Pedestrians, camera: Camera3D) -> void:
	people = folk
	cam = camera
	layer = 9
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://dialogs/frases.json"))
	if d is Dictionary:
		_phrases = d


func count() -> int:
	return _live.size()


## Habla el vecino más cercano a `at`. `skip` = el que no (a quien le están pegando, por ejemplo).
func near(kind: String, at: Vector3, radius: float, skip: Node3D = null) -> bool:
	if people == null:
		return false
	var best: Pedestrian = null
	var bd := radius
	for p: Pedestrian in people.get_children():
		var d := p.global_position.distance_to(at)
		if p != skip and d < bd and not p.is_down():
			best = p
			bd = d
	return say(kind, best) if best else false


func say(kind: String, who: Node3D) -> bool:
	if _live.size() >= MAX or float(_cool.get(kind, 0.0)) > 0.0 or _live.any(func(b: Array) -> bool: return b[1] == who):
		return false
	var all: Array = _phrases.get(kind, [])
	var fresh := all.filter(func(l: Variant) -> bool: return not _words(l) in _recent)
	if fresh.is_empty():
		return false
	last = _words(fresh.pick_random())
	_recent.append(last)
	if _recent.size() > REMEMBER:
		_recent.pop_front()
	_cool[kind] = PAUSE.get(kind, 3.0)
	_live.append([_bubble(last), who, 1.8 + last.length() * 0.045])
	_follow()
	return true


## Una frase es un texto o {"texto": ..., "voz": ...}.
func _words(l: Variant) -> String:
	return str(l["texto"]) if l is Dictionary else str(l)


func _bubble(text: String) -> PanelContainer:
	var p := PanelContainer.new()
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var st := StyleBoxFlat.new()
	st.bg_color = Color(1.0, 1.0, 0.97, 0.94)
	st.set_corner_radius_all(9)
	st.content_margin_left = 10
	st.content_margin_right = 10
	st.content_margin_top = 4
	st.content_margin_bottom = 5
	p.add_theme_stylebox_override("panel", st)
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", 17)
	l.add_theme_color_override("font_color", Color(0.1, 0.1, 0.12))
	p.add_child(l)
	add_child(p)
	return p


func _process(delta: float) -> void:
	for k: String in _cool:
		_cool[k] = maxf(0.0, _cool[k] - delta)
	for b in _live.duplicate():
		b[2] -= delta
		if b[2] <= 0.0 or not is_instance_valid(b[1]):
			b[0].queue_free()
			_live.erase(b)
	_follow()


func _follow() -> void:
	for b in _live:
		var box: PanelContainer = b[0]
		if not is_instance_valid(b[1]):
			continue
		var head: Vector3 = (b[1] as Node3D).global_position + Vector3.UP * 2.0
		box.visible = cam != null and not cam.is_position_behind(head) and cam.global_position.distance_to(head) < SEE_M
		if box.visible:
			var room := box.get_viewport_rect().size
			var at := cam.unproject_position(head) - Vector2(box.size.x * 0.5, box.size.y)
			box.position = at.clamp(Vector2(8, 8), room - box.size - Vector2(8, 8))
