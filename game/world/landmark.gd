class_name Landmark
extends MeshInstance3D
## Silueta de un hito (la torre de la iglesia) para verlo desde varias cuadras: está siempre cargada, aunque su celda no lo esté,
## y la bruma nunca la tapa del todo. Cerca no se dibuja: ahí va la completa (Detalle.hito).

const BEGIN := Detalle.HITO_END - 12.0      ## conviven unos metros para que el cambio no deje un hueco
const HAZE_NEAR := 0.4                     ## cuánta bruma lleva: menos que lo de alrededor, para que la torre se recorte
const HAZE_FAR := 0.5

static var _mat: ShaderMaterial


static func create(pieces: Array) -> Landmark:
	var b := Meshes.Builder.new()
	for p: Dictionary in pieces:
		Piezas.add(b, [], [], p, Vector2.ZERO, Vector2.ONE)
	var out := Landmark.new()
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b.arrays())
	m.surface_set_material(0, _material())
	out.mesh = m
	out.name = "Hito"
	out.visibility_range_begin = BEGIN
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return out


## El sombreador opaco de siempre con la niebla cambiada.
static func _material() -> ShaderMaterial:
	if _mat == null:
		var base := Meshes.shared_material()
		_mat = ShaderMaterial.new()
		var sh := Shader.new()
		# la niebla del motor se apaga: acá la bruma se mezcla a mano, con tope
		var code := base.shader.code.replace("specular_disabled", "specular_disabled, fog_disabled").replace("void fragment() {", "uniform vec3 bruma : source_color = vec3(0.7, 0.8, 0.9);\nvoid fragment() {")
		sh.code = code.substr(0, code.rfind("}")) + "\tfloat lejos = mix(%.2f, %.2f, smoothstep(%.1f, 640.0, length(VERTEX)));\n\tALBEDO *= 1.0 - lejos;\n\tEMISSION = EMISSION * (1.0 - lejos) + bruma * lejos;\n}\n" % [HAZE_NEAR, HAZE_FAR, BEGIN]
		_mat.shader = sh
		for u: Dictionary in base.shader.get_shader_uniform_list():
			_mat.set_shader_parameter(u["name"], base.get_shader_parameter(u["name"]))
		Meshes.twins.append(_mat)
	return _mat


static func set_haze(c: Color) -> void:
	if _mat != null:
		_mat.set_shader_parameter("bruma", c)
