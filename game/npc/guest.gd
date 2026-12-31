class_name Guest
extends Pedestrian
## Invitado de una fiesta (Party): está sentado o baila en su lugar. No cuenta como vecino ni anda por la red de veredas.

const SHY := 1.0              ## el que baila le hace lugar al jugador a esta distancia
const STYLE_BEATS := 16.0

var home := Vector3.ZERO
var face := 0.0               ## hacia dónde mira (rad)
var chair := 0.0              ## alto del asiento sobre los pies (0 = baila)
var friend := Vector3.INF     ## punto que mira cuando charla
var place := -1               ## qué lugar del salón ocupa
var far := 0.0                ## distancia a la cámara, la pone Party
var _beat0 := 0.0
var _style_at := 0.0
var _talk_t := 0.0
var _shock := 0.0
var _push := Vector3.ZERO


func _ready() -> void:
	super()
	global_position = home
	rotation.y = face
	_beat0 = randf_range(-0.12, 0.12)
	_talk_t = randf_range(0.5, 6.0)
	if chair > 0.0:
		_visual.snap_sit(chair)
	else:
		_visual.dance = randi() % Human.DANCES
		_style_at = randf_range(4.0, STYLE_BEATS)


## `beat` = tiempos de la música que pasaron.
func party_step(beat: float) -> void:
	_visual.beat = beat + _beat0
	if chair <= 0.0 and beat > _style_at:
		_style_at = beat + STYLE_BEATS * randf_range(0.6, 1.6)
		_visual.dance = randi() % Human.DANCES


func _physics_process(delta: float) -> void:
	_shock = maxf(0.0, _shock - delta)
	if chair > 0.0:
		_chat(delta)
	else:
		_make_room(delta)
		rotation.y = lerp_angle(rotation.y, face + 0.35 * sin(_visual.beat * 0.19 + face * 5.0), clampf(delta * 3.0, 0.0, 1.0))
	_anim_dt += delta
	_frame += 1
	if _frame % (1 if far < 7.0 else (2 if far < 25.0 else 4)) == 0:
		_visual.animate(_anim_dt, 0.0, true)
		_anim_dt = 0.0


func _chat(delta: float) -> void:
	_talk_t -= delta
	if _talk_t > 0.0:
		return
	var r := randf()
	_visual.phone = "mirar" if r < 0.12 else ""
	_visual.gaze = friend if r > 0.35 and _shock <= 0.0 else Vector3.INF
	if r > 0.5:
		_visual.gesture(["manos", "manos2", "asentir", "asentir", "negar"].pick_random(), randf_range(1.5, 3.5))
	_talk_t = randf_range(3.0, 8.0)


## Se corre un paso para que la pista no sea una pared.
func _make_room(delta: float) -> void:
	var goal := Vector3.ZERO
	var p := get_tree().get_first_node_in_group("jugador") as Player
	if p and p.visible:
		var away := home - p.global_position
		away.y = 0.0
		if away.length() < SHY:
			goal = (away.normalized() if away.length() > 0.05 else global_basis.x) * minf(0.5, SHY - away.length() + 0.1)
	_push = _push.move_toward(goal, delta * 1.6)
	global_position = home + _push


## Se queja y sigue: no pelea ni sale corriendo.
func take_hit(hit: Hit) -> void:
	_shock = 3.0
	_visual.flinch(hit.kind)


func scare(_from: Vector3, _seconds: float) -> void:
	pass


func provoke(_who: Node3D) -> void:
	pass
