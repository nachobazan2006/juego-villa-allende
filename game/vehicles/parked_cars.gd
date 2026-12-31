class_name ParkedCars
extends Node3D
## Autos estacionados de cada celda: aparecen y se van con ella. El que se usó o fue chocado queda en el mundo.

const DEFS := [
	preload("res://vehicles/defs/hatch.tres"), preload("res://vehicles/defs/sedan.tres"),
	preload("res://vehicles/defs/pickup.tres"), preload("res://vehicles/defs/utilitario.tres"),
	preload("res://vehicles/defs/rural.tres"), preload("res://vehicles/defs/cupe.tres"),
	preload("res://vehicles/defs/todoterreno.tres"),
	preload("res://vehicles/defs/corsa.tres"), preload("res://vehicles/defs/gol.tres"), preload("res://vehicles/defs/frances.tres"),
	preload("res://vehicles/defs/palio.tres"), preload("res://vehicles/defs/furgoncito.tres"),
	preload("res://vehicles/defs/doble_cabina.tres"), preload("res://vehicles/defs/doble_cabina2.tres"),
]
# Veinticuatro lugares con mayor presencia de compactos y sedanes. La camioneta de 5 m
# conserva los lugares del mapa que ya ocupaba (índice 2 de cada 6).
const FLEET := [7, 1, 12, 3, 9, 8, 0, 10, 2, 11, 7, 6, 8, 4, 13, 9, 10, 5, 0, 1, 12, 3, 7, 8]
## Motos: un lugar de cada BIKE_EVERY tiene dos en vez de un auto.
const BIKES := [preload("res://vehicles/defs/moto110.tres"), preload("res://vehicles/defs/moto250.tres")]
const BIKE_EVERY := 8
const PAINTS := {
	"blanco": Color(0.9, 0.9, 0.88), "gris": Color(0.5, 0.52, 0.55), "rojo": Color(0.5, 0.09, 0.08),
	"azul": Color(0.13, 0.2, 0.38), "negro": Color(0.09, 0.09, 0.1),
	"champan": Color(0.75, 0.69, 0.56), "bordo": Color(0.4, 0.065, 0.12),
	"petroleo": Color(0.08, 0.32, 0.34), "oliva": Color(0.29, 0.34, 0.22),
	"plata": Color(0.68, 0.7, 0.72), "celeste": Color(0.42, 0.56, 0.66), "arena": Color(0.62, 0.56, 0.44),
	"blanco_viejo": Color(0.8, 0.78, 0.7), "rojo_gastado": Color(0.56, 0.24, 0.19), "azul_gastado": Color(0.28, 0.35, 0.47),
}
## Pintura vieja, sin brillo (CarBody.paint_material).
const WORN := ["blanco_viejo", "rojo_gastado", "azul_gastado", "arena"]
const ALTERNATES := {"blanco": "champan", "rojo": "bordo", "azul": "petroleo", "negro": "oliva"}
var _by_cell: Dictionary = {}   # Vector2i -> Array[Car]
var _taken: Dictionary = {}     # "x,z" -> true: su lugar queda vacío


func setup(streamer: CellStreamer) -> void:
	streamer.cell_attached.connect(_on_attached)
	streamer.cell_removed.connect(_on_removed)


func _on_attached(cell: Vector2i, spots: Array) -> void:
	var list: Array[Car] = []
	for s: Dictionary in spots:
		var pos: Vector3 = s["pos"]
		var key := "%.1f,%.1f" % [pos.x, pos.z]
		if _taken.has(key):
			continue
		var ticket := absi(hash(key))
		if ticket / 97 % BIKE_EVERY == 0:
			for k in 2:
				var m := Car.new()
				m.def = BIKES[(ticket + k) % 2]
				m.paint = PAINTS.values()[(ticket / 7 + k * 3) % PAINTS.size()]
				m.parked = true
				m.position = pos + Basis(Vector3.UP, s["yaw"]) * Vector3(0, 0, -1.05 + 2.1 * k)
				m.rotation.y = float(s["yaw"]) + 0.3
				m.set_meta("spot", key)
				add_child(m)
				list.append(m)
			continue
		var c := Car.new()
		c.def = DEFS[FLEET[ticket % FLEET.size()]]
		var finish: String = s["color"]
		if (ticket / FLEET.size()) % 3 == 0:
			finish = ALTERNATES.get(finish, finish)
		elif ticket / 311 % 3 == 0:
			finish = PAINTS.keys()[9 + ticket / 13 % (PAINTS.size() - 9)]
		c.paint = PAINTS.get(finish, PAINTS["gris"])
		c.parked = true
		c.position = pos
		c.rotation.y = s["yaw"]
		c.set_meta("spot", key)
		add_child(c)
		list.append(c)
	_by_cell[cell] = list


func _on_removed(cell: Vector2i) -> void:
	for c: Car in _by_cell.get(cell, []):
		if c.touched:
			_taken[c.get_meta("spot")] = true
		else:
			c.queue_free()
	_by_cell.erase(cell)
