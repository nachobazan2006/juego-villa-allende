extends Node3D
## Escena principal: arma el mundo según config/game.json y la línea de comando.
## Controles: WASD mover/manejar, Shift correr, Espacio saltar/freno de mano, clic izquierdo o F pegar, E subir/bajar del auto, R otra canción, Q radio,
## H bocina, M mapa, W/S elegir una respuesta, X abandonar la misión, T adelantar una hora, J trabajar, G taller, Esc menú de pausa, F3 métricas.

const KO_WAIT_S := 4.0
const ENTER_M := 1.8   ## distancia a la carrocería para poder subirse

var cfg: GameConfig
var zone: ZoneData
var streamer: CellStreamer
var player: Player
var car: Car
var rig: CameraRig
var missions: MissionRunner
var hud: Hud
var menu: StreetMenu
var recorder: BenchRecorder
var autopilot: Autopilot
var driving := false
var jack: Carjack             ## robo en curso
var sparring: Sparring
var people: Pedestrians
var traffic: Traffic
var police: Police
var jobs: Jobs
var stars: Stars
var radio: CarRadio
var party: Party
var sounds: Sounds
var day: DayNight
var wallet: Wallet
var barks: Barks
var places: Places
var workshop: Workshop
var weather: Weather
var saves := false            ## guarda la partida (apagado en pruebas y mediciones)
var _playing := false         ## ya se eligió seguir o empezar de nuevo
var _save_due := false        ## hay que guardar apenas se pueda
var _sleeping := false
var _spawn_pos := Vector3.ZERO
var _first_car: Car          ## el del principio: siempre existe
var _ko_t := 0.0
var _target: Node3D  ## último golpeado (su vida se ve arriba)
var _target_t := 0.0
var _far_ground: MeshInstance3D
var _far_y := -0.4      ## altura del suelo lejano (más abajo si hay cauces hundidos)
var _backdrop: Backdrop
var _env: Environment
var _sun: DirectionalLight3D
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
	Meshes.fine = vis.on("fino")     # calidad experimental: antes de armar cualquier malla
	_setup_input()
	if cfg.bench or _overview:
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		DisplayServer.window_set_size(Vector2i(1280, 720))
	else:
		# La ventana de 1280x720 no entra en pantallas de 768 px de alto: maximizada se ve todo el HUD.
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MAXIMIZED)
	_setup_environment()
	_setup_floor()
	Meshes.init_textures()
	add_child(day)
	day.setup(_env, _sun, _backdrop.material)

	var t0 := Time.get_ticks_usec()
	var spawn := Vector2.ZERO
	if cfg.world_mode != "empty":
		zone = ZoneData.load_zone(cfg.zone)
		spawn = zone.spawn
		for h: Array in zone.landmarks:
			add_child(Landmark.create(h))
		var styles: Array[BuildingStyle] = []
		for f in DirAccess.get_files_at("res://buildings/styles"):
			var st := load("res://buildings/styles/" + f.trim_suffix(".remap")) as BuildingStyle
			if st:
				styles.append(st)
		Meshes.set_light_map(zone.dir + "/luz.dat", zone.light_box)
		day.set_lights(zone.lights)
		var pal := load("res://world/ground_palette.tres") as GroundPalette
		var s := CellBuilder.Styles.from_resources(pal, styles)
		streamer = CellStreamer.new()
		streamer.name = "Cells"
		streamer.load_radius = cfg.load_radius_m
		streamer.unload_radius = cfg.unload_radius_m
		add_child(streamer)
		var parked := ParkedCars.new()
		parked.name = "Estacionados"
		add_child(parked)
		parked.setup(streamer)
		streamer.setup(zone, cfg.world_mode == "simulated", cfg.sim_cells, s, Meshes.tree_meshes(vis.on("faroles")))
		if cfg.world_mode == "real":
			_setup_edges()
		_initial_load_ms = streamer.load_sync(Vector3(spawn.x, 0, spawn.y))
	var startup_ms := (Time.get_ticks_usec() - t0) / 1000.0

	player = Player.new()
	player.name = "Player"
	add_child(player)
	player.position = Vector3(spawn.x, Terrain.height_at(spawn.x, spawn.y) + 0.1, spawn.y)
	_spawn_pos = player.position
	player.invulnerable = cfg.bench

	car = Car.new()
	car.spin_wheels = vis.on("ruedas")
	car.name = "Car"
	car.def = load("res://vehicles/defs/hatch.tres") as CarDef
	add_child(car)
	var cp := spawn + Vector2(6, 4)
	if zone and cfg.world_mode == "real":
		var curb := zone.traffic.curb(spawn)     # contra el cordón: no tapa el tránsito
		if curb.size() == 2:
			cp = curb[0]
			car.rotation.y = atan2(-curb[1].x, -curb[1].y)
	car.position = Vector3(cp.x, Terrain.height_at(cp.x, cp.y) + 0.05, cp.y)

	_first_car = car

	rig = CameraRig.new()
	add_child(rig)
	rig.set_target(player, 4.5, 1.6)
	rig.global_position = player.global_position
	player.rig = rig

	missions = MissionRunner.new()
	add_child(missions)
	if zone:
		missions.setup(zone.id)
		missions.settle(player.position)

	hud = Hud.new()
	add_child(hud)
	if zone:
		hud.add_map(zone, missions)
	hud.panel.clock = day.clock()
	day.minute_changed.connect(func(t: String) -> void: hud.panel.clock = t)
	if not cfg.bench and not _overview:
		radio = CarRadio.new()
		radio.name = "Radio"
		add_child(radio)
		radio.song_changed.connect(hud.show_song)

	if zone and not cfg.bench and cfg.sparring_pos != Vector2.INF:
		sparring = Sparring.new()
		sparring.name = "Sparring"
		var sp := cfg.sparring_pos
		sparring.position = Vector3(sp.x, Terrain.height_at(sp.x, sp.y) + 0.1, sp.y)
		add_child(sparring)
		sparring.look_at(Vector3(player.position.x, sparring.position.y, player.position.z), Vector3.UP)
	if zone and not zone.walk.points.is_empty() and not _overview:
		people = Pedestrians.new()
		people.name = "Vecinos"
		add_child(people)
		people.day = day
		people.setup(zone.walk, player.position)
		if cfg.world_mode == "real" and not cfg.bench:
			party = Party.new()
			party.name = "Fiestas"
			party.day = day
			party.radio = radio
			party.seats = zone.walk.seats
			add_child(party)
	if zone and not zone.traffic.points.is_empty() and not _overview and cfg.traffic_cars > 0 and cfg.world_mode == "real":
		traffic = Traffic.new()
		traffic.name = "Trafico"
		traffic.count = cfg.traffic_cars if vis.quality != "baja" else ceili(cfg.traffic_cars * 0.6)
		if sparring:
			traffic.others.append(sparring)
		add_child(traffic)
		if not zone.signals.is_empty():
			traffic.lights = TrafficLights.new()
			traffic.lights.name = "Semaforos"
			add_child(traffic.lights)
			traffic.lights.setup(zone.signals, zone.traffic)
		traffic.setup(zone.traffic, player.position, people, player)
	missions.connect_world(player, people, traffic, day, hud.dialog, rig)
	wallet = missions.wallet
	wallet.add(Wallet.price("inicial"))
	hud.show_money(wallet.balance)
	wallet.changed.connect(hud.show_money)
	missions.finished.connect(func(_ok: bool) -> void: _save_due = true)
	if traffic and not cfg.bench:
		_setup_law()
	barks = Barks.new()
	add_child(barks)
	barks.setup(people, rig.camera)
	if zone and cfg.world_mode == "real" and not cfg.bench:
		_setup_places()
	missions.status_changed.connect(hud.show_notice)
	missions.car_leaving.connect(_on_car_leaving)
	if not cfg.bench and not _overview:
		sounds = Sounds.new()
		sounds.name = "Sonidos"
		add_child(sounds)
		sounds.setup(player, day, traffic, missions)
	if not cfg.bench and not _overview:
		weather = Weather.new()
		weather.name = "Clima"
		add_child(weather)
		weather.setup(day, rig.camera)
		weather.auto = DisplayServer.get_name() != "headless"      # las pruebas corren siempre en seco
		if sounds:
			sounds.weather = weather
			weather.thunder.connect(sounds.rumble)
	if jobs and sounds:
		jobs.sound.connect(func(n: String, at: Vector3) -> void: sounds.play(n, at + Vector3.UP, -3.0))
	player.hit_landed.connect(func(t: Node3D) -> void:
		_on_hit(t)
		if police and t is Pedestrian and not t is Actor:
			police.crime(1)
		barks.near("pelea", t.global_position, 16.0, t)
		if people and t is Actor:
			people.gawk(t.global_position)
		elif people:
			people.alarm(t.global_position)
		_target = t
		_target_t = 4.0)
	player.health.damaged.connect(func(_h: Hit) -> void:
		hud.flash()
		rig.shake(0.9 if _h.heavy else 0.6, 0.12))
	player.health.died.connect(func(_h: Hit) -> void:
		_ko_t = KO_WAIT_S
		if police:
			police.clear()
			jobs.stop()
		if driving:
			_set_driving(false)
		missions.knocked_out()
		wallet.spend(wallet.ko_loss()))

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
	saves = not cfg.bench and not _overview and get_tree().get_script() == null
	if zone and not cfg.bench and not _overview:
		menu = StreetMenu.new()
		menu.name = "Menu"
		add_child(menu)
		menu.setup(self)
		menu.started.connect(_on_menu_start)
	if saves and menu:
		_show_menu()
	else:
		_playing = true
	print("Inicio: zona=%s modo=%s carga inicial=%.0f ms" % [cfg.zone, cfg.world_mode, _initial_load_ms])


