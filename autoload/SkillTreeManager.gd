extends Node
## Per-hero skill tree: farm-to-unlock nodes (Hell Ember + Gold) and the equipped skill loadout.

const EMBER_KEY: String = "hellEmber"


func _ready() -> void:
	migrate_all()


## A tree with a newer `version` than the player's saved one replaces the old tree: the unlocked nodes and the loadout are cleared and what they cost
## (tree `legacyRefund`, by old node id) goes back to the wallet. Returns the refund of the last migrated hero (for tests / a message).
func migrate_all() -> Dictionary:
	var refunded: Dictionary = {}
	for hero_id: Variant in _dm().call("get_skill_tree_hero_ids"):
		var r: Dictionary = migrate(str(hero_id))
		if not r.is_empty():
			refunded[str(hero_id)] = r
	return refunded


func migrate(hero_id: String) -> Dictionary:
	var def: Dictionary = get_tree_def(hero_id)
	var version: int = int(def.get("version", 1))
	var all: Dictionary = _sm().get("data").get("skillTree", {})
	var raw: Dictionary = all.get(hero_id, {})
	if version <= int(raw.get("version", 1)):
		return {}
	var refund: Dictionary = {EMBER_KEY: 0, "gold": 0}
	for old_id: Variant in raw.get("unlocked", []):
		var cost: Dictionary = (def.get("legacyRefund", {}) as Dictionary).get(str(old_id), {}) as Dictionary
		refund[EMBER_KEY] = int(refund[EMBER_KEY]) + int(cost.get(EMBER_KEY, 0))
		refund["gold"] = int(refund["gold"]) + int(cost.get("gold", 0))
	var had_progress: bool = not (raw.get("unlocked", []) as Array).is_empty() or raw.has("loadout")
	all[hero_id] = {"unlocked": [], "version": version}
	_sm().get("data")["skillTree"] = all
	for key: String in refund:
		if int(refund[key]) > 0:
			_sm().call("add_currency", key, int(refund[key]), false)
	_sm().call("save_game")
	return refund if had_progress else {EMBER_KEY: 0, "gold": 0}


func has_tree(hero_id: String) -> bool:
	return not get_tree_def(hero_id).is_empty()


func get_tree_def(hero_id: String) -> Dictionary:
	return _dm().call("get_skill_tree", hero_id)


func get_max_loadout(hero_id: String) -> int:
	return int(get_tree_def(hero_id).get("maxLoadout", 6))


func get_node_def(hero_id: String, node_id: String) -> Dictionary:
	for n: Variant in get_tree_def(hero_id).get("nodes", []):
		if str((n as Dictionary).get("id", "")) == node_id:
			return n as Dictionary
	return {}


## A skill that costs nothing is open from the start, wherever it stands in its branch.
func is_starter(node: Dictionary) -> bool:
	var cost: Dictionary = node.get("cost", {})
	return int(cost.get(EMBER_KEY, 0)) == 0 and int(cost.get("gold", 0)) == 0


func is_unlocked(hero_id: String, node_id: String) -> bool:
	var node: Dictionary = get_node_def(hero_id, node_id)
	if node.is_empty():
		return false
	return is_starter(node) or _state(hero_id)["unlocked"].has(node_id)


func is_skill_unlocked(hero_id: String, skill_id: String) -> bool:
	for n: Variant in get_tree_def(hero_id).get("nodes", []):
		if str((n as Dictionary).get("skillId", "")) == skill_id:
			return is_unlocked(hero_id, str((n as Dictionary)["id"]))
	return false


func can_unlock(hero_id: String, node_id: String) -> Dictionary:
	var node: Dictionary = get_node_def(hero_id, node_id)
	if node.is_empty():
		return {"ok": false, "reason": Loc.t("Unknown skill")}
	if is_unlocked(hero_id, node_id):
		return {"ok": false, "reason": Loc.t("Already unlocked")}
	for req: Variant in node.get("requires", []):
		if not is_unlocked(hero_id, str(req)):
			var rn: Dictionary = get_node_def(hero_id, str(req))
			var sk: Dictionary = _dm().call("get_skill", str(rn.get("skillId", "")))
			return {"ok": false, "reason": Loc.t("Requires %s") % Loc.t(str(sk.get("name", req)))}
	var cost: Dictionary = node.get("cost", {})
	var sm: Node = _sm()
	if int(sm.call("get_currency", EMBER_KEY)) < int(cost.get(EMBER_KEY, 0)):
		return {"ok": false, "reason": Loc.t("Not enough Hell Ember")}
	if int(sm.call("get_currency", "gold")) < int(cost.get("gold", 0)):
		return {"ok": false, "reason": Loc.t("Not enough Gold")}
	return {"ok": true, "reason": ""}


