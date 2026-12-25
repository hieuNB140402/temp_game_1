class_name RelicVault
extends RefCounted
## The save side of the Relics (data/relics.json): owned Relics and their levels, the equipped ones (one set, whoever fights), the slots a player has opened,
## drops, upgrades and a duplicate turned into Hell Ember. Save: data["relics"] = {"owned": {id: level}, "worn": [id, id, id]}.
## The battle side is scenes/battle/RelicEffects.gd.

const RARITIES: Array[String] = ["COMMON", "RARE", "EPIC"]


static func _dm() -> Node: return (Engine.get_main_loop() as SceneTree).root.get_node("DataManager")
static func _sm() -> Node: return (Engine.get_main_loop() as SceneTree).root.get_node("SaveManager")
static func cfg() -> Dictionary: return _dm().call("get_relic_config") as Dictionary
static func def(id: String) -> Dictionary: return _dm().call("get_relic", id) as Dictionary
static func max_level() -> int: return int(cfg().get("maxLevel", 5))


static func _store() -> Dictionary:
	var data: Dictionary = _sm().get("data")
	if not data.has("relics"): data["relics"] = {"owned": {}, "worn": []}
	return data["relics"] as Dictionary


static func level(id: String) -> int: return int((_store().get("owned", {}) as Dictionary).get(id, 0))


static func owned_ids() -> Array[String]:
	var out: Array[String] = []
	for d: Variant in _dm().call("get_all_relics"):
		if level(str((d as Dictionary)["id"])) > 0: out.append(str((d as Dictionary)["id"]))
	return out


## How many slots the player has opened (0-3): the first with clearing 1-10, the next two at Abyss floors 10 and 25.
static func slots_open() -> int:
	var data: Dictionary = _sm().get("data")
	var cleared: Dictionary = (data.get("progression", {}) as Dictionary).get("clearedStages", {}) as Dictionary
	var best: int = int((data.get("abyss", {}) as Dictionary).get("bestFloor", 0))
	var n: int = 0
	for s: Variant in cfg().get("slots", []):
		var sd: Dictionary = s as Dictionary
		var ok: bool = cleared.has(str(sd.get("stageKey", ""))) if str(sd.get("unlock", "")) == "stage" else best >= int(sd.get("floor", 0))
		if not ok: break
		n += 1
	return n


static func slot_label(slot: int) -> String:
	var slots: Array = cfg().get("slots", [])
	return str((slots[slot] as Dictionary).get("label", "")) if slot < slots.size() else ""


## The equipped Relic per slot ("" for an empty or closed slot).
static func equipped() -> Array[String]:
	var raw: Array = _store().get("worn", []) as Array
	var open: int = slots_open()
	var out: Array[String] = []
	for i: int in range((cfg().get("slots", []) as Array).size()):
		var id: String = str(raw[i]) if i < raw.size() else ""
		out.append(id if i < open and level(id) > 0 else "")
	return out


static func equip(id: String, slot: int) -> bool:
	if slot < 0 or slot >= slots_open() or level(id) <= 0: return false
	var list: Array[String] = equipped()
	for i: int in range(list.size()):
		if list[i] == id: list[i] = ""   # one copy of a Relic: moving it empties its old slot
	list[slot] = id
	_set_equipped(list)
	return true


static func unequip(slot: int) -> void:
	var list: Array[String] = equipped()
	if slot >= 0 and slot < list.size(): list[slot] = ""; _set_equipped(list)


static func _set_equipped(list: Array[String]) -> void:
	_store()["worn"] = list
	_sm().call("save_game")
	(Engine.get_main_loop() as SceneTree).root.get_node("EventBus").emit_signal("relics_changed")


## The Hell Ember that one more of an owned Relic pays.
static func duplicate_ember(id: String) -> int: return int((cfg().get("duplicateEmber", {}) as Dictionary).get(str(def(id).get("rarity", "COMMON")), 1))


