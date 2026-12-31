extends SceneTree
## Arma vecinos con piezas intercambiables de los avatares Rocketbox (MIT), que comparten esqueleto y animaciones.
## Lee vecinos.json: cabeza, torso, parte de abajo, calzado, gorra, colores y contextura de cada uno.
## Todo se hornea en una sola malla por vecino (más las tarjetas de pelo): en el juego cuesta lo mismo que un peatón común.
##   python tools/characters/atlas_vecinos.py <originales> <atlas>
##   Godot --headless --path game --script ../tools/characters/build_vecinos.gd -- <originales> <atlas> [id ...]

const FILES := {"m003": "Male_Adult_02", "m006": "Male_Adult_04", "m012": "Male_Adult_14", "m017": "Male_Adult_09", "m024": "Male_Adult_10",
	"f001": "Female_Adult_01", "f003": "Female_Adult_03", "f005": "Female_Adult_05"}
const BASE := {"m": "m017", "f": "f003"}    ## de acá salen el esqueleto y las proporciones de cada sexo
const BALD := "m012"                       ## cráneo de referencia para pelo y gorra
const TILES := {"torso": Rect2(0, 0, 1.0 / 3, 0.5), "cabeza": Rect2(1.0 / 3, 0, 1.0 / 3, 0.5), "debajo": Rect2(2.0 / 3, 0, 1.0 / 3, 0.5),
	"calzado": Rect2(0, 0.5, 1.0 / 3, 0.25), "abajo": Rect2(1.0 / 3, 0.5, 1.0 / 3, 0.25), "pelo": Rect2(2.0 / 3, 0.5, 1.0 / 6, 0.25),
	"tela": Rect2(5.0 / 6, 0.5, 1.0 / 6, 0.25), "tela2": Rect2(5.0 / 6, 0.75, 1.0 / 6, 0.25), "gorra": Rect2(0, 0.75, 1.0 / 6, 0.25),
	"piel": Rect2(1.0 / 6, 0.75, 1.0 / 6, 0.25), "media": Rect2(1.0 / 3, 0.75, 1.0 / 6, 0.25), "liso": Rect2(0.5, 0.75, 1.0 / 6, 0.25)}
const SWATCH := ["visera", "cadena", "negro", "blanco", "lunar", "cuello", "lente", "metal"]   ## columnas del cuadro "liso"
const SHOE := Rect2(0.2, 0.66, 0.6, 0.34)  ## recorte del calzado en la textura de cuerpo
const LOW := Rect2(0, 0, 1, 0.44)
const LOW_F := Rect2(0, 0.56, 1, 0.44)
const SKULL := Vector3(0, 1.705, 0.012)    ## centro del cráneo

## Vértice suelto: posición, normal, uv y pesos {hueso: peso}. Las piezas son listas de triángulos (3 vértices cada uno).
class V:
	var p: Vector3
	var n: Vector3
	var uv: Vector2
	var w: Dictionary
	func _init(p_: Vector3, n_: Vector3, uv_: Vector2, w_: Dictionary) -> void:
		p = p_; n = n_; uv = uv_; w = w_
	func dup() -> V:
		return V.new(p, n, uv, w)

var _src := ""
var _atl := ""
var _raw := {}                             ## avatar -> {parte: Array[V]} en la pose del esqueleto base
var _names: PackedStringArray = []
var _parent: PackedInt32Array = []
var _rest: Array[Transform3D] = []         ## global, del esqueleto base
var _bone := {}
var _skull: Dictionary = {}
var _sex := ""
var _rests := {}


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	_src = args[0]
	_atl = args[1]
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(get_script().resource_path.get_base_dir().path_join("vecinos.json")))
	for id: String in data:
		if id == "nota" or (args.size() > 2 and not id in args.slice(2)):
			continue
		var c: Dictionary = data[id]
		if c.has("variante_de"):
			c = _merge(data[c["variante_de"]], c)
		_sex = String(c["cabeza"])[0]
		if not _rests.has(_sex):
			_load_rest(BASE[_sex])
		_rest = _rests[_sex]
		_build(id, c)
	quit()


## Ficha copiada de otra con cambios; null quita.
func _merge(a: Dictionary, b: Dictionary) -> Dictionary:
	var out := a.duplicate(true)
	for q: String in b:
		if b[q] == null:
			out.erase(q)
		elif b[q] is Dictionary and out.get(q) is Dictionary:
			out[q] = _merge(out[q], b[q])
		else:
			out[q] = b[q]
	return out


# ---------------------------------------------------------------- lectura

func _open(id: String) -> Skeleton3D:
	var d := FBXDocument.new()
	var s := FBXState.new()
	d.append_from_file(_src.path_join(FILES[id] + ".fbx"), s)
	return d.generate_scene(s).find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D


func _load_rest(id: String) -> void:
	var skel := _open(id)
	var first := _names.is_empty()
	var r: Array[Transform3D] = []
	if first:
		for i in skel.get_bone_count():
			_names.append(skel.get_bone_name(i))
			_parent.append(skel.get_bone_parent(i))
			_bone[skel.get_bone_name(i).trim_prefix("Bip01 ")] = i
	for nm in _names:
		r.append(skel.get_bone_global_rest(skel.find_bone(nm)))
	_rests[_sex] = r
	skel.owner.free()


## Piezas de un avatar, llevadas a la pose del esqueleto de quien se está armando.
func _avatar(id: String) -> Dictionary:
	if _raw.has(_sex + id):
		return _raw[_sex + id]
	var skel := _open(id)
	var scene := skel.owner
	var mi := skel.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
	var to: Array[Transform3D] = []        # enlace de la malla -> pose del esqueleto base
	var idx: PackedInt32Array = []
	for i in mi.skin.get_bind_count():
		var nm := String(mi.skin.get_bind_name(i))
		var b := skel.find_bone(nm) if nm != "" else mi.skin.get_bind_bone(i)
		idx.append(_names.find(skel.get_bone_name(b)))
		to.append(_rest[idx[i]] * mi.skin.get_bind_pose(i))
	var out := {}
	for i in mi.mesh.get_surface_count():
		var part := mi.mesh.surface_get_material(i).resource_name.get_slice("_", 1)
		var a := mi.mesh.surface_get_arrays(i)
		var P: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var N: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		var U: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
		var B: PackedInt32Array = a[Mesh.ARRAY_BONES]
		var W: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
		var k := B.size() / P.size()
		var vs: Array[V] = []
		for j in P.size():
			var p := Vector3.ZERO
			var n := Vector3.ZERO
			var w := {}
			for q in k:
				var ww := W[j * k + q]
				if ww > 0.001:
					var b := B[j * k + q]
					p += to[b] * P[j] * ww
					n += to[b].basis * N[j] * ww
					w[idx[b]] = float(w.get(idx[b], 0.0)) + ww
			vs.append(V.new(p, n.normalized(), U[j], w))
		var tris: Array[V] = []
		for j in a[Mesh.ARRAY_INDEX]:
			tris.append(vs[j])
		out[part] = tris
	_raw[_sex + id] = out
	scene.free()
	return out


func _main_bone(t: Array[V]) -> String:
	var s := {}
	for v in t:
		for b: int in v.w:
			s[b] = float(s.get(b, 0.0)) + float(v.w[b])
	var best := -1
	for b: int in s:
		if best < 0 or s[b] > s[best]:
			best = b
	return _names[best].trim_prefix("Bip01 ")


## Triángulos del cuerpo de un avatar según la zona de su textura: "remera", "brazos", "abajo" o "calzado".
func _piece(id: String, want: String) -> Array[V]:
	var out: Array[V] = []
	var t: Array[V] = _avatar(id)["body"]
	for i in range(0, t.size(), 3):
		var tri: Array[V] = [t[i], t[i + 1], t[i + 2]]
		var c := (tri[0].uv + tri[1].uv + tri[2].uv) / 3.0
		var mb := _main_bone(tri)
		var ax := absf(c.x - 0.5)
		var got := "remera"
		if id[0] == "f":
			if (mb.ends_with("Foot") or mb.ends_with("Toe0")) and c.y < 0.5:
				got = "calzado"
			elif ax > 0.2 and c.y > 0.56:
				got = "abajo"
			elif id == "f003" and not ((ax < 0.24 and c.y < 0.285) or (ax < 0.2 and c.y > 0.53)):
				got = "brazos"
		elif (mb.ends_with("Foot") or mb.ends_with("Toe0")) and c.y > 0.6:
			got = "calzado"
		elif absf(c.x - 0.5) > 0.185 and c.y < 0.425:
			got = "abajo"
		elif ax > 0.2 and c.y > float({"m003": 0.79, "m012": 0.845}.get(id, 0.574)):
			got = "brazos"
		if got == "remera" and (mb.ends_with("Foot") or mb.ends_with("Toe0") or mb.ends_with("Calf")):
			got = "resto"
		elif got == "remera" and (mb.contains("Finger") or mb.ends_with("Hand")):
			got = "brazos"
		if got == want:
			for v in tri:
				out.append(v.dup())
	return out


func _to_tile(t: Array[V], tile: String, crop := Rect2(0, 0, 1, 1)) -> Array[V]:
	var r: Rect2 = TILES[tile]
	for v in t:
		var q := ((v.uv - crop.position) / crop.size).clamp(Vector2(0.003, 0.003), Vector2(0.997, 0.997))
		v.uv = r.position + q * r.size
	return t


