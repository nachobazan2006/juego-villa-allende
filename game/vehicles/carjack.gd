class_name Carjack
extends Node
## Robo con animación: el jugador va hasta la puerta del conductor, la abre, lo saca de un tirón, lo deja en el piso y se sube.
## En una moto es igual pero sin puerta. Mientras dura, mueve a los dos por código; al final emite `done`.

signal done
signal opened                      ## abrió la puerta (sonido)
signal thrown(who: Node3D)         ## lo tiró al piso

const RUN := 6.0
const OPEN_S := 0.32
const GRAB_S := 0.3
const PULL_S := 0.55
const ENTER_S := 0.6
const FLOOR_S := 2.8               ## lo que tarda en levantarse el conductor

enum Step { WALK, OPEN, GRAB, PULL, ENTER }

var car: Car
var player: Player
var victim: Pedestrian
var step := Step.WALK
var _t := 0.0
var _path: Array[Vector3] = []      ## recorrido en coordenadas del auto
var _side := 0.0                   ## medio ancho
var _seat := Vector3.ZERO          ## asiento, en coordenadas del auto
var _stand := Vector3.ZERO         ## dónde se para el jugador
var _door: MeshInstance3D
var _hole: MeshInstance3D
var _door_a := 0.0


func start(c: Car, p: Player, v: Pedestrian) -> void:
	car = c
	player = p
	victim = v
	c.wake()
	c.speed = 0.0
	c.velocity = Vector3.ZERO
	p.set_held(true)
	_side = c.def.size.x * 0.5
	if c.def.bike:
		_seat = Vector3(0, 0, c.def.seat_z)
		_stand = Vector3(-_side - 0.3, 0, c.def.seat_z - 0.15)
	else:
		var span := CarBody.door_span(c.def)
		_seat = Vector3(-_side * 0.45, 0, lerpf(span.x, span.y, 0.55))
		_stand = Vector3(-_side - 0.55, 0, span.y - 0.1)
		_make_door(span)
	var at := c.to_local(p.global_position)
	at.y = 0.0
	_path = [at]
	if at.x > -_side:                       # viene del otro lado: da la vuelta por la punta más cercana
		var z := (c.def.size.z * 0.5 + 0.5) * (1.0 if at.z > 0.0 else -1.0)
		if at.x > 0.0:
			_path.append(Vector3(maxf(at.x, _side + 0.4), 0, z))
		_path.append(Vector3(-_side - 0.5, 0, z))
	_path.append(_stand)
	if v:
		v.hold()
		if c.def.bike:
			v.body().snap_sit(c.def.seat_h)
		else:
			v.visible = false                # adentro, detrás de los vidrios


func _make_door(span: Vector2) -> void:
	var m := CarBody.door_meshes(car.def)
	_hole = MeshInstance3D.new()
	_hole.mesh = m["hole"]
	_hole.visible = false
	car.add_child(_hole)
	_door = MeshInstance3D.new()
	_door.mesh = m["door"]
	_door.layers = 1 | DayNight.BODY_LAYER
	_door.set_surface_override_material(0, CarBody.paint_material(car.paint if car.paint.a > 0.0 else car.def.body_color))
	_door.position = m["hinge"]
	_door.visible = false
	car.add_child(_door)