## Upgrade Stones and Gold for the next level, or maxed.
static func upgrade_cost(id: String) -> Dictionary:
	var lvl: int = level(id)
	var table: Array = (cfg().get("upgradeCost", {}) as Dictionary).get(str(def(id).get("rarity", "COMMON")), []) as Array
	if lvl <= 0 or lvl >= max_level() or lvl - 1 >= table.size(): return {"upgradeStones": 0, "gold": 0, "maxed": true}
	var c: Dictionary = table[lvl - 1] as Dictionary
	return {"upgradeStones": int(c.get("upgradeStones", 0)), "gold": int(c.get("gold", 0)), "maxed": false}


static func upgrade(id: String) -> Dictionary:
	var cost: Dictionary = upgrade_cost(id)
	if bool(cost["maxed"]): return {"upgraded": false, "reason": "MAX_LEVEL"}
	var sm: Node = _sm()
	if int(sm.call("get_currency", "upgradeStones")) < int(cost["upgradeStones"]) or int(sm.call("get_currency", "gold")) < int(cost["gold"]):
		return {"upgraded": false, "reason": "INSUFFICIENT_FUNDS"}
	sm.call("spend_currency", "upgradeStones", int(cost["upgradeStones"]), false)
	sm.call("spend_currency", "gold", int(cost["gold"]), false)
	(_store()["owned"] as Dictionary)[id] = level(id) + 1
	sm.call("save_game")
	(Engine.get_main_loop() as SceneTree).root.get_node("EventBus").emit_signal("relics_changed")
	return {"upgraded": true, "level": level(id)}


## A Relic won: a new one at level 1, or a duplicate turned into Hell Ember. Saves only when asked (a victory saves once at the end).
static func grant(id: String, auto_save: bool = true) -> Dictionary:
	if def(id).is_empty(): return {"new": false, "ember": 0}
	if level(id) > 0:
		var ember: int = duplicate_ember(id)
		_sm().call("add_currency", "hellEmber", ember, auto_save)
		return {"new": false, "ember": ember, "id": id}
	(_store()["owned"] as Dictionary)[id] = 1
	if auto_save: _sm().call("save_game")
	return {"new": true, "ember": 0, "id": id}


## A Relic dropped by a node of this role ("ELITE", "BOSS"), or "" (none, or Relics not open yet). A Relic not owned is preferred
## within the rolled rarity, so a collection fills before duplicates come. `force`: skip the drop chance (a reward that is a Relic).
static func roll_drop(role: String, rng: RandomNumberGenerator = null, force: bool = false) -> String:
	var d: Dictionary = (cfg().get("drops", {}) as Dictionary).get(role, {}) as Dictionary
	if d.is_empty() or slots_open() <= 0: return ""
	var r: RandomNumberGenerator = rng if rng != null else RandomNumberGenerator.new()
	if rng == null: r.randomize()
	if not force and r.randf() >= float(d.get("chance", 0.0)): return ""
	var weights: Dictionary = d.get("weights", {}) as Dictionary
	var total: float = 0.0
	for k: Variant in weights: total += float(weights[k])
	var pick: float = r.randf() * total
	var rarity: String = "COMMON"
	for k: Variant in weights:
		pick -= float(weights[k])
		if pick < 0.0: rarity = str(k); break
	var fresh: Array[String] = []
	var all_r: Array[String] = []
	for dv: Variant in _dm().call("get_all_relics"):
		var rd: Dictionary = dv as Dictionary
		if str(rd.get("rarity", "")) != rarity: continue
		all_r.append(str(rd["id"]))
		if level(str(rd["id"])) <= 0: fresh.append(str(rd["id"]))
	var pool: Array[String] = fresh if not fresh.is_empty() else all_r
	return pool[r.randi() % pool.size()] if not pool.is_empty() else ""


