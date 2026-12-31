class_name SongBox
extends Node
## Canciones de una carpeta de esta PC, al azar y sin repetir hasta que pasaron todas. La usan la radio del auto y los salones.
## La carpeta va en res://config/radio.json ({"carpeta": "C:/..."}), que no se sube a git: los temas tienen derechos.

signal arrived                ## hay una canción lista para take()

const CONFIG := "res://config/radio.json"

var songs: PackedStringArray = []
var path := ""                ## la última que entregó take()
var _bag: Array[int] = []
var _last := -1
## Lectura en otro hilo: abrir un MP3 entero en el principal traba el juego.
var _task := -1
var _loading := -1
var _loaded: AudioStreamMP3
var _ready_song := -1
var _ready_stream: AudioStreamMP3


func _ready() -> void:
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


func has_songs() -> bool:
	return not songs.is_empty()


## La canción que está lista, o null si todavía se está leyendo (avisa con `arrived`).
func take() -> AudioStreamMP3:
	var s := _ready_stream
	if s:
		path = songs[_ready_song]
		_ready_stream = null
	fetch()
	return s


func fetch() -> void:
	if _task >= 0 or _ready_stream or not has_songs():
		return
	_loading = _pick()
	var file := songs[_loading]
	_task = WorkerThreadPool.add_task(func() -> void: _loaded = AudioStreamMP3.load_from_file(file))
	set_process(true)


func _pick() -> int:
	if _bag.is_empty():
		for i in songs.size():
			_bag.append(i)
		_bag.shuffle()
		if _bag.size() > 1 and _bag[-1] == _last:     # que no suene dos veces seguidas al rearmar la lista
			_bag.push_front(_bag.pop_back())
	_last = _bag.pop_back()
	return _last


func _process(_delta: float) -> void:
	if _task < 0 or not WorkerThreadPool.is_task_completed(_task):
		return
	WorkerThreadPool.wait_for_task_completion(_task)
	_task = -1
	set_process(false)
	if _loaded == null or _loaded.get_length() <= 0.0:
		push_warning("Música: no se pudo leer " + songs[_loading])
		songs.remove_at(_loading)
		_bag.clear()
		_last = -1
		fetch()
		return
	_ready_song = _loading
	_ready_stream = _loaded
	_loaded = null
	arrived.emit()


func _exit_tree() -> void:
	if _task >= 0:
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
