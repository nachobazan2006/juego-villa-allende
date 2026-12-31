class_name Mark
extends Node3D
## Marca del mundo: rombo que flota mirando a la cámara y, si `radius` > 0, un aro de luz en el piso.

const RING := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 col : source_color;
void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float line = 1.0 - smoothstep(0.035, 0.07, abs(r - 0.88));
	float halo = exp(-pow((r - 0.88) / 0.11, 2.0)) * 0.45 + smoothstep(0.2, 0.88, r) * step(r, 0.88) * 0.16;
	ALBEDO = mix(col, vec3(1.0, 0.95, 0.7), line * 0.2);
	ALPHA = clamp(line + halo, 0.0, 1.0) * (1.0 - smoothstep(0.97, 1.0, r));
}
"""
## De lejos no se achica más: se ve desde la otra cuadra.
const DIAMOND := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 col : source_color;
varying flat float near;      // pegado a la cámara se desvanece
void vertex() {
	float d = length((MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	near = smoothstep(2.5, 5.0, d);
	VERTEX *= max(1.0, d / 14.0);
}
void fragment() {
	float r = (abs(UV.x - 0.5) + abs(UV.y - 0.5)) * 2.0;
	float aa = fwidth(r);
	ALBEDO = mix(vec3(0.02), col, 1.0 - smoothstep(0.66 - aa, 0.66 + aa, r));
	ALPHA = (1.0 - smoothstep(1.0 - aa * 2.0, 1.0, r)) * near;
}
"""
static var _shaders: Dictionary = {}


static func make(col: Color, radius := 0.0) -> Mark:
	var m := Mark.new()
	var q := QuadMesh.new()
	q.size = Vector2(0.52, 0.52)
	m._part(q, DIAMOND, col).position.y = 1.15 if radius > 0.0 else 0.0
	if radius > 0.0:
		var p := PlaneMesh.new()
		p.size = Vector2.ONE * radius * 2.0 / 0.88
		m._part(p, RING, col.lerp(Color("ff8a10"), 0.35) if col.r > 0.9 else col).position.y = 0.07
	return m


func _part(mesh: PrimitiveMesh, code: String, col: Color) -> MeshInstance3D:
	if not _shaders.has(code):
		var s := Shader.new()
		s.code = code
		_shaders[code] = s
	var mat := ShaderMaterial.new()
	mat.shader = _shaders[code]
	mat.set_shader_parameter("col", col)
	mesh.material = mat
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.extra_cull_margin = 12.0
	add_child(mi)
	return mi
