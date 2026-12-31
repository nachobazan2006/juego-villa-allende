class_name CellBuilder
extends RefCounted
## Convierte el JSON de una celda en datos de malla (en un hilo) y luego en nodos (en el hilo principal).
## Las coordenadas del JSON son locales al centro de la celda; el espejado permite la ciudad simulada.

static var _slanted: FontVariation        ## letra inclinada para carteles en cursiva
const WORLD_LAYER := 1
const TRUNK_LAYER := 16      ## troncos, faroles y tachos: frenan a personas y autos, pero no a la cámara
const LABEL_RANGE := 70.0  ## distancia máxima a la que se dibujan textos (carteles)
## Lo que frena de cada árbol o poste: [radio, alto]. Lo que no figura (matas, arbustos) se atraviesa.
const TRUNKS := {"round": [0.24, 2.7], "street": [0.17, 2.3], "jacaranda": [0.22, 2.9], "crespon": [0.12, 2.0], "tall": [0.35, 7.5],
	"ramificado": [0.28, 1.9], "tipa": [0.36, 2.4], "sauce": [0.3, 2.2], "eucalipto": [0.56, 6.2], "cedro": [0.42, 3.4],
	"paraiso": [0.2, 2.4], "ligustro": [0.15, 1.7], "aguaribay": [0.3, 2.0], "espinillo": [0.17, 1.4], "sombrilla": [0.2, 1.5], "casuarina": [0.28, 4.0], "farol": [0.17, 7.6], "pine": [0.25, 2.0],
	"cipres": [0.3, 2.5], "lapacho": [0.2, 2.4], "canaria": [0.5, 7.5], "washingtonia": [0.24, 12.0], "palma_vestida": [0.32, 7.5],
	"palm": [0.3, 7.5], "pindo": [0.3, 7.5], "lamp": [0.12, 4.0], "flood": [0.2, 6.0], "bin": [0.28, 1.0]}


## Copia de estilos en estructuras simples, para leer sin riesgo desde otros hilos.
class Styles:
	var ground: Dictionary = {}  # kind -> [layer:int, tint:Color, scale:float]
	var curb: float = 0.12
	var rubber: PackedColorArray
	var bstyle: Dictionary = {}  # kind -> Dictionary (walls, roofs, gable, brick, shopfront, parapet)
	var L: Dictionary = {}  # nombre de capa -> índice

	static func from_resources(pal: GroundPalette, styles: Array[BuildingStyle]) -> Styles:
		var s := Styles.new()
		for k: String in pal.kinds:
			s.ground[k] = [Meshes.layer(pal.layer_of(k)), pal.tint_of(k), pal.scale_of(k)]
		RoadDetail.material()       # la lámina de la calzada, antes de que los hilos la usen
		s.curb = pal.curb_height
		s.rubber = pal.rubber_colors
		for st in styles:
			s.bstyle[st.kind] = {"walls": st.wall_colors, "roofs": st.roof_colors, "gable": st.gable_height if st.gable else 0.0,
				"brick": st.brick_ratio, "shopfront": st.shopfront, "parapet": st.parapet}
		for n: String in ["plain", "plaster", "window", "shopfront", "door", "brick", "roof_tiles", "roof_flat", "asphalt",
				"pavers", "grass", "dirt", "concrete", "rubber", "bark", "leaves", "metal", "water", "garage", "reja", "palm_leaf", "mural", "blossom"]:
			s.L[n] = Meshes.layer(n)
		return s

	func style(kind: String, invented: bool) -> Dictionary:
		if bstyle.has(kind):
			return bstyle[kind]
		return bstyle.get("casa_plana" if invented else "default", bstyle.values()[0])


static func _pick(arr: PackedColorArray, key: String, salt: int = 0) -> Color:
	return arr[absi((key.hash() + salt * 7919)) % arr.size()]


