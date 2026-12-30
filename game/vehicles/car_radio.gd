class_name CarRadio
extends Node
## Radio del auto: canciones de una carpeta de esta PC, al azar y sin repetir hasta que pasaron todas.
## La carpeta va en res://config/radio.json ({"carpeta": "C:/..."}), que no se sube a git: los temas tienen derechos.
## Sin ese archivo o sin canciones no hay radio y el juego sigue igual.

signal song_changed(title: String)

const CONFIG := "res://config/radio.json"
const VOLUME_DB := -9.0

var songs: PackedStringArray = []
var muted := false
var title := ""
var _on := false
var _car: Node
var _bag: Array[int] = []
var _last := -1
var _player: AudioStreamPlayer
var _fade: Tween
## Lectura en otro hilo: abrir un MP3 entero en el principal traba el juego.
var _task := -1
var _loading := -1
var _loaded: AudioStreamMP3
var _ready_song := -1       ## canción ya leída, a la espera de su turno
var _ready_stream: AudioStreamMP3
var _want := false          ## arrancar apenas haya una lista


func _ready() -> void:
	_player = AudioStreamPlayer.new()
	add_child(_player)
	_player.finished.connect(next)
	var folder := ""
	if FileAccess.file_exists(CONFIG):
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(CONFIG))
		if d is Dictionary:
			folder = str((d as Dictionary).get("carpeta", ""))
	if folder != "" and DirAccess.dir_exists_absolute(folder):
		for f in DirAccess.get_files_at(folder):
			if f.get_extension().to_lower() == "mp3":
				songs.append(folder.path_join(f))
	set_process(false)
	if has_songs():
		_fetch()


func has_songs() -> bool:
	return not songs.is_empty()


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
	if not _want or _ready_stream == null:
		if _want and _task < 0:
			_fetch()
		return
	_want = false
	_player.stream_paused = false
	_player.stream = _ready_stream
	title = clean_title(songs[_ready_song])
	_ready_stream = null
	_player.volume_db = VOLUME_DB
	_player.play()
	if not _on or muted:
		_player.stream_paused = true
	if _on:
		song_changed.emit(title)
	_fetch()


func _pick() -> int:
	if _bag.is_empty():
		for i in songs.size():
			_bag.append(i)
		_bag.shuffle()
		if _bag.size() > 1 and _bag[-1] == _last:     # que no suene dos veces seguidas al rearmar la lista
			_bag.push_front(_bag.pop_back())
	_last = _bag.pop_back()
	return _last


func _fetch() -> void:
	if _task >= 0:
		return
	_loading = _pick()
	var path := songs[_loading]
	_task = WorkerThreadPool.add_task(func() -> void: _loaded = AudioStreamMP3.load_from_file(path))
	set_process(true)


func _process(_delta: float) -> void:
	if _task < 0 or not WorkerThreadPool.is_task_completed(_task):
		return
	WorkerThreadPool.wait_for_task_completion(_task)
	_task = -1
	set_process(false)
	if _loaded == null or _loaded.get_length() <= 0.0:
		push_warning("Radio: no se pudo leer " + songs[_loading])
		songs.remove_at(_loading)
		_bag.clear()
		_last = -1
		if has_songs():
			_fetch()
		return
	_ready_song = _loading
	_ready_stream = _loaded
	_loaded = null
	_try_start()


func _exit_tree() -> void:
	if _task >= 0:
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1


## "OMAR COURTZ (((ousi))) - KOKO (Visualizer).mp3" → "OMAR COURTZ - KOKO"
static func clean_title(path: String) -> String:
	var t := path.get_file().get_basename()
	for r: Array in [["[\\(\\[]+[^\\)\\]]*[\\)\\]]+", " "], ["\\s*｜\\s*", " - "], ["❌", ","], ["⧸+", "-"], ["＊", "*"], ["#\\p{L}+", " "],
			["[^\\x{20}-\\x{24F}]", ""], [" - R\\.H\\.L\\.M 2", ""], [" , (?:Official video|Prod.*)$", ""], ["\\s+Prod \\S+$", ""], ["\\s+,", ","], ["\\s{2,}", " "]]:
		var re := RegEx.create_from_string(str(r[0]))
		t = re.sub(t, str(r[1]), true)
	return t.strip_edges()
