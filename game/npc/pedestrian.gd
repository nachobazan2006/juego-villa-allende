class_name Pedestrian
extends Sparring
## Vecino que camina por la red peatonal. Se corre de los autos, escapa de las peleas y, si es bravo, devuelve.

enum Mode { WALK, IDLE, FLEE, FIGHT, SIT, YIELD, HANG }   ## HANG = parado en un lugar fijo
enum Sit { GO, UP, STAY, DOWN }

const JAB := preload("res://combat/defs/1_jab.tres")
const DIRECTO := preload("res://combat/defs/2_directo.tres")
const FIGHT_DIST := 1.15
const LOSE_DIST := 16.0

var net: WalkNet
var crowd: Pedestrians
var brave := false
var lose_dist := LOSE_DIST    ## m a los que deja de perseguir
var mode := Mode.WALK
var walk_speed := 1.4
var run_speed := 4.8
var held := false             ## lo mueve una animación (Carjack)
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
var seat: Seat
var _sit := Sit.GO
var _walk_t := 0.0            ## tras levantarse camina un rato antes de volver a sentarse
var _sit_k := 0.0             ## 0 al pie de la terraza, 1 en su lugar
var _anim_dt := 0.0
var _frame := 0
var _stare_t := 0.0           ## segundos que sigue mirando algo
var _stare_at := Vector3.ZERO
var company: Company          ## con quién camina o charla
var post := Vector3.ZERO      ## HANG: dónde se queda
var post_dir := Vector3.FORWARD
var stop := {}                 ## parada donde espera el colectivo
var phone_user := false       ## camina con el celular de a ratos
var phone := ""
var _phone_t := 0.0
var _rest_s := 0.0            ## HANG: cuánto hace que está apoyado en su lugar
var _aside := 0.0             ## cuánto se abre para no atravesar a los que están parados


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
	if mode == Mode.YIELD or is_down() and not hit.ground:
		return
	_attack = null
	_leave_seat()
	super(hit)
	_react(hit)


## Se queda parado en `at` mirando hacia `dir`; después sigue desde el punto `node` de la red.
func hang(at: Vector3, dir: Vector3, node: int, seconds: float) -> void:
	mode = Mode.HANG
	position.y += 0.2             # que caiga sobre la vereda y no quede metido en ella
	post = at
	post_dir = dir
	_to = node
	_prev = -1
	_mode_t = seconds


## Deja de estar con otros (o parado) y sigue su camino.
func move_on() -> void:
	company = null
	stop = {}
	phone = ""
	_visual.gaze = Vector3.INF
	if mode == Mode.HANG:
		mode = Mode.WALK
		_best_d = INF
		_stuck_t = 0.0


func _react(hit: Hit) -> void:
	if hit.source is Player and brave and health.ratio() > 0.3:
		provoke(hit.source)
	else:
		scare(hit.source.global_position if hit.source else global_position, 12.0)


## Se la agarra con alguien.
func provoke(who: Node3D) -> void:
	_leave_seat()
	_threat = who
	mode = Mode.FIGHT
	_mode_t = 25.0
	_rest_t = randf_range(0.35, 0.7)


## Se rinde: sentado en el piso, no pelea, no escapa y ya no se le puede pegar.
func surrender() -> void:
	mode = Mode.YIELD
	_threat = null
	_attack = null
	_visual.guard = false
	_visual.sit = 0.04
	collision_layer = 0


## Se queda mirando un lugar.
func stare(at: Vector3, seconds: float) -> void:
	_stare_at = at
	_stare_t = seconds
	if seat == null and mode == Mode.WALK:
		mode = Mode.IDLE
		_mode_t = seconds


## Sale corriendo para el lado contrario.
func scare(from: Vector3, seconds: float) -> void:
	_leave_seat()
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


