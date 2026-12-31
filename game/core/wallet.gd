class_name Wallet
extends RefCounted
## La plata del jugador. Sólo add() y spend() cambian el saldo, que nunca baja de cero.
## Los montos están en res://config/economia.json.

signal changed(balance: int, diff: int)

static var _prices: Dictionary = {}
var balance := 0


static func price(key: String) -> int:
	return int(rate(key))


static func rate(key: String) -> float:
	if _prices.is_empty():
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://config/economia.json"))
		if d is Dictionary:
			_prices = d
	if not _prices.has(key):
		push_error("Falta '%s' en economia.json" % key)
	return float(_prices.get(key, 0))


## 12500 -> "$12.500"
static func text(n: int) -> String:
	var s := str(absi(n))
	var i := s.length() - 3
	while i > 0:
		s = s.insert(i, ".")
		i -= 3
	return "$" + s


func _init(start := 0) -> void:
	balance = maxi(0, start)


func add(n: int) -> void:
	if n > 0:
		balance += n
		changed.emit(balance, n)


## Paga si alcanza; si no, no toca nada y devuelve false.
func spend(n: int) -> bool:
	if n < 0 or n > balance:
		return false
	if n > 0:
		balance -= n
		changed.emit(balance, -n)
	return true


## Lo que se pierde al quedar K.O.
func ko_loss() -> int:
	return mini(int(balance * rate("ko_parte")), price("ko_tope"))
