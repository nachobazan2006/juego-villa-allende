class_name Props
extends RefCounted
## Objetos de hitos cargados a mano (data/corrections/<zona>/landmarks.json): arcos, aros, torres,
## calesita, juegos, escalones y el cartel de la ciudad. Todos low-poly en la malla de la celda.
## 'yaw' (de los datos) es el ángulo de la dirección "adelante" en el plano (x, z).

static func add(bld: Meshes.Builder, cut: Meshes.Builder, boxes: Array, labels: Array, p: Dictionary,
		styles: CellBuilder.Styles, center: Vector2, m: Vector2) -> void:
	var L := styles.L
	var ty := str(p["type"])
	if ty == "barrier":
		_barrier(bld, boxes, p, center, m, L)
		return
	if ty == "steps":
		_steps(bld, boxes, p, center, m, L)
		return
	if ty in ["strip", "loop_rail", "post", "rock", "tall_grass"]:
		BorderProps.add(bld, cut, boxes, p, center, m)
		return
	if ty == "piezas":
		Piezas.add(bld, boxes, labels, p, center, m, cut)
		return
	var pa: Array = p["pos"]
	var pos2 := Vector2(float(pa[0]), float(pa[1])) * m
	var y := Terrain.height_at(pos2.x + center.x, pos2.y + center.y)
	var yaw := float(p.get("yaw", 0.0))
	var fwd := Vector2(cos(yaw), sin(yaw)) * m
	var bs := CellBuilder.basis_to(fwd)
	var o := Vector3(pos2.x, y, pos2.y)
	var white := Color(0.95, 0.95, 0.95)
	match ty:
		"totem":      # cartel alto con texto simple, sin logos
			var th := float(p.get("h", 8.0))
			var tw := float(p.get("w", 3.0))
			var tc := Color.html(str(p["c"]))
			bld.add_box(o + Vector3(0, th * 0.35, 0), Vector3(0.5, th * 0.7, 0.35), Color(0.78, 0.78, 0.78), bs, L["metal"], 1.0)
			bld.add_box(o + Vector3(0, th - 1.3, 0), Vector3(tw, 2.6, 0.45), tc, bs, L["plain"])
			boxes.append([o + Vector3(0, th * 0.35, 0), Vector3(0.5, th * 0.7, 0.5), 0.0])
			for sgn: float in [1.0, -1.0]:
				var lines: PackedStringArray = str(p["t"]).split("|")
				for k in lines.size():
					labels.append({"pos": o + Vector3(0, th - 1.3 + (lines.size() - 1) * 0.4 - k * 0.8, 0) + Vector3(fwd.x, 0, fwd.y).normalized() * 0.24 * sgn,
						"basis": CellBuilder.basis_to(fwd * sgn), "text": lines[k], "size": 64,
						"px": minf(0.011, tw * 0.9 / (lines[k].length() * 42.0)), "color": Color.html(str(p.get("ct", "#ffffff")))})
		"goal":
			var small := bool(p.get("small", false))
			var w := 3.0 if small else 7.3
			var h := 2.0 if small else 2.44
			for sx: float in [-0.5, 0.5]:
				bld.add_box(o + bs * Vector3(w * sx, h * 0.5, 0), Vector3(0.12, h, 0.12), white, bs, L["metal"], 1.0)
				bld.add_box(o + bs * Vector3(w * sx, 0.06, -1.0), Vector3(0.08, 0.08, 2.0), white, bs, L["metal"], 1.0)
			bld.add_box(o + bs * Vector3(0, h, 0), Vector3(w + 0.12, 0.12, 0.12), white, bs, L["metal"], 1.0)
		"hoop":
			# poste detrás del tablero, brazo y tablero blanco con aro naranja (como en la foto)
			# poste ancho calado (dos largueros con travesaños) + brazo inclinado hacia el tablero (como en los videos)
			for sx: float in [-0.2, 0.2]:
				bld.add_box(o + bs * Vector3(sx, 1.5, -1.7), Vector3(0.1, 3.0, 0.3), white, bs, L["plain"])
			for yy: float in [0.4, 1.0, 1.6, 2.2, 2.8]:
				bld.add_box(o + bs * Vector3(0, yy, -1.7), Vector3(0.4, 0.12, 0.3), white, bs, L["plain"])
			bld.add_box(o + bs * Vector3(0, 3.2, -1.1), Vector3(0.36, 0.2, 1.45), white, bs * Basis(Vector3.RIGHT, 0.5), L["plain"])
			bld.add_box(o + bs * Vector3(0, 3.45, -0.25), Vector3(0.3, 0.16, 0.5), white, bs, L["plain"])
			# tablero de acrílico: marco blanco y paño gris azulado claro
			for sx: float in [-0.88, 0.88]:
				bld.add_box(o + bs * Vector3(sx, 3.4, 0), Vector3(0.06, 1.05, 0.06), white, bs, L["plain"])
			for yy: float in [2.9, 3.9]:
				bld.add_box(o + bs * Vector3(0, yy, 0), Vector3(1.8, 0.06, 0.06), white, bs, L["plain"])
			bld.add_box(o + bs * Vector3(0, 3.4, 0), Vector3(1.7, 0.95, 0.02), Color(0.7, 0.76, 0.8), bs, L["plain"])
			bld.add_box(o + bs * Vector3(0, 3.2, 0.03), Vector3(0.6, 0.45, 0.02), white, bs, L["plain"])
			boxes.append([o + bs * Vector3(0, 1.5, -1.7), Vector3(0.5, 3.0, 0.4), atan2(-fwd.y, fwd.x)])
			var r := o + bs * Vector3(0, 3.05, 0.3)
			for k in 4:
				var a := TAU * k / 4.0
				bld.add_box(r + bs * Vector3(cos(a) * 0.22, 0, sin(a) * 0.22), Vector3(0.3, 0.03, 0.03),
					Color(0.95, 0.45, 0.1), bs * Basis(Vector3.UP, a + PI * 0.5), L["plain"])
		"agency_tower":
			var h := float(p.get("h", 4.0))
			bld.add_box(o + Vector3(0, h * 0.5, 0), Vector3(1.8, h, 1.8), Color(0.2, 0.4, 0.75), bs, L["plaster"], 2.0)
			bld.add_box(o + Vector3(0, h + 0.15, 0), Vector3(2.2, 0.3, 2.2), white, bs, L["plain"])
			boxes.append([o + Vector3(0, h * 0.5, 0), Vector3(1.8, h, 1.8), atan2(-fwd.y, fwd.x)])
			var txt := str(p.get("text", ""))
			for k in 4:
				var dir := fwd.rotated(PI * 0.5 * k)
				var b2 := CellBuilder.basis_to(dir)
				labels.append({"pos": o + Vector3(0, h - 0.6, 0) + Vector3(dir.x, 0, dir.y) * 0.92, "basis": b2,
					"text": txt.replace(" ", "\n"), "size": 40, "px": 0.008, "color": Color.WHITE})
		"sports_office":
			# planta baja blanca con lonas; planta alta vidriada con marco blanco; techo de chapa a dos aguas que vuela
			var wd := 4.4
			var dp := 4.0
			bld.add_box(o + Vector3(0, 1.4, 0), Vector3(wd, 2.8, dp), Color(0.93, 0.93, 0.92), bs, L["plaster"], 2.0)
			bld.add_box(o + Vector3(0, 2.95, 0), Vector3(wd + 0.3, 0.3, dp + 0.3), Color(0.95, 0.95, 0.95), bs, L["plain"])
			bld.add_box(o + Vector3(0, 4.3, 0), Vector3(wd, 2.4, dp), Color(0.95, 0.95, 0.95), bs, L["plain"])
			for k in 4:
				var dir := fwd.rotated(PI * 0.5 * k)
				var half := (dp if k % 2 == 0 else wd) * 0.5 + 0.02
				var wide := (wd if k % 2 == 0 else dp) - 0.5
				var b2 := CellBuilder.basis_to(dir)
				bld.add_box(o + Vector3(dir.x, 0, dir.y) * half + Vector3(0, 4.3, 0), Vector3(wide, 1.8, 0.04),
					Color(0.55, 0.65, 0.72), b2, L["window"], 1.0)
				# lona azul con letras en planta baja (frente y lado de la pista)
				if k < 2:
					bld.add_box(o + Vector3(dir.x, 0, dir.y) * (half + 0.02) + Vector3(0, 2.2, 0), Vector3(wide, 0.6, 0.03),
						Color(0.92, 0.94, 0.97), b2, L["plain"])
					labels.append({"pos": o + Vector3(dir.x, 0, dir.y) * (half + 0.06) + Vector3(0, 2.2, 0), "basis": b2,
						"text": str(p.get("text", "")), "size": 40, "px": 0.0075, "color": Color(0.1, 0.25, 0.6)})
			bld.add_box(o + bs * Vector3(0, 1.05, dp * 0.5 + 0.02), Vector3(0.9, 2.1, 0.04), Color(0.3, 0.3, 0.32), bs, L["plain"])
			# techo a dos aguas (cumbrera a lo largo de 'fwd'), alero de 0,5 m
			var rh := 1.2
			var ex := wd * 0.5 + 0.5
			var ez := dp * 0.5 + 0.5
			var base := o + Vector3(0, 5.5, 0)
			var gray := Color(0.62, 0.64, 0.66)
			for sx: float in [-1.0, 1.0]:
				var e0 := base + bs * Vector3(sx * ex, 0, -ez)
				var e1 := base + bs * Vector3(sx * ex, 0, ez)
				var r0 := base + bs * Vector3(0, rh, -ez)
				var r1 := base + bs * Vector3(0, rh, ez)
				var n := (bs * Vector3(sx * rh, ex, 0)).normalized()
				bld.add_quad(e0, e1, r1, r0, n, gray, L["metal"])
				bld.add_quad(r0, r1, e1, e0, -n, gray, L["metal"])
			for sz: float in [-1.0, 1.0]:
				var g0 := base + bs * Vector3(-wd * 0.5, 0, sz * dp * 0.5)
				var g1 := base + bs * Vector3(wd * 0.5, 0, sz * dp * 0.5)
				var ga := base + bs * Vector3(0, rh * (wd * 0.5) / ex, sz * dp * 0.5)
				var gn := bs * Vector3(0, 0, sz)
				bld.add_tri(g0, g1, ga, gn, Color(0.95, 0.95, 0.95), L["plain"])
				bld.add_tri(ga, g1, g0, -gn, Color(0.95, 0.95, 0.95), L["plain"])
			bld.add_box(o + bs * Vector3(wd * 0.5 + 0.25, 4.0, 1.0), Vector3(0.4, 0.6, 0.8), Color(0.9, 0.9, 0.9), bs, L["metal"], 1.0)
			boxes.append([o + Vector3(0, 2.8, 0), Vector3(wd, 5.6, dp), atan2(-fwd.y, fwd.x)])
		"bocce":
			# cancha de bochas: piso de tierra compactada hundido a la vista, bordes de cemento y cabeceras en rampa
			var ln := float(p.get("len", 22.0))
			var wd := float(p.get("wid", 4.5))
			var cc := Color(0.88, 0.88, 0.86)
			bld.add_box(o + Vector3(0, 0.02, 0), Vector3(wd, 0.04, ln), Color(0.42, 0.42, 0.44), bs, L["asphalt"], 1.0)
			for k in 5:
				var zz := -ln * 0.5 + ln * float(k + 1) / 6.0
				bld.add_box(o + bs * Vector3(0, 0.045, zz), Vector3(wd, 0.01, 0.06), Color(0.95, 0.95, 0.95), bs, L["plain"])
			bld.add_box(o + bs * Vector3(0, 0.45, -ln * 0.5 + 0.08), Vector3(wd, 0.9, 0.12), Color(0.6, 0.42, 0.28), bs, L["bark"], 1.0)
			for sx: float in [-1.0, 1.0]:
				# lateral en bisel: cara inclinada hacia la cancha + tapa
				var a0 := o + bs * Vector3(sx * wd * 0.5, 0.04, -ln * 0.5)
				var a1 := o + bs * Vector3(sx * wd * 0.5, 0.04, ln * 0.5)
				var b0 := o + bs * Vector3(sx * (wd * 0.5 + 0.5), 0.55, -ln * 0.5)
				var b1 := o + bs * Vector3(sx * (wd * 0.5 + 0.5), 0.55, ln * 0.5)
				var nn := (bs * Vector3(-sx * 0.5, 0.5, 0)).normalized()
				bld.add_quad(a0, a1, b1, b0, nn, cc, L["concrete"])
				bld.add_quad(b0, b1, a1, a0, nn, cc, L["concrete"])
				bld.add_box(o + bs * Vector3(sx * (wd * 0.5 + 0.7), 0.28, 0), Vector3(0.4, 0.56, ln), cc, bs, L["concrete"], 1.5)
				boxes.append([o + bs * Vector3(sx * (wd * 0.5 + 0.5), 0.28, 0), Vector3(0.8, 0.56, ln), atan2(-fwd.y, fwd.x)])
				if sx < 0:
					continue  # la punta norte tiene tabla de madera
				# cabecera inclinada (como en la foto)
				var e0 := o + bs * Vector3(-wd * 0.5 - 0.4, 0.0, sx * ln * 0.5)
				var e1 := o + bs * Vector3(wd * 0.5 + 0.4, 0.0, sx * ln * 0.5)
				var e2 := o + bs * Vector3(wd * 0.5 + 0.4, 1.0, sx * (ln * 0.5 + 1.6))
				var e3 := o + bs * Vector3(-wd * 0.5 - 0.4, 1.0, sx * (ln * 0.5 + 1.6))
				var nr := (bs * Vector3(0, 1.6, -sx * 1.0)).normalized()
				bld.add_quad(e0, e1, e2, e3, nr, cc, L["concrete"])
				bld.add_quad(e3, e2, e1, e0, nr, cc, L["concrete"])
				bld.add_box(o + bs * Vector3(0, 0.5, sx * (ln * 0.5 + 1.75)), Vector3(wd + 0.8, 1.0, 0.3), cc, bs, L["concrete"], 1.5)
		"old_station":
			# vieja estación: largo bajo, una punta con salón vidriado de hierro negro, el resto blanco y ladrillo,
			# techo blanco a dos aguas con "VILLA ALLENDE" en el borde
			var ln := float(p.get("len", 24.0))
			var dp := float(p.get("dep", 8.0))
			var wh := 3.4
			var blk := Color(0.12, 0.12, 0.13)
			var gl := ln * 0.33
			# salón vidriado (punta norte)
			var gc := o + bs * Vector3(0, wh * 0.5, -ln * 0.5 + gl * 0.5)
			bld.add_box(gc, Vector3(dp - 0.1, wh, gl - 0.1), Color(0.3, 0.38, 0.42), bs, L["plain"])
			for k in 7:
				var zz := -ln * 0.5 + gl * float(k) / 6.0
				for sx: float in [-1.0, 1.0]:
					bld.add_box(o + bs * Vector3(sx * dp * 0.5, wh * 0.5, zz), Vector3(0.1, wh, 0.1), blk, bs, L["metal"], 1.0)
			for yy: float in [1.1, 2.2, wh]:
				for sx: float in [-1.0, 1.0]:
					bld.add_box(o + bs * Vector3(sx * dp * 0.5, yy, -ln * 0.5 + gl * 0.5), Vector3(0.08, 0.08, gl), blk, bs, L["metal"], 1.0)
			# resto: mitad blanco, mitad ladrillo
			var rest := ln - gl
			var wl := rest * 0.0
			bld.add_box(o + bs * Vector3(0, wh * 0.5, -ln * 0.5 + gl + rest * 0.5), Vector3(dp, wh, rest), Color(0.7, 0.52, 0.46), bs, L["brick"], 2.0)
			bld.add_box(o + bs * Vector3(0, wh - 0.15, -ln * 0.5 + gl + rest * 0.5), Vector3(dp + 0.08, 0.3, rest + 0.08), Color(0.95, 0.95, 0.93), bs, L["plain"])
			# galería hacia el parque (oeste): alero sobre columnas finas
			var pz0 := -ln * 0.5 + gl
			var pdep := float(p.get("porch", 2.6))
			var ph := 3.0
			bld.add_box(o + bs * Vector3(-dp * 0.5 - pdep * 0.5, ph, pz0 + rest * 0.5), Vector3(pdep, 0.12, rest), Color(0.9, 0.9, 0.88), bs * Basis(Vector3.FORWARD, 0.08), L["roof_flat"], 1.0)
			var ncol := int(rest / 3.0)
			for k in ncol + 1:
				var zz := pz0 + rest * float(k) / float(ncol)
				bld.add_box(o + bs * Vector3(-dp * 0.5 - pdep + 0.15, ph * 0.5, zz), Vector3(0.14, ph, 0.14), Color(0.92, 0.92, 0.9), bs, L["plain"])
			bld.add_box(o + bs * Vector3(-dp * 0.5 - pdep * 0.5, 0.06, pz0 + rest * 0.5), Vector3(pdep, 0.12, rest), Color(0.8, 0.79, 0.76), bs, L["concrete"], 1.0)
			# casita blanca a dos aguas en la punta sur, con puerta verde y aire acondicionado (opcional)
			var with_annex := str(p.get("annex", "south")) == "south"
			var hc := o + bs * Vector3(0, 0, ln * 0.5 + 3.2)
			if with_annex:
				_white_house(bld, boxes, hc, bs, fwd, 6.0, 6.0, 3.0, L)
			for sx: float in [-1.0, 1.0]:
				for k in 3:
					var zz := -ln * 0.5 + gl + wl + (rest - wl) * (float(k) + 0.5) / 3.0
					bld.add_box(o + bs * Vector3(sx * (dp * 0.5 + 0.02), 1.6, zz), Vector3(0.04, 1.6, 0.9), Color(0.2, 0.2, 0.22), bs, L["plain"])
				bld.add_box(o + bs * Vector3(sx * (dp * 0.5 + 0.02), 1.05, -ln * 0.5 + gl + rest * 0.1), Vector3(0.04, 2.1, 1.1), Color(0.3, 0.22, 0.16), bs, L["plain"])
			# techo blanco a dos aguas (cumbrera a lo largo), alero 0,8
			var ex := dp * 0.5 + 0.8
			var ez := ln * 0.5 + 0.4
			var rb := o + Vector3(0, wh, 0)
			var rw := Color(0.93, 0.93, 0.92)
			for sx: float in [-1.0, 1.0]:
				var e0 := rb + bs * Vector3(sx * ex, -0.2, -ez)
				var e1 := rb + bs * Vector3(sx * ex, -0.2, ez)
				var r0 := rb + bs * Vector3(0, 1.0, -ez)
				var r1 := rb + bs * Vector3(0, 1.0, ez)
				var n := (bs * Vector3(sx * 1.2, ex, 0)).normalized()
				bld.add_quad(e0, e1, r1, r0, n, rw, L["roof_flat"])
				bld.add_quad(r0, r1, e1, e0, n, rw, L["roof_flat"])
				# cartel en el faldón (letras grandes), mirando hacia afuera e inclinado como el techo
				var side3 := bs * Vector3(sx, 0, 0)
				var lb := CellBuilder.basis_to(Vector2(side3.x, side3.z)) * Basis(Vector3.RIGHT, -0.55)
				labels.append({"kind": "text3d", "pos": rb + bs * Vector3(sx * ex * 0.55, 0.45, 0) + side3 * 0.06, "basis": lb,
					"text": str(p.get("text", "VILLA ALLENDE")), "size": 64, "px": 0.03, "depth": 0.05, "color": Color(0.55, 0.55, 0.57)})
			for sz: float in [-1.0, 1.0]:
				var g0 := rb + bs * Vector3(-dp * 0.5, 0, sz * ln * 0.5)
				var g1 := rb + bs * Vector3(dp * 0.5, 0, sz * ln * 0.5)
				var ga := rb + bs * Vector3(0, 0.9, sz * ln * 0.5)
				var gn := bs * Vector3(0, 0, sz)
				bld.add_tri(g0, g1, ga, gn, rw, L["plain"])
				bld.add_tri(ga, g1, g0, -gn, rw, L["plain"])
			bld.add_box(o + bs * Vector3(dp * 0.5 + 0.25, 2.6, ln * 0.1), Vector3(0.4, 0.6, 0.8), Color(0.92, 0.92, 0.92), bs, L["metal"], 1.0)
			boxes.append([o + Vector3(0, wh * 0.5, 0), Vector3(dp, wh, ln), atan2(-fwd.y, fwd.x) + PI * 0.5])
			# cartel "ESTACIÓN" en dos postes, al frente
			var sp := o + bs * Vector3(dp * 0.5 + 5.0, 0, -ln * 0.1)
			for sz: float in [-0.7, 0.7]:
				bld.add_box(sp + bs * Vector3(0, 0.8, sz), Vector3(0.08, 1.6, 0.08), Color(0.3, 0.3, 0.3), bs, L["metal"], 1.0)
			bld.add_box(sp + bs * Vector3(0, 1.45, 0), Vector3(0.06, 0.4, 1.8), Color(0.95, 0.95, 0.95), bs, L["plain"])
			var sideE := bs * Vector3(1, 0, 0)
			labels.append({"pos": sp + Vector3(0, 1.45, 0) + sideE * 0.05, "basis": CellBuilder.basis_to(Vector2(sideE.x, sideE.z)),
				"text": "ESTACIÓN", "size": 40, "px": 0.007, "color": Color(0.15, 0.15, 0.15)})
		"white_house":
			# casita blanca a dos aguas (cumbrera hacia el frente), puerta y ventanas verdes y aire acondicionado
			_white_house(bld, boxes, o, bs, fwd, float(p.get("wid", 8.0)), float(p.get("len", 10.0)), float(p.get("h", 3.2)), L)
		"railing":
			# baranda de caño gris sobre la vereda (reja recortada + pasamanos)
			var rr2: Array = p["ring"]
			for k in rr2.size() - 1:
				var a: Array = rr2[k]
				var b2: Array = rr2[k + 1]
				var pa2 := Vector2(float(a[0]), float(a[1])) * m
				var pb2 := Vector2(float(b2[0]), float(b2[1])) * m
				var dd := pb2 - pa2
				var nseg := maxi(1, int(dd.length() / 2.5))
				for j in nseg:
					var q0 := pa2 + dd * (float(j) / nseg)
					var q1 := pa2 + dd * (float(j + 1) / nseg)
					var v0 := Vector3(q0.x, y, q0.y)
					var v1 := Vector3(q1.x, y, q1.y)
					var nn := Vector3(-dd.y, 0, dd.x).normalized()
					cut.add_quad_uv(v0, v1, v1 + Vector3.UP * 1.0, v0 + Vector3.UP * 1.0, nn, Color(0.55, 0.57, 0.6), L["reja"],
						0.0, v0.distance_to(v1), 0.0, 1.0)
					bld.add_box(v0 + Vector3.UP * 0.55, Vector3(0.07, 1.1, 0.07), Color(0.5, 0.52, 0.55), Basis.IDENTITY, L["metal"], 1.0)
				var mid := (pa2 + pb2) * 0.5
				bld.add_box(Vector3(mid.x, y + 1.05, mid.y), Vector3(dd.length(), 0.06, 0.06), Color(0.5, 0.52, 0.55),
					Basis(Vector3.UP, atan2(-dd.y, dd.x)), L["metal"], 1.0)
				boxes.append([Vector3(mid.x, y + 0.55, mid.y), Vector3(dd.length(), 1.1, 0.12), atan2(-dd.y, dd.x)])
		"volley_net":
			var wn := float(p.get("width", 10.0))
			for sx: float in [-1.0, 1.0]:
				bld.add_box(o + bs * Vector3(sx * wn * 0.5, 1.2, 0), Vector3(0.1, 2.4, 0.1), Color(0.9, 0.9, 0.9), bs, L["metal"], 1.0)
			var n0 := o + bs * Vector3(-wn * 0.5, 1.5, 0)
			var n1 := o + bs * Vector3(wn * 0.5, 1.5, 0)
			cut.add_quad_uv(n0, n1, n1 + Vector3.UP * 0.9, n0 + Vector3.UP * 0.9, bs * Vector3(0, 0, 1), Color(0.2, 0.2, 0.22), L["reja"],
				0.0, wn * 2.0, 0.0, 1.8)
			bld.add_box(o + bs * Vector3(0, 2.4, 0), Vector3(wn, 0.05, 0.03), Color(0.95, 0.95, 0.95), bs, L["plain"])
		"tube_rail":
			# baranda baja de caño (dos tubos) como la del borde de la cancha de tierra
			var rr3: Array = p["ring"]
			for k in rr3.size() - 1:
				var a: Array = rr3[k]
				var b2: Array = rr3[k + 1]
				var pa2 := Vector2(float(a[0]), float(a[1])) * m
				var pb2 := Vector2(float(b2[0]), float(b2[1])) * m
				var dd := pb2 - pa2
				var mid := (pa2 + pb2) * 0.5
				var rb2 := Basis(Vector3.UP, atan2(-dd.y, dd.x))
				for yy: float in [0.5, 0.9]:
					bld.add_box(Vector3(mid.x, y + yy, mid.y), Vector3(dd.length(), 0.07, 0.07), Color(0.45, 0.48, 0.5), rb2, L["metal"], 1.0)
				var np := maxi(1, int(dd.length() / 3.0))
				for j in np + 1:
					var q := pa2 + dd * (float(j) / np)
					bld.add_box(Vector3(q.x, y + 0.47, q.y), Vector3(0.1, 0.94, 0.1), Color(0.45, 0.48, 0.5), Basis.IDENTITY, L["metal"], 1.0)
		"court_lines":
			# líneas de color de la cancha multiuso (rojo y azul), sobre las blancas
			var red := Color(0.8, 0.2, 0.18)
			var blu := Color(0.25, 0.45, 0.85)
			var lw := 0.08
			for sx: float in [-1.0, 1.0]:
				bld.add_box(o + bs * Vector3(sx * 4.5, 0.025, 0), Vector3(lw, 0.02, 18.0), red, bs, L["plain"])
				bld.add_box(o + bs * Vector3(0, 0.025, sx * 9.0), Vector3(9.0, 0.02, lw), red, bs, L["plain"])
				bld.add_box(o + bs * Vector3(sx * 2.4, 0.025, sx * 10.5), Vector3(lw, 0.02, 4.0), blu, bs, L["plain"])
				bld.add_box(o + bs * Vector3(-sx * 2.4, 0.025, sx * 10.5), Vector3(lw, 0.02, 4.0), blu, bs, L["plain"])
		"calisthenics":
			# barras de ejercicio sobre ripio, rodeadas de pircas bajas (piedra)
			var gr := Color(0.38, 0.4, 0.42)
			var stone := Color(0.78, 0.74, 0.68)
			for k in 7:
				var a0 := PI * 0.15 + PI * 0.7 * float(k) / 7.0
				var a1 := PI * 0.15 + PI * 0.7 * float(k + 1) / 7.0
				for sx: float in [-1.0, 1.0]:
					var q0 := o + bs * Vector3(cos(a0) * 6.5 * sx, 0, sin(a0) * 4.5 - 1.0)
					var q1 := o + bs * Vector3(cos(a1) * 6.5 * sx, 0, sin(a1) * 4.5 - 1.0)
					var dd := q1 - q0
					bld.add_box((q0 + q1) * 0.5 + Vector3.UP * 0.25, Vector3(dd.length() + 0.2, 0.5, 0.5), stone,
						Basis(Vector3.UP, atan2(-dd.z, dd.x)), L["concrete"], 0.7)
			# barras altas (dominadas), paralelas y barras bajas
			for k in 9:
				bld.add_box(o + bs * Vector3(-0.0, 2.45, -1.0 + float(k) * 0.45 - 0.8), Vector3(0.95, 0.05, 0.05), gr, bs, L["metal"], 1.0)
			for sx: float in [-0.5, 0.5]:
				bld.add_box(o + bs * Vector3(sx, 2.5, 0.0), Vector3(0.06, 0.06, 4.2), gr, bs, L["metal"], 1.0)
				for sz: float in [-2.0, 2.0]:
					bld.add_box(o + bs * Vector3(sx, 1.25, sz), Vector3(0.09, 2.5, 0.09), gr, bs, L["metal"], 1.0)
			for bx: float in [-3.5, 3.5]:
				for sz: float in [-0.9, 0.9]:
					bld.add_box(o + bs * Vector3(bx + sz, 1.25, 0.5), Vector3(0.09, 2.5, 0.09), gr, bs, L["metal"], 1.0)
				bld.add_box(o + bs * Vector3(bx, 2.45, 0.5), Vector3(1.9, 0.06, 0.06), gr, bs, L["metal"], 1.0)
			for sx: float in [-0.3, 0.3]:
				for sz: float in [-1.0, 1.0]:
					bld.add_box(o + bs * Vector3(-5.0 + sx, 0.6, -1.5 + sz), Vector3(0.08, 1.2, 0.08), gr, bs, L["metal"], 1.0)
				bld.add_box(o + bs * Vector3(-5.0 + sx, 1.18, -1.5), Vector3(0.06, 0.06, 2.1), gr, bs, L["metal"], 1.0)
			for sz: float in [-1.0, 1.0]:
				bld.add_box(o + bs * Vector3(5.0, 0.45, -1.5 + sz), Vector3(0.08, 0.9, 0.08), gr, bs, L["metal"], 1.0)
			bld.add_box(o + bs * Vector3(5.0, 0.88, -1.5), Vector3(0.06, 0.06, 2.1), gr, bs, L["metal"], 1.0)
		"pergola":
			# pérgola blanca: dos filas de columnas y vigas
			var ln := float(p.get("len", 8.0))
			var cw := Color(0.95, 0.95, 0.93)
			var n := int(ln / 2.0) + 1
			for k in n:
				var zz := -ln * 0.5 + ln * float(k) / float(n - 1)
				for sx: float in [-1.2, 1.2]:
					bld.add_box(o + bs * Vector3(sx, 1.3, zz), Vector3(0.3, 2.6, 0.3), cw, bs, L["plaster"], 1.0)
				bld.add_box(o + bs * Vector3(0, 2.7, zz), Vector3(3.0, 0.2, 0.18), cw, bs, L["plain"])
			for sx: float in [-1.2, 1.2]:
				bld.add_box(o + bs * Vector3(sx, 2.85, 0), Vector3(0.2, 0.2, ln + 0.6), cw, bs, L["plain"])
		"planting":
			# matas ornamentales (pastos altos y arbustos redondos) repartidas en un rectángulo, con semilla fija
			var ln := float(p.get("len", 10.0))
			var wd := float(p.get("wid", 10.0))
			var cnt := int(p.get("count", 20))
			var rng := RandomNumberGenerator.new()
			rng.seed = int(p.get("seed", 7))
			for k in cnt:
				var c := o + bs * Vector3(rng.randf_range(-wd, wd) * 0.5, 0, rng.randf_range(-ln, ln) * 0.5)
				if rng.randf() < 0.5:
					# pasto alto (cortadera): cono pajizo
					var r := rng.randf_range(0.4, 0.7)
					bld.add_cylinder(c, r, 0.1, 6, Color(0.8, 0.78, 0.6), L["leaves"], Color(0.85, 0.82, 0.62))
					for e in 6:
						var a0 := TAU * e / 6.0
						var a1 := TAU * (e + 1) / 6.0
						var p0 := c + Vector3(cos(a0) * r, 0.1, sin(a0) * r)
						var p1 := c + Vector3(cos(a1) * r, 0.1, sin(a1) * r)
						var tip := c + Vector3(0, r * 2.4, 0)
						var nn := (p1 - p0).cross(tip - p0).normalized()
						if nn.y < 0:
							nn = -nn
						bld.add_tri(p0, p1, tip, nn, Color(0.9, 0.88, 0.62), L["leaves"])
				else:
					var r := rng.randf_range(0.5, 0.9)
					bld.add_cylinder(c, r, r * 1.2, 6, Color(0.55, 0.75, 0.45), L["leaves"], Color(0.6, 0.8, 0.5))
		"bin":
			bld.add_box(o + Vector3(0, 0.6, 0), Vector3(0.08, 1.2, 0.08), Color(0.12, 0.12, 0.12), bs, L["metal"], 1.0)
			bld.add_cylinder(o + bs * Vector3(0, 0.45, 0.22), 0.24, 0.65, 8, Color(0.92, 0.85, 0.2), L["plain"], Color(0.15, 0.15, 0.15))
		"paint_ring":
			var rr: Array = p["ring"]
			var pc := Color(0.95, 0.8, 0.2) if bool(p.get("yellow", false)) else Color(0.95, 0.95, 0.92)
			for k in rr.size() - 1:
				var a: Array = rr[k]
				var b2: Array = rr[k + 1]
				var pa2 := Vector2(float(a[0]), float(a[1])) * m
				var pb2 := Vector2(float(b2[0]), float(b2[1])) * m
				var dd := pb2 - pa2
				if dd.length() < 0.05:
					continue
				var mid := (pa2 + pb2) * 0.5
				bld.add_box(Vector3(mid.x, y + 0.015, mid.y), Vector3(dd.length() + 0.1, 0.03, 0.1), pc,
					Basis(Vector3.UP, atan2(-dd.y, dd.x)), L["plain"])
		"lanes":
			# carriles pintados sobre el pasto, alternando amarillo y blanco, a lo largo de 'fwd'
			var ln := float(p.get("len", 40.0))
			var cnt := int(p.get("count", 6))
			var sp := float(p.get("spacing", 1.25))
			for k in cnt:
				var off := (float(k) - (cnt - 1) * 0.5) * sp
				var col := Color(0.95, 0.8, 0.2) if k % 2 == 0 else Color(0.95, 0.95, 0.92)
				bld.add_box(o + bs * Vector3(off, 0.015, 0), Vector3(0.1, 0.03, ln), col, bs, L["plain"])
		"sandpit":
			var ln := float(p.get("len", 9.0))
			var wd := float(p.get("wid", 3.0))
			bld.add_box(o + Vector3(0, 0.03, 0), Vector3(wd, 0.06, ln), Color(0.92, 0.84, 0.68), bs, L["dirt"], 1.5)
			for sx: float in [-1.0, 1.0]:
				bld.add_box(o + bs * Vector3(sx * (wd * 0.5 + 0.06), 0.06, 0), Vector3(0.12, 0.12, ln + 0.24), white, bs, L["concrete"], 1.0)
				bld.add_box(o + bs * Vector3(0, 0.06, sx * (ln * 0.5 + 0.06)), Vector3(wd, 0.12, 0.12), white, bs, L["concrete"], 1.0)
			# rastrillo naranja
			bld.add_box(o + bs * Vector3(0.6, 0.1, 1.2), Vector3(0.04, 0.04, 1.4), Color(0.95, 0.4, 0.15), bs * Basis(Vector3.UP, 0.5), L["plain"])
			bld.add_box(o + bs * Vector3(0.95, 0.1, 1.8), Vector3(0.5, 0.06, 0.06), Color(0.95, 0.4, 0.15), bs * Basis(Vector3.UP, 0.5), L["plain"])
		"court_bench":
			# banco de metal azul con asiento de listones (al borde de la cancha)
			var blu := Color(0.2, 0.35, 0.75)
			bld.add_box(o + Vector3(0, 0.45, 0), Vector3(0.4, 0.05, 1.8), Color(0.75, 0.78, 0.82), bs, L["metal"], 1.0)
			for sz: float in [-0.8, 0.8]:
				bld.add_box(o + bs * Vector3(0, 0.22, sz), Vector3(0.4, 0.44, 0.05), blu, bs, L["metal"], 1.0)
		"water_tower":
			var h := float(p.get("h", 6.0))
			var leg_h := h - 1.8
			var black := Color(0.12, 0.12, 0.13)
			for sx: float in [-0.8, 0.8]:
				for sz: float in [-0.6, 0.6]:
					bld.add_box(o + bs * Vector3(sx, leg_h * 0.5, sz), Vector3(0.14, leg_h, 0.14), black, bs, L["metal"], 1.0)
			for yy: float in [leg_h * 0.35, leg_h * 0.7]:
				bld.add_box(o + bs * Vector3(0, yy, -0.6), Vector3(1.6, 0.08, 0.08), black, bs, L["metal"], 1.0)
				bld.add_box(o + bs * Vector3(0, yy, 0.6), Vector3(1.6, 0.08, 0.08), black, bs, L["metal"], 1.0)
			bld.add_box(o + bs * Vector3(0, leg_h + 0.9, 0), Vector3(2.6, 1.8, 1.9), Color(0.95, 0.35, 0.12), bs, L["metal"], 1.0)
			boxes.append([o + Vector3(0, leg_h * 0.5, 0), Vector3(1.8, leg_h, 1.4), atan2(-fwd.y, fwd.x)])
		"carousel":
			var r := float(p.get("r", 5.0))
			bld.add_cylinder(o, r, 0.4, 12, Color(0.9, 0.8, 0.6), L["concrete"])
			bld.add_cylinder(o + Vector3(0, 0.4, 0), 0.25, 3.2, 6, Color(0.95, 0.85, 0.3), L["metal"])
			var top := o + Vector3(0, 5.2, 0)
			var cols := [Color(0.82, 0.82, 0.8), Color(0.88, 0.88, 0.86), Color(0.82, 0.82, 0.8), Color(0.88, 0.88, 0.86)]
			for k in 12:
				var a0 := TAU * k / 12.0
				var a1 := TAU * (k + 1) / 12.0
				var p0 := o + Vector3(cos(a0) * (r + 0.3), 3.6, sin(a0) * (r + 0.3))
				var p1 := o + Vector3(cos(a1) * (r + 0.3), 3.6, sin(a1) * (r + 0.3))
				var n := (p1 - top).cross(p0 - top).normalized()
				if n.y < 0:
					n = -n
				bld.add_tri(top, p0, p1, n, cols[k % 4], L["plain"])
				# borde festoneado rojo
				var am := (a0 + a1) / 2
				var pm := o + Vector3(cos(am) * (r + 0.3), 2.95, sin(am) * (r + 0.3))
				bld.add_tri(p0, p1, pm, Vector3(cos(am), 0, sin(am)), Color(0.8, 0.12, 0.12), L["plain"])
			for k in 6:
				var a := TAU * k / 6.0
				var hp := o + Vector3(cos(a) * r * 0.7, 0.4, sin(a) * r * 0.7)
				bld.add_box(hp + Vector3(0, 1.6, 0), Vector3(0.06, 3.2, 0.06), Color(0.95, 0.85, 0.3), Basis.IDENTITY, L["metal"], 1.0)
				var hb := CellBuilder.basis_to(Vector2(-sin(a), cos(a)))
				bld.add_box(hp + Vector3(0, 1.0, 0), Vector3(0.3, 0.55, 1.1), [Color(0.95, 0.95, 0.9), Color(0.5, 0.3, 0.2), Color(0.3, 0.3, 0.3)][k % 3], hb, L["plain"])
			if bool(p.get("fence", false)):
				var fr := r + 2.8
				var n := 12
				for k in n:
					if k == 0:
						continue  # puerta
					var a0 := TAU * k / n
					var a1 := TAU * (k + 1) / n
					var q0 := o + Vector3(cos(a0) * fr, 0, sin(a0) * fr)
					var q1 := o + Vector3(cos(a1) * fr, 0, sin(a1) * fr)
					var nn := Vector3(cos((a0 + a1) / 2), 0, sin((a0 + a1) / 2))
					cut.add_quad_uv(q0, q1, q1 + Vector3.UP * 1.6, q0 + Vector3.UP * 1.6, nn, Color(0.35, 0.35, 0.38), L["reja"],
						0.0, q0.distance_to(q1), 0.0, 1.0)
					bld.add_box(q0 + Vector3.UP * 0.85, Vector3(0.08, 1.7, 0.08), Color(0.12, 0.12, 0.13), Basis.IDENTITY, L["metal"], 1.0)
					var mid := (q0 + q1) * 0.5
					boxes.append([mid + Vector3.UP * 0.8, Vector3(q0.distance_to(q1), 1.6, 0.15),
						atan2(-(q1 - q0).z, (q1 - q0).x)])
				# casilla de la calesita, afuera de la reja
				var bp := o + bs * Vector3(fr + 1.6, 0, 1.5)
				bld.add_box(bp + Vector3(0, 1.25, 0), Vector3(2.4, 2.5, 2.2), Color(0.62, 0.82, 0.78), bs, L["mural"], 0.8)
				bld.add_box(o + bs * Vector3(fr + 1.4, 1.0, -3.5), Vector3(1.4, 2.0, 0.8), Color(0.3, 0.31, 0.33), bs, L["metal"], 1.0)
				boxes.append([bp + Vector3(0, 1.1, 0), Vector3(2.0, 2.2, 1.6), atan2(-fwd.y, fwd.x)])
			else:
				boxes.append([o + Vector3(0, 1.5, 0), Vector3(r * 1.6, 3.0, r * 1.6), 0.0])
		"playground_set":
			var yel := Color(0.98, 0.82, 0.15)
			var grn := Color(0.25, 0.7, 0.45)
			# torre con tobogán
			var t := o + bs * Vector3(-6, 0, 0)
			for sx: float in [-0.9, 0.9]:
				for sz: float in [-0.9, 0.9]:
					bld.add_box(t + bs * Vector3(sx, 1.4, sz), Vector3(0.12, 2.8, 0.12), grn, bs, L["metal"], 1.0)
			bld.add_box(t + bs * Vector3(0, 1.5, 0), Vector3(2.0, 0.12, 2.0), Color(0.6, 0.4, 0.25), bs, L["plain"])
			var roof_top := t + Vector3(0, 3.6, 0)
			for k in 4:
				var a0 := PI * 0.5 * k + PI * 0.25
				var a1 := a0 + PI * 0.5
				var p0 := t + bs * Vector3(cos(a0) * 1.5, 2.8, sin(a0) * 1.5)
				var p1 := t + bs * Vector3(cos(a1) * 1.5, 2.8, sin(a1) * 1.5)
				var n := (p1 - roof_top).cross(p0 - roof_top).normalized()
				if n.y < 0:
					n = -n
				bld.add_tri(roof_top, p0, p1, n, yel, L["plain"])
			var s0 := t + bs * Vector3(1.0, 1.5, 0)
			var s1 := t + bs * Vector3(4.2, 0.2, 0)
			var sw := bs * Vector3(0, 0, 0.45)
			var sn := (s1 - s0).cross(sw).normalized()
			if sn.y < 0:
				sn = -sn
			bld.add_quad(s0 - sw, s1 - sw, s1 + sw, s0 + sw, sn, Color(0.2, 0.6, 0.85), L["plain"])
			# hamacas
			var hm := o + bs * Vector3(5, 0, 3)
			for sx: float in [-1.6, 1.6]:
				bld.add_box(hm + bs * Vector3(sx, 1.25, 0), Vector3(0.1, 2.5, 0.1), yel, bs, L["metal"], 1.0)
			bld.add_box(hm + bs * Vector3(0, 2.5, 0), Vector3(3.4, 0.1, 0.1), yel, bs, L["metal"], 1.0)
			for sx: float in [-0.7, 0.7]:
				bld.add_box(hm + bs * Vector3(sx, 1.5, 0), Vector3(0.03, 2.0, 0.03), Color(0.3, 0.3, 0.3), bs, L["plain"])
				bld.add_box(hm + bs * Vector3(sx, 0.5, 0), Vector3(0.5, 0.05, 0.25), Color(0.9, 0.3, 0.2), bs, L["plain"])
			# sube y baja
			var sb := o + bs * Vector3(3, 0, -5)
			bld.add_box(sb + Vector3(0, 0.25, 0), Vector3(0.3, 0.5, 0.3), grn, bs, L["metal"], 1.0)
			bld.add_box(sb + Vector3(0, 0.55, 0), Vector3(0.25, 0.08, 3.6), Color(0.9, 0.3, 0.2), bs * Basis(Vector3.RIGHT, 0.12), L["plain"])
		"city_sign":
			var fd: Array = p.get("face_dir", [0.0, -1.0])
			var face := Vector2(float(fd[0]), float(fd[1])) * m
			var fb := CellBuilder.basis_to(face)
			bld.add_box(o + Vector3(0, 0.12, 0), Vector3(15.5, 0.24, 0.7), Color(0.95, 0.95, 0.93), fb, L["concrete"], 2.0)
			for k in 3:
				var sp := o + fb * Vector3(float(k - 1) * 4.5, 0.2, 2.2)
				bld.add_box(sp, Vector3(0.5, 0.4, 0.4), Color(0.6, 0.6, 0.62), fb * Basis(Vector3.RIGHT, -0.5), L["metal"], 1.0)
			labels.append({"kind": "text3d", "pos": o + Vector3(0, 1.25, 0), "basis": fb, "text": str(p.get("text", "")),
				"size": 128, "px": 0.019, "depth": 0.4, "color": Color(0.97, 0.97, 0.95)})
			boxes.append([o + Vector3(0, 1.1, 0), Vector3(15.0, 2.2, 0.6), atan2(-face.y, face.x)])
		"low_wall":
			var ra: Array = p["ring"]
			var h := float(p.get("h", 0.45))
			var brk := bool(p.get("brick", false))
			for k in ra.size() - 1:
				var a: Array = ra[k]
				var b2: Array = ra[k + 1]
				var pa2 := Vector2(float(a[0]), float(a[1])) * m
				var pb2 := Vector2(float(b2[0]), float(b2[1])) * m
				var seg := pb2 - pa2
				var len := seg.length()
				if len < 0.2:
					continue
				var dir := seg / len
				var s0 := 0.0
				var s1 := len
				if k == 0 and len > 4.0:
					# abertura de entrada en el medio del primer lado
					var g := float(p.get("gap", 2.5))
					_wall(bld, pa2, pa2 + dir * (len - g) * 0.5, y, h, L, brk)
					s0 = (len + g) * 0.5
				_wall(bld, pa2 + dir * s0, pa2 + dir * s1, y, h, L, brk)
				if bool(p.get("rail", false)):
					var midr := (pa2 + pb2) * 0.5
					var v0 := Vector3(pa2.x, y + h, pa2.y)
					var v1 := Vector3(pb2.x, y + h, pb2.y)
					cut.add_quad_uv(v0, v1, v1 + Vector3.UP * 0.9, v0 + Vector3.UP * 0.9, Vector3(-dir.y, 0, dir.x), Color(0.55, 0.57, 0.6), L["reja"],
						0.0, len, 0.0, 1.0)
					bld.add_box(Vector3(midr.x, y + h + 0.88, midr.y), Vector3(len, 0.06, 0.06), Color(0.5, 0.52, 0.55), Basis(Vector3.UP, atan2(-dir.y, dir.x)), L["metal"], 1.0)
				if brk or h >= 0.4:
					var mid3 := (pa2 + dir * s0 + pb2) * 0.5
					boxes.append([Vector3(mid3.x, y + h * 0.5, mid3.y), Vector3(s1 - s0, h, 0.3), atan2(-dir.y, dir.x)])
		"play_tower":
			var yel := Color(0.98, 0.82, 0.18)
			var red := Color(0.85, 0.2, 0.15)
			var blue := Color(0.2, 0.4, 0.85)
			for sx: float in [-1.0, 1.0]:
				for sz: float in [-1.0, 1.0]:
					bld.add_box(o + bs * Vector3(sx, 1.6, sz), Vector3(0.14, 3.2, 0.14), red, bs, L["metal"], 1.0)
			bld.add_box(o + bs * Vector3(0, 1.4, 0), Vector3(2.2, 0.14, 2.2), blue, bs, L["plain"])
			bld.add_box(o + bs * Vector3(0, 1.9, 1.05), Vector3(2.0, 0.9, 0.06), yel, bs, L["plain"])
			_pyramid(bld, o + Vector3(0, 3.2, 0), 1.6, 1.0, yel, bs, L)
			# segundo módulo más bajo con techo
			var o2 := o + bs * Vector3(2.6, 0, 0)
			for sx: float in [-0.7, 0.7]:
				for sz: float in [-0.7, 0.7]:
					bld.add_box(o2 + bs * Vector3(sx, 1.2, sz), Vector3(0.12, 2.4, 0.12), blue, bs, L["metal"], 1.0)
			bld.add_box(o2 + bs * Vector3(0, 0.9, 0), Vector3(1.6, 0.12, 1.6), red, bs, L["plain"])
			_pyramid(bld, o2 + Vector3(0, 2.4, 0), 1.2, 0.8, yel, bs, L)
			# tobogán y escalera
			var s0 := o + bs * Vector3(-1.1, 1.4, 0)
			var s1 := o + bs * Vector3(-3.8, 0.15, 0)
			var sw := bs * Vector3(0, 0, 0.45)
			var sn := (s1 - s0).cross(sw).normalized()
			if sn.y < 0:
				sn = -sn
			bld.add_quad(s0 - sw, s1 - sw, s1 + sw, s0 + sw, sn, yel, L["plain"])
			bld.add_box(o + bs * Vector3(0, 0.7, -1.6), Vector3(0.7, 0.08, 1.2), red, bs * Basis(Vector3.RIGHT, 0.8), L["metal"], 1.0)
			boxes.append([o + Vector3(0, 1.6, 0), Vector3(2.3, 3.2, 2.3), atan2(-fwd.y, fwd.x)])
		"tube_slide":
			var grn := Color(0.55, 0.8, 0.2)
			for k in 6:
				var t0 := float(k) / 6.0
				var c0 := o + bs * Vector3(0, lerpf(2.2, 0.4, t0), lerpf(0.0, 4.5, t0))
				bld.add_box(c0, Vector3(0.9, 0.9, 0.85), grn, bs * Basis(Vector3.RIGHT, 0.35), L["plain"])
			for sx: float in [-0.5, 0.5]:
				bld.add_box(o + bs * Vector3(sx, 1.1, -0.4), Vector3(0.1, 2.2, 0.1), Color(0.2, 0.45, 0.8), bs, L["metal"], 1.0)
		"climb_net":
			var yg := Color(0.75, 0.85, 0.2)
			var apex := o + Vector3(0, 3.2, 0)
			for k in 4:
				var a := TAU * k / 4.0 + PI * 0.25
				var foot := o + bs * Vector3(cos(a) * 2.2, 0, sin(a) * 2.2)
				var mid := (apex + foot) * 0.5
				var dir := (apex - foot)
				bld.add_box(mid, Vector3(0.1, dir.length(), 0.1), yg, Basis(Vector3.UP.cross(dir.normalized()).normalized() if absf(dir.normalized().y) < 0.999 else Vector3.RIGHT,
					Vector3.UP.angle_to(dir.normalized())), L["metal"], 1.0)
				# cuerdas (red) como líneas finas entre patas
				var a2 := a + PI * 0.5
				var foot2 := o + bs * Vector3(cos(a2) * 2.2, 0, sin(a2) * 2.2)
				for hh: float in [0.25, 0.5, 0.75]:
					var p0 := foot.lerp(apex, hh)
					var p1 := foot2.lerp(apex, hh)
					var dd := p1 - p0
					bld.add_box((p0 + p1) * 0.5, Vector3(dd.length(), 0.04, 0.04), Color(0.2, 0.3, 0.75),
						Basis(Vector3.UP, atan2(-dd.z, dd.x)), L["plain"])
		"spring_rider":
			bld.add_box(o + Vector3(0, 0.25, 0), Vector3(0.12, 0.5, 0.12), Color(0.3, 0.3, 0.3), bs, L["metal"], 1.0)
			bld.add_box(o + Vector3(0, 0.7, 0), Vector3(0.35, 0.45, 0.9), Color(0.95, 0.75, 0.2), bs, L["plain"])
			bld.add_box(o + bs * Vector3(0, 1.0, 0.35), Vector3(0.3, 0.35, 0.3), Color(0.2, 0.6, 0.3), bs, L["plain"])
		"tunnels":
			var vio := Color(0.55, 0.35, 0.8)
			for k in 3:
				var c := o + bs * Vector3(float(k - 1) * 2.4, 0.5, float(k % 2) * 0.8)
				var tb := bs * Basis(Vector3.UP, 0.3 * float(k - 1))
				# tubo octogonal abierto (gatear por adentro)
				for e in 8:
					var a0 := TAU * e / 8.0
					var a1 := TAU * (e + 1) / 8.0
					var n3 := tb * Vector3(cos((a0 + a1) / 2), sin((a0 + a1) / 2), 0)
					var q0 := c + tb * Vector3(cos(a0) * 0.5, sin(a0) * 0.5, -1.0)
					var q1 := c + tb * Vector3(cos(a1) * 0.5, sin(a1) * 0.5, -1.0)
					var q2 := c + tb * Vector3(cos(a1) * 0.5, sin(a1) * 0.5, 1.0)
					var q3 := c + tb * Vector3(cos(a0) * 0.5, sin(a0) * 0.5, 1.0)
					bld.add_quad(q0, q1, q2, q3, n3, vio * (0.9 + 0.1 * float(e % 2)), L["plain"])
					bld.add_quad(q3, q2, q1, q0, -n3, vio * 0.6, L["plain"])
		"swings":
			var yel := Color(0.98, 0.82, 0.18)
			for sx: float in [-2.0, 2.0]:
				for sz: float in [-0.6, 0.6]:
					bld.add_box(o + bs * Vector3(sx, 1.25, sz), Vector3(0.1, 2.5, 0.1), yel, bs * Basis(Vector3.RIGHT, -sz * 0.35), L["metal"], 1.0)
			bld.add_box(o + bs * Vector3(0, 2.45, 0), Vector3(4.2, 0.12, 0.12), yel, bs, L["metal"], 1.0)
			for sx: float in [-1.0, 1.0]:
				for cx2: float in [-0.25, 0.25]:
					bld.add_box(o + bs * Vector3(sx + cx2, 1.5, 0), Vector3(0.03, 1.9, 0.03), Color(0.3, 0.3, 0.3), bs, L["plain"])
				bld.add_box(o + bs * Vector3(sx, 0.55, 0), Vector3(0.55, 0.06, 0.25), Color(0.15, 0.15, 0.15), bs, L["plain"])
		"planters":
			for k in 3:
				var c := o + bs * Vector3(float(k - 1) * 1.6, 0, float(k % 2) * 0.9)
				bld.add_cylinder(c, 0.55, 0.9, 8, Color(0.93, 0.93, 0.9), L["concrete"], Color(0.45, 0.35, 0.25))
				bld.add_cylinder(c + Vector3(0, 0.9, 0), 0.35, 0.6, 6, Color(0.35, 0.55, 0.3), L["leaves"])
			bld.add_box(o + bs * Vector3(2.6, 2.5, 0), Vector3(0.14, 5.0, 0.14), Color(0.35, 0.35, 0.37), bs, L["metal"], 1.0)
		"picnic_table":
			var cc := Color(0.78, 0.77, 0.74)
			bld.add_box(o + Vector3(0, 0.38, 0), Vector3(0.6, 0.76, 0.5), cc, bs, L["concrete"], 1.0)
			bld.add_box(o + Vector3(0, 0.8, 0), Vector3(1.0, 0.08, 1.8), cc, bs, L["concrete"], 1.0)
			for sx: float in [-0.95, 0.95]:
				bld.add_box(o + bs * Vector3(sx, 0.22, 0), Vector3(0.35, 0.44, 1.8), cc, bs, L["concrete"], 1.0)
			boxes.append([o + Vector3(0, 0.4, 0), Vector3(1.8, 0.8, 2.2), atan2(-fwd.y, fwd.x)])
		"mural":
			var ln := float(p.get("len", 6.0))
			var h := float(p.get("h", 1.2))
			bld.add_box(o + Vector3(0, h * 0.5, 0), Vector3(ln, h, 0.3), Color.WHITE, bs * Basis(Vector3.UP, PI * 0.5), L["mural"], 1.5)
			var side := Vector3(fwd.x, 0, fwd.y)
			var nb := CellBuilder.basis_to(Vector2(-fwd.y, fwd.x))
			labels.append({"pos": o + Vector3(0, h * 0.5, 0) + Vector3(-fwd.y, 0, fwd.x) * 0.17, "basis": nb,
				"text": str(p.get("text", "")), "size": 48, "px": 0.012, "color": Color(0.35, 0.2, 0.55)})
			labels.append({"pos": o + Vector3(0, h * 0.5, 0) - Vector3(-fwd.y, 0, fwd.x) * 0.17, "basis": CellBuilder.basis_to(Vector2(fwd.y, -fwd.x)),
				"text": str(p.get("text", "")), "size": 48, "px": 0.012, "color": Color(0.35, 0.2, 0.55)})
			boxes.append([o + Vector3(0, h * 0.5, 0), Vector3(ln, h, 0.3), atan2(-side.z, side.x)])
		"cafe_table":
			# mesa de bar con cuatro sillas rojas (patios de los comercios de Sáenz Peña)
			bld.add_cylinder(o, 0.06, 0.74, 6, Color(0.2, 0.2, 0.22), L["metal"])
			bld.add_cylinder(o + Vector3(0, 0.72, 0), 0.42, 0.04, 10, Color(0.75, 0.73, 0.7), L["plain"])
			for k in 4:
				var ang := TAU * k / 4.0 + 0.4
				var cp := o + Vector3(cos(ang) * 0.7, 0, sin(ang) * 0.7)
				var cb := CellBuilder.basis_to(Vector2(-cos(ang), -sin(ang)))
				var red := Color(0.72, 0.16, 0.14)
				bld.add_box(cp + Vector3(0, 0.45, 0), Vector3(0.42, 0.05, 0.42), red, cb, L["plain"])
				bld.add_box(cp + Vector3(0, 0.72, 0) - Vector3(-cos(ang), 0, -sin(ang)) * 0.2, Vector3(0.42, 0.5, 0.05), red, cb, L["plain"])
				bld.add_box(cp + Vector3(0, 0.22, 0), Vector3(0.36, 0.44, 0.36), Color(0.25, 0.25, 0.27), cb, L["metal"], 1.0)
			boxes.append([o + Vector3(0, 0.4, 0), Vector3(1.6, 0.8, 1.6), 0.0])
		"kiosk_hut":
			# kiosco del patio: base de mampostería, vidrio y techito a cuatro aguas de tejas
			var kb := Color(0.88, 0.86, 0.82)
			bld.add_box(o + Vector3(0, 0.5, 0), Vector3(2.2, 1.0, 2.2), kb, bs, L["plaster"], 2.0)
			bld.add_box(o + Vector3(0, 1.6, 0), Vector3(2.1, 1.2, 2.1), Color(0.35, 0.4, 0.45), bs, Meshes.layer("glass"), 2.0)
			var r := 1.6
			var apex := o + Vector3(0, 3.2, 0)
			for k in 4:
				var a0 := TAU * k / 4.0 + PI * 0.25
				var a1 := TAU * (k + 1) / 4.0 + PI * 0.25
				var p0 := o + bs * Vector3(cos(a0) * r, 2.2, sin(a0) * r)
				var p1 := o + bs * Vector3(cos(a1) * r, 2.2, sin(a1) * r)
				var nn := (p1 - p0).cross(apex - p0).normalized()
				if nn.y < 0:
					nn = -nn
				bld.add_tri(p0, p1, apex, nn, Color(0.85, 0.75, 0.7), L["roof_tiles"], 1.0)
			boxes.append([o + Vector3(0, 1.1, 0), Vector3(2.2, 2.2, 2.2), atan2(-fwd.y, fwd.x)])
		"bench":
			var cc := Color(0.8, 0.79, 0.76)
			bld.add_box(o + Vector3(0, 0.42, 0), Vector3(1.8, 0.12, 0.5), cc, bs * Basis(Vector3.UP, PI * 0.5), L["concrete"], 1.0)
			for sx: float in [-0.7, 0.7]:
				bld.add_box(o + bs * Vector3(0, 0.18, sx), Vector3(0.45, 0.36, 0.15), cc, bs, L["concrete"], 1.0)
		_:
			bld.add_box(o + Vector3(0, 0.5, 0), Vector3(1, 1, 1), Color.MAGENTA, bs, L["plain"])


