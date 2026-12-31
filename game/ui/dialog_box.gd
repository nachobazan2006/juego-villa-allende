class_name DialogBox
extends PanelContainer
## Conversaciones: nombre, texto que aparece de a poco y hasta tres respuestas (W/S y E). Con open() espera la E; con
## shout() pasa solo y no frena a nadie. Los textos están en res://dialogs/<archivo>.json; el formato, en dialogs/LEEME.md.

signal line_shown(line: Dictionary)

const SHOUT_S := 3.2
const PER_S := 45.0           ## letras por segundo
const MAX_OPTIONS := 3

var judge := Callable()       ## func(condiciones: Dictionary) -> bool
var act := Callable()         ## func(efectos: Dictionary)
var _file := ""
var _name: Label
var _text: Label
var _hint: Label
var _options: Array[Label] = []
var _lines: Array = []
var _i := 0
var _choices: Array = []      ## respuestas de la línea actual
var _pick := 0
var _done := Callable()
var _modal := false
var _t := 0.0
var _shown := 0.0


## Las líneas de una parte; las que son [quién, qué dice] se pasan a diccionario.
static func load_part(file: String, part: String) -> Array:
	if part == "":
		return []
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://dialogs/%s.json" % file))
	if not d is Dictionary or not (d as Dictionary).has(part):
		push_error("Falta el diálogo %s/%s" % [file, part])
		return []
	return (d[part] as Array).map(func(l: Variant) -> Dictionary:
		return l if l is Dictionary else {"quien": l[0], "texto": l[1]})


## {picada_premio} -> $20.000
static func fill(text: String) -> String:
	var a := text.find("{")
	while a >= 0:
		var b := text.find("}", a)
		if b < 0:
			break
		text = text.substr(0, a) + Wallet.text(Wallet.price(text.substr(a + 1, b - a - 1))) + text.substr(b + 1)
		a = text.find("{")
	return text


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var st := StyleBoxFlat.new()
	st.bg_color = Color(0.04, 0.04, 0.05, 0.82)
	st.set_corner_radius_all(6)
	st.set_content_margin_all(16)
	add_theme_stylebox_override("panel", st)
	anchor_left = 0.5
	anchor_right = 0.5
	anchor_top = 1.0
	anchor_bottom = 1.0
	offset_left = -330
	offset_right = 330
	offset_top = -190
	offset_bottom = -70
	grow_vertical = Control.GROW_DIRECTION_BEGIN
	var box := VBoxContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(box)
	_name = _label(box, 19, Color("ffd21f"))
	_text = _label(box, 22, Color.WHITE)
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.visible_characters_behavior = TextServer.VC_CHARS_AFTER_SHAPING     # el renglón no salta al completarse
	for i in MAX_OPTIONS:
		_options.append(_label(box, 20, Color.WHITE))
	_hint = _label(box, 14, Color(0.75, 0.75, 0.75))
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	visible = false


func _label(box: Node, s: int, col: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", s)
	l.add_theme_color_override("font_color", col)
	box.add_child(l)
	return l


## ¿Está esperando la E?
func waiting() -> bool:
	return visible and _modal


func typing() -> bool:
	return visible and _shown < _text.text.length()


## ¿Hay respuestas para elegir?
func choosing() -> bool:
	return waiting() and not _choices.is_empty() and not typing()


func open(file: String, part: String, done: Callable) -> void:
	_start(file, part, true, done)


func shout(file: String, part: String) -> void:
	if not waiting() and part != "":
		_start(file, part, false, Callable())


func _start(file: String, part: String, modal: bool, done: Callable) -> void:
	_file = file
	_lines = load_part(file, part)
	_modal = modal
	_done = done
	_i = -1
	visible = true
	_next()


func _ok(d: Dictionary) -> bool:
	return not d.has("si") or not judge.is_valid() or judge.call(d["si"])


## Pasa a la próxima línea que cumpla sus condiciones.
func _next() -> void:
	_i += 1
	while _i < _lines.size() and not _ok(_lines[_i]):
		_i += 1
	if _i >= _lines.size():
		_end()
		return
	var l: Dictionary = _lines[_i]
	_t = SHOUT_S
	_shown = 0.0
	_pick = 0
	_choices = (l.get("opciones", []) as Array).filter(_ok).slice(0, MAX_OPTIONS) if _modal else []
	_name.text = str(l.get("quien", ""))
	_text.text = fill(str(l.get("texto", "")))
	_text.visible_characters = 0
	_paint()
	line_shown.emit(l)


func _paint() -> void:
	var ready_to_pick := choosing()
	for i in MAX_OPTIONS:
		_options[i].visible = ready_to_pick and i < _choices.size()
		if _options[i].visible:
			_options[i].text = ("›  " if i == _pick else "    ") + fill(str(_choices[i]["texto"]))
			_options[i].add_theme_color_override("font_color", Color("ffd21f") if i == _pick else Color(0.8, 0.8, 0.8))
	_hint.visible = _modal
	_hint.text = "W/S: elegir · E: contestar" if ready_to_pick else "E: seguir"


func move(step: int) -> void:
	if choosing():
		_pick = wrapi(_pick + step, 0, _choices.size())
		_paint()


## La E: completa el texto, contesta o pasa a lo que sigue.
func advance() -> void:
	if typing():
		_shown = _text.text.length()
		_text.visible_characters = -1
		_paint()
		return
	var l: Dictionary = _lines[_i]
	if not _do(l):
		return
	var to: Dictionary = l
	if not _choices.is_empty():
		to = _choices[_pick]
		if not _do(to):
			return
	if to.has("ir"):
		_lines = load_part(_file, str(to["ir"]))
		_i = -1
	_next()


## Aplica los efectos. false = la conversación se cortó por eso.
func _do(d: Dictionary) -> bool:
	if d.has("efecto") and act.is_valid():
		act.call(d["efecto"])
	return visible


func _end() -> void:
	visible = false
	var f := _done
	_done = Callable()
	if f.is_valid():
		f.call()


## Corta sin avisar (la misión se canceló).
func close() -> void:
	_done = Callable()
	visible = false


func _process(delta: float) -> void:
	if not visible:
		return
	if typing():
		_shown += PER_S * delta
		_text.visible_characters = int(_shown) if typing() else -1
		if not typing():
			_paint()
	elif not _modal:
		_t -= delta
		if _t <= 0.0:
			advance()