static func build(path: String, styles: Styles, center: Vector2, mirror_x: bool, mirror_z: bool) -> Dictionary:
	var t0 := Time.get_ticks_usec()
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var m := Vector2(-1.0 if mirror_x else 1.0, -1.0 if mirror_z else 1.0)
	var origin := Vector3(center.x, 0, center.y)
	var ground := Meshes.Builder.new()
	ground.uv_origin = origin
	var bld := Meshes.Builder.new()
	bld.uv_origin = origin
	var cut := Meshes.Builder.new()
	cut.uv_origin = origin
	var boxes: Array = []
	var labels: Array = []
	var det := Detalle.new()

	var gd: Dictionary = d["ground"]
	var road: Dictionary = d.get("calzada", {})
	for kind: String in gd:
		var tris: Array = gd[kind]
		var gs: Array = styles.ground.get(kind, [0, Color.MAGENTA, 2.0])
		var lay: int = gs[0]
		var col: Color = gs[1]
		var sc: float = gs[2]
		var paved := kind == "sidewalk" or kind.begins_with("vereda_")
		var lift := styles.curb if paved else (0.02 if kind == "marking" else (0.1 if kind == "yellow" else 0.0))
		var turn := float((road.get("giro", {}) as Dictionary).get(kind, 0.0))      # adoquines: siguen la calle, no el norte
		var edges := {}
		var k := 0
		while k + 5 < tris.size():
			var p := [Vector2(float(tris[k]), float(tris[k + 1])) * m,
				Vector2(float(tris[k + 2]), float(tris[k + 3])) * m,
				Vector2(float(tris[k + 4]), float(tris[k + 5])) * m]
			var tc := col
			if kind == "rubber":
				var cc: Vector2 = ((p[0] as Vector2) + (p[1] as Vector2) + (p[2] as Vector2)) / 3.0 + center
				tc = styles.rubber[absi(hash(Vector2i(floori(cc.x / 7.0), floori(cc.y / 7.0)))) % styles.rubber.size()]
			if turn != 0.0:
				ground.add_tri_uv(_v3(p[0], center, lift), _v3(p[1], center, lift), _v3(p[2], center, lift), Vector3.UP, tc, lay,
					(p[0] + center).rotated(-turn) / sc, (p[1] + center).rotated(-turn) / sc, (p[2] + center).rotated(-turn) / sc)
			else:
				ground.add_tri(_v3(p[0], center, lift), _v3(p[1], center, lift), _v3(p[2], center, lift), Vector3.UP, tc, lay, sc)
			if paved:
				for e in 3:
					var p1: Vector2 = p[e]
					var p2: Vector2 = p[(e + 1) % 3]
					var key := _edge_key(p1, p2)
					if edges.has(key):
						edges[key] = null
					else:
						edges[key] = [p1, p2, p[(e + 2) % 3]]
			k += 6
		for key: Vector4i in edges:
			var e: Variant = edges[key]
			if e == null:
				continue
			var ea: Array = e
			var p1: Vector2 = ea[0]
			var p2: Vector2 = ea[1]
			var inner: Vector2 = ea[2]
			var dir := p2 - p1
			var n2 := Vector2(dir.y, -dir.x).normalized()
			if n2.dot(inner - p1) > 0.0:
				n2 = -n2
			ground.add_quad(_v3(p1, center, 0.0), _v3(p2, center, 0.0), _v3(p2, center, lift), _v3(p1, center, lift),
				Vector3(n2.x, 0, n2.y), Color(0.85, 0.85, 0.85), styles.L["concrete"], 1.0)
			if Meshes.fine:
				FineLook.curb_top(ground, _v3(p1, center, lift), _v3(p2, center, lift), n2)

	for rv: Dictionary in d.get("relieve", []):
		_add_relief(ground, rv, m)

	for bv: Variant in d["buildings"]:
		_add_building(bld, cut, boxes, labels, bv as Dictionary, styles, center, m, det)
	for fv: Variant in d.get("fences", []):
		_add_fence(bld, cut, boxes, fv as Array, styles, center, m)
	if Meshes.fine and d.has("calle"):
		Street.add(ground, det, boxes, d["calle"], center, m, styles.L, styles.curb)
	var worn := RoadDetail.build(ground, boxes, road, center, m, styles.curb)
	var cars: Array = []
	for pv: Variant in d.get("props", []):
		if pv["type"] == "parked_car":     # no es malla de la celda: es un auto al que se puede subir (ParkedCars)
			var cp := Vector2(float(pv["pos"][0]), float(pv["pos"][1])) * m
			var cf := Vector2(cos(float(pv["yaw"])), sin(float(pv["yaw"]))) * m
			cars.append({"pos": _v3(cp, center, 0.03) + Vector3(center.x, 0, center.y), "yaw": atan2(-cf.x, -cf.y),
				"color": str(pv.get("color", "gris"))})
			continue
		var into := bld
		if pv.has("hito"):
			into = det.hito()[0]
		elif pv.has("cerca"):      # muebles y rejas finas: sólo se dibujan a menos de 90 m
			into = det.near(Vector3(float(pv["pos"][0]) * m.x, 0, float(pv["pos"][1]) * m.y))[0]
		Props.add(into, cut, boxes, labels, pv as Dictionary, styles, center, m)
	for sv: Variant in d.get("signs", []):
		_add_corner_sign(bld, labels, sv as Dictionary, styles, center, m)
	if d.has("maqueta"):
		MaquetaMesh.add(ground, bld, boxes, d["maqueta"] as Dictionary, center, m)
		if Meshes.fine:
			FineLook.city_sign(bld, center, m)

	boxes = _settle(boxes)
	var halos := Meshes.Builder.new()
	for l: Dictionary in labels:
		if l.get("kind", "") == "halo":
			halos.add_corona(l["pos"], l["color"], l["size"])
	var decals := Meshes.Builder.new()
	for l: Dictionary in labels:
		if l.get("kind", "") == "calco":
			Meshes.add_decal(decals, l)
	labels = labels.filter(func(l: Dictionary) -> bool: return not l.get("kind", "") in ["halo", "calco"])
	var trees: Dictionary = {}
	var td: Variant = d["trees"]
	if td is Dictionary:
		for ty: String in td:
			trees[ty] = _tree_xforms(td[ty], center, m, not ty in ["lamp", "flood", "farol"])
		var turn: Array = (d.get("calle", {}) as Dictionary).get("giro", [])
		for i in mini(turn.size(), (trees.get("farol", []) as Array).size()):      # el brazo del poste mira a la calle
			var a := float(turn[i])
			trees["farol"][i].basis = Basis(Vector3.UP, -atan2(sin(a) * m.y, cos(a) * m.x))
	_scatter(trees, gd_scatter(d), boxes, center, m)
	return {
		"ground": ground.arrays(), "buildings": bld.arrays() if not bld.is_empty() else [],
		"cutout": cut.arrays() if not cut.is_empty() else [],
		"boxes": boxes, "detalle": det.arrays(), "cars": cars, "trees": trees, "labels": labels, "halos": halos.arrays() if not halos.is_empty() else [],
		"decals": decals.arrays() if not decals.is_empty() else [], "calzada": worn.arrays() if not worn.is_empty() else [],
		"tris": (ground.verts.size() + bld.verts.size() + cut.verts.size()) / 3,
		"build_ms": (Time.get_ticks_usec() - t0) / 1000.0,
	}


## Cauce del arroyo: taludes, muros y agua como triángulos [x, y, z] ya orientados.
static func _add_relief(ground: Meshes.Builder, r: Dictionary, m: Vector2) -> void:
	var lay := Meshes.layer(str(r["capa"]))
	var col := Color.html(str(r["c"]))
	var t: Array = r["t"]
	for k in range(0, t.size() - 8, 9):
		var a := Vector3(float(t[k]) * m.x, float(t[k + 1]), float(t[k + 2]) * m.y)
		var b := Vector3(float(t[k + 3]) * m.x, float(t[k + 4]), float(t[k + 5]) * m.y)
		var c := Vector3(float(t[k + 6]) * m.x, float(t[k + 7]), float(t[k + 8]) * m.y)
		var n := (b - a).cross(c - a).normalized() * m.x * m.y
		if n.y < -0.05:
			n = -n
		ground.add_tri(a, b, c, n, col, lay, 2.0)


## Suelos del JSON: [verdes, tapados (calle, vereda, senderos, canchas)] como listas de triángulos planos.
static func gd_scatter(d: Dictionary) -> Array:
	var g: Dictionary = d["ground"]
	var covered: Array = []
	for k: String in g:
		if not k in ["green", "base", "forest", "marking"]:
			covered.append(g[k])
	if d.has("maqueta"):
		for s: Dictionary in (d["maqueta"] as Dictionary).get("suelo", []):
			if not s["capa"] in ["grass", "pasto_gastado"]:
				covered.append(s["t"])
	return [g.get("green", []), covered]


## Pared dibujada que quizá no tiene choque. Se anota "a confirmar" y _settle la deja sólo si ahí no hay ya otra caja.
## Cuenta lo que tapa el paso a la altura de la cintura; quedan afuera cordones, dinteles, carteles altos y caños finos.
static func maybe_solid(boxes: Array, c: Vector3, size: Vector3, yaw: float, ground_y: float) -> void:
	var y0 := c.y - size.y * 0.5 - ground_y
	var y1 := y0 + size.y
	var long := maxf(size.x, size.z)
	var rail := long > 1.0 and minf(size.x, size.z) < 0.3 and y0 < 1.2 and y1 > 0.5      # caño largo de una reja o baranda
	if rail or (y0 < 1.2 and y1 > 0.9 and size.y > 0.3 and long >= 0.1):
		boxes.append([c, Vector3(maxf(size.x, 0.1), size.y, maxf(size.z, 0.1)), yaw, 0.0, ground_y + clampf((maxf(y0, 0.6) + minf(y1, 1.2)) * 0.5, y0, y1)])


## Lo mismo para una cara o silueta parada: una caja por cada tramo que corta a la altura de la cintura (un arco deja su hueco).
static func maybe_solid_face(boxes: Array, pts: Array[Vector3], thick: float, ground_y: float) -> void:
	var y := ground_y + 1.0
	var lo := INF
	var hi := -INF
	var cuts: Array[Vector3] = []
	for k in pts.size():
		var a := pts[k]
		var b := pts[(k + 1) % pts.size()]
		lo = minf(lo, a.y)
		hi = maxf(hi, a.y)
		if (a.y > y) != (b.y > y):
			cuts.append(a.lerp(b, (y - a.y) / (b.y - a.y)))
	if hi - lo < 0.5 or cuts.size() < 2:
		return
	var far := cuts[0]
	for q in cuts:
		if q.distance_to(cuts[0]) > far.distance_to(cuts[0]):
			far = q
	var dir := (far - cuts[0]).normalized()
	cuts.sort_custom(func(p: Vector3, q: Vector3) -> bool: return p.dot(dir) < q.dot(dir))
	for k in range(0, cuts.size() - 1, 2):
		var mid := (cuts[k] + cuts[k + 1]) * 0.5
		maybe_solid(boxes, Vector3(mid.x, (lo + hi) * 0.5, mid.z), Vector3(cuts[k].distance_to(cuts[k + 1]), hi - lo, thick), atan2(-dir.z, dir.x), ground_y)


