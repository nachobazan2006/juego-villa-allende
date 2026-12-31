class_name Car
extends CharacterBody3D
## Auto arcade cinemático: sin física de ruedas, fácil de manejar y barato. Estacionado no procesa nada y se dibuja
## como una sola malla; "despierta" al subirse o al recibir un choque.

signal crashed(impact: float)      ## m/s perdidos de golpe
signal ran_over(target: Node3D)
signal punched(hit: Hit)           ## le pegaron a mano

const CAR_LAYER := 4
const BODY_MASK := 8 | 2           ## peatones (Melee.NPC_LAYER) y jugador a pie (Player.PLAYER_LAYER)
const CRASH_MIN := 4.0             ## m/s de golpe que ya abollan
const CRASH_DAMAGE := 3.2          ## daño por cada m/s por encima
const RUN_OVER_MIN := 2.5
const FLY_MIN := 4.2               ## m/s: más despacio sólo lo empuja
const OVER_MIN := 13.0             ## m/s: desde acá pasa por arriba del capot
const BOUNCE := 0.2
static var wet := 0.0               ## calle mojada, 0 a 1 (Weather)
const LYING := 1.38                ## moto tirada en el piso
const PUNCH_K := 0.35              ## la chapa aguanta más que una persona
const PARKED_RANGE := 170.0
const STAND := 0.14                ## moto apoyada en la pata

## Manejo del jugador (decisión 102). El tránsito usa el simple.
const TOP := 1.3                   ## tope del jugador respecto del que dice el modelo (en moto, 1.1)
const PULL := 0.9                  ## empuje al arrancar; se va perdiendo al acercarse al tope
const CORNER := 23.0               ## m/s² de costado que aguantan las gomas: más rápido, más abierta la curva
const LOOSE := 0.2                 ## agarre que queda con la cola suelta
static var weighty := true         ## F4 vuelve al manejo anterior, para comparar

@export var def: CarDef
var paint := Color(0, 0, 0, 0)     ## color propio; transparente = el del modelo
var speed := 0.0  ## m/s, positivo hacia adelante
var driven := false
var autopilot := false
var who: Array = []                ## conductor de la calle: [modelo, nombre]
var rider: Human                  ## a la vista, sólo en las motos
var ai: TrafficDriver             ## conductor de la calle (null = nadie o el jugador)
var gravity := 20.0
var health: Health
var display_name := "Auto"
var parked := false                ## arranca estacionado (sin procesar)
var touched := false               ## alguna vez se usó o lo chocaron: no se borra al alejarse
var spin_wheels := true
var _meshes: Dictionary
var _tilt: Node3D                  ## en la moto, lo que se inclina al doblar (en el auto, él mismo)
var _still: MeshInstance3D
var _body: MeshInstance3D
var _lights: MeshInstance3D
var _wheels: Array[Node3D] = []  ## pivotes (giran para doblar)
var _wheel_meshes: Array[MeshInstance3D] = []  ## ruedas (rotan con la velocidad)
var _spin := 0.0
var _steer_vis := 0.0
var _wheel := 0.0                  ## volante: llega de a poco a lo que se aprieta
var _slide := 0.0                  ## 0 agarrado, 1 con la cola suelta (freno de mano)
var _turn_v := 0.0                 ## rad/s que está doblando
var _push_a := 0.0                 ## m/s² hacia adelante
var _chassis: Node3D               ## la carrocería sin las ruedas: se inclina sola
var _lean := Vector2.ZERO          ## cabeceo e inclinación, en rad
var _lean_v := Vector2.ZERO
var _tail_mat: StandardMaterial3D
var _lamps: ArrayMesh              ## luces sin abollar
var _glow: MeshInstance3D
var _beam: SpotLight3D
var _smoke: CPUParticles3D
var _hit_t: Dictionary = {}        ## cuerpo -> segundos hasta poder atropellarlo de nuevo
var _crash_t := 0.0
var _yaw_v := 0.0                  ## rad/s de trompo que deja un choque
var beacon: Array[MeshInstance3D] = []  ## luces del móvil policial
var fallen := false                ## moto volcada, hasta que alguien la levante
var last_v := Vector3.ZERO         ## velocidad en el plano justo antes de moverse (para saber cuánto traía al chocar)
static var _sparks: CPUParticles3D ## uno solo para todos
var _bumper_shape: BoxShape3D


