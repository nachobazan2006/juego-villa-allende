class_name Workshop
extends Node3D
## Talleres: se llega manejando y con la G se arregla el auto o, si está sano, se pinta (decisión 105).
## Están frente a dos locales reales que ya estaban en el mapa. Si la policía te busca pero no te ve, la pintura los despista.

## [nombre, x, z] del lugar donde se frena.
const SPOTS := [["Gomería", 154.2, 863.0], ["Taller Allocco", 1060.0, 1819.8]]
const REACH := 8.0
const SLOW := 3.0
const COLORS := ["#b3121d", "#1d3f8f", "#e9e9e6", "#17181a", "#c9a227", "#2f6b3c", "#8b8f94", "#d8601c", "#5a2a6e", "#7fb4d6"]

signal worked(c: Car)
var _next := 0


## Para el mapa: [nombre, x, z, tipo].
static func on_map() -> Array:
	return SPOTS.map(func(s: Array) -> Array: return [s[0], s[1], s[2], "taller"])


func _ready() -> void:
	_next = randi() % COLORS.size()
	for s: Array in SPOTS:
		var mark := Mark.make(Color(1.0, 0.6, 0.2))
		add_child(mark)
		mark.position = Vector3(s[1], Terrain.height_at(s[1], s[2]) + 2.6, s[2])


static func here(c: Car) -> bool:
	if c == null or c.moving() > SLOW:
		return false
	var p := Vector2(c.global_position.x, c.global_position.z)
	return SPOTS.any(func(s: Array) -> bool: return p.distance_to(Vector2(s[1], s[2])) < REACH)


static func repair_price(c: Car) -> int:
	return ceili((1.0 - c.health.ratio()) * Wallet.rate("taller_arreglo") / 500.0) * 500


static func needs_repair(c: Car) -> bool:
	return c.health.ratio() < 0.995


## Lo que se lee al frenar ahí ("" = no está en un taller).
func hint(c: Car, police: Police) -> String:
	if not here(c):
		return ""
	if police and police.level > 0 and police.seen():
		return "Con la policía encima no te atienden"
	if needs_repair(c):
		return "G: arreglar (%s)" % Wallet.text(repair_price(c))
	if c.def.police:
		return "Un móvil no te lo pinta nadie"
	return "G: pintar de otro color (%s)" % Wallet.text(Wallet.price("taller_pintura"))


## Hace el trabajo y devuelve el aviso.
func use(c: Car, wallet: Wallet, police: Police) -> String:
	if not here(c):
		return "Buscá un taller en el mapa (M)"
	if police and police.level > 0 and police.seen():
		return "Con la policía encima no te atienden."
	if needs_repair(c):
		if not wallet.spend(repair_price(c)):
			return "No te alcanza: sale %s." % Wallet.text(repair_price(c))
		c.repair()
		worked.emit(c)
		return "Quedó como nuevo."
	if c.def.police:
		return "Un móvil no te lo pinta nadie."
	if not wallet.spend(Wallet.price("taller_pintura")):
		return "No te alcanza: sale %s." % Wallet.text(Wallet.price("taller_pintura"))
	_next = (_next + 1) % COLORS.size()
	c.repaint(Color.html(COLORS[_next]))
	worked.emit(c)
	if police and police.level > 0:
		police.clear()
		return "Pintado. La policía ya no te reconoce."
	return "Pintado. Quedó un caño."
