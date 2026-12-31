class_name Player
extends CharacterBody3D
## Personaje a pie: caminar, correr, saltar y pegar (combinación de piñas). Movimiento relativo a la cámara.

signal hit_landed(target: Node3D)
signal swung                  ## tiró una piña

const PLAYER_LAYER := 2
const COMBO := [
	preload("res://combat/defs/1_jab.tres"),
	preload("res://combat/defs/2_directo.tres"),
	preload("res://combat/defs/3_gancho.tres"),
]
const LOW := preload("res://combat/defs/4_piso.tres")      ## patadas al que está tirado
const LOW_FROM := 1.5         ## m hasta el tirado para que el golpe salga al piso
const LOW_STAND := 0.72       ## m a los que se para para patearlo
const GUARD_S := 2.5          ## segundos en guardia después de pegar o recibir
const STOP_S := 0.06          ## freno de impacto con `fluid`; el golpe fuerte dura la mitad más
const BUFFER_S := 0.18        ## un clic apretado hasta este rato antes todavía cuenta
const CANCEL := 0.45          ## parte de la vuelta que hay que cumplir para encadenar
const ARM := 0.95             ## m entre los dos cuerpos a los que se frena el envión
const SAFE_FALL_SPEED := 11.0 ## m/s al caer sin lastimarse (unos 3 m de altura)
const FALL_DAMAGE := 9.0      ## vida perdida por cada m/s de más

@export var walk_speed := 4.5
@export var run_speed := 8.5
@export var jump_velocity := 5.5
@export var gravity := 20.0
var rig: CameraRig
var controls_enabled := true
var face := Vector3.INF    ## mientras habla, a quién mira (INF = nadie)
var health: Health
var invulnerable := false  ## recorrido automático de medición
var _visual: Human
var _attack: AttackDef
var _attack_t := 0.0
var _combo_i := 0
var _combo_left := 0.0     ## tiempo que queda para encadenar el golpe siguiente
var _queued := false
var _queued_t := 0.0
var fluid := true:         ## pelea nueva; ver HumanFight y bench/pelea.tscn
	set(on):
		fluid = on
		if _visual:
			_visual.fluid = on
var _low: Sparring         ## tirado al que le está pegando
var _already: Array[Node3D] = []
var _attack_dir := Vector3.FORWARD
var _guard_t := 0.0
var _down_t := 0.0         ## tirado en el piso (se cayó de la moto)
var _loose: Array[Car] = []  ## despedido: no choca con el auto que lo tiró ni con los que le pasan por encima
var _under_t := 0.0          ## cuánto lleva esperando salir de abajo de un auto
## Sólo para capturas de control: --pose=<m/s> anima el cuerpo a esa velocidad sin moverlo.
var _pose_speed := -1.0


func _ready() -> void:
	add_to_group("jugador")
	collision_layer = PLAYER_LAYER
	collision_mask = _walk_mask()
	var col := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.35
	cap.height = 1.75
	col.shape = cap
	col.position.y = 0.875
	add_child(col)
	_visual = Human.new()
	_visual.name = "Cuerpo"
	_visual.fluid = fluid
	add_child(_visual)
	health = Health.new()
	health.name = "Vida"
	add_child(health)
	floor_snap_length = 0.3
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--pose="):
			_pose_speed = a.get_slice("=", 1).to_float()


func _walk_mask() -> int:
	return CellBuilder.WORLD_LAYER | CellBuilder.TRUNK_LAYER | Car.CAR_LAYER | Melee.NPC_LAYER


func can_act() -> bool:
	return controls_enabled and not health.is_dead() and _down_t <= 0.0


func _unhandled_input(event: InputEvent) -> void:
	if not event.is_action_pressed("attack") or not can_act():
		return
	# El clic que vuelve a capturar el mouse no pega.
	if event is InputEventMouseButton and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		return
	_queued = true
	_queued_t = BUFFER_S