func _ready() -> void:
	if def == null:
		def = CarDef.new()
	display_name = def.display_name
	add_to_group("cars")
	collision_layer = CAR_LAYER
	collision_mask = CellBuilder.WORLD_LAYER | CellBuilder.TRUNK_LAYER | CAR_LAYER
	var col := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(def.size.x, def.size.y * 0.7, def.size.z)
	col.shape = bs
	col.position.y = def.size.y * 0.35 + 0.01   # apoya en el piso: si queda más alto, el auto se hunde
	add_child(col)
	_bumper_shape = BoxShape3D.new()
	_bumper_shape.size = Vector3(def.size.x, 1.2, def.size.z + 0.3)
	health = Health.new()
	health.max_hp = def.toughness
	health.regen_delay = 0.0
	add_child(health)
	floor_snap_length = 0.4
	_meshes = CarBody.get_meshes(def)
	if parked:
		_still = MeshInstance3D.new()
		_still.layers = 1 | DayNight.BODY_LAYER
		_still.mesh = _meshes["parked"]
		_still.set_surface_override_material(0, CarBody.paint_material(paint if paint.a > 0.0 else def.body_color))
		_still.visibility_range_end = PARKED_RANGE
		if def.bike:
			_still.rotation.z = STAND
		add_child(_still)
		_sleep()
	else:
		_build_moving()


func _build_moving() -> void:
	_tilt = self
	if def.bike:
		_tilt = Node3D.new()
		_tilt.rotation.z = STAND
		add_child(_tilt)
	_body = MeshInstance3D.new()
	_body.layers = 1 | DayNight.BODY_LAYER
	_body.mesh = _meshes["body"]
	_body.set_surface_override_material(0, CarBody.paint_material(paint if paint.a > 0.0 else def.body_color))
	_chassis = Node3D.new()
	_tilt.add_child(_chassis)
	_chassis.add_child(_body)
	# Luces: superficies emisivas aparte (con glow encendido brillan suave).
	var lm := ArrayMesh.new()
	lm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, _meshes["heads"])
	lm.surface_set_material(0, _head_material())
	lm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, _meshes["tails"])
	_tail_mat = Meshes.emissive_material(Color(0.8, 0.05, 0.03), 0.8).duplicate() as StandardMaterial3D
	lm.surface_set_material(1, _tail_mat)
	_lights = MeshInstance3D.new()
	_lights.mesh = lm
	_lamps = lm
	_lights.visibility_range_end = 110.0
	_lights.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_chassis.add_child(_lights)
	if def.police:
		beacon = PoliceKit.dress(_chassis, def)
	_glow = MeshInstance3D.new()
	_glow.mesh = _glow_mesh(def)
	_glow.visibility_range_end = 260.0
	_glow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_glow.visible = false
	add_child(_glow)
	for p in CarBody.wheel_spots(def):
		var pivot := Node3D.new()
		pivot.position = p
		_tilt.add_child(pivot)
		var w := MeshInstance3D.new()
		w.layers = 1 | DayNight.BODY_LAYER
		w.mesh = _meshes["wheel"]
		w.visibility_range_end = 110.0
		w.basis = CarBody.wheel_basis(signf(p.x))
		pivot.add_child(w)
		_wheels.append(pivot)
		_wheel_meshes.append(w)


func _sleep() -> void:
	velocity = Vector3.ZERO
	speed = 0.0
	_yaw_v = 0.0
	set_physics_process(false)
	set_process(false)


## Pasa de adorno estacionado a auto de verdad.
func wake() -> void:
	touched = true
	if _still:
		_still.queue_free()
		_still = null
		_build_moving()
	set_physics_process(true)
	set_process(true)


func set_driven(on: bool) -> void:
	driven = on
	_wheel = 0.0
	_slide = 0.0
	if on:
		wake()


## Sube a alguien a la moto (vacío = la deja sola). En los autos no se ve.
func set_rider(model: String) -> void:
	if rider:
		rider.queue_free()
		rider = null
	if model == "" or not def.bike:
		return
	fallen = false
	rider = Human.new()
	rider.model = model
	_tilt.add_child(rider)
	rider.ride(def)


