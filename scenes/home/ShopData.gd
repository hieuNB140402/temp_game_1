class_name ShopData
extends RefCounted
## The Shop's key store (data/shop.json): the two key blocks, their single price and bundles, and the purchase. `normalKey` gives the
## A chest's key (save currency standardKeys), `specialKey` the S chest's key (goldenKeys). A bundle is `count` keys for `price` of the
## block's currency; the validator makes sure a bundle costs less per key than a single (validate_shop.py).

const PATH: String = "res://data/shop.json"
const KEY_ITEMS: Dictionary = {"normalKey": "standardKeys", "specialKey": "goldenKeys"}
const KEY_TITLES: Dictionary = {"normalKey": "NORMAL KEY", "specialKey": "SPECIAL KEY"}
const CURRENCY_NAMES: Dictionary = {"gold": "GOLD", "gems": "GEMS", "upgradeStones": "STONES", "standardKeys": "NORMAL KEY",
		"goldenKeys": "SPECIAL KEY", "hellEmber": "HELL EMBER"}

static var _cfg: Dictionary = {}


static func config() -> Dictionary:
	if _cfg.is_empty():
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH))
		_cfg = parsed as Dictionary if typeof(parsed) == TYPE_DICTIONARY else {}
	return _cfg


static func reload() -> void:
	_cfg = {}


## The key blocks in file order ("normalKey", "specialKey").
static func blocks() -> Array[String]:
	var out: Array[String] = []
	for k: Variant in config().keys():
		if KEY_ITEMS.has(k) and typeof(config()[k]) == TYPE_DICTIONARY:
			out.append(str(k))
	return out


## The currency a block is paid in ("gold", "gems").
static func currency(block: String) -> String:
	return str((config().get(block, {}) as Dictionary).get("currency", "gold"))


## The save currency a block gives ("standardKeys", "goldenKeys").
static func item(block: String) -> String:
	return str(KEY_ITEMS.get(block, ""))


## What can be bought, smallest first: [{count, price}], the single key first.
static func offers(block: String) -> Array[Dictionary]:
	var b: Dictionary = config().get(block, {}) as Dictionary
	var out: Array[Dictionary] = [{"count": 1, "price": int(b.get("single", 0))}]
	for v: Variant in b.get("bundles", []) as Array:
		var d: Dictionary = v as Dictionary
		out.append({"count": int(d.get("count", 0)), "price": int(d.get("price", 0))})
	return out


## The price of exactly `count` keys (one of the offers), or -1.
static func price(block: String, count: int) -> int:
	for o: Dictionary in offers(block):
		if int(o["count"]) == count:
			return int(o["price"])
	return -1


## How much cheaper a bundle is than the same keys one by one, in percent (0 for a single key).
static func saving_pct(block: String, count: int) -> int:
	var p: int = price(block, count)
	var one: int = price(block, 1)
	if p < 0 or one <= 0 or count <= 1:
		return 0
	return roundi(100.0 * (1.0 - float(p) / float(one * count)))


static func can_afford(block: String, count: int) -> bool:
	var p: int = price(block, count)
	return p > 0 and int(_sm().call("get_currency", currency(block))) >= p


## Buys `count` keys (one of the offers): spends the price, adds the keys. False and nothing changed when the offer is unknown or too dear.
static func buy_keys(block: String, count: int) -> bool:
	if not can_afford(block, count):
		return false
	var sm: Node = _sm()
	if not bool(sm.call("spend_currency", currency(block), price(block, count), false)):
		return false
	sm.call("add_currency", item(block), count)   # saves
	return true


static func _sm() -> Node:
	return (Engine.get_main_loop() as SceneTree).root.get_node("SaveManager")
