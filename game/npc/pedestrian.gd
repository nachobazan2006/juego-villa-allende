class_name Pedestrian
extends Sparring
## Vecino que camina por la red peatonal. Se corre de los autos, escapa de las peleas y, si es bravo, devuelve.

enum Mode { WALK, IDLE, FLEE, FIGHT }

const JAB := preload("res://combat/defs/1_jab.tres")
const DIRECTO := preload("res://combat/defs/2_directo.tres")
const FIGHT_DIST := 1.15
const LOSE_DIST := 16.0

var net: WalkNet
var crowd: Pedestrians
var brave := false
var mode := Mode.WALK
var walk_speed := 1.4
var run_speed := 4.8
var _prev := -1
var _to := 0
var _lane := 0.0             ## corrimiento a un costado para no ir todos en fila
var _mode_t := 0.0
var _threat: Node3D
var _threat_pos := Vector2.ZERO
var _attack: AttackDef
var _attack_t := 0.0
var _rest_t := 0.0           ## pausa entre piñas
var _already: Array[Node3D] = []
var _stuck_t := 0.0
var _best_d := INF
var _dodge := Vector3.ZERO
var _dodge_t := 0.0
var _was_down := false
var _anim_dt := 0.0
var _frame := 0


func start_at(node: int) -> void:
	_to = node
	_pick_next()


func _ready() -> void:
	super()
	health.max_hp = 70.0
	health.hp = 70.0
	_lane = randf_range(-0.35, 0.35)
	_frame = randi() % 4


func _pos2() -> Vector2:
	return Vector2(global_position.x, global_position.z)


func _pick_next() -> void:
	var at := _to
	_to = net.next_away(at, _threat_pos) if mode == Mode.FLEE else net.next_stroll(_prev, at)
	_prev = at
	_best_d = INF
	_stuck_t = 0.0


func take_hit(hit: Hit) -> void:
	if is_down():
		return
	_attack = null
	super(hit)
	if hit.source is Player and brave and health.ratio() > 0.3:
		provoke(hit.source)
	else:
		scare(hit.source.global_position if hit.source else global_position, 12.0)


## Se la agarra con alguien.
func provoke(who: Node3D) -> void:
	_threat = who
	mode = Mode.FIGHT
	_mode_t = 25.0
	_rest_t = randf_range(0.35, 0.7)


## Sale corriendo para el lado contrario.
func scare(from: Vector3, seconds: float) -> void:
	_threat_pos = Vector2(from.x, from.z)
	if mode == Mode.FLEE:
		_mode_t = maxf(_mode_t, seconds)
		return
	mode = Mode.FLEE
	_mode_t = seconds
	_visual.guard = false
	_attack = null
	# de las dos puntas del tramo donde está, va a la que aleja
	if _prev >= 0 and net.points[_prev].distance_to(_threat_pos) > net.points[_to].distance_to(_threat_pos):
		var t := _to
		_to = _prev
		_prev = t
	_best_d = INF


func _calm() -> void:
	mode = Mode.WALK
	_threat = null
	_visual.guard = false
	_to = net.nearest(_pos2())
	_prev = -1
	_best_d = INF


func _physics_process(delta: float) -> void:
	velocity.y = 0.0 if is_on_floor() else velocity.y - gravity * delta
	var want := Vector3.ZERO
	if is_down():
		_was_down = true
		_down_t -= delta
		if _down_t <= 0.0:
			_down_t = 0.0
			_visual.down = false
			collision_layer = Melee.NPC_LAYER
			if health.is_dead():
				health.revive(0.5)
	else:
		if _was_down:
			_was_down = false
			_rest_t = 0.9
		want = _decide(delta)
	var acc := FRICTION if is_down() or _visual_flinching() else 12.0
	velocity.x = move_toward(velocity.x, want.x, acc * delta)
	velocity.z = move_toward(velocity.z, want.z, acc * delta)
	var face := want
	if mode == Mode.FIGHT and is_instance_valid(_threat):
		face = _threat.global_position - global_position
	if not is_down() and Vector2(face.x, face.z).length_squared() > 0.01:
		rotation.y = lerp_angle(rotation.y, atan2(-face.x, -face.z), clampf(delta * 8.0, 0.0, 1.0))
	move_and_slide()
	# lejos de la cámara se anima cada varios cuadros
	_anim_dt += delta
	_frame += 1
	var every := crowd.anim_step(global_position) if crowd else 1
	if _frame % every == 0:
		_visual.animate(_anim_dt, Vector2(velocity.x, velocity.z).length() if not is_down() else 0.0, true)
		_anim_dt = 0.0


