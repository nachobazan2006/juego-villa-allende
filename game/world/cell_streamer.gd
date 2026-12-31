class_name CellStreamer
extends Node3D
## Carga y descarga celdas de 250 m alrededor de un punto. El armado de mallas corre en hilos
## (WorkerThreadPool); los nodos se agregan de a una celda por cuadro para no trabar.
##
## Modo "real": las celdas de la zona tal cual.
## Modo "simulated": grilla grande que repite la zona espejándola por baldosas (los bordes coinciden).
## En simulado NO se reutilizan resultados: cada celda se lee y arma de cero, como si fuera única.

signal cell_attached(cell: Vector2i, cars: Array)
signal cell_removed(cell: Vector2i)

var zone: ZoneData
var simulated := false
var grid := Vector2i.ONE
var low := Vector2i.ZERO  ## primera celda: negativa si el recorrido sale hacia el oeste
var offset_cells := Vector2i.ZERO  ## celda de la grilla donde empieza la zona real
var load_radius := 420.0
var unload_radius := 560.0
var max_tasks := 2
var attach_per_frame := 1

var _styles: CellBuilder.Styles
var _tree_meshes: Dictionary
var _loaded: Dictionary = {}  # Vector2i -> Node3D
var _tasks: Dictionary = {}  # Vector2i -> [task_id, t_request_usec]
var _results: Dictionary = {}  # Vector2i -> Dictionary (escrito por hilos)
var _mutex := Mutex.new()
var _to_attach: Array = []  # [cell, result, t_request]
var load_log: Array = []  # [{cell, total_ms, build_ms, attach_ms, tris}]


func setup(z: ZoneData, sim: bool, sim_cells: Vector2i, styles: CellBuilder.Styles, tree_meshes: Dictionary) -> void:
	zone = z
	simulated = sim
	_styles = styles
	_tree_meshes = tree_meshes
	var n := zone.cells_per_side
	if simulated:
		grid = sim_cells
		var tiles := Vector2i(grid.x / n, grid.y / n)
		offset_cells = Vector2i(((tiles.x / 2) / 2) * 2 * n, ((tiles.y / 2) / 2) * 2 * n)
	else:
		grid = Vector2i(n, n)
		for c: Vector2i in zone.cells:
			grid = grid.max(c + Vector2i.ONE)
			low = low.min(c)
		offset_cells = Vector2i.ZERO


## Centro (x, z) en el mundo de la celda c de la grilla.
func cell_center(c: Vector2i) -> Vector2:
	var half := zone.size_m * 0.5
	return Vector2((c.x - offset_cells.x + 0.5) * zone.cell_m - half, (c.y - offset_cells.y + 0.5) * zone.cell_m - half)


## Baldosa (copia de la zona) que contiene la celda c, relativa a la zona real.
func tile_of(c: Vector2i) -> Vector2i:
	var n := zone.cells_per_side
	return Vector2i(floori(float(c.x - offset_cells.x) / n), floori(float(c.y - offset_cells.y) / n))


## [[celda_x_origen, espejada_x], [celda_z_origen, espejada_z]]
func source_of(c: Vector2i) -> Array:
	if not simulated:
		return [[c.x, false], [c.y, false]]
	var n := zone.cells_per_side
	var out := []
	for v: int in [c.x - offset_cells.x, c.y - offset_cells.y]:
		var tile := floori(float(v) / n)
		var s := v - tile * n
		var mirrored := absi(tile) % 2 == 1
		if mirrored:
			s = n - 1 - s
		out.append([s, mirrored])
	return out


func world_bounds() -> Rect2:
	var a := cell_center(low) - Vector2.ONE * zone.cell_m * 0.5
	return Rect2(a, Vector2(grid - low) * zone.cell_m)


func loaded_count() -> int:
	return _loaded.size()


func pending_count() -> int:
	return _tasks.size() + _to_attach.size()


