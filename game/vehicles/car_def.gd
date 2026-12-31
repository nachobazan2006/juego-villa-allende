class_name CarDef
extends Resource
## Definición de un auto arcade (datos, no código). Velocidades en m/s, medidas en metros.

@export var display_name := "Auto"
@export var max_speed := 24.0
@export var reverse_speed := 7.0
@export var acceleration := 9.0
@export var brake := 20.0
@export var drag := 1.5
@export var steer_rate := 2.2  ## rad/s a baja velocidad
@export var grip := 6.0  ## qué tan rápido la velocidad se alinea con la trompa (menos = derrapa)
@export var toughness := 100.0  ## daño que aguanta antes de quedar fundido
@export var size := Vector3(1.8, 1.45, 4.0)
@export var body_color := Color(0.75, 0.15, 0.12)

@export_group("Carrocería")
## Posiciones a lo largo, en fracción del largo: -0.5 = trompa, 0.5 = cola.
@export var cowl := -0.22        ## base del parabrisas
@export var roof_front := -0.05
@export var roof_rear := 0.3
@export var rear_base := 0.45    ## base de la luneta
@export var nose_h := 0.66       ## alturas en metros
@export var hood_h := 0.86
@export var belt_h := 0.92       ## línea de cintura (abajo de los vidrios)
@export var deck_h := 0.92       ## tapa del baúl o borde de la caja
@export var axle_front := -0.31
@export var axle_rear := 0.3
@export var wheel_r := 0.31
@export var windows := 2         ## vidrios por lado
@export var open_bed := false    ## camioneta con caja
@export var dark_bumpers := true

@export_group("Terminaciones")
enum Lights { SQUARE, SWEPT, TWIN }
@export var headlights := Lights.SQUARE
@export_range(4, 10) var spokes := 6
@export var roof_rails := false
@export var spoiler := false
@export var spare := false        ## auxilio en el portón
@export var police := false       ## móvil: gráfica, barra de luces y barral (PoliceKit)
@export var cargo := false        ## laterales de carga cerrados

@export_group("Moto")
@export var bike := false         ## dos ruedas, con el conductor a la vista (dibujo: MotoBody)
@export var cub := false          ## ciclomotor con escudo
@export var seat_h := 0.8         ## asiento: alto y posición a lo largo, en metros
@export var seat_z := 0.18
@export var engine_pitch := 1.0   ## tono del motor (más alto = motor más chico)