const COUNTER := Vector3(44.66, 0.14, -71.87)      ## delante de la barra de Hoppiness
const HOME := Vector2(-323.2, 389.0)             ## vereda de Rivadavia 254


func _setup_places() -> void:
	places = Places.new()
	places.name = "Lugares"
	add_child(places)
	var col := Color(0.35, 0.75, 1.0)
	places.add(COUNTER, Mark.make(col), func() -> String:
		return "E: comprar una hamburguesa (%s)" % Wallet.text(Wallet.price("comida")), _eat)
	places.add(Vector3(HOME.x, Terrain.height_at(HOME.x, HOME.y), HOME.y), Mark.make(col), func() -> String:
		return "E: dormir y guardar", _sleep)
	workshop = Workshop.new()
	workshop.name = "Talleres"
	add_child(workshop)
	workshop.worked.connect(func(c: Car) -> void:
		_save_due = true
		if sounds:
			sounds.play("puerta", c.global_position + Vector3.UP, -2.0, 0.7))


func _eat() -> void:
	if player.health.ratio() >= 1.0:
		missions.last_result = "Estás entero: guardá la plata."
	elif wallet.spend(Wallet.price("comida")):
		player.health.revive()
		missions.last_result = "¡Qué hamburguesa! Quedaste como nuevo."
	else:
		missions.last_result = "No te alcanza: sale %s." % Wallet.text(Wallet.price("comida"))


