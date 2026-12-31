class_name Party
extends Node3D
## Fiesta en los tres salones con interior: de 20 a 22 la gente está sentada; de 22 a 6 suena la música y la mayoría baila.
## La música existe a menos de HEAR m; la gente, sólo cerca del jugador. La música sale de los parlantes dibujados en cada lugar.

enum Hour { CLOSED, DINNER, DANCE }

const NEAR := 75.0            ## a esta distancia llega la gente
const GONE := 95.0
const HEAR := 300.0           ## alcance de los parlantes: a dos cuadras (200 m) todavía se oye bajito
const LOUD := 25.0            ## cuanto más grande, más lejos llega (m)
const VOLUME_DB := 0.0
const BPM := 96.0
const SPACING := 1.35         ## entre los que bailan (m)
const BUS := "Fiesta"

## Medidas en los ejes de cada obra (x a la derecha, z hacia la calle). "in" = paredes [x0, x1, z0, z1]; "floor" = pista;
## "round" = mesas [x, z, sillas, radio de la silla, giro]; "sofa" = [x, z, hacia dónde mira en x y z]; "spk" = parlantes [x, alto, z].
const PLACES := [
	{"name": "Valkiria", "o": Vector2(666.358, 1302.736), "r": Vector2(0.785311, 0.619102), "y": 0.30, "in": [12.4, 25.8, -25.6, -13.2],
		"floor": [17.3, 24.6, -22.5, -20.2], "chair": 0.475, "back": 0.5,
		"round": [[18.0, -15.2, 7, 1.02, 0.3], [21.1, -15.2, 7, 1.02, 0.3], [18.0, -18.35, 7, 1.02, 0.3], [21.1, -18.35, 7, 1.02, 0.3], [24.1, -18.35, 7, 1.02, 0.3]],
		"spk": [[21.75, 1.3, -24.4], [25.1, 1.3, -23.0]], "dinner": 14, "dance": 9, "rest": 6},
	{"name": "Barceló", "o": Vector2(1178.3, 1994.9), "r": Vector2(0.53435848, 0.84525796), "y": 0.39, "in": [6.65, 22.55, -23.75, -2.45],
		"floor": [11.9, 18.0, -18.0, -10.2], "chair": 0.42, "back": 0.5, "sofa_y": 3.30,
		"sofa": [[21.25, -3.4], [20.4, -3.4], [19.55, -3.4], [18.7, -3.4], [16.8, -3.4], [15.95, -3.4], [15.1, -3.4], [14.25, -3.4], [12.3, -3.4], [11.45, -3.4], [10.6, -3.4], [9.75, -3.4]],
		"spk": [[9.35, 2.6, -13.5], [9.35, 2.6, -17.9], [21.9, 5.1, -9.2]], "dinner": 10, "dance": 14, "rest": 7},
	{"name": "Salón de piedra", "o": Vector2(252.8, 764.8), "r": Vector2(0.9394, 0.3429), "y": 0.75, "in": [-25.0, -7.0, -25.0, -12.5],
		"floor": [-15.9, -12.0, -21.6, -15.0], "chair": 0.48, "back": 0.5,
		"round": [[-22.4, -19.8, 6, 1.32, 0.35], [-22.4, -15.4, 6, 1.32, 0.35], [-18.2, -20.0, 6, 1.32, 0.35], [-18.4, -15.8, 6, 1.32, 0.35], [-9.6, -19.8, 6, 1.32, 0.35], [-9.6, -15.4, 6, 1.32, 0.35]],
		"spk": [[-21.2, 1.3, -24.0], [-10.8, 1.3, -24.0]], "dinner": 14, "dance": 10, "rest": 6},
]

var day: DayNight
var radio: CarRadio
var seats: Array[Seat] = []   ## los de la red de vecinos: algunos son sillas de estos salones
var now := {}                 ## salón que se oye ({} = ninguno)
var near := false             ## el jugador está cerca y hay gente
var box := SongBox.new()
var _cam: Camera3D
var _spots: Array = []        ## salón activo: [lugar del mundo, giro, alto del asiento, punto que mira]
var _cast: Array = []
var _t := 0.0
var _wait := 0.0              ## segundos esperando que el jugador mire para otro lado
var _rush := false            ## acaba de llegar o cambió la hora de golpe: se acomodan ya
var _hour := -1.0
var _beat := 0.0
var _speakers: Array[AudioStreamPlayer3D] = []
var _low: AudioEffectLowPassFilter
var _level := 0.0             ## 0 callada, 1 a pleno
var _inside := 0.0            ## 0 escuchando desde afuera, 1 adentro


func _ready() -> void:
	add_child(box)
	box.arrived.connect(_try_play)
	if AudioServer.get_bus_index(BUS) < 0:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, BUS)
		AudioServer.add_bus_effect(AudioServer.bus_count - 1, AudioEffectLowPassFilter.new())
		var top := AudioEffectHardLimiter.new()      # varios parlantes juntos no saturan
		top.ceiling_db = -2.0
		AudioServer.add_bus_effect(AudioServer.bus_count - 1, top)
	_low = AudioServer.get_bus_effect(AudioServer.get_bus_index(BUS), 0) as AudioEffectLowPassFilter


