class_name Hit
extends RefCounted
## Un golpe: cuánto daño, hacia dónde empuja y quién lo dio.

var damage := 0.0
var dir := Vector3.ZERO  ## horizontal, normalizado: hacia donde sale despedido el que recibe
var knockback := 0.0     ## m/s de empuje
var heavy := false       ## golpe fuerte (último de la combinación): tumba más fácil
var lift := 0.0          ## m/s hacia arriba: lo atropellaron y sale por el aire
var source: Node3D
var ground := false      ## patada al que ya está en el piso
var kind := ""           ## golpe de HumanFight.MOVES ("" = el de siempre)


static func make(dmg: float, push_dir: Vector3, push: float, from: Node3D, is_heavy := false) -> Hit:
	var h := Hit.new()
	h.damage = dmg
	h.dir = Vector3(push_dir.x, 0.0, push_dir.z).normalized()
	h.knockback = push
	h.heavy = is_heavy
	h.source = from
	return h
