class_name Facades
extends RefCounted
## Fachadas de comercios relevados (kind "fachada", datos de data/corrections/<zona>/comercios.json vía build.py).
## Cada edificio: frente de 'a' (sur) a 'b' (norte) sobre la línea de edificación, mirando a 'n', con 'fondo' metros
## hacia adentro. Cada local ocupa [u0, u1] metros del frente y define su planta baja (vidriera, cortina, reja...),
## cartel con texto liso, toldo y escalones. Todo va a la malla compartida de la celda; los textos son Label3D/TextMesh.

const GROUND_H := 3.4   ## alto de la planta baja de un local de una planta (el resto es frente/marquesina)


## Ejes del frente: punto a 'um' metros a lo largo, 'back' metros hacia adentro, altura y.
class Fr:
	var a: Vector2
	var u: Vector2
	var w: Vector2

	func p(um: float, back: float, y: float) -> Vector3:
		var q := a + u * um + w * back
		return Vector3(q.x, y, q.y)


static func _c(v: Variant, fallback: Color = Color(0.85, 0.85, 0.85)) -> Color:
	if v == null:
		return fallback
	return Color.html(str(v))


static func add(bld: Meshes.Builder, cut: Meshes.Builder, boxes: Array, labels: Array, b: Dictionary,
		center: Vector2, m: Vector2, L: Dictionary) -> void:
	var fa: Dictionary = b["facade"]
	var aa: Array = fa["a"]
	var ba: Array = fa["b"]
	var na: Array = fa["n"]
	var a := Vector2(float(aa[0]), float(aa[1])) * m
	var bb := Vector2(float(ba[0]), float(ba[1])) * m
	var n := (Vector2(float(na[0]), float(na[1])) * m).normalized()
	var length := a.distance_to(bb)
	if length < 0.5:
		return
	var u := (bb - a) / length
	var w := -n
	var base := Terrain.height_at(a.x + center.x, a.y + center.y)
	var h := float(b["h"])
	var top := base + h
	var fondo := float(fa.get("fondo", 14.0))
	var plantas := int(fa.get("plantas", 1))
	var wall := _c(fa.get("pared"))
	var mat := str(fa.get("material", "revoque"))
	var wl := _wall_layer(mat, L)
	var wcol := Color.WHITE.lerp(wall, 0.25) if mat == "ladrillo" else wall
	var n3 := Vector3(n.x, 0, n.y)
	var yaw := atan2(-u.y, u.x)
	var bs := CellBuilder.basis_to(n)
	var locs: Array = fa["locales"]
	var yg := base + (h / 2.0 if plantas >= 2 else minf(h, GROUND_H))
	var front_back := 1.5 if bool(fa.get("murito", false)) else 0.0

	var P := Fr.new()
	P.a = a
	P.u = u
	P.w = w

	# --- cuerpo: techo, fondo, costados y retornos entre locales con distinto retiro ---
	var roof_col := Color(0.62, 0.6, 0.57)
	var prev_ret := -1.0
	for i in locs.size():
		var lo: Dictionary = locs[i]
		var u0 := float(lo["u0"])
		var u1 := float(lo["u1"])
		var ret := maxf(float(lo.get("retiro", 0.0)), front_back)
		var hh := h if str(lo.get("frente", "")) != "patio" else minf(h, 4.2)
		var y_top := base + hh
		bld.add_quad(P.p(u0, ret, y_top), P.p(u1, ret, y_top), P.p(u1, fondo, y_top), P.p(u0, fondo, y_top),
			Vector3.UP, roof_col, L["roof_flat"], 3.0)
		if prev_ret >= 0.0 and not is_equal_approx(prev_ret, ret):
			var r0 := minf(prev_ret, ret)
			var r1 := maxf(prev_ret, ret)
			var side := Vector3(-u.x, 0, -u.y) if ret > prev_ret else Vector3(u.x, 0, u.y)
			var yh := base + (h if ret > prev_ret else hh)
			bld.add_quad(P.p(u0, r0, base), P.p(u0, r1, base), P.p(u0, r1, yh), P.p(u0, r0, yh), side, wcol * 0.95, wl, 2.5)
		prev_ret = ret
		var c := (P.p(u0, ret, base) + P.p(u1, fondo, base)) * 0.5
		boxes.append([c + Vector3(0, hh * 0.5, 0), Vector3(u1 - u0, hh, fondo - ret), yaw])
	# fondo y costados
	bld.add_quad(P.p(0.0, fondo, base), P.p(length, fondo, base), P.p(length, fondo, top), P.p(0.0, fondo, top),
		Vector3(w.x, 0, w.y), wcol * 0.9, L["plaster"] if mat != "ladrillo" else L["brick"], 3.0)
	var r_first := maxf(float((locs[0] as Dictionary).get("retiro", 0.0)), front_back)
	var r_last := maxf(float((locs[locs.size() - 1] as Dictionary).get("retiro", 0.0)), front_back)
	bld.add_quad(P.p(0.0, r_first, base), P.p(0.0, fondo, base), P.p(0.0, fondo, top), P.p(0.0, r_first, top),
		Vector3(-u.x, 0, -u.y), wcol * 0.92, wl if mat != "chapa" else L["plaster"], 2.5)
	bld.add_quad(P.p(length, r_last, base), P.p(length, fondo, base), P.p(length, fondo, top), P.p(length, r_last, top),
		Vector3(u.x, 0, u.y), wcol * 0.92, wl if mat != "chapa" else L["plaster"], 2.5)

	if Meshes.fine:
		var seed_v := absi(hash(str(b["id"])))
		_blind_wall(bld, P, 0.0, 0.0, r_first, fondo, Vector2(-u.x, -u.y), base, h, wcol, seed_v, L)
		_blind_wall(bld, P, length, length, r_last, fondo, u, base, h, wcol, seed_v / 7, L)
		_blind_wall(bld, P, 0.0, length, fondo, fondo, w, base, h, wcol, seed_v / 49, L)

	# --- frente de cada local ---
	for lv: Variant in locs:
		var lo: Dictionary = lv
		var u0 := float(lo["u0"])
		var u1 := float(lo["u1"])
		var fr := str(lo.get("frente", "vidriera"))
		var ret := maxf(float(lo.get("retiro", 0.0)), front_back)
		var lw := _c(lo.get("pared"), wcol) if lo.has("pared") else wcol
		var span := u1 - u0
		var hh := h if fr != "patio" else minf(h, 4.2)
		var ylo := yg if fr != "patio" else base + minf(hh, GROUND_H)
		# planta baja
		_ground(bld, cut, labels, P, u0, u1, ret, base, ylo, fr, lw, wl, n3, L, lo)
		# por encima de la planta baja: pared (o lo que pida 'arriba')
		_upper(bld, cut, P, u0, u1, ret, ylo, base + hh, plantas, fa, lw, wl, n3, L, fr == "patio")
		var mid := (a + u * ((u0 + u1) * 0.5)) + w * ret
		# cartel
		var cs: Variant = lo.get("cartel")
		if cs is Dictionary or lo.has("cartel_sin_texto"):
			var cd: Dictionary = cs if cs is Dictionary else {}
			var chico := bool(cd.get("chico", false))
			var sw := minf(span * 0.9, 3.2) if chico else span * 0.92
			var sh := 0.55 if chico else 0.8
			var sy := ylo + 0.62
			if bool(cd.get("alto", false)) and base + hh - ylo > 1.6:
				sy = ylo + (base + hh - ylo) * 0.55
			if chico:
				sy = ylo - 0.5
			var bg := _c(cd.get("bg", lo.get("cartel_sin_texto", "#333333")))
			var sp := Vector3(mid.x, sy, mid.y) + n3 * 0.1
			bld.add_box(sp, Vector3(sw, sh, 0.12), bg, bs, L["plain"])
			if cd.has("t"):
				var txt := str(cd["t"])
				var px := clampf(sw * 0.86 / (0.56 * 48.0 * maxf(1.0, txt.length())), 0.004, 0.016 if not chico else 0.009)
				labels.append({"pos": sp + n3 * 0.07, "basis": bs, "text": txt, "size": 48, "px": px, "color": _c(cd.get("fg", "#ffffff"))})
		# letras propias del local (sobre su parte alta), para no cruzar patios ni locales vecinos
		if lo.has("letras"):
			var lt: Dictionary = lo["letras"]
			var ltx := str(lt["t"])
			var lpx := clampf(span * 0.88 / (0.62 * 96.0 * ltx.length()), 0.004, 0.016)
			labels.append({"kind": "text3d", "pos": Vector3(mid.x, base + hh - 0.75, mid.y) + n3 * 0.2, "basis": bs, "text": ltx,
				"size": 96, "px": lpx, "depth": 0.12, "color": _c(lt.get("c", "#ffffff"))})
		# toldo
		if lo.has("toldo"):
			var tv: Variant = lo["toldo"]
			var tc := _c((tv as Dictionary).get("c") if tv is Dictionary else tv)
			var stripes: Variant = (tv as Dictionary).get("rayas") if tv is Dictionary else null
			var ty := ylo - 0.25
			var tw := span * 0.94
			var tilt := bs * Basis(Vector3.RIGHT, -0.32)
			if stripes == null:
				bld.add_box(Vector3(mid.x, ty, mid.y) + n3 * 0.75, Vector3(tw, 0.06, 1.5), tc, tilt, L["plain"])
			else:
				var k := maxi(2, int(tw / 0.5))
				for s in k:
					var off := (float(s) + 0.5) / k * tw - tw * 0.5
					var sp2 := Vector3(mid.x, ty, mid.y) + n3 * 0.75 + Vector3(u.x, 0, u.y) * off
					bld.add_box(sp2, Vector3(tw / k, 0.06, 1.5), tc if s % 2 == 0 else _c(stripes), tilt, L["plain"])
			# faldón
			bld.add_box(Vector3(mid.x, ty - 0.45, mid.y) + n3 * 1.45, Vector3(tw, 0.28, 0.04), tc, bs, L["plain"])
		# escalones (con nariz amarilla, como en la vereda de las capturas)
		if bool(lo.get("escalones", false)) or (bool(fa.get("escalones", false)) and fr != "pared"):
			var e1 := Vector3(mid.x, base + 0.09, mid.y) + n3 * 0.35
			bld.add_box(e1, Vector3(span * 0.8, 0.18, 0.7), Color(0.72, 0.7, 0.66), bs, L["concrete"], 1.0)
			bld.add_box(e1 + n3 * 0.33 + Vector3(0, 0.07, 0), Vector3(span * 0.8, 0.05, 0.06), Color(0.95, 0.78, 0.15), bs, L["plain"])
		# cruz verde de farmacia (símbolo genérico) a bandera
		if bool(lo.get("cruz", false)):
			var cp := P.p(u1 - 0.4, ret, ylo + 0.6) + n3 * 0.6
			var fb := CellBuilder.basis_to(Vector2(u.x, u.y))
			bld.add_box(cp, Vector3(0.08, 0.7, 0.24), Color(0.2, 0.75, 0.3), fb, L["plain"])
			bld.add_box(cp, Vector3(0.08, 0.24, 0.7), Color(0.2, 0.75, 0.3), fb, L["plain"])
			bld.add_box(cp - n3 * 0.35, Vector3(0.05, 0.05, 0.4), Color(0.4, 0.4, 0.42), fb, L["metal"])

	# --- remates y extras del edificio (las letras y el techo verde van sobre la parte construida, no sobre el patio) ---
	var fmid := a + u * (length * 0.5)
	var nu0 := length
	var nu1 := 0.0
	for lv: Variant in locs:
		var lo: Dictionary = lv
		if str(lo.get("frente", "")) != "patio":
			nu0 = minf(nu0, float(lo["u0"]))
			nu1 = maxf(nu1, float(lo["u1"]))
	var bmid := a + u * ((nu0 + nu1) * 0.5)
	var blen := maxf(nu1 - nu0, 1.0)
	var remate := str(fa.get("remate", "recto"))
	if remate == "cornisa" or remate == "ornamento":
		bld.add_box(Vector3(fmid.x, top - 0.25, fmid.y) + n3 * 0.15, Vector3(length + 0.2, 0.3, 0.35), wcol.lightened(0.15), bs, wl, 3.0)
		bld.add_box(Vector3(fmid.x, yg + 0.1, fmid.y) + n3 * 0.08, Vector3(length, 0.18, 0.2), wcol.lightened(0.1), bs, wl, 3.0)
	if remate == "ornamento":
		bld.add_box(Vector3(fmid.x, top + 0.35, fmid.y) + n3 * 0.05, Vector3(minf(length * 0.3, 4.0), 0.7, 0.25), wcol, bs, wl, 3.0)
		bld.add_box(Vector3(fmid.x, top + 0.75, fmid.y) + n3 * 0.05, Vector3(minf(length * 0.18, 2.4), 0.3, 0.25), wcol.lightened(0.1), bs, wl, 3.0)
		for um: float in [0.2, length - 0.2]:
			var pp := P.p(um, 0.0, (base + top) * 0.5) + n3 * 0.08
			bld.add_box(pp, Vector3(0.4, h, 0.16), wcol.lightened(0.08), bs, wl, 3.0)
	if remate == "esquina_curva":
		# esquina redondeada del lado sur (u = 0), con el frente apenas más alto
		bld.add_cylinder(P.p(1.0, 1.0, base), 1.05, h + 0.3, 10, wcol, wl, Color(0.6, 0.6, 0.6))
		boxes.append([P.p(1.0, 1.0, base + h * 0.5), Vector3(2.0, h, 2.0), yaw])
		bld.add_box(Vector3(fmid.x, top + 0.15, fmid.y) + n3 * 0.1, Vector3(length, 0.3, 0.3), wcol.lightened(0.12), bs, wl, 3.0)
		# chimenea
		var ch := P.p(length * 0.75, fondo * 0.6, top)
		bld.add_box(ch + Vector3(0, 0.9, 0), Vector3(0.6, 1.8, 0.6), wcol.darkened(0.1), Basis.IDENTITY, L["plaster"], 1.0)
	if bool(fa.get("alero_tejas", false)):
		bld.add_box(Vector3(fmid.x, top - 0.15, fmid.y) + n3 * (0.55 + front_back * 0.0), Vector3(length + 0.3, 0.12, 1.4),
			Color(0.95, 0.9, 0.85), bs * Basis(Vector3.RIGHT, 0.35), L["roof_tiles"], 1.0)
	if bool(fa.get("murito", false)):
		var m0 := P.p(0.3, 0.15, base)
		var m1 := P.p(length - 0.3, 0.15, base)
		var mm := (m0 + m1) * 0.5
		bld.add_box(mm + Vector3(0, 0.35, 0), Vector3(length - 0.6, 0.7, 0.25), wall, bs, L["plaster"], 2.0)
		cut.add_quad_uv(m0 + Vector3(0, 0.7, 0), m1 + Vector3(0, 0.7, 0), m1 + Vector3(0, 1.6, 0), m0 + Vector3(0, 1.6, 0), n3,
			Color(0.25, 0.35, 0.28), L["reja"], 0.0, length - 0.6, 0.0, 1.0)
		for um: float in [0.3, length * 0.5, length - 0.3]:
			bld.add_box(P.p(um, 0.15, base + 0.8), Vector3(0.4, 1.6, 0.4), wall, bs, L["plaster"], 2.0)
		boxes.append([mm + Vector3(0, 0.8, 0), Vector3(length - 0.6, 1.6, 0.3), yaw])
	if bool(fa.get("baranda_techo", false)):
		var r0 := P.p(0.0, 0.1, top)
		var r1 := P.p(length, 0.1, top)
		cut.add_quad_uv(r0, r1, r1 + Vector3.UP, r0 + Vector3.UP, n3, Color(0.4, 0.4, 0.42), L["reja"], 0.0, length, 0.0, 1.0)
		bld.add_box((r0 + r1) * 0.5 + Vector3(0, 1.0, 0), Vector3(length, 0.06, 0.06), Color(0.45, 0.45, 0.47), bs, L["metal"], 1.0)
	if bool(fa.get("techo_verde", false)):
		var k := maxi(3, int(blen / 1.6))
		for s in k:
			var pp := P.p(nu0 + (float(s) + 0.5) / k * blen, 0.8, top)
			bld.add_cylinder(pp, 0.45, 0.7, 6, Color(0.42, 0.6, 0.32), L["leaves"], Color(0.5, 0.68, 0.38))
	if fa.has("franja"):
		var fz: Dictionary = fa["franja"]
		var fy := top - 0.65
		var fp := Vector3(fmid.x, fy, fmid.y) + n3 * 0.1
		bld.add_box(fp, Vector3(length + 0.1, 1.1, 0.18), _c(fz.get("c")), bs, L["plain"])
		if fz.has("linea"):
			bld.add_box(Vector3(fmid.x, yg + 0.05, fmid.y) + n3 * 0.12, Vector3(length, 0.16, 0.2), _c(fz["linea"]), bs, L["plain"])
		var txt := str(fz.get("t", ""))
		if txt != "":
			labels.append({"pos": fp + n3 * 0.1, "basis": bs, "text": txt, "size": 64,
				"px": clampf(length * 0.45 / (0.56 * 64.0 * txt.length()), 0.006, 0.014), "color": _c(fz.get("fg", "#ffffff"))})
	if fa.has("letras"):
		var lt: Dictionary = fa["letras"]
		var txt := str(lt["t"])
		var px := clampf(blen * 0.85 / (0.62 * 96.0 * txt.length()), 0.005, 0.016)
		labels.append({"kind": "text3d", "pos": Vector3(bmid.x, top - 0.75, bmid.y) + n3 * 0.2, "basis": bs, "text": txt,
			"size": 96, "px": px, "depth": 0.12, "color": _c(lt.get("c", "#ffffff"))})
	if fa.has("lona"):
		var ln: Dictionary = fa["lona"]
		var lp := Vector3(fmid.x, yg + (top - yg) * 0.55, fmid.y) + n3 * 1.05
		bld.add_box(lp, Vector3(length * 0.92, 1.3, 0.04), _c(ln.get("bg")), bs, L["plain"])
		var t2 := str(ln.get("t", ""))
		labels.append({"pos": lp + n3 * 0.03, "basis": bs, "text": t2, "size": 48,
			"px": clampf(length * 0.8 / (0.56 * 48.0 * t2.length()), 0.004, 0.014), "color": _c(ln.get("fg", "#ffffff"))})
	for dv: Variant in fa.get("detalles", []):
		_detail(bld, cut, boxes, labels, P, dv, base, bs, n3, yaw, L)
	if bool(fa.get("puente", false)):
		_bridge(bld, P, locs, base, L)


