class_name Human
extends Node3D
## Persona low-poly de proporciones reales (1,79 m, unas 7,5 cabezas), estilo "retro realista":
## superficies de revolución con sombreado suave, ropa con textura (camisa arremangada, jean, zapatillas)
## y animación procedural (caminar, correr, respirar, saltar) sobre un esqueleto de nodos.
## Mira hacia -Z. Origen en los pies. Usa sólo el material compartido (Meshes.shared_material()).

const SKIN := Color(0.9, 0.82, 0.77)
const SHIRT := Color(0.42, 0.44, 0.5)       # algodón gris carbón
const JEANS := Color(0.95, 0.96, 1.0)
const HAIR := Color(0.62, 0.55, 0.48)       # castaño
const SHOE := Color(1.0, 1.0, 1.0)
const BELT := Color(0.42, 0.32, 0.24)

const HIP_Y := 0.94

var _hips: Node3D
var _spine: Node3D
var _neck: Node3D
var _sh: Array[Node3D] = []      # hombros L, R
var _el: Array[Node3D] = []      # codos
var _leg: Array[Node3D] = []     # caderas
var _knee: Array[Node3D] = []
var _ankle: Array[Node3D] = []
var _phase := 0.0
var _time := 0.0
var _move := 0.0                 # 0 quieto .. 1 caminar .. 2 correr (suavizado)


