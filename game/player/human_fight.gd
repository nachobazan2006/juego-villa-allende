class_name HumanFight
extends RefCounted
## Pelea fluida (Human.fluid): cada golpe es una serie de posturas de cuerpo entero (cadera, columna, puños y pies)
## con los pies clavados al piso, y los golpes recibidos mueven torso y cabeza con resortes.
## Espacio del esqueleto: mira a +Z, izquierda = +X. Metros y radianes.

## Orden de los datos de una postura. PELVIS y SPINE: (inclinación, giro, ladeo). FOOT: (x, alto, z).
## ELBOW: cuánto se abre el codo (izq., der.). HEEL: cuánto se levanta el talón (izq., der.).
enum { HIP, PELVIS, SPINE, HEAD, HAND_L, HAND_R, FOOT_L, FOOT_R, ELBOW, HEEL }

const GUARD := [
	Vector3(0, -0.07, 0), Vector3(0.06, -0.45, 0), Vector3(0.12, -0.1, 0), Vector3(0.1, 0, 0),
	Vector3(0.1, 1.46, 0.4), Vector3(-0.09, 1.46, 0.24), Vector3(0.12, 0, 0.24), Vector3(-0.17, 0.03, -0.22),
	Vector3.ZERO, Vector3(0, 0.25, 0),
]

