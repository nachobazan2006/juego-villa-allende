class_name MissionRunner
extends Node3D
## Carga las misiones de la zona (res://missions/defs/*.tres), muestra marcadores y controla el estado.

signal status_changed(text: String)
signal started
signal finished(ok: bool)

var missions: Array[MissionDef] = []
var active: MissionDef
var elapsed := 0.0
var last_result := ""
var _start_markers: Array[Node3D] = []
var _target_marker: Node3D
var _cooldown := 0.0


func setup(zone_id: String) -> void:
	for f in DirAccess.get_files_at("res://missions/defs"):
		var path := "res://missions/defs/" + f.trim_suffix(".remap")
		if not path.ends_with(".tres") and not path.ends_with(".res"):
			continue
		var m := load(path) as MissionDef
		if m != null and m.zone == zone_id:
			missions.append(m)
	for m in missions:
		var mk := _marker(Color(1.0, 0.8, 0.1), 2.5, 1.2)
		mk.position = _pos(m.start_xz)
		add_child(mk)
		_start_markers.append(mk)
	_target_marker = _marker(Color(0.2, 1.0, 0.4), 40.0, 1.6)
	_target_marker.visible = false
	add_child(_target_marker)


func _marker(col: Color, height: float, r: float) -> Node3D:
	var mi := MeshInstance3D.new()
	var cyl := CylinderMesh.new()
	cyl.top_radius = r
	cyl.bottom_radius = r
	cyl.height = height
	cyl.radial_segments = 10
	cyl.rings = 1
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(col, 0.55)
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	cyl.material = mat
	mi.mesh = cyl
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var root := Node3D.new()
	mi.position.y = height * 0.5
	root.add_child(mi)
	return root


func _pos(xz: Vector2) -> Vector3:
	return Vector3(xz.x, Terrain.height_at(xz.x, xz.y), xz.y)


## Llamar cada cuadro con la posición del jugador (o del auto) y si va manejando.
func tick(delta: float, pos: Vector3, driving: bool) -> void:
	_cooldown = maxf(0.0, _cooldown - delta)
	var p := Vector2(pos.x, pos.z)
	if active == null:
		if _cooldown > 0.0:
			return
		for i in missions.size():
			if p.distance_to(missions[i].start_xz) < 3.0:
				_begin(missions[i])
				return
		return
	elapsed += delta
	if p.distance_to(active.target_xz) < active.radius:
		if active.require_vehicle and not driving:
			return
		_finish("¡Llegaste! %s en %.1f s" % [active.target_label, elapsed], true)
	elif elapsed > active.time_limit:
		_finish("Se acabó el tiempo. Volvé al marcador amarillo para reintentar.", false)


func _begin(m: MissionDef) -> void:
	active = m
	elapsed = 0.0
	last_result = ""
	_target_marker.position = _pos(m.target_xz)
	_target_marker.visible = true
	for mk in _start_markers:
		mk.visible = false
	started.emit()


func _finish(text: String, ok: bool) -> void:
	last_result = text
	active = null
	_cooldown = 3.0
	_target_marker.visible = false
	for mk in _start_markers:
		mk.visible = true
	finished.emit(ok)


## Texto para el HUD. 'cam_yaw' para la flecha relativa a la cámara.
func hud_text(pos: Vector3, cam_yaw: float) -> String:
	if active == null:
		if last_result != "":
			return last_result
		return "Misiones: buscá los cilindros amarillos (%d)." % missions.size()
	var to := active.target_xz - Vector2(pos.x, pos.z)
	var ang := wrapf(atan2(-to.x, -to.y) - cam_yaw, -PI, PI)
	var arrows := ["↑", "↖", "←", "↙", "↓", "↘", "→", "↗"]
	var idx := wrapi(roundi(ang / (TAU / 8.0)), 0, 8)
	var need := " (en auto)" if active.require_vehicle else ""
	return "%s%s\n%s  %s  %.0f m   ⏱ %.1f / %.0f s" % [active.title, need, active.description, arrows[idx],
		to.length(), elapsed, active.time_limit]