## Taller: chapa, luces y motor como nuevos.
func repair() -> void:
	wake()
	health.revive()
	fallen = false
	_body.mesh = _meshes["body"]
	_lights.mesh = _lamps
	if _smoke:
		_smoke.queue_free()
		_smoke = null


func repaint(col: Color) -> void:
	wake()
	paint = col
	_body.set_surface_override_material(0, CarBody.paint_material(col))


func is_wrecked() -> bool:
	return health.is_dead()


## Punto de la carrocería más cercano, a la altura del piso.
func nearest(p: Vector3) -> Vector3:
	var q := to_local(p)
	return to_global(Vector3(clampf(q.x, -def.size.x * 0.5, def.size.x * 0.5), 0.0, clampf(q.z, -def.size.z * 0.5, def.size.z * 0.5)))


## Distancia en el plano desde un punto hasta la carrocería (0 = pegado).
func gap_to(p: Vector3) -> float:
	var q := to_local(p)
	return Vector2(maxf(absf(q.x) - def.size.x * 0.5, 0.0), maxf(absf(q.z) - def.size.z * 0.5, 0.0)).length()


func _physics_process(delta: float) -> void:
	if autopilot:
		return
	var throttle := 0.0
	var steer := 0.0
	var handbrake := false
	if driven:
		throttle = Input.get_axis("move_back", "move_forward")
		steer = Input.get_axis("move_right", "move_left")
		handbrake = Input.is_action_pressed("jump")
	elif ai:
		ai.tick(delta)
		throttle = ai.throttle
		steer = ai.steer
	if is_wrecked():
		throttle = minf(throttle, 0.0) if speed > 0.5 else 0.0   # fundido: sólo frena
	var tired := 1.0 if health.ratio() > 0.35 else 0.7
	if driven and weighty:
		_heavy_drive(throttle, steer, handbrake, tired, delta)
	else:
		_light_drive(throttle, steer, handbrake, tired, delta)
	rotation.y += _yaw_v * delta
	_yaw_v = move_toward(_yaw_v * exp(-3.5 * delta), 0.0, 0.6 * delta)
	var fwd := -global_basis.z
	var desired := fwd * speed
	var g := def.grip * (0.35 if handbrake else 1.0)
	if driven and weighty:
		g = def.grip * lerpf(1.35, LOOSE, _slide) * (1.0 - 0.35 * wet)
	var horiz := Vector3(velocity.x, 0, velocity.z).lerp(desired, clampf(g * delta, 0.0, 1.0))
	velocity.x = horiz.x
	velocity.z = horiz.z
	velocity.y = 0.0 if is_on_floor() else velocity.y - gravity * delta
	last_v = horiz
	_run_over(delta, horiz)
	move_and_slide()
	_crash_t -= delta
	var hit := _check_crash(horiz, delta)
	# Si una pared frena al auto, la velocidad interna se ajusta a la real.
	var actual := get_real_velocity().dot(fwd)
	if not hit and _slide < 0.1 and absf(actual) < absf(speed) - 4.0:
		speed = actual
	if not driven and ai == null and absf(speed) < 0.1 and horiz.length() < 0.1 and absf(_yaw_v) < 0.1 and is_on_floor() and _settled():
		_sleep()


