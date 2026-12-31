class_name Detalle
extends RefCounted
## Piezas chicas de una celda, repartidas en baldosas para poder no dibujarlas de lejos (visibility_range).
## Dos alcances: 'near' (rejas, cestos, medidores) y 'far' (cables y techos de cochera). Comparten los dos materiales de siempre.

const NEAR_M := 50.0
const NEAR_END := 90.0
const FAR_M := 125.0
const FAR_END := 260.0
const HITO_END := 235.0          ## hasta dónde se dibuja completo un hito; más lejos queda su silueta (Landmark)

var _parts: Dictionary = {}     ## "n|f,x,y" -> [opaco, recortado]


func near(p: Vector3) -> Array:
	return _at("n", p, NEAR_M)


func far(p: Vector3) -> Array:
	return _at("f", p, FAR_M)


## Un edificio que se ve desde varias cuadras (la iglesia): una sola malla, con sombra.
func hito() -> Array:
	if not _parts.has("h"):
		_parts["h"] = [Meshes.Builder.new(), Meshes.Builder.new()]
	return _parts["h"]


func _at(kind: String, p: Vector3, size: float) -> Array:
	var key := "%s,%d,%d" % [kind, floori(p.x / size), floori(p.z / size)]
	if not _parts.has(key):
		_parts[key] = [Meshes.Builder.new(), Meshes.Builder.new()]
	return _parts[key]


## [[alcance, arreglos opacos, arreglos recortados]] listos para el hilo principal.
func arrays() -> Array:
	var out: Array = []
	for key: String in _parts:
		var o: Meshes.Builder = _parts[key][0]
		var c: Meshes.Builder = _parts[key][1]
		out.append([HITO_END if key == "h" else (NEAR_END if key.begins_with("n") else FAR_END), [] if o.is_empty() else o.arrays(), [] if c.is_empty() else c.arrays()])
	return out


static func attach(list: Array, root: Node3D) -> void:
	for v: Array in list:
		var m := ArrayMesh.new()
		for k in 2:
			if not (v[k + 1] as Array).is_empty():
				m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, v[k + 1])
				m.surface_set_material(m.get_surface_count() - 1, Meshes.shared_material() if k == 0 else Meshes.cutout_material())
		var mi := MeshInstance3D.new()
		mi.mesh = m
		mi.visibility_range_end = v[0]
		if v[0] != HITO_END:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(mi)


## Recorte de una textura pegado a una pared: centro, normal, hacia el costado, medidas y porción [u0, u1, v0, v1].
static func sticker(b: Meshes.Builder, c: Vector3, n: Vector3, side: Vector3, w: float, h: float, col: Color, lay: int, r: Array) -> void:
	var x := side * w * 0.5
	var y := Vector3.UP * h * 0.5
	b.add_quad_uv(c - x - y, c + x - y, c + x + y, c - x + y, n, col, lay, r[0], r[1], r[2], r[3])
