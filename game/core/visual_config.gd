class_name VisualConfig
extends RefCounted
## Capas visuales (res://config/visual.json): un preset por calidad (baja | media | experimental), cada capa on/off.

var quality := "media"
var layers: Dictionary = {}


static func load_from(path: String) -> VisualConfig:
	var v := VisualConfig.new()
	var d: Dictionary = {}
	if FileAccess.file_exists(path):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
		if parsed is Dictionary:
			d = parsed
	v.quality = str(d.get("calidad", "media"))
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--calidad="):
			v.quality = arg.get_slice("=", 1)
	var presets: Dictionary = d.get("presets", {})
	v.layers = presets.get(v.quality, presets.get("media", {}))
	return v


func on(layer: String) -> bool:
	return bool(layers.get(layer, true))
