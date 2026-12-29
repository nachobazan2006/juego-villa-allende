"""Genera benchmarks/comparacion.md a partir de los JSON de run_bench.ps1, en orden."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROWS = [
    ("Mundo", "world_mode", ""), ("Área (km²)", "world_km2", ""), ("Duración (s)", "duration_s", ""),
    ("FPS promedio", "fps_avg", ""), ("Cuadro p50 (ms)", "frame_ms_p50", ""),
    ("Cuadro p95 (ms) — meta ≤ 33", "frame_ms_p95", ""), ("Cuadro p99 (ms)", "frame_ms_p99", ""),
    ("Cuadro máx (ms)", "frame_ms_max", ""), ("% cuadros > 33 ms", "frames_over_33ms_pct", ""),
    ("RAM proceso inicial (MB)", "proc_working_mb_start", ""), ("RAM proceso final (MB)", "proc_working_mb_end", ""),
    ("RAM proceso pico (MB) — meta < 1536", "proc_working_mb_peak", ""),
    ("Memoria privada inicial/final (MB)", "proc_private_mb_start", "proc_private_mb_end"),
    ("Mem. Godot estática inicial/final (MB)", "static_mem_mb_start", "static_mem_mb_end"),
    ("Mem. video inicial/final (MB)", "video_mem_mb_start", "video_mem_mb_end"),
    ("Draw calls prom./máx", "draw_calls_avg", "draw_calls_max"),
    ("Triángulos prom./máx", "primitives_avg", "primitives_max"),
    ("Celdas cargadas en total", "cells_loaded_total", ""),
    ("Carga por celda prom./máx (ms)", "cell_load_ms_avg", "cell_load_ms_max"),
    ("  armado en hilo prom. (ms)", "cell_build_ms_avg_thread", ""),
    ("  agregado en hilo principal prom./máx (ms)", "cell_attach_ms_avg_main", "cell_attach_ms_max_main"),
    ("Carga inicial (ms)", "initial_load_ms", ""),
    ("RAM libre del sistema al empezar (MB)", "system_free_mb_at_start", ""),
]


def fmt(v):
    if v is None or v == "":
        return "—"
    if isinstance(v, float):
        return f"{v:,.1f}".replace(",", " ")
    return str(v)


def main(labels: list[str]) -> None:
    data = []
    for lb in labels:
        d = json.loads((ROOT / "benchmarks" / f"{lb}.json").read_text(encoding="utf-8-sig"))["summary"]
        data.append(d)
    lines = ["# Comparación de mediciones (ejecutable exportado, 1280×720, vsync apagado)", "",
             f"GPU: {data[0].get('gpu')} · Godot {data[0].get('godot')} · renderer {data[0].get('renderer')}", "",
             "| Métrica | " + " | ".join(labels) + " |", "|---|" + "---:|" * len(labels)]
    for name, k1, k2 in ROWS:
        cells = []
        for d in data:
            v = fmt(d.get(k1))
            if k2:
                v += " / " + fmt(d.get(k2))
            cells.append(v)
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    lines += ["", "Todo lo de esta tabla es **medido**. RAM de proceso = WorkingSet64 (PowerShell, cada 2 s); "
              "'inicial' = primera muestra pasados 15 s.", ""]
    (ROOT / "benchmarks" / "comparacion.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
