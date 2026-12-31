class_name Shops
extends RefCounted
## Cosas en la vereda de los locales inventados ('local'): según el rubro, heladera, cajones, garrafas, mesas o macetas.
## Van pegadas a la pared (0,75 m) y sin choque: la vereda sigue libre. Los comercios reales no pasan por acá.

enum Kind { KIOSCO, ALMACEN, VERDULERIA, BAR, FERRETERIA }
const BOARD := [["GASEOSA FRIA", "HAY HIELO"], ["PAN CASERO", "FIAMBRES"], ["OFERTA", "PAPA Y CEBOLLA"], ["LOMITOS", "PIZZAS"], ["GARRAFAS", "SE HACEN LLAVES"]]
const VEG := [Color(0.85, 0.2, 0.14), Color(0.95, 0.55, 0.12), Color(0.35, 0.55, 0.18), Color(0.72, 0.56, 0.34), Color(0.92, 0.82, 0.25)]


static func add(bld: Meshes.Builder, det: Detalle, labels: Array, id: String, mid: Vector2, n2: Vector2, length: float, base: float, L: Dictionary) -> void:
	var pick := absi(id.hash())
	var kind := pick / 5 % 5
	var n := Vector3(n2.x, 0, n2.y)
	var u := Vector3(-n2.y, 0, n2.x)
	var bs := Basis(u, Vector3.UP, u.cross(Vector3.UP))
	var o := Vector3(mid.x, base, mid.y)
	var near := det.near(o)
	var b: Meshes.Builder = near[0]
	var plain: int = L["plain"]
	var half := length * 0.5 - 0.6
	if half < 1.2:
		return
	# cortina metálica baja en el paño de una punta, con su caja
	var w := length / maxi(1, roundi(length / 3.0))
	if pick % 3 != 0 and length > 5.5:
		var c := o + u * (length - w) * 0.5
		Detalle.sticker(bld, c + n * 0.05 + Vector3.UP * 1.3, n, u, w * 0.92, 2.6, Color(0.86, 0.87, 0.88), Meshes.layer("shutter"), [0.0, w * 0.5, 0.0, 2.6])
		bld.add_box(c + n * 0.1 + Vector3.UP * 2.7, Vector3(w * 0.96, 0.26, 0.22), Color(0.66, 0.67, 0.69), bs, L["metal"], 1.0)
		half -= w
	var at := func(x: float, z: float, y: float = 0.0) -> Vector3: return o + u * x + n * z + Vector3.UP * y
	# pizarra de caballete
	var p: Vector3 = at.call(-half, 0.5)
	b.add_box(p + Vector3.UP * 0.5, Vector3(0.6, 0.95, 0.05), Color(0.45, 0.3, 0.2), bs * Basis(Vector3.RIGHT, -0.12), plain)
	b.add_box(p + Vector3.UP * 0.52 + n * 0.02, Vector3(0.5, 0.8, 0.05), Color(0.13, 0.17, 0.15), bs * Basis(Vector3.RIGHT, -0.12), plain)
	var turn := CellBuilder.basis_to(n2)
	for i in 2:
		labels.append({"pos": p + n * 0.075 + Vector3.UP * (0.68 - 0.25 * i), "basis": turn, "text": BOARD[kind][i], "size": 32,
			"px": 0.44 / (0.6 * 32.0 * str(BOARD[kind][i]).length()), "color": Color(0.95, 0.94, 0.86)})
	match kind:
		Kind.KIOSCO:
			_fridge(b, at.call(half * 0.2, 0.36), bs, n, [Color(0.75, 0.1, 0.1), Color(0.1, 0.25, 0.6)][pick % 2], L)
			_crates(b, at.call(half * 0.2 + 0.75, 0.35), bs, 4, Color(0.75, 0.12, 0.1), plain)
		Kind.ALMACEN:
			_crates(b, at.call(half * 0.1, 0.35), bs, 5, Color(0.16, 0.3, 0.6), plain)
			_gas(b, at.call(half * 0.1 + 1.1, 0.32), u, 3)
			_produce(b, at.call(-half + 1.3, 0.38), bs, u, n, 1, pick, L)
		Kind.VERDULERIA:
			_produce(b, at.call(-half + 1.2, 0.38), bs, u, n, clampi(int((half * 2.0 - 1.4) / 0.62), 2, 5), pick, L)
		Kind.BAR:
			for i in clampi(int(half), 1, 2):
				_table(b, at.call(half - 0.6 - 2.1 * i, 0.55), u, Color(0.95, 0.95, 0.93) if pick % 2 == 0 else Color(0.72, 0.1, 0.1), L)
		Kind.FERRETERIA:
			_gas(b, at.call(half * 0.3, 0.32), u, 4)
			_planters(b, near[1], at.call(-half + 1.1, 0.4), u, L)