## Calle cortada en el borde del mapa: caballetes con tablones rojos y blancos.
static func _barrier(bld: Meshes.Builder, boxes: Array, p: Dictionary, center: Vector2, m: Vector2, L: Dictionary) -> void:
	var a := Vector2(float(p["a"][0]), float(p["a"][1])) * m
	var b := Vector2(float(p["b"][0]), float(p["b"][1])) * m
	var len := a.distance_to(b)
	var u := (b - a) / len
	var bs := CellBuilder.basis_to(Vector2(-u.y, u.x))
	var n := maxi(1, roundi(len / 0.6))
	for i in n:
		var c := a + u * len * (i + 0.5) / n
		var y := Terrain.height_at(c.x + center.x, c.y + center.y)
		for h: float in [0.55, 0.95]:
			var red := (i + (0 if h < 0.7 else 1)) % 2 == 0
			bld.add_box(Vector3(c.x, y + h, c.y), Vector3(len / n, 0.24, 0.05), Color(0.72, 0.12, 0.1) if red else Color(0.92, 0.92, 0.9), bs, L["plain"])
		if i % 3 == 0:
			bld.add_box(Vector3(c.x, y + 0.55, c.y), Vector3(0.08, 1.1, 0.4), Color(0.75, 0.75, 0.74), bs, L["metal"], 1.0)
	var mid := (a + b) * 0.5
	boxes.append([Vector3(mid.x, Terrain.height_at(mid.x + center.x, mid.y + center.y) + 0.6, mid.y), Vector3(0.4, 1.2, len), atan2(u.x, u.y)])


