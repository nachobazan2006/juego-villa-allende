class_name Player
extends CharacterBody3D
## Personaje a pie: caminar, correr, saltar. Movimiento relativo a la cámara.

const PLAYER_LAYER := 2

@export var walk_speed := 4.5
@export var run_speed := 8.5
@export var jump_velocity := 5.5
@export var gravity := 20.0
var rig: CameraRig
var controls_enabled := true
var _visual: Human
## Sólo para capturas de control: --pose=<m/s> anima el cuerpo a esa velocidad sin moverlo.
var _pose_speed := -1.0


func _ready() -> void:
	collision_layer = PLAYER_LAYER
	collision_mask = CellBuilder.WORLD_LAYER | Car.CAR_LAYER
	var col := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.35
	cap.height = 1.75
	col.shape = cap
	col.position.y = 0.875
	add_child(col)
	_visual = Human.new()
	_visual.name = "Cuerpo"
	add_child(_visual)
	floor_snap_length = 0.3
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--pose="):
			_pose_speed = a.get_slice("=", 1).to_float()


func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= gravity * delta
	var input := Vector2.ZERO
	if controls_enabled:
		input = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
		if Input.is_action_just_pressed("jump") and is_on_floor():
			velocity.y = jump_velocity
	var speed := run_speed if Input.is_action_pressed("run") else walk_speed
	var dir := rig.flat_basis() * Vector3(input.x, 0, input.y) if rig else Vector3.ZERO
	var target_v := dir * speed
	var accel := 14.0 if is_on_floor() else 4.0
	velocity.x = move_toward(velocity.x, target_v.x, accel * speed * delta)
	velocity.z = move_toward(velocity.z, target_v.z, accel * speed * delta)
	if dir.length_squared() > 0.01:
		var want := atan2(-dir.x, -dir.z)
		rotation.y = lerp_angle(rotation.y, want, clampf(delta * 12.0, 0.0, 1.0))
	move_and_slide()
	var hs := Vector2(velocity.x, velocity.z).length() if _pose_speed < 0.0 else _pose_speed
	_visual.animate(delta, hs, is_on_floor())


func set_active(on: bool) -> void:
	visible = on
	controls_enabled = on
	set_physics_process(on)
	collision_layer = PLAYER_LAYER if on else 0
	collision_mask = (CellBuilder.WORLD_LAYER | Car.CAR_LAYER) if on else 0
