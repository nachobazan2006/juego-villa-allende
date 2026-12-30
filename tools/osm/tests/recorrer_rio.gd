extends SceneTree
## Regresión de Río de Janeiro con las colisiones del proyecto real. Por defecto conduce.
## -- --pie recorre los accesos. -- --fotos=<carpeta> guarda seis vistas con el HUD y el crédito OSM.
var mundo: Node
var auto: Car
var fotos := ""

func _initialize() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--fotos="):
			fotos = arg.trim_prefix("--fotos=")
	prueba.call_deferred()

func esperar(n: int) -> void:
	for i in n:
		await physics_frame

func vista(nombre: String, desde: Vector3, hacia: Vector3) -> void:
	mundo.streamer.load_sync(desde)
	var cam := Camera3D.new()
	mundo.add_child(cam)
	cam.look_at_from_position(desde, hacia)
	cam.current = true
	await esperar(4)
	await RenderingServer.frame_post_draw
	var foto := root.get_texture().get_image()
	foto.resize(1080, 608)
	var err := foto.save_jpg(fotos.path_join(nombre + ".jpg"), 0.86)
	if err != OK:
		push_error("No se pudo guardar " + nombre)
	cam.queue_free()

func prueba() -> void:
	mundo = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(mundo)
	mundo.traffic.clear()
	mundo.people.clear()
	auto = mundo.car
	mundo._set_driving(true)
	if fotos != "":
		DirAccess.make_dir_recursive_absolute(fotos)
		root.size = Vector2i(1080,608)
		mundo.hud.visible = true
		for toma in [
			["zoom", Vector3(409,2.4,881), Vector3(447,3.6,862)],
			["copello", Vector3(449,2.4,957), Vector3(419,3.3,971)],
			["paseo", Vector3(434,2.3,947), Vector3(467,3.2,936)],
			["galeria", Vector3(532,2.4,1048), Vector3(559,3.3,1044)],
			["pet-one", Vector3(510,2.3,1053), Vector3(492,3.3,1063)],
			["residencial",Vector3(340,2.3,727),Vector3(367,2,784)]]:
			var atras: Vector3 = toma[1] + 14.0 * (toma[1] - toma[2]).normalized()
			atras.y = 0.15
			auto.position = atras
			await vista(toma[0],toma[1],toma[2])
		quit()
		return
	if "--pie" in OS.get_cmdline_user_args():
		mundo._set_driving(false)
		var p: Player = mundo.player
		for tramo in [
			[Vector2(438.11,863.12),Vector2(443.06,860.98),1.25,"escalera Zoom"],
			[Vector2(441.29,878.08),Vector2(449.00,874.76),1.25,"rampa Zoom"],
			[Vector2(549.58,1039.92),Vector2(553.62,1038.17),0.8,"escalera Bonafide"]]:
			var inicio: Vector2 = tramo[0]
			var fin: Vector2 = tramo[1]
			mundo.streamer.load_sync(Vector3(inicio.x,0,inicio.y))
			p.global_position = Vector3(inicio.x,.18,inicio.y)
			p.velocity = Vector3.ZERO
			mundo.rig.yaw = atan2(inicio.x-fin.x,inicio.y-fin.y)
			await esperar(8)
			Input.action_press("move_forward")
			for k in 240:
				if Vector2(p.position.x,p.position.z).distance_to(fin) < .3:
					break
				await physics_frame
			Input.action_release("move_forward")
			if absf(p.position.y-float(tramo[2])) > .2 or Vector2(p.position.x,p.position.z).distance_to(fin) > .6:
				for n in p.get_slide_collision_count():
					print("Contacto ",p.get_slide_collision(n).get_collider().name)
				printerr("Acceso bloqueado: ",tramo[3]," en ",p.position)
				quit(1)
				return
			print("A pie: ",tramo[3]," altura ",p.position.y)
		quit()
		return
	var puntos := PackedVector2Array([Vector2(130,272),Vector2(142,297),Vector2(227,476),
		Vector2(266,564),Vector2(361,787),Vector2(446,956),Vector2(478,1017),
		Vector2(479,1025),Vector2(484,1032),Vector2(493,1035),Vector2(513,1049),Vector2(544,1081)])
	auto.position = Vector3(puntos[0].x,.3,puntos[0].y)
	mundo.streamer.load_sync(auto.position)
	auto.look_at(Vector3(puntos[1].x,.3,puntos[1].y))
	await esperar(8)
	var destino := 1
	var distancia := 0.0
	var anterior := puntos[0]
	for i in 9000:
		var pos := Vector2(auto.position.x, auto.position.z)
		distancia += pos.distance_to(anterior)
		anterior = pos
		if pos.distance_to(puntos[destino]) < 2.8:
			destino += 1
			if destino == puntos.size():
				print("Recorrido completo: %.0f m. Salud %.1f" % [distancia,auto.health.ratio()])
				quit(0 if auto.health.ratio() > .99 else 1)
				return
		var delta := puntos[destino]-pos
		var error := wrapf(atan2(-delta.x,-delta.y)-auto.rotation.y,-PI,PI)
		var volante := clampf(error*3,-1,1)
		Input.action_press("move_left",maxf(volante,0))
		Input.action_press("move_right",maxf(-volante,0))
		if auto.speed < (7.0 if destino>=7 else 16.0):
			Input.action_press("move_forward")
		else:
			Input.action_release("move_forward")
		await physics_frame
	printerr("Recorrido interrumpido en ",auto.position," hacia ",puntos[destino])
	quit(1)
