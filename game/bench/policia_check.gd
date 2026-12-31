extends SceneTree
## Policía y trabajos: denuncia, persecución, escape, detención, remis y reparto.
## Godot --headless --fixed-fps 60 --path game --script res://bench/policia_check.gd

var _bad := 0
var m: Node3D


func _initialize() -> void:
	SaveGame.path = "user://prueba_policia.json"
	_go.call_deferred()


func _check(ok: bool, what: String) -> void:
	print(("OK    " if ok else "FALLA ") + what)
	_bad += 0 if ok else 1


func _wait(s: float) -> void:
	for i in roundi(s * 60.0):
		await physics_frame


func _put(c: Car, at: Vector2) -> void:
	c.global_position = Vector3(at.x, Terrain.height_at(at.x, at.y) + 0.1, at.y)
	c.speed = 0.0
	c.velocity = Vector3.ZERO


func _go() -> void:
	seed(int(OS.get_cmdline_user_args()[0]) if OS.get_cmdline_user_args() else 7)
	m = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(m)
	await _wait(0.5)
	var p: Police = m.police
	var j: Jobs = m.jobs
	_check(p != null and j != null, "hay policía y trabajos")
	# a pie: denuncia, llegan, baja un policía y detiene
	var me := Vector2(m.player.global_position.x, m.player.global_position.z)
	var road := p.graph.nearest(me)
	m.player.global_position = Vector3(road.x, Terrain.height_at(road.x, road.y) + 0.1, road.y) + Vector3(0.0, 0.0, 0.0)
	p.crime(1)
	_check(p.level == 1, "un delito da una estrella")
	p.crime(1)
	_check(p.level == 1, "otro enseguida no suma")
	var got := [false]
	p.arrested.connect(func(_f: int) -> void: got[0] = true)
	var near := INF
	var t := 0.0
	var out := false
	while t < 60.0 and not got[0]:
		await _wait(0.25)
		t += 0.25
		m.player.health.hp = m.player.health.max_hp
		out = out or not p.cops.is_empty()
		if t > 40.0 and fmod(t, 4.0) == 0.0:
			var say := "      %.0f s: nivel %d, quieto %.1f, vel %.1f" % [t, p.level, p._hold, m.player.velocity.length()]
			for a in p.cops:
				say += ", policía a %.1f m modo %d vida %.0f" % [a.global_position.distance_to(m.player.global_position), a.mode, a.health.hp]
			for c in p.patrols:
				say += ", móvil a %.0f m a %.1f m/s" % [c.global_position.distance_to(m.player.global_position), c.moving()]
			print(say)
		for c in p.patrols:
			if is_instance_valid(c):
				near = minf(near, c.global_position.distance_to(m.player.global_position))
	_check(near < 20.0, "el patrullero llega (%.0f m)" % near)
	_check(out, "baja un policía")
	_check(got[0], "quieto te detienen (%.0f s)" % t)
	var had: int = m.wallet.balance
	await _wait(2.5)
	_check(p.level == 0 and p.patrols.is_empty(), "detenido se termina la búsqueda")
	_check(m.wallet.balance < had, "cobra la multa (%d -> %d)" % [had, m.wallet.balance])
	await _wait(1.0)
	# escape
	p.crime(2)
	_check(p.level == 2, "delito grave da dos estrellas")
	var lost := [false]
	p.escaped.connect(func() -> void: lost[0] = true)
	t = 0.0
	p._send = 999.0
	p._found = true
	while t < 30.0 and not lost[0]:
		await _wait(0.5)
		t += 0.5
	_check(lost[0] and p.level == 0, "sin que te vean los perdés (%.0f s)" % t)
	# remis
	_put(m.car, p.graph.nearest(road))
	m._set_driving(true)
	await _wait(0.3)
	for bike: bool in [false, true]:
		var tag := "reparto" if bike else "remis"
		if bike:
			m._set_driving(false)
			var c := Car.new()
			c.def = load("res://vehicles/defs/moto110.tres")
			m.add_child(c)
			_put(c, road)
			m.car = c
			m._set_driving(true)
			await _wait(0.2)
		j.toggle(m.car, 0)
		_check(j.state == Jobs.PICK and j.goal != Vector2.INF, tag + ": da un viaje")
		_put(m.car, j.goal)
		await _wait(0.4)
		_check(j.state == Jobs.DROP and j.fare > 1900, tag + ": sube y pone precio (%d)" % j.fare)
		had = m.wallet.balance
		_put(m.car, j.goal)
		await _wait(0.4)
		_check(m.wallet.balance >= had + j.fare, tag + ": paga con propina (%d)" % (m.wallet.balance - had))
		await _wait(3.0)
		_check(j.state == Jobs.PICK, tag + ": sigue otro viaje")
		j.toggle(m.car, 0)
		_check(j.state == Jobs.OFF and m.missions.job_at == Vector2.INF, tag + ": se deja con J")
	# persecución manejando: que lleguen de verdad por las calles
	m.car.health.hp = m.car.health.max_hp
	var reached := 0
	for k in 3:
		p.clear(true)
		await _wait(0.2)
		p.crime(1)
		p._send = 0.0
		t = 0.0
		var d := INF
		while t < Police.ARRIVE_S and d > 12.0 and p.level > 0:
			await _wait(0.25)
			t += 0.25
			for c in p.patrols:
				if is_instance_valid(c):
					d = minf(d, c.global_position.distance_to(m.car.global_position))
		print("      persecución %d: llegó a %.0f m en %.0f s" % [k, d, t])
		reached += 1 if d <= 12.0 else 0
	_check(reached == 3, "los patrulleros encuentran el camino (%d de 3)" % reached)
	print("Fallas: %d" % _bad)
	quit(1 if _bad else 0)