## Rellena por debajo una rampa de escalera (caja inclinada) para que no se entre por el costado, hasta 'top' metros de alto.
static func fill_ramp(boxes: Array, ramp: Array, ground_y: float, top: float) -> void:
	var size: Vector3 = ramp[1]
	var t := Transform3D(Basis(Vector3.UP, float(ramp[2])) * Basis(Vector3.RIGHT, float(ramp[3])), ramp[0])
	var a := t * Vector3(0, size.y * 0.5, -size.z * 0.5)
	var b := t * Vector3(0, size.y * 0.5, size.z * 0.5)
	if absf(a.y - b.y) < 0.6:
		return
	var n := ceili(a.distance_to(b) / 0.6)
	for k in n:
		var p := a.lerp(b, float(k) / n)
		var q := a.lerp(b, float(k + 1) / n)
		var h := minf(p.y, q.y) - 0.1 - ground_y
		if h < 0.3 or h > top:
			continue
		var mid := (p + q) * 0.5
		boxes.append([Vector3(mid.x, ground_y + h * 0.5, mid.z), Vector3(size.x, h, Vector2(q.x - p.x, q.z - p.z).length()), float(ramp[2])])


static func _settle(boxes: Array) -> Array:
	const G := 4.0
	var out: Array = []
	var grid := {}      # casillero -> [inversa, medio tamaño] de lo que ya choca
	for pass_soft: bool in [false, true]:
		for b: Array in boxes:
			if (b.size() > 4) != pass_soft:
				continue
			var t := Transform3D(Basis(Vector3.UP, float(b[2])) * Basis(Vector3.RIGHT, float(b[3]) if b.size() > 3 else 0.0), b[0])
			var size: Vector3 = b[1]
			if pass_soft:
				var along := t.basis.x * (size.x * 0.5) if size.x >= size.z else t.basis.z * (size.z * 0.5)
				var n := maxi(2, ceili(along.length() / 0.25))
				var free := false
				for k in n + 1:
					var p := t.origin + along * (2.0 * k / n - 1.0) * 0.98
					p.y = float(b[4])
					var hit := false
					for h: Array in grid.get(Vector2i(floori(p.x / G), floori(p.z / G)), []):
						var q := ((h[0] as Transform3D) * p).abs()
						var hs: Vector3 = h[1]
						if q.x < hs.x and q.y < hs.y and q.z < hs.z:
							hit = true
							break
					if not hit:
						free = true
						break
				if not free:
					continue
			out.append(b.slice(0, 4))
			var half := size * 0.5 + Vector3(0.25, 0.0, 0.25)
			var r := Vector2(half.x, half.z).length()
			var item := [t.affine_inverse(), half]
			for x in range(floori((t.origin.x - r) / G), floori((t.origin.x + r) / G) + 1):
				for z in range(floori((t.origin.z - r) / G), floori((t.origin.z + r) / G) + 1):
					var key := Vector2i(x, z)
					if not grid.has(key):
						grid[key] = []
					(grid[key] as Array).append(item)
	return out


## Relleno decorativo sin colisión: matas de pasto por sectores (sólo se dibujan cerca), arbustos sobre lo verde
## y un tacho cada tres faroles. No pisa calles, veredas, senderos ni construcciones. Siempre sale igual.
static func _scatter(trees: Dictionary, src: Array, boxes: Array, center: Vector2, m: Vector2) -> void:
	const G := 5.0
	var cover := {}  # casillero de G m -> triángulos que lo tocan
	for tl: Array in src[1]:
		for k in range(0, tl.size() - 5, 6):
			var tri := PackedVector2Array([Vector2(tl[k], tl[k + 1]) * m, Vector2(tl[k + 2], tl[k + 3]) * m, Vector2(tl[k + 4], tl[k + 5]) * m])
			var lo := (tri[0].min(tri[1]).min(tri[2]) / G).floor()
			var hi := (tri[0].max(tri[1]).max(tri[2]) / G).floor()
			for x in range(int(lo.x), int(hi.x) + 1):
				for y in range(int(lo.y), int(hi.y) + 1):
					var key := Vector2i(x, y)
					if not cover.has(key):
						cover[key] = []
					(cover[key] as Array).append(tri)
	var solid := {}
	for bv: Array in boxes:
		var half: float = Vector2(bv[1].x, bv[1].z).length() * 0.5
		var o := Vector2(bv[0].x, bv[0].z)
		for x in range(floori((o.x - half) / G), floori((o.x + half) / G) + 1):
			for y in range(floori((o.y - half) / G), floori((o.y + half) / G) + 1):
				var key := Vector2i(x, y)
				if not solid.has(key):
					solid[key] = []
				(solid[key] as Array).append(bv)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(center)
	var bushes: Array[Transform3D] = []
	var greens: Array = src[0]
	for k in range(0, greens.size() - 5, 6):
		var a := Vector2(greens[k], greens[k + 1]) * m
		var u := Vector2(greens[k + 2], greens[k + 3]) * m - a
		var v := Vector2(greens[k + 4], greens[k + 5]) * m - a
		var want := absf(u.cross(v)) * 0.5 / 5.0  # una mata cada 5 m²
		for n in int(want) + (1 if rng.randf() < fmod(want, 1.0) else 0):
			var r1 := rng.randf()
			var r2 := rng.randf()
			if r1 + r2 > 1.0:
				r1 = 1.0 - r1
				r2 = 1.0 - r2
			var p := a + u * r1 + v * r2
			var size := rng.randf_range(0.6, 1.3)
			var bush := rng.randf() < 0.012
			if _blocked(p, cover, solid, G, 0.9 if bush else 0.3):
				continue
			var w := p + center
			var xf := Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * size), Vector3(p.x, Terrain.height_at(w.x, w.y), p.y))
			if bush:
				bushes.append(xf)
				continue
			var chunk := "tuft@%d,%d" % [floori(p.x / 40.0), floori(p.y / 40.0)]
			if not trees.has(chunk):
				var fresh: Array[Transform3D] = []
				trees[chunk] = fresh
			(trees[chunk] as Array).append(xf)
	bushes.append_array(trees.get("bush", []))   # los puestos a mano
	if not bushes.is_empty():
		trees["bush"] = bushes
	var bins: Array[Transform3D] = []
	var lamps: Array = trees.get("lamp", [])
	for i in range(0, lamps.size(), 3):
		bins.append((lamps[i] as Transform3D).translated(Vector3(0.45, 0, 0.35)))
	if not bins.is_empty():
		trees["bin"] = bins


