extends SceneTree
## Taller, lluvia y lomada (decisión 105).
## Godot_console --headless --fixed-fps 60 --path game --script res://bench/taller_check.gd

var _bad := 0
var _m: Node


func _initialize() -> void:
	_run.call_deferred()


func _check(ok: bool, what: String) -> void:
	print(("OK    " if ok else "FALLA ") + what)
	if not ok:
		_bad += 1


func _ticks(n: int) -> void:
	for i in n:
		await physics_frame


func _run() -> void:
	_m = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(_m)
	await _ticks(30)
	_m.traffic.count = 0
	_m.traffic.clear()
	var c: Car = _m.car
	var w: Wallet = _m.wallet
	w.add(1000000)
	_m._set_driving(true)
	_check(_m.workshop.hint(c, _m.police) == "", "lejos del taller no ofrece nada")
	for s: Array in Workshop.SPOTS:
		c.velocity = Vector3.ZERO
		c.speed = 0.0
		c.global_position = Vector3(s[1], Terrain.height_at(s[1], s[2]) + 0.5, s[2])
		await _ticks(150)
		_check(c.global_position.distance_to(Vector3(s[1], c.global_position.y, s[2])) < 1.5 and c.is_on_floor(), "%s: el auto entra en el lugar (%s)" % [s[0], c.global_position])
		c.health.revive()
		c.crash(14.0, c.global_position - c.global_basis.z * 2.0)
		var hurt := c.health.ratio()
		var price := Workshop.repair_price(c)
		var had := w.balance
		await _ticks(30)
		_check(hurt < 0.99 and _m.workshop.hint(c, _m.police).begins_with("G: arreglar"), "ofrece arreglarlo (%s)" % Wallet.text(price))
		_m.workshop.use(c, w, _m.police)
		_check(c.health.ratio() == 1.0 and had - w.balance == price and c._body.mesh == c._meshes["body"], "queda sano, sin abollones y cobra")
		had = w.balance
		_m.police.crime(1)
		_m.police._seen_now = true
		_m.workshop.use(c, w, _m.police)
		_check(w.balance == had and _m.police.level == 1, "si te ven no te atienden")
		_m.police._seen_now = false
		_m.workshop.use(c, w, _m.police)
		_check(had - w.balance == Wallet.price("taller_pintura") and c.paint.a > 0.0 and _m.police.level == 0, "pinta y despista a la policía")
	w.spend(w.balance)
	c.crash(14.0, c.global_position)
	_m.workshop.use(c, w, _m.police)
	c._crash_t = 0.0
	c.crash(14.0, c.global_position)
	_check(c.health.ratio() < 1.0, "sin plata no arregla")

	var k: Weather = _m.weather
	_check(k != null and not k.auto and k.rain == 0.0, "las pruebas corren en seco")
	var sun: float = _m._sun.light_energy
	k.start(1.0)
	await _ticks(60 * 32)
	_m.day.apply()
	_check(k.rain == 1.0 and k.wet > 0.9 and Car.wet > 0.9, "llueve y se moja la calle (%.2f)" % k.wet)
	_check(_m._sun.light_energy < sun * 0.5 and k._drops.emitting, "se nubla y caen gotas")
	k.stop()
	await _ticks(60 * 14)
	_check(k.rain == 0.0 and not k._drops.emitting and k.wet > 0.3, "para, y la calle sigue mojada")
	Car.wet = 0.0

	_m.streamer.update_focus(Vector3(210, 0, -100))
	await _ticks(60)
	print("      lomadas: ", RoadDetail.humps)
	_check(RoadDetail.humps.size() == 1, "la lomada relevada está")
	if not RoadDetail.humps.is_empty():
		var h: Array = RoadDetail.humps.values()[0]
		var mid: Vector2 = (h[0] + h[1]) * 0.5
		var along: Vector2 = (h[1] - h[0]).normalized().orthogonal()
		_check(RoadDetail.hump_near(mid - along * 8.0, along, 11.0) and not RoadDetail.hump_near(mid - along * 8.0, -along, 11.0), "se ve de frente y no de espaldas")
	print("Fallas: ", _bad)
	quit(_bad)
