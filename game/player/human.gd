class_name Human
extends Node3D
## Persona con esqueleto (avatares Microsoft Rocketbox, MIT; ver tools/characters/build_characters.gd).
## Caminar, correr y respirar son animaciones; la guardia, las piñas, el salto y los sacudones se suman por código
## encima de la animación. Mira hacia -Z. Origen en los pies.

const WALK_CLIP_SPEED := 1.4  ## m/s a los que fue animado cada clip
const RUN_CLIP_SPEED := 3.07
## Modelos cuya suela no queda a la altura del piso (m, medido en la malla parada).
const LIFT := {"gigante_15": 0.11, "marlon_garcia": 0.052, "marlon_negra": 0.052, "marlon_rubio": 0.052, "marlon_rubio_negra": 0.052, "vecino_01": -0.035}
const JOLT_S := 0.4
const DANCES := 5
const SIDES := ["L", "R"]     ## 0 izquierda, 1 derecha (igual que AttackDef.hand)

var model := "male_09"        ## res://characters/<model>.scn; cambiar antes de agregarlo al árbol
var guard := false            ## puños en alto
var fluid := false            ## pelea nueva (HumanFight): golpes de cuerpo entero, variantes y reacciones por lado
var down := false             ## tirado en el piso
var sit := 0.0                ## alto del asiento sobre los pies (0 = de pie)
var grab := Vector3.INF       ## punto del mundo que agarra con las dos manos (INF = nada)
var gaze := Vector3.INF       ## punto del mundo que mira con la cabeza (INF = adelante)
var phone := ""               ## con el celular: "mirar" o "hablar" ("" = guardado)
var dance := -1               ## estilo de baile, 0 a DANCES - 1 (-1 = no baila)
var beat := 0.0               ## tiempos de la música que ya pasaron
var _dance_k := 0.0
var _phone_k := 0.0
var _phone_ear := 0.0         ## 0 frente al pecho, 1 en la oreja
var _phone_mesh: MeshInstance3D
var _gaze_yaw := 0.0
var _gest := ""               ## cómo acompaña lo que dice
var _gest_t := 0.0            ## segundos que le quedan
var _gest_age := 0.0
var _grab_k := 0.0
var _grab_at := Vector3.ZERO
var _set := ""                ## prefijo de los clips: "f_" para mujeres
var _skel: Skeleton3D
var _base := Vector3.ZERO     ## corrimiento propio del modelo
var _size := 1.0             ## escala del modelo (Marlon mide 1,95 m)
var _anim: AnimationPlayer
var _bones: Dictionary = {}
var _upper := [Vector3.DOWN, Vector3.DOWN]  ## dirección actual de brazo y antebrazo
var _fore := [Vector3.DOWN, Vector3.DOWN]
var _guard_k := 0.0
var _air_k := 0.0
var _fall_t := -1.0           ## segundos de caída o de levantada (-1 = de pie)
var _rising := false
var _rolls := 0.0            ## vueltas que da rodando (el signo dice para qué lado)
var _roll_t := 0.0
var _roll_s := 0.0           ## segundos desde el golpe hasta que deja de rodar
var _whirl := 0.0            ## lo que le falta girar al que sale despedido
var _sit_k := 0.0
var _sit_h := 0.45
var _twist := 0.0
var _lean := 0.0
var _atk: AttackDef
var _atk_t := 0.0
var _flinch_t := 0.0
var _jolt_t := 0.0            ## sacudón al recibir una patada en el piso
var _hf := HumanFight.new()
var _stop_t := 0.0            ## segundos que quedan de freno de impacto
var _shake := 0.0             ## temblor durante el freno (m)


func _ready() -> void:
	_skel = (load("res://characters/%s.scn" % model) as PackedScene).instantiate() as Skeleton3D
	_skel.name = "Esqueleto"
	_size = _skel.scale.y
	_skel.position.y -= float(LIFT.get(model, 0.0))
	_base = _skel.position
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


## Empieza la animación de una piña (los tiempos salen del AttackDef). dist = metros al blanco, para elegir la variante.
func punch(def: AttackDef, dist := INF) -> void:
	if fluid:
		_hf.start(def, HumanFight.pick(def.name, _hf.move, dist))
		return
	_atk = def
	_atk_t = 0.0


