class_name Puff
extends CPUParticles3D
## Polvo o pedazos que saltan en un golpe; se borra solo.


static func make(at: Vector3, where: Node, col: Color, dust: bool, force := 1.0) -> void:
	var cam := where.get_viewport().get_camera_3d()
	if cam == null or cam.global_position.distance_to(at) > 45.0:
		return
	var p := Puff.new()
	p.one_shot = true
	p.explosiveness = 1.0
	p.local_coords = false
	p.amount = 9 if dust else 12
	p.lifetime = 0.45 if dust else 1.1
	p.direction = Vector3.UP
	p.spread = 80.0
	p.initial_velocity_min = 0.5 if dust else 2.0 * force
	p.initial_velocity_max = 1.6 if dust else 5.0 * force
	p.gravity = Vector3(0, -1.0 if dust else -13.0, 0)
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.4
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	if dust:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		m.vertex_color_use_as_albedo = true
		var g := Gradient.new()
		g.colors = PackedColorArray([Color(1, 1, 1, 0.55), Color(1, 1, 1, 0.0)])
		p.color_ramp = g
		var t := GradientTexture2D.new()
		var tg := Gradient.new()
		tg.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0)])
		t.gradient = tg
		t.fill = GradientTexture2D.FILL_RADIAL
		t.fill_from = Vector2(0.5, 0.5)
		t.fill_to = Vector2(0.5, 0.0)
		m.albedo_texture = t
		var q := QuadMesh.new()
		q.size = Vector2(0.2, 0.2)
		q.material = m
		p.mesh = q
	else:
		p.angular_velocity_min = -500.0
		p.angular_velocity_max = 500.0
		p.particle_flag_rotate_y = true
		var b := BoxMesh.new()
		b.size = Vector3(0.13, 0.03, 0.08)
		b.material = m
		p.mesh = b
	where.get_tree().root.add_child(p)
	p.global_position = at
	p.finished.connect(p.queue_free)
	p.emitting = true