## Pieza suelta de un frente, en metros: u = a lo largo (desde 'a'), y = altura, d = hacia la calle desde la pared.
## Formato en docs/correcciones.md ("detalles"). Sirve para cualquier comercio relevado.
## Medianera con algo de vida: humedad al pie, cenefa, bajada de agua, aire acondicionado y ventiluz.
static func _blind_wall(bld: Meshes.Builder, P: Fr, u0: float, u1: float, b0: float, b1: float, out: Vector2, base: float, h: float,
		col: Color, seed_v: int, L: Dictionary) -> void:
	var a3 := P.p(u0, b0, base)
	var b3 := P.p(u1, b1, base)
	var ln := a3.distance_to(b3)
	if ln < 2.5:
		return
	var o := Vector3(out.x, 0, out.y)
	var x := (b3 - a3) / ln
	var bs := CellBuilder.basis_to(out)
	var up := Vector3.UP
	var damp := 0.45 + 0.1 * (seed_v % 4)
	bld.add_quad(a3 + o * 0.015, b3 + o * 0.015, b3 + o * 0.015 + up * damp, a3 + o * 0.015 + up * damp, o, col * 0.72, L["plaster"], 2.0)
	bld.add_box((a3 + b3) * 0.5 + up * (h + 0.04), Vector3(ln, 0.1, 0.24), col * 0.75, bs, L["concrete"])
	var at := a3 + x * ln * (0.2 + 0.15 * (seed_v % 3))
	bld.add_box(at + o * 0.06 + up * h * 0.5, Vector3(0.1, h - 0.1, 0.1), Color(0.62, 0.62, 0.6), bs, L["plain"])
	if seed_v % 5 < 3:
		var ac := a3 + x * ln * 0.68 + up * minf(2.7, h - 0.7)
		bld.add_box(ac + o * 0.19, Vector3(0.82, 0.56, 0.32), Color(0.86, 0.86, 0.83), bs, L["plain"])
		bld.add_box(ac + o * 0.355 - x * 0.12, Vector3(0.46, 0.46, 0.02), Color(0.3, 0.31, 0.32), bs, L["plain"])
		bld.add_box(ac + o * 0.16 - up * 0.33, Vector3(0.7, 0.05, 0.3), Color(0.35, 0.33, 0.31), bs, L["plain"])
	if seed_v % 4 < 3 and ln > 5.0:
		var v := a3 + x * ln * 0.48 + up * 2.15
		bld.add_box(v + o * 0.03, Vector3(1.0, 0.6, 0.06), Color(0.9, 0.9, 0.87), bs, L["plain"])
		bld.add_box(v + o * 0.065, Vector3(0.86, 0.46, 0.02), Color(0.2, 0.25, 0.29), bs, L["plain"])


