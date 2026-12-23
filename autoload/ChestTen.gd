class_name ChestTen
extends RefCounted
## Opening a chest ten times at once (owner, 2026-12-23): ten keys, or the chest's currency at the price of the Shop's bundle of ten keys
## (data/shop.json), so it costs the same as buying that bundle and opening with it. Every pull counts for the pity like a single one.

const COUNT: int = 10


## What ten openings cost: {"currency", "amount"}; empty when the chest cannot be opened ten at a time that way.
static func cost(box: Dictionary, payment_mode: String) -> Dictionary:
	var key: Dictionary = box.get("cost", {}) as Dictionary
	if payment_mode == "PRIMARY":
		return {"currency": str(key.get("currency", "")), "amount": int(key.get("amount", 1)) * COUNT}
	if payment_mode == "FALLBACK":
		for block: String in ShopData.blocks():
			if ShopData.item(block) == str(key.get("currency", "")) and ShopData.price(block, COUNT) > 0:
				return {"currency": ShopData.currency(block), "amount": ShopData.price(block, COUNT)}
	return {}


static func can_pay(box: Dictionary, payment_mode: String) -> bool:
	var c: Dictionary = cost(box, payment_mode)
	return not c.is_empty() and int(_root("SaveManager").call("get_currency", str(c["currency"]))) >= int(c["amount"])


## Pays once and opens ten. {"opened": true, "results": [ten answers like open_lootbox's]}, or {"opened": false, "reason"} with nothing spent.
static func open(box_id: String, payment_mode: String) -> Dictionary:
	var box: Dictionary = _root("DataManager").call("get_lootbox", box_id) as Dictionary
	if box.is_empty():
		return {"opened": false, "reason": "UNKNOWN_BOX"}
	var c: Dictionary = cost(box, payment_mode)
	var sm: Node = _root("SaveManager")
	if c.is_empty() or not bool(sm.call("spend_currency", str(c["currency"]), int(c["amount"]), false)):
		return {"opened": false, "reason": "PAYMENT_FAILED"}
	var results: Array[Dictionary] = []
	for i: int in COUNT:
		results.append(_root("InventoryManager").call("pull_chest", box) as Dictionary)
	sm.call("save_game")
	return {"opened": true, "results": results}


## The best of the ten: the highest rank, the first of its rank.
static func best(results: Array[Dictionary]) -> Dictionary:
	var top: Dictionary = {}
	for r: Dictionary in results:
		if top.is_empty() or RankStyle.gear_index(str(r["rank"])) > RankStyle.gear_index(str(top["rank"])):
			top = r
	return top


static func _root(node_name: String) -> Node:
	return (Engine.get_main_loop() as SceneTree).root.get_node(node_name)
