extends Node3D
## Prueba de pelea: un personaje y un muñeco en una escena vacía. Tab cambia entre la pelea de siempre y la nueva.
## Abrir: godot --path game res://bench/pelea.tscn. Con -- --demo pelea solo (--antes = la vieja); con -- --chequeo sólo controla.

const KEYS := {"move_forward": KEY_W, "move_back": KEY_S, "move_left": KEY_A, "move_right": KEY_D, "run": KEY_SHIFT, "jump": KEY_SPACE}
const DEMO_S := 14.0

var player: Player
var dummy: Sparring
var rig: CameraRig
var label: Label
var sound: AudioStreamPlayer
var demo := false
var check := false
var hits := 0
var moves: Array[String] = []
var fails := 0
var _t := 0.0
var _next := 0.6
var _count := 0


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	check = "--chequeo" in args
	demo = "--demo" in args or check
	seed(7)
	_inputs()
	_room()
	rig = CameraRig.new()
	add_child(rig)
	player = Player.new()
	player.rig = rig
	add_child(player)
	rig.set_target(player, 3.4, 1.35)
	dummy = Sparring.new()
	dummy.position = Vector3(0, 0, -1.35)
	dummy.rotation.y = PI
	add_child(dummy)
	dummy.health.max_hp = 1000.0        # se cae por golpe fuerte, no por quedarse sin vida
	dummy.health.revive()
	sound = AudioStreamPlayer.new()
	sound.stream = load("res://audio/golpe.wav")
	add_child(sound)
	player.hit_landed.connect(_on_hit)
	label = Label.new()
	label.position = Vector2(24, 18)
	label.add_theme_font_size_override("font_size", 22)
	label.add_theme_color_override("font_outline_color", Color.BLACK)
	label.add_theme_constant_override("outline_size", 6)
	var layer := CanvasLayer.new()
	add_child(layer)
	layer.add_child(label)
	set_fluid(not "--antes" in args)
	if demo:
		rig.set_physics_process(false)
		rig.position = Vector3(2.75, 1.25, -0.75)
		rig.rotation = Vector3(-0.06, PI * 0.5, 0)
		rig._arm.spring_length = 0.0
	else:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func set_fluid(on: bool) -> void:
	player.fluid = on
	dummy.fluid = on
	dummy.body().fluid = on
	label.text = "PELEA NUEVA" if on else "PELEA DE ANTES"
	if not demo:
		label.text += "\nClic o F: pegar   WASD: moverse   Shift: correr   Tab: cambiar antes / nueva   Esc: salir"


func _on_hit(_n: Node3D) -> void:
	hits += 1
	sound.pitch_scale = randf_range(0.9, 1.12)
	sound.play()


func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("ui_cancel"):
		get_tree().quit()
	elif e is InputEventKey and (e as InputEventKey).pressed and not e.is_echo() and (e as InputEventKey).keycode == KEY_TAB:
		set_fluid(not player.fluid)


func _physics_process(delta: float) -> void:
	if not demo:
		return
	_t += delta
	if _t >= _next and not dummy.is_down():
		# siempre a distancia de piña; una de cada tres series arranca desde más lejos
		if _count % 3 == 0:
			player.position = dummy.position + Vector3(0, 0, 1.55 if _count % 9 == 6 else 1.2)
		var e := InputEventAction.new()
		e.action = "attack"
		e.pressed = true
		player._unhandled_input(e)
		_count += 1
		_next = _t + (0.3 if _count % 3 else 1.1)
	rig.position = rig.position.lerp((player.position + dummy.position) * 0.5 + Vector3(2.9, 1.15, 0), clampf(delta * 6.0, 0.0, 1.0))
	if check:
		_watch()
	if _t > (40.0 if check else DEMO_S):
		demo = false
		if check:
			await _floor_check()
			_report()
		get_tree().quit(1 if fails else 0)


## Cada cuadro: el golpe nuevo no repite el anterior y los pies no se hunden ni se dispara ningún hueso.
func _watch() -> void:
	var h := player.body()
	if h._hf.busy() and h._hf._t <= 0.02 and not h.stopped():
		if moves and moves[-1] == h.move():
			_fail("repitió " + h.move())
		moves.append(h.move())
	for who: Human in [h, dummy.body()]:
		if who.down or who._fall_t >= 0.0:
			continue
		for b: String in ["L Foot", "R Foot", "L Hand", "R Hand", "Head"]:
			var p := who._skel.global_transform * who._skel.get_bone_global_pose(who._bones[b]).origin
			var far := Vector2(p.x - who.global_position.x, p.z - who.global_position.z).length()
			if not p.is_finite() or p.y < 0.04 or p.y > 2.1 or far > 1.15:
				_fail("%s fuera de lugar en %s: %s" % [b, who.move(), p])


