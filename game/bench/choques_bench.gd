extends SceneTree
## Cuenta y explica los choques del tráfico en las zonas con más cruces.
##   Godot --headless --fixed-fps 60 --path game --script res://bench/choques_bench.gd -- --semilla=1 --zonas=0,1 --segundos=120
## Por cada choque dice qué hacía cada auto. Al final: choques cada 10 minutos y cuánto circulan.

const ZONAS: Array[Vector2] = [Vector2(48.65, 814.28), Vector2(110, 835), Vector2(-513.1, 607.8), Vector2(1026.6, 1791.87),
		Vector2(-44.46, 780.06), Vector2(877, 1538), Vector2(70, -65), Vector2(1096, 1666)]
var _main: Node
var _seed := 1
var _secs := 120
var _zonas: Array = [0, 1, 2, 3, 4, 5, 6, 7]
var _hist: Dictionary = {}


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--semilla="):
			_seed = a.get_slice("=", 1).to_int()
		elif a.begins_with("--segundos="):
			_secs = a.get_slice("=", 1).to_int()
		elif a.begins_with("--zonas="):
			_zonas = Array(a.get_slice("=", 1).split(",")).map(func(s: String) -> int: return s.to_int())
	_run.call_deferred()


func _state(c: Car) -> String:
	var d := c.ai
	var p := Vector2(c.global_position.x, c.global_position.z)
	if d == null:
		return "%s sin conductor v%.1f" % [p.snapped(Vector2.ONE * 0.1), c.speed]
	var st := "-"
	if not d._stops.is_empty():
		st = "cruce %d a %.1f luz %d" % [d._stops[0].y, p.distance_to(d._pts[d._stops[0].x]), d._light(d._stops[0])]
	var b := "-"
	if is_instance_valid(d._blocker):
		b = "%s a %.1f" % [d._blocker.name, d._block_d]
	return "%s v%.1f lim%.1f tiene %d adentro %d [%s] espera %.1f quieto %.1f susto %.1f rodeo %s frena-por %s%s angosto %s rumbo %.0f" % [p.snapped(Vector2.ONE * 0.1), c.speed, d.limit,
			d._held, d._inside, st, d._wait_t, d.still_t, d.shock_t, d._detour >= d._i, b, " MOTO" if c.def.bike else "", d.in_narrow(), rad_to_deg(c.rotation.y)]


func _run() -> void:
	seed(_seed)
	_main = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(_main)
	for i in 10:
		await physics_frame
	var t: Traffic = _main.get("traffic")
	var player: Player = _main.get("player")
	player.invulnerable = true
	var normal := t.count
	var total := 0
	var moved := 0.0
	var n := 0
	var stuck := 0
	for z: int in _zonas:
		t.clear()
		(_main.get("people") as Pedestrians).clear()
		player.global_position = Vector3(ZONAS[z].x, 40.0, ZONAS[z].y)
		player.set_physics_process(false)
		t.count = normal
		t.enabled = true
		var seen: Dictionary = {}
		var hits: Dictionary = {}
		var got := [0]
		_hist.clear()
		for f in _secs * 60:
			await physics_frame
			for c: Car in t.get_children():
				if c.is_queued_for_deletion() or c.ai == null:
					continue
				if not seen.has(c):
					seen[c] = true
					c.crashed.connect(func(i: float) -> void:
						var o: Car = null
						for q in get_nodes_in_group("cars"):
							if q != c and (o == null or c.global_position.distance_to((q as Car).global_position) < c.global_position.distance_to(o.global_position)):
								o = q
						var key := "%s|%s" % [c.name if str(c.name) < str(o.name) else o.name, o.name if str(c.name) < str(o.name) else c.name]
						var now := Engine.get_physics_frames()      # `f` queda con el valor de cuando apareció el auto
						if now - int(hits.get(key, -9999)) < 180:
							return
						hits[key] = now
						got[0] += 1
						print("CHOQUE zona %d t%.1f %.1f m/s" % [z, Engine.get_physics_frames() / 60.0, i])
						for w: Car in [c, o]:
							print("   ", w.name, " ", _state(w), " parado" if w.parked else "")
							for h: String in _hist.get(w, []):
								print("        ", h))
				if f % 20 == 0:
					var h: Array = _hist.get_or_add(c, [])
					h.append("%.1f %s" % [f / 60.0, _state(c)])
					if h.size() > 8:
						h.pop_front()
					n += 1
					moved += c.moving()
					if c.ai.still_t > 12.0:
						stuck += 1
		total += got[0]
		print("ZONA %d: %d choques en %d s" % [z, got[0], _secs])
	print("TOTAL %d choques en %d s | media %.1f km/h | trabados %.2f%%" % [total, _secs * _zonas.size(), moved / maxi(n, 1) * 3.6, 100.0 * stuck / maxi(n, 1)])
	quit()