static func _detail(bld: Meshes.Builder, cut: Meshes.Builder, boxes: Array, labels: Array, P: Fr, e: Dictionary,
		base: float, bs: Basis, n3: Vector3, yaw: float, L: Dictionary) -> void:
	var col := _c(e.get("c"))
	var tex := str(e.get("tex", "plain"))
	var lay: int = L[tex] if L.has(tex) else Meshes.layer(tex)
	var uu: Array = e["u"]
	var u0 := float(uu[0])
	var u1 := float(uu[1]) if uu.size() > 1 else u0
	match str(e["k"]):
		"caja":
			var y: Array = e["y"]
			var d: Array = e["d"]
			var c := P.p((u0 + u1) * 0.5, -(float(d[0]) + float(d[1])) * 0.5, base + (float(y[0]) + float(y[1])) * 0.5)
			var size := Vector3(u1 - u0, float(y[1]) - float(y[0]), float(d[1]) - float(d[0]))
			bld.add_box(c, size, col, bs, lay, 1.0)
			if bool(e.get("choca", false)):
				boxes.append([c, size, yaw])
			else:
				CellBuilder.maybe_solid(boxes, c, size, yaw, base)
		"panel":
			var y: Array = e["y"]
			_panel(bld, P, u0, u1, -float(e.get("d", 0.0)), base + float(y[0]), base + float(y[1]), col, lay, n3, float(e.get("rep", 1.0)))
		"toldo":
			var y := base + float(e["y"])
			var out := float(e["sale"])
			var drop := float(e["cae"])
			var w := u1 - u0
			var um := (u0 + u1) * 0.5
			bld.add_box(P.p(um, -out * 0.5, y - drop * 0.5), Vector3(w, 0.05, Vector2(out, drop).length()), col,
				bs * Basis(Vector3.RIGHT, atan2(drop, out)), lay)
			bld.add_box(P.p(um, -out, y - drop), Vector3(w, 0.07, 0.07), _c(e.get("barra"), Color(0.85, 0.85, 0.83)), bs, L["plain"])
			var fal := float(e.get("faldon", 0.3))
			bld.add_box(P.p(um, -out, y - drop - fal * 0.5), Vector3(w, fal, 0.03), _c(e.get("c2"), col), bs, lay)
		"escalera":      # de y[0] en d[0] (calle) a y[1] en d[1]; se sube caminando (rampa de colisión)
			var y: Array = e["y"]
			var d: Array = e["d"]
			var rise := float(y[1]) - float(y[0])
			var run := float(d[0]) - float(d[1])
			var n := maxi(2, roundi(rise / 0.18))
			for i in n:
				var top := base + float(y[0]) + rise * (i + 1) / n
				var dc := float(d[0]) - run * (i + 0.5) / n
				bld.add_box(P.p((u0 + u1) * 0.5, -dc, (base + top) * 0.5), Vector3(u1 - u0, top - base, run / n), col, bs, lay, 1.0)
			var zl := Basis(Vector3.UP, yaw) * Vector3.BACK
			var pitch := atan2(rise, run) * signf(zl.dot(n3))
			var c := P.p((u0 + u1) * 0.5, -(float(d[0]) + float(d[1])) * 0.5, base + (float(y[0]) + float(y[1])) * 0.5 - 0.1)
			boxes.append([c, Vector3(u1 - u0, 0.2, Vector2(run, rise).length()), yaw, pitch])
			CellBuilder.fill_ramp(boxes, boxes[-1], base, INF)
		"techo":         # cumbrera a lo largo del frente (eje u) o hacia adentro (eje d, triángulo a la calle)
			var d: Array = e["d"]
			var y := base + float(e["y"])
			var yt := y + float(e["alto"])
			var b0 := -float(d[0])
			var b1 := -float(d[1])
			var along := str(e.get("eje", "u")) == "u"
			var hip := bool(e.get("cuatro", false))
			var k: Array = [P.p(u0, b1, y), P.p(u1, b1, y), P.p(u1, b0, y), P.p(u0, b0, y)]
			if not along:
				k = [k[1], k[2], k[3], k[0]]
			var a: Vector3 = k[0]
			var b: Vector3 = k[1]
			var c: Vector3 = k[2]
			var g: Vector3 = k[3]
			var off := minf(a.distance_to(g) * 0.5 / a.distance_to(b), 0.5) if hip else 0.0
			var r0 := (a + g) * 0.5 + (b - a) * off + Vector3.UP * (yt - y)
			var r1 := (b + c) * 0.5 - (b - a) * off + Vector3.UP * (yt - y)
			var side := (a - g).normalized() * (yt - y)
			var half := Vector3.UP * a.distance_to(g) * 0.5
			bld.add_quad(a, b, r1, r0, (side + half).normalized(), col, lay, 2.0)
			bld.add_quad(c, g, r0, r1, (half - side).normalized(), col, lay, 2.0)
			var gc := _c(e.get("pared"), col)
			var gl: int = lay if hip else int(L["plaster"])
			var ax := (a - b).normalized()
			var up := Vector3.UP * (0.7 if hip else 0.0)
			bld.add_tri(g, a, r0, (ax + up).normalized(), gc, gl)
			bld.add_tri(b, c, r1, (up - ax).normalized(), gc, gl)
		"vieira":
			var faces: Array = e["d"]
			for i in 2:
				var normal := -n3 if i == 0 else n3
				var center := P.p(u0, -float(faces[i]), base + float(e["y"]))
				_shell(bld, center + normal * 0.02, normal, float(e["r"]), col, _c(e["c2"]), lay)
		"disco":         # círculo plano mirando a la calle
			var r := float(e["r"])
			var c := P.p(u0, -float(e.get("d", 0.05)), base + float(e["y"]))
			var ux := bs * Vector3.RIGHT * float(e.get("oval", 1.0))
			for i in 16:
				var a0 := TAU * i / 16.0
				var a1 := TAU * (i + 1) / 16.0
				bld.add_tri(c, c + (ux * cos(a0) + Vector3.UP * sin(a0)) * r, c + (ux * cos(a1) + Vector3.UP * sin(a1)) * r, n3, col, lay)
		"reja":
			var y: Array = e["y"]
			var back := -float(e.get("d", 0.05))
			cut.add_quad_uv(P.p(u0, back, base + float(y[0])), P.p(u1, back, base + float(y[0])), P.p(u1, back, base + float(y[1])),
				P.p(u0, back, base + float(y[1])), n3, col, L["reja"], 0.0, u1 - u0, 0.0, 1.0)
			if bool(e.get("choca", false)):
				boxes.append([P.p((u0 + u1) * 0.5, back, base + (float(y[0]) + float(y[1])) * 0.5), Vector3(u1 - u0, float(y[1]) - float(y[0]), 0.1), yaw])
			else:
				CellBuilder.maybe_solid(boxes, P.p((u0 + u1) * 0.5, back, base + (float(y[0]) + float(y[1])) * 0.5), Vector3(u1 - u0, float(y[1]) - float(y[0]), 0.1), yaw, base)
		"maceta":
			var d := float(e["d"])
			var y := base + float(e.get("y", 0.0))
			var r := float(e["r"])
			var h := float(e["h"])
			if bool(e.get("redonda", false)):
				bld.add_cylinder(P.p(u0, -d, y), r, h, 8, col, lay)
			else:
				bld.add_box(P.p(u0, -d, y + h * 0.5), Vector3(r * 2.0, h, r * 2.0), col, bs, lay)
			CellBuilder.maybe_solid(boxes, P.p(u0, -d, y + h * 0.5), Vector3(r * 2.0, h, r * 2.0), yaw, base)
			var ph := float(e.get("planta", 0.0))
			var pw := float(e.get("copa", r * 1.5))
			for ang: float in ([0.4, 1.97] if ph > 0.0 else []):
				var ax := bs * Vector3(cos(ang), 0, sin(ang)) * pw
				var c := P.p(u0, -d, y + h - 0.05)
				cut.add_quad_uv(c - ax, c + ax, c + ax + Vector3.UP * ph, c - ax + Vector3.UP * ph, n3,
					Color(0.62, 0.8, 0.5), Meshes.layer("leaf_clump"), 0.0, 1.0, 0.0, 1.0)
		"calco":      # logo de carteles.json: centro, ancho, alto (sin "alto" sale proporcionado) y brillo de noche
			labels.append({"kind": "calco", "name": str(e["n"]), "w": float(e["ancho"]), "h": float(e.get("alto", 0.0)), "luz": float(e.get("luz", 0.5)),
				"pos": P.p(u0, -0.04 - float(e.get("d", 0.0)), base + float(e["y"])),
				"basis": (CellBuilder.basis_to(-P.u) if bool(e.get("lado", false)) else bs) * Basis(Vector3.BACK, deg_to_rad(float(e.get("giro", 0.0))))})
		"texto":
			var t := str(e["t"])
			var fs := 96
			labels.append({"text": t, "size": fs, "color": col, "cursiva": bool(e.get("cursiva", false)),
				"pos": P.p(u0, -0.06 - float(e.get("d", 0.0)), base + float(e["y"])),
				"basis": (CellBuilder.basis_to(-P.u) if bool(e.get("lado", false)) else bs) * Basis(Vector3.BACK, deg_to_rad(float(e.get("giro", 0.0)))),
				"px": float(e["ancho"]) / (0.56 * fs * t.length())})