## Con peso: el volante entra de a poco, el motor empuja menos cuanto más rápido va y el freno de mano suelta la cola.
func _heavy_drive(throttle: float, steer: float, handbrake: bool, tired: float, delta: float) -> void:
	var top := def.max_speed * (1.1 if def.bike else TOP) * tired
	var was := speed
	var k := clampf(absf(speed) / top, 0.0, 1.0)
	if throttle > 0.0:
		speed += (def.acceleration * PULL * tired * (1.0 - pow(k, 1.7)) if speed >= 0.0 else def.brake * 0.8) * throttle * delta
	elif throttle < 0.0:
		speed += (def.brake * 0.8 if speed > 0.0 else def.acceleration * 0.6) * throttle * delta
	speed = move_toward(speed, 0.0, (def.drag * (0.2 if throttle > 0.0 else 1.0) + (def.brake * 0.3 if handbrake else 0.0)) * delta)
	speed = clampf(speed, -def.reverse_speed, maxf(top, was - def.brake * delta))
	var back := steer == 0.0 or steer * _wheel < 0.0       # soltar o contravolantear es más rápido
	_wheel = move_toward(_wheel, steer, (16.0 if back else lerpf(12.0, 8.0, k)) * delta)
	var loose := handbrake and absf(speed) > 5.0
	_slide = move_toward(_slide, (0.5 if def.bike else 1.0) if loose else 0.0, (5.0 if loose else 1.3) * delta)
	var v := absf(speed)
	var rate := minf(def.steer_rate * 1.1 * clampf(v / 4.0, 0.0, 1.0), CORNER * (1.0 - 0.3 * wet) * def.grip / 6.0 / maxf(v, 1.0))
	rate = lerpf(rate, maxf(rate, def.steer_rate * 1.3 * clampf(v / 5.0, 0.0, 1.0)), _slide)
	_turn_v = _wheel * rate * signf(speed)
	rotation.y += _turn_v * delta
	var flat := Vector3(velocity.x, 0.0, velocity.z)
	if _slide > 0.0 and flat.length() > 2.0:               # de costado las gomas frenan
		speed = move_toward(speed, 0.0, absf(flat.normalized().dot(global_basis.x)) * 5.0 * _slide * delta)
	_push_a = (speed - was) / maxf(delta, 0.001)
	_steer_vis = _wheel


## El de siempre: directo y barato.
func _light_drive(throttle: float, steer: float, handbrake: bool, tired: float, delta: float) -> void:
	_turn_v = 0.0
	_push_a = 0.0
	if throttle > 0.0:
		speed += (def.acceleration * tired if speed >= 0.0 else def.brake) * throttle * delta
	elif throttle < 0.0:
		speed += (def.brake if speed > 0.0 else def.acceleration * 0.7) * throttle * delta
	var hold := 0.0 if driven or ai else 4.0
	speed = move_toward(speed, 0.0, (def.drag + hold) * delta + (def.brake * 0.8 * delta if handbrake else 0.0))
	speed = clampf(speed, -def.reverse_speed, def.max_speed * tired)
	# Giro: más fuerte a baja velocidad, nunca parado.
	var sf := clampf(absf(speed) / (3.0 if ai else 6.0), 0.0, 1.0) * (1.0 - 0.45 * absf(speed) / def.max_speed)
	rotation.y += steer * def.steer_rate * sf * signf(speed) * delta
	_steer_vis = steer


## La carrocería cabecea al acelerar y frenar y se va para afuera en las curvas, con un resorte.
func _sway(delta: float) -> void:
	var goal := Vector2.ZERO
	if driven and weighty and is_on_floor():
		goal.x = clampf(_push_a * 0.0038, -0.05, 0.035)
		goal.y = clampf(-_turn_v * speed * 0.0034, -0.075, 0.075)
	elif _lean.length_squared() + _lean_v.length_squared() < 0.00001:
		return
	var dt := minf(delta, 0.033)
	_lean_v += ((goal - _lean) * 110.0 - _lean_v * 11.0) * dt
	_lean += _lean_v * dt
	_chassis.rotation = Vector3(_lean.x, 0.0, _lean.y)


## Choque contra una pared u otro auto. Cuenta la velocidad de uno respecto del otro y se reparte según el peso.
func _check_crash(before: Vector3, delta: float) -> bool:
	for i in get_slide_collision_count():
		var c := get_slide_collision(i)
		var n := c.get_normal()
		if absf(n.y) > 0.5:
			continue
		n = Vector3(n.x, 0.0, n.z).normalized()
		var other := c.get_collider() as Car
		var theirs := Vector3(other.velocity.x, 0.0, other.velocity.z) if other else Vector3.ZERO
		var impact := maxf(0.0, (theirs - before).dot(n))
		var at := Vector3.ZERO
		for k in c.get_collision_count():
			at += c.get_position(k) / c.get_collision_count()
		var kick := (1.0 + (BOUNCE if impact > CRASH_MIN else 0.0)) * impact
		var felt := impact                       # lo que se siente adentro: contra otro auto, menos que contra una pared
		if other:
			var mine := kick * other._mass() / (_mass() + other._mass())
			other.shove(-n * (kick - mine), at, impact * 0.75)
			kick = mine
			felt *= 0.75
		var after := before + n * kick
		var fwd := -global_basis.z
		velocity.x = after.x
		velocity.z = after.z
		speed = after.dot(fwd)
		if impact > CRASH_MIN:
			_twirl(n * kick * (1.0 if other else 0.5), at)
		if other == null and absf(fwd.dot(n)) < 0.6 and absf(speed) > 1.0:      # roza la pared: se acomoda a lo largo
			var along := (fwd - n * fwd.dot(n)).normalized()
			rotation.y = rotate_toward(rotation.y, atan2(-along.x, -along.z), 2.2 * delta)
			speed = move_toward(speed, 0.0, 3.0 * delta)
		if felt > CRASH_MIN:
			crash(felt, at)
		return true
	return false