func _sleep() -> void:
	if _sleeping:
		return
	if missions.active:
		hud.show_song("Primero terminá la misión (X: abandonar)")
		return
	_sleeping = true
	player.controls_enabled = false
	hud.fade(func() -> void:
		day.skip(fposmod(8.0 - day.hour, 24.0))
		player.health.revive()
		player.controls_enabled = true
		_sleeping = false
		_save()
		missions.last_result = "Dormiste como un tronco. Partida guardada.")


## Menú del principio, según haya o no partida guardada.
func _show_menu() -> void:
	_playing = false
	player.controls_enabled = false
	menu.open_start(SaveGame.read())


func _on_menu_start(fresh: bool) -> void:
	if not fresh:
		_restore(menu.save["data"])
	elif int(menu.save["state"]) == SaveGame.BROKEN and SaveGame.set_aside() == "":
		saves = false          # no se pudo apartar: mejor no guardar que pisarlo
		hud.show_song("No se pudo apartar la partida dañada: esta vez no se guarda")
	_playing = true
	hud.show_credit()
	player.controls_enabled = true
	if fresh:
		_save()


## Guarda, salvo en medio de una misión o de un K.O. (queda pendiente).
func _save() -> void:
	_save_due = false
	if not saves or not _playing or missions.active:
		return
	if player.health.is_dead():
		_save_due = true
		return
	var p := _exit_spot() if driving else player.global_position
	if not SaveGame.write({"plata": wallet.balance, "hechas": missions.won.keys(), "mejores": missions.best, "hora": day.hour,
			"vida": player.health.ratio(), "pos": [p.x, p.y, p.z]}):
		hud.show_song("No se pudo guardar la partida")


