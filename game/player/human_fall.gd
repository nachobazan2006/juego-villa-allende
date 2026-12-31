class_name HumanFall
## Caída de espaldas y levantada: posturas clave por las que pasa el cuerpo. Todo en el espacio del esqueleto
## (mira a +Z, izquierda = +X). La altura no se anota: Human apoya en el piso el punto más bajo de cada cuadro.

const FALL_S := 0.85
const RISE_S := 1.6

## Orden de los datos de cada postura.
enum { TIME, WEIGHT, BODY, SPINE, THIGH_L, CALF_L, THIGH_R, CALF_R, ARM_L, FORE_L, ARM_R, FORE_R }

## TIME: s. WEIGHT: 0 = manda el clip de estar parado. BODY: (inclinación, avance de la cadera, giro); SPINE: (columna, cabeza, torsión).
const FALL := [
	[0.0, 0.0, Vector3(0, 0, 0), Vector3(0, 0, 0), Vector3(0.05, -1, 0), Vector3(0, -1, 0), Vector3(-0.05, -1, 0), Vector3(0, -1, 0),
		Vector3(0.3, -0.9, 0.2), Vector3(0.2, -0.7, 0.6), Vector3(-0.3, -0.9, 0.2), Vector3(-0.2, -0.7, 0.6)],
	[0.2, 1.0, Vector3(-0.3, -0.14, 0.05), Vector3(0.1, 0.25, 0.1), Vector3(0.15, -0.85, 0.55), Vector3(0, -0.85, -0.5), Vector3(-0.12, -0.75, 0.65), Vector3(0, -0.9, -0.4),
		Vector3(0.6, -0.35, 0.6), Vector3(0.3, 0.2, 0.9), Vector3(-0.6, -0.4, 0.5), Vector3(-0.3, 0.1, 0.9)],
	[0.42, 1.0, Vector3(-0.7, -0.44, 0.1), Vector3(0.35, 0.35, 0.1), Vector3(0.2, 0.3, 0.93), Vector3(0.05, -0.75, 0.6), Vector3(-0.25, 0.45, 0.85), Vector3(0, -0.8, 0.45),
		Vector3(0.6, -0.45, -0.5), Vector3(0.2, -0.75, -0.5), Vector3(-0.65, -0.4, -0.45), Vector3(-0.2, -0.7, -0.5)],
	[0.6, 1.0, Vector3(-1.42, -0.52, 0.06), Vector3(0.12, 0.3, 0.05), Vector3(0.2, 0.42, 0.88), Vector3(0.05, 0.05, 1), Vector3(-0.3, 0.6, 0.75), Vector3(0, -0.35, 0.9),
		Vector3(0.85, 0.1, -0.2), Vector3(0.6, 0.2, -0.6), Vector3(-0.85, 0.1, -0.1), Vector3(-0.6, 0.25, -0.6)],
	[0.85, 1.0, Vector3(-1.55, -0.52, 0.0), Vector3(0.0, -0.02, 0.0), Vector3(0.24, 0.02, 0.97), Vector3(0.12, -0.08, 0.99), Vector3(-0.42, 0.42, 0.8), Vector3(0.12, -0.72, 0.68),
		Vector3(0.8, -0.16, 0.4), Vector3(0.35, 0.02, 0.9), Vector3(-0.85, -0.16, -0.25), Vector3(-0.1, 0.02, -1)],
]
const RISE := [
	[0.0, 1.0, Vector3(-1.55, -0.52, 0.0), Vector3(0.0, -0.02, 0.0), Vector3(0.24, 0.02, 0.97), Vector3(0.12, -0.08, 0.99), Vector3(-0.42, 0.42, 0.8), Vector3(0.12, -0.72, 0.68),
		Vector3(0.8, -0.16, 0.4), Vector3(0.35, 0.02, 0.9), Vector3(-0.85, -0.16, -0.25), Vector3(-0.1, 0.02, -1)],
	[0.28, 1.0, Vector3(-1.2, -0.52, -0.12), Vector3(0.4, 0.4, -0.15), Vector3(0.25, 0.15, 0.95), Vector3(0.08, -0.35, 0.93), Vector3(-0.3, 0.6, 0.74), Vector3(0.05, -0.92, 0.3),
		Vector3(0.65, -0.65, -0.3), Vector3(0.3, -0.75, 0.5), Vector3(-0.5, -0.1, 0.85), Vector3(0.1, 0.25, 0.95)],
	[0.6, 1.0, Vector3(-0.5, -0.5, -0.15), Vector3(0.5, 0.15, -0.1), Vector3(0.35, 0.38, 0.85), Vector3(-0.25, -0.75, 0.3), Vector3(-0.2, 0.62, 0.75), Vector3(0.02, -0.98, -0.12),
		Vector3(0.45, -0.75, -0.5), Vector3(0.15, -0.95, -0.2), Vector3(-0.2, -0.6, 0.75), Vector3(0.15, 0.1, 0.97)],
	[0.92, 1.0, Vector3(0.45, -0.32, -0.05), Vector3(0.4, -0.35, 0.0), Vector3(0.15, -0.8, 0.5), Vector3(0.0, 0.12, -1), Vector3(-0.18, 0.03, 1), Vector3(0.02, -0.98, -0.2),
		Vector3(0.25, -0.9, 0.35), Vector3(-0.1, -0.75, 0.65), Vector3(-0.12, -0.75, 0.6), Vector3(0.1, -0.5, 0.85)],
	[1.24, 1.0, Vector3(0.4, -0.12, 0.0), Vector3(0.3, -0.35, 0.0), Vector3(0.1, -0.97, 0.22), Vector3(0.0, -0.74, -0.68), Vector3(-0.12, -0.62, 0.78), Vector3(0.0, -0.93, -0.36),
		Vector3(0.15, -0.95, 0.25), Vector3(-0.05, -0.75, 0.65), Vector3(-0.15, -0.9, 0.4), Vector3(0.05, -0.7, 0.7)],
	[1.6, 0.0, Vector3(0, 0, 0), Vector3(0, 0, 0), Vector3(0.05, -1, 0), Vector3(0, -1, 0), Vector3(-0.05, -1, 0), Vector3(0, -1, 0),
		Vector3(0.2, -0.95, 0.1), Vector3(0.05, -0.9, 0.35), Vector3(-0.2, -0.95, 0.1), Vector3(-0.05, -0.9, 0.35)],
]