func _mass() -> float:
	return 0.2 if def.bike else 1.0


## Un golpe lejos del centro lo hace girar.
func _twirl(push: Vector3, at: Vector3) -> void:
	_yaw_v = clampf(_yaw_v + (at - global_position).cross(push).y * 0.2, -4.0, 4.0)


## Con qué velocidad sale el que va en la moto al chocar.
func throw_velocity() -> Vector3:
	var v := last_v * 0.55
	return v + Vector3.UP * clampf(2.5 + last_v.length() * 0.2, 3.0, 6.0)


func _rest_lean() -> float:
	return LYING if fallen else STAND


## La moto sola no se duerme a medio caer.
func _settled() -> bool:
	return not def.bike or _tilt == null or absf(_tilt.rotation.z - _rest_lean()) < 0.03


## Una piña: abolla apenas, sacude la carrocería y avisa al que maneja.
func take_hit(hit: Hit) -> void:
	wake()
	if hit.source:
		var p := to_local(hit.source.global_position)
		p.x = clampf(p.x, -def.size.x * 0.5, def.size.x * 0.5)
		p.z = clampf(p.z, -def.size.z * 0.5, def.size.z * 0.5)
		_dent(to_global(p), 0.09 if hit.heavy else 0.04)
	health.apply(Hit.make(hit.damage * PUNCH_K, Vector3.ZERO, 0.0, hit.source))
	_update_smoke()
	var push := -signf(global_basis.x.dot(hit.dir)) * (0.05 if hit.heavy else 0.025)
	var tw := create_tween()
	tw.tween_property(_body, "rotation:z", push, 0.05)
	tw.tween_property(_body, "rotation:z", -push * 0.5, 0.09)
	tw.tween_property(_body, "rotation:z", 0.0, 0.1)
	punched.emit(hit)


## Lo empuja otro auto.
func shove(push: Vector3, at: Vector3, impact: float) -> void:
	wake()
	last_v = Vector3(velocity.x, 0.0, velocity.z)
	velocity += Vector3(push.x, 0.0, push.z)
	speed = velocity.dot(-global_basis.z) * (1.0 if driven or ai else 0.6)      # sin nadie adentro rueda menos
	if impact > CRASH_MIN:
		_twirl(push, at)
		crash(impact, at)


## Cabecea hacia donde le pegaron.
func _nod(impact: float, at: Vector3) -> void:
	if def.bike or _body == null:
		return
	var p := to_local(at)
	var k := clampf(impact * 0.005, 0.02, 0.075)
	var a := Vector3(signf(p.z) * k, 0.0, 0.0) if absf(p.z) / def.size.z > absf(p.x) / def.size.x else Vector3(0.0, 0.0, -signf(p.x) * k)
	var tw := create_tween()
	for s: Array in [[a, 0.06], [a * -0.45, 0.13], [Vector3.ZERO, 0.16]]:
		tw.tween_property(_body, "rotation", s[0], s[1])
		tw.parallel().tween_property(_lights, "rotation", s[0], s[1])