## Golpe -> [[fase, {lo que cambia respecto de la guardia}], ...]. Fase: 0 a 1 preparación, 1 contacto, 1 a 2 golpe, 2 a 3 vuelta.
const MOVES := {
	"jab": [
		[0.45, {PELVIS: Vector3(0.06, -0.35, 0), HAND_L: Vector3(0.13, 1.42, 0.3)}],
		[1.0, {HIP: Vector3(0, -0.08, 0.08), PELVIS: Vector3(0.08, -0.7, 0), SPINE: Vector3(0.14, -0.35, 0), HAND_L: Vector3(0, 1.52, 0.76), HAND_R: Vector3(-0.08, 1.48, 0.22), FOOT_L: Vector3(0.12, 0, 0.3)}],
		[1.8, {HIP: Vector3(0, -0.08, 0.08), PELVIS: Vector3(0.08, -0.72, 0), SPINE: Vector3(0.14, -0.36, 0), HAND_L: Vector3(0, 1.52, 0.78), HAND_R: Vector3(-0.08, 1.48, 0.22), FOOT_L: Vector3(0.12, 0, 0.3)}],
	],
	"jab_cuerpo": [
		[0.45, {HIP: Vector3(0.02, -0.12, 0), HAND_L: Vector3(0.14, 1.3, 0.3)}],
		[1.0, {HIP: Vector3(0.02, -0.17, 0.02), PELVIS: Vector3(0.16, -0.65, 0), SPINE: Vector3(0.2, -0.35, 0), HAND_L: Vector3(0, 1.12, 0.76), HAND_R: Vector3(-0.08, 1.36, 0.3), FOOT_L: Vector3(0.12, 0, 0.28)}],
		[1.8, {HIP: Vector3(0.02, -0.17, 0.02), PELVIS: Vector3(0.16, -0.67, 0), SPINE: Vector3(0.2, -0.36, 0), HAND_L: Vector3(0, 1.12, 0.78), HAND_R: Vector3(-0.08, 1.36, 0.3), FOOT_L: Vector3(0.12, 0, 0.28)}],
	],
	"jab_salida": [
		[0.45, {HIP: Vector3(-0.05, -0.1, 0), PELVIS: Vector3(0.06, -0.3, 0.05), HAND_L: Vector3(0.14, 1.4, 0.28)}],
		[1.0, {HIP: Vector3(-0.09, -0.12, 0.1), PELVIS: Vector3(0.1, -0.75, 0.1), SPINE: Vector3(0.14, -0.35, 0.18), HAND_L: Vector3(0.03, 1.5, 0.76), HAND_R: Vector3(-0.16, 1.44, 0.24), FOOT_L: Vector3(0.1, 0, 0.32)}],
		[1.8, {HIP: Vector3(-0.1, -0.12, 0.1), PELVIS: Vector3(0.1, -0.78, 0.1), SPINE: Vector3(0.14, -0.36, 0.2), HAND_L: Vector3(0.03, 1.5, 0.78), HAND_R: Vector3(-0.16, 1.44, 0.24), FOOT_L: Vector3(0.1, 0, 0.32)}],
	],
	"directo": [
		[0.45, {HIP: Vector3(-0.03, -0.09, -0.03), PELVIS: Vector3(0.06, -0.65, 0), HAND_R: Vector3(-0.17, 1.42, 0.14)}],
		[1.0, {HIP: Vector3(0.04, -0.08, 0.12), PELVIS: Vector3(0.1, 0.35, 0), SPINE: Vector3(0.15, 0.4, 0), HAND_L: Vector3(0.1, 1.48, 0.24), HAND_R: Vector3(0, 1.52, 0.76), FOOT_R: Vector3(-0.15, 0.07, -0.16), HEEL: Vector3(0, 0.7, 0)}],
		[1.8, {HIP: Vector3(0.05, -0.08, 0.13), PELVIS: Vector3(0.1, 0.42, 0), SPINE: Vector3(0.15, 0.42, 0), HAND_L: Vector3(0.1, 1.48, 0.24), HAND_R: Vector3(0, 1.52, 0.78), FOOT_R: Vector3(-0.15, 0.08, -0.15), HEEL: Vector3(0, 0.75, 0)}],
	],
	"directo_cuerpo": [
		[0.45, {HIP: Vector3(-0.02, -0.13, 0), PELVIS: Vector3(0.12, -0.6, 0), HAND_R: Vector3(-0.18, 1.26, 0.14)}],
		[1.0, {HIP: Vector3(0.04, -0.18, 0.04), PELVIS: Vector3(0.18, 0.35, 0), SPINE: Vector3(0.18, 0.4, 0), HAND_L: Vector3(0.1, 1.38, 0.32), HAND_R: Vector3(0, 1.12, 0.76), FOOT_R: Vector3(-0.15, 0.08, -0.18), HEEL: Vector3(0, 0.8, 0)}],
		[1.8, {HIP: Vector3(0.04, -0.19, 0.05), PELVIS: Vector3(0.18, 0.4, 0), SPINE: Vector3(0.18, 0.42, 0), HAND_L: Vector3(0.1, 1.38, 0.32), HAND_R: Vector3(0, 1.12, 0.78), FOOT_R: Vector3(-0.15, 0.08, -0.18), HEEL: Vector3(0, 0.8, 0)}],
	],
	"volado": [
		[0.5, {HIP: Vector3(-0.03, -0.08, -0.02), PELVIS: Vector3(0, -0.65, 0), HAND_R: Vector3(-0.36, 1.6, 0.08), ELBOW: Vector3(0, 0.7, 0)}],
		[1.0, {HIP: Vector3(0.08, -0.14, 0.14), PELVIS: Vector3(0.22, 0.4, 0.1), SPINE: Vector3(0.25, 0.4, 0.05), HAND_L: Vector3(0.14, 1.42, 0.2), HAND_R: Vector3(0.02, 1.5, 0.68), FOOT_R: Vector3(-0.14, 0.08, -0.14), ELBOW: Vector3(0, 0.65, 0), HEEL: Vector3(0, 0.8, 0)}],
		[2.0, {HIP: Vector3(0.1, -0.18, 0.15), PELVIS: Vector3(0.28, 0.6, 0.1), SPINE: Vector3(0.28, 0.45, 0.05), HAND_L: Vector3(0.14, 1.4, 0.2), HAND_R: Vector3(0.14, 1.28, 0.6), FOOT_R: Vector3(-0.14, 0.08, -0.12), ELBOW: Vector3(0, 0.8, 0), HEEL: Vector3(0, 0.8, 0)}],
	],
	"gancho": [
		[0.55, {HIP: Vector3(0.06, -0.14, -0.02), PELVIS: Vector3(0.08, 0.1, 0), SPINE: Vector3(0.12, 0.3, 0), HAND_L: Vector3(0.42, 1.38, 0.14), ELBOW: Vector3(0.6, 0, 0)}],
		[1.0, {HIP: Vector3(-0.01, -0.07, 0.08), PELVIS: Vector3(0.08, -0.85, 0), SPINE: Vector3(0.1, -0.5, 0), HAND_L: Vector3(0, 1.52, 0.54), FOOT_L: Vector3(0.13, 0.06, 0.26), ELBOW: Vector3(1, 0, 0), HEEL: Vector3(0.6, 0.1, 0)}],
		[2.0, {HIP: Vector3(-0.04, -0.09, 0.08), PELVIS: Vector3(0.1, -1.1, 0), SPINE: Vector3(0.12, -0.6, 0), HAND_L: Vector3(-0.28, 1.46, 0.34), FOOT_L: Vector3(0.13, 0.07, 0.26), ELBOW: Vector3(0.9, 0, 0), HEEL: Vector3(0.7, 0.1, 0)}],
	],
	"gancho_arriba": [
		[0.55, {HIP: Vector3(-0.05, -0.19, 0), PELVIS: Vector3(0.22, -0.75, 0), HAND_R: Vector3(-0.22, 1.04, 0.18)}],
		[1.0, {HIP: Vector3(0.03, -0.02, 0.1), PELVIS: Vector3(-0.05, 0.4, 0), SPINE: Vector3(-0.08, 0.4, 0), HAND_L: Vector3(0.12, 1.46, 0.24), HAND_R: Vector3(0, 1.52, 0.48), FOOT_R: Vector3(-0.15, 0.09, -0.14), HEEL: Vector3(0, 0.9, 0)}],
		[2.0, {HIP: Vector3(0.03, 0, 0.1), PELVIS: Vector3(-0.1, 0.55, 0), SPINE: Vector3(-0.12, 0.45, 0), HAND_L: Vector3(0.12, 1.44, 0.24), HAND_R: Vector3(0.05, 1.76, 0.36), FOOT_R: Vector3(-0.15, 0.1, -0.14), HEEL: Vector3(0, 0.95, 0)}],
	],
	"patada": [
		[0.6, {HIP: Vector3(0.07, -0.03, 0), PELVIS: Vector3(-0.1, -0.1, 0), FOOT_R: Vector3(-0.09, 0.55, 0.26), HEEL: Vector3(0, 0, 0)}],
		[1.0, {HIP: Vector3(0.07, -0.03, 0.1), PELVIS: Vector3(-0.35, 0.12, 0), SPINE: Vector3(0.25, 0, 0), HAND_L: Vector3(0.2, 1.36, 0.3), HAND_R: Vector3(-0.24, 1.3, 0.16), FOOT_R: Vector3(-0.03, 0.88, 0.88), HEEL: Vector3(0, -0.3, 0)}],
		[1.9, {HIP: Vector3(0.07, -0.03, 0.12), PELVIS: Vector3(-0.38, 0.14, 0), SPINE: Vector3(0.25, 0, 0), HAND_L: Vector3(0.22, 1.34, 0.28), HAND_R: Vector3(-0.28, 1.26, 0.12), FOOT_R: Vector3(-0.03, 0.88, 0.9), HEEL: Vector3(0, -0.3, 0)}],
		[2.4, {HIP: Vector3(0.05, -0.05, 0.04), PELVIS: Vector3(-0.1, -0.15, 0), FOOT_R: Vector3(-0.12, 0.45, 0.2), HEEL: Vector3(0, 0.1, 0)}],
	],
}
## Variantes de cada AttackDef (por nombre). La patada es para cuando el otro está lejos.
const VARIANTS := {"jab": ["jab", "jab_cuerpo", "jab_salida"], "directo": ["directo", "directo_cuerpo", "volado"], "gancho": ["gancho", "gancho_arriba", "patada"]}
const KICK_FROM := 1.25      ## m hasta el blanco

