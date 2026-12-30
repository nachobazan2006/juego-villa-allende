class_name GameConfig
extends RefCounted
## Configuración: res://config/game.json + argumentos de línea de comando (después de "--").
## Ej.: VillaAllende.exe -- --bench --mode=simulated --minutes=10 --out=C:/ruta --label=etapa4

var zone: String = "polideportivo"
var world_mode: String = "real"  # real | simulated | empty
var sim_cells: Vector2i = Vector2i(18, 17)
var load_radius_m: float = 420.0
var unload_radius_m: float = 560.0
var sparring_pos: Vector2 = Vector2.INF  # muñeco de práctica; sin dato = no aparece
var traffic_cars: int = 14  # autos circulando alrededor del jugador (0 = sin tráfico)
var start_hour: float = DayNight.START_HOUR
var minute_s: float = 1.0  # segundos reales por minuto del juego (0 = reloj parado)
var bench: bool = false
var bench_minutes: float = 10.0
var bench_out: String = ""
var bench_label: String = "run"
var bench_seed: int = 1


static func load_from(path: String) -> GameConfig:
	var c := GameConfig.new()
	if FileAccess.file_exists(path):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
		if parsed is Dictionary:
			var d: Dictionary = parsed
			c.zone = str(d.get("zone", c.zone))
			c.world_mode = str(d.get("world_mode", c.world_mode))
			var sc: Array = d.get("sim_cells", [18, 17])
			c.sim_cells = Vector2i(int(sc[0]), int(sc[1]))
			c.load_radius_m = float(d.get("load_radius_m", c.load_radius_m))
			c.unload_radius_m = float(d.get("unload_radius_m", c.unload_radius_m))
			c.traffic_cars = int(d.get("traffic_cars", c.traffic_cars))
			c.start_hour = float(d.get("hora_inicio", c.start_hour))
			c.minute_s = float(d.get("segundos_por_minuto", c.minute_s))
			if d.has("sparring_pos"):
				var pp: Array = d["sparring_pos"]
				c.sparring_pos = Vector2(float(pp[0]), float(pp[1]))
	for arg: String in OS.get_cmdline_user_args():
		if arg == "--bench":
			c.bench = true
		elif arg.begins_with("--hora="):      # hora fija, para capturas y mediciones
			c.start_hour = float(arg.get_slice("=", 1))
			c.minute_s = 0.0
		elif arg.begins_with("--mode="):
			c.world_mode = arg.get_slice("=", 1)
		elif arg.begins_with("--zone="):
			c.zone = arg.get_slice("=", 1)
		elif arg.begins_with("--minutes="):
			c.bench_minutes = float(arg.get_slice("=", 1))
		elif arg.begins_with("--out="):
			c.bench_out = arg.get_slice("=", 1)
		elif arg.begins_with("--label="):
			c.bench_label = arg.get_slice("=", 1)
		elif arg.begins_with("--seed="):
			c.bench_seed = int(arg.get_slice("=", 1))
	return c