func _restore(d: Dictionary) -> void:
	var diff := int(d["plata"]) - wallet.balance
	if diff >= 0:
		wallet.add(diff)
	else:
		wallet.spend(-diff)
	missions.won.clear()
	for id: Variant in d["hechas"]:
		missions.won[str(id)] = true
	missions.best = (d["mejores"] as Dictionary).duplicate()
	day.skip(fposmod(float(d["hora"]) - day.hour, 24.0))
	player.health.hp = player.health.max_hp * clampf(float(d["vida"]), 0.05, 1.0)
	var p := Vector3(float(d["pos"][0]), float(d["pos"][1]) + 0.1, float(d["pos"][2]))
	if streamer:
		streamer.load_sync(p)
	player.global_position = p
	missions.settle(p)
	player.velocity = Vector3.ZERO
	rig.global_position = p + Vector3.UP * 1.6
	_last_pos = Vector3.INF


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST and _playing:
		_save()


func _setup_input() -> void:
	var keys := {
		"move_forward": [KEY_W, KEY_UP], "move_back": [KEY_S, KEY_DOWN],
		"move_left": [KEY_A, KEY_LEFT], "move_right": [KEY_D, KEY_RIGHT],
		"run": [KEY_SHIFT], "jump": [KEY_SPACE], "interact": [KEY_E], "attack": [KEY_F], "radio_next": [KEY_R], "radio_toggle": [KEY_Q],
		"toggle_mouse": [KEY_ESCAPE], "toggle_stats": [KEY_F3], "skip_hour": [KEY_T], "horn": [KEY_H], "look_back": [KEY_C], "drive_mode": [KEY_F4], "map": [KEY_M], "cancel_mission": [KEY_X], "job": [KEY_J], "garage": [KEY_G],
	}
	if not InputMap.has_action("attack"):
		InputMap.add_action("attack")
		var click := InputEventMouseButton.new()
		click.button_index = MOUSE_BUTTON_LEFT
		InputMap.action_add_event("attack", click)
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
	var horizon := Color(0.86, 0.76, 0.66) if tarde else Color(0.72, 0.8, 0.88)
	var env := Environment.new()
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.45, 0.52, 0.66) if tarde else Color(0.32, 0.52, 0.82)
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
	env.ambient_light_color = Color(0.72, 0.7, 0.72) if tarde else Color(0.62, 0.68, 0.78)
	env.ambient_light_energy = 0.82
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 0.75
	env.tonemap_white = 1.6
	# Niebla por distancia (tapa la carga de celdas) + algo de altura, del color del horizonte.
	env.fog_enabled = not _overview or _cam_view.size() == 6
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = horizon
	env.fog_depth_begin = cfg.load_radius_m * 0.06
	env.fog_depth_curve = 1.4
	env.fog_depth_end = cfg.load_radius_m * 0.95
	env.fog_sky_affect = 0.0
	if vis.on("niebla_altura"):
		env.fog_height = 1.0
		env.fog_height_density = 0.004
	if vis.on("color"):
		env.adjustment_enabled = true
		env.adjustment_brightness = 1.02
		env.adjustment_contrast = 1.02
		env.adjustment_saturation = 0.84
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
	sun.light_color = Color(1.0, 0.86, 0.7) if tarde else Color.WHITE
	sun.light_energy = 1.15 if tarde else 1.0
	sun.shadow_enabled = vis.on("sombras")
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 55.0
	sun.shadow_opacity = 0.8
	sun.shadow_blur = 1.6
	sun.shadow_bias = 0.08
	sun.shadow_normal_bias = 1.5
	add_child(sun)
	if Meshes.fine:
		FineLook.light(env, sun, cfg.load_radius_m)
	day = DayNight.new()
	day.name = "Reloj"
	day.hour = cfg.start_hour
	day.minute_s = 0.0 if cfg.bench or _overview else cfg.minute_s
	_env = env
	_sun = sun