func _tile_uv(tile: String, u: float, v: float) -> Vector2:
	var r: Rect2 = TILES[tile]
	return r.position + Vector2(clampf(u, 0.01, 0.99), clampf(v, 0.01, 0.99)) * r.size


func _sw(name: String) -> Vector2:
	return _tile_uv("liso", (SWATCH.find(name) + 0.5) / 8.0, 0.5)


## Pinta toda la pieza de un color liso.
func _flat(t: Array[V], name: String) -> Array[V]:
	for v in t:
		v.uv = _sw(name)
	return t


# ---------------------------------------------------------------- formas

## Recorta dejando lo que está por encima (o por debajo) de una altura.
func _cut(t: Array[V], y: float, keep_above := true, axis := Vector3.UP) -> Array[V]:
	var out: Array[V] = []
	var s := 1.0 if keep_above else -1.0
	for i in range(0, t.size(), 3):
		var poly: Array[V] = []
		for j in 3:
			var a := t[i + j]
			var b := t[i + (j + 1) % 3]
			var da := (a.p.dot(axis) - y) * s
			var db := (b.p.dot(axis) - y) * s
			if da >= 0.0:
				poly.append(a)
			if (da >= 0.0) != (db >= 0.0):
				poly.append(_mix(a, b, da / (da - db)))
		for j in range(1, poly.size() - 1):
			for v: V in [poly[0], poly[j], poly[j + 1]]:
				out.append(v.dup())
	return out


func _mix(a: V, b: V, k: float) -> V:
	var w := {}
	for q: int in a.w:
		w[q] = float(a.w[q]) * (1.0 - k)
	for q: int in b.w:
		w[q] = float(w.get(q, 0.0)) + float(b.w[q]) * k
	return V.new(a.p.lerp(b.p, k), a.n.lerp(b.n, k).normalized(), a.uv.lerp(b.uv, k), w)


func _o(b: String) -> Vector3:
	return _rest[_bone[b]].origin


## Tubo de secciones [centro, eje_x, eje_z, radio_x, radio_z, v, pesos]; u da la vuelta.
func _loft(rings: Array, n: int, tile: String, u0 := 0.0, u1 := 1.0) -> Array[V]:
	var out: Array[V] = []
	var g: Array = []
	for r: Array in rings:
		var row: Array[V] = []
		for i in n + 1:
			var a := TAU * i / n
			var d: Vector3 = (r[1] as Vector3) * sin(a) + (r[2] as Vector3) * cos(a)
			var off: Vector3 = (r[1] as Vector3) * sin(a) * float(r[3]) + (r[2] as Vector3) * cos(a) * float(r[4])
			row.append(V.new((r[0] as Vector3) + off, d.normalized(), _tile_uv(tile, lerpf(u0, u1, absf(2.0 * i / n - 1.0)), r[5]), r[6]))
		g.append(row)
	for j in g.size() - 1:
		for i in n:
			_quad(out, g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i])
	return out


## Cuadrilátero con la cara hacia el lado de las normales.
func _quad(out: Array[V], a: V, b: V, c: V, d: V) -> void:
	for t: Array in [[a, b, c], [a, c, d]]:
		var nn := (t[1].p - t[0].p as Vector3).cross(t[2].p - t[0].p)
		var flip := nn.dot(t[0].n + t[1].n + t[2].n) > 0.0      # Godot: el frente es horario
		for k: int in ([0, 2, 1] if flip else [0, 1, 2]):
			out.append((t[k] as V).dup())


func _back(t: Array[V], inset := 0.002) -> Array[V]:
	var out: Array[V] = []
	for i in range(0, t.size(), 3):
		for k: int in [0, 2, 1]:
			var v := t[i + k].dup()
			v.p -= v.n * inset
			v.n = -v.n
			out.append(v)
	return out


## Radio del cráneo (sin pelo) en una dirección, medido sobre el avatar pelado.
func _skull_r(d: Vector3) -> float:
	var key := Vector2i(roundi(atan2(d.x, d.z) * 9.0), roundi(asin(clampf(d.normalized().y, -1, 1)) * 9.0))
	if not _skull.has(key):
		var az := key.x / 9.0
		var el := key.y / 9.0
		_skull[key] = _ray(_avatar(BALD)["head"], SKULL, Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el)))
	return maxf(float(_skull[key]), 0.07)


## Punto más lejano de una pieza sobre un rayo (0 si no la toca).
func _ray(t: Array[V], from: Vector3, dir: Vector3) -> float:
	var best := 0.0
	for i in range(0, t.size(), 3):
		var hit: Variant = Geometry3D.ray_intersects_triangle(from, dir, t[i].p, t[i + 1].p, t[i + 2].p)
		if hit != null:
			best = maxf(best, from.distance_to(hit))
	return best


## Borde de la gorra: altura sobre el centro del cráneo según el giro respecto del frente de la gorra.
func _rim(d: Vector3) -> float:
	return 0.014 + 0.019 * d.z             # más alta en la frente que en la nuca


func _cap(c: Dictionary, back := false) -> Array[V]:
	var out: Array[V] = []
	var yaw := deg_to_rad(float(c["visera"]))
	var head := {_bone["Head"]: 1.0}
	var g: Array = []
	var n := 36
	var rows := 9
	for j in rows + 1:
		var row: Array[V] = []
		for i in n + 1:
			var az := yaw + TAU * (float(i) / n - 0.5)
			var h := Vector3(sin(az), 0, cos(az))
			var base := _skull_r((h * 0.1 + Vector3.UP * _rim(h)).normalized())
			var e0 := asin(clampf(_rim(h) / base, -1, 1))
			var el := lerpf(e0, PI / 2, float(j) / rows)
			var d := h * cos(el) + Vector3.UP * sin(el)
			var front := maxf(0.0, cos(az - yaw)) ** 2
			var r := (_skull_r(d) + _skull_r(d.rotated(Vector3.UP, 0.15)) + _skull_r(d.rotated(Vector3.UP, -0.15))) / 3.0
			var up := float(j) / rows
			r += 0.013 + 0.02 * smoothstep(0.0, 0.6, up) + 0.012 * front * sin(PI * minf(1.0, up * 1.1))
			row.append(V.new(SKULL + d * r, d, _tile_uv("gorra", float(i) / n, 1.0 - float(j) / rows), head))
		g.append(row)
	for j in rows:
		for i in n:
			_quad(out, g[j + 1][i], g[j + 1][i + 1], g[j][i + 1], g[j][i])
	# botón de arriba y visera curva de dos caras
	var f := Vector3(sin(yaw), 0, cos(yaw))
	var s := Vector3(f.z, 0, -f.x)
	var brim: Array = []
	for j in 5:
		var row: Array[V] = []
		var k := j / 4.0
		for i in 13:
			var a := lerpf(-1.05, 1.05, i / 12.0)
			var src: V = g[0][n / 2 + roundi(a / TAU * n)]
			var p := SKULL + (src.p - SKULL).lerp((g[0][n / 2] as V).p - SKULL, 0.0)
			var reach := 0.078 * sqrt(maxf(0.0, 1.0 - pow(absf(a) / 1.06, 2.6)))
			p += (f * 1.0 + s * sin(a) * 0.12) * reach * k
			p.y += 0.004 - 0.012 * k * k - 0.02 * pow(absf(a) / 1.05, 2.0) * k
			row.append(V.new(p, Vector3.UP, _sw("visera"), head))
		brim.append(row)
	var top: Array[V] = []
	for j in 4:
		for i in 12:
			_quad(top, brim[j][i], brim[j][i + 1], brim[j + 1][i + 1], brim[j + 1][i])
	out.append_array(top)
	out.append_array(_back(top, 0.005))
	return out


## Pelo: por encima del borde de la gorra se mete adentro; con "rapado", todo el pelo queda pegado al cráneo.
func _hair(t: Array[V], c: Dictionary) -> void:
	var crop: float = float((c.get("pelo", {}) as Dictionary).get("rapado", -1.0))
	for v in t:
		var o := v.p - SKULL
		var r := o.length()
		var d := o / maxf(r, 0.001)
		var lim := INF
		var flat := Vector3(d.x, 0, d.z).normalized()
		if c.has("gorra") and o.y > _rim(flat) - 0.004:
			lim = _skull_r(d) + 0.004
		elif crop >= 0.0 and o.y > -0.09 and (d.z < 0.25 or o.y > 0.06 or (absf(o.x) > 0.045 and o.y > -0.045 and r > _skull_r(d) + 0.015)):
			var ear := absf(o.x) > 0.06 and absf(o.z + 0.005) < 0.045 and o.y < 0.03
			if not ear or r > _skull_r(d) + 0.028:
				lim = _skull_r(d) + crop
		if r > lim:
			v.p = SKULL + d * lim
			v.n = v.n.lerp(d, 0.7).normalized()


