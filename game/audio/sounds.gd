class_name Sounds
extends Node3D
## Todos los sonidos menos la radio. Los archivos los hace tools/audio/make_sounds.py.
## Pocas voces a la vez: los motores suenan sólo en los autos más cercanos.

const LOOPS: Array[String] = ["motor", "derrape", "bocina", "bocina_grave", "dia", "noche", "lluvia"]
const SHOTS: Array[String] = ["trueno", "choque", "golpe", "aire", "paso1", "paso2", "paso3", "puerta", "mision", "mision_ok", "mision_mal",
	"benteveo", "paloma", "chicharras", "perro", "motito", "colectivo", "cortadora", "campana", "silbato"]
## Vida del barrio: [sonido, hora desde, hasta, peso, volumen, distancia mínima y máxima, altura].
const LIFE := [
	["benteveo", 6.0, 20.0, 5, -7.0, 14.0, 45.0, 6.0], ["paloma", 6.5, 19.0, 3, -10.0, 14.0, 40.0, 6.0],
	["chicharras", 11.0, 20.0, 5, -14.0, 15.0, 45.0, 5.0], ["perro", 0.0, 24.0, 3, -6.0, 40.0, 85.0, 0.6],
	["motito", 7.0, 24.0, 2, -6.0, 60.0, 100.0, 0.6], ["colectivo", 6.0, 23.0, 1, -4.0, 70.0, 110.0, 1.0],
	["cortadora", 9.0, 19.0, 1, -9.0, 60.0, 100.0, 0.4],
]
const LIFE_VOICES := 3
const CHURCH := Vector3(-467, 18, 422)      ## Parroquia Nuestra Señora del Carmen (OSM): campanas a las 12 y a las 19
const VOICES := 10
const ENGINES := 5
const HEAR := 55.0                  ## m a los que deja de oírse un motor ajeno
const GEARS := [0.0, 6.0, 12.0, 19.0, 27.0, 60.0]   ## m/s de cada cambio
const PATIENCE := 2.5               ## s antes de que te toquen bocina

var player: Player
var weather: Weather
var day: DayNight
var traffic: Traffic
var car: Car                         ## el que maneja el jugador (null = a pie)
var honks := 0                       ## bocinazos de otros (para las pruebas)
var _s: Dictionary = {}
var _voices: Array[AudioStreamPlayer3D] = []
var _next := 0
var _engines: Array[AudioStreamPlayer3D] = []
var _of: Array[Car] = []
var _own: AudioStreamPlayer
var _skid: AudioStreamPlayer
var _horn: AudioStreamPlayer
var _ui: AudioStreamPlayer
var _day_p: AudioStreamPlayer
var _night_p: AudioStreamPlayer
var _rain_p: AudioStreamPlayer
var _boom: AudioStreamPlayer
var _pick_t := 0.0
var _life: Array[AudioStreamPlayer3D] = []
var _bell: AudioStreamPlayer3D
var _life_t := 3.0
var _hour := -1.0
var pitches: Array[Vector3] = [Vector3.ZERO, Vector3(-377, 0, -123), Vector3(-193, 0, 968)]     ## Poli y canchas de OSM: silbato de las prácticas
var _rev := 0.0
var _stride := 0.0
var _foot := 0
var _air := false
var _honk_t: Dictionary = {}         ## auto -> segundos hasta poder tocar de nuevo


func _ready() -> void:
	for n in LOOPS + SHOTS:
		var w := load("res://audio/%s.wav" % n) as AudioStreamWAV
		if n in LOOPS:
			w.loop_mode = AudioStreamWAV.LOOP_FORWARD
			w.loop_begin = 0
			w.loop_end = roundi(w.get_length() * w.mix_rate)
		_s[n] = w
	for i in VOICES:
		_voices.append(_make3d(9.0, 90.0))
	for i in ENGINES:
		var e := _make3d(5.0, HEAR)
		e.stream = _s["motor"]
		_engines.append(e)
		_of.append(null)
	for i in LIFE_VOICES:
		_life.append(_make3d(12.0, 130.0))
	_bell = _make3d(70.0, 650.0)
	_bell.stream = _s["campana"]
	_own = _make("motor")
	_skid = _make("derrape")
	_horn = _make("bocina")
	_ui = _make("mision")
	_day_p = _make("dia")
	_night_p = _make("noche")
	_rain_p = _make("lluvia")
	_boom = _make("trueno")
	_boom.volume_db = -6.0