func _ready() -> void:
	var L := func(n: String) -> int: return Meshes.layer(n)
	_hips = _joint(self, Vector3(0, HIP_Y, 0))
	# pelvis: jean + cinturón
	var b := Meshes.Builder.new()
	b.add_lathe([Vector4(-0.17, 0.05, 0.04, 0.0), Vector4(-0.13, 0.155, 0.105, 0.0), Vector4(-0.06, 0.17, 0.115, 0.01), Vector4(0.03, 0.165, 0.108, 0.0),
		Vector4(0.06, 0.158, 0.104, 0.0)], 10, JEANS, L.call("denim"), 2.0, 0.4)
	b.add_lathe([Vector4(0.055, 0.162, 0.108, 0.0), Vector4(0.095, 0.16, 0.106, 0.0)], 10, BELT, L.call("plain"))
	_mesh(_hips, b)

	_spine = _joint(_hips, Vector3(0, 0.08, 0))
	b = Meshes.Builder.new()
	# torso: cintura, pecho, hombros y base del cuello (camisa)
	b.add_lathe([Vector4(-0.01, 0.152, 0.1, 0.0), Vector4(0.1, 0.152, 0.098, 0.0), Vector4(0.24, 0.17, 0.112, -0.012),
		Vector4(0.34, 0.19, 0.115, -0.008), Vector4(0.41, 0.2, 0.108, 0.0), Vector4(0.455, 0.165, 0.09, 0.005),
		Vector4(0.48, 0.09, 0.07, 0.005), Vector4(0.495, 0.062, 0.058, 0.004)], 12, SHIRT, L.call("shirt"), 2.0, 0.5)
	# cuello de la camisa (abierto adelante)
	b.add_lathe([Vector4(0.47, 0.075, 0.07, 0.004), Vector4(0.52, 0.068, 0.064, 0.006)], 10, SHIRT.lightened(0.05),
		L.call("shirt"), 1.0, 0.1, PI * 0.15, PI * 1.85)
	_mesh(_spine, b)

	_neck = _joint(_spine, Vector3(0, 0.49, 0.004))
	b = Meshes.Builder.new()
	b.add_lathe([Vector4(-0.01, 0.054, 0.056, 0.0), Vector4(0.08, 0.048, 0.052, 0.004)], 8, SKIN, L.call("skin"))
	# cabeza: mandíbula, pómulos, cráneo (cara pintada en la capa "face", frente en u = 0.5)
	var hz := 0.012
	b.add_lathe([Vector4(0.06, 0.03, 0.035, hz), Vector4(0.075, 0.058, 0.07, hz - 0.012), Vector4(0.11, 0.07, 0.088, hz - 0.012),
		Vector4(0.16, 0.08, 0.098, hz), Vector4(0.21, 0.087, 0.104, hz + 0.004), Vector4(0.255, 0.083, 0.1, hz + 0.006),
		Vector4(0.285, 0.06, 0.072, hz + 0.008), Vector4(0.298, 0.002, 0.002, hz + 0.008)], 12, SKIN, L.call("face"), 1.0, 0.238)
	# orejas
	for sx: float in [-1.0, 1.0]:
		b.add_lathe([Vector4(-0.02, 0.002, 0.002, 0.0), Vector4(0.0, 0.018, 0.009, 0.0), Vector4(0.03, 0.016, 0.008, 0.0),
			Vector4(0.045, 0.002, 0.002, 0.0)], 6, SKIN.darkened(0.05), L.call("skin"), 1.0, 1.0, 0.0, TAU,
			Transform3D(Basis(), Vector3(sx * 0.084, 0.165, hz + 0.01)))
	# pelo: casquete ondulado + nuca (arco trasero) + flequillo levantado
	b.add_lathe([Vector4(0.215, 0.094, 0.112, hz + 0.006), Vector4(0.25, 0.094, 0.11, hz + 0.008),
		Vector4(0.285, 0.078, 0.092, hz + 0.01), Vector4(0.31, 0.045, 0.055, hz + 0.012), Vector4(0.318, 0.003, 0.003, hz + 0.012)],
		12, HAIR, L.call("hair"), 2.0, 0.12)
	b.add_lathe([Vector4(0.13, 0.088, 0.1, hz + 0.012), Vector4(0.18, 0.094, 0.108, hz + 0.01), Vector4(0.222, 0.095, 0.112, hz + 0.008)],
		10, HAIR, L.call("hair"), 1.5, 0.12, PI * 0.15, PI * 0.85)
	_mesh(_neck, b)

	for i in 2:
		var sx := -1.0 if i == 0 else 1.0
		var sh := _joint(_spine, Vector3(sx * 0.19, 0.415, 0.0))
		b = Meshes.Builder.new()
		# brazo con manga de camisa; el puño arremangado queda en el codo
		b.add_lathe([Vector4(0.04, 0.03, 0.03, 0.0), Vector4(0.02, 0.06, 0.058, 0.0), Vector4(-0.04, 0.068, 0.064, 0.0), Vector4(-0.16, 0.058, 0.054, 0.0),
			Vector4(-0.27, 0.054, 0.05, 0.0)], 8, SHIRT, L.call("shirt"), 1.0, 0.3)
		b.add_lathe([Vector4(-0.3, 0.056, 0.054, 0.0), Vector4(-0.25, 0.058, 0.056, 0.0)], 8, SHIRT.lightened(0.04), L.call("shirt"))
		_mesh(sh, b)
		var el := _joint(sh, Vector3(0, -0.29, 0))
		b = Meshes.Builder.new()
		b.add_lathe([Vector4(0.0, 0.046, 0.044, 0.0), Vector4(-0.07, 0.05, 0.046, 0.0), Vector4(-0.24, 0.034, 0.029, 0.0)],
			8, SKIN, L.call("skin"), 1.0, 0.3)
		# mano: palma y dedos juntos, un poco hacia adentro
		b.add_lathe([Vector4(-0.235, 0.032, 0.025, 0.0), Vector4(-0.28, 0.048, 0.022, 0.0), Vector4(-0.33, 0.046, 0.019, 0.002),
			Vector4(-0.385, 0.03, 0.014, 0.004), Vector4(-0.4, 0.004, 0.004, 0.004)], 8, SKIN, L.call("skin"), 1.0, 0.2,
			0.0, TAU, Transform3D(Basis(Vector3.UP, sx * 1.35), Vector3.ZERO))
		_mesh(el, b)
		_sh.append(sh)
		_el.append(el)

		var leg := _joint(_hips, Vector3(sx * 0.092, -0.07, 0.0))
		b = Meshes.Builder.new()
		b.add_lathe([Vector4(0.04, 0.08, 0.085, 0.0), Vector4(-0.05, 0.085, 0.09, 0.0), Vector4(-0.22, 0.072, 0.074, 0.0),
			Vector4(-0.43, 0.056, 0.058, 0.0)], 9, JEANS, L.call("denim"), 2.0, 0.45)
		_mesh(leg, b)
		var knee := _joint(leg, Vector3(0, -0.43, 0))
		b = Meshes.Builder.new()
		b.add_lathe([Vector4(0.02, 0.058, 0.06, 0.0), Vector4(-0.12, 0.054, 0.056, 0.005), Vector4(-0.34, 0.052, 0.052, 0.0),
			Vector4(-0.36, 0.055, 0.055, 0.0)], 9, JEANS, L.call("denim"), 2.0, 0.45)
		_mesh(knee, b)
		var ankle := _joint(knee, Vector3(0, -0.36, 0))
		b = Meshes.Builder.new()
		# zapatilla: acostada hacia -Z (eje y local de la revolución -> -Z), suela en el piso
		var foot := Transform3D(Basis(Vector3.RIGHT, -PI * 0.5), Vector3(0, -0.035, 0.0))
		b.add_lathe([Vector4(-0.07, 0.004, 0.004, 0.0), Vector4(-0.06, 0.045, 0.05, 0.0), Vector4(0.0, 0.05, 0.055, 0.0),
			Vector4(0.12, 0.05, 0.04, -0.012), Vector4(0.19, 0.04, 0.03, -0.02), Vector4(0.215, 0.004, 0.004, -0.024)],
			9, SHOE, L.call("sneaker"), 1.0, 0.3, 0.0, TAU, foot)
		_mesh(ankle, b)
		_leg.append(leg)
		_knee.append(knee)
		_ankle.append(ankle)


