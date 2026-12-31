class_name Actor
extends Pedestrian
## Personaje de misión: nombre, modelo y lugar fijos. Cuelga de la misión y no de Pedestrians, así que no cuenta
## para el límite de vecinos, no se recicla y alarm() no lo espanta.

signal struck                 ## le pegó el jugador

const LOOK_M := 5.0           ## a esta distancia mira al jugador

var spot: ActorSpot
var fighter := false          ## los demás se quejan, pero no pierden vida ni pelean
var watch: Node3D             ## pelea que está mirando


static func from_spot(s: ActorSpot) -> Actor:
	var a := Actor.new()
	a.spot = s
	a.name = s.id
	a.model = s.model
	a.display_name = s.display_name
	a.position = s.place() + Vector3.UP * 0.02
	a.rotation.y = deg_to_rad(s.yaw_deg)
	a.mode = Mode.IDLE
	return a


func rival() -> Node3D:
	return _threat if is_instance_valid(_threat) else null


func take_hit(hit: Hit) -> void:
	if mode == Mode.YIELD:
		return
	if not fighter:
		_visual.flinch(hit.kind)
		return
	if hit.source is Player:
		struck.emit()
	# entre ellos no se lastiman en serio, y nadie llega a cero: antes se rinde
	var least := health.max_hp * 0.6 if hit.source is Actor else 1.0
	hit.damage = clampf(hit.damage, 0.0, maxf(0.0, health.hp - least))
	super(hit)


func _react(_hit: Hit) -> void:
	pass


func _give_up() -> void:
	surrender()


## No sale corriendo ni se va a pasear: vuelve a su lugar.
func scare(_from: Vector3, _seconds: float) -> void:
	pass


func _calm() -> void:
	mode = Mode.IDLE
	_threat = null
	_visual.guard = false


func _physics_process(delta: float) -> void:
	super(delta)
	if mode == Mode.IDLE and global_position.y < spot.place().y - 0.4:      # el piso todavía no estaba cargado
		global_position.y = spot.place().y
		velocity.y = 0.0


func _decide(delta: float) -> Vector3:
	if mode == Mode.FIGHT:
		_mode_t = 25.0
		return super(delta)
	if mode == Mode.YIELD:
		return Vector3.ZERO
	var face := Vector3(-sin(deg_to_rad(spot.yaw_deg)), 0.0, -cos(deg_to_rad(spot.yaw_deg)))
	var go := Vector3.ZERO
	var home := spot.place() - global_position
	home.y = 0.0
	if is_instance_valid(watch):
		face = watch.global_position - global_position
		if face.length() < 2.0:             # se le vienen encima: un paso atrás
			go = -face.normalized() * 1.6
		elif face.length() > 3.2 and home.length() > 0.5:
			go = home.normalized() * walk_speed
	else:
		var p := get_tree().get_first_node_in_group("jugador") as Player
		if p and p.visible and p.global_position.distance_to(global_position) < LOOK_M:
			face = p.global_position - global_position
		if home.length() > 0.5:
			go = home.normalized() * walk_speed
	if go == Vector3.ZERO or is_instance_valid(watch):
		rotation.y = lerp_angle(rotation.y, atan2(-face.x, -face.z), clampf(delta * 5.0, 0.0, 1.0))
	return go