## Freno de impacto: el cuerpo queda clavado `seconds`; el que recibe, además, tiembla.
func hit_stop(seconds: float, shake := 0.0) -> void:
	_stop_t = seconds
	_shake = shake


func stopped() -> bool:
	return _stop_t > 0.0


## Golpe en curso (o el último), para que el otro reaccione según de dónde viene.
func move() -> String:
	return _hf.move if fluid else ""


## Sacudón al recibir un golpe. kind = golpe de HumanFight.MOVES.
func flinch(kind := "") -> void:
	if fluid:
		_hf.react(kind)
		return
	_flinch_t = 0.3
	_atk = null


## Lo despiden con esa velocidad. Con poca fuerza cae de espaldas; con más, queda atravesado, gira en el aire y rueda
## hasta frenar. Orienta al cuerpo que lo lleva (`was` = hacia dónde miraba) y devuelve cuánto tarda en quedar quieto.
func launch(v: Vector3, was: float) -> float:
	var carrier := get_parent() as Node3D
	var hs := Vector2(v.x, v.z).length()
	_rolls = 0.0
	_roll_t = 0.0
	_roll_s = maxf(v.y, 0.0) * 0.1 + hs / Sparring.SLIDE
	if hs > 1.0:
		carrier.rotation.y = atan2(v.x, v.z)
	if hs > 5.5:
		var side := 1.0 if wrapf(was - carrier.rotation.y, -PI, PI) > 0.0 else -1.0      # por el lado más corto
		carrier.rotation.y += side * PI * 0.5
		_rolls = side * clampf(roundf(hs / 7.0), 1.0, 2.0)
	fling(wrapf(was - carrier.rotation.y, -PI, PI))
	return _roll_s


## Tirado, el cuerpo es mucho más largo que la cápsula que choca: si la cabeza o los pies se meten en algo, corre a `who`.
func keep_out(who: CharacterBody3D) -> void:
	if _skel == null or not down:
		return
	var skip: Array[RID] = [who.get_rid()]
	for b in who.get_collision_exceptions():
		skip.append(b.get_rid())
	for b: String in ["Head", "L Foot", "R Foot"]:
		var tip := _skel.global_transform * _skel.get_bone_global_pose(_bones[b]).origin
		tip.y = maxf(tip.y, who.global_position.y + 0.25)
		var from := Vector3(who.global_position.x, tip.y, who.global_position.z)
		if from.distance_squared_to(tip) < 0.01:
			continue
		tip += from.direction_to(tip) * 0.14
		var q := PhysicsRayQueryParameters3D.create(from, tip, CellBuilder.WORLD_LAYER | CellBuilder.TRUNK_LAYER | Car.CAR_LAYER, skip)
		var r := who.get_world_3d().direct_space_state.intersect_ray(q)
		if r.is_empty() or absf(r.normal.y) > 0.6:
			continue
		var n := Vector3(r.normal.x, 0.0, r.normal.z).normalized()
		who.move_and_collide(n * maxf(0.0, (r.position - tip).dot(n)))
		var into := minf(0.0, who.velocity.dot(n))
		who.velocity -= n * into


## Sale despedido: cae ya desarmado y gira en el aire desde donde miraba.
func fling(from_yaw: float) -> void:
	down = true
	_rising = false
	_fall_t = 0.3
	_whirl = from_yaw
	rotation.y = _whirl


## Se encoge al recibir una patada estando tirado.
func jolt() -> void:
	_jolt_t = JOLT_S


## Ya terminó de caer y sigue tirado.
func lying() -> bool:
	return down and not _rising and _fall_t > 0.5


## Punto del mundo donde pegarle a alguien tirado, visto desde `from`: el tronco antes que las piernas.
func low_spot(from: Vector3) -> Vector3:
	var best := global_position
	var best_d := INF
	for b: String in ["Pelvis", "Spine2", "L Calf", "R Calf"]:
		var p := _skel.global_transform * _skel.get_bone_global_pose(_bones[b]).origin
		var d := Vector2(p.x - from.x, p.z - from.z).length() + (0.35 if b.ends_with("Calf") else 0.0)
		if d < best_d:
			best_d = d
			best = p
	return best


