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
	_build_body(b, s)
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


## Carrocería de hatchback por perfil lateral extruido: capot, parabrisas inclinado, techo, portón;
## la parte alta se angosta (caída de los vidrios) y las aristas tienen normales suaves (sin cajas).
func _build_body(b: Meshes.Builder, s: Vector3) -> void:
	var kz := s.z / 4.0
	var ky := s.y / 1.45
	# (z, y) de adelante (-Z) hacia atrás, recorriendo el contorno por arriba
	var prof: Array[Vector2] = [Vector2(-2.0, 0.28), Vector2(-2.03, 0.56), Vector2(-1.92, 0.74), Vector2(-0.9, 0.88),
		Vector2(-0.22, 1.36), Vector2(0.95, 1.4), Vector2(1.78, 1.02), Vector2(2.0, 0.6), Vector2(1.98, 0.28)]
	var belt := 0.9 * ky
	var pts: Array[Vector3] = []
	for p in prof:
		var y := p.y * ky
		var hw := s.x * 0.5 * (1.0 - 0.17 * clampf((y - belt) / (0.45 * ky), 0.0, 1.0))
		pts.append(Vector3(hw, y, p.x * kz))
	var n := pts.size()
	var glass := def.cabin_color
	var paint := def.body_color
	# franja alrededor (de un costado al otro), con normal por vértice promediada entre tramos vecinos
	var nrm: Array[Vector3] = []
	for i in n:
		var a := pts[maxi(i - 1, 0)]
		var c := pts[mini(i + 1, n - 1)]
		var t := Vector2(c.z - a.z, c.y - a.y).normalized()
		nrm.append(Vector3(0, t.x, -t.y).normalized() if i > 0 and i < n - 1 else Vector3(0, 0, -1 if i == 0 else 1))
	for i in n - 1:
		var p0 := pts[i]
		var p1 := pts[i + 1]
		var col := glass if (i == 3 or i == 5) else paint     # parabrisas y luneta
		var l0 := Vector3(-p0.x, p0.y, p0.z)
		var l1 := Vector3(-p1.x, p1.y, p1.z)
		var n0 := nrm[i]
		var n1 := nrm[i + 1]
		var u := Vector2(0, 0)
		b.add_tri_smooth(l0, p0, p1, n0, n0, n1, col, 0, u, u, u)
		b.add_tri_smooth(l0, p1, l1, n0, n1, n1, col, 0, u, u, u)
	# costados: chapa hasta la línea de cintura y vidrios arriba, con parante central de chapa
	for sx: float in [-1.0, 1.0]:
		var side := Vector3(sx, 0, 0)
		# chapa: contorno inferior (en orden) cerrado por la línea de cintura
		var lower: Array[Vector3] = [pts[0], pts[1], pts[2], Vector3(pts[3].x, belt, pts[3].z), Vector3(pts[6].x, belt, pts[6].z), pts[7], pts[8]]
		var cen := Vector3.ZERO
		for q in lower:
			cen += q
		cen /= lower.size()
		for i in lower.size():
			var a := lower[i]
			var c := lower[(i + 1) % lower.size()]
			b.add_tri(Vector3(cen.x * sx, cen.y, cen.z), Vector3(a.x * sx, a.y, a.z), Vector3(c.x * sx, c.y, c.z), side, paint, 0)
		# vidrios laterales (trapecio) y parante B
		var g: Array[Vector3] = [Vector3(pts[3].x, belt, pts[3].z), pts[4], pts[5], Vector3(pts[6].x, belt, pts[6].z)]
		var inset := 0.04
		for i in 4:
			g[i] = Vector3((g[i].x - inset * 0.3) * sx, g[i].y, g[i].z)
		b.add_quad(g[0], g[3], g[2], g[1], side, glass, 0)
		var bz := lerpf(pts[4].z, pts[5].z, 0.45)
		var bw := 0.09
		var bt := lerpf(pts[4].x, pts[5].x, 0.45) * sx + side.x * 0.005
		b.add_quad(Vector3(bt, belt, bz - bw), Vector3(bt, belt, bz + bw), Vector3(bt, pts[5].y - 0.03, bz + bw),
			Vector3(bt, pts[4].y - 0.03, bz - bw), side, paint, 0)
	# paragolpes y molduras oscuras, arcos de rueda
	var trim := Color(0.13, 0.13, 0.14)
	b.add_box(Vector3(0, 0.34 * ky, -s.z * 0.5 - 0.03), Vector3(s.x * 0.98, 0.16 * ky, 0.1), trim)
	b.add_box(Vector3(0, 0.34 * ky, s.z * 0.5 + 0.02), Vector3(s.x * 0.98, 0.16 * ky, 0.1), trim)
	for sx: float in [-1.0, 1.0]:
		b.add_box(Vector3(sx * s.x * 0.501, 0.34 * ky, 0), Vector3(0.02, 0.07, s.z * 0.5), trim)
		b.add_box(Vector3(sx * (s.x * 0.5 + 0.02), 0.98 * ky, -0.55 * kz), Vector3(0.1, 0.07, 0.16), paint)  # espejo