## Cadena apoyada sobre lo que haya en el cuello.
func _chain(over: Array[V]) -> Array[V]:
	var out: Array[V] = []
	var rings: Array = []
	var w := {_bone["Spine2"]: 1.0}
	var n := 30
	var pts: Array[Vector3] = []
	for i in n:
		var a := TAU * i / n
		var d := Vector3(sin(a), 0, cos(a))
		var y := lerpf(1.558, 1.43, pow(0.5 + 0.5 * cos(a), 2.6)) - (0.055 if _sex == "f" else 0.0)
		var o := Vector3(0, y, -0.01)
		pts.append(o + d * (clampf(_ray(over, o, d), 0.055, 0.2 if _sex == "m" else lerpf(0.082, 0.14, smoothstep(-0.3, 0.6, cos(a)))) + 0.005))
	for pass_i in 2:                       # suaviza saltos entre cuello y remera
		var q := pts.duplicate()
		for i in n:
			var m: Vector3 = (q[(i + n - 1) % n] + q[(i + 1) % n]) * 0.5
			if Vector2(m.x, m.z).length() > Vector2(pts[i].x, pts[i].z).length():
				pts[i] = q[i].lerp(m, 0.6)
	for i in n + 1:
		var p := pts[i % n]
		var t := (pts[(i + 1) % n] - pts[(i + n - 1) % n]).normalized()
		var x := Vector3(p.x, 0, p.z).normalized()
		rings.append([p, x, x.cross(t).normalized(), 0.0032, 0.0032, i / float(n), w])
	for v in _loft(rings, 5, "liso", 0.14, 0.235):
		out.append(v)
	return out


## Pierna desnuda con media: se apoya en el hueso, con perfil de pantorrilla.
func _leg(side: String, c: Dictionary) -> Array[V]:
	var out: Array[V] = []
	var knee := _o(side + " Calf")
	var foot := _o(side + " Foot")
	var hip := _o(side + " Thigh")
	var bc: int = _bone[side + " Calf"]
	var bt: int = _bone[side + " Thigh"]
	var bf: int = _bone[side + " Foot"]
	var prof := [[0.0, 0.037, 0.043, -0.004], [0.12, 0.037, 0.044, -0.004], [0.28, 0.041, 0.047, -0.008], [0.45, 0.05, 0.055, -0.014], [0.62, 0.056, 0.061, -0.018],
		[0.76, 0.056, 0.06, -0.014], [0.88, 0.052, 0.054, -0.004], [1.0, 0.054, 0.057, 0.004], [1.12, 0.056, 0.06, 0.002], [1.3, 0.066, 0.07, 0.0], [1.6, 0.074, 0.078, 0.0], [2.0, 0.084, 0.094, -0.006]]
	var top_k := 1.86 if (c.get("piernas", {}) as Dictionary).get("largo", false) else 1.6
	var slim := 0.92 if _sex == "f" else 1.0
	var sock: float = float((c.get("piernas", {}) as Dictionary).get("media", 0.0))
	var at := func(k: float, grow: float) -> Array:
		var a: Array = prof[0]
		var b: Array = prof[-1]
		for i in prof.size() - 1:
			if k >= float(prof[i][0]) and k <= float(prof[i + 1][0]):
				a = prof[i]; b = prof[i + 1]
				break
		var q := clampf((k - float(a[0])) / maxf(0.001, float(b[0]) - float(a[0])), 0, 1)
		var o := foot.lerp(knee, k) if k <= 1.0 else knee.lerp(hip, (k - 1.0))
		o.z += lerpf(a[3], b[3], q)
		var kt := smoothstep(0.86, 1.14, k)
		var kf := smoothstep(0.1, 0.0, k) * 0.6
		return [o, Vector3.RIGHT, Vector3.BACK, lerpf(a[1], b[1], q) * slim + grow, lerpf(a[2], b[2], q) * slim + grow, fposmod(1.0 - k * 0.55, 1.0), {bc: 1.0 - kt - kf, bt: kt, bf: kf}]
	var skin: Array = []
	for i in 17:
		skin.append(at.call(top_k * (1.0 - i / 16.0), 0.0))
	out.append_array(_loft(skin, 14, "piel"))
	if sock > 0.0:
		var top := sock / foot.distance_to(knee)
		var rows: Array = [at.call(top, 0.0)]
		for i in 8:
			rows.append(at.call(top * (1.0 - i / 7.0), 0.004 if i > 0 else 0.0045))
		var last: Array = (rows[-1] as Array).duplicate()
		last[0] = foot + Vector3(0, -0.06, 0.004)
		last[6] = {bf: 1.0}
		rows.append(last)
		out.append_array(_loft(rows, 14, "media", 0.0, 0.5))
	return out


# ---------------------------------------------------------------- contextura

## Engorda o afina cada zona alrededor de su hueso y ensancha hombros. Vale igual para piel y ropa: las prendas siguen calzando.
func _shape(t: Array[V], k: Dictionary) -> void:
	var one := [1.0]
	var zone := {"Pelvis": "cadera", "Spine": "cintura", "Spine1": "medio", "Spine2": "pecho", "Neck": "cuello", "Clavicle": "pecho",
		"UpperArm": "brazo", "Forearm": "antebrazo", "Hand": "mano", "Thigh": "muslo", "Calf": "pantorrilla"}
	var wide: float = float(k.get("hombros", 0.0))
	var hs: float = float(k.get("cabeza", 1.0))
	var head := _o("Head")
	for v in t:
		var p := v.p
		var add := Vector3.ZERO
		for b: int in v.w:
			var w: float = v.w[b]
			var nm := _names[b].trim_prefix("Bip01 ")
			var side := 0.0
			if nm.begins_with("L ") or nm.begins_with("R "):
				side = 1.0 if nm[0] == "L" else -1.0
				nm = nm.substr(2)
			if nm.begins_with("Finger"):
				add.x += side * wide * w
				continue
			var z: String = zone.get(nm, "")
			if z == "":                        # cabeza y cara
				if b != 0:
					add += (p - head) * (hs - 1.0) * w
				continue
			var s: Array = k.get(z, one)
			var o := _rest[b].origin
			if nm in ["Pelvis", "Spine", "Spine1", "Spine2", "Neck", "Clavicle"]:
				var dz := p.z - (-0.012)
				add += Vector3(p.x * (float(s[0]) - 1.0), 0, dz * (float(s[-1]) - 1.0)) * w
				if nm == "Clavicle":
					add.x += side * wide * smoothstep(0.06, 0.21, absf(p.x)) * w
			else:
				var ax := _rest[b].basis.x.normalized()
				var off := p - o
				var perp := off - ax * off.dot(ax)
				add += perp * (float(s[0]) - 1.0) * w
				if nm in ["UpperArm", "Forearm", "Hand"]:
					add.x += side * wide * w
		var belly: float = float(k.get("panza", 0.0))
		if belly > 0.0 and absf(p.x) < 0.2:
			add.z += belly * exp(-pow((p.y - 1.1) / 0.13, 2.0)) * smoothstep(-0.03, 0.08, p.z) * (1.0 - pow(p.x / 0.2, 2.0))
		v.p += add


func _puff(t: Array[V], by: float) -> void:
	for v in t:
		v.p += v.n * by


func _join(parts: Array) -> Array[V]:
	var out: Array[V] = []
	for q: Array in parts:
		out.append_array(q)
	return out


func _dup(t: Array[V]) -> Array[V]:
	var out: Array[V] = []
	for v in t:
		out.append(v.dup())
	return out


## La misma pieza del otro lado del cuerpo.
func _mirror(t: Array[V]) -> Array[V]:
	var out: Array[V] = []
	for i in range(0, t.size(), 3):
		for k: int in [0, 2, 1]:
			var v := t[i + k].dup()
			v.p.x = -v.p.x
			v.n.x = -v.n.x
			v.w = {}
			for b: int in t[i + k].w:
				var nm := _names[b]
				var other := nm.replace(" L ", " R ") if nm.contains(" L ") else nm.replace(" R ", " L ")
				v.w[_names.find(other)] = t[i + k].w[b]
			out.append(v)
	return out


## Pesos del vértice más cercano: lo que se agrega sigue a la ropa que tiene debajo.
func _near(src: Array[V], p: Vector3) -> Dictionary:
	var best := INF
	var w := {}
	for v in src:
		var d := v.p.distance_squared_to(p)
		if d < best:
			best = d; w = v.w
	return w


## Faja apoyada sobre una pieza: anillos entre dos alturas, a "grow" de la superficie. a0..a1 es el giro (0 = frente).
func _band(src: Array[V], ys: Array, grow: float, tile: String, a0 := -PI, a1 := PI, n := 28, zc := -0.01, lim := 0.3) -> Array[V]:
	var g: Array = []
	for j in ys.size():
		var row: Array[V] = []
		for i in n + 1:
			var a := lerpf(a0, a1, i / float(n))
			var d := Vector3(sin(a), 0, cos(a))
			var o := Vector3(0, ys[j], zc)
			var r := clampf(_ray(src, o, d), 0.03, lim)
			row.append(V.new(o + d * (r + grow), d, _tile_uv(tile, a / TAU + 0.5, j / maxf(1.0, ys.size() - 1.0)), {}))
		for v in row:
			v.w = _near(src, v.p)
		g.append(row)
	return _sheet(g)


func _sheet(g: Array) -> Array[V]:
	var out: Array[V] = []
	for j in g.size() - 1:
		for i in (g[j] as Array).size() - 1:
			_quad(out, g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i])
	return out


func _steps(a: float, b: float, n: int) -> Array:
	var out := []
	for i in n:
		out.append(lerpf(a, b, i / (n - 1.0)))
	return out


## Textura de tela suelta: u da la vuelta al cuerpo (frente = 0,5).
func _wrap(t: Array[V], tile: String, y0: float, y1: float) -> Array[V]:
	for i in range(0, t.size(), 3):
		var us: Array[float] = []
		for k in 3:
			us.append(atan2(t[i + k].p.x, t[i + k].p.z + 0.01) / TAU + 0.5)
		var wide: bool = us.max() - us.min() > 0.5
		for k in 3:
			t[i + k].uv = _tile_uv(tile, 0.99 if wide else us[k], (y1 - t[i + k].p.y) / (y1 - y0))
	return t