## Reacción del que recibe -> envión de [cabeza, torso (rad/s), cadera (m/s)]. El gancho llega desde su derecha (-X).
const REACT := {
	"jab": [Vector3(-7, 1.5, 0), Vector3(-2, 1, 0), Vector3(0, 0, -0.5)],
	"jab_cuerpo": [Vector3(3, 0, 0), Vector3(6, 1.5, 0), Vector3(0, -0.6, -0.9)],
	"jab_salida": [Vector3(-6, 4, -1), Vector3(-2, 2, 0), Vector3(0.2, 0, -0.5)],
	"directo": [Vector3(-9, -4, 0), Vector3(-4, -4, 0), Vector3(0, 0, -0.9)],
	"directo_cuerpo": [Vector3(5, 0, 0), Vector3(9, -3, 0), Vector3(0, -0.9, -1.3)],
	"volado": [Vector3(4, -8, 4), Vector3(3, -5, 2), Vector3(-0.4, -0.7, -0.6)],
	"gancho": [Vector3(-2, 13, -5), Vector3(-1, 7, -2), Vector3(0.7, 0, -0.4)],
	"gancho_arriba": [Vector3(-14, 0, 0), Vector3(-6, -1, 0), Vector3(0, 0.3, -0.7)],
	"patada": [Vector3(7, 0, 0), Vector3(10, 0, 0), Vector3(0, -0.6, -2)],
}
const STIFF := 140.0
const DAMP := 13.0