## Va a sentarse; con `now` aparece ya sentado.
func take_seat(s: Seat, now := false) -> void:
	seat = s
	s.who = self
	mode = Mode.SIT
	_sit = Sit.GO
	_mode_t = 12.0
	if now:
		_sit = Sit.STAY
		_sit_k = 1.0
		_mode_t = randf_range(30.0, 150.0)
		global_position = s.feet
		rotation.y = atan2(-s.facing.x, -s.facing.z)
		_visual.sit = s.height


func _leave_seat() -> void:
	if seat == null:
		return
	seat.who = null
	_walk_t = randf_range(70.0, 160.0)
	_to = seat.node
	_prev = -1
	_best_d = INF
	_stuck_t = 0.0
	seat = null
	_visual.sit = 0.0
	velocity = Vector3.ZERO
	mode = Mode.WALK


## Subir, quedarse sentado y bajar: se mueve directo entre el pie de la terraza y su lugar.
func _sit_step(delta: float) -> void:
	velocity = Vector3.ZERO
	var speed := 0.0
	var face := seat.facing
	var path := seat.feet - seat.ground
	var ln := maxf(Vector2(path.x, path.z).length(), 0.1)
	match _sit:
		Sit.UP:
			_sit_k = minf(1.0, _sit_k + delta * walk_speed / ln)
			speed = walk_speed
			face = -seat.facing
			if _sit_k >= 1.0:
				_sit = Sit.STAY
				_mode_t = randf_range(40.0, 150.0)
		Sit.STAY:
			_mode_t -= delta
			if -global_basis.z.dot(seat.facing) > 0.97:
				_visual.sit = seat.height
			if _mode_t <= 0.0:
				_sit = Sit.DOWN
				_visual.sit = 0.0
				_mode_t = 0.7
		Sit.DOWN:
			_mode_t -= delta
			if _mode_t <= 0.0:
				_sit_k = maxf(0.0, _sit_k - delta * walk_speed / ln)
				speed = walk_speed
	global_position = seat.ground + path * _sit_k
	rotation.y = lerp_angle(rotation.y, atan2(-face.x, -face.z), clampf(delta * 6.0, 0.0, 1.0))
	if _sit == Sit.DOWN and _sit_k <= 0.0:
		_leave_seat()
	_animate(delta, speed)


func _calm() -> void:
	move_on()
	mode = Mode.WALK
	_threat = null
	_visual.guard = false
	_to = net.nearest(_pos2())
	_prev = -1
	_best_d = INF


## Lo agarran: queda en manos de quien anima hasta fall().
func hold() -> void:
	held = true
	_solid(false)
	velocity = Vector3.ZERO


## Cae al piso con ese envión y se levanta a los `seconds`.
func fall(v: Vector3, seconds: float) -> void:
	held = false
	velocity = v
	_attack = null
	_down_t = seconds
	_visual.down = true
	_solid(false)
	if v.y > 0.0:
		var was := rotation.y
		_fly(v.y, was)


func _physics_process(delta: float) -> void:
	if held:
		return
	if _visual.stopped():               # freno de impacto
		_visual.animate(delta, 0.0, true)
		return
	if seat and _sit != Sit.GO:
		_sit_step(delta)
		return
	_rest_s = _rest_s + delta if mode == Mode.HANG and is_on_floor() and velocity == Vector3.ZERO and _settled() else 0.0
	if _rest_s > 0.4 and _hold_still(delta):      # antes termina de apoyarse en la vereda
		return
	_fall_step(delta)
	var want := Vector3.ZERO
	if is_down():
		_was_down = true
		_down_t -= delta
		_visual.down = _down_t > HumanFall.RISE_S      # sigue quieto mientras se para
		if _down_t <= 0.0:
			_get_up()
			if health.is_dead():
				health.revive(0.5)
	else:
		if _was_down:
			_was_down = false
			_rest_t = 0.9
		want = _decide(delta)
	var acc := _friction() if is_down() or _visual_flinching() else 12.0
	velocity.x = move_toward(velocity.x, want.x, acc * delta)
	velocity.z = move_toward(velocity.z, want.z, acc * delta)
	var face := want
	if mode == Mode.FIGHT and is_instance_valid(_threat):
		face = _threat.global_position - global_position
	if not is_down() and Vector2(face.x, face.z).length_squared() > 0.01:
		rotation.y = lerp_angle(rotation.y, atan2(-face.x, -face.z), clampf(delta * 8.0, 0.0, 1.0))
	_part()
	move_and_slide()
	_animate(delta, Vector2(velocity.x, velocity.z).length() if not is_down() else 0.0)
	if is_down():
		_visual.keep_out(self)


