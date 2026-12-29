extends Node3D
## Escena principal: arma el mundo según config/game.json y la línea de comando.
## Controles: WASD mover/manejar, Shift correr, Espacio saltar/freno de mano, E subir/bajar del auto,
## Esc liberar/capturar mouse, F3 métricas.

var cfg: GameConfig
var zone: ZoneData
var streamer: CellStreamer
var player: Player
var car: Car
var rig: CameraRig
var missions: MissionRunner
var hud: Hud
var recorder: BenchRecorder
var autopilot: Autopilot
var driving := false
var _far_ground: MeshInstance3D
var _backdrop: Backdrop
var _bench_mode_timer := 0.0
var _initial_load_ms := 0.0
var _overview := false
var vis: VisualConfig
var _distance_m := 0.0
var _last_pos := Vector3.INF
## Vista fija para capturas de control: --cam=x,y,z,tx,ty,tz (posición y punto mirado).
var _cam_view: PackedFloat32Array


func _ready() -> void:
	cfg = GameConfig.load_from("res://config/game.json")
	vis = VisualConfig.load_from("res://config/visual.json")
	_overview = "--overview" in OS.get_cmdline_user_args()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--cam="):
			_cam_view = PackedFloat32Array(Array(a.get_slice("=", 1).split(",")).map(func(v: String) -> float: return v.to_float()))
			_overview = true
	_setup_input()
	if cfg.bench or _overview:
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		DisplayServer.window_set_size(Vector2i(1280, 720))
	else:
		# La ventana de 1280x720 no entra en pantallas de 768 px de alto: maximizada se ve todo el HUD.
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MAXIMIZED)
	_setup_environment()
	_setup_floor()

	var t0 := Time.get_ticks_usec()
	var spawn := Vector2.ZERO
	if cfg.world_mode != "empty":
		zone = ZoneData.load_zone(cfg.zone)
		spawn = zone.spawn
		var styles: Array[BuildingStyle] = []
		for f in DirAccess.get_files_at("res://buildings/styles"):
			var st := load("res://buildings/styles/" + f.trim_suffix(".remap")) as BuildingStyle
			if st:
				styles.append(st)
		Meshes.init_textures()
		var pal := load("res://world/ground_palette.tres") as GroundPalette
		var s := CellBuilder.Styles.from_resources(pal, styles)
		streamer = CellStreamer.new()
		streamer.name = "Cells"
		streamer.load_radius = cfg.load_radius_m
		streamer.unload_radius = cfg.unload_radius_m
		add_child(streamer)
		streamer.setup(zone, cfg.world_mode == "simulated", cfg.sim_cells, s, Meshes.tree_meshes(vis.on("faroles")))
		_initial_load_ms = streamer.load_sync(Vector3(spawn.x, 0, spawn.y))
	var startup_ms := (Time.get_ticks_usec() - t0) / 1000.0

	player = Player.new()
	player.name = "Player"
	add_child(player)
	player.position = Vector3(spawn.x, Terrain.height_at(spawn.x, spawn.y) + 0.1, spawn.y)

	car = Car.new()
	car.spin_wheels = vis.on("ruedas")
	car.name = "Car"
	car.def = load("res://vehicles/defs/hatch.tres") as CarDef
	add_child(car)
	var cp := spawn + Vector2(6, 4)
	car.position = Vector3(cp.x, Terrain.height_at(cp.x, cp.y) + 0.05, cp.y)

	rig = CameraRig.new()
	add_child(rig)
	rig.set_target(player, 4.5, 1.6)
	rig.global_position = player.global_position
	player.rig = rig

	missions = MissionRunner.new()
	add_child(missions)
	if zone:
		missions.setup(zone.id)

	hud = Hud.new()
	add_child(hud)

	if cfg.bench or _overview:
		recorder = BenchRecorder.new()
		recorder.label = cfg.bench_label
		recorder.out_dir = cfg.bench_out
		recorder.duration_s = cfg.bench_minutes * 60.0
		recorder.streamer = streamer
		recorder.info = {"world_mode": cfg.world_mode, "zone": cfg.zone,
			"grid_cells": str(streamer.grid) if streamer else "0",
			"world_km2": snappedf((streamer.grid.x * streamer.grid.y * zone.cell_m * zone.cell_m) / 1e6, 0.01) if streamer else 0.0,
			"initial_load_ms": snappedf(_initial_load_ms, 0.1), "startup_ms": snappedf(startup_ms, 0.1),
			"load_radius_m": cfg.load_radius_m}
		if _overview:
			recorder.shot_times = [3.0]
			recorder.duration_s = 1.0
		add_child(recorder)
		if streamer and not _overview:
			autopilot = Autopilot.new()
			autopilot.setup(zone, streamer, cfg.bench_seed)
			autopilot.start_near(spawn)
			rig.auto_follow = true
	else:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	print("Inicio: zona=%s modo=%s carga inicial=%.0f ms" % [cfg.zone, cfg.world_mode, _initial_load_ms])