## Límite del mapa: paredes invisibles alrededor de la zona (en las calles se ven las vallas).
func _setup_edges() -> void:
	var body := StaticBody3D.new()
	body.name = "Bordes"
	body.collision_layer = CellBuilder.WORLD_LAYER
	const THICK := 6.0
	for c: Vector2i in zone.cells:
		var o := streamer.cell_center(c)
		for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			if zone.cells.has(c + d):
				continue
			var col := CollisionShape3D.new()
			var wall := BoxShape3D.new()
			wall.size = Vector3(THICK if d.x != 0 else zone.cell_m, 60.0, THICK if d.y != 0 else zone.cell_m)
			col.shape = wall
			var p := o + Vector2(d) * (zone.cell_m * 0.5 - 0.8 + THICK * 0.5)
			col.position = Vector3(p.x, 28.0, p.y)
			body.add_child(col)
	add_child(body)
	if zone.extended:
		_lower_far_ground()


## Con cauces hundidos el suelo lejano baja, y los cuadrados sin celda se tapan con uno fijo a la altura de siempre.
func _lower_far_ground() -> void:
	_far_y = -2.6
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.UP)
	var h := zone.cell_m * 0.5
	for j in range(-4, streamer.grid.y + 4):
		for i in range(-4, streamer.grid.x + 4):
			if zone.cells.has(Vector2i(i, j)):
				continue
			var o := streamer.cell_center(Vector2i(i, j))
			for q: Vector2 in [Vector2(-h, -h), Vector2(h, -h), Vector2(h, h), Vector2(-h, -h), Vector2(h, h), Vector2(-h, h)]:
				st.add_vertex(Vector3(o.x + q.x, -0.4, o.y + q.y))
	var mi := MeshInstance3D.new()
	mi.name = "Alrededor"
	mi.mesh = st.commit()
	mi.material_override = (_far_ground.mesh as PlaneMesh).material
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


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
	mat.albedo_color = Color(0.5, 0.48, 0.36) if not Meshes.fine else Color(0.3, 0.35, 0.2)
	mat.roughness = 1.0
	pm.material = mat
	_far_ground.mesh = pm
	_far_ground.position.y = -0.4
	_far_ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_far_ground)
	_backdrop = Backdrop.new()
	_backdrop.name = "Sierras"
	add_child(_backdrop)


## Policía y trabajos: los dos buscan camino por las mismas calles.
func _setup_law() -> void:
	var graph := StreetGraph.make(zone.traffic)
	stars = Stars.new()
	hud.add_child(stars)
	police = Police.new()
	police.name = "Policia"
	add_child(police)
	police.setup(traffic, player, missions, graph)
	police.level_changed.connect(func(n: int) -> void: stars.level = n)
	police.escaped.connect(func() -> void: hud.show_notice("Los perdiste"))
	police.arrested.connect(_on_arrested)
	jobs = Jobs.new()
	jobs.name = "Trabajos"
	add_child(jobs)
	jobs.setup(missions, graph, zone.walk, day)
	jobs.notice.connect(func(t: String) -> void: hud.show_song(t))


## Paga la multa (a lo sumo la mitad de lo que tiene), pierde dos horas y aparece en la plaza.
func _on_arrested(fine: int) -> void:
	player.controls_enabled = false
	hud.show_notice("Detenido")
	hud.fade(func() -> void:
		if driving:
			car.speed = 0.0
			_set_driving(false)
		police.clear(true)
		jobs.stop()
		var paid := mini(fine, wallet.balance / 2)
		wallet.spend(paid)
		day.skip(2.0)
		player.respawn(_spawn_pos)
		missions.settle(player.global_position)
		player.controls_enabled = true
		hud.show_song("Multa: %s" % Wallet.text(paid)))


