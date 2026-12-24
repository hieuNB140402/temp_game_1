extends Node
## Equipment inventory, 4-slot hero gear, level upgrades, the 3-to-1 merge chain and the chests' odds and pity.
## The rank (R, SR, S, SS, SSS) belongs to the item template (data/equipment.json), not to the drop: an instance is
## {instanceId, templateId, level}. Merge: any 3 items of one slot and rank become one a rank up at level 1; the kind of one of the three is kept.

const VALID_SLOTS: Array[String] = ["WEAPON", "ARMOR", "RING", "TALISMAN"]
const RANKS: Array[String] = ["R", "SR", "S", "SS", "SSS"]
var _id_counter: int = 0


func get_inventory() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for entry: Variant in SaveManager.data.get("inventory", []):
		if typeof(entry) == TYPE_DICTIONARY:
			result.append(entry)
	return result


func get_item_instance(instance_id: String) -> Dictionary:
	for item: Dictionary in get_inventory():
		if str(item.get("instanceId", "")) == instance_id:
			return item
	return {}


func add_equipment_instance(template_id: String, level: int = 1, auto_save: bool = true) -> Dictionary:
	var tmpl: Dictionary = DataManager.get_equipment(template_id)
	if tmpl.is_empty():
		push_warning("InventoryManager: unknown equipment template '%s'" % template_id)
		return {}
	var item: Dictionary = {
		"instanceId": _generate_instance_id(),
		"templateId": template_id,
		"level": maxi(1, level),
	}
	var inv: Array = SaveManager.data.get("inventory", [])
	inv.append(item)
	SaveManager.data["inventory"] = inv
	if auto_save:
		SaveManager.save_game()
	return item


func get_equipped_map(hero_id: String) -> Dictionary:
	var hero_map: Dictionary = SaveManager.data.get("roster", {}).get("equipped", {}).get(hero_id, {})
	var out: Dictionary = {}
	for slot: String in VALID_SLOTS:
		out[slot] = str(hero_map.get(slot, ""))
	return out


func get_equipped_items(hero_id: String) -> Array[Dictionary]:
	var map: Dictionary = get_equipped_map(hero_id)
	var items: Array[Dictionary] = []
	for slot: String in VALID_SLOTS:
		var iid: String = str(map.get(slot, ""))
		if not iid.is_empty():
			var item: Dictionary = get_item_instance(iid)
			if not item.is_empty():
				items.append(item)
	return items


func equip_item(hero_id: String, instance_id: String) -> bool:
	var item: Dictionary = get_item_instance(instance_id)
	if item.is_empty():
		return false
	var tmpl: Dictionary = DataManager.get_equipment(str(item.get("templateId", "")))
	var slot: String = str(tmpl.get("slot", ""))
	if not VALID_SLOTS.has(slot):
		return false

	_unequip_instance_everywhere(instance_id)
	var roster: Dictionary = SaveManager.data.get("roster", {})
	var equipped_all: Dictionary = roster.get("equipped", {})
	var hero_map: Dictionary = equipped_all.get(hero_id, {})
	hero_map[slot] = instance_id
	equipped_all[hero_id] = hero_map
	roster["equipped"] = equipped_all
	SaveManager.data["roster"] = roster
	SaveManager.save_game()
	return true


func unequip_slot(hero_id: String, slot: String) -> bool:
	if not VALID_SLOTS.has(slot):
		return false
	var roster: Dictionary = SaveManager.data.get("roster", {})
	var equipped_all: Dictionary = roster.get("equipped", {})
	var hero_map: Dictionary = equipped_all.get(hero_id, {})
	if str(hero_map.get(slot, "")).is_empty():
		return false
	hero_map[slot] = ""
	equipped_all[hero_id] = hero_map
	roster["equipped"] = equipped_all
	SaveManager.data["roster"] = roster
	SaveManager.save_game()
	return true


## The level cap of an item (data/economy.json upgrade.maxLevel, or maxLevelByRank for its rank); with no item, the general cap.
func max_item_level(item_or_template: Variant = null) -> int:
	return Economy.max_level("" if typeof(item_or_template) == TYPE_NIL else rank_of(item_or_template))


## What the next level costs: {gold, upgradeStones, maxed}; the numbers are data/economy.json `upgrade`.
func get_upgrade_cost(instance_id: String) -> Dictionary:
	var item: Dictionary = get_item_instance(instance_id)
	var level: int = int(item.get("level", 1))
	if item.is_empty() or level >= max_item_level(item):
		return {"gold": 0, "upgradeStones": 0, "maxed": true}
	var cost: Dictionary = Economy.upgrade_cost(level)
	cost["maxed"] = false
	return cost


