class_name RaceStep
extends MissionStep
## RACE: carrera en moto por la calle contra rivales, con puntos de paso en orden. Ganar es llegar primero.

enum Phase { GRID, COUNT, RUN, OVER }

const LINE := 30.0             ## m desde el principio del recorrido hasta la largada
const RUNOFF := 36.0           ## m que sobran después de la meta para frenar
const PASS_M := 17.0           ## a esta distancia vale el punto de paso
const LOST_M := 80.0
const LOST_S := 10.0
const TOUGH := 100000.0        ## las motos de la carrera no se funden

@export var from_xz := Vector2.ZERO
@export var to_xz := Vector2.ZERO
@export var gap := 100.0                       ## m entre puntos de paso
@export var rivals: Array[ActorSpot] = []      ## sólo nombre y modelo
@export var rival_bike: CarDef
@export var loan: CarDef                       ## moto prestada
@export var fee := ""                          ## inscripción (nombre del monto): se paga en la largada
@export var traffic_part := 0.45               ## cuánto tránsito queda
@export var dialog := ""
@export var part_first := ""
@export var part_second := ""
@export var part_lost := ""

var phase := Phase.GRID
var route: RaceRoute
var drivers: Array[RaceDriver] = []
var arrived: Array[String] = []        ## orden de llegada
var bike: Car                          ## la del jugador
var place := 0
var marks := PackedFloat32Array()      ## metros de cada punto de paso; el último es la meta
var next_mark := 0
var player_s := 0.0
var _count_t := 0.0
var _said := 4
var _lost_t := 0.0
var _closed := false
var _time := 0.0
var _broke := false
var _kept_hp := 1.0
var _kept_max := 0.0
var _def: CarDef


func _slot(i: int) -> Vector2:                 ## (metros, costado); el 0 es el del jugador
	var room := route.room(LINE)
	var sides := [room.y - 0.7, room.x + 0.7]
	return Vector2(LINE - 2.0 - 6.0 * (i / 2), sides[i % 2])


func prepare(r: MissionRunner) -> void:
	if route == null:
		route = RaceRoute.build(r.traffic.net, from_xz, to_xz)
	phase = Phase.GRID
	drivers.clear()
	arrived.clear()
	bike = null
	place = 0
	next_mark = 0
	player_s = 0.0
	_count_t = 0.0
	_said = 4
	_lost_t = 0.0
	_closed = false
	_time = 0.0
	_broke = false
	_kept_max = 0.0
	marks.clear()
	var goal := route.length() - RUNOFF
	var parts := maxi(1, roundi((goal - LINE) / gap))
	for i in parts:
		marks.append(lerpf(LINE, goal, float(i + 1) / parts))
	var grid := PackedVector2Array()
	for i in rivals.size() + 1:
		grid.append(route.at(_slot(i).x, _slot(i).y))
	r.traffic.clear_around(grid, 7.0)
	var was := r.traffic.count
	r.undo(func() -> void: r.traffic.count = was)
	r.traffic.count = ceili(was * traffic_part)
	r.hide_giver()
	if _def == null:
		_def = rival_bike.duplicate() as CarDef
		_def.max_speed = 30.0
		_def.acceleration = 9.5
	for i in rivals.size():
		var c := r.vehicle(_def, ParkedCars.PAINTS.values()[(i * 5 + 2) % 9])
		c.set_rider(rivals[i].model)
		var d := RaceDriver.new()
		d.ride(c, r.traffic, route, _slot(i + 1).x, _slot(i + 1).y)
		d.put(_slot(i + 1).x, _slot(i + 1).y)
		c.ai = d
		c.display_name = rivals[i].display_name
		c.add_to_group("mision")
		c.health.max_hp = TOUGH
		c.health.hp = TOUGH
		for other in drivers:              # entre rivales no se traban
			other.car.add_collision_exception_with(c)
			c.add_collision_exception_with(other.car)
		drivers.append(d)
	var mine := r.vehicle(loan, Color(0.12, 0.3, 0.62))
	mine.display_name = "110 prestada"
	RaceDriver.set_on(mine, route, LINE - 17.0, route.room(LINE).y + 0.5)


func entry(_r: MissionRunner) -> Vector2:
	return route.at(_slot(0).x, _slot(0).y)


func begin(r: MissionRunner) -> void:
	_broke = fee != "" and not r.wallet.spend(Wallet.price(fee))
	if _broke:
		return
	phase = Phase.COUNT
	_count_t = 3.0
	player_s = _slot(0).x
	bike = r.car
	RaceDriver.set_on(bike, route, _slot(0).x, _slot(0).y)
	_kept_hp = bike.health.ratio()
	_kept_max = bike.health.max_hp
	bike.health.max_hp = TOUGH
	bike.health.hp = TOUGH
	r.undo(_give_back)
	var top := clampf(bike.def.max_speed * 0.86, 17.0, 26.0)
	for i in drivers.size():
		drivers[i].cruise = top * (1.0 - 0.035 * i)