func _joint(parent: Node3D, pos: Vector3) -> Node3D:
	var j := Node3D.new()
	j.position = pos
	parent.add_child(j)
	return j


func _mesh(parent: Node3D, b: Meshes.Builder) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = b.to_mesh()
	parent.add_child(mi)


## Llamar cada cuadro: velocidad horizontal (m/s) y si está en el piso.
func animate(delta: float, hspeed: float, grounded: bool) -> void:
	if _hips == null:
		return
	_time += delta
	var target := 0.0 if hspeed < 0.25 else clampf(hspeed / 4.5, 0.0, 1.0) + clampf((hspeed - 4.5) / 4.0, 0.0, 1.0)
	_move = lerpf(_move, target, clampf(delta * 8.0, 0.0, 1.0))
	var walk := clampf(_move, 0.0, 1.0)
	var run := clampf(_move - 1.0, 0.0, 1.0)
	# cadencia: un ciclo (dos pasos) cada ~1,6 m caminando y ~2,6 m corriendo
	var cycle := lerpf(1.6, 2.6, run)
	_phase = fmod(_phase + delta * maxf(hspeed, 0.0) / cycle * TAU, TAU)
	var s := sin(_phase)
	var amp := 0.42 * walk + 0.28 * run
	var breathe := sin(_time * 1.7)
	var k := clampf(delta * 14.0, 0.0, 1.0)

	var hip_tgt := [0.0, 0.0]
	var knee_tgt := [0.0, 0.0]
	var sh_tgt := [0.0, 0.0]
	var el_tgt := [0.0, 0.0]
	var lift := 0.0
	if grounded:
		for i in 2:
			var ph := _phase + (0.0 if i == 0 else PI)
			hip_tgt[i] = sin(ph) * amp
			# la rodilla se dobla en la fase de vuelo (pierna yendo hacia adelante)
			knee_tgt[i] = -(0.05 + maxf(0.0, sin(ph + 1.25)) * (0.75 * walk + 0.65 * run))
			sh_tgt[i] = -sin(ph) * amp * (0.75 + 0.3 * run)
			el_tgt[i] = 0.12 + 0.12 * walk + 0.9 * run + breathe * 0.015 * (1.0 - walk)
		lift = absf(cos(_phase)) * (0.025 * walk + 0.05 * run)
	else:
		hip_tgt = [0.55, -0.15]
		knee_tgt = [-0.85, -0.35]
		sh_tgt = [-0.4, 0.3]
		el_tgt = [0.7, 0.5]
	for i in 2:
		_leg[i].rotation.x = lerp_angle(_leg[i].rotation.x, hip_tgt[i], k)
		_knee[i].rotation.x = lerp_angle(_knee[i].rotation.x, knee_tgt[i], k)
		_ankle[i].rotation.x = lerp_angle(_ankle[i].rotation.x, -(hip_tgt[i] + knee_tgt[i]) * 0.6, k)
		_sh[i].rotation.x = lerp_angle(_sh[i].rotation.x, sh_tgt[i], k)
		_sh[i].rotation.z = lerp_angle(_sh[i].rotation.z, (0.07 + 0.08 * run) * (-1.0 if i == 0 else 1.0), k)
		_el[i].rotation.x = lerp_angle(_el[i].rotation.x, el_tgt[i], k)
	_hips.position.y = lerpf(_hips.position.y, HIP_Y - 0.025 * run + lift - (0.04 if not grounded else 0.0), k)
	_hips.rotation.y = -s * 0.1 * amp
	_spine.rotation.y = s * 0.22 * amp
	_spine.rotation.x = lerp_angle(_spine.rotation.x, -0.14 * run - 0.03 * walk + breathe * 0.012 * (1.0 - walk), k)
	_neck.rotation.x = lerp_angle(_neck.rotation.x, 0.1 * run + 0.02 * walk, k)
	_neck.rotation.y = -_spine.rotation.y * 0.7
