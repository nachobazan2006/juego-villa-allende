class_name Car
extends CharacterBody3D
## Auto arcade cinemático: sin física de ruedas, fácil de manejar y barato.

const CAR_LAYER := 4

@export var def: CarDef
var speed := 0.0  ## m/s, positivo hacia adelante
var driven := false
var autopilot := false
var gravity := 20.0
var _wheels: Array[Node3D] = []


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
	b.add_box(Vector3(-s.x * 0.32, s.y * 0.45, -s.z * 0.5), Vector3(0.3, 0.15, 0.05), Color(1, 0.95, 0.7))
	b.add_box(Vector3(s.x * 0.32, s.y * 0.45, -s.z * 0.5), Vector3(0.3, 0.15, 0.05), Color(1, 0.95, 0.7))
	b.add_box(Vector3(-s.x * 0.32, s.y * 0.45, s.z * 0.5), Vector3(0.3, 0.12, 0.05), Color(0.8, 0.05, 0.05))
	b.add_box(Vector3(s.x * 0.32, s.y * 0.45, s.z * 0.5), Vector3(0.3, 0.12, 0.05), Color(0.8, 0.05, 0.05))
	var body := MeshInstance3D.new()
	body.mesh = b.to_mesh()
	add_child(body)
	var wb := Meshes.Builder.new()
	wb.add_box(Vector3.ZERO, Vector3(0.25, 0.62, 0.62), Color(0.08, 0.08, 0.08))
	var wmesh := wb.to_mesh()
	for p: Vector3 in [Vector3(-1, 0, -1), Vector3(1, 0, -1), Vector3(-1, 0, 1), Vector3(1, 0, 1)]:
		var w := MeshInstance3D.new()
		w.mesh = wmesh
		w.position = Vector3(p.x * (s.x * 0.5 - 0.05), 0.31, p.z * s.z * 0.32)
		add_child(w)
		_wheels.append(w)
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
	for i in 2:
		_wheels[i].rotation.y = steer * 0.45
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


func kmh() -> float:
	return absf(speed) * 3.6