func setup(p: Player, d: DayNight, t: Traffic, m: MissionRunner) -> void:
	player = p
	day = d
	traffic = t
	p.swung.connect(func() -> void: play("aire", p.global_position + Vector3.UP, -12.0, randf_range(0.9, 1.15)))
	p.hit_landed.connect(func(n: Node3D) -> void: _punch(n))
	p.health.damaged.connect(func(_h: Hit) -> void: play("golpe", p.global_position + Vector3.UP, -2.0, randf_range(0.7, 0.8)))
	m.started.connect(func() -> void: _jingle("mision"))
	m.finished.connect(func(ok: bool) -> void: _jingle("mision_ok" if ok else "mision_mal"))
	if t:
		t.child_entered_tree.connect(_listen)
		for c in t.get_children():
			_listen(c)


func _make3d(unit: float, far: float) -> AudioStreamPlayer3D:
	var a := AudioStreamPlayer3D.new()
	a.unit_size = unit
	a.max_distance = far
	a.attenuation_filter_cutoff_hz = 9000.0
	add_child(a)
	return a


func _make(n: String) -> AudioStreamPlayer:
	var a := AudioStreamPlayer.new()
	a.stream = _s[n]
	add_child(a)
	return a


## Un sonido suelto en un lugar.
func play(n: String, at: Vector3, db := 0.0, pitch := 1.0) -> void:
	var v := _voices[_next]
	_next = (_next + 1) % VOICES
	v.stream = _s[n]
	v.volume_db = db
	v.pitch_scale = pitch
	v.global_position = at
	v.play()


## Piña a una persona o a la chapa; el que maneja contesta con la bocina.
func _punch(n: Node3D) -> void:
	var c := n as Car
	if c == null:
		play("golpe", n.global_position + Vector3.UP, 0.0, randf_range(0.9, 1.1))
		return
	play("choque", c.nearest(player.global_position) + Vector3.UP, -9.0, randf_range(1.5, 1.8))
	if c.ai:
		honk(c)


func _jingle(n: String) -> void:
	_ui.stream = _s[n]
	_ui.volume_db = -8.0
	_ui.play()


func _listen(n: Node) -> void:
	var c := n as Car
	if c and not c.has_meta("suena"):
		c.set_meta("suena", true)
		c.crashed.connect(_on_crash.bind(c))
		c.ran_over.connect(_on_ran_over)


func _on_crash(impact: float, c: Car) -> void:
	play("choque", c.global_position + Vector3.UP * 0.5, clampf(-14.0 + impact, -10.0, 3.0), randf_range(0.85, 1.15))


func _on_ran_over(t: Node3D) -> void:
	play("golpe", t.global_position + Vector3.UP, 2.0, 0.6)


## Al subir o bajar de un auto (null = a pie).
func set_car(c: Car) -> void:
	var old := car
	car = c
	var any := c if c else old
	if any:
		play("puerta", any.global_position + Vector3.UP, -3.0, randf_range(0.92, 1.05))
	if c:
		_listen(c)
		_rev = 0.0
	for i in ENGINES:
		if _of[i] == c:
			_drop(i)


func _physics_process(delta: float) -> void:
	_ambience()
	_neighborhood(delta)
	_driving(delta)
	_steps(delta)
	_pick_t -= delta
	if _pick_t <= 0.0:
		_pick_t = 0.25
		_choose()
		_impatient(0.25)
	for i in ENGINES:
		var c := _of[i]
		if c == null:
			continue
		if not is_instance_valid(c):
			_drop(i)
			continue
		_engines[i].global_position = c.global_position + Vector3.UP * 0.5
		_engines[i].pitch_scale = lerpf(_engines[i].pitch_scale, revs(c.moving()) * c.def.engine_pitch, clampf(delta * 6.0, 0.0, 1.0))