func _click() -> void:
	var e := InputEventAction.new()
	e.action = "attack"
	e.pressed = true
	player._unhandled_input(e)


func _ticks(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


## Con el otro tirado: caminarle encima no lo mueve, las patadas entran y al levantarse no salta de lugar.
func _floor_check() -> void:
	while dummy.is_down():
		await get_tree().physics_frame
	var down := Hit.make(1.0, Vector3.FORWARD, 6.0, player, true)
	dummy.take_hit(down)
	await _ticks(55)
	dummy._down_t = 30.0
	var at := dummy.global_position
	for pass_i in 4:
		player.global_position = at + Vector3(0.1, 0, 1.6 if pass_i % 2 == 0 else -2.0)
		rig.yaw = 0.0
		Input.action_press("move_forward" if pass_i % 2 == 0 else "move_back")
		await _ticks(55)
		Input.action_release("move_forward")
		Input.action_release("move_back")
	var moved := dummy.global_position.distance_to(at)
	print("Caminándole encima se corrió %.3f m" % moved)
	if moved > 0.01:
		_fail("caminando lo desplaza")
	player.global_position = at + Vector3(0, 0, 1.0)
	await _ticks(20)
	var hp := dummy.health.hp
	var landed := hits
	for i in 6:
		_click()
		await _ticks(50)
		moves.append(player.body().move())
	print("Patadas en el piso: %d de 6, vida %.0f -> %.0f, se corrió %.3f m" % [hits - landed, hp, dummy.health.hp, dummy.global_position.distance_to(at)])
	if hits - landed != 6 or dummy.health.hp >= hp or dummy.global_position.distance_to(at) > 0.01:
		_fail("patadas en el piso")
	dummy._down_t = 1.7
	player.global_position = at
	var last := at
	var jump := 0.0
	for i in 240:
		await get_tree().physics_frame
		jump = maxf(jump, dummy.global_position.distance_to(last))
		last = dummy.global_position
	var apart := dummy.global_position.distance_to(player.global_position)
	print("Al levantarse encimados: salto máximo %.3f m por cuadro, quedan a %.2f m" % [jump, apart])
	if jump > 0.05 or apart < 0.7 or dummy.collision_layer != Melee.NPC_LAYER:
		_fail("al levantarse encimado")


func _fail(text: String) -> void:
	fails += 1
	if fails < 9:
		print("FALLA ", text)


func _report() -> void:
	var seen := {}
	for m in moves:
		seen[m] = int(seen.get(m, 0)) + 1
	print("Golpes: ", moves.size(), "  acertados: ", hits, "  ", seen)
	if seen.size() < HumanFight.MOVES.size():
		_fail("faltó ver algún golpe")
	if hits < moves.size() * 0.9:
		_fail("erró demasiado")
	print("Fallas: ", fails)


func _inputs() -> void:
	for a: String in KEYS:
		if not InputMap.has_action(a):
			InputMap.add_action(a)
			var k := InputEventKey.new()
			k.physical_keycode = KEYS[a]
			InputMap.action_add_event(a, k)
	if not InputMap.has_action("attack"):
		InputMap.add_action("attack")
		var c := InputEventMouseButton.new()
		c.button_index = MOUSE_BUTTON_LEFT
		InputMap.action_add_event("attack", c)
		var f := InputEventKey.new()
		f.physical_keycode = KEY_F
		InputMap.action_add_event("attack", f)


func _room() -> void:
	var floor_body := StaticBody3D.new()
	floor_body.collision_layer = CellBuilder.WORLD_LAYER
	var shape := CollisionShape3D.new()
	shape.shape = WorldBoundaryShape3D.new()
	floor_body.add_child(shape)
	add_child(floor_body)
	for x in range(-6, 6):
		for z in range(-6, 6):
			var m := MeshInstance3D.new()
			var q := PlaneMesh.new()
			q.size = Vector2.ONE
			var mat := StandardMaterial3D.new()
			mat.albedo_color = Color(0.46, 0.47, 0.5) if (x + z) % 2 == 0 else Color(0.38, 0.39, 0.42)
			q.material = mat
			m.mesh = q
			m.position = Vector3(x + 0.5, 0, z + 0.5)
			add_child(m)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.62, 0.68, 0.75)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.75, 0.78, 0.85)
	env.environment.ambient_light_energy = 0.7
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.9, 0.7, 0)
	sun.light_energy = 1.1
	sun.shadow_enabled = true
	add_child(sun)