## Chispas y vidrios: un solo emisor que va a donde es el choque.
func _burst(at: Vector3, impact: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or cam.global_position.distance_to(at) > 60.0:
		return
	if not is_instance_valid(_sparks):
		_sparks = CPUParticles3D.new()
		_sparks.one_shot = true
		_sparks.emitting = false
		_sparks.explosiveness = 1.0
		_sparks.amount = 18
		_sparks.lifetime = 0.55
		_sparks.local_coords = false
		_sparks.direction = Vector3.UP
		_sparks.spread = 75.0
		_sparks.gravity = Vector3(0, -14, 0)
		_sparks.scale_amount_min = 0.5
		_sparks.scale_amount_max = 1.3
		var ramp := Gradient.new()
		ramp.offsets = PackedFloat32Array([0.0, 0.45, 0.5, 1.0])
		ramp.colors = PackedColorArray([Color(1.0, 0.85, 0.45), Color(1.0, 0.55, 0.15), Color(0.8, 0.9, 0.95), Color(0.75, 0.85, 0.9)])
		ramp.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
		_sparks.color_initial_ramp = ramp
		var m := StandardMaterial3D.new()
		m.vertex_color_use_as_albedo = true
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		var qm := QuadMesh.new()
		qm.size = Vector2(0.07, 0.07)
		qm.material = m
		_sparks.mesh = qm
		_sparks.finished.connect(_sparks.hide)
		get_tree().root.add_child(_sparks)      # no en el tráfico: ahí sólo van autos
	_sparks.global_position = Vector3(at.x, global_position.y + def.belt_h * 0.7, at.z)
	_sparks.initial_velocity_min = 2.0
	_sparks.initial_velocity_max = clampf(impact * 0.6, 4.0, 9.0)
	_sparks.show()
	_sparks.restart()


func crash(impact: float, at: Vector3) -> void:
	if _crash_t > 0.0:
		return
	_crash_t = 0.35
	health.apply(Hit.make((impact - CRASH_MIN) * CRASH_DAMAGE, Vector3.ZERO, 0.0, null))
	_dent(at, clampf(impact * 0.026, 0.06, 0.42))
	_nod(impact, at)
	if impact > 6.0:
		_burst(at, impact)
	_update_smoke()
	crashed.emit(impact)


## Despacio, empujón para el costado; más rápido sale volando para adelante; muy rápido pasa por arriba del auto.
func _body_hit(sp: float, dir: Vector3, side: Vector3) -> Hit:
	if sp <= FLY_MIN:
		return Hit.make((sp - 1.0) * 2.0, dir + side * 2.5, sp * 1.3, self)
	var over := sp > OVER_MIN and not def.bike
	if over:                               # además se va para un lado: si el auto frena, no le cae adentro
		var across := dir.cross(Vector3.UP)
		var k := side.dot(across)
		side = across * (signf(k) if absf(k) > 0.05 else [-1.0, 1.0].pick_random()) * 0.55
	var h := Hit.make((sp - 1.0) * 6.0, dir + side, sp * 0.45 if over else minf(sp * 1.15, 15.0), self, true)
	h.lift = clampf(5.0 + sp * 0.12, 6.5, 8.5) if over else 1.8 + sp * 0.16
	return h


## Golpea a las personas que toca. Cuanto más rápido, más daño y más lejos salen.
func _run_over(delta: float, v: Vector3) -> void:
	for k: Variant in _hit_t.keys():
		_hit_t[k] -= delta
		if _hit_t[k] <= 0.0:
			_hit_t.erase(k)
	var sp := v.length()
	if sp < RUN_OVER_MIN:
		return
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = _bumper_shape
	q.transform = Transform3D(global_basis, global_position + Vector3.UP * 0.9 + v * delta)
	q.collision_mask = BODY_MASK
	for r in get_world_3d().direct_space_state.intersect_shape(q, 8):
		var b := r["collider"] as Node3D
		if b == null or not b.has_method("take_hit") or _hit_t.has(b.get_instance_id()):
			continue
		var to := b.global_position - global_position
		to.y = 0.0
		if to.dot(v) < 0.0:
			continue     # quedó atrás: no lo toca la trompa
		_hit_t[b.get_instance_id()] = 1.0
		var side := (to - v / sp * to.dot(v / sp)).normalized() * 0.35
		b.call("take_hit", _body_hit(sp, v / sp, side))
		if sp <= FLY_MIN:
			_hit_t[b.get_instance_id()] = 0.3      # sigue adelante de la trompa: lo vuelve a empujar
		speed *= 0.88
		ran_over.emit(b)


## Hunde los vértices de la chapa cercanos al golpe (sobre una copia propia de la malla).
func _dent(at: Vector3, depth: float) -> void:
	if _body == null:
		return
	var p := to_local(at)
	p.y = def.belt_h * 0.65
	if def.bike:
		depth *= 0.2
	for mi: MeshInstance3D in [_body, _lights]:
		mi.mesh = _dented(mi.mesh as ArrayMesh, p, depth)


static func _dented(src: ArrayMesh, p: Vector3, depth: float) -> ArrayMesh:
	var out := ArrayMesh.new()
	for s in src.get_surface_count():
		var a := src.surface_get_arrays(s)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var c: PackedColorArray = a[Mesh.ARRAY_COLOR]
		for i in v.size():
			var w := 1.0 - v[i].distance_to(p) / 0.95
			if w <= 0.0:
				continue
			var inward := Vector3(-v[i].x, -0.15, -v[i].z).normalized()
			# irregular pero igual para vértices que coinciden: no abre la chapa
			var wob := 0.6 + 0.4 * sin(v[i].x * 17.0 + v[i].z * 23.0 + v[i].y * 11.0)
			v[i] += inward * depth * w * wob
			c[i] = c[i].lerp(Color(0.2, 0.19, 0.18), 0.35 * w * wob)
		a[Mesh.ARRAY_VERTEX] = v
		a[Mesh.ARRAY_COLOR] = c
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		out.surface_set_material(s, src.surface_get_material(s))
	return out


func _update_smoke() -> void:
	if health.ratio() > 0.45:
		return
	if _smoke == null:
		_smoke = CPUParticles3D.new()
		_smoke.position = Vector3(0, def.hood_h, def.axle_front * def.size.z)
		_smoke.amount = 18
		_smoke.lifetime = 1.8
		_smoke.preprocess = 1.8      # sin esto, las que no nacieron se ven como una bola negra
		_smoke.local_coords = false
		_smoke.direction = Vector3.UP
		_smoke.spread = 15.0
		_smoke.gravity = Vector3(0.4, 1.2, 0)
		_smoke.initial_velocity_min = 0.6
		_smoke.initial_velocity_max = 1.3
		_smoke.scale_amount_min = 0.7
		_smoke.scale_amount_max = 1.5
		var ramp := Gradient.new()
		ramp.colors = PackedColorArray([Color(1, 1, 1, 0.55), Color(1, 1, 1, 0.0)])
		_smoke.color_ramp = ramp
		var dot := GradientTexture2D.new()
		var gr := Gradient.new()
		gr.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0)])
		dot.gradient = gr
		dot.fill = GradientTexture2D.FILL_RADIAL
		dot.fill_from = Vector2(0.5, 0.5)
		dot.fill_to = Vector2(0.5, 0.0)
		var m := StandardMaterial3D.new()
		m.albedo_texture = dot
		m.vertex_color_use_as_albedo = true
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		var qm := QuadMesh.new()
		qm.material = m
		_smoke.mesh = qm
		add_child(_smoke)
	_smoke.color = Color(0.12, 0.12, 0.12) if is_wrecked() else Color(0.7, 0.7, 0.7)


