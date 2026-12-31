class_name Company
extends RefCounted
## Gente que está junta: dos que caminan a la par o un grupito parado en ronda. Reparte quién habla y quién escucha.
## Se deshace si a alguno lo asustan, le pegan o se queda atrás; cada uno sigue por su lado.

const GAP := 0.38             ## medio ancho entre los dos que caminan (m)
const LOST := 9.0
const CALM := [Pedestrian.Mode.WALK, Pedestrian.Mode.IDLE, Pedestrian.Mode.HANG]

var who: Array[Pedestrian] = []
var walking := false
var _left := 0.0              ## segundos que le quedan al grupito
var _t := 0.0
var _speaker := 0
var _behind_t := 0.0          ## algo tapa el paso al lado: va atrás un rato
var _off_t := 0.0


static func walk(a: Pedestrian, b: Pedestrian) -> Company:
	var g := Company.new()
	g.walking = true
	g._left = INF
	a._lane = GAP
	b._lane = -GAP
	g._join([a, b])
	return g


static func stand(list: Array[Pedestrian], seconds: float) -> Company:
	var g := Company.new()
	g._left = seconds
	g._join(list)
	return g


func _join(list: Array[Pedestrian]) -> void:
	who = list
	_speaker = randi() % who.size()
	for p in who:
		p.company = self


func leader() -> Pedestrian:
	return who[0]


## Falso cuando el grupo se terminó.
func step(delta: float) -> bool:
	_left -= delta
	var together := _left > 0.0
	for p: Variant in who:
		if not is_instance_valid(p) or (p as Node).is_queued_for_deletion() or not (p as Pedestrian).mode in CALM or p.is_down() or p.held:
			together = false
	if together and walking and who[0].global_position.distance_to(who[1].global_position) > LOST:
		together = false
	if not together:
		part()
		return false
	_t -= delta
	if _t <= 0.0:
		_talk()
	_look()
	return true


func part() -> void:
	for p: Variant in who:
		if is_instance_valid(p) and (p as Pedestrian).company == self:
			(p as Pedestrian).move_on()
	who.clear()


## Le toca a otro: mueve las manos mientras alguno asiente o niega.
func _talk() -> void:
	_speaker = (_speaker + randi_range(1, who.size() - 1)) % who.size()
	var s := randf_range(2.0, 5.0)
	who[_speaker].body().gesture("manos2" if walking else ["manos", "manos2", "manos3"].pick_random(), s)
	for i in who.size():
		if i != _speaker and randf() < 0.6:
			who[i].body().gesture("asentir" if randf() < 0.8 else "negar", randf_range(1.0, 2.0))
	_t = s + randf_range(0.2, 1.5)


func _look() -> void:
	for i in who.size():
		var at := who[_speaker if i != _speaker else (_speaker + 1) % who.size()].global_position
		# caminando también miran para adelante
		who[i].body().gaze = at if not walking or fposmod(_t + i * 1.7, 4.0) < 2.4 else Vector3.INF


## El que guía afloja si el otro quedó atrás.
func pace() -> float:
	return clampf(1.6 - who[0].global_position.distance_to(who[1].global_position) * 0.35, 0.3, 1.0) if walking else 1.0


## Velocidad del que acompaña: al costado del que guía o, si no entra, atrás.
func beside(p: Pedestrian, delta: float) -> Vector3:
	var a := who[0]
	var dir := a.heading()
	var at := Vector2(a.global_position.x, a.global_position.z)
	var here := Vector2(p.global_position.x, p.global_position.z)
	_behind_t -= delta
	var goal := at - dir * 0.95 if _behind_t > 0.0 else at - Vector2(-dir.y, dir.x) * GAP * 2.0
	var off := goal - here
	_off_t = _off_t + delta if off.length() > 0.9 else 0.0
	if _off_t > 1.5:
		_behind_t = 4.0
		_off_t = 0.0
	var v := Vector2(a.velocity.x, a.velocity.z)
	if v.length() < 0.1 and off.length() < 0.2:
		return Vector3.ZERO
	v = (v + off * 1.8).limit_length(p.walk_speed * 1.6)
	return Vector3(v.x, 0, v.y)