## Dos siluetas sobre la malla de la celda. Las seis hendiduras se afinan hacia el pie.
static func _shell(bld: Meshes.Builder, center: Vector3, normal: Vector3, r: float, red: Color, gold: Color, lay: int) -> void:
	var rim := PackedVector2Array([Vector2(0, -0.92), Vector2(0.105, -0.86), Vector2(0.60, -0.86),
		Vector2(0.76, -0.43), Vector2(0.99, -0.22)])
	var fan := PackedVector2Array([Vector2(0, -0.76), Vector2(0.09, -0.71), Vector2(0.49, -0.71),
		Vector2(0.64, -0.35), Vector2(0.85, -0.15)])
	for i in 14:
		var angle := deg_to_rad(90.0 - i * 6.5)
		var dir := Vector2(sin(angle), cos(angle))
		rim.append(dir + Vector2(0, -0.05))
		if i in [4, 8, 12]:
			var arc := dir * 0.85 + Vector2(0, -0.05)
			var tangent := Vector2(dir.y, -dir.x) * 0.055
			fan.append(arc + tangent)
			fan.append(Vector2(0.055 + (12 - i) * 0.026, -0.60))
			fan.append(arc - tangent)
		else:
			fan.append(dir * 0.85 + Vector2(0, -0.05))
	rim.append(Vector2(0, 0.95))
	fan.append(Vector2(0, 0.80))
	_mirrored_panel(bld, rim, center, normal, r, red, lay)
	_mirrored_panel(bld, fan, center + normal * 0.015, normal, r, gold, lay)


