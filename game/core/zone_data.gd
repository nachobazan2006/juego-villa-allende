class_name ZoneData
extends RefCounted
## Datos generados de una zona (res://generated/<zona>/zone.json). No conoce ninguna zona en particular.

var id: String = ""
var display_name: String = ""
var dir: String = ""
var size_m: float = 0.0
var cell_m: float = 0.0
var cells_per_side: int = 0
var cells: Dictionary = {}  # Vector2i -> true (la zona puede tener una franja fuera del cuadrado)
var extended := false  ## tiene celdas fuera del cuadrado de cells_per_side
var spawn: Vector2 = Vector2.ZERO
var graph_nodes: Dictionary = {}  # String -> Vector2
var graph_edges: Array = []  # [[String, String], ...]
var border_nodes: Dictionary = {}  # String -> true
var source: Dictionary = {}
var light_box: Dictionary = {}  ## caja que cubre luz.dat {x, z, w, h}
var lights: Array = []  ## fuentes de luz de noche [x, z, alto, color]
var signals: Array = []  ## semáforos (TrafficLights)
var streets: Array = []  ## nombres para el mapa [nombre, x, z, giro, largo]
var places: Array = []  ## lugares del mapa [nombre, x, z, tipo]
var landmarks: Array = []  ## siluetas de lejos [[piezas], ...] (Landmark)
var walk: WalkNet
var traffic: TrafficNet


static func load_zone(zone_id: String) -> ZoneData:
	var z := ZoneData.new()
	z.dir = "res://generated/%s" % zone_id
	var path := z.dir + "/zone.json"
	if not FileAccess.file_exists(path):
		push_error("No existe %s: correr tools/osm/build.py --zone %s" % [path, zone_id])
		return null
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	z.id = str(d["zone"])
	z.display_name = str(d["name"])
	z.size_m = float(d["size_m"])
	z.cell_m = float(d["cell_m"])
	z.cells_per_side = int(d["cells_per_side"])
	for c: Dictionary in d["cells"]:
		var ij: Array = c["cell"]
		var key := Vector2i(int(ij[0]), int(ij[1]))
		z.cells[key] = true
		z.extended = z.extended or maxi(key.x, key.y) >= z.cells_per_side
	z.landmarks = d.get("hitos", [])
	var sp: Array = d["spawn"]
	z.spawn = Vector2(float(sp[0]), float(sp[1]))
	var g: Dictionary = d["graph"]
	var nodes: Dictionary = g["nodes"]
	for k: String in nodes:
		var p: Array = nodes[k]
		z.graph_nodes[k] = Vector2(float(p[0]), float(p[1]))
	z.graph_edges = g["edges"]
	for b: Variant in g.get("border", []):
		z.border_nodes[str(b)] = true
	z.source = d["source"]
	z.light_box = d.get("luz", {})
	z.lights = d.get("luces", [])
	z.signals = d.get("semaforos", [])
	z.streets = d.get("calles", [])
	z.places = d.get("lugares", []) + Workshop.on_map()
	z.walk = WalkNet.from_dict(d.get("walk", {}))
	z.walk.seats = Seat.list_from(d.get("seats", {}))
	z.walk.stops = d.get("paradas", [])
	z.traffic = TrafficNet.from_dict(d.get("traffic", {}))
	return z


func cell_path(i: int, j: int) -> String:
	return "%s/cell_%d_%d.json" % [dir, i, j]