## Brazalete alrededor de un brazo (reloj, puño).
func _cuff(over: Array[V], o: Vector3, ax: Vector3, half: float, grow: float, bone: String, uv: Vector2) -> Array[V]:
	var x := ax.cross(Vector3.BACK).normalized()
	var z := x.cross(ax).normalized()
	var g: Array = []
	for q: Array in [[-half, 0.0], [-half, grow], [half, grow], [half, 0.0]]:
		var row: Array[V] = []
		for i in 13:
			var a := TAU * i / 12.0
			var d := x * sin(a) + z * cos(a)
			var c := o + ax * float(q[0])
			row.append(V.new(c + d * (clampf(_ray(over, c, d), 0.02, 0.075) + float(q[1])), d, uv, {_bone[bone]: 1.0}))
		g.append(row)
	return _sheet(g)


## Cordón a lo largo de unos puntos, con radio por punto.
func _cord(pts: Array, rad: Array, uv: Vector2, w: Dictionary, n := 6, flat := 1.0) -> Array[V]:
	var rings := []
	for i in pts.size():
		var t: Vector3 = (pts[mini(i + 1, pts.size() - 1)] - pts[maxi(i - 1, 0)]).normalized()
		var x := t.cross(Vector3.UP if absf(t.y) < 0.9 else Vector3.BACK).normalized()
		rings.append([pts[i], x, x.cross(t).normalized(), float(rad[i]), float(rad[i]) * flat, 0.5, w])
	var out := _loft(rings, n, "liso")
	for v in out:
		v.uv = uv
	return out


## Cuello de chomba o camisa: tira que sale del cuello y cae sobre los hombros.
func _collar(over: Array[V], open: float) -> Array[V]:
	var g: Array = []
	for q: Array in [[0.012, 0.004], [0.016, 0.012], [-0.034, 0.012]]:
		var row: Array[V] = []
		for i in 25:
			var a := lerpf(open, TAU - open, i / 24.0)
			var d := Vector3(sin(a), 0, cos(a))
			var y := lerpf(1.548, 1.487, pow(0.5 + 0.5 * cos(a), 1.6)) + float(q[0])
			var o := Vector3(0, y, -0.02)
			row.append(V.new(o + d * (clampf(_ray(over, o, d), 0.06, 0.15) + float(q[1])), d, _sw("cuello"), {_bone["Spine2"]: 0.8, _bone["Neck"]: 0.2}))
		g.append(row)
	var out := _sheet(g)
	out.append_array(_back(out, 0.003))
	return out


## Capucha caída sobre la espalda.
func _hood() -> Array[V]:
	var pts := []
	var rad := []
	for i in 19:
		var a := lerpf(0.35, TAU - 0.35, i / 18.0)
		var k := 0.5 - 0.5 * cos(a)            # 1 = nuca
		pts.append(Vector3(sin(a) * lerpf(0.075, 0.105, k), lerpf(1.455, 1.525, k), cos(a) * 0.085 - 0.035 - 0.02 * k))
		rad.append(lerpf(0.012, 0.036, k))
	return _cord(pts, rad, _sw("cuello"), {_bone["Spine2"]: 1.0}, 8, 1.15)


func _glasses(dark: bool) -> Array[V]:
	var out: Array[V] = []
	var w := {_bone["Head"]: 1.0}
	var e := _o("LEye")
	var ex := absf(e.x) + 0.002
	var z := e.z + (0.026 if _sex == "m" else 0.024)
	for s: float in [1.0, -1.0]:
		var ring := []
		var rad := []
		var c := Vector3(s * ex, e.y - 0.002, z)
		for i in 15:
			var a := TAU * i / 14.0
			ring.append(c + Vector3(sin(a) * 0.025, cos(a) * 0.019, -0.35 * absf(sin(a) * 0.025) * (1.0 if sin(a) * s > 0 else 0.2)))
			rad.append(0.0022)
		out.append_array(_cord(ring, rad, _sw("negro"), w, 4))
		if dark:
			for i in 14:
				_tri(out, V.new(c + Vector3(0, 0, 0.002), Vector3.BACK, _sw("lente"), w), V.new(ring[i], Vector3.BACK, _sw("lente"), w), V.new(ring[i + 1], Vector3.BACK, _sw("lente"), w))
		out.append_array(_cord([c + Vector3(s * 0.025, 0.006, -0.009), Vector3(s * 0.076, e.y + 0.006, z - 0.05), Vector3(s * 0.079, e.y + 0.002, z - 0.10)], [0.002, 0.002, 0.002], _sw("negro"), w, 4))
	out.append_array(_cord([Vector3(-ex + 0.024, e.y + 0.003, z), Vector3(0, e.y + 0.006, z + 0.003), Vector3(ex - 0.024, e.y + 0.003, z)], [0.002, 0.002, 0.002], _sw("negro"), w, 4))
	return out


func _tri(out: Array[V], a: V, b: V, c: V) -> void:
	var flip := (b.p - a.p).cross(c.p - a.p).dot(a.n + b.n + c.n) > 0.0
	for v: V in ([a, c, b] if flip else [a, b, c]):
		out.append(v.dup())


func _hoops(head: Array[V]) -> Array[V]:
	var out: Array[V] = []
	var e := _o("LEye")
	for s: float in [1.0, -1.0]:
		var from := Vector3(0, e.y - 0.05, e.z - 0.075)
		var c := from + Vector3(s * (clampf(_ray(head, from, Vector3(s, 0, 0)), 0.05, 0.085) + 0.003), -0.012, 0)
		var pts := []
		var rad := []
		for i in 11:
			pts.append(c + Vector3(0, cos(TAU * i / 10.0), sin(TAU * i / 10.0)) * 0.014)
			rad.append(0.0016)
		out.append_array(_cord(pts, rad, _sw("cadena"), {_bone["Head"]: 1.0}, 4))
	return out


## Suela gruesa que rodea el calzado.
func _platform(shoes: Array[V], h: float, uv: Vector2) -> Array[V]:
	var out: Array[V] = []
	for s: String in ["L", "R"]:
		var foot := _o(s + " Foot")
		var c := Vector3(foot.x, 0, foot.z + 0.05)
		var g: Array = [[], [], []]
		for i in 21:
			var a := TAU * i / 20.0
			var d := Vector3(sin(a), 0, cos(a))
			var r := 0.04
			for v in shoes:
				var q := Vector3(v.p.x - c.x, 0, v.p.z - c.z)
				if v.p.y < 0.07 and signf(v.p.x) == signf(foot.x) and q.normalized().dot(d) > 0.96:
					r = maxf(r, q.length())
			for j in 3:
				var p: Vector3 = c + d * (r + [0.009, 0.007, -0.01][j]) + Vector3.UP * [0.001, h, h + 0.004][j]
				var toe := smoothstep(0.07, 0.12, p.z - foot.z)
				g[j].append(V.new(p, d, uv, {_bone[s + " Foot"]: 1.0 - toe, _bone[s + " Toe0"]: toe}))
		out.append_array(_sheet(g))
	return out


## Melena: cae desde la nuca pegada a la cabeza y a la espalda, con puntas desparejas.
func _long_hair(over: Array[V], h: Dictionary) -> Array[V]:
	var e := _o("LEye")
	var y0 := e.y + 0.035
	var y1: float = float(h["melena"])
	var wave: float = float(h.get("onda", 0.0))
	var rows := 14
	var n := 26
	var g: Array = []
	for j in rows + 1:
		var row: Array[V] = []
		var k := j / float(rows)
		for i in n + 1:
			var u := i / float(n)
			var side := absf(2.0 * u - 1.0)
			var a := PI + (u - 0.5) * 2.0 * lerpf(1.95, 1.2, smoothstep(0.02, 0.24, k))
			var d := Vector3(sin(a), 0, cos(a))
			var y := lerpf(y0, y1 + 0.10 * side * side + 0.02 * absf(sin(i * 2.4)) , k)
			var o := Vector3(0, y, -0.05)
			var r := clampf(_ray(over, o, d), 0.07, 0.135 if y > 1.3 else 0.12)
			row.append(V.new(o + d * (r + lerpf(-0.003, 0.016, smoothstep(0.0, 0.3, k)) + wave * sin(k * 17.0 + i * 0.7) * smoothstep(0.25, 0.6, k)), d, _tile_uv("pelo", u, k), {}))
		g.append(row)
	for pass_i in 3:                       # el pelo no copia cada pliegue
		for j in range(1, rows + 1):
			for i in range(1, n):
				var v: V = g[j][i]
				var m: Vector3 = (g[j][i - 1].p + g[j][i + 1].p + g[j - 1][i].p + g[mini(j + 1, rows)][i].p) / 4.0
				var q := v.p.lerp(m, 0.5)
				if Vector2(q.x, q.z + 0.05).length() > Vector2(v.p.x, v.p.z + 0.05).length() - 0.004:
					v.p = Vector3(q.x, v.p.y, q.z)
	for row: Array in g:
		for v: V in row:
			var kh := smoothstep(1.40, 1.55, v.p.y)
			v.w = {_bone["Head"]: kh, _bone["Spine2"]: 1.0 - kh} if kh > 0.0 else {_bone["Spine2"]: 1.0}
	var out := _sheet(g)
	out.append_array(_back(out, 0.004))
	return out