## Llamar cada cuadro: velocidad horizontal (m/s) y si está en el piso.
func animate(delta: float, hspeed: float, grounded: bool) -> void:
	if _skel == null:
		return
	if _stop_t > 0.0:
		_stop_t -= delta
		position.x = randf_range(-_shake, _shake) if _stop_t > 0.0 else 0.0
		return
	if _whirl != 0.0:
		_whirl = move_toward(_whirl, 0.0, delta * 9.0)
		rotation.y = _whirl
	_roll_t += delta
	_step_fall(delta)
	_jolt_t = maxf(0.0, _jolt_t - delta)
	if _fall_t >= 0.0:
		hspeed = 0.0
		grounded = true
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
	if fluid:
		_fluid(delta, hspeed)
	else:
		_fight(delta)
	_dance(delta)
	_grab(delta)
	_look(delta)
	_gesture(delta)
	_hold_phone(delta)

	position.y = seated
	if _fall_t >= 0.0:
		position.y *= 1.0 - _fall_pose()
	position.z = 0.5 * smoothstep(0.0, 1.0, _sit_k)


## Avanza la caída o la levantada según `down`.
func _step_fall(delta: float) -> void:
	if down:
		if _fall_t < 0.0 or _rising:
			_fall_t = HumanFall.FALL[2][0] if _rising and _fall_t < 1.0 else 0.0     # lo voltean a medio levantar
			_rising = false
		_fall_t = minf(_fall_t + delta, HumanFall.FALL_S)
	elif _fall_t >= 0.0:
		if not _rising:
			_rising = true
			_rolls = 0.0
			_fall_t = 0.0
		_fall_t += delta
		if _fall_t >= HumanFall.RISE_S:
			stand()


## De pie ya mismo, sin animación.
func stand() -> void:
	down = false
	_rising = false
	_fall_t = -1.0
	_rolls = 0.0
	if _whirl != 0.0:
		_whirl = 0.0
		rotation.y = 0.0
	_skel.position = _base


## Aplica la postura y apoya el cuerpo en el piso. Devuelve cuánto manda sobre el clip (0 a 1).
func _fall_pose() -> float:
	var p := HumanFall.at(HumanFall.RISE if _rising else HumanFall.FALL, _fall_t)
	var w: float = p[HumanFall.WEIGHT]
	var tilt: Vector3 = p[HumanFall.BODY]
	var ankle := _skel.get_bone_global_rest(_bones["L Foot"]).origin.y + _base.y / _size
	if _jolt_t > 0.0:
		var k := sin(PI * sqrt(1.0 - _jolt_t / JOLT_S))      # se encoge rápido y afloja lento
		p[HumanFall.SPINE] += Vector3(0.45, 0.3, 0) * k
		for leg: int in [HumanFall.THIGH_L, HumanFall.THIGH_R]:
			p[leg] += Vector3(0, 0.45, 0) * k
	var loose := _roll_k()
	if loose > 0.0:
		HumanFall.flop(p, _roll_t, loose)
	var spine: Vector3 = p[HumanFall.SPINE]
	_skel.set_bone_pose_rotation(0, Quaternion.from_euler(Vector3(tilt.x, 0, tilt.z)) * _skel.get_bone_pose_rotation(0))
	_turn("Spine1", Quaternion.from_euler(Vector3(spine.x, spine.z, 0)))
	_turn("Head", Quaternion(Vector3.RIGHT, spine.y))
	var j := HumanFall.THIGH_L
	for s: String in SIDES:
		_aim(s + " Thigh", p[j], w)
		_aim(s + " Calf", p[j + 1], w)
		j += 2
	for s: String in SIDES:
		_aim(s + " UpperArm", p[j], w)
		_aim(s + " Forearm", p[j + 1], w)
		_aim(s + " Hand", p[j + 1], w)
		j += 2
	var trunk := _lowest(HumanFall.TRUNK)
	var low := lerpf(minf(trunk, _lowest(HumanFall.LEGS)), trunk, smoothstep(0.42, 0.62, -tilt.x))
	_skel.position = Vector3(0, lerpf(_base.y / _size, -low, w), -tilt.y) * _size
	if _rising:
		var hold := smoothstep(HumanFall.PLANT.x, HumanFall.PLANT.x + 0.2, _fall_t) * w
		var foot := _skel.global_transform * _skel.get_bone_global_pose(_bones["R Foot"]).origin
		foot.y = global_position.y + ankle * _size
		_reach(["R Thigh", "R Calf", "R Foot"], foot, Vector3(-0.1, 0.2, 1), hold)
	# manos y pies que quedaron por debajo del piso: se apoyan
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		_support([SIDES[i] + " Thigh", SIDES[i] + " Calf", SIDES[i] + " Foot"], ankle, Vector3(0.2 * s, 0.6, 1), w * (1.0 - loose))
		_support([SIDES[i] + " UpperArm", SIDES[i] + " Forearm", SIDES[i] + " Hand"], 0.08, Vector3(s, 0.5, -0.4), w * (1.0 - loose))
	if loose > 0.0:
		_roll_over(loose)
	return w