static func _blocked(p: Vector2, cover: Dictionary, solid: Dictionary, g: float, margin: float) -> bool:
	var key := Vector2i((p / g).floor())
	for tri: PackedVector2Array in cover.get(key, []):
		if Geometry2D.point_is_inside_triangle(p, tri[0], tri[1], tri[2]):
			return true
	for bv: Array in solid.get(key, []):
		var q := (p - Vector2(bv[0].x, bv[0].z)).rotated(float(bv[2]))
		if absf(q.x) < bv[1].x * 0.5 + margin and absf(q.y) < bv[1].z * 0.5 + margin:
			return true
	return false


static func _tree_xforms(tl: Array, center: Vector2, m: Vector2, vary: bool = true) -> Array[Transform3D]:
	var out: Array[Transform3D] = []
	var t := 0
	while t + 1 < tl.size():
		var lp := Vector2(float(tl[t]), float(tl[t + 1])) * m
		var w := lp + center
		var hh := float(absi(hash(Vector2i(roundi(w.x * 10), roundi(w.y * 10)))) % 1000) / 1000.0
		var basis := Basis(Vector3.UP, hh * TAU).scaled(Vector3.ONE * (0.8 + hh * 0.45)) if vary else Basis.IDENTITY
		out.append(Transform3D(basis, Vector3(lp.x, Terrain.height_at(w.x, w.y), lp.y)))
		t += 2
	return out


static func _v3(local: Vector2, center: Vector2, lift: float) -> Vector3:
	var w := local + center
	return Vector3(local.x, Terrain.height_at(w.x, w.y) + lift, local.y)


static func _edge_key(a: Vector2, b: Vector2) -> Vector4i:
	var ia := Vector2i(roundi(a.x * 100), roundi(a.y * 100))
	var ib := Vector2i(roundi(b.x * 100), roundi(b.y * 100))
	if ia.x > ib.x or (ia.x == ib.x and ia.y > ib.y):
		var tmp := ia
		ia = ib
		ib = tmp
	return Vector4i(ia.x, ia.y, ib.x, ib.y)


## Base orientada: +Z local apunta a 'fwd' (x, z), +Y arriba.
static func basis_to(fwd: Vector2) -> Basis:
	var z := Vector3(fwd.x, 0, fwd.y).normalized()
	var x := Vector3.UP.cross(z)
	return Basis(x, Vector3.UP, z)


static func _add_building(bld: Meshes.Builder, cut: Meshes.Builder, boxes: Array, labels: Array, b: Dictionary, styles: Styles,
		center: Vector2, m: Vector2, det: Detalle) -> void:
	var id := str(b["id"])
	var kind := str(b["kind"])
	var invented := bool(b["invented"])
	var h := float(b["h"])
	var ring_raw: Array = b["ring"]
	var ring: Array[Vector2] = []
	var base := INF
	var i := 0
	while i + 1 < ring_raw.size():
		var p := Vector2(float(ring_raw[i]), float(ring_raw[i + 1])) * m
		ring.append(p)
		var w := p + center
		base = minf(base, Terrain.height_at(w.x, w.y))
		i += 2
	if ring.size() < 3:
		return
	if kind == "fachada" and b.has("facade"):
		Facades.add(bld, cut, boxes, labels, b, center, m, styles.L)
		return
	if Meshes.fine and invented and kind in Houses.KINDS:
		Houses.add(bld, det, boxes, b, ring, base, m, styles.L)
		return
	var st := styles.style(kind, invented)
	if kind == "roof":
		_canopy(bld, boxes, labels, b, ring, base, h, m, styles.L)
		return
	var wall: Color = _pick(st["walls"], id)
	var roof: Color = _pick(st["roofs"], id, 3)
	var brick := float(absi(id.hash()) % 1000) / 1000.0 < float(st["brick"])
	var shopfront := bool(st["shopfront"])
	var parapet: float = 0.0 if float(st["gable"]) > 0.0 else float(st["parapet"])
	var front := Vector2.ZERO
	if b.has("front"):
		var fr: Array = b["front"]
		front = Vector2(float(fr[0]), float(fr[1])) * m
	var top := base + h
	var floors := 1 if kind in ["station", "sport", "local", "shop"] else maxi(1, roundi(h / 3.0))
	var fh := h / floors
	var area2 := 0.0
	for k in ring.size():
		var p := ring[k]
		var q := ring[(k + 1) % ring.size()]
		area2 += p.x * q.y - q.x * p.y
	var s := 1.0 if area2 > 0.0 else -1.0
	var L := styles.L
	var door_done := false
	var garage := absi(id.hash()) % 3 == 0
	var best_front_len := 0.0
	var front_mid := Vector2.ZERO
	var front_n := Vector2.ZERO
	for k in ring.size():
		var p := ring[k]
		var q := ring[(k + 1) % ring.size()]
		var dir := q - p
		var len := dir.length()
		if len < 0.05:
			continue
		var n2 := Vector2(dir.y, -dir.x).normalized() * s
		var n := Vector3(n2.x, 0, n2.y)
		var is_front := front != Vector2.ZERO and n2.dot(front) > 0.7
		if is_front and len > best_front_len:
			best_front_len = len
			front_mid = (p + q) * 0.5
			front_n = n2
		var parts := ceili(len / 2.0)      # cada tramo de pared, por si las cajas de la planta no llegan hasta ahí
		for sg in parts:
			var wm := p.lerp(q, (sg + 0.5) / parts) - n2 * 0.1
			maybe_solid(boxes, Vector3(wm.x, base + h * 0.5, wm.y), Vector3(len / parts, h, 0.2), atan2(-dir.y, dir.x), base)
		var segs := maxi(1, roundi(len / 3.0))
		for f in floors:
			var y0 := base + f * fh
			var y1 := y0 + fh
			for sg in segs:
				var a := p.lerp(q, float(sg) / segs)
				var c := p.lerp(q, float(sg + 1) / segs)
				var A := Vector3(a.x, y0, a.y)
				var B := Vector3(c.x, y0, c.y)
				var C := Vector3(c.x, y1, c.y)
				var D := Vector3(a.x, y1, a.y)
				var seg_len := len / segs
				var lay: int = L["window"]
				var col := wall
				if seg_len < 1.6:
					lay = L["brick"] if brick else L["plaster"]
				elif f == 0 and is_front and shopfront:
					lay = L["shopfront"]
				elif f == 0 and is_front and not door_done and sg == segs / 2:
					lay = L["garage"] if garage and segs >= 3 else L["door"]
					door_done = true
				elif brick and not is_front:
					lay = L["brick"]
					col = Color.WHITE
				if lay == L["brick"] or lay == L["plaster"]:
					bld.add_quad(A, B, C, D, n, col * (0.94 + 0.06 * n2.x), lay, 1.5 if lay == L["brick"] else 3.0)
				else:
					bld.add_quad_uv(A, B, C, D, n, col * (0.94 + 0.06 * n2.x), lay, 0.0, 1.0, 0.0, 1.0)
		if parapet > 0.0:
			bld.add_quad(Vector3(p.x, top, p.y), Vector3(q.x, top, q.y), Vector3(q.x, top + parapet, q.y), Vector3(p.x, top + parapet, p.y),
				n, wall * 0.97, L["brick"] if brick else L["plaster"], 1.5 if brick else 3.0)
	var bx: Array = b["box"]
	var bc := Vector2(float(bx[0]), float(bx[1])) * m
	var bw := float(bx[2])
	var bd := float(bx[3])
	var ang := float(bx[4])
	var u := Vector2(cos(ang), sin(ang)) * m
	var v := Vector2(-u.y, u.x)
	var gh := float(st["gable"])
	var foot_area := absf(area2) * 0.5
	if kind == "fuel":
		_fuel_station(bld, boxes, labels, b, bc, u, v, bw, bd, base, front, styles)
		return
	if gh > 0.0 and foot_area > 0.85 * bw * bd:
		_add_gable(bld, bc, u, v, bw, bd, top, gh, roof, wall, L)
	else:
		var rt: Array = b["roof"]
		var k2 := 0
		while k2 + 5 < rt.size():
			var a := Vector2(float(rt[k2]), float(rt[k2 + 1])) * m
			var bb := Vector2(float(rt[k2 + 2]), float(rt[k2 + 3])) * m
			var c := Vector2(float(rt[k2 + 4]), float(rt[k2 + 5])) * m
			bld.add_tri(Vector3(a.x, top, a.y), Vector3(bb.x, top, bb.y), Vector3(c.x, top, c.y), Vector3.UP, roof, L["roof_flat"], 3.0)
			k2 += 6
		if bool(b.get("tank", false)):
			# Tanque de agua (cilindro negro sobre soporte), atrás del techo.
			var back := -front if front != Vector2.ZERO else -v
			var tp := bc + back * (minf(bw, bd) * 0.25)
			var tb := Vector3(tp.x, top, tp.y)
			bld.add_box(tb + Vector3(0, 0.25, 0), Vector3(1.2, 0.5, 1.2), Color(0.5, 0.5, 0.5), Basis.IDENTITY, L["concrete"], 1.0)
			bld.add_cylinder(tb + Vector3(0, 0.5, 0), 0.55, 1.15, 8, Color(0.2, 0.2, 0.22), L["plain"])
	var yaw := atan2(-u.y, u.x)
	if b.has("solids"):      # planta irregular: varias cajas, para no tapar patios ni calles
		for sv: Array in b["solids"]:
			var sc := Vector2(float(sv[0]), float(sv[1])) * m
			boxes.append([Vector3(sc.x, base + h * 0.5, sc.y), Vector3(float(sv[2]), h, float(sv[3])), yaw])
	else:
		boxes.append([Vector3(bc.x, base + h * 0.5, bc.y), Vector3(bw, h, bd), yaw])
	if front_n != Vector2.ZERO:
		var fy := base + minf(h, 4.2)
		if kind == "station":
			_platform(bld, boxes, front_mid, front_n, best_front_len, base, L)
		if b.has("name"):
			var big := kind == "sport" or kind == "station"
			_shop_sign(bld, labels, str(b["name"]), front_mid, front_n, (base + h - 0.9) if big else fy - 0.55,
				best_front_len, id, L, 1.6 if big else 1.0)
		elif shopfront:
			_awning(bld, front_mid, front_n, best_front_len, fy - 0.9, id, L)
			if Meshes.fine and invented:
				Shops.add(bld, det, labels, id, front_mid, front_n, best_front_len, base, L)