## Qué apoya en el piso y a cuánto queda la piel del hueso. Acostado o sentado manda el tronco; si no, las piernas.
const TRUNK := {"Head": 0.09, "Spine2": 0.12, "Spine1": 0.1, "Pelvis": 0.11}
const LEGS := {"L Calf": 0.06, "R Calf": 0.06, "L Foot": 0.0, "R Foot": 0.0, "L Toe0": 0.03, "R Toe0": 0.03}      # pies: además, el alto del hueso al estar parado


## Grosor del cuerpo mientras rueda, alrededor de cada hueso.
const ROUND := {"Head": 0.1, "Spine2": 0.13, "Pelvis": 0.13, "L Calf": 0.06, "R Calf": 0.06, "L Foot": 0.05, "R Foot": 0.05,
	"L Forearm": 0.05, "R Forearm": 0.05, "L Hand": 0.03, "R Hand": 0.03}


## Rodando: brazos y piernas sueltos, recogidos y a destiempo. k = 0 a 1.
static func flop(p: Array, t: float, k: float) -> void:
	var a := sin(t * 13.0)
	var b := sin(t * 10.0 + 1.7)
	var to := [Vector3(0.12, 0.35 + 0.3 * a, 0.9), Vector3(0.05, -0.45 + 0.25 * b, 0.85), Vector3(-0.12, 0.3 - 0.3 * b, 0.9), Vector3(-0.05, -0.55 - 0.25 * a, 0.8),
		Vector3(0.5, 0.35 + 0.3 * b, 0.6), Vector3(-0.35, 0.7, -0.45 + 0.4 * a), Vector3(-0.5, 0.3 - 0.3 * a, 0.5), Vector3(0.3, 0.75, -0.4 - 0.4 * b)]
	for i in to.size():
		p[THIGH_L + i] = (p[THIGH_L + i] as Vector3).lerp(to[i], k * 0.85)
	p[SPINE] = (p[SPINE] as Vector3) + Vector3(0.3 + 0.15 * b, 0.3 * a, 0.2 * b) * k


## Entre estos segundos de la levantada el pie derecho queda clavado en el piso.
const PLANT := Vector2(0.45, 1.5)


## Postura en el segundo t, suavizada entre las claves vecinas.
static func at(keys: Array, t: float) -> Array:
	var n := keys.size()
	var i := 0
	while i < n - 2 and t > float(keys[i + 1][TIME]):
		i += 1
	var a: Array = keys[i]
	var b: Array = keys[i + 1]
	var p: Array = keys[maxi(i - 1, 0)]
	var q: Array = keys[mini(i + 2, n - 1)]
	var span: float = b[TIME] - a[TIME]
	var k := clampf((t - float(a[TIME])) / span, 0.0, 1.0)
	var out := [t, lerpf(a[WEIGHT], b[WEIGHT], smoothstep(0.0, 1.0, k))]
	var before: float = p[TIME] - a[TIME] if i > 0 else -span
	var after: float = q[TIME] - a[TIME] if i + 2 < n else span * 2.0
	for j in range(BODY, FORE_R + 1):
		out.append((a[j] as Vector3).cubic_interpolate_in_time(b[j], p[j], q[j], k, span, before, after))
	return out
