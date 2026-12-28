class_name BenchRecorder
extends Node
## Mide el rendimiento durante el recorrido automático y escribe un JSON al terminar.
## Métricas: tiempo de cuadro (promedio, p50, p95, p99, máx), FPS, memoria de Godot (estática y de video),
## draw calls, primitivas, objetos y tiempos de carga por celda. La memoria del PROCESO la mide run_bench.ps1.

const WARMUP_S := 5.0

var label := "run"
var out_dir := ""
var duration_s := 600.0
var streamer: CellStreamer
var info: Dictionary = {}  # datos fijos para el informe (modo, celdas, carga inicial...)
var shot_times: Array[float] = [8.0, 60.0, 180.0, 400.0]

var _t := 0.0
var _last_us := 0
var _frames := PackedFloat32Array()
var _samples: Array = []
var _next_sample := 0.0
var _mem_start := 0
var _vmem_start := 0
var _shots_taken := 0


func _ready() -> void:
	process_priority = 1000
	_last_us = Time.get_ticks_usec()


func _process(delta: float) -> void:
	var now := Time.get_ticks_usec()
	var dt_ms := (now - _last_us) / 1000.0
	_last_us = now
	_t += delta
	if _t < WARMUP_S:
		return
	if _mem_start == 0:
		_mem_start = OS.get_static_memory_usage()
		_vmem_start = int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED))
	_frames.append(dt_ms)
	if _t >= _next_sample:
		_next_sample = _t + 1.0
		_samples.append({
			"t": snappedf(_t, 0.1),
			"fps": Performance.get_monitor(Performance.TIME_FPS),
			"static_mb": OS.get_static_memory_usage() / 1048576.0,
			"video_mb": Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
			"draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			"primitives": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
			"objects": Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME),
			"cells": streamer.loaded_count() if streamer else 0,
		})
	if _shots_taken < shot_times.size() and _t >= shot_times[_shots_taken]:
		_shot("%s_%02d.png" % [label, _shots_taken])
		_shots_taken += 1
	if _t >= duration_s + WARMUP_S:
		_finish()


func _shot(name: String) -> void:
	if out_dir == "":
		return
	DirAccess.make_dir_recursive_absolute(out_dir + "/shots")
	get_viewport().get_texture().get_image().save_png(out_dir + "/shots/" + name)


static func _pct(sorted: PackedFloat32Array, p: float) -> float:
	if sorted.is_empty():
		return 0.0
	return sorted[clampi(int(ceil(p * sorted.size())) - 1, 0, sorted.size() - 1)]


static func _avg(vals: Array) -> float:
	if vals.is_empty():
		return 0.0
	var s := 0.0
	for v: Variant in vals:
		s += float(v)
	return s / vals.size()


func _finish() -> void:
	set_process(false)
	var sorted := _frames.duplicate()
	sorted.sort()
	var total := 0.0
	for f in _frames:
		total += f
	var mean := total / maxf(1.0, _frames.size())
	var dc: Array = _samples.map(func(s: Dictionary) -> float: return s["draw_calls"])
	var pr: Array = _samples.map(func(s: Dictionary) -> float: return s["primitives"])
	var loads: Array = streamer.load_log if streamer else []
	var lt: Array = loads.map(func(l: Dictionary) -> float: return l["total_ms"])
	var lb: Array = loads.map(func(l: Dictionary) -> float: return l["build_ms"])
	var la: Array = loads.map(func(l: Dictionary) -> float: return l["attach_ms"])
	var summary := {
		"label": label,
		"date": Time.get_datetime_string_from_system(),
		"godot": Engine.get_version_info()["string"],
		"renderer": RenderingServer.get_current_rendering_method(),
		"gpu": RenderingServer.get_video_adapter_name(),
		"resolution": str(get_viewport().get_visible_rect().size),
		"duration_s": snappedf(_t - WARMUP_S, 0.1),
		"frames": _frames.size(),
		"fps_avg": snappedf(1000.0 / mean, 0.1),
		"frame_ms_avg": snappedf(mean, 0.01),
		"frame_ms_p50": snappedf(_pct(sorted, 0.50), 0.01),
		"frame_ms_p95": snappedf(_pct(sorted, 0.95), 0.01),
		"frame_ms_p99": snappedf(_pct(sorted, 0.99), 0.01),
		"frame_ms_max": snappedf(sorted[sorted.size() - 1] if not sorted.is_empty() else 0.0, 0.01),
		"frames_over_33ms_pct": snappedf(100.0 * _count_over(_frames, 33.3) / maxf(1.0, _frames.size()), 0.01),
		"static_mem_mb_start": snappedf(_mem_start / 1048576.0, 0.1),
		"static_mem_mb_end": snappedf(OS.get_static_memory_usage() / 1048576.0, 0.1),
		"static_mem_mb_peak": snappedf(OS.get_static_memory_peak_usage() / 1048576.0, 0.1),
		"video_mem_mb_start": snappedf(_vmem_start / 1048576.0, 0.1),
		"video_mem_mb_end": snappedf(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, 0.1),
		"draw_calls_avg": snappedf(_avg(dc), 0.1),
		"draw_calls_max": dc.max() if not dc.is_empty() else 0,
		"primitives_avg": snappedf(_avg(pr), 1.0),
		"primitives_max": pr.max() if not pr.is_empty() else 0,
		"cells_loaded_total": loads.size(),
		"cell_load_ms_avg": snappedf(_avg(lt), 0.1),
		"cell_load_ms_max": snappedf(lt.max() if not lt.is_empty() else 0.0, 0.1),
		"cell_build_ms_avg_thread": snappedf(_avg(lb), 0.1),
		"cell_attach_ms_avg_main": snappedf(_avg(la), 0.1),
		"cell_attach_ms_max_main": snappedf(la.max() if not la.is_empty() else 0.0, 0.1),
	}
	summary.merge(info)
	var data := {"summary": summary, "samples": _samples, "cell_loads": loads}
	if out_dir != "":
		DirAccess.make_dir_recursive_absolute(out_dir)
		var f := FileAccess.open(out_dir + "/" + label + ".json", FileAccess.WRITE)
		f.store_string(JSON.stringify(data, "  "))
		f.close()
	print("BENCH_DONE ", JSON.stringify(summary))
	get_tree().quit()


static func _count_over(a: PackedFloat32Array, th: float) -> int:
	var n := 0
	for v in a:
		if v > th:
			n += 1
	return n