static func _fridge(b: Meshes.Builder, o: Vector3, bs: Basis, n: Vector3, col: Color, L: Dictionary) -> void:
	b.add_box(o + Vector3.UP * 0.95, Vector3(0.7, 1.9, 0.6), col, bs, L["plain"])
	b.add_box(o + Vector3.UP * 0.85 + n * 0.29, Vector3(0.58, 1.35, 0.05), Color(0.12, 0.16, 0.2), bs, L["plain"])
	for i in 4:
		b.add_box(o + Vector3.UP * (0.36 + 0.32 * i) + n * 0.31, Vector3(0.52, 0.2, 0.03), [Color(0.5, 0.12, 0.08), Color(0.9, 0.55, 0.12), Color(0.2, 0.5, 0.25), Color(0.75, 0.8, 0.85)][i], bs, L["plain"])


static func _crates(b: Meshes.Builder, o: Vector3, bs: Basis, count: int, col: Color, lay: int) -> void:
	for i in count:
		var c := o + Vector3.UP * (0.16 + 0.31 * i)
		b.add_box(c, Vector3(0.44, 0.27, 0.34), col.darkened(0.12 * (i % 2)), bs * Basis(Vector3.UP, 0.09 * sin(i * 2.4)), lay)


static func _gas(b: Meshes.Builder, o: Vector3, u: Vector3, count: int) -> void:
	for i in count:
		b.add_lathe([Vector4(0, 0.15, 0.15, 0), Vector4(0.08, 0.17, 0.17, 0), Vector4(0.46, 0.17, 0.17, 0), Vector4(0.56, 0.09, 0.09, 0), Vector4(0.6, 0.11, 0.11, 0), Vector4(0.7, 0.11, 0.11, 0)],
			8, Color(0.62, 0.65, 0.66) if i % 2 == 0 else Color(0.78, 0.6, 0.2), Meshes.layer("plain"), 1.0, 1.0, 0.0, TAU, Transform3D(Basis.IDENTITY, o + u * 0.38 * i))


## Cajones inclinados de fruta y verdura.
static func _produce(b: Meshes.Builder, o: Vector3, bs: Basis, u: Vector3, n: Vector3, count: int, pick: int, L: Dictionary) -> void:
	var tilt := bs * Basis(Vector3.RIGHT, 0.32 if (bs * Vector3.BACK).dot(n) > 0.0 else -0.32)
	for i in count:
		for row in 2:
			var c := o + u * 0.62 * i + Vector3.UP * (0.3 + 0.38 * row) + n * (0.14 - 0.3 * row)
			b.add_box(c, Vector3(0.56, 0.18, 0.36), Color(0.76, 0.6, 0.4), tilt, L["plain"])
			b.add_box(c + tilt * Vector3(0, 0.08, 0), Vector3(0.5, 0.1, 0.3), VEG[(pick + i * 2 + row) % VEG.size()], tilt, Meshes.layer("piedra"), 0.4)


static func _table(b: Meshes.Builder, o: Vector3, u: Vector3, col: Color, L: Dictionary) -> void:
	b.add_cylinder(o, 0.04, 0.7, 5, col.darkened(0.15), L["plain"])
	b.add_cylinder(o + Vector3.UP * 0.7, 0.38, 0.03, 10, col, L["plain"])
	for s: float in [-1.0, 1.0]:
		var c := o + u * s * 0.68
		var bs := Basis(u, Vector3.UP, u.cross(Vector3.UP))
		b.add_box(c + Vector3.UP * 0.43, Vector3(0.42, 0.04, 0.42), col, bs, L["plain"])
		b.add_box(c + u * s * 0.2 + Vector3.UP * 0.66, Vector3(0.04, 0.44, 0.42), col, bs, L["plain"])
		for x: float in [-0.18, 0.18]:
			for z: float in [-0.18, 0.18]:
				b.add_box(c + bs * Vector3(x, 0.21, z), Vector3(0.04, 0.42, 0.04), col.darkened(0.1), bs, L["plain"])


static func _planters(b: Meshes.Builder, cut: Meshes.Builder, o: Vector3, u: Vector3, L: Dictionary) -> void:
	for i in 2:
		var c := o + u * 0.7 * i
		b.add_lathe([Vector4(0, 0.15, 0.15, 0), Vector4(0.36, 0.22, 0.22, 0), Vector4(0.37, 0.0, 0.0, 0)], 8, Color(0.72, 0.4, 0.28), L["concrete"], 1.0, 1.0, 0.0, TAU, Transform3D(Basis.IDENTITY, c))
		for k in 3:
			var d := Vector3(cos(k * PI / 3.0), 0, sin(k * PI / 3.0))
			Detalle.sticker(cut, c + Vector3.UP * 0.68, d.cross(Vector3.UP), d, 0.8, 0.75, Color(0.9, 1.0, 0.8), Meshes.layer("leaf_clump"), [0.0, 1.0, 0.0, 1.0])