func _bangs(head: Array[V], up := 0.075, wide := 0.95) -> Array[V]:
	var y := _o("LEye").y
	var out := _band(head, _steps(y + up, y + 0.022, 4), 0.006, "pelo", -wide, wide, 14, -0.03, 0.13)
	for v in out:
		v.w = {_bone["Head"]: 1.0}
	out.append_array(_back(out, 0.003))
	return out


## Pollera corta: arriba sigue a la cadera y abajo se reparte entre los muslos.
func _skirt(hips: Array[V], y0: float, y1: float) -> Array[V]:
	var g: Array = []
	var last: Array = []
	for j in 8:
		var k := j / 7.0
		var row: Array[V] = []
		var y := lerpf(y0, y1, k)
		for i in 33:
			var a := lerpf(-PI, PI, i / 32.0)
			var d := Vector3(sin(a), 0, cos(a))
			var o := Vector3(0, y, -0.015)
			var r := maxf(_ray(hips, o, d) + 0.016, lerpf(0.10, 0.125, k))
			if k > 0.35:
				r = maxf(r, float(last[i]) + 0.0025)      # no se mete entre las piernas
			if j == 0:
				last.append(r)
			last[i] = r
			var leg := smoothstep(0.35, 1.0, k) * 0.75
			var lf := smoothstep(-0.07, 0.07, d.x * r)
			row.append(V.new(o + d * r, d, _tile_uv("tela2", a / TAU + 0.5, k), {_bone["Pelvis"]: 1.0 - leg, _bone["L Thigh"]: leg * lf, _bone["R Thigh"]: leg * (1.0 - lf)}))
		g.append(row)
	var out := _sheet(g)
	out.append_array(_back(out, 0.003))
	return out


func _bag() -> Array[V]:
	var w := {_bone["Spine2"]: 0.6, _bone["Spine1"]: 0.4}
	var o := Vector3(0.185, 1.15, -0.035)
	var rings := []
	for q: Array in [[0.055, 0.004, 0.06], [0.05, 0.016, 0.085], [0.0, 0.024, 0.1], [-0.05, 0.026, 0.1], [-0.065, 0.02, 0.085], [-0.068, 0.002, 0.03]]:
		rings.append([o + Vector3.UP * float(q[0]), Vector3.RIGHT, Vector3.BACK, q[1], q[2], 0.5, w])
	var out := _loft(rings, 12, "liso")
	for v in out:
		v.uv = _sw("metal")
	out.append_array(_cord([o + Vector3(0, 0.045, 0.06), Vector3(0.165, 1.32, 0.045), Vector3(0.15, 1.435, -0.02), Vector3(0.15, 1.44, -0.07), Vector3(0.165, 1.32, -0.12), o + Vector3(0, 0.045, -0.06)], [0.005, 0.005, 0.005, 0.005, 0.005, 0.005], _sw("metal"), w, 5))
	return out


## Parte de arriba femenina: cuerpo de f003 más una prenda ajustada recortada según el escote.
func _top_f(c: Dictionary) -> Dictionary:
	var top: Dictionary = c["top"]
	var skin := _to_tile(_piece("f003", "brazos"), "torso")
	var tunic := _piece("f003", "remera")
	if top.get("sin_nudo", false):           # el vestido original trae un nudo a la derecha: se copia la otra mitad
		var low := _cut(_cut(tunic, 1.06, false), 0.0, true, Vector3.RIGHT)
		tunic = _join([_cut(tunic, 1.06), low, _mirror(low)])
	var y0: float = float(top["desde"])
	if c.has("cintura"):                     # va adentro del pantalón
		y0 = maxf(y0, float(c["cintura"][1]) - 0.022)
	elif c.has("pollera"):
		y0 = maxf(y0, float(c["pollera"][0]) - 0.03)
	var out := _wrap(_cut(tunic, y0), "tela", y0, 1.46)
	var chest: Array[V] = []                 # tronco y brazo hasta el codo, sin manos
	for i in range(0, skin.size(), 3):
		if skin[i].p.y > 1.15:
			chest.append_array([skin[i], skin[i + 1], skin[i + 2]])
	var X := Vector3.RIGHT
	var shell: Array[V] = []
	var neck: float = float(top.get("cuello", 1.36))
	match String(top["escote"]):
		"musculosa":
			shell = _join([_cut(_cut(chest, 0.062, true, X), 0.118, false, X), _cut(_cut(chest, -0.062, false, X), -0.118, true, X),
				_cut(_cut(_cut(chest, 0.0621, false, X), -0.0621, true, X), neck, false)])
		"un_hombro":
			shell = _cut(_cut(_cut(chest, 0.118, false, X), -0.13, true, X), 1.312, false, Vector3(-0.62, 1.0, 0))
		"breteles":
			shell = _join([_cut(_cut(chest, 0.082, true, X), 0.096, false, X), _cut(_cut(chest, -0.082, false, X), -0.096, true, X)])
		"cuadrado", "remera":
			var w := 0.082 if top["escote"] == "cuadrado" else 0.068
			var len: float = float(top.get("manga", 0.285))
			shell = _join([_cut(_cut(chest, w, true, X), len, false, X), _cut(_cut(chest, -w, false, X), -len, true, X),
				_cut(_cut(_cut(_cut(chest, w, false, X), -w, true, X), 0.0, true, Vector3.BACK), neck, false),
				_cut(_cut(_cut(_cut(chest, w, false, X), -w, true, X), 0.0, false, Vector3.BACK), 1.425, false)])
	shell = _dup(shell)
	var edge := {}                           # donde la piel toca la prenda, el borde queda pegado
	for v in tunic:
		edge[Vector3i((v.p * 250.0).round())] = true
	for v in shell:
		v.p += v.n * (0.0002 if edge.has(Vector3i((v.p * 250.0).round())) else 0.004)
	for v in shell:                          # manga un poco suelta
		v.p += v.n * float(top.get("suelta", 0.0)) * smoothstep(0.15, 0.27, absf(v.p.x))
	_wrap(shell, "tela", y0, 1.46)
	if top.has("puno"):                      # borde de la manga de otro color
		var len: float = float(top.get("manga", 0.285))
		var rim := _join([_cut(shell, len - 0.016, true, X), _cut(shell, -len + 0.016, false, X)])
		_puff(rim, 0.002)
		for v in rim:
			v.uv = _pal(int(top["puno"]))
		shell = _join([shell, rim])
	out.append_array(shell)
	_puff(out, float(top.get("holgura", 0.0)))
	return {"piel": skin, "prenda": out, "tunica": tunic}


## Color liso propio de la ficha ("paleta", hasta 8): usa el cuadro de la gorra, así que no va junto con una gorra.
func _pal(i: int) -> Vector2:
	return _tile_uv("gorra", (i + 0.5) / 8.0, 0.5)


## Bola achatada (rodete, rulo, moño); con uv fijo sale lisa, si no toma los mechones del pelo.
func _blob(o: Vector3, r: Vector3, w: Dictionary, uv := Vector2(-1, -1), n := 8, rows := 5, lumps := 0.0) -> Array[V]:
	var g: Array = []
	for j in rows + 1:
		var row: Array[V] = []
		var el := lerpf(PI / 2, -PI / 2, j / float(rows))
		for i in n + 1:
			var a := TAU * i / n
			var d := Vector3(sin(a) * cos(el), sin(el), cos(a) * cos(el))
			var k := 1.0 + lumps * sin(a * 3.0 + el * 5.0)
			row.append(V.new(o + d * r * k, (d / r).normalized(), uv if uv.x >= 0.0 else _tile_uv("pelo", fposmod(i / float(n) + o.x * 7.0 + o.z * 5.0, 1.0), j / float(rows)), w))
		g.append(row)
	return _sheet(g)


## Rulos: motas de pelo sobre el cráneo, por encima del nacimiento del pelo.
func _curls(size: float) -> Array[V]:
	var out: Array[V] = []
	var w := {_bone["Head"]: 1.0}
	for i in 150:
		var y := 1.0 - 2.0 * (i + 0.5) / 150.0
		var a := i * 2.39996
		var d := Vector3(sin(a) * sqrt(1.0 - y * y), y, cos(a) * sqrt(1.0 - y * y))
		if y < lerpf(-0.42, 0.62, smoothstep(-0.25, 0.75, d.z)):
			continue
		var k := (0.021 + 0.005 * sin(i * 5.3)) * lerpf(0.7, 1.0, size)
		out.append_array(_blob(SKULL + d * (_skull_r(d) + (0.012 + 0.006 * sin(i * 3.1)) * size), Vector3(k, k * 0.85, k), w, Vector2(-1, -1), 6, 4))
	return out


func _head_c() -> Vector3:
	var e := _o("LEye")
	return Vector3(0, e.y + 0.035, e.z - 0.095)


## Rodete alto, medio deshecho, con dos mechones al costado de la cara.
func _bun(head: Array[V]) -> Array[V]:
	var w := {_bone["Head"]: 1.0}
	var c := _head_c()
	var d := Vector3(0, 0.75, -0.66).normalized()
	var o := c + d * (_ray(head, c, d) + 0.028)
	var out := _blob(o, Vector3(0.058, 0.044, 0.052), w, Vector2(-1, -1), 12, 7, 0.09)
	for i in 5:
		var a := TAU * i / 5.0
		out.append_array(_blob(o + Vector3(sin(a) * 0.034, 0.012 * cos(a * 2.0), cos(a) * 0.03), Vector3(0.03, 0.026, 0.028), w, Vector2(-1, -1), 7, 5, 0.1))
	return _join([out, _locks(head)])


