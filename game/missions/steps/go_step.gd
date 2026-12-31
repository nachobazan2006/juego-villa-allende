class_name GoStep
extends MissionStep
## GO: llegar a un lugar, a pie o en algo.

enum Need { ANY, FOOT, VEHICLE, BIKE }

@export var target_xz := Vector2.INF      ## INF = donde diga el paso siguiente
@export var radius := 4.0
@export var need := Need.ANY


func objective(r: MissionRunner) -> Vector2:
	if target_xz != Vector2.INF:
		return target_xz
	var n := r.next_step()
	return n.entry(r) if n else Vector2.INF


func tick(r: MissionRunner, _delta: float) -> int:
	var fits := true
	match need:
		Need.FOOT: fits = r.car == null
		Need.VEHICLE: fits = r.car != null
		Need.BIKE: fits = r.car != null and r.car.def.bike
	return DONE if fits and r.at.distance_to(objective(r)) < radius else GOING