## Techo sobre columnas (building=roof: surtidores, galerías). Losa blanca con franja roja, sin paredes.
static func _canopy(bld: Meshes.Builder, boxes: Array, labels: Array, b: Dictionary, ring: Array[Vector2], base: float, h: float,
		m: Vector2, L: Dictionary) -> void:
	var top := base + maxf(h, 4.5)
	var th := 0.6
	var rt: Array = b["roof"]
	var k2 := 0
	while k2 + 5 < rt.size():
		var a := Vector2(float(rt[k2]), float(rt[k2 + 1])) * m
		var bb := Vector2(float(rt[k2 + 2]), float(rt[k2 + 3])) * m
		var c := Vector2(float(rt[k2 + 4]), float(rt[k2 + 5])) * m
		bld.add_tri(Vector3(a.x, top, a.y), Vector3(bb.x, top, bb.y), Vector3(c.x, top, c.y), Vector3.UP, Color(0.9, 0.9, 0.9), L["roof_flat"], 3.0)
		bld.add_tri(Vector3(a.x, top - th, a.y), Vector3(bb.x, top - th, bb.y), Vector3(c.x, top - th, c.y), Vector3.DOWN, Color(0.95, 0.95, 0.95), L["plain"])
		k2 += 6
	var area2 := 0.0
	for k in ring.size():
		area2 += ring[k].x * ring[(k + 1) % ring.size()].y - ring[(k + 1) % ring.size()].x * ring[k].y
	var s := 1.0 if area2 > 0.0 else -1.0
	var cen := Vector2.ZERO
	for p in ring:
		cen += p
	cen /= ring.size()
	for k in ring.size():
		var p := ring[k]
		var q := ring[(k + 1) % ring.size()]
		var dir := q - p
		if dir.length() < 0.05:
			continue
		var n2 := Vector2(dir.y, -dir.x).normalized() * s
		bld.add_quad(Vector3(p.x, top - th, p.y), Vector3(q.x, top - th, q.y), Vector3(q.x, top, q.y), Vector3(p.x, top, p.y),
			Vector3(n2.x, 0, n2.y), Color(0.97, 0.97, 0.95) if bool(b.get("fuel", false)) else Color(0.85, 0.12, 0.1), L["plain"])
		if bool(b.get("fuel", false)):      # franjas amarilla y roja sobre el borde blanco
			var o3 := Vector3(n2.x, 0, n2.y) * 0.02
			for fr2: Array in [[0.38, 0.12, Color(0.98, 0.72, 0.1)], [0.12, 0.04, Color(0.85, 0.12, 0.1)]]:
				bld.add_quad(Vector3(p.x, top - float(fr2[0]), p.y) + o3, Vector3(q.x, top - float(fr2[0]), q.y) + o3, Vector3(q.x, top - float(fr2[1]), q.y) + o3,
					Vector3(p.x, top - float(fr2[1]), p.y) + o3, Vector3(n2.x, 0, n2.y), fr2[2] as Color, L["plain"])
		# columna un poco hacia adentro de cada vértice
		var cp := p.lerp(cen, minf(1.5 / maxf(p.distance_to(cen), 0.01), 0.5))
		bld.add_box(Vector3(cp.x, base + (top - th - base) * 0.5, cp.y), Vector3(0.4, top - th - base, 0.4), Color(0.92, 0.92, 0.92), Basis.IDENTITY, L["metal"], 1.0)
		boxes.append([Vector3(cp.x, base + (top - base) * 0.5, cp.y), Vector3(0.4, top - base, 0.4), 0.0])
	if not bool(b.get("fuel", false)):
		return
	# Estación de servicio: islas con surtidores, minimercado detrás y cartel alto con el nombre (sin logos).
	var fa: Array = b.get("front", [0.0, -1.0])
	var f := (Vector2(float(fa[0]), float(fa[1])) * m).normalized()
	var side := Vector2(-f.y, f.x)
	var bs := basis_to(f)
	var ext := 0.0
	var depth := 0.0
	for p in ring:
		ext = maxf(ext, absf((p - cen).dot(side)))
		depth = maxf(depth, absf((p - cen).dot(f)))
	var yaw := atan2(-f.y, f.x)
	for k in 3:
		var ip := cen + side * lerpf(-ext * 0.55, ext * 0.55, k / 2.0)
		bld.add_box(Vector3(ip.x, base + 0.1, ip.y), Vector3(1.4, 0.2, 5.0), Color(0.85, 0.85, 0.85), bs, L["concrete"], 1.0)
		for sz: float in [-1.3, 1.3]:
			var pp := ip + f * sz
			bld.add_box(Vector3(pp.x, base + 0.95, pp.y), Vector3(0.9, 1.7, 0.6), Color(0.95, 0.95, 0.95), bs, L["plain"])
			bld.add_box(Vector3(pp.x, base + 1.4, pp.y) + Vector3(f.x, 0, f.y) * 0.31, Vector3(0.6, 0.35, 0.02), Color(0.15, 0.15, 0.18), bs, L["plain"])
		boxes.append([Vector3(ip.x, base + 0.9, ip.y), Vector3(3.4, 1.8, 1.0), yaw])
	if bool(b.get("sin_cartel", false)):
		return                                  # el minimercado y el cartel van aparte (relevados)
	var sw := maxf(ext * 1.2, 8.0)
	var sp := cen - f * (depth + 5.0)
	bld.add_box(Vector3(sp.x, base + 1.8, sp.y), Vector3(sw, 3.6, 8.0), Color(0.97, 0.97, 0.97), bs, L["plaster"], 3.0)
	bld.add_box(Vector3(sp.x, base + 1.3, sp.y) + Vector3(f.x, 0, f.y) * 4.03, Vector3(sw * 0.8, 2.4, 0.06), Color.WHITE, bs, L["shopfront"], 3.0)
	boxes.append([Vector3(sp.x, base + 1.8, sp.y), Vector3(8.0, 3.6, sw), yaw])
	var py := cen + f * (depth + 2.0) + side * (ext + 1.0)
	bld.add_box(Vector3(py.x, base + 3.5, py.y), Vector3(0.35, 7.0, 0.35), Color(0.8, 0.8, 0.8), bs, L["metal"], 1.0)
	bld.add_box(Vector3(py.x, base + 6.3, py.y), Vector3(2.6, 2.2, 0.4), Color(0.96, 0.96, 0.95), bs, L["plain"])
	boxes.append([Vector3(py.x, base + 3.5, py.y), Vector3(0.4, 7.0, 0.4), 0.0])
	var nm := str(b.get("name", "")).to_upper()
	for sgn: float in [1.0, -1.0]:
		var fb := basis_to(f * sgn)
		labels.append({"pos": Vector3(py.x, base + 6.6, py.y) + Vector3(f.x, 0, f.y) * sgn * 0.22, "basis": fb, "text": nm,
			"size": 64, "px": 0.012, "color": Color(0.85, 0.12, 0.1)})
		labels.append({"pos": Vector3(py.x, base + 5.8, py.y) + Vector3(f.x, 0, f.y) * sgn * 0.22, "basis": fb, "text": "GNC · NAFTA",
			"size": 40, "px": 0.008, "color": Color(0.9, 0.55, 0.05)})


