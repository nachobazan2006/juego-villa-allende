class_name Human
extends Node3D
## Persona con esqueleto (avatares Microsoft Rocketbox, MIT; ver tools/characters/build_characters.gd).
## Caminar, correr y respirar son animaciones; la guardia, las piñas, el salto y los sacudones se suman por código
## encima de la animación. Mira hacia -Z. Origen en los pies.

const WALK_CLIP_SPEED := 1.4  ## m/s a los que fue animado cada clip
const RUN_CLIP_SPEED := 3.07
const SIDES := ["L", "R"]     ## 0 izquierda, 1 derecha (igual que AttackDef.hand)

var model := "male_09"        ## res://characters/<model>.scn; cambiar antes de agregarlo al árbol
var guard := false            ## puños en alto
var down := false             ## tirado en el piso
var sit := 0.0                ## alto del asiento sobre los pies (0 = de pie)
var _set := ""                ## prefijo de los clips: "f_" para mujeres
var _skel: Skeleton3D
var _size := 1.0             ## escala del modelo (Marlon mide 1,95 m)
var _anim: AnimationPlayer
var _bones: Dictionary = {}
var _upper := [Vector3.DOWN, Vector3.DOWN]  ## dirección actual de brazo y antebrazo
var _fore := [Vector3.DOWN, Vector3.DOWN]
var _guard_k := 0.0
var _air_k := 0.0
var _down_k := 0.0
var _sit_k := 0.0
var _sit_h := 0.45
var _twist := 0.0
var _lean := 0.0
var _atk: AttackDef
var _atk_t := 0.0
var _flinch_t := 0.0


func _ready() -> void:
	_skel = (load("res://characters/%s.scn" % model) as PackedScene).instantiate() as Skeleton3D
	_skel.name = "Esqueleto"
	_size = _skel.scale.y
	_skel.rotation.y = PI
	add_child(_skel)
	for m: MeshInstance3D in _skel.find_children("*", "MeshInstance3D", true, false):
		m.layers = 1 | DayNight.BODY_LAYER      # los alumbran las luces cercanas de noche
	for i in _skel.get_bone_count():
		_bones[_skel.get_bone_name(i).trim_prefix("Bip01 ")] = i
	_anim = AnimationPlayer.new()
	_anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	add_child(_anim)
	_anim.add_animation_library("", load("res://characters/anims.res") as AnimationLibrary)
	_set = "f_" if model.begins_with("female") or _skel.has_meta("mujer") else ""
	_anim.play(_set + "idle")
	_anim.seek(randf() * 8.0, true)


## Empieza la animación de una piña (los tiempos salen del AttackDef).
func punch(def: AttackDef) -> void:
	_atk = def
	_atk_t = 0.0


## Sacudón al recibir un golpe.
func flinch() -> void:
	_flinch_t = 0.3
	_atk = null


## Llamar cada cuadro: velocidad horizontal (m/s) y si está en el piso.
func animate(delta: float, hspeed: float, grounded: bool) -> void:
	if _skel == null:
		return
	var clip := "idle"
	var rate := 1.0
	if hspeed > 2.4:
		clip = "run"
		rate = clampf(hspeed / RUN_CLIP_SPEED / _size, 0.9, 2.0)
	elif hspeed > 0.25:
		clip = "walk"
		rate = clampf(hspeed / WALK_CLIP_SPEED / _size, 0.6, 1.8)
	clip = _set + clip
	if _anim.current_animation != clip:
		_anim.play(clip, 0.2)
	_anim.advance(delta * rate)

	_air_k = move_toward(_air_k, 0.0 if grounded or down else 1.0, delta * 7.0)
	if _air_k > 0.0:
		_aim("L Thigh", Vector3(0.1, -0.75, 0.65), _air_k)
		_aim("L Calf", Vector3(0.0, -0.8, -0.6), _air_k)
		_aim("R Thigh", Vector3(-0.1, -1.0, 0.1), _air_k)
		_aim("R Calf", Vector3(0.0, -0.8, -0.55), _air_k)
	var seated := _sit_pose(delta)
	_fight(delta)

	# Caída de espaldas girando sobre los talones; se levanta más despacio de lo que cae.
	_down_k = move_toward(_down_k, 1.0 if down else 0.0, delta * (3.2 if down else 1.4))
	var fall := _down_k * _down_k if down else smoothstep(0.0, 1.0, _down_k)
	rotation.x = fall * PI * 0.5
	position.y = fall * 0.13 + seated
	position.z = 0.5 * smoothstep(0.0, 1.0, _sit_k)