func _active_body() -> Node3D:
	return car if driving else player


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_mouse"):
		if menu:
			var look := -rig.global_basis.z
			menu.open_pause(_active_body().global_position, Vector2(look.x, look.z))
		else:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED else Input.MOUSE_MODE_CAPTURED
	elif hud.dialog.choosing() and (event.is_action_pressed("move_forward") or event.is_action_pressed("move_back")):
		hud.dialog.move(-1 if event.is_action_pressed("move_forward") else 1)
	elif event.is_action_pressed("interact") and autopilot == null:
		if not missions.interact() and not (places and not driving and places.interact(player)):
			_toggle_car()
	elif event.is_action_pressed("job") and jobs and autopilot == null:
		jobs.toggle(car if driving else null, police.level)
	elif driving and workshop and event.is_action_pressed("garage"):
		hud.show_notice(workshop.use(car, wallet, police))
	elif event.is_action_pressed("cancel_mission"):
		missions.cancel()
	elif event.is_action_pressed("drive_mode"):
		Car.weighty = not Car.weighty
		hud.show_notice("Manejo nuevo" if Car.weighty else "Manejo anterior")
	elif event.is_action_pressed("skip_hour") and not cfg.bench:
		day.skip(1.0)
	elif driving and event.is_action_pressed("horn") and not event.is_echo():
		barks.near("bocina", car.global_position - car.global_basis.z * 5.0, 13.0)
	elif driving and radio and event.is_action_pressed("radio_next"):
		if radio.muted:
			radio.toggle()
		radio.next()
	elif driving and radio and event.is_action_pressed("radio_toggle"):
		radio.toggle()
		hud.show_song("Radio apagada" if radio.muted else radio.title)
	elif event is InputEventMouseButton and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED and not cfg.bench:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _toggle_car() -> void:
	if player.health.is_dead() or jack or not player.can_act() and not driving:
		return
	if not driving:
		var near := _near_car()
		if near:
			car = near
			if traffic:
				traffic.keep = car
			if traffic and car.ai:
				_start_jack()
			else:
				_set_driving(true)
	elif absf(car.speed) < 4.0:
		_set_driving(false)


## Saca al conductor a la fuerza y recién después se sube.
func _start_jack() -> void:
	var target := car
	var who := traffic.evict(target, player)
	jack = Carjack.new()
	add_child(jack)
	jack.start(target, player, who)
	if sounds:
		jack.opened.connect(func() -> void: sounds.play("puerta", target.global_position + Vector3.UP, -3.0))
		jack.thrown.connect(func(n: Node3D) -> void: sounds.play("golpe", n.global_position, -3.0, 0.75))
	jack.done.connect(func() -> void:
		jack = null
		if is_instance_valid(target):
			_set_driving(true)
			if police:
				police.crime(3 if target.def.police else 1)
		if people:
			people.alarm(player.global_position))


## Auto más cercano al alcance de la mano (null si no hay).
func _near_car() -> Car:
	var best: Car = null
	var best_d := ENTER_M
	for n in get_tree().get_nodes_in_group("cars"):
		var c := n as Car
		if c.is_in_group("mision"):       # las de los rivales no se tocan
			continue
		var d := c.gap_to(player.global_position)
		if d < best_d and absf(c.speed) < 4.0:
			best_d = d
			best = c
	return best