static func _mirrored_panel(bld: Meshes.Builder, outline: PackedVector2Array, origin: Vector3, normal: Vector3,
		r: float, col: Color, lay: int) -> void:
	for j in range(outline.size() - 2, 0, -1):
		outline.append(Vector2(-outline[j].x, outline[j].y))
	var idx := Geometry2D.triangulate_polygon(outline)
	var axis := Vector3.UP.cross(normal)
	var points := PackedVector3Array()
	for p in outline:
		points.append(origin + (axis * p.x + Vector3.UP * p.y) * r)
	for j in range(0, idx.size(), 3):
		bld.add_tri(points[idx[j]], points[idx[j + 1]], points[idx[j + 2]], normal, col, lay)


static func _wall_layer(mat: String, L: Dictionary) -> int:
	match mat:
		"ladrillo":
			return L["brick"]
		"chapa":
			return Meshes.layer("corrugated")
		"madera":
			return Meshes.layer("slats")
		"panel":
			return L["plain"]
	return L["plaster"]


## Una banda de pared entre y0 e y1 en el frente del local (con la textura del material).
static func _band(bld: Meshes.Builder, P: Fr, u0: float, u1: float, ret: float, y0: float, y1: float,
		col: Color, lay: int, n3: Vector3) -> void:
	if y1 - y0 < 0.02 or u1 - u0 < 0.02:
		return
	bld.add_quad(P.p(u0, ret, y0), P.p(u1, ret, y0), P.p(u1, ret, y1), P.p(u0, ret, y1), n3, col, lay, 2.5)