## Sentado: la cadera baja al asiento (medio metro detrás de los pies) y las piernas se doblan. Devuelve cuánto baja el cuerpo.
func _sit_pose(delta: float) -> float:
	if sit > 0.0:
		_sit_h = sit
	_sit_k = move_toward(_sit_k, 1.0 if sit > 0.0 and not down else 0.0, delta * 1.8)
	if _sit_k <= 0.0:
		return 0.0
	var k := smoothstep(0.0, 1.0, _sit_k)
	var hip := _sit_h / _size + 0.11
	var drop := (hip - _skel.get_bone_global_pose(_bones["Pelvis"]).origin.y) * k
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		_aim(SIDES[i] + " Thigh", Vector3(0.16 * s, 0.0, 1.0), k)
		var knee := _skel.get_bone_global_pose(_bones[SIDES[i] + " Calf"]).origin
		var shin := knee.distance_to(_skel.get_bone_global_pose(_bones[SIDES[i] + " Foot"]).origin)
		var c := clampf((hip - 0.09) / shin, 0.3, 1.0)      # asiento bajo: los pies van más adelante
		_aim(SIDES[i] + " Calf", Vector3(0.0, -c, sqrt(1.0 - c * c)), k)
		_aim(SIDES[i] + " UpperArm", Vector3(0.22 * s, -0.9, 0.35), k)
		_aim(SIDES[i] + " Forearm", Vector3(-0.12 * s, -0.25, 1.0), k)
	return drop * _size


func _fight(delta: float) -> void:
	_guard_k = move_toward(_guard_k, 1.0 if (guard or _atk) and not down else 0.0, delta * 7.0)
	_flinch_t = maxf(0.0, _flinch_t - delta)
	_lean = lerpf(_lean, -0.4 if _flinch_t > 0.1 else 0.0, clampf(delta * 14.0, 0.0, 1.0))
	var twist := 0.0
	var k := clampf(delta * (32.0 if _atk else 12.0), 0.0, 1.0)
	var up: Array[Vector3] = [Vector3(0.2, -0.8, 0.5), Vector3(-0.2, -0.8, 0.5)]
	var fo: Array[Vector3] = [Vector3(-0.3, 0.75, 0.6), Vector3(0.3, 0.75, 0.6)]
	if _atk:
		_atk_t += delta
		var h := _atk.hand
		var s := 1.0 if h == 0 else -1.0  # izquierda = +X del esqueleto (mira a +Z)
		if _atk_t < _atk.windup:
			up[h] = Vector3(0.35 * s, -0.75, -0.45)
			fo[h] = Vector3(-0.05 * s, 0.35, 0.9)
			twist = 0.4 * s
		elif _atk_t < _atk.windup + _atk.active + 0.05:
			up[h] = Vector3(0.7 * s, 0.0, 0.7) if _atk.heavy else Vector3(-0.15 * s, 0.0, 1.0)
			fo[h] = Vector3(-0.75 * s, 0.1, 0.65) if _atk.heavy else Vector3(-0.15 * s, 0.05, 1.0)
			twist = (-0.8 if _atk.heavy else -0.5) * s
		if _atk_t >= _atk.total():
			_atk = null
	_twist = lerpf(_twist, twist, k)
	if absf(_twist) + absf(_lean) > 0.005:
		_turn("Spine1", Quaternion(Vector3.UP, _twist) * Quaternion(Vector3.RIGHT, _lean))
		_turn("Head", Quaternion(Vector3.UP, -_twist * 0.8))
	for i in 2:
		_upper[i] = (_upper[i] as Vector3).lerp(up[i].normalized(), k)
		_fore[i] = (_fore[i] as Vector3).lerp(fo[i].normalized(), k)
		if _guard_k > 0.0:
			_aim(SIDES[i] + " UpperArm", _upper[i], _guard_k)
			_aim(SIDES[i] + " Forearm", _fore[i], _guard_k)
			_aim(SIDES[i] + " Hand", _fore[i], _guard_k)
			for f in range(1, 5):
				for j: String in ["", "1", "2"]:
					var b: int = _bones.get("%s Finger%d%s" % [SIDES[i], f, j], -1)
					if b >= 0:
						_skel.set_bone_pose_rotation(b, _skel.get_bone_pose_rotation(b) * Quaternion(Vector3.BACK, 1.25 * _guard_k))


## Apunta un hueso (eje X = largo del hueso) hacia `dir`, en el espacio del esqueleto, con peso w.
func _aim(bone: String, dir: Vector3, w: float) -> void:
	var x := _skel.get_bone_global_pose(_bones[bone]).basis.x.normalized()
	_turn(bone, Quaternion.IDENTITY.slerp(Quaternion(x, dir.normalized()), w))


## Gira un hueso (y lo que cuelga de él) en el espacio del esqueleto.
func _turn(bone: String, q: Quaternion) -> void:
	var b: int = _bones[bone]
	var parent := _skel.get_bone_global_pose(_skel.get_bone_parent(b)).basis.get_rotation_quaternion()
	var now := _skel.get_bone_global_pose(b).basis.get_rotation_quaternion()
	_skel.set_bone_pose_rotation(b, (parent.inverse() * q * now).normalized())
