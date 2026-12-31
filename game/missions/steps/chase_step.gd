class_name ChaseStep
extends MissionStep
## CHASE: alguien escapa a pie hasta una moto y sigue por la calle por una de sus rutas. Se lo frena con una piña,
## chocándole la moto o aguantándolo hasta el final; ahí pelea y se rinde.

enum Phase { WAIT, FOOT, RIDE, DOWN, OVER }

const NOTICE := 17.0           ## m a los que se da cuenta
const LOST_M := 90.0
const LOST_S := 12.0
const START_M := 14.0          ## m del recorrido donde está la moto

@export var thief: ActorSpot
@export var on_foot := PackedVector2Array()     ## por dónde corre, sobre la red peatonal
@export var bike_def: CarDef
@export var bike_xz := Vector2.ZERO
@export var ends := PackedVector2Array()        ## a dónde va cada ruta en moto; se elige una al azar
@export var loan: CarDef                        ## moto prestada para seguirlo
@export var cruise := 15.5
@export var dialog := ""
@export var part_run := ""
@export var part_ride := ""
@export var part_caught := ""

var phase := Phase.WAIT
var pick := -1                 ## ruta elegida; -1 = al azar (las pruebas la fijan)
var route: RaceRoute
var driver: RaceDriver
var runner: Runaway
var foe: Actor
var _bike: Car
var _wait_t := 0.0
var _lost_t := 0.0
var _end_t := 0.0
var _hit := false


func prepare(r: MissionRunner) -> void:
	phase = Phase.WAIT
	driver = null
	foe = null
	_wait_t = 0.0
	_lost_t = 0.0
	_end_t = 0.0
	_hit = false
	var k := pick if pick >= 0 else randi() % ends.size()
	route = RaceRoute.build(r.traffic.net, bike_xz, ends[k])
	var side := route.room(START_M).y - 0.3
	r.traffic.clear_around(PackedVector2Array([route.at(START_M), route.at(START_M - 8.0)]), 8.0)
	var d := bike_def.duplicate() as CarDef
	d.max_speed = 26.0
	_bike = r.vehicle(d, Color(0.75, 0.1, 0.08))
	_bike.display_name = "la 110 de %s" % thief.called
	_bike.add_to_group("mision")
	RaceDriver.set_on(_bike, route, START_M, side)
	var mine := r.vehicle(loan, Color(0.12, 0.3, 0.62))
	mine.display_name = "110 prestada"
	RaceDriver.set_on(mine, route, START_M - 8.0, side)
	runner = Runaway.make(thief)
	r.adopt(runner)
	runner.run_speed = 4.7
	runner.fighter = true
	runner.brave = true
	runner.struck.connect(func() -> void: _hit = true)
	runner.path = _walk(r.people.net, thief.xz)
	runner.path.append(route.at(START_M, side + 0.9))


## Camino por las veredas que pasa por todos los puntos pedidos.
func _walk(net: WalkNet, from: Vector2) -> PackedVector2Array:
	var star := AStar2D.new()
	var mid := (from + bike_xz) * 0.5
	for i in net.points.size():
		if net.points[i].distance_to(mid) < 160.0:
			star.add_point(i, net.points[i])
	for i in star.get_point_ids():
		for n in net.links[i]:
			if star.has_point(n):
				star.connect_points(i, n)
	var out := PackedVector2Array()
	var at := star.get_closest_point(from)
	for p in on_foot + PackedVector2Array([bike_xz]):
		var to := star.get_closest_point(p)
		var leg := star.get_point_path(at, to)
		out.append_array(leg if out.is_empty() else leg.slice(1))
		at = to
	return out


func tick(r: MissionRunner, delta: float) -> int:
	var d := _where().distance_to(r.at)
	match phase:
		Phase.WAIT:
			_wait_t += delta
			if d < NOTICE or _wait_t > 4.0:
				phase = Phase.FOOT
				runner.running = true
				r.shout(dialog, part_run)
		Phase.FOOT:
			runner.pace = clampf(1.0 - (d - 30.0) / 80.0, 0.6, 1.0)
			if _hit:
				runner.running = false
				_caught(r, runner)
			elif runner.arrived():
				_mount(r)
		Phase.RIDE:
			# elástico: afloja si te saca mucho y aprieta si lo tenés encima
			driver.rubber = clampf(1.12 - (d - 18.0) / 70.0, 0.4, 1.12)
			if _hit:
				_fall(r, Vector3(_bike.velocity.x, 0.0, _bike.velocity.z) * 0.6 + Vector3.UP * 2.0)
			elif driver.s > route.length() - 12.0:
				_fall(r, Vector3.ZERO)
		Phase.DOWN:
			if foe.mode == Pedestrian.Mode.YIELD:
				phase = Phase.OVER
				r.shout(dialog, part_caught)
			elif not foe.is_down() and d < 14.0 and foe.mode != Pedestrian.Mode.FIGHT and not r.player.health.is_dead():
				foe.provoke(r.player)
		Phase.OVER:
			_end_t += delta
			if _end_t > 1.5:
				return DONE
	if phase == Phase.OVER:
		return GOING
	_lost_t = _lost_t + delta if d > LOST_M else 0.0
	if _lost_t > LOST_S:
		fail_text = "Se te escapó. Volvé a hablar con %s." % r.active.giver.called
		return FAILED
	return GOING


func _mount(r: MissionRunner) -> void:
	phase = Phase.RIDE
	r.discard(runner)
	runner = null
	_bike.wake()
	_bike.set_rider(thief.model)
	_bike.health.max_hp = RaceStep.TOUGH
	_bike.health.hp = RaceStep.TOUGH
	driver = RaceDriver.new()
	driver.ride(_bike, r.traffic, route, START_M, route.room(START_M).y - 0.3)
	driver.cruise = cruise
	driver.go()
	_bike.ai = driver
	_bike.punched.connect(func(_h: Hit) -> void: _hit = true)
	_bike.crashed.connect(func(_i: float) -> void:
		if r.car and r.car.gap_to(_bike.global_position) < 2.5:      # sólo vale si lo chocó el jugador
			_hit = true)
	r.shout(dialog, part_ride)


func _fall(r: MissionRunner, v: Vector3) -> void:
	_bike.ai = null
	_bike.set_rider("")
	_bike.fallen = v != Vector3.ZERO
	var s := thief.duplicate() as ActorSpot
	var p := _bike.global_position - _bike.global_basis.x * 1.1
	s.xz = Vector2(p.x, p.z)
	s.lift = 0.0
	var a := r.cast(s)
	a.fighter = true
	a.brave = true
	if v != Vector3.ZERO:
		a.fall(v, 2.4)
	_caught(r, a)


func _caught(_r: MissionRunner, a: Actor) -> void:
	phase = Phase.DOWN
	foe = a


func _where() -> Vector2:
	var n: Node3D = foe if foe else runner if runner else _bike
	return Vector2(n.global_position.x, n.global_position.z)


func objective(_r: MissionRunner) -> Vector2:
	return _where()


func hud(r: MissionRunner) -> String:
	if _lost_t > 0.0:
		return "¡Se te escapa! %d s" % ceili(LOST_S - _lost_t)
	match phase:
		Phase.WAIT, Phase.FOOT: return text
		Phase.RIDE: return "¡Se fue en moto! Chocalo o seguilo." if r.car else "¡Se fue en moto! Subite a algo y seguilo."
		Phase.DOWN: return "Pegale hasta que se rinda."
	return "Se rindió."