func _process(delta: float) -> void:
	# Ruedas: giran con la velocidad (también con piloto automático) y las delanteras doblan.
	var v := get_real_velocity().dot(-global_basis.z) if not autopilot else speed
	_spin = wrapf(_spin - v / def.wheel_r * delta, 0.0, TAU)
	for i in _wheels.size():
		var side := -1.0 if i % 2 == 0 and not def.bike else 1.0
		_wheel_meshes[i].basis = Basis(Vector3.RIGHT, _spin if spin_wheels else 0.0) * CarBody.wheel_basis(side)
		if i < _wheels.size() / 2:
			_wheels[i].rotation.y = lerpf(_wheels[i].rotation.y, _steer_vis * (0.12 if def.bike else 0.45), clampf(delta * 12.0, 0.0, 1.0))
	if not def.bike:
		_sway(delta)
	if def.bike:
		var lean := _rest_lean() if rider == null else clampf(_steer_vis * absf(speed) * 0.045, -0.6, 0.6)
		_tilt.rotation.z = lerpf(_tilt.rotation.z, lean, clampf(delta * 6.0, 0.0, 1.0))
		_tilt.position.y = def.size.x * 0.3 * smoothstep(0.7, LYING, _tilt.rotation.z)
	var braking := driven and Input.get_axis("move_back", "move_forward") < 0.0 and speed > 0.5
	if ai:
		braking = ai.throttle < -0.1 or ai.limit < 0.3
	var on := (driven or ai != null) and not is_wrecked() and Meshes.night > 0.05
	_tail_mat.emission_energy_multiplier = 3.0 if braking else (1.8 if on else 0.8)
	_glow.visible = on
	if _beam:
		_beam.visible = on and driven
	elif on and driven:
		_add_beam()


