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
const PUNCH_K := 0.35              ## la chapa aguanta más que una persona
const PARKED_RANGE := 170.0
const STAND := 0.14                ## moto apoyada en la pata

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
var _tail_mat: StandardMaterial3D
var _glow: MeshInstance3D
var _beam: SpotLight3D
var _smoke: CPUParticles3D
var _hit_t: Dictionary = {}        ## cuerpo -> segundos hasta poder atropellarlo de nuevo
var _crash_t := 0.0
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
	_tilt.add_child(_body)
	# Luces: superficies emisivas aparte (con glow encendido brillan suave).
	var lm := ArrayMesh.new()
	lm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, _meshes["heads"])
	lm.surface_set_material(0, _head_material())
	lm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, _meshes["tails"])
	_tail_mat = Meshes.emissive_material(Color(0.8, 0.05, 0.03), 0.8).duplicate() as StandardMaterial3D
	lm.surface_set_material(1, _tail_mat)
	_lights = MeshInstance3D.new()
	_lights.mesh = lm
	_lights.visibility_range_end = 110.0
	_lights.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_tilt.add_child(_lights)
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
	if on:
		wake()


## Sube a alguien a la moto (vacío = la deja sola). En los autos no se ve.
func set_rider(model: String) -> void:
	if rider:
		rider.queue_free()
		rider = null
	if model == "" or not def.bike:
		return
	rider = Human.new()
	rider.model = model
	_tilt.add_child(rider)
	rider.ride(def)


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
	var fwd := -global_basis.z
	var desired := fwd * speed
	var g := def.grip * (0.35 if handbrake else 1.0)
	var horiz := Vector3(velocity.x, 0, velocity.z).lerp(desired, clampf(g * delta, 0.0, 1.0))
	velocity.x = horiz.x
	velocity.z = horiz.z
	velocity.y = 0.0 if is_on_floor() else velocity.y - gravity * delta
	_run_over(delta, horiz)
	move_and_slide()
	_crash_t -= delta
	_check_crash(horiz)
	# Si una pared frena al auto, la velocidad interna se ajusta a la real.
	var actual := get_real_velocity().dot(fwd)
	if absf(actual) < absf(speed) - 4.0:
		speed = actual
	if not driven and ai == null and absf(speed) < 0.1 and horiz.length() < 0.1 and is_on_floor():
		_sleep()


func _check_crash(before: Vector3) -> void:
	for i in get_slide_collision_count():
		var c := get_slide_collision(i)
		var n := c.get_normal()
		if absf(n.y) > 0.5:
			continue
		var impact := maxf(0.0, -before.dot(n))
		var other := c.get_collider() as Car
		if other and impact > 0.5:
			other.shove(-n * impact * 0.6, c.get_position(), impact)
		if impact > 1.0:
			speed *= 0.65 if other else 0.4
		if impact > CRASH_MIN:
			crash(impact, c.get_position())
		return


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
	velocity += Vector3(push.x, 0.0, push.z)
	if impact > CRASH_MIN:
		crash(impact * 0.8, at)


func crash(impact: float, at: Vector3) -> void:
	if _crash_t > 0.0:
		return
	_crash_t = 0.35
	health.apply(Hit.make((impact - CRASH_MIN) * CRASH_DAMAGE, Vector3.ZERO, 0.0, null))
	_dent(at, clampf(impact * 0.018, 0.06, 0.3))
	_update_smoke()
	crashed.emit(impact)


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
		b.call("take_hit", Hit.make((sp - 1.0) * 6.0, v / sp + side, sp * 0.75, self, sp > 4.0))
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
	if def.bike:
		var lean := STAND if rider == null else clampf(_steer_vis * absf(speed) * 0.045, -0.6, 0.6)
		_tilt.rotation.z = lerpf(_tilt.rotation.z, lean, clampf(delta * 6.0, 0.0, 1.0))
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


func kmh() -> float:
	return absf(speed) * 3.6