## Cuánto manda el revolcón sobre la postura (0 = ya quedó quieto).
func _roll_k() -> float:
	return 0.0 if _rolls == 0.0 or _rising else smoothstep(_roll_s, _roll_s * 0.72, _roll_t)


## Da vuelta el cuerpo entero sobre su largo, cada vez más lento, y lo apoya en lo que quede más abajo.
func _roll_over(k: float) -> void:
	var left := pow(1.0 - clampf(_roll_t / _roll_s, 0.0, 1.0), 2.0)
	var hip := _skel.get_bone_global_pose(_bones["Pelvis"]).origin
	_skel.set_bone_pose_rotation(0, Quaternion(Vector3.BACK, _rolls * TAU * left) * _skel.get_bone_pose_rotation(0))
	var moved := _skel.get_bone_global_pose(_bones["Pelvis"]).origin
	var low := INF
	for b: String in HumanFall.ROUND:
		low = minf(low, _skel.get_bone_global_pose(_bones[b]).origin.y - float(HumanFall.ROUND[b]))
	_skel.position += (_skel.basis * Vector3(hip.x - moved.x, 0.0, hip.z - moved.z))
	_skel.position.y = lerpf(_skel.position.y, -low * _size, smoothstep(0.0, 0.5, k))


func _lowest(touch: Dictionary) -> float:
	var low := INF
	for b: String in touch:
		var sole := _skel.get_bone_global_rest(_bones[b]).origin.y + _base.y / _size if b.ends_with("Foot") or b.ends_with("Toe0") else 0.0
		low = minf(low, _skel.get_bone_global_pose(_bones[b]).origin.y - float(touch[b]) - sole)
	return low


func _support(chain: Array[String], h: float, pole: Vector3, w: float) -> void:
	var p := _skel.global_transform * _skel.get_bone_global_pose(_bones[chain[2]]).origin
	var y := global_position.y + h * _size
	if p.y >= y:
		return
	p.y = y
	_reach(chain, p, pole, w)
	if chain[2].ends_with("Hand"):
		_aim(chain[2], Vector3(signf(pole.x) * 0.5, 0.0, -0.6), w)      # palma apoyada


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
	return drop * _size - _base.y * k