static var _heads: StandardMaterial3D
static var _pool: ShaderMaterial
static var _glows: Dictionary = {}      ## CarDef -> malla de destellos y luz en el piso


static func _head_material() -> StandardMaterial3D:
	if _heads == null:
		_heads = Meshes.lamp_material(Color(1.0, 0.95, 0.8), 1.3, 3.0)
	return _heads


## Destellos de los faros, blancos adelante y rojos atrás, y la mancha de luz en la calle. La usan todos los autos prendidos.
static func _glow_mesh(d: CarDef) -> ArrayMesh:
	if _glows.has(d):
		return _glows[d]
	var half := d.size * 0.5
	var c := Meshes.Builder.new()
	if d.bike:
		c.add_corona(Vector3(0, d.nose_h, -half.z + 0.12), Color(1.0, 0.94, 0.8), 0.9)
		c.add_corona(Vector3(0, d.deck_h - 0.03, half.z + 0.05), Color(1.0, 0.12, 0.08), 0.5)
	for sx: float in ([] if d.bike else [-1.0, 1.0]):
		c.add_corona(Vector3(sx * (half.x - 0.28), d.nose_h - 0.13, -half.z - 0.05), Color(1.0, 0.94, 0.8), 0.85)
		c.add_corona(Vector3(sx * (half.x - 0.24), d.deck_h - 0.2, half.z + 0.05), Color(1.0, 0.12, 0.08), 0.62)
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, c.arrays())
	m.surface_set_material(0, Meshes.corona_material())
	var g := Meshes.Builder.new()
	var y := 0.19                          # por encima del cordón
	var z0 := -half.z - 0.3
	g.add_quad_uv(Vector3(-3.6, y, z0), Vector3(3.6, y, z0), Vector3(3.6, y, z0 - 15.0), Vector3(-3.6, y, z0 - 15.0), Vector3.UP, Color.WHITE, 0, 0.0, 1.0, 0.0, 1.0)
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, g.arrays())
	if _pool == null:
		var sh := Shader.new()
		sh.code = """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
void fragment() {
	// dos conos que se abren hacia adelante; v = 1 junto al auto
	float d = 1.0 - UV.y;
	float w = 0.10 + d * 0.34;
	float x = UV.x - 0.5;
	float a = exp(-pow((x - 0.11) / w, 2.0) * 3.5) + exp(-pow((x + 0.11) / w, 2.0) * 3.5);
	float edge = smoothstep(0.5, 0.36, abs(x));
	ALBEDO = vec3(1.0, 0.9, 0.7) * a * edge * smoothstep(0.0, 0.1, d) * pow(1.0 - d, 1.5) * 0.42;
}
"""
		_pool = ShaderMaterial.new()
		_pool.shader = sh
	m.surface_set_material(1, _pool)
	_glows[d] = m
	return m


## Faro de verdad: sólo en el auto que maneja el jugador (ilumina paredes, árboles y gente).
func _add_beam() -> void:
	_beam = SpotLight3D.new()
	_beam.position = Vector3(0, def.nose_h, -def.size.z * 0.5)
	_beam.rotation.x = -0.07
	_beam.light_color = Color(1.0, 0.92, 0.76)
	_beam.light_energy = 14.0
	_beam.light_specular = 0.2
	_beam.spot_range = 34.0
	_beam.spot_angle = 33.0
	_beam.spot_angle_attenuation = 1.4
	_beam.spot_attenuation = 0.9
	add_child(_beam)


## Velocidad real en el plano, incluso si va sin conductor.
func moving() -> float:
	return Vector2(velocity.x, velocity.z).length()


## rad/s con que dobla el jugador (izquierda positivo).
func turning() -> float:
	return _turn_v if speed > 0.0 else 0.0


func kmh() -> float:
	return absf(speed) * 3.6