## La moto con la que corrió vuelve a ser la de antes.
func _give_back() -> void:
	if is_instance_valid(bike) and _kept_max > 0.0:
		bike.health.max_hp = _kept_max
		bike.health.hp = _kept_max * _kept_hp
	_kept_max = 0.0


func tick(r: MissionRunner, delta: float) -> int:
	if _broke:
		fail_text = "No te alcanza para la inscripción."
		return FAILED
	match phase:
		Phase.COUNT: _countdown(r, delta)
		Phase.RUN: return _run(r, delta)
		Phase.OVER:
			_follow_rivals()
			if _closed:
				if place != 1:
					fail_text = "Llegaste %d.º. Volvé a hablar con el Chispa para la revancha." % place
				return DONE if place == 1 else FAILED
	return GOING


func _countdown(r: MissionRunner, delta: float) -> void:
	if is_instance_valid(bike):
		bike.speed = 0.0
		bike.velocity = Vector3.ZERO
	_count_t -= delta
	var n := ceili(_count_t)
	if n < _said:
		_said = n
		r.status_changed.emit(str(n) if n > 0 else "¡YA!")
	if _count_t <= 0.0:
		phase = Phase.RUN
		for d in drivers:
			d.go()


func _run(r: MissionRunner, delta: float) -> int:
	_time += delta
	var near := route.project(r.at, player_s)
	if near.y > 30.0:
		near = route.project(r.at)
	player_s = near.x
	_follow_rivals()
	var riding := r.car != null and r.car.def.bike
	if riding and r.at.distance_to(route.at(marks[next_mark])) < PASS_M or riding and near.y < PASS_M and player_s >= marks[next_mark] and player_s < marks[next_mark] + 40.0:
		next_mark += 1
		if next_mark == marks.size():
			_arrive(r)
			return GOING
	_lost_t = _lost_t + delta if near.y > LOST_M else 0.0
	if _lost_t > LOST_S:
		fail_text = "Te fuiste del recorrido. Volvé a hablar con el Chispa."
		return FAILED
	return GOING


## Velocidad elástica y llegada de los rivales.
func _follow_rivals() -> void:
	var goal := marks[-1]
	for d in drivers:
		d.rubber = clampf(1.0 + (player_s - d.s) / 300.0, 0.86, 1.14) if phase == Phase.RUN else 1.0
		if d.s >= goal and d.stop_at == INF:
			d.park(goal + 28.0 - 6.0 * arrived.size())
			arrived.append(d.car.display_name)


func _arrive(r: MissionRunner) -> void:
	phase = Phase.OVER
	place = arrived.size() + 1
	r.record(_time)
	r.status_changed.emit("¡Ganaste!" if place == 1 else "%d.º" % place)
	r.say(dialog, part_first if place == 1 else part_second if place == 2 else part_lost, func() -> void: _closed = true)


## Puesto del jugador ahora mismo.
func position_now() -> int:
	if place > 0:
		return place
	var n := 1
	for d in drivers:
		if d.s > player_s:
			n += 1
	return n


func objective(_r: MissionRunner) -> Vector2:
	return route.at(marks[next_mark]) if next_mark < marks.size() else Vector2.INF


func hud(r: MissionRunner) -> String:
	match phase:
		Phase.RUN:
			var t := "%d.º de %d · faltan %.0f m" % [position_now(), drivers.size() + 1, maxf(0.0, marks[-1] - player_s)]
			if _lost_t > 0.0:
				t += "\n¡Volvé al recorrido! %d s" % ceili(LOST_S - _lost_t)
			elif r.car == null:
				t += "\n¡Subite a la moto!"
			return t
		Phase.OVER:
			return "Llegaste %d.º en %.1f s (tu mejor: %.1f s)" % [place, _time, r.best[r.active.id]]
	return text


## En la picada un K.O. no la termina: se levanta donde iba, con la moto al lado.
func knocked_out(_r: MissionRunner) -> bool:
	return false


func respawn(r: MissionRunner) -> Vector3:
	if phase != Phase.RUN:
		return Vector3.INF
	var s := maxf(player_s, LINE)
	var off := route.room(s).y - 1.1
	if is_instance_valid(bike) and r.car == null:
		RaceDriver.set_on(bike, route, s, off)
	var p := route.at(s, off - 1.2)
	return Vector3(p.x, Terrain.height_at(p.x, p.y) + 0.2, p.y)