func _settled() -> bool:
	return Vector2(post.x - global_position.x, post.z - global_position.z).length_squared() < 0.06


## Parado en su lugar no hace falta mover el cuerpo físico. Devuelve falso si tiene que salir de ahí.
func _hold_still(delta: float) -> bool:
	_wait_fidget(delta)
	if _dodge_t > 0.0 or is_down() or _through != null or crowd and crowd.car_dodge(global_position) != Vector3.ZERO:
		return false
	_mode_t -= delta
	if _mode_t <= 0.0:
		return false
	rotation.y = lerp_angle(rotation.y, atan2(-post_dir.x, -post_dir.z), clampf(delta * 4.0, 0.0, 1.0))
	_animate(delta, 0.0)
	return true


## En la parada: de a ratos mira el celular y de a ratos si viene el colectivo (los autos llegan por su izquierda).
func _wait_fidget(delta: float) -> void:
	if stop.is_empty():
		return
	_phone_t -= delta
	if _phone_t > 0.0:
		return
	var r := randf()
	phone = "mirar" if phone_user and r < 0.6 else ""
	var left := Vector3(post_dir.z, 0, -post_dir.x)
	_visual.gaze = global_position + left * 20.0 + post_dir * 8.0 if phone == "" and r > 0.45 else Vector3.INF
	_phone_t = randf_range(8.0, 25.0) if phone != "" else randf_range(3.0, 8.0)


## Lejos de la cámara se anima cada varios cuadros.
func _animate(delta: float, speed: float) -> void:
	if _stare_t > 0.0:
		_stare_t -= delta
		_visual.gaze = _stare_at if _stare_t > 0.0 else Vector3.INF
	_visual.phone = phone if mode in [Mode.WALK, Mode.IDLE, Mode.HANG] and _dodge_t <= 0.0 and not is_down() else ""
	_anim_dt += delta
	_frame += 1
	var every := crowd.anim_step(global_position) if crowd else 1
	if _frame % every == 0:
		_visual.animate(_anim_dt, speed, true)
		_anim_dt = 0.0


func _visual_flinching() -> bool:
	return _rest_t > 0.0 and mode == Mode.FIGHT and Vector2(velocity.x, velocity.z).length() > run_speed


func _decide(delta: float) -> Vector3:
	_mode_t -= delta
	_rest_t = maxf(0.0, _rest_t - delta)
	_dodge_t -= delta
	_walk_t -= delta
	if crowd and mode != Mode.FIGHT:
		var d := crowd.car_dodge(global_position)
		if d != Vector3.ZERO:
			_dodge = d
			_dodge_t = 0.45
	if _dodge_t > 0.0:
		return _dodge * run_speed
	if phone_user and company == null and mode == Mode.WALK:
		_phone_t -= delta
		if _phone_t <= 0.0:
			phone = ["mirar", "hablar"].pick_random() if phone == "" else ""
			_phone_t = randf_range(12.0, 35.0)
	match mode:
		Mode.HANG:
			if _mode_t <= 0.0 and company == null:
				move_on()
				return Vector3.ZERO
			var go := post - global_position
			go.y = 0.0
			return Vector3.ZERO if _settled() else go.normalized() * minf(walk_speed, go.length() * 2.0)
		Mode.IDLE:
			if _mode_t <= 0.0:
				mode = Mode.WALK
			if _stare_t > 0.0:
				var to_it := _stare_at - global_position
				rotation.y = lerp_angle(rotation.y, atan2(-to_it.x, -to_it.z), clampf(delta * 4.0, 0.0, 1.0))
			return Vector3.ZERO
		Mode.YIELD:
			return Vector3.ZERO
		Mode.FIGHT:
			return _fight(delta)
		Mode.SIT:
			var to := seat.ground - global_position
			to.y = 0.0
			if to.length() < 0.25:
				_sit = Sit.UP
				_sit_k = 0.0
				return Vector3.ZERO
			if _mode_t <= 0.0:      # algo le tapa el paso
				_leave_seat()
				return Vector3.ZERO
			return to.normalized() * walk_speed
		Mode.FLEE:
			if _mode_t <= 0.0:
				_calm()
	return _follow(delta)


