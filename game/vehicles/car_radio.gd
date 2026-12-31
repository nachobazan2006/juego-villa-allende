class_name CarRadio
extends Node
## Radio del auto. Las canciones salen de SongBox; sin carpeta o sin canciones no hay radio y el juego sigue igual.

signal song_changed(title: String)

const VOLUME_DB := -9.0

var muted := false
var title := ""
var _on := false
var _car: Node
var _box := SongBox.new()
var _player: AudioStreamPlayer
var _fade: Tween
var _want := false          ## arrancar apenas haya una lista


func _ready() -> void:
	_player = AudioStreamPlayer.new()
	add_child(_player)
	_player.finished.connect(next)
	add_child(_box)
	_box.arrived.connect(_try_start)
	_box.fetch()


func has_songs() -> bool:
	return _box.has_songs()


func sounding() -> bool:
	return _on and not muted and _player.playing


## Al subir arranca (otro auto = otra canción; el mismo = sigue donde quedó); al bajar se corta suave.
func set_on(on: bool, car: Node) -> void:
	if not has_songs() or on == _on:
		return
	_on = on
	if on:
		var same := car == _car and _player.stream != null
		_car = car
		if same:
			_apply()
			song_changed.emit(title)
		else:
			next()
	else:
		_apply()


func next() -> void:
	if not has_songs():
		return
	_want = true
	_try_start()


func toggle() -> void:
	muted = not muted
	_apply()


func _apply() -> void:
	if _fade:
		_fade.kill()
	if _on and not muted:
		_player.stream_paused = false
		_player.volume_db = VOLUME_DB
	elif _player.playing:
		_fade = create_tween()
		_fade.tween_property(_player, "volume_db", -50.0, 0.4)
		_fade.tween_callback(func() -> void: _player.stream_paused = true)


func _try_start() -> void:
	if not _want:
		return
	var s := _box.take()
	if s == null:
		return
	_want = false
	_player.stream_paused = false
	_player.stream = s
	title = clean_title(_box.path)
	_player.volume_db = VOLUME_DB
	_player.play()
	if not _on or muted:
		_player.stream_paused = true
	if _on:
		song_changed.emit(title)


## "OMAR COURTZ (((ousi))) - KOKO (Visualizer).mp3" → "OMAR COURTZ - KOKO"
static func clean_title(path: String) -> String:
	var t := path.get_file().get_basename()
	for r: Array in [["[\\(\\[]+[^\\)\\]]*[\\)\\]]+", " "], ["\\s*｜\\s*", " - "], ["❌", ","], ["⧸+", "-"], ["＊", "*"], ["#\\p{L}+", " "],
			["[^\\x{20}-\\x{24F}]", ""], [" - R\\.H\\.L\\.M 2", ""], [" , (?:Official video|Prod.*)$", ""], ["\\s+Prod \\S+$", ""], ["\\s+,", ","], ["\\s{2,}", " "]]:
		var re := RegEx.create_from_string(str(r[0]))
		t = re.sub(t, str(r[1]), true)
	return t.strip_edges()