func _setup_input() -> void:
	var keys := {
		"move_forward": [KEY_W, KEY_UP], "move_back": [KEY_S, KEY_DOWN],
		"move_left": [KEY_A, KEY_LEFT], "move_right": [KEY_D, KEY_RIGHT],
		"run": [KEY_SHIFT], "jump": [KEY_SPACE], "interact": [KEY_E],
		"toggle_mouse": [KEY_ESCAPE], "toggle_stats": [KEY_F3],
	}
	for action: String in keys:
		if not InputMap.has_action(action):
			InputMap.add_action(action)
		for k: Key in keys[action]:
			var ev := InputEventKey.new()
			ev.physical_keycode = k
			InputMap.action_add_event(action, ev)


func _setup_environment() -> void:
	var tarde := vis.on("luz_tarde")
	# Atardecer cálido (estilo retro realista): horizonte durazno, cielo lavanda, sol bajo y dorado.
	var horizon := Color(0.97, 0.8, 0.66) if tarde else Color(0.72, 0.8, 0.88)
	var env := Environment.new()
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.44, 0.5, 0.74) if tarde else Color(0.32, 0.52, 0.82)
	sky_mat.sky_curve = 0.12
	sky_mat.sun_angle_max = 18.0
	sky_mat.sky_horizon_color = horizon
	sky_mat.ground_horizon_color = horizon
	sky_mat.ground_bottom_color = Color(0.45, 0.42, 0.35)
	var sky := Sky.new()
	sky.sky_material = sky_mat
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.74, 0.64, 0.62) if tarde else Color(0.62, 0.68, 0.78)
	env.ambient_light_energy = 0.66
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 0.8
	env.tonemap_white = 1.6
	# Niebla por distancia (tapa la carga de celdas) + algo de altura, del color del horizonte.
	env.fog_enabled = not _overview or _cam_view.size() == 6
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = horizon
	env.fog_depth_begin = cfg.load_radius_m * 0.5
	env.fog_depth_end = cfg.load_radius_m * 0.95
	env.fog_sky_affect = 0.0
	if vis.on("niebla_altura"):
		env.fog_height = 1.0
		env.fog_height_density = 0.004
	if vis.on("color"):
		env.adjustment_enabled = true
		env.adjustment_brightness = 1.02
		env.adjustment_contrast = 1.04
		env.adjustment_saturation = 1.04
	if vis.on("glow"):
		# Sólo brilla lo emisivo fuerte (faroles y luces del auto): umbral alto.
		env.glow_enabled = true
		# Brillo suave tipo "dreamy" de los juegos de los 2000: un poco de bloom en zonas claras.
		env.glow_intensity = 0.55
		env.glow_bloom = 0.06
		env.glow_strength = 1.1
		env.glow_hdr_threshold = 1.0
		env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	# Sol de tardecita desde el oeste (detrás de las sierras), algo del norte.
	sun.rotation_degrees = Vector3(-21, -110, 0) if tarde else Vector3(-50, 35, 0)
	sun.light_color = Color(1.0, 0.8, 0.6) if tarde else Color.WHITE
	sun.light_energy = 1.3 if tarde else 1.0
	sun.shadow_enabled = vis.on("sombras")
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 55.0
	sun.shadow_bias = 0.08
	sun.shadow_normal_bias = 1.5
	add_child(sun)


func _setup_floor() -> void:
	# Piso físico global en la altura del terreno (plano). Con relieve: HeightMapShape3D por celda.
	var body := StaticBody3D.new()
	body.collision_layer = CellBuilder.WORLD_LAYER
	var col := CollisionShape3D.new()
	col.shape = WorldBoundaryShape3D.new()
	body.add_child(col)
	add_child(body)
	# Suelo lejano barato para que no haya vacío más allá de las celdas cargadas (queda en la niebla).
	_far_ground = MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(3000, 3000)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.5, 0.48, 0.36)
	mat.roughness = 1.0
	pm.material = mat
	_far_ground.mesh = pm
	_far_ground.position.y = -0.4
	_far_ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_far_ground)
	_backdrop = Backdrop.new()
	_backdrop.name = "Sierras"
	add_child(_backdrop)


