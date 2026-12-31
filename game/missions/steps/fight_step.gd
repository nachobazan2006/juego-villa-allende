class_name FightStep
extends MissionStep
## FIGHT: hacer rendir a uno o varios. Si son dos o más se pelean entre ellos hasta que el jugador se mete.

const NEAR := 14.0                  ## m a los que persiguen al jugador

@export var foes: Array[ActorSpot] = []
@export var guests: Array[ActorSpot] = []       ## miran y se apartan
@export var dialog := ""
@export var part_start := ""        ## gritos al empezar
@export var part_end := ""          ## y al rendirse
var _foes: Array[Actor] = []
var _angry := false                 ## ya le pegaron: se la agarran con el jugador
var _end_t := 0.0


func prepare(r: MissionRunner) -> void:
	_foes.clear()
	_angry = false
	_end_t = 0.0
	for s in foes:
		var a := r.cast(s)
		a.fighter = true
		a.brave = true
		a.struck.connect(func() -> void: _angry = true)
		_foes.append(a)
	for s in guests:
		var g := r.cast(s)
		g.watch = _foes[0]


func begin(r: MissionRunner) -> void:
	r.shout(dialog, part_start)


func tick(r: MissionRunner, delta: float) -> int:
	var left := 0
	for a in _foes:
		if a.mode != Pedestrian.Mode.YIELD:
			left += 1
	if left == 0:
		if _end_t == 0.0:
			r.shout(dialog, part_end)
		_end_t += delta
		return DONE if _end_t > 3.0 else GOING
	brawl(r)
	return GOING


## A quién le pega cada uno. También corre durante el paso anterior, para que ya se los vea peleando.
func brawl(r: MissionRunner) -> void:
	for i in _foes.size():
		var a := _foes[i]
		if a.mode == Pedestrian.Mode.YIELD:
			continue
		var want: Node3D = null
		if _angry:
			if r.player.global_position.distance_to(a.global_position) < NEAR and not r.player.health.is_dead():
				want = r.player
		elif _foes.size() > 1:
			want = _foes[(i + 1) % _foes.size()]
		if want and (a.mode != Pedestrian.Mode.FIGHT or a.rival() != want):
			a.provoke(want)


func objective(_r: MissionRunner) -> Vector2:
	for a in _foes:
		if a.mode != Pedestrian.Mode.YIELD:
			return Vector2(a.global_position.x, a.global_position.z)
	return Vector2.INF


func hud(_r: MissionRunner) -> String:
	var up := _foes.filter(func(a: Actor) -> bool: return a.mode != Pedestrian.Mode.YIELD)
	if up.is_empty():
		return "Se rindieron."
	return "%s (%s)" % [text, ", ".join(up.map(func(a: Actor) -> String: return a.display_name))]