static func _wall(bld: Meshes.Builder, a: Vector2, b: Vector2, y: float, h: float, L: Dictionary, brick := false) -> void:
	var d := b - a
	var len := d.length()
	if len < 0.2:
		return
	var mid := (a + b) * 0.5
	var bs := CellBuilder.basis_to(Vector2(-d.y, d.x) / len)
	if brick:
		bld.add_box(Vector3(mid.x, y + h * 0.5, mid.y), Vector3(len, h, 0.3), Color(0.74, 0.56, 0.48), bs, L["brick"], 1.5)
	else:
		bld.add_box(Vector3(mid.x, y + h * 0.5, mid.y), Vector3(len, h, 0.25), Color(0.82, 0.8, 0.76), bs, L["concrete"], 1.5)


## Techo piramidal de 4 aguas (base cuadrada de lado 2*r, alto h), centrado en 'base'.
static func _pyramid(bld: Meshes.Builder, base: Vector3, r: float, h: float, col: Color, bs: Basis, L: Dictionary) -> void:
	var apex := base + Vector3.UP * h
	for k in 4:
		var a0 := PI * 0.5 * k + PI * 0.25
		var a1 := a0 + PI * 0.5
		var p0 := base + bs * Vector3(cos(a0) * r * 1.414, 0, sin(a0) * r * 1.414)
		var p1 := base + bs * Vector3(cos(a1) * r * 1.414, 0, sin(a1) * r * 1.414)
		var n := (p1 - apex).cross(p0 - apex).normalized()
		if n.y < 0:
			n = -n
		bld.add_tri(apex, p0, p1, n, col, L["plain"])
		bld.add_tri(p0, p1, apex, -n, col * 0.7, L["plain"])


