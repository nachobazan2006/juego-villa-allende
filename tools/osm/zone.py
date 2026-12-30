"""Configuración de zona y proyección lat/lon -> metros locales.

Sistema local (igual que Godot): x = este, z = sur (norte = -z), y = arriba.
Proyección equirectangular local centrada en la zona: error < 1 cm en 500 m.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EARTH_R = 6_371_008.8
M_PER_DEG = math.pi * EARTH_R / 180.0


def load_zone(zone_id: str) -> dict:
    return json.loads((ROOT / "data" / "zones" / f"{zone_id}.json").read_text(encoding="utf-8"))


def bbox_deg(zone: dict, half_m: float) -> tuple[float, float, float, float]:
    lat0, lon0 = zone["center_lat"], zone["center_lon"]
    dlat = half_m / M_PER_DEG
    dlon = half_m / (M_PER_DEG * math.cos(math.radians(lat0)))
    return lat0 - dlat, lon0 - dlon, lat0 + dlat, lon0 + dlon


def area_of(half):
    """Zona de juego como polígono: un número es el medio lado del cuadrado centrado en 0,0."""
    from shapely.geometry import box
    return box(-half, -half, half, half) if isinstance(half, (int, float)) else half


class Projector:
    def __init__(self, lat0: float, lon0: float):
        self.lat0 = lat0
        self.lon0 = lon0
        self.kx = M_PER_DEG * math.cos(math.radians(lat0))

    def to_xz(self, lat: float, lon: float) -> tuple[float, float]:
        return (lon - self.lon0) * self.kx, -(lat - self.lat0) * M_PER_DEG

    def to_latlon(self, x: float, z: float) -> tuple[float, float]:
        return self.lat0 - z / M_PER_DEG, self.lon0 + x / self.kx