static func at_hour(h: float) -> Hour:
	if h >= 22.0 or h < 6.0:
		return Hour.DANCE
	return Hour.DINNER if h >= 20.0 else Hour.CLOSED


static func world(d: Dictionary, x: float, z: float, y := 0.0) -> Vector3:
	var r: Vector2 = d["r"]
	var o: Vector2 = d["o"]
	var p := o + r * x + Vector2(-r.y, r.x) * z
	return Vector3(p.x, Terrain.height_at(o.x, o.y) + y, p.y)


static func center(d: Dictionary) -> Vector3:
	var b: Array = d["in"]
	return world(d, (float(b[0]) + float(b[1])) * 0.5, (float(b[2]) + float(b[3])) * 0.5, 1.0)


static func is_inside(d: Dictionary, p: Vector3) -> bool:
	var r: Vector2 = d["r"]
	var to := Vector2(p.x, p.z) - (d["o"] as Vector2)
	var x := to.dot(r)
	var z := to.dot(Vector2(-r.y, r.x))
	var b: Array = d["in"]
	return x > float(b[0]) and x < float(b[1]) and z > float(b[2]) and z < float(b[3])


func guests(dancing: bool) -> Array[Guest]:
	var out: Array[Guest] = []
	for n in get_children():
		if n is Guest and not n.is_queued_for_deletion() and ((n as Guest).chair <= 0.0) == dancing:
			out.append(n)
	return out


## Llamar cada cuadro físico con la posición del jugador o de su auto.
func update_focus(pos: Vector3, cam: Camera3D, delta: float) -> void:
	_cam = cam
	if not now.is_empty() and pos.distance_to(center(now)) > HEAR + 20.0:
		_leave()
	if now.is_empty():
		for d: Dictionary in PLACES:
			if pos.distance_to(center(d)) < HEAR:
				_arrive(d)
	if now.is_empty():
		return
	var gap := pos.distance_to(center(now))
	if not near and gap < NEAR:
		near = true
		_rush = true
	elif near and gap > GONE:
		near = false
		_empty()
	if _hour >= 0.0 and absf(wrapf(day.hour - _hour, -12.0, 12.0)) > 0.3:
		_rush = true
	_hour = day.hour
	_beat += delta * BPM / 60.0
	var ear := cam.global_position if cam else pos
	for n in get_children():
		if n is Guest:
			(n as Guest).far = ear.distance_to((n as Guest).global_position)
			(n as Guest).party_step(_beat)
	_music(ear, delta)
	_t -= delta
	if near and _t <= 0.0:
		_t = 0.06 if _rush else 0.4
		_arrange()


func _arrive(d: Dictionary) -> void:
	now = d
	_hour = -1.0
	_spots = _layout(d)
	for s: Array in d["spk"]:
		var p := AudioStreamPlayer3D.new()
		p.bus = BUS
		p.position = world(d, s[0], s[2], s[1])
		p.unit_size = LOUD
		p.max_distance = HEAR
		p.attenuation_filter_cutoff_hz = 20500.0
		add_child(p)
		_speakers.append(p)
	_speakers[0].finished.connect(_try_play)


func _leave() -> void:
	now = {}
	near = false
	_level = 0.0
	_empty()
	for p in _speakers:
		p.queue_free()
	_speakers.clear()


func _empty() -> void:
	for n in get_children():
		if n is Guest:
			_free_seat(n)
			n.queue_free()


## Todos los lugares del salón: las sillas y después la pista.
func _layout(d: Dictionary) -> Array:
	var out: Array = []
	for m: Array in d.get("round", []):
		var c := world(d, m[0], m[1], float(d["y"]))
		for i in int(m[2]):
			var a := TAU * i / int(m[2]) + float(m[4])
			var reach := float(m[3]) - float(d["back"])          # el cuerpo sentado queda medio metro detrás de los pies
			var p := world(d, float(m[0]) + reach * cos(a), float(m[1]) + reach * sin(a), float(d["y"]))
			out.append([p, atan2(p.x - c.x, p.z - c.z), float(d["chair"]), c + Vector3.UP])
	for s: Array in d.get("sofa", []):
		var p := world(d, s[0], float(s[1]) , float(d["sofa_y"]))
		var look := world(d, s[0], float(s[1]) - 1.0, float(d["sofa_y"])) - p
		out.append([p, atan2(-look.x, -look.z), float(d["chair"]), p + look + world(d, 1.5, 0.0) - world(d, 0.0, 0.0)])
	var f: Array = d["floor"]
	var mid := world(d, (float(f[0]) + float(f[1])) * 0.5, (float(f[2]) + float(f[3])) * 0.5, float(d["y"]))
	var row := 0
	var z := float(f[2])
	while z <= float(f[3]) + 0.01:
		var x := float(f[0]) + (SPACING * 0.5 if row % 2 else 0.0)
		while x <= float(f[1]) + 0.01:
			var p := world(d, x + randf_range(-0.12, 0.12), z + randf_range(-0.12, 0.12), float(d["y"]))
			var to := mid - p
			out.append([p, atan2(-to.x, -to.z) + randf_range(-0.7, 0.7), 0.0, Vector3.INF])
			x += SPACING
		z += SPACING * 0.87
		row += 1
	return out


