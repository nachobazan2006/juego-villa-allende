class_name AttackDef
extends Resource
## Un golpe de la combinación de piñas, como dato (defs/*.tres). Los tiempos van en segundos.

@export var name := "piña"
@export var hand := 0              ## 0 izquierda, 1 derecha (animación)
@export var damage := 10.0
@export var reach := 1.0           ## m desde el pecho hasta el centro de la zona de golpe
@export var radius := 0.45         ## radio de la zona de golpe
@export var windup := 0.08         ## preparación (no golpea todavía)
@export var active := 0.08         ## ventana en que el puño golpea
@export var recovery := 0.2        ## vuelta a la guardia
@export var knockback := 2.5       ## empuje al que recibe, m/s
@export var lunge := 1.5           ## avance del que pega, m/s durante la preparación
@export var heavy := false         ## tumba más fácil
@export var combo_window := 0.35   ## tiempo después de terminar para encadenar el siguiente


func total() -> float:
	return windup + active + recovery