func _locks(head: Array[V]) -> Array[V]:
	var out: Array[V] = []
	var e := _o("LEye")
	for s: float in [1.0, -1.0]:
		var pts := []
		for i in 7:
			var y := lerpf(e.y + 0.055, e.y - 0.13, i / 6.0)
			var from := Vector3(0, maxf(y, e.y - 0.07), e.z - 0.045)
			pts.append(Vector3(s * (clampf(_ray(head, from, Vector3(s, 0, 0)), 0.05, 0.078) + 0.004), y, from.z + 0.006 * sin(i * 1.4)))
		out.append_array(_cord(pts, [0.004, 0.007, 0.008, 0.008, 0.007, 0.005, 0.001], _tile_uv("pelo", 0.4, 0.85), {_bone["Head"]: 1.0}, 5))
	return out


## Cola corta atada atrás, con las puntas abiertas.
func _tail(head: Array[V]) -> Array[V]:
	var w := {_bone["Head"]: 1.0}
	var c := _head_c()
	var d := Vector3(0, 0.12, -1).normalized()
	var o := c + d * (_ray(head, c, d) - 0.004)
	var out := _blob(o + d * 0.008, Vector3(0.02, 0.02, 0.018), w)
	for i in 13:
		var a := i * 2.4
		var f := Vector3(sin(a) * 0.045, cos(a) * 0.045 - 0.05, -0.075 - 0.012 * (i % 3))
		out.append_array(_cord([o, o + Vector3(f.x * 0.4, 0.02 + f.y * 0.2, f.z * 0.5), o + f, o + f + Vector3(f.x * 0.3, -0.045, -0.004)], [0.012, 0.014, 0.01, 0.001], _tile_uv("pelo", 0.08 * i, 0.55 + 0.03 * i), w, 5))
	return _join([out, _locks(head)])


## Trenzas largas de colores que salen de una cola alta al costado; colores = lugares de la paleta.
func _braids(over: Array[V], cols: Array) -> Array[V]:
	var out: Array[V] = []
	var c := _head_c()
	var d := Vector3(0.3, 0.72, -0.62).normalized()
	var o := c + d * (_ray(over, c, d) + 0.008)
	for i in 14:
		var x := lerpf(-0.03, 0.125, (i * 5 % 14) / 13.0)
		var pts := []
		var rad := []
		var end := 0.98 + 0.05 * sin(i * 2.1)
		for j in 21:
			var k := j / 20.0
			var y := lerpf(o.y, end, k)
			var q := smoothstep(0.0, 0.2, k)
			var from := Vector3(lerpf(o.x, x, q), y, -0.03)
			var z := -(clampf(_ray(over, from, Vector3(0, 0, -1)), 0.075, 0.17) + 0.03 + 0.012 + 0.009 * (i % 2))
			if j > 0:
				z = minf(z, (pts[-1] as Vector3).z + 0.012)
			pts.append(Vector3(from.x, y + 0.03 * sin(PI * minf(1.0, k * 6.0)), lerpf(o.z, z, smoothstep(0.0, 0.12, k))))
			rad.append((0.0085 if j % 2 else 0.0062) * (1.0 if j < 20 else 0.3))
		out.append_array(_cord(pts, rad, _pal(int(cols[i % cols.size()])), {_bone["Head"]: 1.0}, 5))
	for v in out:
		var kh := smoothstep(1.40, 1.55, v.p.y)
		v.w = {_bone["Head"]: kh, _bone["Spine2"]: 1.0 - kh} if kh > 0.0 else {_bone["Spine2"]: 1.0}
	return out


## Moño y coronita sobre la cabeza.
func _bow(head: Array[V], col: int) -> Array[V]:
	var w := {_bone["Head"]: 1.0}
	var c := _head_c()
	var d := Vector3(0.12, 0.9, 0.3).normalized()
	var o := c + d * (_ray(head, c, d) + 0.014)
	var out := _blob(o, Vector3(0.016, 0.016, 0.016), w, _pal(col))
	for s: float in [1.0, -1.0]:
		out.append_array(_blob(o + Vector3(s * 0.04, 0.0, 0), Vector3(0.036, 0.019, 0.016), w, _pal(col), 8, 5, 0.08))
	d = Vector3(0.34, 0.86, -0.35).normalized()
	o = c + d * (_ray(head, c, d) + 0.004)
	for i in 6:
		var a := TAU * i / 6.0
		var p := o + Vector3(sin(a), 0, cos(a)) * 0.022
		out.append_array(_cord([p, p + Vector3.UP * 0.018, p + Vector3(sin(a) * 0.006, 0.042, cos(a) * 0.006)], [0.012, 0.011, 0.001], _pal(col), w, 5))
	return out


## Ojota: pie desnudo (la horma de la zapatilla en color piel), suela y dos tiras.
func _sandals(shoes: Array[V], col: int) -> Array[V]:
	var out: Array[V] = []
	for v in _to_tile(shoes, "piel"):
		out.append(v)
	for q: Array in [[0.035, 0.07], [0.085, 0.115]]:
		for s: String in ["L", "R"]:
			var z := _o(s + " Foot").z
			var bit := _cut(_cut(_cut(_cut(shoes, z + float(q[0]), true, Vector3.BACK), z + float(q[1]), false, Vector3.BACK), 0.0, true, Vector3.RIGHT if s == "L" else Vector3.LEFT), 0.012)
			_puff(bit, 0.005)
			for v in bit:
				v.uv = _pal(col)
			out.append_array(bit)
	out.append_array(_platform(shoes, 0.02, _pal(col)))
	return out


# ---------------------------------------------------------------- armado

func _pants(c: Dictionary, all: Array[V]) -> Array[V]:
	var low: Dictionary = c["abajo"]
	var pants := _to_tile(_piece(low["de"], "abajo"), "abajo", LOW_F if String(low["de"])[0] == "f" else LOW)
	var loose: float = float(low.get("holgura", 0.0))
	for v in pants:
		var q := smoothstep(0.98, 0.7, v.p.y)
		v.p += Vector3(v.n.x, 0, v.n.z) * loose * q
	var hip := _o("L Thigh").y
	var knee := _o("L Calf").y
	var ankle := _o("L Foot").y
	if low.has("corto"):
		var end: float = float(low["corto"])
		pants = _cut(pants, end)
		for v in pants:
			var s := "L" if v.p.x > 0 else "R"
			var o := _o(s + " Thigh").lerp(_o(s + " Calf"), clampf((hip - v.p.y) / (hip - knee), 0, 1))
			var out := Vector3(v.p.x - o.x, 0, v.p.z - o.z)
			v.p += out.normalized() * float(low.get("vuelo", 0.0)) * smoothstep(0.8, minf(end, 0.79), v.p.y)
			if low.get("flecos", false) and v.p.y < end + 0.003:
				v.p.y -= 0.018 * absf(sin(v.p.x * 190.0 + v.p.z * 230.0))
			for b: int in v.w.keys():          # la tela del ruedo sigue al muslo, no a la pantorrilla
				if _names[b].ends_with("Calf"):
					var w: Dictionary = v.w.duplicate()
					w[_bone[s + " Thigh"]] = float(w.get(_bone[s + " Thigh"], 0.0)) + float(w[b]) * 0.55
					w[b] = float(w[b]) * 0.45
					v.w = w
	elif low.has("ruedo"):                      # caída ancha sobre la zapatilla
		for v in pants:
			var s := "L" if v.p.x > 0 else "R"
			var o := _o(s + " Calf").lerp(_o(s + " Foot"), clampf((knee - v.p.y) / (knee - ankle), 0, 1))
			var k := smoothstep(0.5, 0.05, v.p.y)
			if low.get("fruncido", false):
				k = smoothstep(0.5, 0.17, v.p.y) - 1.25 * smoothstep(0.15, 0.06, v.p.y)
			v.p += Vector3(v.p.x - o.x, 0, v.p.z - o.z).normalized() * float(low["ruedo"]) * k
			if _sex == "f":                    # no se cruzan entre sí
				v.p.x = maxf(v.p.x, 0.004) if s == "L" else minf(v.p.x, -0.004)
	var pocket: Array[V] = []
	if low.get("cargo", false):
		for s: float in [1.0, -1.0]:
			for q: Array in [[0.50, 0.655, 0.011], [0.64, 0.70, 0.017]]:       # bolsillo y tapa
				var bit := _cut(_cut(_cut(_cut(_cut(pants, q[0]), q[1], false), -0.075, true, Vector3.BACK), 0.085, false, Vector3.BACK), 0.15, true, Vector3.RIGHT * s)
				_puff(bit, q[2])
				pocket.append_array(bit)
				pocket.append_array(_back(bit, 0.002))
	if low.has("corto"):
		pants.append_array(_back(_cut(pants, float(low["corto"]) + 0.19, false), 0.004))
	pants.append_array(pocket)
	return pants