## Hacia dónde va por la red (sin contar corrimientos).
func heading() -> Vector2:
	return (net.points[_to] - net.points[_prev]).normalized() if _prev >= 0 else Vector2(-global_basis.z.x, -global_basis.z.z).normalized()


func _follow(delta: float) -> Vector3:
	if company and mode == Mode.WALK and company.leader() != self:
		return company.beside(self, delta)
	var goal := net.points[_to]
	if _prev >= 0:
		var seg := (goal - net.points[_prev]).normalized()
		goal += Vector2(-seg.y, seg.x) * _lane
	var off := goal - _pos2()
	var d := off.length()
	if d < 0.7:
		var had := _to
		if mode == Mode.WALK and _walk_t <= 0.0 and crowd and company == null:
			var s := crowd.seat_near(had)
			if s and randf() < 0.3:
				take_seat(s)
				return Vector3.ZERO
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
	if mode == Mode.FLEE:
		return Vector3(dir.x, 0, dir.y) * run_speed
	if crowd and _frame % 8 == 0:
		_aside = crowd.step_aside(self, dir)
	dir = (dir + Vector2(-dir.y, dir.x) * _aside).normalized()
	var pace := walk_speed * (0.75 if phone == "mirar" else 1.0)
	if company:
		pace *= company.pace()
	return Vector3(dir.x, 0, dir.y) * pace


func _give_up() -> void:
	scare(_threat.global_position, 15.0)


func _fight(delta: float) -> Vector3:
	var foe := (_threat if is_instance_valid(_threat) else null) as CharacterBody3D      # el jugador u otra persona
	var foe_hp := foe.get("health") as Health if foe else null
	if foe_hp == null or not foe.visible or foe_hp.is_dead() or _mode_t <= 0.0:
		_calm()
		return Vector3.ZERO
	var to := foe.global_position - global_position
	to.y = 0.0
	var d := to.length()
	if d > lose_dist:
		_calm()
		return Vector3.ZERO
	if health.ratio() < 0.25:
		_give_up()
		return Vector3.ZERO
	var dir := to / maxf(d, 0.01)
	_visual.guard = d < 5.0
	if _attack:
		_attack_t += delta
		if _attack_t >= _attack.windup and _attack_t < _attack.windup + _attack.active + delta:
			for t in Melee.targets(self, dir, _attack, foe.collision_layer, _already):
				if t != foe:
					continue
				_already.append(t)
				var hit := Hit.make(_attack.damage * 0.75, dir, _attack.knockback, self)
				hit.kind = _visual.move()
				t.call("take_hit", hit)
		if _attack_t >= _attack.total():
			_attack = null
			_rest_t = randf_range(0.55, 1.3)
		return Vector3.ZERO
	if d > FIGHT_DIST:
		return dir * (run_speed if d > 3.0 else 2.2)
	if _rest_t <= 0.0 and not (foe is Sparring and (foe as Sparring).is_down()):
		_attack = JAB if randf() < 0.6 else DIRECTO
		_attack_t = 0.0
		_already.clear()
		_visual.punch(_attack)
	return Vector3.ZERO
