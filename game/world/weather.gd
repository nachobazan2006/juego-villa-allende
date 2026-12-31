class_name Weather
extends Node3D
## Lluvia (decisión 105): cada tanto se nubla, llueve entre una y dos horas y media del juego y la calle tarda en secarse.
## Oscurece el cielo (DayNight.storm), moja el asfalto (Meshes.set_wet) y saca agarre a las gomas del jugador (Car.wet).

const DROPS := 1100
const BOX := 13.0
const FALL := 19.0

signal thunder

var rain := 0.0                ## 0 a 1: cuánto llueve
var wet := 0.0                 ## 0 a 1: cuán mojada está la calle
var auto := true               ## decide sola cuándo llover
var raining := false
var day: DayNight
var cam: Camera3D
var _left := 0.0               ## horas del juego hasta que cambie
var _last_h := 0.0
var _drops: GPUParticles3D
var _mat: StandardMaterial3D
var _roof := 0.0               ## 1 = hay techo arriba de la cámara
var _look_t := 0.0
var _bolt_t := 0.0
var _flash := 0.0
var _shown_wet := -1.0


func setup(d: DayNight, c: Camera3D) -> void:
	day = d
	cam = c
	_last_h = d.hour
	_left = randf_range(2.0, 5.0)
	_drops = GPUParticles3D.new()
	_drops.amount = DROPS
	_drops.lifetime = 0.75
	_drops.preprocess = 0.75
	_drops.local_coords = false
	_drops.visibility_aabb = AABB(Vector3(-BOX, -16, -BOX), Vector3(BOX * 2, 20, BOX * 2))
	_drops.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var p := ParticleProcessMaterial.new()
	p.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(BOX, 1.5, BOX)
	p.direction = Vector3(0.08, -1.0, 0.03)
	p.spread = 1.5
	p.initial_velocity_min = FALL * 0.9
	p.initial_velocity_max = FALL * 1.1
	p.gravity = Vector3.ZERO
	_drops.process_material = p
	_mat = StandardMaterial3D.new()
	_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_mat.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
	_mat.albedo_color = Color(0.8, 0.86, 0.95, 0.0)
	var q := QuadMesh.new()
	q.size = Vector2(0.014, 0.62)
	q.material = _mat
	_drops.draw_pass_1 = q
	_drops.emitting = false
	_drops.visible = false
	add_child(_drops)


func start(hours := 1.5) -> void:
	raining = true
	_left = hours


func stop() -> void:
	raining = false
	_left = randf_range(5.0, 14.0)


func _process(delta: float) -> void:
	if day == null:
		return
	var dh := fposmod(day.hour - _last_h, 24.0)
	_last_h = day.hour
	if auto:
		_left -= dh
		if _left <= 0.0:
			if raining:
				stop()
			else:
				start(randf_range(1.0, 2.5))
	rain = move_toward(rain, 1.0 if raining else 0.0, delta / 12.0)
	wet = move_toward(wet, 1.0, delta / 14.0 * rain) if raining else move_toward(wet, 0.0, delta / 90.0)
	day.storm = smoothstep(0.0, 0.6, rain)
	Car.wet = wet
	if absf(wet - _shown_wet) > 0.004 or (wet == 0.0 and _shown_wet != 0.0):
		_shown_wet = wet
		Meshes.set_wet(wet)
	var on := rain > 0.02
	if _drops.emitting != on:
		_drops.emitting = on
		_drops.visible = on
	if on:
		_fall(delta)
	_bolts(delta)


func _fall(delta: float) -> void:
	var at := cam.global_position - cam.global_basis.z * 5.0
	_drops.global_position = Vector3(at.x, cam.global_position.y + 9.0, at.z)
	_look_t -= delta
	if _look_t <= 0.0:
		_look_t = 0.25
		var from := cam.global_position
		var r := PhysicsRayQueryParameters3D.create(from, from + Vector3.UP * 14.0, CellBuilder.WORLD_LAYER)
		r.hit_back_faces = true
		_roof = 0.0 if get_world_3d().direct_space_state.intersect_ray(r).is_empty() else 1.0
	var want := 0.0 if _roof > 0.5 else rain * lerpf(0.34, 0.2, day.night)
	_mat.albedo_color.a = move_toward(_mat.albedo_color.a, want, delta * 1.5)


## Relámpago y, un rato después, el trueno.
func _bolts(delta: float) -> void:
	if rain > 0.6:
		_bolt_t -= delta
		if _bolt_t <= 0.0:
			_bolt_t = randf_range(14.0, 40.0)
			_flash = 1.0
			get_tree().create_timer(randf_range(0.6, 2.4)).timeout.connect(thunder.emit)
	if _flash > 0.0:
		_flash = maxf(0.0, _flash - delta * 3.0)
		day.env.background_energy_multiplier = 1.0 + 1.6 * _flash * absf(sin(_flash * 11.0))


func covered() -> bool:
	return _roof > 0.5
