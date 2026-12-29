class_name Car
extends CharacterBody3D
## Auto arcade cinemático: sin física de ruedas, fácil de manejar y barato.

const CAR_LAYER := 4

@export var def: CarDef
var speed := 0.0  ## m/s, positivo hacia adelante
var driven := false
var autopilot := false
var gravity := 20.0
var _wheels: Array[Node3D] = []  ## pivotes (giran para doblar)
var _wheel_meshes: Array[MeshInstance3D] = []  ## ruedas (rotan con la velocidad)
var _spin := 0.0
var _steer_vis := 0.0
var _tail_mat: StandardMaterial3D
var spin_wheels := true


func _ready() -> void:
	if def == null:
		def = CarDef.new()
	collision_layer = CAR_LAYER
	collision_mask = CellBuilder.WORLD_LAYER
	var col := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(def.size.x, def.size.y * 0.7, def.size.z)
	col.shape = bs
	col.position.y = def.size.y * 0.45
	add_child(col)
	var s := def.size
	var b := Meshes.Builder.new()
	b.add_box(Vector3(0, s.y * 0.38, 0), Vector3(s.x, s.y * 0.45, s.z), def.body_color)
	b.add_box(Vector3(0, s.y * 0.78, 0.25), Vector3(s.x * 0.88, s.y * 0.38, s.z * 0.55), def.cabin_color)
	var body := MeshInstance3D.new()
	body.mesh = b.to_mesh()
	add_child(body)
	# Luces: superficies emisivas aparte (con glow encendido brillan suave).
	var heads := Meshes.Builder.new()
	heads.add_box(Vector3(-s.x * 0.32, s.y * 0.45, -s.z * 0.5), Vector3(0.3, 0.15, 0.05), Color.WHITE)
	heads.add_box(Vector3(s.x * 0.32, s.y * 0.45, -s.z * 0.5), Vector3(0.3, 0.15, 0.05), Color.WHITE)
	var tails := Meshes.Builder.new()
	tails.add_box(Vector3(-s.x * 0.32, s.y * 0.45, s.z * 0.5), Vector3(0.3, 0.12, 0.05), Color.WHITE)
	tails.add_box(Vector3(s.x * 0.32, s.y * 0.45, s.z * 0.5), Vector3(0.3, 0.12, 0.05), Color.WHITE)
	var lm := ArrayMesh.new()
	lm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, heads.arrays())
	lm.surface_set_material(0, Meshes.emissive_material(Color(1.0, 0.95, 0.8), 2.5))
	lm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, tails.arrays())
	_tail_mat = Meshes.emissive_material(Color(0.9, 0.05, 0.03), 1.2)
	lm.surface_set_material(1, _tail_mat)
	var lights := MeshInstance3D.new()
	lights.mesh = lm
	lights.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(lights)
	# Ruedas: cilindro de 10 lados con llanta clara; pivote para doblar + malla que rota.
	var wb := Meshes.Builder.new()
	wb.add_cylinder(Vector3(0, -0.13, 0), 0.31, 0.26, 10, Color(0.12, 0.12, 0.12), Meshes.layer("metal"), Color(0.7, 0.7, 0.72))
	wb.add_tri(Vector3(0, -0.13, 0), Vector3(0.31, -0.13, 0), Vector3(0, -0.13, 0.31), Vector3.DOWN, Color(0.7, 0.7, 0.72))
	var wmesh := wb.to_mesh()
	for p: Vector3 in [Vector3(-1, 0, -1), Vector3(1, 0, -1), Vector3(-1, 0, 1), Vector3(1, 0, 1)]:
		var pivot := Node3D.new()
		pivot.position = Vector3(p.x * (s.x * 0.5 - 0.05), 0.31, p.z * s.z * 0.32)
		add_child(pivot)
		var w := MeshInstance3D.new()
		w.mesh = wmesh
		w.basis = Basis(Vector3.FORWARD, PI * 0.5 * p.x)
		pivot.add_child(w)
		_wheels.append(pivot)
		_wheel_meshes.append(w)
	floor_snap_length = 0.4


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
	if throttle > 0.0:
		speed += (def.acceleration if speed >= 0.0 else def.brake) * throttle * delta
	elif throttle < 0.0:
		speed += (def.brake if speed > 0.0 else def.acceleration * 0.7) * throttle * delta
	speed = move_toward(speed, 0.0, def.drag * delta + (def.brake * 0.8 * delta if handbrake else 0.0))
	speed = clampf(speed, -def.reverse_speed, def.max_speed)
	# Giro: más fuerte a baja velocidad, nunca parado.
	var sf := clampf(absf(speed) / 6.0, 0.0, 1.0) * (1.0 - 0.45 * absf(speed) / def.max_speed)
	rotation.y += steer * def.steer_rate * sf * signf(speed) * delta
	_steer_vis = steer
	var fwd := -global_basis.z
	var desired := fwd * speed
	var g := def.grip * (0.35 if handbrake else 1.0)
	var horiz := Vector3(velocity.x, 0, velocity.z).lerp(desired, clampf(g * delta, 0.0, 1.0))
	velocity.x = horiz.x
	velocity.z = horiz.z
	velocity.y = 0.0 if is_on_floor() else velocity.y - gravity * delta
	move_and_slide()
	if get_slide_collision_count() > 0:
		for i in get_slide_collision_count():
			var n := get_slide_collision(i).get_normal()
			if absf(n.y) < 0.5 and fwd.dot(n) * signf(speed) < -0.3:
				speed *= 0.4  # choque frontal: pierde velocidad
				break
	# Si una pared frena al auto, la velocidad interna se ajusta a la real.
	var actual := get_real_velocity().dot(fwd)
	if absf(actual) < absf(speed) - 4.0:
		speed = actual


func _process(delta: float) -> void:
	# Ruedas: giran con la velocidad (también con piloto automático) y las delanteras doblan.
	var v := get_real_velocity().dot(-global_basis.z) if not autopilot else speed
	_spin = wrapf(_spin - v / 0.31 * delta, 0.0, TAU)
	for i in 4:
		var side := -1.0 if i % 2 == 0 else 1.0
		_wheel_meshes[i].basis = Basis(Vector3.RIGHT, _spin if spin_wheels else 0.0) * Basis(Vector3.FORWARD, PI * 0.5 * side)
		if i < 2:
			_wheels[i].rotation.y = lerpf(_wheels[i].rotation.y, _steer_vis * 0.45, clampf(delta * 12.0, 0.0, 1.0))
	var braking := driven and Input.get_axis("move_back", "move_forward") < 0.0 and speed > 0.5
	_tail_mat.emission_energy_multiplier = 3.0 if braking else 1.2


func kmh() -> float:
	return absf(speed) * 3.6
