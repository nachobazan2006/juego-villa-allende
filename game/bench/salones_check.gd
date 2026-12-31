extends SceneTree
## Fiestas en los tres salones (decisión 100): a las 21 todos sentados y sin música, a las 23 pista y música que baja al alejarse, a las 7 nadie.
##   Godot --headless --path game --script res://bench/salones_check.gd [-- --solo=0]     (0 a 2: un solo salón, para correrlos a la vez)
## Sin --fixed-fps: el audio corre en tiempo real y se mide su volumen.

var _m: Node
var _fails := 0


func _initialize() -> void:
	SaveGame.path = "user://prueba_salones.json"
	_run.call_deferred()


func _check(ok: bool, what: String) -> void:
	print(("OK    " if ok else "FALLA ") + what)
	if not ok:
		_fails += 1


func _ticks(n: int) -> void:
	for i in n:
		await physics_frame


func _stand(p: Vector3) -> void:
	_m.get("streamer").load_sync(p)
	_m.get("player").global_position = p
	_m.get("missions").settle(p)


## Pico de la música en unos 3 s, medido en su canal.
func _peak() -> float:
	var bus := AudioServer.get_bus_index(Party.BUS)
	var top := -200.0
	for i in 180:
		await physics_frame
		top = maxf(top, maxf(AudioServer.get_bus_peak_volume_left_db(bus, 0), AudioServer.get_bus_peak_volume_right_db(bus, 0)))
	return top


## Los que quedaron metidos en una pared o un mueble, o fuera del salón.
func _bad(party: Party, d: Dictionary) -> int:
	var n := 0
	for g in party.guests(true):
		var q := PhysicsShapeQueryParameters3D.new()
		var c := CylinderShape3D.new()
		c.radius = 0.3
		c.height = 1.2
		q.shape = c
		q.collision_mask = CellBuilder.WORLD_LAYER
		q.transform.origin = g.home + Vector3.UP * 0.9
		if not _m.get("player").get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty() or not Party.is_inside(d, g.home):
			n += 1
	for g in party.guests(false):
		if not Party.is_inside(d, g.home):
			n += 1
	return n


func _run() -> void:
	seed(5)
	_m = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(_m)
	await _ticks(5)
	var day: DayNight = _m.get("day")
	var party: Party = _m.get("party")
	var low := AudioServer.get_bus_effect(AudioServer.get_bus_index(Party.BUS), 0) as AudioEffectLowPassFilter
	var places := Party.PLACES.duplicate()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--solo="):
			places = [Party.PLACES[int(a.get_slice("=", 1))]]
	for d: Dictionary in places:
		var name_: String = d["name"]
		var f: Array = d["floor"]
		var in_ := Party.world(d, (f[0] + f[1]) * 0.5, (f[2] + f[3]) * 0.5, float(d["y"]) + 0.1)
		day.hour = 12.0
		_stand(in_)
		await _ticks(200)
		_check(party.guests(true).size() + party.guests(false).size() == 0, "%s: de día está vacío" % name_)
		day.hour = 21.0
		await _ticks(240)
		_check(party.guests(false).size() == int(d["dinner"]) and party.guests(true).is_empty(), "%s: a las 21, %d sentados" % [name_, party.guests(false).size()])
		_check(not party._speakers[0].playing, "%s: a las 21 no hay música" % name_)
		day.hour = 23.0
		await _ticks(500)
		_check(party.guests(true).size() == int(d["dance"]) and party.guests(false).size() == int(d["rest"]),
			"%s: a las 23, %d bailan y %d sentados" % [name_, party.guests(true).size(), party.guests(false).size()])
		_check(_bad(party, d) == 0, "%s: nadie adentro de una pared o un mueble (%d)" % [name_, _bad(party, d)])
		if party.box.has_songs():
			for i in 600:
				if party._speakers[0].playing:
					break
				await physics_frame
			_check(party._speakers[0].playing, "%s: suena por %d parlantes" % [name_, party._speakers.size()])
			await _ticks(240)
			var loud := await _peak()
			_check(low.cutoff_hz > 15000.0, "%s: adentro se oye clara" % name_)
			var c := Party.center(d)
			_stand(c + Vector3(0, 0, 40.0) if d["name"] != "Barceló" else c + Vector3(-40.0, 0, 0))
			await _ticks(240)
			_check(low.cutoff_hz < 1500.0, "%s: desde afuera, apagada" % name_)
			var street := await _peak()
			var way := Vector3(0, 0, 1) if d["name"] != "Barceló" else Vector3(-1, 0, 0)
			_stand(c + way * 120.0)
			await _ticks(60)
			var block := await _peak()
			_check(party.guests(true).is_empty() and party._speakers[0].playing, "%s: a 120 m se oye, sin gente" % name_)
			_stand(c + way * 200.0)
			await _ticks(60)
			var two := await _peak()
			_check(loud > street and street > block and block > two and two > -60.0,
				"%s: baja al alejarse (adentro %.0f dB, 40 m %.0f, 120 m %.0f, 200 m %.0f)" % [name_, loud, street, block, two])
			_stand(c + way * 345.0)
			await _ticks(60)
			_check(party.now.is_empty(), "%s: a 345 m ya no suena" % name_)
		_stand(in_)
		day.hour = 6.1
		await _ticks(400)
		_check(party.guests(true).is_empty() and party.guests(false).is_empty() and not party._speakers[0].playing, "%s: a las 6 terminó" % name_)
	print("Fallas: %d" % _fails)
	quit(1 if _fails > 0 else 0)