## Toldo de local sin nombre conocido (no se inventan nombres).
static func _awning(bld: Meshes.Builder, mid: Vector2, n: Vector2, len: float, y: float, key: String, L: Dictionary) -> void:
	var cols := PackedColorArray([Color(0.8, 0.2, 0.15), Color(0.15, 0.45, 0.3), Color(0.2, 0.35, 0.65), Color(0.9, 0.6, 0.15)])
	var bs := basis_to(n)
	var w := clampf(len * 0.9, 2.5, 12.0)
	var pos := Vector3(mid.x, y, mid.y) + Vector3(n.x, 0, n.y) * 0.7
	bld.add_box(pos, Vector3(w, 0.08, 1.4), _pick(cols, key, 5), bs * Basis(Vector3.RIGHT, -0.25), L["plain"])


## Andén techado de la estación: techo sobre columnas a lo largo del frente.
static func _platform(bld: Meshes.Builder, boxes: Array, mid: Vector2, n: Vector2, len: float, base: float, L: Dictionary) -> void:
	var bs := basis_to(n)
	var side := Vector2(-n.y, n.x)
	var c := mid + n * 2.2
	bld.add_box(Vector3(c.x, base + 0.25, c.y), Vector3(len, 0.5, 4.4), Color(0.75, 0.72, 0.68), bs, L["concrete"], 2.0)
	bld.add_box(Vector3(c.x, base + 3.4, c.y), Vector3(len, 0.15, 4.4), Color(0.55, 0.3, 0.22), bs, L["roof_flat"], 2.0)
	var posts := maxi(2, int(len / 5.0))
	for k in posts + 1:
		var p := c + n * 1.8 + side * lerpf(-len * 0.48, len * 0.48, float(k) / posts)
		bld.add_box(Vector3(p.x, base + 1.8, p.y), Vector3(0.2, 3.2, 0.2), Color(0.25, 0.32, 0.25), bs, L["metal"], 1.0)


static func _shop_sign(bld: Meshes.Builder, labels: Array, text: String, mid: Vector2, n: Vector2, y: float, len: float,
		key: String, L: Dictionary, scale: float = 1.0) -> void:
	var cols := PackedColorArray([Color(0.75, 0.15, 0.15), Color(0.15, 0.3, 0.6), Color(0.15, 0.45, 0.25), Color(0.85, 0.55, 0.1), Color(0.2, 0.2, 0.22)])
	var col := _pick(cols, key, 11)
	var w := clampf(len * 0.85, 3.0, 9.0 * scale)
	var bs := basis_to(n)
	var pos := Vector3(mid.x, y, mid.y) + Vector3(n.x, 0, n.y) * 0.08
	bld.add_box(pos, Vector3(w, 0.8 * scale, 0.12), col, bs, L["plain"])
	labels.append({"pos": pos + Vector3(n.x, 0, n.y) * 0.08, "basis": bs, "text": text, "size": 48,
		"px": 0.012 * scale * clampf(w / maxf(3.0, text.length() * 0.6 * scale), 0.45, 1.0), "color": Color.WHITE})


static func _fuel_station(bld: Meshes.Builder, boxes: Array, labels: Array, b: Dictionary, c: Vector2, u: Vector2, v: Vector2,
		w: float, d: float, base: float, front: Vector2, styles: Styles) -> void:
	var L := styles.L
	var f := front if front != Vector2.ZERO else v
	var side := Vector2(-f.y, f.x)
	var bs := basis_to(f)
	# local de la estación, atrás
	var sp := c - f * (d * 0.5 - 4.5)
	bld.add_box(Vector3(sp.x, base + 1.8, sp.y), Vector3(w * 0.45, 3.6, 8.0), Color(0.96, 0.96, 0.96), bs, L["plaster"], 3.0)
	bld.add_box(Vector3(sp.x, base + 1.4, sp.y) + Vector3(f.x, 0, f.y) * 4.05, Vector3(w * 0.4, 2.6, 0.1), Color.WHITE, bs, L["shopfront"], 3.0)
	boxes.append([Vector3(sp.x, base + 1.8, sp.y), Vector3(8.0, 3.6, w * 0.45), atan2(-f.y, f.x)])
	# tinglado sobre columnas
	var cp := c + f * 2.5
	var cw := w * 0.75
	var cd := d * 0.45
	bld.add_box(Vector3(cp.x, base + 5.3, cp.y), Vector3(cw, 0.7, cd), Color(0.97, 0.97, 0.97), bs, L["plain"])
	bld.add_box(Vector3(cp.x, base + 5.3, cp.y) + Vector3(f.x, 0, f.y) * (cd * 0.5 + 0.03), Vector3(cw, 0.35, 0.06),
		Color(0.85, 0.15, 0.1), bs, L["plain"])
	for sx: float in [-0.35, 0.35]:
		for sz: float in [-0.3, 0.3]:
			var q := cp + side * (cw * sx) + f * (cd * sz)
			bld.add_box(Vector3(q.x, base + 2.5, q.y), Vector3(0.4, 5.0, 0.4), Color(0.9, 0.9, 0.9), bs, L["metal"], 1.0)
		var pump := cp + side * (cw * sx * 0.5)
		bld.add_box(Vector3(pump.x, base + 0.8, pump.y), Vector3(0.8, 1.6, 0.5), Color(0.9, 0.85, 0.2), bs, L["plain"])
	labels.append({"pos": Vector3(cp.x, base + 5.3, cp.y) + Vector3(f.x, 0, f.y) * (cd * 0.5 + 0.08), "basis": bs,
		"text": str(b.get("name", "")), "size": 64, "px": 0.02, "color": Color(0.15, 0.15, 0.15)})