## Trae o despide a uno por vez, sin que se vea aparecer ni desaparecer.
func _arrange() -> void:
	var hour := at_hour(day.hour)
	var sit := guests(false)
	var move := guests(true)
	var want_sit: int = now["dinner"] if hour == Hour.DINNER else (now["rest"] if hour == Hour.DANCE else 0)
	var want_move: int = now["dance"] if hour == Hour.DANCE else 0
	if sit.size() == want_sit and move.size() == want_move:
		_rush = false
		_wait = 0.0
		return
	_wait += 0.4
	var out: Array[Guest] = []
	if sit.size() > want_sit:
		out.append_array(sit)
	if move.size() > want_move:
		out.append_array(move)
	out.shuffle()
	for g in out:
		if _unseen(g.global_position):
			_free_seat(g)
			g.queue_free()
			_wait = 0.0
			return
	var used := {}
	for g in sit + move:
		used[g.place] = true
	var free := range(_spots.size()).filter(func(i: int) -> bool:
		return not used.has(i) and (sit.size() < want_sit if float(_spots[i][2]) > 0.0 else move.size() < want_move))
	free.shuffle()
	for i: int in free:
		var s: Array = _spots[i]
		if not _unseen(s[0]):
			continue
		var chair := _shared(s[0]) if float(s[2]) > 0.0 else null
		if chair and not chair.is_free():
			continue
		_bring(i, s, chair)
		_wait = 0.0
		return


func _bring(i: int, s: Array, chair: Seat) -> void:
	if _cast.is_empty():                  # por turno y mezclados, así no hay tres iguales
		_cast = Pedestrians.CAST.duplicate()
		_cast.shuffle()
	var who: Array = _cast.pop_back()
	var g := Guest.new()
	g.model = who[0]
	g.display_name = who[1]
	g.home = s[0]
	g.face = s[1]
	g.chair = s[2]
	g.friend = s[3]
	g.place = i
	add_child(g)
	if chair:
		chair.who = g


## La silla de la red de vecinos que está en ese mismo lugar, si hay.
func _shared(p: Vector3) -> Seat:
	for s in seats:
		if s.feet.distance_squared_to(p) < 0.5:
			return s
	return null


func _free_seat(g: Guest) -> void:
	for s in seats:
		if is_same(s.who, g):
			s.who = null


func _unseen(p: Vector3) -> bool:
	if _rush or _cam == null:
		return true
	var head := p + Vector3.UP * 1.3
	var d := _cam.global_position.distance_to(head)
	if d > 45.0 or not _cam.is_position_in_frustum(head) and not _cam.is_position_in_frustum(p + Vector3.UP * 0.3):
		return true
	if _wait > 15.0 and d > 7.0:          # el jugador no deja de mirar: se cambia igual
		return true
	var q := PhysicsRayQueryParameters3D.create(_cam.global_position, head, CellBuilder.WORLD_LAYER)
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	return not hit.is_empty() and (hit["position"] as Vector3).distance_to(head) > 1.2


func _music(ear: Vector3, delta: float) -> void:
	var on := at_hour(day.hour) == Hour.DANCE
	_level = move_toward(_level, 1.0 if on else 0.0, delta / 3.0)
	_inside = move_toward(_inside, 1.0 if is_inside(now, ear) else 0.0, delta * 1.6)
	if on and not _speakers[0].playing:
		_try_play()
	elif _level <= 0.0:
		for p in _speakers:
			p.stop()
	# desde afuera pasan los graves y poco más
	_low.cutoff_hz = lerpf(1400.0, 20500.0, _inside * _inside)
	var db := VOLUME_DB + lerpf(-3.0, 0.0, _inside) + linear_to_db(maxf(_level, 0.001)) - (12.0 if radio and radio.sounding() else 0.0)
	for p in _speakers:
		p.volume_db = db
		p.max_db = db          # de cerca no pasa de esto


## La misma canción en todos los parlantes a la vez. Al llegar ya va por la mitad: la fiesta empezó antes.
func _try_play() -> void:
	if now.is_empty() or at_hour(day.hour) != Hour.DANCE or _speakers[0].playing:
		return
	var s := box.take()
	if s == null:
		return
	var from := s.get_length() * randf_range(0.1, 0.5) if _level < 0.2 else 0.0
	for p in _speakers:
		p.stream = s
		p.play(from)
