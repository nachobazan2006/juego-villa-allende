class_name Seat
extends RefCounted
## Lugar para sentarse (borde de una terraza del Poli), generado por tools/osm/punta_norte.py en zone.json.

var feet: Vector3            ## dónde quedan los pies
var height := 0.45           ## alto del asiento sobre los pies
var ground: Vector3          ## al pie de la terraza: desde ahí se sube
var node := -1               ## punto de la red de peatones por donde se llega
var facing := Vector3.ZERO
var who: Node3D              ## quién lo ocupa (o va a ocuparlo)


static func list_from(d: Dictionary) -> Array[Seat]:
	var out: Array[Seat] = []
	var dir: Array = d.get("dir", [0, 1])
	for p: Array in d.get("p", []):
		var s := Seat.new()
		var y := Terrain.height_at(float(p[4]), float(p[5]))
		s.feet = Vector3(float(p[0]), y + float(p[2]), float(p[1]))
		s.height = float(p[3])
		s.ground = Vector3(float(p[4]), y, float(p[5]))
		s.node = int(p[6])
		s.facing = Vector3(float(dir[0]), 0, float(dir[1]))
		if p.size() > 8:          # asiento suelto, con su propia orientación (salón de piedra)
			s.facing = Vector3(float(p[7]), 0, float(p[8])).normalized()
		out.append(s)
	return out


func is_free() -> bool:
	return not is_instance_valid(who) or who.is_queued_for_deletion()
