extends Node
## Equipment inventory, 4-slot hero gear, level upgrades, 3-to-1 merge, and lootbox pity.

const VALID_SLOTS: Array[String] = ["WEAPON", "ARMOR", "RING", "TALISMAN"]
const RARITY_ORDER: Dictionary = {"COMMON": 0, "RARE": 1, "EPIC": 2}
const RARITY_NEXT: Dictionary = {"COMMON": "RARE", "RARE": "EPIC"}
const RARITY_STAT_MULT: Dictionary = {"COMMON": 1.0, "RARE": 1.25, "EPIC": 1.60}
const MAX_ITEM_LEVEL: int = 30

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


func add_equipment_instance(template_id: String, rarity: String = "", level: int = 1, auto_save: bool = true) -> Dictionary:
	var tmpl: Dictionary = DataManager.get_equipment(template_id)
	if tmpl.is_empty():
		push_warning("InventoryManager: unknown equipment template '%s'" % template_id)
		return {}
	var resolved_rarity: String = str(tmpl.get("baseRarity", "COMMON")) if rarity.is_empty() else rarity
	var item: Dictionary = {
		"instanceId": _generate_instance_id(),
		"templateId": template_id,
		"rarity": resolved_rarity,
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


func get_upgrade_cost(instance_id: String) -> Dictionary:
	var item: Dictionary = get_item_instance(instance_id)
	var level: int = int(item.get("level", 1))
	if item.is_empty() or level >= MAX_ITEM_LEVEL:
		return {"gold": 0, "upgradeStones": 0, "maxed": true}
	return {"gold": 80 * level, "upgradeStones": 2 + level, "maxed": false}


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
	SaveManager.save_game()
	return {"upgraded": true, "item": item}


func compute_item_stats(item_instance: Dictionary) -> Dictionary:
	var tmpl: Dictionary = DataManager.get_equipment(str(item_instance.get("templateId", "")))
	if tmpl.is_empty():
		return {"stats": {}, "passives": {}}
	var rarity: String = str(item_instance.get("rarity", "COMMON"))
	var level: int = maxi(1, int(item_instance.get("level", 1)))
	var rarity_mult: float = float(RARITY_STAT_MULT.get(rarity, 1.0))
	var base_stats: Dictionary = tmpl.get("baseStats", {})
	var growth: Dictionary = tmpl.get("statGrowthPerLevel", {})
	var computed: Dictionary = {}
	for stat_key: Variant in base_stats.keys():
		computed[stat_key] = (float(base_stats[stat_key]) + float(growth.get(stat_key, 0.0)) * float(level - 1)) * rarity_mult
	return {"stats": computed, "passives": tmpl.get("passivesByRarity", {}).get(rarity, {})}


func can_merge_items(instance_ids: Array[String]) -> bool:
	if instance_ids.size() != 3:
		return false
	var seen: Dictionary = {}
	var ref_template: String = ""
	var ref_rarity: String = ""
	for iid: String in instance_ids:
		if seen.has(iid):
			return false
		seen[iid] = true
		var item: Dictionary = get_item_instance(iid)
		var tmpl_id: String = str(item.get("templateId", ""))
		var rarity: String = str(item.get("rarity", ""))
		if item.is_empty() or not RARITY_NEXT.has(rarity):
			return false
		if ref_template.is_empty():
			ref_template = tmpl_id
			ref_rarity = rarity
		elif tmpl_id != ref_template or rarity != ref_rarity:
			return false
	return true


func merge_items(instance_ids: Array[String]) -> Dictionary:
	if not can_merge_items(instance_ids):
		return {"merged": false}
	var first: Dictionary = get_item_instance(instance_ids[0])
	var tmpl_id: String = str(first["templateId"])
	var next_rarity: String = str(RARITY_NEXT[str(first["rarity"])])
	var highest_level: int = 1
	for iid: String in instance_ids:
		highest_level = maxi(highest_level, int(get_item_instance(iid).get("level", 1)))
		_unequip_instance_everywhere(iid)

	var filtered: Array = []
	for entry: Variant in SaveManager.data.get("inventory", []):
		if typeof(entry) == TYPE_DICTIONARY and not instance_ids.has(str(entry.get("instanceId", ""))):
			filtered.append(entry)
	SaveManager.data["inventory"] = filtered
	return {"merged": true, "item": add_equipment_instance(tmpl_id, next_rarity, highest_level, true)}


func get_pity_count(box_id: String) -> int:
	return int(SaveManager.data.get("pityCounters", {}).get(box_id, 0))


func open_lootbox(box_id: String, payment_mode: String = "PRIMARY", now_ts: int = -1) -> Dictionary:
	var box: Dictionary = DataManager.get_lootbox(box_id)
	if box.is_empty():
		return {"opened": false, "reason": "UNKNOWN_BOX"}
	if not _pay_lootbox_cost(box, payment_mode, now_ts):
		return {"opened": false, "reason": "PAYMENT_FAILED"}

	var pity_map: Dictionary = SaveManager.data.get("pityCounters", {})
	var pity: int = int(pity_map.get(box_id, 0)) + 1
	var pity_cfg: Dictionary = box.get("pityConfig", {})
	var guaranteed_rarity: String = str(pity_cfg.get("guaranteedRarity", "EPIC"))
	var max_pulls: int = int(pity_cfg.get("maxPulls", 0))
	var was_pity: bool = max_pulls > 0 and pity >= max_pulls
	var rolled_rarity: String = guaranteed_rarity if was_pity else _roll_weighted_rarity(box.get("dropWeights", {}))

	pity_map[box_id] = 0 if int(RARITY_ORDER.get(rolled_rarity, 0)) >= int(RARITY_ORDER.get(guaranteed_rarity, 2)) else pity
	SaveManager.data["pityCounters"] = pity_map

	var new_item: Dictionary = add_equipment_instance(_pick_template_for_rarity(rolled_rarity), rolled_rarity, 1, false)
	SaveManager.save_game(now_ts)
	return {"opened": true, "item": new_item, "rarity": rolled_rarity, "pityAfter": int(pity_map[box_id]), "wasPity": was_pity}


func _pay_lootbox_cost(box: Dictionary, payment_mode: String, now_ts: int) -> bool:
	if payment_mode == "AD":
		var box_id: String = str(box.get("id", ""))
		var limit: int = int(box.get("dailyAdFreeLimit", 0))
		if limit <= 0 or not SaveManager.evaluate_clock_integrity(now_ts):
			return false
		var now: int = SaveManager.get_now_unix(now_ts)
		var day_key: String = SaveManager.get_day_key(now)
		var milestones: Dictionary = SaveManager.data.get("adMilestones", {})
		var history: Dictionary = milestones.get("boxAdHistory", {})
		var rec: Dictionary = history.get(box_id, {})
		var used_today: int = int(rec.get("count", 0)) if str(rec.get("dayKey", "")) == day_key else 0
		var last_ts: int = int(rec.get("lastTs", 0))
		if used_today >= limit or (last_ts > 0 and (now - last_ts) < int(box.get("adCooldownSeconds", 0))):
			return false
		history[box_id] = {"dayKey": day_key, "count": used_today + 1, "lastTs": now}
		milestones["boxAdHistory"] = history
		SaveManager.data["adMilestones"] = milestones
		RetentionSystem.record_ad_watched(now_ts)
		return true

	var cost_obj: Dictionary = box.get("fallbackCost", {}) if payment_mode == "FALLBACK" else box.get("cost", {})
	var currency: String = str(cost_obj.get("currency", ""))
	var amount: int = int(cost_obj.get("amount", 0))
	return not currency.is_empty() and amount > 0 and SaveManager.spend_currency(currency, amount, false)


func _roll_weighted_rarity(weights: Dictionary) -> String:
	var total: float = 0.0
	for k: Variant in weights.keys():
		total += maxf(0.0, float(weights[k]))
	if total <= 0.0:
		return "COMMON"
	var roll: float = randf() * total
	var acc: float = 0.0
	for k: Variant in weights.keys():
		acc += maxf(0.0, float(weights[k]))
		if roll <= acc:
			return str(k)
	return "COMMON"


func _pick_template_for_rarity(rarity: String) -> String:
	var all_templates: Array[Dictionary] = DataManager.get_all_equipment()
	var matching: Array[String] = []
	for tmpl: Dictionary in all_templates:
		if tmpl.get("passivesByRarity", {}).has(rarity):
			matching.append(str(tmpl["id"]))
	if matching.is_empty():
		return "" if all_templates.is_empty() else str(all_templates[randi() % all_templates.size()]["id"])
	return matching[randi() % matching.size()]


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