## Lugar libre para bajarse: puerta izquierda, derecha, atrás o adelante; si no hay, sobre el techo.
func _exit_spot() -> Vector3:
	var hw := car.def.size.x * 0.5 + 0.5
	var hl := car.def.size.z * 0.5 + 0.6
	var cap := CapsuleShape3D.new()
	cap.radius = 0.35
	cap.height = 1.7
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = cap
	q.collision_mask = CellBuilder.WORLD_LAYER | CellBuilder.TRUNK_LAYER | Car.CAR_LAYER
	for o: Vector3 in [Vector3(-hw, 0, 0), Vector3(hw, 0, 0), Vector3(-hw, 0, hl * 0.6), Vector3(hw, 0, hl * 0.6), Vector3(0, 0, hl), Vector3(0, 0, -hl)]:
		var p := car.global_transform * o + Vector3.UP * 0.1
		q.transform = Transform3D(Basis.IDENTITY, p + Vector3.UP * 0.95)
		if get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty():
			return p
	return car.global_position + Vector3.UP * (car.def.size.y + 0.1)


func _on_crash(impact: float) -> void:
	rig.shake(clampf(impact / 11.0, 0.45, 1.0), 0.3)
	if impact > 7.0:
		var front := car.global_position - car.global_basis.z * car.def.size.z * 0.45 + Vector3.UP * 0.6
		Puff.make(front, self, car.paint if car.paint.a > 0.0 else car.def.body_color, false, clampf(impact / 12.0, 0.7, 1.4))
		Puff.make(front, self, Color(0.75, 0.72, 0.68), true)
	if impact > 3.5:
		barks.near("choque", car.global_position, 18.0)
	# el cinturón aguanta los toques; un choque fuerte lastima
	if driving and car.def.bike and impact > 7.0:
		var v := car.throw_velocity()
		var seat := car.global_position + Vector3.UP * 0.4
		var yaw := car.rotation.y
		car.fallen = true
		_set_driving(false)
		player.global_position = seat         # sale desde el asiento, por arriba del manubrio
		player.rotation.y = yaw
		player.tumble(v, 3.2)
		player.take_hit(Hit.make((impact - 5.0) * 4.0, Vector3.ZERO, 0.0, null))
	elif driving and impact > 11.0:
		player.take_hit(Hit.make((impact - 11.0) * 3.0, Vector3.ZERO, 0.0, null))


## Polvo donde pega y, si es el que lo deja K.O., un instante en cámara lenta.
func _on_hit(t: Node3D) -> void:
	if t is Car:
		return
	var to := player.global_position.direction_to(t.global_position)
	Puff.make(player.global_position + to * 0.75 + Vector3.UP * 1.35, self, Color(0.92, 0.88, 0.8), true)
	var h := t.get("health") as Health
	if h and h.is_dead() and Engine.time_scale == 1.0 and DisplayServer.get_name() != "headless":
		Engine.time_scale = 0.3
		await get_tree().create_timer(0.32, true, false, true).timeout
		Engine.time_scale = 1.0


func _on_ran_over(t: Node3D) -> void:
	if police and t is Pedestrian:
		police.crime(2 if t is Actor else 1)
	rig.shake(clampf(car.moving() / 14.0, 0.3, 0.9), 0.2)
	if people:
		people.alarm(t.global_position, 18.0)
		barks.near("choque", t.global_position, 18.0, t)
	if t.get("health") and t != player:
		_target = t
		_target_t = 4.0


## La misión se lleva un vehículo: si es el que usa el jugador, lo baja y vuelve a contar el del principio.
func _on_car_leaving(c: Car) -> void:
	if c != car:
		return
	if jack:
		jack.queue_free()
		jack = null
	if driving:
		_set_driving(false)
	car = _first_car


func _set_driving(on: bool) -> void:
	driving = on
	car.set_driven(on)
	car.set_rider(player.body().model if on else "")
	if sounds:
		sounds.set_car(car if on else null)
	if radio:
		radio.set_on(on, car)
		if not on:
			hud.show_song("")
	if on:
		if not car.crashed.is_connected(_on_crash):
			car.crashed.connect(_on_crash)
			car.ran_over.connect(_on_ran_over)
		player.set_active(false)
		rig.set_target(car, 5.2 if car.def.bike else 7.5, 1.6 if car.def.bike else 1.8)
		rig.auto_follow = true
	else:
		player.global_position = _exit_spot()
		player.velocity = Vector3.ZERO
		player.set_active(true)
		rig.set_target(player, 4.5, 1.6)
		rig.auto_follow = autopilot != null