func _visual_flinching() -> bool:
	return _rest_t > 0.0 and mode == Mode.FIGHT and Vector2(velocity.x, velocity.z).length() > run_speed


func _decide(delta: float) -> Vector3:
	_mode_t -= delta
	_rest_t = maxf(0.0, _rest_t - delta)
	_dodge_t -= delta
	if crowd and mode != Mode.FIGHT:
		var d := crowd.car_dodge(global_position)
		if d != Vector3.ZERO:
			_dodge = d
			_dodge_t = 0.45
	if _dodge_t > 0.0:
		return _dodge * run_speed
	match mode:
		Mode.IDLE:
			if _mode_t <= 0.0:
				mode = Mode.WALK
			return Vector3.ZERO
		Mode.FIGHT:
			return _fight(delta)
		Mode.FLEE:
			if _mode_t <= 0.0:
				_calm()
	return _follow(delta)


func _follow(delta: float) -> Vector3:
	var goal := net.points[_to]
	if _prev >= 0:
		var seg := (goal - net.points[_prev]).normalized()
		goal += Vector2(-seg.y, seg.x) * _lane
	var off := goal - _pos2()
	var d := off.length()
	if d < 0.7:
		var had := _to
		_pick_next()
		if mode == Mode.WALK:
			if _to == had or randf() < 0.03:
				mode = Mode.IDLE
				_mode_t = randf_range(3.0, 9.0)
		return Vector3.ZERO if mode == Mode.IDLE else velocity
	# trabado contra algo: vuelve sobre sus pasos
	if d < _best_d - 0.15:
		_best_d = d
		_stuck_t = 0.0
	else:
		_stuck_t += delta
		if _stuck_t > 2.0:
			_lane = randf_range(-0.35, 0.35)
			if _prev >= 0:
				var t := _to
				_to = _prev
				_prev = t
			else:
				_pick_next()
			_best_d = INF
			_stuck_t = 0.0
	# antes de bajar a la calle espera a que pase el auto
	if mode == Mode.WALK and _prev >= 0 and net.is_crossing(_prev, _to) and _pos2().distance_to(net.points[_prev]) < 1.5 \
			and crowd and crowd.car_near(global_position, 22.0):
		_stuck_t = 0.0
		return Vector3.ZERO
	var dir := off / d
	return Vector3(dir.x, 0, dir.y) * (run_speed if mode == Mode.FLEE else walk_speed)


func _fight(delta: float) -> Vector3:
	var foe := _threat as Player
	if foe == null or not foe.visible or foe.health.is_dead() or _mode_t <= 0.0:
		_calm()
		return Vector3.ZERO
	var to := foe.global_position - global_position
	to.y = 0.0
	var d := to.length()
	if d > LOSE_DIST:
		_calm()
		return Vector3.ZERO
	if health.ratio() < 0.25:
		scare(foe.global_position, 15.0)
		return Vector3.ZERO
	var dir := to / maxf(d, 0.01)
	_visual.guard = d < 5.0
	if _attack:
		_attack_t += delta
		if _attack_t >= _attack.windup and _attack_t < _attack.windup + _attack.active + delta:
			for t in Melee.targets(self, dir, _attack, Player.PLAYER_LAYER, _already):
				_already.append(t)
				t.call("take_hit", Hit.make(_attack.damage * 0.75, dir, _attack.knockback, self))
		if _attack_t >= _attack.total():
			_attack = null
			_rest_t = randf_range(0.55, 1.3)
		return Vector3.ZERO
	if d > FIGHT_DIST:
		return dir * (run_speed if d > 3.0 else 2.2)
	if _rest_t <= 0.0:
		_attack = JAB if randf() < 0.6 else DIRECTO
		_attack_t = 0.0
		_already.clear()
		_visual.punch(_attack)
	return Vector3.ZERO