static func _steps(bld: Meshes.Builder, boxes: Array, p: Dictionary, center: Vector2, m: Vector2, L: Dictionary) -> void:
	var aa: Array = p["a"]
	var ba: Array = p["b"]
	var ta: Array = p["toward"]
	var a := Vector2(float(aa[0]), float(aa[1])) * m
	var b := Vector2(float(ba[0]), float(ba[1])) * m
	var tw := Vector2(float(ta[0]), float(ta[1])) * m
	var count := int(p["count"])
	var depth := float(p["depth"])
	var rise := float(p["rise"])
	var dir := b - a
	var len := dir.length()
	var bs := CellBuilder.basis_to(tw)
	var y := Terrain.height_at(a.x + center.x, a.y + center.y)
	for k in count:
		var h := (count - k) * rise
		var c := (a + b) * 0.5 + tw * ((k + 0.5) * depth)
		if bool(p.get("brick", false)):
			bld.add_box(Vector3(c.x, y + (h - 0.06) * 0.5, c.y), Vector3(len, h - 0.06, depth), Color(0.72, 0.55, 0.48), bs, L["brick"], 2.0)
			bld.add_box(Vector3(c.x, y + h - 0.03, c.y), Vector3(len, 0.06, depth + 0.04), Color(0.78, 0.77, 0.74), bs, L["concrete"], 2.0)
		else:
			bld.add_box(Vector3(c.x, y + h * 0.5, c.y), Vector3(len, h, depth), Color(0.88, 0.87, 0.84), bs, L["concrete"], 2.0)
		boxes.append([Vector3(c.x, y + h * 0.5, c.y), Vector3(depth, h, len), atan2(-tw.y, tw.x)])