var pose: Array = GUARD.duplicate()
var move := ""               ## golpe en curso o el último
var _def: AttackDef
var _t := 0.0
var _keys: Array = []        ## posturas completas del golpe, desde la que tenía al empezar
var _clock := randf() * 10.0
var _at := [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]      ## resortes: cabeza, torso, cadera
var _vel := [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]
var _legs := 1.0


## Elige la variante sin repetir la última. dist = metros al blanco (INF = al aire).
static func pick(kind: String, last: String, dist: float) -> String:
	var pool: Array = (VARIANTS.get(kind, ["jab"]) as Array).duplicate()
	if "patada" in pool and dist < KICK_FROM:
		pool.erase("patada")
	if pool.size() > 1:
		pool.erase(last)
	return pool.pick_random()


func start(def: AttackDef, which: String) -> void:
	_def = def
	_t = 0.0
	move = which
	_keys = [[0.0, pose.duplicate()]]
	for k: Array in MOVES[which]:
		var full := GUARD.duplicate()
		var change: Dictionary = k[1]
		for j: int in change:
			full[j] = change[j]
		_keys.append([k[0], full])
	_keys.append([3.0, GUARD])


func busy() -> bool:
	return _def != null


func cancel() -> void:
	_def = null


func react(kind: String) -> void:
	_def = null
	var r: Array = REACT.get(kind, REACT["jab"])
	for i in 3:
		_vel[i] += (r[i] as Vector3) * randf_range(0.8, 1.2)


## Avanza el golpe, la guardia y los resortes.
func step(delta: float) -> void:
	_clock += delta
	if _def:
		_t += delta
		if _t >= _def.total():
			_def = null
		else:
			_sample(_phase())
	if _def == null:
		var k := 1.0 - exp(-11.0 * delta)
		for j in pose.size():
			pose[j] = (pose[j] as Vector3).lerp(GUARD[j], k)
	for i in 3:
		_vel[i] += (-STIFF * _at[i] - DAMP * _vel[i]) * delta
		_at[i] += _vel[i] * delta


func _phase() -> float:
	if _t < _def.windup:
		return _t / _def.windup
	if _t < _def.windup + _def.active:
		return 1.0 + (_t - _def.windup) / _def.active
	return 2.0 + (_t - _def.windup - _def.active) / _def.recovery


func _sample(phase: float) -> void:
	var n := _keys.size()
	var i := 0
	while i < n - 2 and phase > float(_keys[i + 1][0]):
		i += 1
	var ta: float = _keys[i][0]
	var span: float = float(_keys[i + 1][0]) - ta
	var k := clampf((phase - ta) / span, 0.0, 1.0)
	var before: float = float(_keys[i - 1][0]) - ta if i > 0 else -span
	var after: float = float(_keys[i + 2][0]) - ta if i + 2 < n else span * 2.0
	for j in pose.size():
		var a: Vector3 = _keys[i][1][j]
		var b: Vector3 = _keys[i + 1][1][j]
		var p: Vector3 = _keys[maxi(i - 1, 0)][1][j]
		var q: Vector3 = _keys[mini(i + 2, n - 1)][1][j]
		pose[j] = a.cubic_interpolate_in_time(b, p, q, k, span, before, after)


