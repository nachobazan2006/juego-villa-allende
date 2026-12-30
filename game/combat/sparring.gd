class_name Sparring
extends CharacterBody3D
## Muñeco de práctica: recibe piñas, se tambalea, se cae y se vuelve a levantar. No devuelve golpes.
## Es la base del peatón (npc/pedestrian.gd).

const DOWN_S := 2.9      ## contando lo que tarda en pararse; tirado por un golpe fuerte
const KO_S := 5.0        ## tirado por quedarse sin vida
const FRICTION := 14.0

var health: Health
var display_name := "Sparring"
var model := "male_10"
var gravity := 20.0
var fluid := false         ## reacciones nuevas (HumanFight)
var _guard_t := 0.0
var _visual: Human
var _down_t := 0.0


func _ready() -> void:
	add_to_group("golpeable")
	collision_layer = Melee.NPC_LAYER
	collision_mask = CellBuilder.WORLD_LAYER | CellBuilder.TRUNK_LAYER | Player.PLAYER_LAYER
	var col := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.35
	cap.height = 1.75
	col.shape = cap
	col.position.y = 0.875
	add_child(col)
	_visual = Human.new()
	_visual.model = model
	_visual.fluid = fluid
	add_child(_visual)
	health = Health.new()
	health.max_hp = 80.0
	health.regen_delay = 8.0
	add_child(health)


func body() -> Human:
	return _visual


func is_down() -> bool:
	return _down_t > 0.0


func take_hit(hit: Hit) -> void:
	if is_down():
		return
	_guard_t = 2.5 if fluid else 0.0
	var ko := health.apply(hit)
	velocity.x = hit.dir.x * hit.knockback
	velocity.z = hit.dir.z * hit.knockback
	if hit.dir.length_squared() > 0.5:
		rotation.y = atan2(hit.dir.x, hit.dir.z)  # queda mirando a quien le pegó
	if ko or hit.heavy:
		_down_t = KO_S if ko else DOWN_S
		_visual.down = true
		collision_layer = 0
	else:
		_visual.flinch(hit.kind)


func _physics_process(delta: float) -> void:
	if _visual.stopped():               # el empujón arranca cuando termina el freno
		_visual.animate(delta, 0.0, true)
		return
	_guard_t = maxf(0.0, _guard_t - delta)
	_visual.guard = _guard_t > 0.0 and not is_down()
	velocity.y = 0.0 if is_on_floor() else velocity.y - gravity * delta
	velocity.x = move_toward(velocity.x, 0.0, FRICTION * delta)
	velocity.z = move_toward(velocity.z, 0.0, FRICTION * delta)
	move_and_slide()
	if is_down():
		_down_t -= delta
		_visual.down = _down_t > HumanFall.RISE_S      # sigue quieto mientras se para
		if _down_t <= 0.0:
			_down_t = 0.0
			collision_layer = Melee.NPC_LAYER
			if health.is_dead():
				health.revive()
	_visual.animate(delta, Vector2(velocity.x, velocity.z).length() if fluid else 0.0, true)