func _physics_process(delta: float) -> void:
	if not is_instance_valid(car):
		_finish()
		return
	_t += delta
	var speed := 0.0
	match step:
		Step.WALK:
			var left := RUN * delta
			while left > 0.0 and _path.size() > 1:
				var seg := _path[1] - _path[0]
				var l := seg.length()
				if l > 0.05:
					_face(seg)
				if l <= left:
					_path.pop_front()
				else:
					_path[0] += seg / l * left
				left -= l
			speed = RUN
			if _path.size() == 1:
				_next(Step.OPEN if _door else Step.GRAB)
		Step.OPEN:
			_face(Vector3(1, 0, -0.35))
			var k := clampf(_t / OPEN_S, 0.0, 1.0)
			_door.visible = true
			_hole.visible = true
			_swing(smoothstep(0.0, 1.0, k))
			player.body().grab = _door.global_transform * Vector3(-0.05, car.def.belt_h - 0.1, CarBody.door_span(car.def).y - CarBody.door_span(car.def).x)
			if k >= 1.0:
				_next(Step.GRAB)
		Step.GRAB:
			_face(_seat - _stand)
			if victim:
				victim.visible = true
				if not car.def.bike:
					victim.body().snap_sit(0.45)
			player.body().grab = car.global_transform * (_seat + Vector3(-0.1, car.def.seat_h + 0.45 if car.def.bike else 1.05, 0))
			if _t >= GRAB_S:
				if victim:
					victim.body().sit = 0.0
				_next(Step.PULL)
		Step.PULL:
			var k := clampf(_t / PULL_S, 0.0, 1.0)
			# gira el torso y lo tira hacia atrás, a su derecha
			_face((_seat - _stand).rotated(Vector3.UP, 1.9 * smoothstep(0.15, 0.9, k)))
			if victim:
				if k > 0.35 and not victim.body().down:
					victim.body().down = true
				player.body().grab = victim.global_position + Vector3.UP * 1.1 if k < 0.6 else Vector3.INF
			else:
				player.body().grab = Vector3.INF
			if k >= 1.0:
				if victim:
					victim.fall(-car.global_basis.x * 1.2, FLOOR_S)
					thrown.emit(victim)
				_next(Step.ENTER)
		Step.ENTER:
			var k := clampf(_t / ENTER_S, 0.0, 1.0)
			_path[0] = _stand.lerp(_seat, smoothstep(0.0, 0.85, k))
			_face(Vector3(1, 0, -0.2).lerp(Vector3.FORWARD, smoothstep(0.2, 0.8, k)))
			player.body().sit = (car.def.seat_h if car.def.bike else 0.45) if k > 0.35 else 0.0
			speed = 1.6 if k < 0.35 else 0.0
			if _door:
				_swing(1.0 - smoothstep(0.6, 1.0, k))
			if k >= 1.0:
				_finish()
				return
	player.global_position = car.global_transform * _path[0]
	player.body().animate(delta, speed, true)
	if victim and victim.held:
		_move_victim(delta)


func _move_victim(delta: float) -> void:
	var k := smoothstep(0.0, 1.0, clampf(_t / PULL_S, 0.0, 1.0)) if step == Step.PULL else 0.0
	var out := Vector3(-_side - 0.75, 0, _stand.z + 0.75)
	var p := _seat.lerp(out, k)
	p.y = sin(k * PI) * 0.12
	if car.def.bike:
		p.z -= 0.5 * (1.0 - k)              # al sentarse, el cuerpo queda medio metro detrás de los pies
	else:
		p.z -= 0.3 * (1.0 - k)
	victim.global_position = car.global_transform * p
	victim.rotation.y = car.rotation.y - PI * 0.5 * k      # termina de cara al auto y cae de espaldas
	victim.body().animate(delta, 0.0, true)


func _swing(k: float) -> void:
	_door_a = k
	_door.rotation.y = -1.15 * k


## Mira hacia una dirección dada en coordenadas del auto.
func _face(dir: Vector3) -> void:
	var d := car.global_basis * dir
	player.rotation.y = lerp_angle(player.rotation.y, atan2(-d.x, -d.z), 0.35)


func _next(s: Step) -> void:
	step = s
	_t = 0.0
	if s == Step.OPEN:
		opened.emit()


func _finish() -> void:
	set_physics_process(false)
	if victim and is_instance_valid(victim) and victim.held:
		victim.visible = true
		victim.fall(Vector3.ZERO, FLOOR_S)
	for m: MeshInstance3D in [_door, _hole]:
		if m and is_instance_valid(m):
			m.queue_free()
	player.body().grab = Vector3.INF
	player.body().snap_sit(0.0)
	player.set_held(false)
	done.emit()
	queue_free()
