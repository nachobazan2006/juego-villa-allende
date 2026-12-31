class_name CameraRig
extends Node3D
## Cámara en tercera persona: sigue a un objetivo, gira con el mouse y choca con edificios (SpringArm3D).

@export var mouse_sensitivity := 0.0025
var target: Node3D
var arm_length := 4.5
var target_height := 1.6
var yaw := 0.0
var pitch := -0.25
var auto_follow := false  ## en el auto y en el recorrido automático, la cámara se acomoda detrás
var closeup: Node3D        ## con quién está hablando: la cámara se arrima a los dos
var _close_k := 0.0
var _close_at := Vector3.ZERO
var _shake_m := 0.09       ## m de la sacudida más fuerte
var _shake := 0.0          ## 0 a 1; baja sola
var _arm: SpringArm3D
var camera: Camera3D


func _ready() -> void:
	_arm = SpringArm3D.new()
	var s := SphereShape3D.new()
	s.radius = 0.25
	_arm.shape = s
	_arm.collision_mask = CellBuilder.WORLD_LAYER
	_arm.spring_length = arm_length
	add_child(_arm)
	camera = Camera3D.new()
	camera.fov = 70.0
	camera.far = 700.0
	camera.near = 0.1
	_arm.add_child(camera)
	camera.current = true


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var mm := event as InputEventMouseMotion
		yaw -= mm.relative.x * mouse_sensitivity
		pitch = clampf(pitch - mm.relative.y * mouse_sensitivity, -1.2, 0.35)


func set_target(t: Node3D, length: float, height: float) -> void:
	target = t
	arm_length = length
	target_height = height


func _physics_process(delta: float) -> void:
	_shake = maxf(0.0, _shake - delta * 4.5)
	camera.h_offset = randf_range(-1.0, 1.0) * _shake * _shake * _shake_m
	camera.v_offset = randf_range(-1.0, 1.0) * _shake * _shake * _shake_m
	if target == null:
		return
	if auto_follow:
		var fwd := -target.global_basis.z
		var want := atan2(-fwd.x, -fwd.z)
		yaw = lerp_angle(yaw, want, clampf(delta * 2.5, 0.0, 1.0))
	_close_k = move_toward(_close_k, 1.0 if is_instance_valid(closeup) else 0.0, delta * 1.5)
	if is_instance_valid(closeup):
		_close_at = closeup.global_position
	var near := smoothstep(0.0, 1.0, _close_k)
	var focus := target.global_position + Vector3.UP * target_height
	focus = focus.lerp(_close_at + Vector3.UP * 1.45, 0.5 * near)
	global_position = global_position.lerp(focus, clampf(delta * 12.0, 0.0, 1.0))
	rotation = Vector3(pitch, yaw, 0)
	_arm.spring_length = lerpf(_arm.spring_length, arm_length * (1.0 - 0.36 * near), clampf(delta * 4.0, 0.0, 1.0))


## Sacudida de impacto (0 a 1). meters = cuánto se corre la más fuerte.
func shake(k: float, meters := 0.09) -> void:
	_shake_m = meters
	_shake = maxf(_shake, k)


## Dirección "adelante" de la cámara en el plano (para mover al personaje).
func flat_basis() -> Basis:
	return Basis(Vector3.UP, yaw)