func rumble() -> void:
	_boom.pitch_scale = randf_range(0.85, 1.1)
	_boom.play()


func _ambience() -> void:
	# de noche grillos, de día pájaros; adentro del auto se oyen menos
	var base := -17.0 if car == null else -27.0
	var dry := 1.0 - (weather.rain if weather else 0.0)
	_blend(_day_p, base, (1.0 - day.night) * dry)
	_blend(_night_p, base, day.night * dry)
	_blend(_rain_p, -15.0 if car == null and not (weather and weather.covered()) else -21.0, 1.0 - dry)


## Cada tanto, algo del barrio según la hora; nunca más de LIFE_VOICES a la vez.
func _neighborhood(delta: float) -> void:
	var h := day.hour
	if _hour >= 0.0:
		for at: float in [12.0, 19.0]:
			if _hour < at and h >= at:
				_bell.global_position = CHURCH
				_bell.play()
	_hour = h
	_life_t -= delta
	if _life_t > 0.0:
		return
	_life_t = randf_range(4.0, 11.0)
	var free := _life.filter(func(p: AudioStreamPlayer3D) -> bool: return not p.playing)
	if free.is_empty():
		return
	var from := car.global_position if car else player.global_position
	var v := free[0] as AudioStreamPlayer3D
	if h > 9.0 and h < 21.0 and randf() < 0.3:
		for p in pitches:
			if p.distance_to(from) < 90.0:
				_emit(v, "silbato", p + Vector3.UP, -8.0)
				return
	var total := 0
	var can: Array = []
	for e: Array in LIFE:
		if h >= float(e[1]) and h < float(e[2]) and not _life.any(func(p: AudioStreamPlayer3D) -> bool: return p.playing and p.stream == _s[e[0]]):
			can.append(e)
			total += int(e[3])
	var k := randi() % maxi(total, 1)
	for e: Array in can:
		k -= int(e[3])
		if k < 0:
			var a := randf() * TAU
			_emit(v, e[0], from + Vector3(cos(a), 0, sin(a)) * randf_range(e[5], e[6]) + Vector3.UP * float(e[7]), e[4])
			return


func _emit(v: AudioStreamPlayer3D, n: String, at: Vector3, db: float) -> void:
	v.stream = _s[n]
	v.global_position = at
	v.volume_db = db - (8.0 if car else 0.0)
	v.pitch_scale = randf_range(0.93, 1.07)
	v.play()


func _blend(p: AudioStreamPlayer, db: float, k: float) -> void:
	p.volume_db = db + linear_to_db(maxf(k, 0.001))
	if (k > 0.01) != p.playing:
		p.playing = k > 0.01


## Tono del motor según la velocidad: sube y cae con cada cambio.
static func revs(v: float) -> float:
	for i in range(1, GEARS.size()):
		var a: float = GEARS[i - 1]
		var b: float = GEARS[i]
		if v < b:
			var k := (v - a) / (b - a)
			return 0.62 + 0.95 * k if i == 1 else 0.98 + 0.62 * k
	return 1.6