static func _add_gable(bld: Meshes.Builder, c: Vector2, u: Vector2, v: Vector2, w: float, d: float,
		top: float, gh: float, roof: Color, wall: Color, L: Dictionary) -> void:
	if d > w:
		var tu := u
		u = v
		v = tu
		var tw := w
		w = d
		d = tw
	var hu := u * (w * 0.5)
	var hv := v * (d * 0.5)
	var e1a := c - hu - hv
	var e1b := c + hu - hv
	var e2a := c - hu + hv
	var e2b := c + hu + hv
	var y_r := top + gh
	var A := Vector3(e1a.x, top, e1a.y)
	var B := Vector3(e1b.x, top, e1b.y)
	var C := Vector3(e2a.x, top, e2a.y)
	var D := Vector3(e2b.x, top, e2b.y)
	var R1 := Vector3((c - hu).x, y_r, (c - hu).y)
	var R2 := Vector3((c + hu).x, y_r, (c + hu).y)
	var n1 := (B - A).cross(R1 - A).normalized()
	if n1.y < 0:
		n1 = -n1
	var tiles: int = L["roof_tiles"]
	var slope := sqrt(gh * gh + d * d * 0.25)
	bld.add_quad_uv(A, B, R2, R1, n1, roof, tiles, 0.0, w / 1.5, 0.0, slope / 1.5)
	var n2 := (D - C).cross(R1 - C).normalized()
	if n2.y < 0:
		n2 = -n2
	bld.add_quad_uv(C, D, R2, R1, n2, roof * 0.9, tiles, 0.0, w / 1.5, 0.0, slope / 1.5)
	bld.add_tri(A, C, R1, Vector3(-u.x, 0, -u.y), wall, L["plaster"], 3.0)
	bld.add_tri(B, D, R2, Vector3(u.x, 0, u.y), wall, L["plaster"], 3.0)


static func _add_fence(bld: Meshes.Builder, cut: Meshes.Builder, boxes: Array, f: Array, styles: Styles, center: Vector2, m: Vector2) -> void:
	var a := Vector2(float(f[0]), float(f[1])) * m
	var b := Vector2(float(f[2]), float(f[3])) * m
	var h := float(f[4])
	var kind := str(f[5])
	var y := Terrain.height_at(a.x + center.x, a.y + center.y)
	var dir := b - a
	var len := dir.length()
	if len < 0.5:
		return
	var bs := basis_to(Vector2(-dir.y, dir.x) / len)
	var mid := (a + b) * 0.5
	var L := styles.L
	var col := _pick(PackedColorArray([Color(0.95, 0.93, 0.88), Color(0.9, 0.85, 0.75), Color(0.85, 0.88, 0.9)]), "%f" % a.x)
	boxes.append([Vector3(mid.x, y + h * 0.5, mid.y), Vector3(len, h, 0.22), atan2(-dir.y, dir.x)])
	if kind == "porton":
		var look := absi(hash(roundi(a.x * 10.0)))
		var up := Vector3.UP * (minf(h, 1.7) * 0.5 + 0.06)
		var nn := Vector3(-dir.y, 0, dir.x) / len
		if look % 2 == 0 and Meshes.fine:      # de chapa
			var tone: Color = [Color(0.55, 0.62, 0.58), Color(0.6, 0.5, 0.42), Color(0.82, 0.82, 0.82), Color(0.4, 0.41, 0.44)][look / 2 % 4]
			bld.add_box(Vector3(mid.x, y, mid.y) + up, Vector3(len - 0.1, minf(h, 1.7), 0.05), tone, bs, Meshes.layer("corrugated"), 1.0)
		else:
			Detalle.sticker(cut, Vector3(mid.x, y, mid.y) + up, nn, Vector3(dir.x, 0, dir.y) / len, len - 0.1, minf(h, 1.7), Color.WHITE, L["reja"], [0.0, len * 1.3, 0.0, 1.0])
		return
	if kind == "tapia":
		bld.add_box(Vector3(mid.x, y + h * 0.5, mid.y), Vector3(len, h, 0.2), col, bs, L["plaster"], 2.0)
		return
	bld.add_box(Vector3(mid.x, y + 0.3, mid.y), Vector3(len, 0.6, 0.22), col, bs, L["plaster"], 2.0)
	var n := Vector3(-dir.y, 0, dir.x) / len
	var A := Vector3(a.x, y + 0.6, a.y)
	var B := Vector3(b.x, y + 0.6, b.y)
	cut.add_quad_uv(A, B, B + Vector3.UP * (h - 0.6), A + Vector3.UP * (h - 0.6), n, Color(1, 1, 1), L["reja"],
		0.0, len / 1.0, 0.0, 1.0)
	var posts := maxi(1, int(len / 3.0))
	for k in posts + 1:
		var p := a.lerp(b, float(k) / posts)
		bld.add_box(Vector3(p.x, y + h * 0.5, p.y), Vector3(0.3, h, 0.3), col, bs, L["plaster"], 2.0)


static func _add_corner_sign(bld: Meshes.Builder, labels: Array, sg: Dictionary, styles: Styles, center: Vector2, m: Vector2) -> void:
	var pa: Array = sg["pos"]
	var p := Vector2(float(pa[0]), float(pa[1])) * m
	var y := Terrain.height_at(p.x + center.x, p.y + center.y)
	if Meshes.fine:
		FineLook.corner_sign(bld, labels, sg, Vector3(p.x, y, p.y), m)
		return
	var L := styles.L
	bld.add_box(Vector3(p.x, y + 1.5, p.y), Vector3(0.08, 3.0, 0.08), Color(0.3, 0.3, 0.32), Basis.IDENTITY, L["metal"], 1.0)
	var k := 0
	for bv: Variant in sg["blades"]:
		var bl: Dictionary = bv
		var ang := float(bl["angle"])
		var dir := Vector2(cos(ang), sin(ang)) * m
		var normal := Vector2(-dir.y, dir.x)
		var bs := basis_to(normal)
		var by := y + 2.75 - k * 0.32
		var pos := Vector3(p.x, by, p.y)
		bld.add_box(pos, Vector3(1.6, 0.28, 0.04), Color(0.12, 0.22, 0.5), bs, L["plain"])
		var txt := str(bl["text"]).to_upper()
		labels.append({"pos": pos + Vector3(normal.x, 0, normal.y) * 0.03, "basis": bs, "text": txt, "size": 32, "px": 0.006, "color": Color.WHITE})
		labels.append({"pos": pos - Vector3(normal.x, 0, normal.y) * 0.03, "basis": basis_to(-normal), "text": txt, "size": 32, "px": 0.006, "color": Color.WHITE})
		k += 1


