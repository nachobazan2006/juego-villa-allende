extends SceneTree
## Prueba del tráfico sobre el juego real:
##   Godot --headless --fixed-fps 60 --path game --script res://bench/traffic_check.gd
## `-- --shots=C:/ruta` (con ventana) guarda capturas; `-- --segundos=60` cambia cuánto lo observa.


## Cuenta los errores del motor y de los scripts durante la prueba.
class Errors extends Logger:
	var count := 0

	func _log_error(_function: String, _file: String, _line: int, _code: String, _rationale: String,
			_editor_notify: bool, error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
		if error_type != ERROR_TYPE_WARNING:
			count += 1


var _errors := Errors.new()
var _main: Node
var _fails := 0
var _shots := ""
var _secs := 60
var _seed := 7
var _count := 0        ## autos del juego normal


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			_shots = a.get_slice("=", 1)
		elif a.begins_with("--segundos="):
			_secs = a.get_slice("=", 1).to_int()
		elif a.begins_with("--semilla="):
			_seed = a.get_slice("=", 1).to_int()
	_run.call_deferred()


func _check(ok: bool, what: String) -> void:
	print(("OK    " if ok else "FALLA ") + what)
	if not ok:
		_fails += 1


func _ticks(n: int) -> void:
	for i in n:
		await physics_frame


func _shot(file: String) -> void:
	if _shots != "":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(_shots.path_join(file + ".png"))


func _run() -> void:
	seed(_seed)
	OS.add_logger(_errors)
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(_main)
	await _ticks(10)
	var t: Traffic = _main.get("traffic")
	var player: Player = _main.get("player")
	player.invulnerable = true
	_count = t.count
	(_main.get("rig") as Node).set_process_unhandled_input(false)
	var net := t.net
	_check(net.points.size() > 100, "hay carriles (%d)" % net.points.size())
	var dead := 0
	for n in net.next:
		if n.is_empty():
			dead += 1
	_check(dead == 0, "ningún carril sin salida")

	# Los carriles y sus curvas no atraviesan paredes, árboles ni estacionados (sólo lo que está cargado).
	var space := (_main as Node3D).get_world_3d().direct_space_state
	var box := BoxShape3D.new()
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	q.collision_mask = CellBuilder.WORLD_LAYER | Car.CAR_LAYER
	var skip: Array[RID] = [(_main.get("car") as Car).get_rid()]
	for c: Car in t.get_children():
		skip.append(c.get_rid())
	q.exclude = skip
	var hits := 0
	for l in net.points.size():
		var p := net.points[l].duplicate()
		var j := net.join(l, net.next[l][0])
		p.resize(p.size() - j.drop)
		p.append_array(j.curve)
		for i in p.size() - 1:
			var seg := p[i + 1] - p[i]
			if seg.length() < 0.1:
				continue
			box.size = Vector3(1.85, 0.8, seg.length())
			var mid := (p[i] + p[i + 1]) * 0.5
			q.transform = Transform3D(Basis(Vector3.UP, atan2(-seg.x, -seg.y)), Vector3(mid.x, 0.9, mid.y))
			var r := space.intersect_shape(q, 1)
			if not r.is_empty():
				hits += 1
				if hits <= 12:
					print("  tapado: carril %d punto %d en %s por %s" % [l, i, mid, (r[0]["collider"] as Node).name])
	# control: corridos 5 m al costado sí tienen que tocar cosas
	var control := 0
	for l in range(0, net.points.size(), 6):
		var p := net.points[l]
		for i in p.size() - 1:
			var seg := p[i + 1] - p[i]
			box.size = Vector3(1.85, 0.8, seg.length())
			var mid := (p[i] + p[i + 1]) * 0.5 + Vector2(-seg.y, seg.x).normalized() * 5.0
			q.transform = Transform3D(Basis(Vector3.UP, atan2(-seg.x, -seg.y)), Vector3(mid.x, 0.9, mid.y))
			control += space.intersect_shape(q, 1).size()
	_check(control > 20, "la prueba de obstáculos detecta (%d corridos a la vereda)" % control)
	_check(hits == 0, "carriles libres de obstáculos (%d tapados)" % hits)
	_check(t.get_child_count() >= t.count - 1, "aparecen autos (%d)" % t.get_child_count())

	# Un rato de tránsito normal.
	var worst_off := 0.0
	var crashes := [0]
	var seen: Dictionary = {}
	var moved := 0.0
	var samples := 0
	var going := 0
	var long_stop := 0
	var us := 0
	for f in _secs * 60:
		await physics_frame
		for c: Car in t.get_children():
			if c.ai == null or c.is_queued_for_deletion():
				continue
			if not seen.has(c):
				seen[c] = true
				c.crashed.connect(func(i: float) -> void:
					crashes[0] += 1
					print("  choque %.1f m/s en %s" % [i, c.global_position]))
			if f % 30 == 0:
				samples += 1
				moved += c.moving()
				if c.moving() > 0.5:
					going += 1
				if c.ai.still_t > 12.0:
					long_stop += 1
					if long_stop < 8:
						print("  parado %.0f s en %s por %s (espera %.1f)" % [c.ai.still_t, c.global_position, c.ai._blocker, c.ai._wait_t])
				var pos := Vector2(c.global_position.x, c.global_position.z)
				var a := c.ai._pts[c.ai._i - 1]
				var b := c.ai._pts[c.ai._i]
				var off := pos.distance_to(Geometry2D.get_closest_point_to_segment(pos, a, b))
				if off > 1.3:
					print("  desvío %.2f en %s a %.1f m/s, puntos %s" % [off, pos, c.speed, c.ai._pts.slice(maxi(0, c.ai._i - 3), c.ai._i + 4)])
				worst_off = maxf(worst_off, off)
		if f == 600:
			await _shot("t_calle")
	_check(crashes[0] == 0, "no chocan solos (%d)" % crashes[0])
	_check(worst_off < 1.3, "siguen su carril (peor desvío %.2f m)" % worst_off)
	_check(moved / samples > 3.5, "circulan (media %.1f km/h, andando %d%%)" % [moved / samples * 3.6, going * 100 / samples])
	_check(long_stop * 50 < samples, "casi nadie queda trabado (%d de %d)" % [long_stop, samples])
	_check(t.get_child_count() <= t.count + 1, "la cantidad se mantiene (%d)" % t.get_child_count())

	# Frena por el jugador parado en la calle y se le puede sacar el auto.
	(_main.get("people") as Pedestrians).clear()
	t.clear()
	await _ticks(5)
	var lane := -1
	for l in net.points.size():
		var p := net.points[l]
		if p.size() > 14 and not net.narrow[l].has(1) and p[2].length() < 300.0:
			lane = l
			break
	var victim := t.spawn_at(lane, 2)
	var at := net.points[lane][8]
	player.global_position = Vector3(at.x, 0.1, at.y)
	var hp := player.health.hp
	player.invulnerable = false
	await _ticks(420)
	var gap := victim.gap_to(player.global_position)
	_check(player.health.hp == hp and gap > 0.4 and gap < 6.0, "frena delante del jugador (a %.1f m)" % gap)
	await _shot("t_frena")
	player.global_position = victim.global_position - victim.global_basis.x * 1.8 + Vector3.UP * 0.1
	await _ticks(3)
	var folk: Pedestrians = _main.get("people")
	var before := folk.get_child_count()
	_main.call("_toggle_car")
	_check(folk.get_child_count() == before + 1, "el conductor se baja")
	await _ticks(240)
	_check(_main.get("driving") and _main.get("car") == victim and victim.ai == null, "se le saca el auto al conductor")
	await _ticks(40)
	await _shot("t_robo")
	Input.action_press("move_forward")
	await _ticks(60)
	Input.action_release("move_forward")
	_check(victim.kmh() > 15.0, "el auto robado responde al jugador (%.0f km/h)" % victim.kmh())
	_main.call("_set_driving", false)
	victim.global_position = Vector3(0, 60, 0)

	# Rodea un auto abandonado en su carril.
	var junk := Car.new()
	junk.def = load("res://vehicles/defs/sedan.tres")
	_main.add_child(junk)
	var j := net.points[lane][7]
	var jd := (net.points[lane][8] - j).normalized()
	junk.global_position = Vector3(j.x, 0.05, j.y)
	junk.rotation.y = atan2(-jd.x, -jd.y)
	player.global_position = Vector3(j.x, 0.1, j.y) + Vector3(-jd.y, 0, jd.x) * 9.0
	await _ticks(5)
	var c2 := t.spawn_at(lane, 1)
	await _ticks(1100)
	var past := is_instance_valid(c2) and (Vector2(c2.global_position.x, c2.global_position.z) - j).dot(jd) > 3.0 \
			or not is_instance_valid(c2) or c2.global_position.distance_to(junk.global_position) > 20.0
	_check(past, "rodea un auto abandonado")
	if not past:
		print("  quedó en ", c2.global_position, " obstáculo en ", junk.global_position, " límite ", c2.ai.limit, " a ", c2.ai._block_d)

	await _signals(t, player)

	# Dos que se dejan pasar y uno se va lejos: el otro no tiene que seguir consultándolo.
	t.clear()
	await _ticks(5)
	t.count = 0
	t.enabled = true
	player.global_position = Vector3(j.x, 0.1, j.y) + Vector3(-jd.y, 0, jd.x) * 9.0
	var a1 := t.spawn_at(lane, 1)
	var b1 := t.spawn_at(lane, 10)
	t.pass_through(a1, b1)
	b1.global_position += Vector3(0, 0, 600)
	await _ticks(60)
	_check(is_instance_valid(a1) and not is_instance_valid(b1), "el que queda lejos desaparece")
	_check(_errors.count == 0, "sin errores del motor ni de scripts (%d)" % _errors.count)
	OS.remove_logger(_errors)
	print("Fallas: %d" % _fails)
	quit(1 if _fails else 0)


## Semáforos: en rojo frena antes de la línea, espera sin impacientarse y en verde sale.
func _signals(t: Traffic, player: Player) -> void:
	var li := t.lights
	_check(li != null and li.crossings.size() > 0, "hay semáforos")
	if li == null:
		return
	var both := false
	for k in int(TrafficLights.CYCLE * 4.0):
		li._t = k * 0.25
		for x in li.crossings:
			both = both or (li.state(x, 0) != TrafficLights.RED and li.state(x, 1) != TrafficLights.RED)
	_check(not both, "nunca pasan la avenida y la transversal a la vez")
	li.set_physics_process(false)
	for x: TrafficLights.Crossing in li.crossings:
		for phase in 2:
			# todos los carriles que llegan: las dos manos de la avenida y cada lateral
			var lanes: Array[int] = []
			for l in t.net.points.size():
				var p := t.net.points[l]
				if li._by_node.get(t.net.node[l]) == x and p.size() > 6 and p[-1].distance_to(x.center) < TrafficLights.REACH \
						and (absf((p[-1] - p[-2]).normalized().dot(x.axis)) > 0.7) == (phase == 0):
					lanes.append(l)
			var side := "avenida" if phase == 0 else "transversal"
			if lanes.is_empty():
				print("  sin carril que llegue por la %s de %s" % [side, x.center])
			for lane in lanes:
				var what := "%s de %s, carril %d" % [side, x.center, lane]
				t.clear()
				(_main.get("people") as Pedestrians).clear()
				player.global_position = _lugar(t, x)
				t.count = 0
				await _ticks(5)
				li._t = fposmod(x.shift + (20.0 if phase == 0 else 5.0), TrafficLights.CYCLE)    # justo la otra en verde
				var c := t.spawn_at(lane, maxi(1, t.net.points[lane].size() - 12))
				await _ticks(900)
				var line := t.net.points[lane][-1]
				var d := Vector2(c.global_position.x, c.global_position.z).distance_to(line) if is_instance_valid(c) else -1.0
				_check(is_instance_valid(c) and c.moving() < 0.3 and d > 0.5 and d < 7.0 and c.ai.waiting, "espera en rojo, %s (a %.1f m)" % [what, d])
				li._t = fposmod(x.shift + (1.0 if phase == 0 else 21.0), TrafficLights.CYCLE)
				# lo recorrido, no la distancia a la línea: el que da la vuelta en U vuelve a quedar cerca
				var gone := 0.0
				for k in 300:
					await physics_frame
					if is_instance_valid(c):
						gone += c.moving() / 60.0
				var left := not is_instance_valid(c) or gone > 8.0
				_check(left, "sale en verde")
				if not left:
					print("  quedó en %s a %.1f m/s, límite %.1f, por %s, luz %d, tiene %d, le siguen %s" % [c.global_position, c.speed, c.ai.limit, c.ai._blocker,
							c.ai._light(c.ai._stops[0]) if not c.ai._stops.is_empty() else -1, c.ai._held, c.ai._pts.slice(c.ai._i, c.ai._i + 5)])
	li.set_physics_process(true)
	for x: TrafficLights.Crossing in li.crossings:
		await _cycles(t, player, x)
	t.count = 0


## Cuatro ciclos seguidos con tránsito en un cruce: pasan autos por las dos fases, sin choques y sin que nadie quede más de un ciclo y medio quieto.
func _cycles(t: Traffic, player: Player, x: TrafficLights.Crossing) -> void:
	t.clear()
	(_main.get("people") as Pedestrians).clear()
	player.global_position = _lugar(t, x)
	t.count = _count
	t.enabled = true
	var crashes := [0]
	var seen: Dictionary = {}
	var still: Dictionary = {}
	var inside: Dictionary = {}
	var worst := 0.0
	var worst_at := Vector3.ZERO
	var passed := 0
	for f in int(TrafficLights.CYCLE * 4.0 * 60.0):
		await physics_frame
		if f % 30 != 0:
			continue
		for c: Car in t.get_children():
			if c.ai == null or c.is_queued_for_deletion():
				continue
			if not seen.has(c):
				seen[c] = true
				c.crashed.connect(func(i: float) -> void:
					crashes[0] += 1
					print("  choque %.1f m/s en %s" % [i, c.global_position]))
			var d := Vector2(c.global_position.x, c.global_position.z).distance_to(x.center)
			if d < TrafficLights.REACH:
				inside[c] = true
			elif inside.has(c) and d > TrafficLights.REACH + 8.0:
				inside.erase(c)
				passed += 1
			still[c] = float(still.get(c, 0.0)) + 0.5 if d < 60.0 and c.moving() < 0.4 else 0.0
			if still[c] > worst:
				worst = still[c]
				worst_at = c.global_position
	_check(passed >= 4 and crashes[0] == 0 and worst < TrafficLights.CYCLE * 1.5,
			"cuatro ciclos en %s: pasan %d autos, %d choques, el que más esperó %.0f s en %s" % [x.center, passed, crashes[0], worst, worst_at])


## Lugar cerca del cruce donde el jugador no tapa ningún carril.
func _lugar(t: Traffic, x: TrafficLights.Crossing) -> Vector3:
	for r: float in [14.0, 18.0, 22.0, 26.0, 30.0]:
		for k in 16:
			var q := x.center + Vector2.from_angle(TAU * k / 16.0) * r
			var free := true
			for p in t.net.points:
				for i in p.size() - 1:
					if free and Geometry2D.get_closest_point_to_segment(q, p[i], p[i + 1]).distance_to(q) < 5.5:
						free = false
			if free:
				return Vector3(q.x, 0.1, q.y)
	return Vector3(x.center.x, 0.1, x.center.y)
