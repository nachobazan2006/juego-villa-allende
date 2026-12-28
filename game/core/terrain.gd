class_name Terrain
extends RefCounted
## Única fuente de altura del terreno. Hoy es plano; para sumar relieve, cambiar sólo esta función
## (y reemplazar el piso global de main.gd por HeightMapShape3D por celda).


static func height_at(_x: float, _z: float) -> float:
	return 0.0