func _build(id: String, c: Dictionary) -> void:
	var low: Dictionary = c["abajo"]
	var fem := _sex == "f"
	var all: Array[V] = []
	var pants := _pants(c, all)
	var bare: bool = low.has("corto") or low.get("nada", false)
	if bare:
		for s: String in ["L", "R"]:
			all.append_array(_leg(s, c))
	var shoes := _to_tile(_piece((c["calzado"] as Dictionary)["de"], "calzado"), "calzado", SHOE)
	if fem:
		for v in shoes:                       # horma más chica
			var f := _o(("L" if v.p.x > 0 else "R") + " Foot")
			v.p = Vector3(f.x + (v.p.x - f.x) * 0.9, v.p.y, f.z + (v.p.z - f.z) * 0.9)
	if bare:
		shoes = _cut(shoes, 0.13, false)
	all.append_array(_sandals(shoes, int(c["ojotas"])) if c.has("ojotas") else shoes)
	if c.has("borcegos"):
		for s: String in ["L", "R"]:
			var f := _o(s + " Foot")
			var kn := _o(s + " Calf")
			var rings := []
			for q: Array in [[float(c["borcegos"]), 0.049], [float(c["borcegos"]), 0.056], [0.2, 0.052], [0.12, 0.05], [0.07, 0.053], [0.04, 0.05]]:
				var o := f.lerp(kn, (float(q[0]) - f.y) / (kn.y - f.y))
				rings.append([Vector3(o.x, q[0], o.z), Vector3.RIGHT, Vector3.BACK, float(q[1]) * 0.94, float(q[1]) * 1.12, 0.5, {_bone[s + " Calf"]: smoothstep(0.08, 0.16, q[0]), _bone[s + " Foot"]: 1.0 - smoothstep(0.08, 0.16, q[0])}])
			all.append_array(_flat(_loft(rings, 14, "liso"), "negro"))
		all.append_array(_platform(shoes, 0.045, _sw("negro")))
	elif c.get("plataforma", false):
		all.append_array(_platform(shoes, 0.05, _tile_uv("calzado", 0.5, 0.35)))
	var raw: Array[V] = _avatar(c["cabeza"])["head"]
	if (c.get("pelo", {}) as Dictionary).get("sin_cola", false):
		var keep: Array[V] = []
		for i in range(0, raw.size(), 3):
			if not (raw[i].uv.y > 0.66 and raw[i].uv.x > 0.6):
				keep.append_array([raw[i], raw[i + 1], raw[i + 2]])
		raw = keep
	if (c.get("pelo", {}) as Dictionary).get("sin_colitas", false):   # f001: fuera las dos colitas
		var keep: Array[V] = []
		var e := _o("LEye")
		for i in range(0, raw.size(), 3):
			var m := (raw[i].p + raw[i + 1].p + raw[i + 2].p) / 3.0
			if not (absf(m.x) > 0.081 and m.z < e.z - 0.09 and m.y > 1.47) and not (m.z < e.z - 0.185 and m.y < e.y - 0.05):
				keep.append_array([raw[i], raw[i + 1], raw[i + 2]])
		raw = keep
	var head := _copy(raw, "cabeza")
	if fem and c["cabeza"] != "f003":          # las otras cabezas traen el pecho recortado por la camisa: se usa el de f003
		var chest: Array[V] = []
		for v: V in _avatar("f003")["head"]:
			chest.append(v.dup())
		var fill: Array[V] = []
		for i in range(0, chest.size(), 3):
			var q := (chest[i].uv + chest[i + 1].uv + chest[i + 2].uv) / 3.0
			if chest[i].p.y < 1.5 and q.y > 0.5 and q.y < 0.612 + 0.52 * minf(q.x, 1.0 - q.x):
				fill.append_array([chest[i], chest[i + 1], chest[i + 2]])
		var tail: Array[V] = []
		for i in range(0, head.size(), 3):
			if head[i].p.y < 1.478 and head[i].p.z < -0.125 and not (c.get("pelo", {}) as Dictionary).get("sin_colitas", false):
				tail.append_array([head[i], head[i + 1], head[i + 2]])
		head = _join([_cut(head, 1.478), tail, _to_tile(fill, "piel")])
	if c.has("gorra") or (c.get("pelo", {}) as Dictionary).has("rapado"):
		_hair(head, c)
	var face: Dictionary = c.get("cara", {})
	for v in head:
		var jaw := smoothstep(1.66, 1.58, v.p.y) * smoothstep(1.5, 1.56, v.p.y)
		v.p.x *= lerpf(float(face.get("ancho", 1.0)), float(face.get("mandibula", 1.0)), jaw) if v.p.y > 1.52 else 1.0
	all.append_array(head)

	if fem:
		var t := _top_f(c)
		all.append_array(t["piel"])
		all.append_array(t["prenda"])
		var body := _join([t["tunica"], _piece("f001", "abajo")])
		if c.has("panza_aire"):
			var b := _band(t["tunica"], _steps(float((c["top"] as Dictionary)["desde"]) + 0.03, (float(c["cintura"][1]) if c.has("cintura") else 0.94) - 0.022, 7), -0.006, "piel", -PI, PI, 28, -0.01, 0.145)
			all.append_array(b)
		if c.has("cintura"):
			var y: Array = c["cintura"]
			all.append_array(_band(_join([pants, _cut(t["tunica"], 0.93)]), _steps(y[1], y[0], 3), 0.009, "tela2" if c.has("tela2") else "tela", -PI, PI, 28, -0.01, 0.18))
		if c.has("pollera"):
			var hips := _cut(body, 0.6)
			var sk := _skirt(hips, c["pollera"][0], c["pollera"][1])
			all.append_array(sk)
			if c.get("cinturon", false):
				var y: float = float(c["pollera"][0])
				all.append_array(_flat(_band(sk, _steps(y - 0.002, y - 0.036, 2), 0.004, "liso"), "negro"))
				all.append_array(_flat(_band(sk, _steps(y - 0.004, y - 0.034, 2), 0.008, "liso", -0.14, 0.14, 4), "cadena"))
		var h: Dictionary = c.get("pelo", {})
		if h.has("melena"):
			all.append_array(_long_hair(_join([head, t["tunica"], _cut(_cut(t["piel"], 0.16, false, Vector3.RIGHT), -0.16, true, Vector3.RIGHT)]), h))
		if h.get("flequillo", false):
			all.append_array(_bangs(head, float(h.get("flequillo_alto", 0.075)), float(h.get("flequillo_ancho", 0.95))))
		if h.get("rodete", false):
			all.append_array(_bun(head))
		if h.get("cola", false):
			all.append_array(_tail(head))
		if h.has("trenzas"):
			all.append_array(_braids(_join([head, t["tunica"], _cut(_cut(t["piel"], 0.16, false, Vector3.RIGHT), -0.16, true, Vector3.RIGHT)]), h["trenzas"]))
		if h.has("mono"):
			all.append_array(_bow(head, int(h["mono"])))
		if c.has("elastico"):                  # elástico que asoma por arriba del pantalón
			var y: float = float(c["cintura"][1])
			all.append_array(_flat(_band(_join([pants, _cut(t["tunica"], 0.93)]), _steps(y + 0.016, y - 0.012, 2), 0.004, "liso", -PI, PI, 28, -0.01, 0.18), "negro"))
		if c.get("aros", false):
			all.append_array(_hoops(head))
		if c.has("cartera"):
			all.append_array(_bag())
	else:
		_top_m(c, all)
	if not low.get("nada", false):
		all.append_array(pants)
	if c.has("gorra"):
		all.append_array(_cap(c["gorra"]))
	if c.has("anteojos"):
		all.append_array(_glasses(not c["anteojos"] is String))
	if (c.get("pelo", {}) as Dictionary).has("rulos"):
		all.append_array(_curls(float(c["pelo"]["rulos"])))
	for s: String in c.get("pulseras", []):
		var ax := (_o(s + " Hand") - _o(s + " Forearm")).normalized()
		var arm: Array[V] = []
		for i in range(0, all.size(), 3):
			if absf(all[i].p.x) > 0.25:
				arm.append_array([all[i], all[i + 1], all[i + 2]])
		all.append_array(_cuff(arm, _o(s + " Hand") - ax * 0.035, ax, 0.005, 0.003, s + " Forearm", _sw("cadena")))
	if c.get("reloj", false):
		var ax := (_o("L Hand") - _o("L Forearm")).normalized()
		var arm: Array[V] = []
		for i in range(0, all.size(), 3):
			if absf(all[i].p.x) > 0.25:
				arm.append_array([all[i], all[i + 1], all[i + 2]])
		all.append_array(_cuff(arm, _o("L Hand") - ax * 0.03, ax, 0.011, 0.005, "L Forearm", _sw("cadena" if c["reloj"] is String else "negro")))
	_shape(all, c.get("contextura", {}))
	if c.has("cadena"):
		var over: Array[V] = []
		for i in range(0, all.size(), 3):
			if all[i].p.y > 1.38 and all[i].p.y < 1.62 and absf(all[i].p.x) < 0.2:
				over.append_array([all[i], all[i + 1], all[i + 2]])
		all.append_array(_chain(over))
	_save(id, c, all)


