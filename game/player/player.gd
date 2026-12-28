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
var _visual: Node3D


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
	_visual = MeshInstance3D.new()
	var b := Meshes.Builder.new()
	b.add_box(Vector3(0, 0.45, 0), Vector3(0.38, 0.9, 0.3), Color(0.2, 0.25, 0.45))
	b.add_box(Vector3(0, 1.2, 0), Vector3(0.5, 0.65, 0.32), Color(0.85, 0.35, 0.2))
	b.add_box(Vector3(0, 1.67, 0), Vector3(0.3, 0.3, 0.3), Color(0.85, 0.68, 0.55))
	b.add_box(Vector3(0, 1.67, -0.17), Vector3(0.12, 0.06, 0.04), Color(0.1, 0.1, 0.1))
	(_visual as MeshInstance3D).mesh = b.to_mesh()
	add_child(_visual)
	floor_snap_length = 0.3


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


func set_active(on: bool) -> void:
	visible = on
	controls_enabled = on
	set_physics_process(on)
	collision_layer = PLAYER_LAYER if on else 0
	collision_mask = (CellBuilder.WORLD_LAYER | Car.CAR_LAYER) if on else 0