func update_focus(focus: Vector3) -> void:
	var f := Vector2(focus.x, focus.z)
	Meshes.set_focus(focus)
	for c: Vector2i in _loaded.keys():
		if cell_center(c).distance_to(f) > unload_radius:
			(_loaded[c] as Node3D).queue_free()
			_loaded.erase(c)
			cell_removed.emit(c)
	var want: Array = []
	var r := int(ceil(load_radius / zone.cell_m)) + 1
	var base := Vector2i(floori((f.x + zone.size_m * 0.5) / zone.cell_m), floori((f.y + zone.size_m * 0.5) / zone.cell_m)) + offset_cells
	for j in range(base.y - r, base.y + r + 1):
		for i in range(base.x - r, base.x + r + 1):
			var c := Vector2i(i, j)
			if (i < 0 or j < 0 or i >= grid.x or j >= grid.y) if simulated else not zone.cells.has(c):
				continue
			if _loaded.has(c) or _tasks.has(c) or _is_queued(c):
				continue
			var dist := cell_center(c).distance_to(f)
			if dist <= load_radius:
				want.append([dist, c])
	want.sort_custom(func(a: Array, b: Array) -> bool: return float(a[0]) < float(b[0]))
	for w: Array in want:
		if _tasks.size() >= max_tasks:
			break
		_request(w[1])
	_collect()
	_attach(attach_per_frame)


## Carga sincrónica (inicio): bloquea hasta tener todas las celdas alrededor de 'focus'.
func load_sync(focus: Vector3) -> float:
	var t0 := Time.get_ticks_usec()
	var saved := max_tasks
	max_tasks = 8
	update_focus(focus)
	while pending_count() > 0:
		_collect(true)
		_attach(1000)
		update_focus(focus)
	max_tasks = saved
	return (Time.get_ticks_usec() - t0) / 1000.0


func _is_queued(c: Vector2i) -> bool:
	for q: Array in _to_attach:
		if q[0] == c:
			return true
	return false


## Al cerrar, espera a las celdas en curso: el hilo no puede quedarse sin streamer.
func _exit_tree() -> void:
	for c: Vector2i in _tasks:
		WorkerThreadPool.wait_for_task_completion(int((_tasks[c] as Array)[0]))
	_tasks.clear()


func _request(c: Vector2i) -> void:
	var src := source_of(c)
	var sx: Array = src[0]
	var sz: Array = src[1]
	var path := zone.cell_path(int(sx[0]), int(sz[0]))
	var task := WorkerThreadPool.add_task(_run.bind(c, path, cell_center(c), bool(sx[1]), bool(sz[1])), false, "cell")
	_tasks[c] = [task, Time.get_ticks_usec()]


func _run(c: Vector2i, path: String, center: Vector2, mx: bool, mz: bool) -> void:
	var res := CellBuilder.build(path, _styles, center, mx, mz)
	_mutex.lock()
	_results[c] = res
	_mutex.unlock()


## block=true espera a todas las tareas en curso (sólo para la carga inicial).
func _collect(block: bool = false) -> void:
	var done: Array[Vector2i] = []
	for c: Vector2i in _tasks:
		if block or WorkerThreadPool.is_task_completed(int((_tasks[c] as Array)[0])):
			done.append(c)
	for c in done:
		var info: Array = _tasks[c]
		WorkerThreadPool.wait_for_task_completion(int(info[0]))
		_tasks.erase(c)
		_mutex.lock()
		var res: Dictionary = _results.get(c, {})
		_results.erase(c)
		_mutex.unlock()
		if not res.is_empty():
			_to_attach.append([c, res, int(info[1])])


func _attach(budget: int) -> void:
	while budget > 0 and not _to_attach.is_empty():
		var q: Array = _to_attach.pop_front()
		var c: Vector2i = q[0]
		var res: Dictionary = q[1]
		var t0 := Time.get_ticks_usec()
		_loaded[c] = CellBuilder.attach(res, self, cell_center(c), _tree_meshes)
		cell_attached.emit(c, res["cars"])
		var t1 := Time.get_ticks_usec()
		load_log.append({"cell": [c.x, c.y], "total_ms": (t1 - int(q[2])) / 1000.0,
			"build_ms": float(res["build_ms"]), "attach_ms": (t1 - t0) / 1000.0, "tris": int(res["tris"])})
		budget -= 1