## Baila en el lugar: la cadera sube y baja con cada tiempo y los pies quedan apoyados o pisan de a uno.
func _dance(delta: float) -> void:
	var was := _dance_k
	_dance_k = move_toward(_dance_k, 1.0 if dance >= 0 and not down else 0.0, delta * 2.5)
	if _dance_k <= 0.0:
		if was > 0.0:
			_skel.position = _base
		return
	var k := smoothstep(0.0, 1.0, _dance_k)
	var sw := sin(PI * beat)                       # de un lado al otro cada dos tiempos
	var up := 0.5 + 0.5 * cos(TAU * beat)          # rebote en cada tiempo
	var low: float = [0.05, 0.04, 0.10, 0.05, 0.04][dance] if dance >= 0 else 0.04
	var side: float = [0.07, 0.05, 0.09, 0.04, 0.06][dance] if dance >= 0 else 0.0
	var feet: Array[Vector3] = []
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		var lift := maxf(0.0, -sw * s) * (0.09 if dance in [0, 4] else 0.03)
		var f := _skel.global_transform * _skel.get_bone_global_pose(_bones[SIDES[i] + " Foot"]).origin
		feet.append(f + global_basis * Vector3(-0.05 * s, lift, -lift * 0.6) * k)
	_skel.position = _base + Vector3(-side * sw, -low - 0.04 * (1.0 - up), 0.0) * k
	_turn("Pelvis", Quaternion.from_euler(Vector3(0.0, 0.12 * sw, (0.16 if dance == 2 else 0.07) * sw) * k))
	_turn("Spine", Quaternion.from_euler(Vector3(0.10 if dance == 2 else 0.03, -0.2 * sw, -0.12 * sw) * k))
	_turn("Head", Quaternion.from_euler(Vector3(0.10 * (1.0 - up), 0.1 * sw, 0.06 * sw) * k))
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		_reach([SIDES[i] + " Thigh", SIDES[i] + " Calf", SIDES[i] + " Foot"], feet[i], Vector3(0.18 * s, 0.0, 1.0), k)
		var a := Vector3(0.4 * s, -0.9, 0.1 + 0.3 * sw * s)          # codos doblados, uno adelante y otro atrás
		var b := Vector3(-0.1 * s, 0.25 + 0.25 * up, 1.0)
		if dance == 1:                                                # brazos arriba
			a = Vector3(0.55 * s + 0.2 * sw, 0.7, 0.3)
			b = Vector3(-0.15 * s + 0.4 * sw, 1.0, 0.15)
		elif dance == 2:                                              # brazos sueltos, manda la cadera
			a = Vector3(0.6 * s, -0.75, 0.15)
			b = Vector3(-0.2 * s + 0.3 * sw, -0.15 + 0.2 * up, 0.9)
		elif dance == 3 and i == 1:                                   # una mano arriba, marcando
			a = Vector3(-0.35, 0.65 + 0.2 * up, 0.5)
			b = Vector3(0.05, 0.9, 0.7 * (1.0 - up))
		elif dance == 4:                                              # aplaude
			a = Vector3(0.35 * s, -0.55, 0.65)
			b = Vector3((-0.5 + 0.65 * (1.0 - up)) * s, 0.5, 0.8)
		var w := clampf(delta * 9.0, 0.0, 1.0)
		_upper[i] = (_upper[i] as Vector3).lerp(a.normalized(), w)
		_fore[i] = (_fore[i] as Vector3).lerp(b.normalized(), w)
		_arm_to(i, _upper[i], _fore[i], k)


## Aparece ya sentado o ya de pie, sin transición.
func snap_sit(height: float) -> void:
	sit = height
	_sit_k = 1.0 if height > 0.0 else 0.0


## La cabeza hacia `gaze`, hasta donde da el cuello.
func _look(delta: float) -> void:
	var want := 0.0
	if gaze != Vector3.INF and _fall_t < 0.0:
		var d := global_basis.inverse() * (gaze - global_position)
		want = clampf(atan2(-d.x, -d.z), -1.1, 1.1)
	elif _gaze_yaw == 0.0:
		return
	_gaze_yaw = move_toward(_gaze_yaw, want, delta * 3.0)
	_turn("Head", Quaternion(Vector3.UP, _gaze_yaw))


## Habla con el cuerpo: "manos", "manos2", "manos3" (se encoge de hombros), "asentir" o "negar".
func gesture(kind: String, seconds: float) -> void:
	_gest = kind
	_gest_t = seconds
	_gest_age = 0.0