func upgrade_item(instance_id: String) -> Dictionary:
	var inv: Array = SaveManager.data.get("inventory", [])
	var target_idx: int = _find_item_index(inv, instance_id)
	if target_idx < 0:
		return {"upgraded": false, "reason": "NOT_FOUND"}
	var cost: Dictionary = get_upgrade_cost(instance_id)
	if bool(cost.get("maxed", false)):
		return {"upgraded": false, "reason": "MAX_LEVEL"}

	var gold_cost: int = int(cost["gold"])
	var stone_cost: int = int(cost["upgradeStones"])
	if SaveManager.get_currency("gold") < gold_cost or SaveManager.get_currency("upgradeStones") < stone_cost:
		return {"upgraded": false, "reason": "INSUFFICIENT_FUNDS"}

	SaveManager.spend_currency("gold", gold_cost, false)
	SaveManager.spend_currency("upgradeStones", stone_cost, false)
	var item: Dictionary = inv[target_idx]
	item["level"] = int(item.get("level", 1)) + 1
	inv[target_idx] = item
	SaveManager.data["inventory"] = inv
	DailyTasks.note("upgrade")
	SaveManager.save_game()
	return {"upgraded": true, "item": item}


## The rank of an item instance (or of a template id): "R" to "SSS".
func rank_of(item_or_template: Variant) -> String:
	var tid: String = str(item_or_template) if typeof(item_or_template) == TYPE_STRING else str((item_or_template as Dictionary).get("templateId", ""))
	return str(DataManager.get_equipment(tid).get("rank", "R"))


func compute_item_stats(item_instance: Dictionary) -> Dictionary:
	return CombatFormula.compute_equipment_bonus(item_instance, DataManager.get_equipment(str(item_instance.get("templateId", ""))))


## `template_id` one rank up, the same kind of item ("" for the top rank or an unknown item).
func merge_target(template_id: String) -> String:
	var nxt: String = str(DataManager.get_equipment(template_id).get("mergesInto", ""))
	return nxt if not DataManager.get_equipment(nxt).is_empty() else ""


## Three different pieces of one slot and one rank below SSS.
func can_merge_items(instance_ids: Array[String]) -> bool:
	if instance_ids.size() != 3:
		return false
	var seen: Dictionary = {}
	var group: String = ""
	for iid: String in instance_ids:
		var item: Dictionary = get_item_instance(iid)
		if seen.has(iid) or item.is_empty():
			return false
		seen[iid] = true
		var tmpl: Dictionary = DataManager.get_equipment(str(item.get("templateId", "")))
		var key: String = "%s|%s" % [tmpl.get("slot", ""), tmpl.get("rank", "")]
		if merge_target(str(tmpl.get("id", ""))).is_empty() or (not group.is_empty() and key != group):
			return false
		group = key
	return true


## `keep_id` is the one of the three whose kind the new item takes (the first when it is not given).
func merge_items(instance_ids: Array[String], keep_id: String = "") -> Dictionary:
	if not can_merge_items(instance_ids):
		return {"merged": false}
	var kept: String = keep_id if instance_ids.has(keep_id) else instance_ids[0]
	var target: String = merge_target(str(get_item_instance(kept)["templateId"]))
	for iid: String in instance_ids:
		_unequip_instance_everywhere(iid)
	var filtered: Array = []
	for entry: Variant in SaveManager.data.get("inventory", []):
		if typeof(entry) == TYPE_DICTIONARY and not instance_ids.has(str((entry as Dictionary).get("instanceId", ""))):
			filtered.append(entry)
	SaveManager.data["inventory"] = filtered
	return {"merged": true, "item": add_equipment_instance(target, 1, true)}


func get_pity_count(box_id: String) -> int:
	return int(SaveManager.data.get("pityCounters", {}).get(box_id, 0))


## Opens a chest. The rank is rolled from the chest's dropWeights (percent per rank); a chest with a pityConfig guarantees `guaranteedRank`
## on its `maxPulls`-th pull, and a luckier draw of that rank (or better) resets the count. Returns {opened, item, rank, pityAfter, wasPity}.
## `roll_unit` in [0, 1) fixes the roll (tests); -1 rolls at random.
func open_lootbox(box_id: String, payment_mode: String = "PRIMARY", now_ts: int = -1, roll_unit: float = -1.0) -> Dictionary:
	var box: Dictionary = DataManager.get_lootbox(box_id)
	if box.is_empty():
		return {"opened": false, "reason": "UNKNOWN_BOX"}
	if not _pay_lootbox_cost(box, payment_mode, now_ts):
		return {"opened": false, "reason": "PAYMENT_FAILED"}
	var res: Dictionary = pull_chest(box, roll_unit)
	SaveManager.save_game(now_ts)
	return res