## Un paño con textura propia (vidrio, cortina, puerta...) apenas adelantado del muro.
static func _panel(bld: Meshes.Builder, P: Fr, u0: float, u1: float, ret: float, y0: float, y1: float,
		col: Color, lay: int, n3: Vector3, rep_u: float = 0.0) -> void:
	var off := ret - 0.03
	var ru := rep_u if rep_u > 0.0 else 1.0
	bld.add_quad_uv(P.p(u0, off, y0), P.p(u1, off, y0), P.p(u1, off, y1), P.p(u0, off, y1), n3, col, lay, 0.0, ru, 0.0, 1.0)


static func _ground(bld: Meshes.Builder, cut: Meshes.Builder, labels: Array, P: Fr, u0: float, u1: float, ret: float,
		base: float, yg: float, fr: String, col: Color, wl: int, n3: Vector3, L: Dictionary, lo: Dictionary) -> void:
	var span := u1 - u0
	var glass := Meshes.layer("glass")
	var gh := minf(yg - base - 0.35, 2.9)
	match fr:
		"pared":
			_band(bld, P, u0, u1, ret, base, yg, col, wl, n3)
		"vidriera", "vidriera_oscura", "puerta_vidrio", "patio":
			var dark := fr == "vidriera_oscura" or fr == "patio"
			var tint := Color(0.5, 0.56, 0.62) if dark else Color(0.92, 0.96, 1.0)
			var pier := minf(0.35, span * 0.08)
			var sill := 0.0 if fr == "puerta_vidrio" else 0.35
			_band(bld, P, u0, u0 + pier, ret, base, yg, col, wl, n3)
			_band(bld, P, u1 - pier, u1, ret, base, yg, col, wl, n3)
			_band(bld, P, u0 + pier, u1 - pier, ret, base, base + sill, col.darkened(0.15), wl, n3)
			_band(bld, P, u0 + pier, u1 - pier, ret, base + sill + gh, yg, col, wl, n3)
			_panel(bld, P, u0 + pier, u1 - pier, ret, base + sill, base + sill + gh, tint, glass, n3, maxf(1.0, (span - 2 * pier) / 2.5))
			# puerta: marco oscuro en el medio
			var dm := (u0 + u1) * 0.5
			bld.add_quad(P.p(dm - 0.5, ret - 0.05, base), P.p(dm + 0.5, ret - 0.05, base), P.p(dm + 0.5, ret - 0.05, base + 0.06),
				P.p(dm - 0.5, ret - 0.05, base + 0.06), Vector3.UP, Color(0.3, 0.3, 0.3), L["plain"])
			for um: float in [dm - 0.55, dm + 0.55]:
				bld.add_quad(P.p(um - 0.04, ret - 0.06, base), P.p(um + 0.04, ret - 0.06, base), P.p(um + 0.04, ret - 0.06, base + 2.3),
					P.p(um - 0.04, ret - 0.06, base + 2.3), n3, Color(0.25, 0.25, 0.27), L["plain"])
		"cortina":
			var pier := 0.3
			_band(bld, P, u0, u0 + pier, ret, base, yg, col, wl, n3)
			_band(bld, P, u1 - pier, u1, ret, base, yg, col, wl, n3)
			_band(bld, P, u0 + pier, u1 - pier, ret, base + 2.7, yg, col, wl, n3)
			_panel(bld, P, u0 + pier, u1 - pier, ret, base, base + 2.7, _c(lo.get("pared_bajo"), Color(0.8, 0.8, 0.82)), Meshes.layer("shutter"), n3, 1.0)
		"reja":
			_band(bld, P, u0, u1, ret, base + 2.8, yg, col, wl, n3)
			_band(bld, P, u0, u0 + 0.3, ret, base, base + 2.8, col, wl, n3)
			_band(bld, P, u1 - 0.3, u1, ret, base, base + 2.8, col, wl, n3)
			_panel(bld, P, u0 + 0.3, u1 - 0.3, ret, base, base + 2.8, Color(0.55, 0.6, 0.65), glass, n3, maxf(1.0, span / 2.5))
			var off := ret - 0.12
			cut.add_quad_uv(P.p(u0 + 0.3, off, base), P.p(u1 - 0.3, off, base), P.p(u1 - 0.3, off, base + 2.8), P.p(u0 + 0.3, off, base + 2.8),
				n3, Color(0.92, 0.92, 0.92), L["reja"], 0.0, (span - 0.6) * 1.2, 0.0, 2.0)
		"puerta", "arco":
			var dw := minf(1.3, span * 0.4)
			var dm := u0 + span * (0.35 if fr == "arco" else 0.5)
			_band(bld, P, u0, dm - dw * 0.5, ret, base, yg, col, wl, n3)
			_band(bld, P, dm + dw * 0.5, u1, ret, base, yg, col, wl, n3)
			_band(bld, P, dm - dw * 0.5, dm + dw * 0.5, ret, base + 2.5, yg, col, wl, n3)
			_panel(bld, P, dm - dw * 0.5, dm + dw * 0.5, ret, base, base + 2.5, Color(0.95, 0.85, 0.75), L["door"], n3)
			if fr == "arco":
				# arco de medio punto sobre la puerta y ventana con reja al costado
				var r := dw * 0.5
				var c := P.p(dm, ret - 0.04, base + 2.5)
				var su: Vector3 = P.p(1.0, 0.0, 0.0) - P.p(0.0, 0.0, 0.0)
				for k in 6:
					var a0 := PI * k / 6.0
					var a1 := PI * (k + 1) / 6.0
					bld.add_tri(c, c + su * cos(a0) * r + Vector3.UP * sin(a0) * r, c + su * cos(a1) * r + Vector3.UP * sin(a1) * r,
						n3, Color(0.45, 0.3, 0.2), L["plain"])
				var wu0 := dm + dw * 0.5 + 0.6
				var wu1 := minf(u1 - 0.4, wu0 + 1.6)
				if wu1 - wu0 > 0.6:
					_panel(bld, P, wu0, wu1, ret, base + 0.9, base + 2.6, Color(0.7, 0.75, 0.8), Meshes.layer("glass"), n3)
					cut.add_quad_uv(P.p(wu0, ret - 0.1, base + 0.9), P.p(wu1, ret - 0.1, base + 0.9), P.p(wu1, ret - 0.1, base + 2.6),
						P.p(wu0, ret - 0.1, base + 2.6), n3, Color(0.3, 0.22, 0.18), L["reja"], 0.0, (wu1 - wu0), 0.0, 1.0)
		"casa":
			# casa antigua: aberturas altas de madera (puerta al medio, ventanas a los lados) con zócalo
			_band(bld, P, u0, u1, ret, base, yg, col, wl, n3)
			_band(bld, P, u0, u1, ret - 0.02, base, base + 0.6, col.darkened(0.12), wl, n3)
			var k := maxi(2, int(span / 3.2))
			for i in k:
				var cu := u0 + span * (float(i) + 0.5) / k
				var ow := 1.15
				var y1 := base + minf(2.9, yg - base - 0.3)
				_panel(bld, P, cu - ow * 0.5, cu + ow * 0.5, ret, base + (0.0 if i == k / 2 else 0.6), y1,
					Color(0.85, 0.7, 0.55), L["door"], n3)
				bld.add_quad(P.p(cu - ow * 0.6, ret - 0.06, y1), P.p(cu + ow * 0.6, ret - 0.06, y1),
					P.p(cu + ow * 0.6, ret - 0.06, y1 + 0.25), P.p(cu - ow * 0.6, ret - 0.06, y1 + 0.25), n3, col.lightened(0.18), wl, 2.5)
		"ventanas":
			_band(bld, P, u0, u1, ret, base, yg, col, wl, n3)
			var k := maxi(1, int(span / 3.0))
			for i in k:
				var cu := u0 + span * (float(i) + 0.5) / k
				var ow := minf(2.2, span / k - 0.6)
				_panel(bld, P, cu - ow * 0.5, cu + ow * 0.5, ret, base + 0.9, base + 2.6, Color(0.6, 0.66, 0.72), Meshes.layer("glass"), n3)
		_:
			_band(bld, P, u0, u1, ret, base, yg, col, wl, n3)