func _physics_process(delta: float) -> void:
	if autopilot:
		_drive_autopilot(delta)
	if people:
		people.update_focus(_active_body().global_position, rig.camera, delta)
	if party:
		party.update_focus(_active_body().global_position, rig.camera, delta)
	if traffic:
		traffic.update_focus(_active_body().global_position, rig.camera, delta)
	if police:
		police.tick(_active_body(), rig.camera, delta)
		stars.lost = police.hidden
	if _ko_t > 0.0:
		_ko_t -= delta
		if _ko_t <= 0.0:
			player.respawn(missions.respawn_spot(_spawn_pos))
			missions.settle(player.global_position)
	if _save_due:
		_save()
	if not driving and people:
		_chatter(delta)


var _pass_t := 1.0


## Lo que dicen los vecinos cuando los llevás por delante o les pasás al lado.
func _chatter(delta: float) -> void:
	for i in player.get_slide_collision_count():
		var p := player.get_slide_collision(i).get_collider() as Pedestrian
		if p and not p is Actor and not p.is_down():
			barks.say("empujon", p)
	_pass_t -= delta
	if _pass_t <= 0.0:
		_pass_t = 1.0
		if randf() < 0.3:
			barks.near("pasar", player.global_position, 2.8)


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
	_far_ground.global_position = Vector3(snappedf(pos.x, 50.0), _far_y, snappedf(pos.z, 50.0))
	_backdrop.follow(rig.camera.global_position)
	day.focus = pos
	missions.car = car if driving else null
	missions.tick(delta, pos, driving)
	if not _overview and body != _active_body():      # la misión lo bajó
		body = _active_body()
		pos = body.global_position
	if hud.map:
		hud.map.parked = Vector2(car.global_position.x, car.global_position.z) if not driving else Vector2.INF
		hud.map.follow(body, rig.yaw, absf(car.speed) if driving else 0.0, delta)
	var work := ""
	if jobs:
		jobs.tick(delta, car if driving else null, police.level)
		work = jobs.text()
	hud.set_mission(work if work != "" else missions.hud_text(pos, rig.yaw), missions.active != null or work != "", delta)
	if _last_pos != Vector3.INF:
		var step := Vector2(pos.x - _last_pos.x, pos.z - _last_pos.z).length()
		if step < 20.0:
			_distance_m += step
	_last_pos = pos
	_target_t -= delta
	hud.set_bars(player.health.ratio(), car.health.ratio() if driving else -1.0)
	hud.ko_label.visible = player.health.is_dead()
	if _target_t > 0.0 and is_instance_valid(_target):
		hud.set_target(_target.get("display_name"), (_target.get("health") as Health).ratio())
	else:
		hud.set_target("", 0.0)
	if vis.on("hud_extra"):
		hud.speed_label.visible = driving
		hud.speed_label.text = "%d km/h" % roundi(car.kmh())
	if driving:
		hud.status_label.text = "Motor fundido: buscate otro  ·  E: bajar" if car.is_wrecked() else ("E: seguir" if hud.dialog.waiting() else "")
		if workshop and not hud.dialog.waiting():
			var garage := workshop.hint(car, police)
			if garage != "":
				hud.status_label.text = garage
	else:
		var nc := _near_car() if jack == null else null
		var near := ("E: bajar al conductor (%s)" if nc.ai else "E: subir (%s)") % nc.display_name if nc else ""
		var hint := missions.hint()
		if hint == "" and places:
			hint = places.hint(player)
		if hint != "":
			near = hint
		hud.status_label.text = near
	if hud.stats_label.visible:
		hud.stats_label.text = "FPS %d · %.1f ms\nDraw calls %d · Prim %d\nCeldas %d (+%d) · Mem %.0f MB · Video %.0f MB\nPos %.0f, %.0f · Recorrido %.2f km" % [
			Engine.get_frames_per_second(), delta * 1000.0,
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
			streamer.loaded_count() if streamer else 0, streamer.pending_count() if streamer else 0,
			OS.get_static_memory_usage() / 1048576.0,
			Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, pos.x, pos.z, _distance_m / 1000.0]