## Pone la postura sobre el clip. w = peso de la guardia; speed = m/s del cuerpo (caminando mandan las piernas del clip).
func apply(h: Human, w: float, speed: float, delta: float) -> void:
	var sk := h._skel
	var hurt := clampf((_at[2] as Vector3).length() * 12.0 + (_at[1] as Vector3).length() * 3.0, 0.0, 1.0)
	_legs = move_toward(_legs, 1.0 if busy() or hurt > 0.2 or speed < 0.6 else 0.0, delta * 7.0)
	var lw := maxf(w, hurt) * _legs
	if w <= 0.0 and hurt < 0.01:
		return
	var sway := Vector3(sin(_clock * 3.1) * 0.014, sin(_clock * 7.0) * 0.01, sin(_clock * 2.3) * 0.01)
	# pies donde los dejó el clip, por si la guardia no manda del todo
	var hip: Vector3 = ((pose[HIP] as Vector3) + sway) * w * _legs + (_at[2] as Vector3)
	var pel: Vector3 = (pose[PELVIS] as Vector3) * w * lerpf(0.35, 1.0, _legs)
	var feet: Array[Vector3] = []
	for i in 2:
		feet.append(sk.get_bone_global_pose(h._bones[Human.SIDES[i] + " Foot"]).origin)
	sk.set_bone_pose_position(0, sk.get_bone_pose_position(0) + hip)
	sk.set_bone_pose_rotation(0, Quaternion.from_euler(pel) * sk.get_bone_pose_rotation(0))
	var sp: Vector3 = (pose[SPINE] as Vector3) * w + (_at[1] as Vector3)
	h._turn("Spine1", Quaternion.from_euler(sp * 0.5))
	h._turn("Spine2", Quaternion.from_euler(sp * 0.5))
	# la cabeza sigue mirando al frente aunque gire el cuerpo
	var look: Vector3 = (pose[HEAD] as Vector3) * w + (_at[0] as Vector3)
	h._turn("Head", Quaternion.from_euler(Vector3(look.x - (pel.x + sp.x) * 0.6, look.y - (pel.y + sp.y) * 0.9, look.z - (pel.z + sp.z) * 0.6)))
	for i in 2:
		var side: String = Human.SIDES[i]
		var s := 1.0 if i == 0 else -1.0
		if lw > 0.0:
			var ankle := sk.get_bone_global_rest(h._bones[side + " Foot"]).origin.y
			var f: Vector3 = pose[FOOT_L + i]
			var goal := feet[i].lerp(Vector3(f.x, ankle + f.y, f.z), w) + _shuffle(i, speed)
			h._reach([side + " Thigh", side + " Calf", side + " Foot"], sk.global_transform * goal, Vector3(0.22 * s, 0.1, 1), lw)
			var flat := Quaternion.from_euler(Vector3((pose[HEEL] as Vector3)[i], 0.15 if i == 0 else -0.65, 0))
			var want := flat * sk.get_bone_global_rest(h._bones[side + " Foot"]).basis.get_rotation_quaternion()
			var now := sk.get_bone_global_pose(h._bones[side + " Foot"]).basis.get_rotation_quaternion()
			h._turn(side + " Foot", Quaternion.IDENTITY.slerp(want * now.inverse(), w * _legs))
		if w > 0.0:
			var hand: Vector3 = (pose[HAND_L + i] as Vector3) + sway * 0.8 + (_at[2] as Vector3) + Vector3((_at[1] as Vector3).y, 0, (_at[1] as Vector3).x) * 0.25
			var open: float = (pose[ELBOW] as Vector3)[i]
			var pole := Vector3(0.45 * s, -1, -0.1).lerp(Vector3(s, 0.1, -0.2), open)
			h._reach([side + " UpperArm", side + " Forearm", side + " Hand"], sk.global_transform * hand, pole, w)
			var fore := sk.get_bone_global_pose(h._bones[side + " Hand"]).origin - sk.get_bone_global_pose(h._bones[side + " Forearm"]).origin
			h._aim(side + " Hand", fore, w)
			h._fist(i, w)


## Pasitos cortos y alternados cuando el empujón lo corre de lugar.
func _shuffle(i: int, speed: float) -> Vector3:
	if speed < 0.4 or busy():
		return Vector3.ZERO
	var a := _clock * 17.0 + PI * i
	return Vector3(0, maxf(0.0, sin(a)) * 0.07, cos(a) * 0.08) * minf(speed / 2.0, 1.0)