static func _upper(bld: Meshes.Builder, cut: Meshes.Builder, P: Fr, u0: float, u1: float, ret: float, y0: float, y1: float,
		plantas: int, fa: Dictionary, col: Color, wl: int, n3: Vector3, L: Dictionary, patio: bool) -> void:
	if y1 - y0 < 0.05:
		return
	var arriba := str(fa.get("arriba", "")) if plantas >= 2 and not patio else ""
	var span := u1 - u0
	match arriba:
		"cinta":
			_band(bld, P, u0, u1, ret, y0, y0 + 0.9, col, wl, n3)
			_band(bld, P, u0, u1, ret, y0 + 2.5, y1, col, wl, n3)
			_panel(bld, P, u0, u1, ret, y0 + 0.9, y0 + 2.5, Color(0.6, 0.66, 0.72), Meshes.layer("glass"), n3, maxf(1.0, span / 3.0))
		"ventanas", "balcon":
			_band(bld, P, u0, u1, ret, y0, y1, col, wl, n3)
			var k := maxi(1, int(span / 3.0))
			for i in k:
				var cu := u0 + span * (float(i) + 0.5) / k
				var ow := minf(1.6, span / k - 0.6)
				if arriba == "balcon":
					_panel(bld, P, cu - ow * 0.5, cu + ow * 0.5, ret, y0 + 0.15, y0 + 2.4, Color(0.85, 0.72, 0.6), L["door"], n3)
				else:
					_panel(bld, P, cu - ow * 0.5, cu + ow * 0.5, ret, y0 + 0.9, y0 + 2.3, Color(0.65, 0.7, 0.75), Meshes.layer("glass"), n3)
			if arriba == "balcon":
				var mid := (P.p(u0, ret, y0) + P.p(u1, ret, y0)) * 0.5
				var bs := CellBuilder.basis_to(Vector2(n3.x, n3.z))
				bld.add_box(mid + n3 * 0.55 + Vector3(0, 0.08, 0), Vector3(span * 0.9, 0.16, 1.1), col.lightened(0.1), bs, wl, 2.5)
				var r0 := P.p(u0 + span * 0.05, ret, y0 + 0.16) + n3 * 1.05
				var r1 := P.p(u1 - span * 0.05, ret, y0 + 0.16) + n3 * 1.05
				cut.add_quad_uv(r0, r1, r1 + Vector3.UP * 0.95, r0 + Vector3.UP * 0.95, n3, Color(0.3, 0.3, 0.32), L["reja"], 0.0, span * 0.9, 0.0, 1.0)
		"listones":
			var sc := _c(fa.get("arriba_color"), Color(0.8, 0.65, 0.45))
			_band(bld, P, u0, u1, ret, y0, y1, col, wl, n3)
			_panel(bld, P, u0, u1, ret - 0.1, y0 + 0.25, y1 - 0.35, sc, Meshes.layer("slats"), n3, maxf(1.0, span / 2.0))
		_:
			_band(bld, P, u0, u1, ret, y0, y1, col, wl, n3)


