class_name MaquetaMesh
extends RefCounted
## Piezas de la maqueta 3D del usuario que build.py dejó en cada celda (clave "maqueta"):
## - "suelo": pisos, senderos y líneas planas, a su altura, con capa y color;
## - "p"/"n"/"c"/"l": triángulos con volumen en binario (base64: float32 xyz, int8 normal, uint8 rgb, uint8 capa);
## - "cajas": colisión [cx, cy, cz, sx, sy, sz, yaw] (local a la celda).
## Todo va a las mallas compartidas de la celda (mismo material); las UV salen de la posición en el mundo.


static func add(ground: Meshes.Builder, bld: Meshes.Builder, boxes: Array, md: Dictionary, center: Vector2, m: Vector2) -> void:
	for fv: Variant in md.get("suelo", []):
		var f: Dictionary = fv
		var lay := Meshes.layer(str(f["capa"]))
		var col := Color.html(str(f["c"]))
		var y := float(f["y"])
		var t: Array = f["t"]
		var k := 0
		while k + 5 < t.size():
			var a := Vector2(float(t[k]), float(t[k + 1])) * m
			var b := Vector2(float(t[k + 2]), float(t[k + 3])) * m
			var c := Vector2(float(t[k + 4]), float(t[k + 5])) * m
			ground.add_tri(_v(a, center, y), _v(b, center, y), _v(c, center, y), Vector3.UP, col, lay, 2.0)
			k += 6
	if md.has("p"):
		var P := Marshalls.base64_to_raw(str(md["p"])).to_float32_array()
		var N := Marshalls.base64_to_raw(str(md["n"]))
		var C := Marshalls.base64_to_raw(str(md["c"]))
		var Lr := Marshalls.base64_to_raw(str(md["l"]))
		var names: Array = md.get("capas", [])
		var lays := PackedInt32Array()
		for nm: Variant in names:
			lays.append(Meshes.layer(str(nm)))
		var mx := Vector3(m.x, 1.0, m.y)
		var base := Terrain.height_at(center.x, center.y)
		var plain := Meshes.layer("plain")
		var nt := Lr.size()
		for i in nt:
			var o := i * 9
			if Meshes.fine and lays[Lr[i]] == plain and FineLook.is_city_letter(Vector3(P[o] + center.x, P[o + 1], P[o + 2] + center.y)):
				continue      # las letras en cubitos se cambian por texto con volumen
			var a := Vector3(P[o], P[o + 1] + base, P[o + 2]) * mx
			var b := Vector3(P[o + 3], P[o + 4] + base, P[o + 5]) * mx
			var c := Vector3(P[o + 6], P[o + 7] + base, P[o + 8]) * mx
			var n := Vector3(_s8(N[i * 3]), _s8(N[i * 3 + 1]), _s8(N[i * 3 + 2])) * mx
			if n.length_squared() < 0.0001:
				continue
			var col := Color8(C[i * 3], C[i * 3 + 1], C[i * 3 + 2])
			bld.add_tri(a, b, c, n.normalized(), col, lays[Lr[i]], 2.0)
			if absf(n.y) < 0.3 * n.length() and minf(a.y, minf(b.y, c.y)) - base < 1.0 and maxf(a.y, maxf(b.y, c.y)) - base > 1.0:
				CellBuilder.maybe_solid_face(boxes, [a, b, c] as Array[Vector3], 0.12, base)
	for bv: Variant in md.get("cajas", []):
		var q: Array = bv
		var p := Vector2(float(q[0]), float(q[2])) * m
		var yaw := float(q[6])
		var d := Vector2(cos(yaw), -sin(yaw)) * m
		boxes.append([Vector3(p.x, float(q[1]) + Terrain.height_at(p.x + center.x, p.y + center.y), p.y),
			Vector3(float(q[3]), float(q[4]), float(q[5])), atan2(-d.y, d.x)])


static func _s8(v: int) -> float:
	return float(v - 256 if v > 127 else v) / 127.0


static func _v(p: Vector2, center: Vector2, lift: float) -> Vector3:
	return Vector3(p.x, Terrain.height_at(p.x + center.x, p.y + center.y) + lift, p.y)
