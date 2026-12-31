class_name Backdrop
extends MeshInstance3D
## Silueta de las Sierras Chicas al oeste (decorado lejano, no relieve jugable).
## Sigue a la cámara en horizontal, como un cielo; material propio sin niebla (si no, la niebla la borra).
## En la calidad predeterminada es el relieve real (SRTM, tools/osm/sierras.py) con sus ángulos verdaderos;
## en las otras, una silueta aproximada generada por código.

const DIST := 650.0  ## dentro del "far" de la cámara (700 m)
const REAL := "res://world/sierras.dat"


var material: StandardMaterial3D      ## DayNight lo oscurece de noche


var _real := false


func _ready() -> void:
	_real = Meshes.fine and FileAccess.file_exists(REAL)
	if _real:
		mesh = _load_real()
	else:
		var b := Meshes.Builder.new()
		var rng := RandomNumberGenerator.new()
		rng.seed = 7
		_layers(b, rng)
		mesh = b.to_mesh()
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.disable_fog = true
	mat.disable_receive_shadows = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh.surface_set_material(0, mat)
	material = mat
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = 4000.0


## sierras.dat: cantidad de vértices e índices, posiciones (3 float), colores (4 bytes) e índices (enteros).
func _load_real() -> ArrayMesh:
	var raw := FileAccess.get_file_as_bytes(REAL)
	var n := raw.decode_u32(0)
	var a := 8 + n * 12
	var cols := PackedColorArray()
	cols.resize(n)
	for i in n:
		cols[i] = Color8(raw[a + i * 4], raw[a + i * 4 + 1], raw[a + i * 4 + 2])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = raw.slice(8, a).to_vector3_array()
	arr[Mesh.ARRAY_COLOR] = cols
	arr[Mesh.ARRAY_INDEX] = raw.slice(a + n * 4).to_int32_array()
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m


func _layers(b: Meshes.Builder, rng: RandomNumberGenerator) -> void:
	# dos capas: lejana (azulada, alta) y cercana (verde grisácea, baja)
	_layer(b, rng, DIST, 60.0, 118.0, Color(0.55, 0.62, 0.74), 0.0)
	_layer(b, rng, DIST * 0.86, 25.0, 58.0, Color(0.42, 0.5, 0.5), 1.0)


## Arco de montañas entre los azimuts 200° y 340° (oeste = -X). y0 bajo el horizonte para que no se vea el borde.
func _layer(b: Meshes.Builder, rng: RandomNumberGenerator, r: float, hmin: float, hmax: float, col: Color, salt: float) -> void:
	var n := 56
	var a0 := deg_to_rad(120.0)
	var a1 := deg_to_rad(250.0)
	var prev := Vector3.ZERO
	var prev_h := 0.0
	for i in n + 1:
		var t := float(i) / n
		var a := lerpf(a0, a1, t)
		var env := sin(t * PI)  # baja en los extremos
		var h := lerpf(hmin, hmax, 0.5 + 0.5 * sin(t * 9.0 + salt * 2.0) * 0.6 + rng.randf() * 0.4) * (0.35 + 0.65 * env)
		var p := Vector3(cos(a) * r, 0, -sin(a) * r)
		if i > 0:
			var n3 := -(p + prev).normalized()
			var lo := -20.0
			b.add_quad(prev + Vector3.UP * lo, p + Vector3.UP * lo, p + Vector3.UP * h, prev + Vector3.UP * prev_h,
				n3, col.lerp(Color(0.72, 0.8, 0.88), 0.15 * (1.0 - salt)))
		prev = p
		prev_h = h


func follow(cam_pos: Vector3) -> void:
	global_position = Vector3(cam_pos.x, cam_pos.y if _real else 0.0, cam_pos.z)      # lejos de verdad: el ángulo no cambia al subir
