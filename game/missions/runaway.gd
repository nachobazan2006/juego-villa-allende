class_name Runaway
extends Actor
## Personaje que escapa a pie por un camino ya armado. Al llegar al final se queda esperando a quien lo creó.

var path := PackedVector2Array()
var running := false
var pace := 1.0
var _k := 0
var _slow_t := 0.0


static func make(s: ActorSpot) -> Runaway:
	var a := Runaway.new()
	a.spot = s
	a.name = s.id
	a.model = s.model
	a.display_name = s.display_name
	a.position = s.place() + Vector3.UP * 0.02
	a.rotation.y = deg_to_rad(s.yaw_deg)
	a.mode = Mode.IDLE
	return a


func arrived() -> bool:
	return running and _k >= path.size()


func _decide(delta: float) -> Vector3:
	if not running or mode == Mode.FIGHT or mode == Mode.YIELD:
		return super(delta)
	var p := _pos2()
	while _k < path.size() and p.distance_to(path[_k]) < 1.2:
		_k += 1
		_slow_t = 0.0
	if _k >= path.size():
		return Vector3.ZERO
	# trabado contra algo: salta al punto siguiente
	_slow_t += delta
	if _slow_t > 3.0:
		_slow_t = 0.0
		global_position = Vector3(path[_k].x, Terrain.height_at(path[_k].x, path[_k].y) + 0.3, path[_k].y)
	var to := (path[_k] - p).normalized()
	return Vector3(to.x, 0.0, to.y) * run_speed * pace