## Pasarela de reticulado metálico (Estación Villa Anita): cruza sobre el patio, a lo largo del frente.
static func _bridge(bld: Meshes.Builder, P: Fr, locs: Array, base: float, L: Dictionary) -> void:
	for lv: Variant in locs:
		var lo: Dictionary = lv
		if str(lo.get("frente", "")) != "patio":
			continue
		var u0 := float(lo["u0"]) - 0.5
		var u1 := float(lo["u1"]) + 0.5
		var back := float(lo.get("retiro", 6.0)) + 2.0
		var y0 := base + 5.0
		var y1 := base + 6.6
		var grey := Color(0.42, 0.44, 0.46)
		var a0 := P.p(u0, back, 0.0)
		var a1 := P.p(u1, back, 0.0)
		var dir := a1 - a0
		var ln := dir.length()
		var fwd := Vector2(dir.x, dir.z) / ln
		var bs := CellBuilder.basis_to(Vector2(-fwd.y, fwd.x))
		var mid := (a0 + a1) * 0.5
		var across := Vector3(-fwd.y, 0, fwd.x)
		bld.add_box(Vector3(mid.x, y0, mid.z), Vector3(ln, 0.2, 2.4), grey.darkened(0.2), bs, L["metal"], 1.0)
		for side: float in [-1.15, 1.15]:
			var o := across * side
			bld.add_box(Vector3(mid.x, y0 + 0.1, mid.z) + o, Vector3(ln, 0.14, 0.14), grey, bs, L["metal"], 1.0)
			bld.add_box(Vector3(mid.x, y1, mid.z) + o, Vector3(ln, 0.14, 0.14), grey, bs, L["metal"], 1.0)
			var k := maxi(3, int(ln / 1.6))
			for i in k:
				var t0 := float(i) / k
				var t1 := float(i + 1) / k
				var p0 := a0.lerp(a1, t0) + o
				var p1 := a0.lerp(a1, t1) + o
				var lo2 := Vector3(p0.x, y0 + 0.1, p0.z)
				var hi2 := Vector3(p1.x, y1, p1.z)
				if i % 2 == 1:
					lo2 = Vector3(p1.x, y0 + 0.1, p1.z)
					hi2 = Vector3(p0.x, y1, p0.z)
				var dv := hi2 - lo2
				var cen := (lo2 + hi2) * 0.5
				var bx := Basis.looking_at(dv.normalized(), across.cross(dv).normalized() if absf(dv.normalized().dot(Vector3.UP)) < 0.99 else Vector3.FORWARD)
				bld.add_box(cen, Vector3(0.1, 0.1, dv.length()), grey, bx, L["metal"], 1.0)
				bld.add_box(Vector3(p0.x, (y0 + y1) * 0.5, p0.z), Vector3(0.1, y1 - y0, 0.1), grey, Basis.IDENTITY, L["metal"], 1.0)