func unlock(hero_id: String, node_id: String) -> bool:
	if not bool(can_unlock(hero_id, node_id)["ok"]):
		return false
	var cost: Dictionary = get_node_def(hero_id, node_id).get("cost", {})
	var sm: Node = _sm()
	sm.call("spend_currency", EMBER_KEY, int(cost.get(EMBER_KEY, 0)), false)
	sm.call("spend_currency", "gold", int(cost.get("gold", 0)), false)
	var st: Dictionary = _state(hero_id)
	(st["unlocked"] as Array).append(node_id)
	var loadout: Array = st["loadout"]
	var skill_id: String = str(get_node_def(hero_id, node_id).get("skillId", ""))
	if st["loadoutSet"] and loadout.size() < get_max_loadout(hero_id):
		loadout.append(skill_id)
	_save_state(hero_id, st)
	return true


func get_unlocked_skill_ids(hero_id: String) -> Array[String]:
	var out: Array[String] = []
	for n: Variant in get_tree_def(hero_id).get("nodes", []):
		if is_unlocked(hero_id, str((n as Dictionary)["id"])):
			out.append(str((n as Dictionary).get("skillId", "")))
	return out


## Equipped combat skills (max `maxLoadout`). Defaults to the first unlocked skills until the player edits it.
func get_loadout(hero_id: String) -> Array[String]:
	var unlocked: Array[String] = get_unlocked_skill_ids(hero_id)
	var st: Dictionary = _state(hero_id)
	var out: Array[String] = []
	if not bool(st["loadoutSet"]):
		return unlocked.slice(0, get_max_loadout(hero_id))
	for sid: Variant in st["loadout"]:
		if unlocked.has(str(sid)) and not out.has(str(sid)) and out.size() < get_max_loadout(hero_id):
			out.append(str(sid))
	return out


func is_equipped(hero_id: String, skill_id: String) -> bool:
	return get_loadout(hero_id).has(skill_id)


func toggle_equip(hero_id: String, skill_id: String) -> bool:
	if not is_skill_unlocked(hero_id, skill_id):
		return false
	var cur: Array[String] = get_loadout(hero_id)
	if cur.has(skill_id):
		cur.erase(skill_id)
	elif cur.size() < get_max_loadout(hero_id):
		cur.append(skill_id)
	else:
		return false
	var st: Dictionary = _state(hero_id)
	st["loadout"] = cur; st["loadoutSet"] = true
	_save_state(hero_id, st)
	return true


func max_level() -> int:
	return int((_dm().call("get_skill_levels") as Dictionary).get("max", 1))


## 1 to max_level() for an unlocked skill, 0 for a locked one.
func get_level(hero_id: String, skill_id: String) -> int:
	if not is_skill_unlocked(hero_id, skill_id): return 0
	return clampi(int((_state(hero_id)["levels"] as Dictionary).get(skill_id, 1)), 1, max_level())


## The Gold the next level costs; 0 at the top level or while locked.
func level_cost(hero_id: String, skill_id: String) -> int:
	var lv: int = get_level(hero_id, skill_id)
	if lv < 1 or lv >= max_level(): return 0
	var steps: Array = (_dm().call("get_skill_levels") as Dictionary).get("goldPerAp", []) as Array
	return int(steps[lv - 1]) * maxi(1, int((_dm().call("get_skill", skill_id) as Dictionary).get("apCost", 1)))


func level_up(hero_id: String, skill_id: String) -> bool:
	var cost: int = level_cost(hero_id, skill_id)
	if cost <= 0 or int(_sm().call("get_currency", "gold")) < cost: return false
	_sm().call("spend_currency", "gold", cost, false)
	var st: Dictionary = _state(hero_id)
	(st["levels"] as Dictionary)[skill_id] = get_level(hero_id, skill_id) + 1
	_save_state(hero_id, st)
	return true


func _state(hero_id: String) -> Dictionary:
	var all: Dictionary = _sm().get("data").get("skillTree", {})
	var raw: Dictionary = all.get(hero_id, {})
	return {
		"unlocked": (raw.get("unlocked", []) as Array).duplicate(),
		"loadout": (raw.get("loadout", []) as Array).duplicate(),
		"loadoutSet": raw.has("loadout"),
		"levels": (raw.get("levels", {}) as Dictionary).duplicate(),
	}


func _save_state(hero_id: String, st: Dictionary) -> void:
	var sm: Node = _sm()
	var all: Dictionary = sm.get("data").get("skillTree", {})
	var entry: Dictionary = {"unlocked": st["unlocked"], "version": int(get_tree_def(hero_id).get("version", 1))}
	if not (st["levels"] as Dictionary).is_empty():
		entry["levels"] = st["levels"]
	if bool(st["loadoutSet"]):
		entry["loadout"] = st["loadout"]
	all[hero_id] = entry
	sm.get("data")["skillTree"] = all
	sm.call("save_game")
	(get_tree().root.get_node("EventBus") as Node).emit_signal("currencies_updated", sm.call("get_currencies"))


func _dm() -> Node:
	return get_tree().root.get_node("DataManager")


func _sm() -> Node:
	return get_tree().root.get_node("SaveManager")