## Hilo principal: crea los nodos de la celda a partir del resultado de build().
static func attach(result: Dictionary, parent: Node3D, center: Vector2, tree_meshes: Dictionary) -> Node3D:
	var root := Node3D.new()
	root.position = Vector3(center.x, 0, center.y)
	var gmi := MeshInstance3D.new()
	var gm := ArrayMesh.new()
	gm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, result["ground"])
	gm.surface_set_material(0, Meshes.shared_material())
	gmi.mesh = gm
	gmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(gmi)
	var barr: Array = result["buildings"]
	var carr: Array = result["cutout"]
	if not barr.is_empty() or not carr.is_empty():
		var bmi := MeshInstance3D.new()
		var bm := ArrayMesh.new()
		if not barr.is_empty():
			bm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, barr)
			bm.surface_set_material(bm.get_surface_count() - 1, Meshes.shared_material())
		if not carr.is_empty():
			bm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, carr)
			bm.surface_set_material(bm.get_surface_count() - 1, Meshes.cutout_material())
		bmi.mesh = bm
		root.add_child(bmi)
	for extra: Array in [[result["halos"], Meshes.corona_material()], [result["decals"], Meshes.decal_material()],
			[result["calzada"], RoadDetail.material()]]:
		if (extra[0] as Array).is_empty():
			continue
		var hm := ArrayMesh.new()
		hm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, extra[0])
		hm.surface_set_material(0, extra[1])
		var hmi := MeshInstance3D.new()
		hmi.mesh = hm
		hmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(hmi)
	Detalle.attach(result["detalle"], root)
	var trees: Dictionary = result["trees"]
	for ty: String in trees:
		var xf: Array[Transform3D] = trees[ty]
		if xf.is_empty() or not tree_meshes.has(ty.get_slice("@", 0)):
			continue
		if tree_meshes.has(ty + "~"):       # con versión lejana: cada árbol elige la suya en el sombreador (FineLook.LOD)
			_plant(root, tree_meshes, ty, xf)
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = tree_meshes[ty.get_slice("@", 0)]
		mm.instance_count = xf.size()
		for i in xf.size():
			mm.set_instance_transform(i, xf[i])
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		if ty.begins_with("tuft"):
			mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mmi.visibility_range_end = 90.0      # antes de eso ya se achicó del todo (FineLook.FADE_CODE)
		root.add_child(mmi)
	for lv: Variant in result["labels"]:
		var l: Dictionary = lv
		if l.get("kind", "") == "text3d":
			var tm := TextMesh.new()
			tm.text = str(l["text"])
			tm.font_size = int(l["size"])
			tm.pixel_size = float(l["px"])
			tm.depth = float(l.get("depth", 0.3))
			var mat := StandardMaterial3D.new()
			mat.albedo_color = l["color"]
			mat.emission_enabled = true  # letras claras aunque estén a contraluz
			mat.emission = l["color"]
			mat.emission_energy_multiplier = 0.35
			tm.material = mat
			var tmi := MeshInstance3D.new()
			tmi.mesh = tm
			tmi.transform = Transform3D(l["basis"], l["pos"])
			root.add_child(tmi)
			continue
		var lab := Label3D.new()
		lab.text = str(l["text"])
		lab.font_size = int(l["size"])
		lab.pixel_size = float(l["px"])
		lab.modulate = l["color"]
		lab.outline_size = 0
		if bool(l.get("cursiva", false)):
			if _slanted == null:
				_slanted = FontVariation.new()
				_slanted.base_font = ThemeDB.fallback_font
				_slanted.variation_transform = Transform2D(Vector2(1.0, 0.0), Vector2(0.28, 1.0), Vector2.ZERO)
			lab.font = _slanted
		lab.double_sided = false
		lab.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		lab.visibility_range_end = LABEL_RANGE
		lab.transform = Transform3D(l["basis"], l["pos"])
		root.add_child(lab)
	var boxes: Array = result["boxes"]
	if not boxes.is_empty():
		var body := StaticBody3D.new()
		body.collision_layer = WORLD_LAYER
		body.collision_mask = 0
		for bv: Variant in boxes:
			var b: Array = bv
			var shape := BoxShape3D.new()
			shape.size = b[1]
			var owner_id := body.create_shape_owner(body)
			body.shape_owner_add_shape(owner_id, shape)
			body.shape_owner_set_transform(owner_id, Transform3D(Basis(Vector3.UP, float(b[2])) * Basis(Vector3.RIGHT, float(b[3]) if b.size() > 3 else 0.0), b[0]))
		root.add_child(body)
	_add_trunks(root, trees)
	parent.add_child(root)
	return root


## Árboles de una especie: la malla completa en baldosas de 62,5 m que sólo se dibujan cerca, y la simple para toda la celda, sin sombra.
static func _plant(root: Node3D, meshes: Dictionary, ty: String, xf: Array[Transform3D]) -> void:
	const TILE := 62.5
	var tiles := {"": range(xf.size())}
	for i in xf.size():
		var key := "%d,%d" % [floori(xf[i].origin.x / TILE), floori(xf[i].origin.z / TILE)]
		if not tiles.has(key):
			tiles[key] = []
		(tiles[key] as Array).append(i)
	for key: String in tiles:
		var list: Array = tiles[key]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = meshes[ty + "~" if key == "" else ty]
		mm.instance_count = list.size()
		for k in list.size():
			var t: Transform3D = xf[list[k]]
			var r := float(absi(hash(Vector2i(roundi(t.origin.x * 10), roundi(t.origin.z * 10)))) % 997) / 997.0
			mm.set_instance_transform(k, t)
			mm.set_instance_color(k, Color(0.88 + 0.12 * r, 0.9 + 0.1 * fmod(r * 7.0, 1.0), 0.84 + 0.14 * fmod(r * 13.0, 1.0)))
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		if key == "":
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			mi.visibility_range_end = FineLook.LOD_END + TILE * 0.95
		root.add_child(mi)


static func _add_trunks(root: Node3D, trees: Dictionary) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = TRUNK_LAYER
	body.collision_mask = 0
	for ty: String in trees:
		if not TRUNKS.has(ty):
			continue
		var size: Array = TRUNKS[ty]
		var shape := CylinderShape3D.new()      # una sola forma por especie
		shape.radius = size[0]
		shape.height = size[1]
		var owner_id := -1
		for xf: Transform3D in trees[ty]:
			owner_id = body.create_shape_owner(body)
			body.shape_owner_add_shape(owner_id, shape)
			body.shape_owner_set_transform(owner_id, Transform3D(Basis.IDENTITY, xf.origin + Vector3.UP * shape.height * 0.5))
	if body.get_shape_owners().is_empty():
		body.free()
	else:
		root.add_child(body)