func _active_body() -> Node3D:
	return car if driving else player


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_mouse"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED else Input.MOUSE_MODE_CAPTURED
	elif event.is_action_pressed("interact") and autopilot == null:
		_toggle_car()
	elif event is InputEventMouseButton and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED and not cfg.bench:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _toggle_car() -> void:
	if not driving:
		if player.global_position.distance_to(car.global_position) < 4.0:
			_set_driving(true)
	elif absf(car.speed) < 4.0:
		_set_driving(false)


func _set_driving(on: bool) -> void:
	driving = on
	car.driven = on
	if on:
		player.set_active(false)
		rig.set_target(car, 7.5, 1.8)
		rig.auto_follow = true
	else:
		var side := car.global_basis.x * -1.6
		player.global_position = car.global_position + side + Vector3.UP * 0.2
		player.velocity = Vector3.ZERO
		player.set_active(true)
		rig.set_target(player, 4.5, 1.6)
		rig.auto_follow = autopilot != null


func _physics_process(delta: float) -> void:
	if autopilot:
		_drive_autopilot(delta)


func _drive_autopilot(delta: float) -> void:
	# Alterna 150 s a pie y 150 s en auto, para medir los dos modos.
	_bench_mode_timer += delta
	var want_car := int(_bench_mode_timer / 150.0) % 2 == 1
	if want_car != driving:
		_set_driving(want_car)
		car.autopilot = want_car
		player.set_physics_process(false)
	var speed := 15.0 if driving else 6.0
	var p := autopilot.advance(speed * delta)
	var body := _active_body()
	body.global_position = Vector3(p.x, Terrain.height_at(p.x, p.y) + (0.02 if driving else 0.0), p.y)
	body.rotation.y = atan2(-autopilot.heading.x, -autopilot.heading.y)
	if driving:
		car.speed = speed
		player.global_position = car.global_position


func _process(delta: float) -> void:
	var body := _active_body()
	var pos := body.global_position
	if _overview:
		rig.set_physics_process(false)
		rig.global_position = Vector3(0, 0, 0)
		if _cam_view.size() == 6:
			var cp := Vector3(_cam_view[0], _cam_view[1], _cam_view[2])
			rig.camera.global_position = cp
			rig.camera.look_at(Vector3(_cam_view[3], _cam_view[4], _cam_view[5]), Vector3.UP)
			pos = Vector3(cp.x, 0, cp.z)
		else:
			rig.camera.global_position = Vector3(0, 520, 0.1)
			rig.camera.look_at(Vector3.ZERO, Vector3.FORWARD)
			rig.camera.far = 2000.0
			pos = Vector3.ZERO
	if streamer:
		streamer.update_focus(pos)
	_far_ground.global_position = Vector3(snappedf(pos.x, 50.0), -0.4, snappedf(pos.z, 50.0))
	_backdrop.follow(rig.camera.global_position)
	missions.tick(delta, pos, driving)
	hud.mission_label.text = missions.hud_text(pos, rig.yaw)
	if _last_pos != Vector3.INF:
		var step := Vector2(pos.x - _last_pos.x, pos.z - _last_pos.z).length()
		if step < 20.0:
			_distance_m += step
	_last_pos = pos
	if vis.on("hud_extra"):
		hud.speed_label.visible = driving
		hud.speed_label.text = "%d km/h" % roundi(car.kmh())
		hud.distance_label.text = "Recorrido: %s" % (("%.0f m" % _distance_m) if _distance_m < 1000.0 else ("%.2f km" % (_distance_m / 1000.0)))
	if driving:
		hud.status_label.text = "En auto · %.0f km/h\nE: bajar · WASD: manejar · Espacio: freno de mano · Esc: mouse · F3: métricas" % car.kmh()
	else:
		var near := " · E: subir al auto" if player.global_position.distance_to(car.global_position) < 4.0 else ""
		hud.status_label.text = "A pie%s\nWASD: mover · Shift: correr · Espacio: saltar · Esc: mouse · F3: métricas" % near
	if hud.stats_label.visible:
		hud.stats_label.text = "FPS %d · %.1f ms\nDraw calls %d · Prim %d\nCeldas %d (+%d) · Mem %.0f MB · Video %.0f MB\nPos %.0f, %.0f" % [
			Engine.get_frames_per_second(), delta * 1000.0,
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
			streamer.loaded_count() if streamer else 0, streamer.pending_count() if streamer else 0,
			OS.get_static_memory_usage() / 1048576.0,
			Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, pos.x, pos.z]