static func _white_house(bld: Meshes.Builder, boxes: Array, hc: Vector3, bs: Basis, fwd: Vector2, w: float, d: float, h: float, L: Dictionary) -> void:
	var white := Color(0.96, 0.96, 0.95)
	var green := Color(0.2, 0.5, 0.35)
	var hw := w * 0.5
	var hd := d * 0.5
	var rise := w * 0.18
	bld.add_box(hc + Vector3(0, h * 0.5, 0), Vector3(w, h, d), white, bs, L["plaster"], 2.0)
	# frente (+Z): puerta verde al costado y dos ventanas verdes
	bld.add_box(hc + bs * Vector3(hw * 0.3, 1.05, hd + 0.02), Vector3(1.0, 2.1, 0.04), green, bs, L["plain"])
	for sx: float in [-0.55, 0.0]:
		bld.add_box(hc + bs * Vector3(hw * sx - 0.6, 1.7, hd + 0.02), Vector3(0.9, 1.0, 0.04), green, bs, L["plain"])
	bld.add_box(hc + bs * Vector3(hw * 0.75, h - 0.5, hd + 0.2), Vector3(0.8, 0.5, 0.35), Color(0.92, 0.92, 0.92), bs, L["metal"], 1.0)
	var hn := bs * Vector3(0, 0, 1)
	for sx: float in [-1.0, 1.0]:
		var e0 := hc + bs * Vector3(sx * (hw + 0.4), h - 0.1, -hd - 0.3)
		var e1 := hc + bs * Vector3(sx * (hw + 0.4), h - 0.1, hd + 0.3)
		var r0 := hc + bs * Vector3(0, h + rise, -hd - 0.3)
		var r1 := hc + bs * Vector3(0, h + rise, hd + 0.3)
		var n2 := (bs * Vector3(sx * rise, hw, 0)).normalized()
		bld.add_quad(e0, e1, r1, r0, n2, white, L["roof_flat"])
		bld.add_quad(r0, r1, e1, e0, n2, white, L["roof_flat"])
	for sz: float in [-1.0, 1.0]:
		var g0 := hc + bs * Vector3(-hw, h, sz * hd)
		var g1 := hc + bs * Vector3(hw, h, sz * hd)
		var ga := hc + bs * Vector3(0, h + rise - 0.1, sz * hd)
		bld.add_tri(g0, g1, ga, hn * sz, white, L["plain"])
		bld.add_tri(ga, g1, g0, -hn * sz, white, L["plain"])
	boxes.append([hc + Vector3(0, h * 0.5, 0), Vector3(w, h, d), atan2(-fwd.y, fwd.x)])
