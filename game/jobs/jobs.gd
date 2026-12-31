class_name Jobs
extends Node3D
## Trabajos sin fin (tecla J): remis en auto, reparto en moto. Precios en config/economia.json.

enum { OFF, PICK, DROP }

const STOP_M := 7.0              ## m a la parada
const PATIENCE := 4              ## choques que aguanta el pasajero
const PACE := 7.5                ## m/s con los que se calcula el tiempo
const FOOD := ["un lomito completo", "una docena de empanadas", "una pizza", "un kilo de helado", "dos hamburguesas"]

signal notice(text: String)
signal sound(which: String, at: Vector3)

var state := OFF
var delivery := false
var goal := Vector2.INF
var left := 0.0                  ## s que quedan (negativo = tarde)
var fare := 0
var hits := 0
var trips := 0
var wallet: Wallet
var graph: StreetGraph
var walk: WalkNet
var missions: MissionRunner
var day: DayNight
var _car: Car
var _who: Actor
var _what := ""
var _mark: Node3D
var _away := 0.0
var _rest := 0.0


func setup(m: MissionRunner, g: StreetGraph, w: WalkNet, d: DayNight) -> void:
	missions = m
	wallet = m.wallet
	graph = g
	walk = w
	day = d
	_mark = Mark.make(GameMap.GOAL, 1.6)
	_mark.visible = false
	add_child(_mark)


func toggle(car: Car, wanted: int) -> void:
	if state != OFF:
		stop("Dejaste el trabajo. Hiciste %d viaje%s." % [trips, "" if trips == 1 else "s"])
	elif car == null:
		notice.emit("Subite a un auto o a una moto")
	elif missions.active or wanted > 0:
		notice.emit("Ahora no se puede trabajar")
	else:
		_car = car
		delivery = car.def.bike
		trips = 0
		if not car.crashed.is_connected(_on_crash):
			car.crashed.connect(_on_crash)
		_next()


func stop(text := "") -> void:
	state = OFF
	goal = Vector2.INF
	_mark.visible = false
	missions.job_at = Vector2.INF
	if is_instance_valid(_who):
		_who.queue_free()
	_who = null
	if is_instance_valid(_car) and _car.crashed.is_connected(_on_crash):
		_car.crashed.disconnect(_on_crash)
	if text != "":
		notice.emit(text)


func _on_crash(impact: float) -> void:
	if state == DROP and impact > 4.0:
		hits += 1


## Un punto de vereda con la calle al lado: [vereda, calle].
func _place(from: Vector2, lo: float, hi: float) -> PackedVector2Array:
	for k in 300:
		var p := walk.points[randi() % walk.points.size()]
		var d := p.distance_to(from)
		if d < lo or d > hi:
			continue
		var s := graph.nearest(p)
		if s.distance_to(p) < 8.0 and s.distance_to(p) > 2.5:
			return PackedVector2Array([p, s])
	return PackedVector2Array()


func _here() -> Vector2:
	return Vector2(_car.global_position.x, _car.global_position.z)


func _aim(p: Vector2) -> void:
	goal = p
	missions.job_at = p
	_mark.position = Vector3(p.x, Terrain.height_at(p.x, p.y), p.y)
	_mark.visible = true


func _next() -> void:
	var s := _place(_here(), 90.0, 420.0)
	if s.is_empty():
		stop("No hay pedidos cerca")
		return
	state = PICK
	hits = 0
	_what = FOOD.pick_random()
	_aim(s[1])
	if delivery:
		return
	var spot := ActorSpot.new()
	var who: Array = Pedestrians.CAST.pick_random()
	spot.id = "Pasajero"
	spot.model = who[0]
	spot.display_name = "Pasajero"
	spot.xz = s[0]
	var dir := s[1] - s[0]
	spot.yaw_deg = rad_to_deg(atan2(-dir.x, -dir.y))
	_who = Actor.from_spot(spot)
	add_child(_who)


func _load_up() -> void:
	var s := _place(_here(), 300.0, 1100.0)
	if s.is_empty():
		s = _place(_here(), 120.0, 2000.0)
	if s.is_empty():
		stop("Se canceló el viaje")
		return
	var m := StreetGraph.length(graph.path(_here(), s[1]))
	state = DROP
	left = m / PACE + 20.0
	if delivery:
		fare = roundi((Wallet.price("envio_base") + Wallet.price("envio_km") * m / 1000.0) / 100.0) * 100
	else:
		var night := "_noche" if day.hour >= 22.0 or day.hour < 6.0 else ""
		fare = Wallet.price("remis_bajada" + night) + ceili(m / Wallet.price("remis_ficha_m")) * Wallet.price("remis_ficha" + night)
		if is_instance_valid(_who):
			_who.queue_free()
		_who = null
	sound.emit("puerta", _car.global_position)
	_aim(s[1])


## Propina: hasta un cuarto del viaje, menos lo que se demoró y chocó.
func tip() -> int:
	var k := clampf(1.0 - hits * 0.35, 0.0, 1.0) * clampf(1.0 + left / 30.0, 0.0, 1.0)
	return roundi(fare * 0.25 * k / 100.0) * 100


func _pay() -> void:
	var t := tip()
	trips += 1
	wallet.add(fare + t)
	sound.emit("puerta", _car.global_position)
	notice.emit("%s%s" % [Wallet.text(fare), " + %s de propina" % Wallet.text(t) if t > 0 else " sin propina"])
	state = PICK
	_mark.visible = false
	goal = Vector2.INF
	missions.job_at = Vector2.INF
	_rest = 2.5


func tick(delta: float, car: Car, wanted: int) -> void:
	if state == OFF:
		return
	if not is_instance_valid(_car) or _car.is_wrecked():
		stop("Se terminó el trabajo: te quedaste sin vehículo")
		return
	if missions.active:
		stop()
		return
	if wanted > 0 and state == DROP and not delivery:
		stop("El pasajero se bajó: te busca la policía")
		return
	_away = 0.0 if car == _car else _away + delta
	if _away > 25.0:
		stop("Dejaste el trabajo")
		return
	if _rest > 0.0:
		_rest -= delta
		if _rest <= 0.0:
			_next()
		return
	if state == DROP:
		left -= delta
		if hits >= PATIENCE and not delivery:
			stop("El pasajero se bajó: manejás como el traste")
			return
	if car == _car and _here().distance_to(goal) < STOP_M and _car.moving() < 1.2:
		if state == PICK:
			_load_up()
		else:
			_pay()


func text() -> String:
	if state == OFF or _rest > 0.0:
		return ""
	if _away > 0.0:
		return "Volvé a tu %s" % ("moto" if delivery else "auto")
	var d := "%d m" % roundi(_here().distance_to(goal))
	if state == PICK:
		return ("Retirá %s · %s" % [_what, d]) if delivery else "Buscá al pasajero · %s" % d
	var time := "%d s" % ceili(left) if left > 0.0 else "tarde"
	return "%s · %s · %s · %s" % ["Entregá %s" % _what if delivery else "Llevá al pasajero", d, time, Wallet.text(fare)]
