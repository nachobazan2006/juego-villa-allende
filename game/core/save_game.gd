class_name SaveGame
extends RefCounted
## La partida en disco. Se escribe en un archivo aparte y recién después reemplaza al anterior.

enum { NONE, FINE, BROKEN }

const VERSION := 1
static var path := "user://partida.json"      ## las pruebas usan otro


static func write(data: Dictionary) -> bool:
	data["version"] = VERSION
	var tmp := path + ".tmp"
	var bak := path + ".bak"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return false
	var good := f.store_string(JSON.stringify(data, "\t"))
	f.close()
	if not good or _parse(tmp).is_empty():
		return false
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(bak)
		if DirAccess.rename_absolute(path, bak) != Error.OK:
			return false
	if DirAccess.rename_absolute(tmp, path) != Error.OK:
		DirAccess.rename_absolute(bak, path)
		return false
	DirAccess.remove_absolute(bak)
	return true


## {"state": NONE | FINE | BROKEN, "data": {...}}
static func read() -> Dictionary:
	var from := path
	if not FileAccess.file_exists(from):
		from = path + ".bak"                   # se cortó justo entre los dos cambios de nombre
		if not FileAccess.file_exists(from):
			return {"state": NONE, "data": {}}
	var d := _parse(from)
	return {"state": BROKEN if d.is_empty() else FINE, "data": d}


## Vacío si no se entiende o le falta algo.
static func _parse(file: String) -> Dictionary:
	var j := JSON.new()
	if j.parse(FileAccess.get_file_as_string(file)) != Error.OK or not j.data is Dictionary:
		return {}
	var d: Dictionary = j.data
	for k: String in ["version", "plata", "hora", "vida"]:
		if not (d.get(k) is float or d.get(k) is int):
			return {}
	if int(d["version"]) > VERSION or float(d["plata"]) < 0.0:
		return {}
	if not d.get("hechas") is Array or not d.get("mejores") is Dictionary or not d.get("pos") is Array:
		return {}
	var p: Array = d["pos"]
	if p.size() != 3 or not p.all(func(v: Variant) -> bool: return v is float or v is int):
		return {}
	return d


## Aparta el archivo dañado con otro nombre, sin borrarlo.
static func set_aside() -> String:
	var to := path.trim_suffix(".json") + "_rota_%d.json" % int(Time.get_unix_time_from_system())
	return to if DirAccess.rename_absolute(path, to) == Error.OK else ""
