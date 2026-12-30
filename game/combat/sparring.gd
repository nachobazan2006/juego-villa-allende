class_name Sparring
extends CharacterBody3D
## Muñeco de práctica: recibe piñas, se tambalea, se cae y se vuelve a levantar. No devuelve golpes.
## Es la base del peatón (npc/pedestrian.gd).

const DOWN_S := 2.9      ## contando lo que tarda en pararse; tirado por un golpe fuerte
const KO_S := 5.0        ## tirado por quedarse sin vida
const FRICTION := 14.0
const TOUCH := 0.74      ## m entre dos personas que se tocan

var health: Health
var display_name := "Sparring"
var model := "male_10"
var gravity := 20.0
var fluid := true          ## reacciones nuevas (HumanFight)
var _guard_t := 0.0
var _visual: Human
var _down_t := 0.0
var _through: Player       ## quedó parado encima cuando se levantó: se separan de a poco, sin empujón


func _ready() -> void:
	add_to_group("golpeable")
	_solid(true)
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


## Tirado no choca con nadie: ni frena al que pasa ni lo corren caminándole encima.
func _solid(on: bool) -> void:
	collision_layer = Melee.NPC_LAYER if on else 0
	collision_mask = CellBuilder.WORLD_LAYER | CellBuilder.TRUNK_LAYER | (Player.PLAYER_LAYER if on else 0)


func _get_up() -> void:
	_down_t = 0.0
	_solid(true)
	var p := get_tree().get_first_node_in_group("jugador") as Player
	if p and p.global_position.distance_to(global_position) < TOUCH:
		_through = p
		add_collision_exception_with(p)
		p.add_collision_exception_with(self)


## Mientras esté encimado con el jugador se corre despacio para el otro lado.
func _part() -> void:
	if _through == null:
		return
	var away := global_position - _through.global_position
	away.y = 0.0
	if away.length() > TOUCH or is_down():
		remove_collision_exception_with(_through)
		_through.remove_collision_exception_with(self)
		_through = null
		return
	away = away.normalized() if away.length() > 0.02 else global_basis.z
	velocity.x = away.x * 1.4
	velocity.z = away.z * 1.4


func is_down() -> bool:
	return _down_t > 0.0


func take_hit(hit: Hit) -> void:
	if is_down():
		if hit.ground:
			_low_hit(hit)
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
		_solid(false)
	else:
		_visual.flinch(hit.kind)


## Patada en el piso: saca vida y lo demora en levantarse, sin moverlo de lugar.
func _low_hit(hit: Hit) -> void:
	_visual.jolt()
	if health.apply(hit):
		_down_t = KO_S
	elif not health.is_dead():
		_down_t = maxf(_down_t, HumanFall.RISE_S + 0.9)


func _physics_process(delta: float) -> void:
	if _visual.stopped():               # el empujón arranca cuando termina el freno
		_visual.animate(delta, 0.0, true)
		return
	_guard_t = maxf(0.0, _guard_t - delta)
	_visual.guard = _guard_t > 0.0 and not is_down()
	velocity.y = 0.0 if is_on_floor() else velocity.y - gravity * delta
	velocity.x = move_toward(velocity.x, 0.0, FRICTION * delta)
	velocity.z = move_toward(velocity.z, 0.0, FRICTION * delta)
	_part()
	move_and_slide()
	if is_down():
		_down_t -= delta
		_visual.down = _down_t > HumanFall.RISE_S      # sigue quieto mientras se para
		if _down_t <= 0.0:
			_get_up()
			if health.is_dead():
				health.revive()
	_visual.animate(delta, Vector2(velocity.x, velocity.z).length() if fluid else 0.0, true)
