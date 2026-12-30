class_name SpotGrid
extends RefCounted
## Puntos agrupados por casilleros, para elegir al azar cerca del jugador sin recorrer todo el mapa.

const SIDE := 50.0
var _cells: Dictionary = {}  # Vector2i -> Array de ids (no Packed: dentro de un diccionario se copiaría al agregar)


func add(p: Vector2, id: int) -> void:
	var k := Vector2i((p / SIDE).floor())
	if not _cells.has(k):
		_cells[k] = []
	(_cells[k] as Array).append(id)


## Ids de los casilleros que tocan el cuadrado de lado 2r (puede incluir puntos algo más lejos).
func around(p: Vector2, r: float) -> PackedInt32Array:
	var out := PackedInt32Array()
	var lo := Vector2i(((p - Vector2(r, r)) / SIDE).floor())
	var hi := Vector2i(((p + Vector2(r, r)) / SIDE).floor())
	for y in range(lo.y, hi.y + 1):
		for x in range(lo.x, hi.x + 1):
			out.append_array(PackedInt32Array(_cells.get(Vector2i(x, y), []) as Array))
	return out