func _physics_process(delta: float) -> void:
	if _visual.stopped():
		_visual.animate(delta, 0.0, true)
		return
	var fall_speed := -velocity.y
	var was_airborne := not is_on_floor()
	if was_airborne:
		velocity.y -= gravity * delta
	_update_attack(delta)
	var input := Vector2.ZERO
	if can_act():
		input = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
		if Input.is_action_just_pressed("jump") and is_on_floor() and _attack == null:
			velocity.y = jump_velocity
	var speed := run_speed if Input.is_action_pressed("run") else walk_speed
	var dir := rig.flat_basis() * Vector3(input.x, 0, input.y) if rig else Vector3.ZERO
	var target_v := dir * speed
	if _attack:
		target_v = _attack_dir * (_attack.lunge if _attack_t < _attack.windup + _attack.active else 0.0)
		if _attack == LOW:                 # se acomoda a distancia de patada, aunque esté encima
			target_v *= clampf((_low_gap() - LOW_STAND) / 0.2, -1.0, 1.0)
		elif fluid:                        # no se le mete encima: queda a distancia de brazo
			target_v *= clampf((_gap() - ARM) / 0.25, 0.0, 1.0)
	var accel := (14.0 if is_on_floor() else 4.0) * speed
	if _down_t > 0.0:                      # tirado resbala; en el aire casi no frena
		accel = Sparring.SLIDE if is_on_floor() and velocity.y <= 0.0 else 0.5
	velocity.x = move_toward(velocity.x, target_v.x, accel * delta)
	velocity.z = move_toward(velocity.z, target_v.z, accel * delta)
	var look := _attack_dir if _attack else dir
	if face != Vector3.INF and not controls_enabled:
		look = face - global_position
	if look.length_squared() > 0.01:
		var want := atan2(-look.x, -look.z)
		rotation.y = lerp_angle(rotation.y, want, clampf(delta * (24.0 if _attack else 12.0), 0.0, 1.0))
	move_and_slide()
	if was_airborne and is_on_floor() and fall_speed > SAFE_FALL_SPEED:
		take_hit(Hit.make((fall_speed - SAFE_FALL_SPEED) * FALL_DAMAGE, Vector3.ZERO, 0.0, null))
	if _down_t > 0.0:
		_let_pass(1.0, 0.5)
		if _slide_out(delta) and _down_t < HumanFall.RISE_S + 0.1 and _under_t < 3.0:
			_under_t += delta
		else:
			_down_t -= delta
		_visual.down = _down_t > HumanFall.RISE_S or health.is_dead()
	_guard_t = maxf(0.0, _guard_t - delta)
	_visual.guard = _guard_t > 0.0
	var hs := Vector2(velocity.x, velocity.z).length() if _pose_speed < 0.0 else _pose_speed
	_visual.animate(delta, hs, is_on_floor())
	if _visual.down:
		_visual.keep_out(self)
	if _down_t <= 0.0 and not _loose.is_empty():
		_clear_of_cars()


func _update_attack(delta: float) -> void:
	if _attack == null:
		_combo_left -= delta
		if _queued and is_on_floor() and can_act():
			_start_attack(_combo_i if _combo_left > 0.0 else 0)
		_queued = false
		return
	_attack_t += delta
	if fluid and _queued:
		_queued_t -= delta
		_queued = _queued_t > 0.0
	if _attack_t >= _attack.windup and _attack_t < _attack.windup + _attack.active + delta:
		var hits: Array[Node3D] = []
		if _attack != LOW:
			hits = Melee.targets(self, _attack_dir, _attack, Melee.NPC_LAYER, _already)
		elif _already.is_empty() and _low_gap() < LOW_STAND + 0.3:
			hits.append(_low)
		if _attack != LOW and hits.is_empty() and _already.is_empty():      # la gente primero; si no hay, el vehículo
			hits = Melee.targets(self, _attack_dir, _attack, Car.CAR_LAYER, _already)
		for t in hits:
			_already.append(t)
			var hit := Hit.make(_attack.damage, _attack_dir, _attack.knockback, self, _attack.heavy)
			hit.kind = _visual.move()
			hit.ground = _attack == LOW
			t.call("take_hit", hit)
			if fluid:
				_impact(t)
			hit_landed.emit(t)
	var chain := fluid and _queued and _attack_t >= _attack.windup + _attack.active + _attack.recovery * CANCEL
	if chain or _attack_t >= _attack.total():
		_combo_left = _attack.combo_window
		_combo_i = (_combo_i + 1) % COMBO.size()
		_attack = null
		if chain and can_act():
			_queued = false
			_start_attack(_combo_i)


## Freno de impacto en los dos cuerpos y sacudida de cámara.
func _impact(t: Node3D) -> void:
	var s := STOP_S * (1.5 if _attack.heavy else 1.0)
	_visual.hit_stop(s)
	if t is Sparring and (t as Sparring).fluid:
		(t as Sparring).body().hit_stop(s, 0.012)
	if rig:
		rig.shake(1.0 if _attack.heavy else 0.55)


func _start_attack(i: int) -> void:
	_combo_i = i
	_attack = COMBO[i]
	_attack_t = 0.0
	_already.clear()
	_guard_t = GUARD_S
	var facing := -global_basis.z
	# Pega hacia donde mira la cámara, corrigiendo hacia un blanco cercano.
	var fallback := rig.flat_basis() * Vector3.FORWARD if rig else facing
	_attack_dir = Melee.aim(self, fallback, Melee.NPC_LAYER)
	_low = _find_low(fallback) if fluid and _attack_dir == fallback else null      # primero los que están de pie
	if _low:
		_attack = LOW
		_combo_i = -1                      # después de patear, la combinación arranca de cero
		var to := _low.body().low_spot(global_position) - global_position
		to.y = 0.0
		if to.length() > 0.05:
			_attack_dir = to.normalized()
	elif _attack_dir == fallback:
		_attack_dir = Melee.aim(self, fallback, Car.CAR_LAYER, 1.7)
	_visual.punch(_attack, _gap())
	swung.emit()