func _driving(delta: float) -> void:
	var on := car != null and not car.is_wrecked()
	if on != _own.playing:
		_own.playing = on
	var gas := absf(Input.get_axis("move_back", "move_forward")) if on else 0.0
	if on:
		_rev = lerpf(_rev, revs(absf(car.speed)) + 0.12 * gas, clampf(delta * 7.0, 0.0, 1.0))
		_own.pitch_scale = maxf(_rev, 0.4) * car.def.engine_pitch
		_own.volume_db = move_toward(_own.volume_db, -13.0 if gas > 0.1 else -18.0, delta * 20.0)
	# goma: cuando el auto se va de costado o frena fuerte
	var slip := 0.0
	if car:
		var v := Vector3(car.velocity.x, 0.0, car.velocity.z)
		slip = clampf((absf(v.dot(car.global_basis.x)) - 2.0) / 5.0, 0.0, 1.0)
		if car.is_on_floor() and car.moving() > 6.0:
			var brake := Input.is_action_pressed("jump") or car.speed * Input.get_axis("move_back", "move_forward") < -5.0
			slip = maxf(slip, 0.6 if brake else 0.0)
		else:
			slip *= 0.3
	if slip > 0.05:
		if not _skid.playing:
			_skid.play()
		_skid.volume_db = linear_to_db(slip) - 13.0
		_skid.pitch_scale = 0.9 + 0.2 * slip
	elif _skid.playing:
		_skid.stop()
	var beep := car != null and Input.is_action_pressed("horn")
	if beep != _horn.playing:
		_horn.volume_db = -11.0
		_horn.playing = beep


func _steps(delta: float) -> void:
	if car or not player.visible:
		return
	var floor_now := player.is_on_floor()
	var v := Vector2(player.velocity.x, player.velocity.z).length()
	if floor_now and _air:
		_step(-8.0)
	_air = not floor_now
	if not floor_now or v < 0.6:
		_stride = 0.0
		return
	_stride += v * delta
	if _stride > (1.5 if v < 6.0 else 2.3):
		_stride = 0.0
		_step(-16.0 if v < 6.0 else -11.0)


func _step(db: float) -> void:
	_foot = (_foot + 1 + randi() % 2) % 3
	play("paso%d" % (_foot + 1), player.global_position, db, randf_range(0.92, 1.08))


## Reparte las voces de motor entre los autos prendidos más cercanos.
func _choose() -> void:
	var near: Array = []
	if traffic:
		var from := car.global_position if car else player.global_position
		for n in traffic.get_children():
			var c := n as Car
			if c and c.ai and c != car and not c.is_wrecked() and not c.is_queued_for_deletion():
				var d := c.global_position.distance_to(from)
				if d < HEAR:
					near.append([d, c])
		near.sort_custom(func(a: Array, b: Array) -> bool: return float(a[0]) < float(b[0]))
	near.resize(mini(near.size(), ENGINES))
	var want: Array[Car] = []
	for v: Array in near:
		want.append(v[1])
	for i in ENGINES:
		if _of[i] != null and (not is_instance_valid(_of[i]) or not _of[i] in want):
			_drop(i)
	for c in want:
		if c in _of:
			continue
		var i := _of.find(null)
		if i < 0:
			break
		_of[i] = c
		_engines[i].volume_db = -9.0
		_engines[i].pitch_scale = revs(c.moving()) * c.def.engine_pitch
		_engines[i].global_position = c.global_position
		_engines[i].play(randf() * 1.5)


func _drop(i: int) -> void:
	_of[i] = null
	_engines[i].stop()


## Los que esperan detrás del jugador (o de su auto) tocan bocina.
func _impatient(step: float) -> void:
	for k: int in _honk_t.keys():
		_honk_t[k] -= step
		if _honk_t[k] <= 0.0:
			_honk_t.erase(k)
	if traffic == null:
		return
	for n in traffic.get_children():
		var c := n as Car
		if c == null or c.ai == null or c.ai.waiting or c.ai.still_t < PATIENCE or _honk_t.has(c.get_instance_id()):
			continue
		if c.ai._blocker == null or c.ai._blocker != (car as Node3D if car else player as Node3D):
			continue
		_honk_t[c.get_instance_id()] = randf_range(3.0, 6.0)
		honk(c)


func honk(c: Car) -> void:
	honks += 1
	var v := _voices[_next]
	play("bocina_grave" if c.get_instance_id() % 3 == 0 else "bocina", c.global_position + Vector3.UP, -4.0, 0.92 + 0.04 * (c.get_instance_id() % 5))
	var long := randf_range(0.25, 0.8)
	get_tree().create_timer(long).timeout.connect(func() -> void:
		if is_instance_valid(v) and v.stream in [_s["bocina"], _s["bocina_grave"]]:
			v.stop())