## One pull of a chest that is already paid for: the pity count, the rank and the new item. The caller saves (ChestTen pulls ten).
func pull_chest(box: Dictionary, roll_unit: float = -1.0) -> Dictionary:
	var box_id: String = str(box["id"])
	var pity_map: Dictionary = SaveManager.data.get("pityCounters", {})
	var pity_cfg: Dictionary = box.get("pityConfig", {})
	var guaranteed: String = str(pity_cfg.get("guaranteedRank", ""))
	var max_pulls: int = int(pity_cfg.get("maxPulls", 0))
	var pity: int = int(pity_map.get(box_id, 0)) + 1
	var was_pity: bool = max_pulls > 0 and not guaranteed.is_empty() and pity >= max_pulls
	var rolled: String = guaranteed if was_pity else roll_rank(box.get("dropWeights", {}), roll_unit)
	if max_pulls > 0 and not guaranteed.is_empty():
		pity_map[box_id] = 0 if RANKS.find(rolled) >= RANKS.find(guaranteed) else pity
		SaveManager.data["pityCounters"] = pity_map

	DailyTasks.note("chest")
	var new_item: Dictionary = add_equipment_instance(_pick_template_for_rank(rolled), 1, false)
	return {"opened": true, "item": new_item, "rank": rolled, "pityAfter": int(pity_map.get(box_id, 0)), "wasPity": was_pity}


## The free-ad opening of a chest (ChestAds): can it be taken right now, and in how many seconds (0 = now, -1 = not at all: the chest has no
## ad opening or the clock was turned back; with the day's limit used up, the time to the next day). The Shop greys its FREE button on this
## before it plays the ad: `open_lootbox(box_id, "AD")` fails with PAYMENT_FAILED when the limit or the cooldown is used up.
func can_open_free_ad(box_id: String, now_ts: int = -1) -> bool:
	return bool(ChestAds.status(DataManager.get_lootbox(box_id), now_ts)["available"])


func free_ad_ready_in(box_id: String, now_ts: int = -1) -> int:
	return int(ChestAds.status(DataManager.get_lootbox(box_id), now_ts)["readyIn"])


func _pay_lootbox_cost(box: Dictionary, payment_mode: String, now_ts: int) -> bool:
	if payment_mode == "AD":
		return ChestAds.take(box, now_ts)

	var cost_obj: Dictionary = box.get("fallbackCost", {}) if payment_mode == "FALLBACK" else box.get("cost", {})
	var currency: String = str(cost_obj.get("currency", ""))
	var amount: int = int(cost_obj.get("amount", 0))
	return not currency.is_empty() and amount > 0 and SaveManager.spend_currency(currency, amount, false)


## A rank drawn from `weights` ({rank: percent}), the ranks taken from R up so the table order never matters.
func roll_rank(weights: Dictionary, roll_unit: float = -1.0) -> String:
	var total: float = 0.0
	for r: String in RANKS:
		total += maxf(0.0, float(weights.get(r, 0.0)))
	if total <= 0.0:
		return RANKS[0]
	var roll: float = (randf() if roll_unit < 0.0 else clampf(roll_unit, 0.0, 0.999999)) * total
	var acc: float = 0.0
	for r: String in RANKS:
		var w: float = maxf(0.0, float(weights.get(r, 0.0)))
		acc += w
		if w > 0.0 and roll < acc:
			return r
	return RANKS[0]


## A random item of `rank` (all 16 kinds are equally likely, so the four slots are too).
func _pick_template_for_rank(rank: String) -> String:
	var matching: Array[String] = []
	for tmpl: Dictionary in DataManager.get_all_equipment():
		if str(tmpl.get("rank", "")) == rank:
			matching.append(str(tmpl["id"]))
	return "" if matching.is_empty() else matching[randi() % matching.size()]


func _unequip_instance_everywhere(instance_id: String) -> void:
	var roster: Dictionary = SaveManager.data.get("roster", {})
	var equipped_all: Dictionary = roster.get("equipped", {})
	for hero_key: Variant in equipped_all.keys():
		var hero_map: Dictionary = equipped_all[hero_key]
		for slot: String in VALID_SLOTS:
			if str(hero_map.get(slot, "")) == instance_id:
				hero_map[slot] = ""
		equipped_all[hero_key] = hero_map
	roster["equipped"] = equipped_all
	SaveManager.data["roster"] = roster


func _find_item_index(inv: Array, instance_id: String) -> int:
	for i: int in range(inv.size()):
		if typeof(inv[i]) == TYPE_DICTIONARY and str(inv[i].get("instanceId", "")) == instance_id:
			return i
	return -1


func _generate_instance_id() -> String:
	_id_counter += 1
	return "eq_%d_%d_%04x" % [int(Time.get_unix_time_from_system()), _id_counter, randi() & 0xFFFF]