## Alguien tirado al alcance y más o menos adelante, sin pared de por medio.
func _find_low(facing: Vector3) -> Sparring:
	var best: Sparring = null
	var best_d := LOW_FROM
	for n in get_tree().get_nodes_in_group("golpeable"):
		var s := n as Sparring
		if s == null or s.global_position.distance_to(global_position) > 3.0 or not s.body().lying():
			continue
		var spot := s.body().low_spot(global_position)
		var to := spot - global_position
		if absf(to.y) > 0.8:
			continue
		to.y = 0.0
		var d := to.length()
		if d >= best_d or (d > 0.5 and facing.dot(to / d) < 0.2):
			continue
		var ray := PhysicsRayQueryParameters3D.create(global_position + Vector3.UP, spot + Vector3.UP * 0.25, CellBuilder.WORLD_LAYER)
		if get_world_3d().direct_space_state.intersect_ray(ray).is_empty():
			best = s
			best_d = d
	return best


## Metros en planta hasta el tirado (INF = ya se está levantando).
func _low_gap() -> float:
	if not is_instance_valid(_low) or not _low.body().lying():
		return INF
	var to := _low.body().low_spot(global_position) - global_position
	return Vector2(to.x, to.z).length()


## Metros hasta quien tiene adelante, para elegir el golpe (INF = nadie).
func _gap() -> float:
	var best := INF
	for n in get_tree().get_nodes_in_group("golpeable") if fluid else []:
		if (n as Sparring).is_down():
			continue
		var to := (n as Node3D).global_position - global_position
		if to.length() < 2.5 and to.normalized().dot(_attack_dir) > 0.5:
			best = minf(best, to.length())
	return best


func take_hit(hit: Hit) -> void:
	if invulnerable or health.is_dead():
		return
	if hit.source is Car and _down_t > 0.0:      # ya está en el piso: no lo siguen golpeando
		return
	if hit.lift > 0.0:
		tumble(hit.dir * hit.knockback + Vector3.UP * hit.lift, 3.5)
	else:
		velocity += hit.dir * hit.knockback
	_guard_t = GUARD_S
	if health.apply(hit):
		_attack = null
		_queued = false
		_visual.down = true
	elif _down_t <= 0.0:
		_visual.flinch(hit.kind)


## Vuelve a la vida en `pos` (después de un K.O.).
func respawn(pos: Vector3) -> void:
	global_position = pos
	velocity = Vector3.ZERO
	_guard_t = 0.0
	_visual.stand()
	_down_t = 0.0
	health.revive()


## Se cae con ese envión y tarda en levantarse.
func tumble(v: Vector3, seconds: float) -> void:
	velocity = v
	_down_t = seconds
	_attack = null
	_queued = false
	_under_t = 0.0
	_let_pass(1.6, 0.0)
	var was := rotation.y
	_down_t = maxf(seconds, _visual.launch(v, was) + HumanFall.RISE_S + 0.6)
	if rig and v.length() > 5.0:
		rig.shake(1.0, 0.25)


## No choca con los autos que tenga a menos de `gap` metros y vayan al menos a `speed` m/s.
func _let_pass(gap: float, speed: float) -> void:
	for c: Car in get_tree().get_nodes_in_group("cars"):
		if not _loose.has(c) and c.global_position.distance_squared_to(global_position) < 25.0 and c.moving() >= speed and c.gap_to(global_position) < gap:
			_loose.append(c)
			add_collision_exception_with(c)


## Si un auto frenó encima, se va corriendo hacia el costado libre. Devuelve si todavía está abajo.
func _slide_out(delta: float) -> bool:
	var under := false
	for v: Variant in _loose:
		if not is_instance_valid(v):
			continue
		var c := v as Car
		if c.moving() > 0.5 or c.gap_to(global_position) >= 0.5 or absf(c.global_position.y - global_position.y) > 1.5:
			continue
		under = true
		var x := c.to_local(global_position).x
		var s := 1.0 if x >= 0.0 else -1.0
		var out := c.global_basis.x.slide(Vector3.UP).normalized() * s
		var need := c.def.size.x * 0.5 + 0.5 - absf(x)
		if test_move(global_transform.translated(Vector3.UP * 0.1), out * need) and _under_t < 1.5:
			out = -out
		move_and_collide(out * 1.6 * delta)
	return under


## Vuelve a chocar con cada auto cuando ya no lo tiene encima.
func _clear_of_cars() -> void:
	for i in range(_loose.size() - 1, -1, -1):
		var v: Variant = _loose[i]
		if is_instance_valid(v) and (v as Car).gap_to(global_position) < 0.4:
			continue
		if is_instance_valid(v):
			remove_collision_exception_with(v)
		_loose.remove_at(i)


func body() -> Human:
	return _visual


## Lo mueve una animación (Carjack): sin controles ni choques, pero a la vista.
func set_held(on: bool) -> void:
	set_active(not on)
	visible = true


func set_active(on: bool) -> void:
	visible = on
	controls_enabled = on
	_attack = null
	_queued = false
	set_physics_process(on)
	collision_layer = PLAYER_LAYER if on else 0
	collision_mask = _walk_mask() if on else 0