func _gesture(delta: float) -> void:
	if _gest_t <= 0.0:
		return
	_gest_t -= delta
	_gest_age += delta
	var t := _gest_age
	var w := smoothstep(0.0, 0.3, t) * smoothstep(0.0, 0.4, _gest_t) * (1.0 - _guard_k)
	if w <= 0.0 or _fall_t >= 0.0:
		return
	match _gest:
		"asentir":
			_turn("Head", Quaternion(Vector3.RIGHT, (0.1 + 0.16 * sin(t * 8.0)) * w))
		"negar":
			_turn("Head", Quaternion(Vector3.UP, 0.36 * sin(t * 8.0) * w))
		"manos":                 # las dos manos adelante, marcando
			for i in 2:
				var s := 1.0 if i == 0 else -1.0
				_arm_to(i, Vector3(0.22 * s, -0.95, 0.25), Vector3(0.12 * s, 0.1 + 0.28 * sin(t * 6.0 + i * 1.3), 1.0), w)
		"manos2":                # una sola, que sube y baja
			_arm_to(1, Vector3(-0.3, -0.85, 0.4), Vector3(-0.05 + 0.2 * sin(t * 3.0), 0.55 + 0.3 * sin(t * 6.5), 0.8), w)
			_turn("Head", Quaternion(Vector3.RIGHT, 0.06 * sin(t * 6.5) * w))
		"manos3":                # palmas para afuera: qué querés que haga
			for i in 2:
				var s := 1.0 if i == 0 else -1.0
				_arm_to(i, Vector3(0.38 * s, -0.9, 0.1), Vector3(0.75 * s, 0.25 + 0.1 * sin(t * 4.0), 0.65), w)
			_turn("Head", Quaternion(Vector3.BACK, 0.12 * w))


## El celular en la mano derecha: mirando la pantalla o en la oreja.
func _hold_phone(delta: float) -> void:
	var on := phone != "" and not down and _guard_k <= 0.0 and _fall_t < 0.0
	if not on and _phone_k <= 0.0:
		return
	_phone_k = move_toward(_phone_k, 1.0 if on else 0.0, delta * 2.5)
	if on:
		_phone_ear = move_toward(_phone_ear, 1.0 if phone == "hablar" else 0.0, delta * 2.5)
	if _phone_mesh == null:
		_phone_mesh = _make_phone()
	_phone_mesh.visible = _phone_k > 0.35
	_phone_mesh.rotation.x = PI * 0.5 * (1.0 - _phone_ear)      # la pantalla hacia la cara; en la oreja, de costado
	var w := smoothstep(0.0, 1.0, _phone_k)
	_turn("Head", Quaternion(Vector3.RIGHT, 0.42 * w * (1.0 - _phone_ear)))
	var chest := _skel.get_bone_global_pose(_bones["Spine2"]).origin + Vector3(-0.07, 0.03, 0.3)
	var ear := _skel.get_bone_global_pose(_bones["Head"]).origin + Vector3(-0.15, 0.0, 0.05)
	var goal := chest.lerp(ear, smoothstep(0.0, 1.0, _phone_ear))
	_reach(["R UpperArm", "R Forearm", "R Hand"], _skel.global_transform * goal, Vector3(-0.6, -1.0, 0.0), w)
	_aim("R Hand", Vector3(0.25, 0.75, 0.45).lerp(Vector3(0.1, 1.0, -0.15), _phone_ear), w)
	_fist(1, 0.55 * w)


func _make_phone() -> MeshInstance3D:
	var at := BoneAttachment3D.new()
	at.bone_name = "Bip01 R Hand"
	_skel.add_child(at)
	var m := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(0.15, 0.014, 0.075)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.07, 0.07, 0.09)
	mat.emission_enabled = true
	mat.emission = Color(0.10, 0.12, 0.16)      # la pantalla se nota apenas de noche
	b.material = mat
	m.mesh = b
	m.layers = 1 | DayNight.BODY_LAYER
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.visibility_range_end = 40.0
	m.position = Vector3(0.1, 0.035, 0.0)
	at.add_child(m)
	return m


func _arm_to(i: int, upper: Vector3, fore: Vector3, w: float) -> void:
	_aim(SIDES[i] + " UpperArm", upper, w)
	_aim(SIDES[i] + " Forearm", fore, w)
	_aim(SIDES[i] + " Hand", fore, w)


## Manos hacia `grab`, con el cuerpo un poco echado adelante.
func _grab(delta: float) -> void:
	_grab_k = move_toward(_grab_k, 1.0 if grab != Vector3.INF else 0.0, delta * 6.0)
	if _grab_k <= 0.0:
		return
	if grab != Vector3.INF:
		_grab_at = grab
	_turn("Spine1", Quaternion(Vector3.RIGHT, 0.25 * _grab_k))
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		_reach([SIDES[i] + " UpperArm", SIDES[i] + " Forearm", SIDES[i] + " Hand"], _grab_at - global_basis.x.normalized() * 0.13 * s, Vector3(0.5 * s, -1, 0), _grab_k)