## The Relic a stage node gives when won: `firstRelic` from its stage's Boss for a player who owns none, else a roll by the node's role
## (a chapter's boss stage counts its Boss as CHAPTER_BOSS).
static func roll_for_node(role: String, stage: Dictionary, rng: RandomNumberGenerator = null) -> String:
	var first: Dictionary = cfg().get("firstRelic", {}) as Dictionary
	var key: String = "%d:%d" % [int(stage.get("chapter", 0)), int(stage.get("stage", 0))]
	if role == "BOSS" and key == str(first.get("stageKey", "")) and owned_ids().is_empty(): return str(first.get("id", ""))
	return roll_drop("CHAPTER_BOSS" if role == "BOSS" and bool(stage.get("isBoss", false)) else role, rng)


## The Relic's effect with every per-level list resolved to the value at `lvl`.
static func resolved_effect(id: String, lvl: int) -> Dictionary:
	return _resolve(def(id).get("effect", {}), clampi(lvl, 1, max_level())) as Dictionary


static func _resolve(v: Variant, lvl: int) -> Variant:
	if v is Dictionary:
		var out: Dictionary = {}
		for k: Variant in (v as Dictionary): out[k] = _resolve((v as Dictionary)[k], lvl)
		return out
	if v is Array and not (v as Array).is_empty() and typeof((v as Array)[0]) in [TYPE_INT, TYPE_FLOAT]:
		return (v as Array)[mini(lvl, (v as Array).size()) - 1]
	return v


## The description at a level, its {key} / {key%} filled from the resolved effect.
static func describe(id: String, lvl: int) -> String:
	var text: String = Loc.t(str(def(id).get("desc", "")))
	var flat: Dictionary = {}
	_flatten(resolved_effect(id, lvl), flat)
	for k: String in flat:
		text = text.replace("{%s%%}" % k, _number(k, float(flat[k]), true))
		text = text.replace("{%s}" % k, _number(k, float(flat[k]), false))
	return text


static func _number(k: String, val: float, pct: bool) -> String:
	if pct: return ("%+d%%" if k in ["atkPct", "maxHpPct"] else "%d%%") % roundi(val * 100.0)
	return str(roundi(val)) if is_equal_approx(val, roundf(val)) else str(snappedf(val, 0.01))


## What the next level changes, in the order the description names it: [[number now, number then], ...]; empty at the top level.
static func next_numbers(id: String, lvl: int) -> Array:
	var out: Array = []
	if lvl >= max_level(): return out
	var now: Dictionary = {}
	var then: Dictionary = {}
	_flatten(resolved_effect(id, lvl), now)
	_flatten(resolved_effect(id, lvl + 1), then)
	for m: RegExMatch in RegEx.create_from_string("\\{(\\w+)(%?)\\}").search_all(Loc.t(str(def(id).get("desc", "")))):
		var k: String = m.get_string(1)
		var pair: Array = [_number(k, float(now.get(k, 0.0)), m.get_string(2) == "%"), _number(k, float(then.get(k, 0.0)), m.get_string(2) == "%")]
		if pair[0] != pair[1]: out.append(pair)
	return out


static func _flatten(d: Dictionary, out: Dictionary) -> void:
	for k: Variant in d:
		if d[k] is Dictionary: _flatten(d[k] as Dictionary, out)
		elif typeof(d[k]) in [TYPE_INT, TYPE_FLOAT]: out[str(k)] = d[k]


## The equipped Relics for a fight: [{id, level, effect}].
static func loadout() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for id: String in equipped():
		if not id.is_empty(): out.append({"id": id, "level": level(id), "effect": resolved_effect(id, level(id))})
	return out


## The sum of one bonus over the equipped Relics (e.g. executeGoldPct for the expedition's gold).
static func bonus(key: String) -> float:
	var total: float = 0.0
	for e: Dictionary in loadout(): total += float(((e["effect"] as Dictionary).get("bonuses", {}) as Dictionary).get(key, 0.0))
	return total