## Parte de arriba masculina: prenda, capa de abajo, brazos y cuello.
func _top_m(c: Dictionary, all: Array[V]) -> void:
	var top: Dictionary = c["torso"]
	var X := Vector3.RIGHT
	var shirt := _to_tile(_piece(top["de"], "remera"), "torso")
	var hem := INF
	for v in shirt:
		hem = minf(hem, v.p.y)
	_puff(shirt, float(top.get("holgura", 0.0)))
	for v in shirt:
		var arm := absf(v.p.x) > 0.2 and v.p.y > 1.1
		if arm:                                # manga más larga y ancha, a lo largo del brazo
			var s := "L" if v.p.x > 0 else "R"
			var ax := (_o(s + " Forearm") - _o(s + " UpperArm")).normalized()
			var u := (v.p - _o(s + " UpperArm")).dot(ax) / 0.2
			v.p += ax * float(top.get("manga", 0.0)) * clampf(u, 0.0, 1.0)
		elif v.p.y < 1.2:
			v.p.y -= float(top.get("largo", 0.0)) * (1.2 - v.p.y) / (1.2 - hem)
	if top.get("abierta", false):              # camisa sin abrochar
		var back := _cut(_cut(_cut(shirt, 0.055, false, X), -0.055, true, X), 0.0, false, Vector3.BACK)
		shirt = _join([_cut(shirt, 0.055, true, X), _cut(shirt, -0.055, false, X), back])
		shirt.append_array(_back(shirt, 0.004))
	var arms := _to_tile(_piece(top["de"], "brazos"), "torso")
	if top.has("arremangada"):
		var under := _to_tile(_piece((c["debajo"] as Dictionary)["de"], "brazos"), "debajo")
		for s: String in ["L", "R"]:
			var ax := (_o(s + " Hand") - _o(s + " Forearm")).normalized()
			var end := _o(s + " Forearm") + ax * 0.26 * float(top["arremangada"])
			var side := X if s == "L" else -X
			var mine := _cut(shirt, 0.0, true, side)
			var rest := _cut(shirt, 0.0, false, side)
			var sleeve: Array[V] = []
			for i in range(0, mine.size(), 3):  # sólo se corta la manga
				var far := absf(mine[i].p.x) > 0.24 and (mine[i].p.y > 1.0 or absf(mine[i].p.x) > 0.3)
				(sleeve if far else rest).append_array([mine[i], mine[i + 1], mine[i + 2]])
			sleeve = _cut(sleeve, end.dot(ax), false, ax)
			shirt = _join([rest, sleeve])
			all.append_array(_cuff(sleeve, end - ax * 0.022, ax, 0.02, 0.006, s + " Forearm", _sw("cuello")))
		arms = under
	elif c.has("debajo"):
		var d: Dictionary = c["debajo"]
		var under := _to_tile(_piece(d["de"], "remera"), "debajo")
		if d.get("solo_mangas", false):         # buzo que asoma por la manga de la camiseta
			var keep: Array[V] = []
			for i in range(0, under.size(), 3):
				if absf(under[i].p.x) > 0.25 and under[i].p.y > 1.0:
					keep.append_array([under[i], under[i + 1], under[i + 2]])
			under = keep
			arms = _to_tile(_piece(d["de"], "brazos"), "debajo")
		_puff(under, float(d.get("holgura", 0.002)))
		all.append_array(under)
	if c.has("cinto"):                         # remera adentro del pantalón, con cinturón
		shirt = _cut(shirt, 0.925)
		var belt := _band(_join([shirt, _cut(_piece((c["abajo"] as Dictionary)["de"], "abajo"), 0.86)]), _steps(0.957, 0.912, 3), 0.007, "liso", -PI, PI, 32, -0.01, 0.2)
		for v in belt:
			v.uv = _pal(int(c["cinto"]))
		all.append_array(belt)
		all.append_array(_flat(_band(belt, _steps(0.955, 0.914, 2), 0.004, "liso", -0.13, 0.13, 4), "cadena"))
	if c.get("cuello_piel", false):            # algunas cabezas dejan un hueco entre el cuello y la remera
		var nk := _o("Neck")
		var rings := []
		for q: Array in [[1.56, 0.050, -0.004], [1.52, 0.056, -0.012], [1.47, 0.072, -0.02], [1.43, 0.085, -0.02]]:
			rings.append([Vector3(0, q[0], nk.z + 0.012 + float(q[2])), Vector3.RIGHT, Vector3.BACK, q[1], q[1], (1.56 - float(q[0])) * 4.0, {_bone["Neck"]: 0.6, _bone["Spine2"]: 0.4}])
		all.append_array(_loft(rings, 14, "piel"))
	all.append_array(arms)
	all.append_array(shirt)
	if c.get("bolsillo", false):
		var bit := _cut(_cut(_cut(_cut(_cut(shirt, 1.0), 1.15, false), 0.13, false, X), -0.13, true, X), 0.03, true, Vector3.BACK)
		_puff(bit, 0.009)
		all.append_array(bit)
		all.append_array(_back(bit, 0.003))
	if c.get("solapa", false):
		all.append_array(_collar(_join([all]), 0.75 if top.get("abierta", false) else 0.3))
	if c.get("capucha", false):
		all.append_array(_hood())


func _copy(t: Array, tile: String) -> Array[V]:
	var out: Array[V] = []
	for v: V in t:
		out.append(v.dup())
	return _to_tile(out, tile)


func _arrays(t: Array[V]) -> Array:
	var P := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array()
	var B := PackedInt32Array(); var W := PackedFloat32Array(); var I := PackedInt32Array()
	var seen := {}
	for v in t:
		var key := [v.p.snapped(Vector3.ONE * 0.0002), v.uv.snapped(Vector2.ONE * 0.0003), v.n.snapped(Vector3.ONE * 0.1)]
		if not seen.has(key):
			seen[key] = P.size()
			P.append(v.p); N.append(v.n); U.append(v.uv)
			var bs := v.w.keys()
			bs.sort_custom(func(a: int, b: int) -> bool: return v.w[a] > v.w[b])
			var sum := 0.0
			for q in 4:
				sum += float(v.w[bs[q]]) if q < bs.size() else 0.0
			for q in 4:
				B.append(bs[q] if q < bs.size() else 0)
				W.append(float(v.w[bs[q]]) / sum if q < bs.size() else 0.0)
		I.append(seen[key])
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_TEX_UV] = U
	a[Mesh.ARRAY_BONES] = B; a[Mesh.ARRAY_WEIGHTS] = W; a[Mesh.ARRAY_INDEX] = I
	return a


func _material(file: String, cards: bool) -> StandardMaterial3D:
	var im := Image.load_from_file(file)
	im.generate_mipmaps()
	im.compress(Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_SRGB)
	var m := StandardMaterial3D.new()
	m.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
	m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	m.albedo_texture = ImageTexture.create_from_image(im)
	if cards:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		m.alpha_scissor_threshold = 0.4
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


func _save(id: String, c: Dictionary, t: Array[V]) -> void:
	var im := ImporterMesh.new()
	var arr := _arrays(t)
	im.add_surface(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, _material("%s/%s.png" % [_atl, id], false), "cuerpo")
	var hair := 0
	if (c.get("pelo", {}) as Dictionary).get("tarjetas", false):
		var h: Array[V] = []
		var src: Array = _avatar(c["cabeza"])["opacity"]
		for i in range(0, src.size(), 3):      # bajo la gorra no hacen falta
			var tri: Array[V] = [src[i].dup(), src[i + 1].dup(), src[i + 2].dup()]
			var keep := true
			for v in tri:
				var o := v.p - SKULL
				if c.has("gorra") and o.y > _rim(Vector3(o.x, 0, o.z).normalized()) - 0.004:
					keep = false
			if keep:
				h.append_array(tri)
		_shape(h, c.get("contextura", {}))
		hair = h.size() / 3
		if hair:
			im.add_surface(Mesh.PRIMITIVE_TRIANGLES, _arrays(h), [], {}, _material("%s/%s_pelo.png" % [_atl, id], true), "pelo")
	im.generate_lods(25.0, 60.0, [])

	var wide: float = float((c.get("contextura", {}) as Dictionary).get("hombros", 0.0))
	var rest: Array[Transform3D] = _rest.duplicate()
	for i in rest.size():
		var nm := _names[i].trim_prefix("Bip01 ")
		if nm.length() > 2 and nm[1] == " " and not nm.ends_with("Clavicle") and not (nm.ends_with("Thigh") or nm.ends_with("Calf") or nm.ends_with("Foot") or nm.ends_with("Toe0")):
			rest[i].origin.x += wide * (1.0 if nm[0] == "L" else -1.0)
	var out := Skeleton3D.new()
	out.name = "Esqueleto"
	var skin := Skin.new()
	for i in _names.size():
		out.add_bone(_names[i])
	for i in _names.size():
		out.set_bone_parent(i, _parent[i])
		out.set_bone_rest(i, rest[i] if _parent[i] < 0 else rest[_parent[i]].affine_inverse() * rest[i])
		skin.add_bind(i, rest[i].affine_inverse())
	out.reset_bone_poses()
	var body := MeshInstance3D.new()
	body.name = "Cuerpo"
	body.mesh = im.get_mesh()
	body.skin = skin
	out.add_child(body)
	body.owner = out
	body.skeleton = NodePath("..")
	var tall := 0.0
	for p: Vector3 in arr[Mesh.ARRAY_VERTEX]:
		tall = maxf(tall, p.y)
	out.scale = Vector3.ONE * (float(c["alto"]) / tall)
	out.set_meta("nombre", c["nombre"])
	if String(c["cabeza"]).begins_with("f"):
		out.set_meta("mujer", true)
	var ps := PackedScene.new()
	ps.pack(out)
	var err := ResourceSaver.save(ps, "res://characters/%s.scn" % id, ResourceSaver.FLAG_COMPRESS)
	print("%s: %s, alto %.2f m (escala %.3f), %d triángulos, %d vértices, %d de pelo" % [id, error_string(err), c["alto"], out.scale.x, t.size() / 3, arr[0].size(), hair])