## Lleva la punta de una cadena de tres huesos (brazo o pierna) a un punto del mundo; `pole` = hacia dónde dobla (espacio del esqueleto).
func _reach(chain: Array[String], goal: Vector3, pole: Vector3, w: float) -> void:
	var a := _skel.get_bone_global_pose(_bones[chain[0]]).origin
	var b := _skel.get_bone_global_pose(_bones[chain[1]]).origin
	var c := _skel.get_bone_global_pose(_bones[chain[2]]).origin
	var la := a.distance_to(b)
	var lb := b.distance_to(c)
	var to := _skel.global_transform.affine_inverse() * goal - a
	var d := clampf(to.length(), absf(la - lb) + 0.02, la + lb - 0.005)
	var n := to.normalized()
	var side := (pole - n * pole.dot(n)).normalized()
	var x := (la * la - lb * lb + d * d) / (2.0 * d)
	var mid := a + n * x + side * sqrt(maxf(la * la - x * x, 0.0))
	_aim(chain[0], mid - a, w)
	_aim(chain[1], a + n * d - mid, w)


## Pose fija arriba de una moto, con las manos en el manubrio y los pies en los pedalines. Se arma una sola vez.
func ride(d: CarDef) -> void:
	_anim.play(_set + "idle")
	_anim.seek(0.0, true)
	_anim.advance(0.0)
	var hip := _skel.get_bone_global_pose(_bones["Pelvis"]).origin * _size + _base
	position = Vector3(hip.x, d.seat_h + 0.12 - hip.y, d.seat_z + 0.04 + hip.z)
	var lean := 0.12 if d.cub else 0.3
	_turn("Spine", Quaternion(Vector3.RIGHT, lean))
	_turn("Head", Quaternion(Vector3.RIGHT, -lean * 0.8))
	var bike := get_parent() as Node3D
	for i in 2:
		var s := 1.0 if i == 0 else -1.0       # izquierda del cuerpo = -X de la moto
		_reach([SIDES[i] + " Thigh", SIDES[i] + " Calf", SIDES[i] + " Foot"], bike.global_transform * Vector3(-0.19 * s, 0.42, d.seat_z - 0.12), Vector3(0.35 * s, 0.3, 1.0), 1.0)
		_reach([SIDES[i] + " UpperArm", SIDES[i] + " Forearm", SIDES[i] + " Hand"], bike.global_transform * Vector3(-0.3 * s, d.belt_h + 0.06, d.seat_z - 0.47), Vector3(0.7 * s, -0.8, -0.2), 1.0)
		_aim(SIDES[i] + " Hand", Vector3(0.0, -0.35, 1.0), 1.0)
		for f in range(1, 5):
			for j: String in ["", "1", "2"]:
				var b: int = _bones.get("%s Finger%d%s" % [SIDES[i], f, j], -1)
				if b >= 0:
					_skel.set_bone_pose_rotation(b, _skel.get_bone_pose_rotation(b) * Quaternion(Vector3.BACK, 1.1))


func _fluid(delta: float, hspeed: float) -> void:
	if down:
		_hf.cancel()
	_guard_k = move_toward(_guard_k, 1.0 if (guard or _hf.busy()) and not down else 0.0, delta * (16.0 if _hf.busy() else 5.0))
	_hf.step(delta)
	if _fall_t < 0.0:
		_hf.apply(self, smoothstep(0.0, 1.0, _guard_k), hspeed, delta)


## Cierra el puño.
func _fist(i: int, w: float) -> void:
	for f in range(1, 5):
		for j: String in ["", "1", "2"]:
			var b: int = _bones.get("%s Finger%d%s" % [SIDES[i], f, j], -1)
			if b >= 0:
				_skel.set_bone_pose_rotation(b, _skel.get_bone_pose_rotation(b) * Quaternion(Vector3.BACK, 1.25 * w))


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
			_fist(i, _guard_k)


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


func skeleton() -> Skeleton3D:
	return _skel
