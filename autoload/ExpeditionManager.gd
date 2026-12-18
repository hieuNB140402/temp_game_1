extends Node
## Roguelite 5-7 Node Mini-Expedition & Greed Dungeon state coordinator.

const GREED_ENEMIES: Array[String] = [
	"enemy_hollow_footman", "enemy_crypt_hound", "enemy_plague_acolyte",
	"enemy_iron_flagellant", "enemy_obsidian_arbalest", "enemy_choir_inquisitor", "enemy_cathedral_warden",
]

const ELITE_STONES: int = 4

var active_run: bool = false
var mode: String = "STAGE" # "STAGE" | "GREED"
var chapter: int = 1
var stage: int = 1
var mutator: String = "NONE"
var stage_data: Dictionary = {}
var nodes: Array = []
var node_index: int = 0
var persistent_hp: int = -1
var persistent_ap: int = -1
var hero_carry: Dictionary = {}   # RunCarry.capture of the last cleared node (statuses, buffs, stance...); HP and AP live in persistent_hp / persistent_ap
var battles_cleared: int = 0
var second_wind_used: bool = false
var elite_take_two_used: bool = false
var contract_prompted_for_node: int = -1

var active_blessings: Array[Dictionary] = []
var active_contract: Dictionary = {}
var bonus_loot: Dictionary = {"gold": 0, "upgradeStones": 0, "standardKeys": 0}

var greed_floor: int = 1
var greed_mult: float = 1.0
var greed_pot: Dictionary = {"gold": 0, "upgradeStones": 0, "gems": 0}


func start_stage_expedition(ch: int, st: int) -> void:
	var dm: Node = get_tree().root.get_node("DataManager")
	stage_data = dm.call("get_stage", ch, st)
	active_run = true
	mode = "STAGE"
	chapter = ch
	stage = st
	mutator = str(stage_data.get("mutator", "NONE"))
	nodes = stage_data.get("nodes", []).duplicate(true)
	if nodes.is_empty():
		for w: Variant in stage_data.get("waves", ["enemy_hollow_footman"]):
			nodes.append({"type": "BATTLE", "role": "NORMAL", "enemyId": str(w), "statScale": 1.0, "shieldLayers": 0})
	node_index = 0
	_reset_common_run_state()
	_emit_node_changed()


func start_greed_dungeon() -> void:
	active_run = true
	mode = "GREED"
	chapter = 1
	stage = 1
	mutator = "NONE"
	greed_floor = 1
	greed_mult = 1.0
	greed_pot = {"gold": 0, "upgradeStones": 0, "gems": 0}
	nodes = [_build_greed_node(1)]
	node_index = 0
	_reset_common_run_state()
	_emit_node_changed()


func _reset_common_run_state() -> void:
	persistent_hp = -1
	persistent_ap = -1
	hero_carry = {}
	battles_cleared = 0
	second_wind_used = false
	elite_take_two_used = false
	contract_prompted_for_node = -1
	active_blessings.clear()
	active_contract.clear()
	bonus_loot = {"gold": 0, "upgradeStones": 0, "standardKeys": 0}


func _build_greed_node(floor_num: int) -> Dictionary:
	var is_boss: bool = (floor_num % 3 == 0)
	var eid: String = GREED_ENEMIES[mini(GREED_ENEMIES.size() - 1, (floor_num - 1) % GREED_ENEMIES.size())]
	if is_boss:
		eid = "enemy_cathedral_warden" if floor_num >= 6 else "enemy_choir_inquisitor"
	return {
		"type": "BATTLE",
		"role": "BOSS" if is_boss else ("ELITE" if floor_num % 2 == 0 else "NORMAL"),
		"enemyId": eid,
		"statScale": 0.90 + float(floor_num - 1) * 0.22,
		"shieldLayers": 3 if is_boss else (2 if floor_num % 2 == 0 else 0),
	}


func get_current_node() -> Dictionary:
	if node_index >= 0 and node_index < nodes.size():
		return nodes[node_index]
	return {"type": "COMPLETE"}


func is_final_node() -> bool:
	return mode == "STAGE" and node_index >= nodes.size() - 1


## A battle node is won. `carry` is RunCarry.capture of the fight; it goes into the next node. Elite loot (Hell Ember, +4 Upgrade Stones)
## goes into the bag (bonus_loot), paid with the stage at the end of the run and lost with it on a defeat.
func record_battle_clear(saved_hp: int, saved_ap: int, carry: Dictionary = {}, execution_kills: int = 0) -> Dictionary:
	persistent_hp = maxi(1, saved_hp)
	persistent_ap = maxi(0, saved_ap)
	hero_carry = carry.duplicate(true)
	hero_carry.erase("hp"); hero_carry.erase("ap")
	battles_cleared += 1
	if mode == "STAGE" and str(get_current_node().get("role", "")) == "ELITE":
		bonus_loot["hellEmber"] = int(bonus_loot.get("hellEmber", 0)) + int((DataManager.get_ember_drops() as Dictionary).get("eliteNode", 0))
		bonus_loot["upgradeStones"] = int(bonus_loot["upgradeStones"]) + ELITE_STONES
	var exec_pct: float = float(CombatMech.cfg().get("execution", {}).get("killBonusGoldPct", 0.0)) * float(execution_kills)   # kills by EXECUTE: extra gold
	if mode == "STAGE": bonus_loot["gold"] = int(bonus_loot["gold"]) + roundi(float((stage_data.get("rewards", {}) as Dictionary).get("gold", 0)) * exec_pct / float(maxi(1, battle_node_count())))
	elif mode == "GREED": greed_pot["gold"] = int(greed_pot["gold"]) + roundi(140.0 * greed_mult * exec_pct)
	var contract_epic: bool = false
	if not active_contract.is_empty():
		var base_r: Dictionary = stage_data.get("rewards", {})
		var g_add: int = roundi(float(base_r.get("gold", 150)) * maxf(0.0, float(active_contract.get("goldMult", 1.0)) - 1.0))
		var s_add: int = roundi(float(base_r.get("upgradeStones", 8)) * maxf(0.0, float(active_contract.get("stoneMult", 1.0)) - 1.0))
		bonus_loot["gold"] = int(bonus_loot["gold"]) + g_add
		bonus_loot["upgradeStones"] = int(bonus_loot["upgradeStones"]) + s_add
		bonus_loot["standardKeys"] = int(bonus_loot["standardKeys"]) + int(active_contract.get("bonusKeys", 0))
		contract_epic = bool(active_contract.get("guaranteedEpicBlessing", false))
		active_contract.clear()
	if mode == "GREED":
		greed_pot["gold"] = int(greed_pot["gold"]) + roundi(140.0 * greed_mult)
		greed_pot["upgradeStones"] = int(greed_pot["upgradeStones"]) + roundi(6.0 * greed_mult)
		if greed_floor % 2 == 0:
			greed_pot["gems"] = int(greed_pot["gems"]) + 10
	return {"guaranteedEpic": contract_epic}


func advance_to_next_node() -> Dictionary:
	if mode == "GREED":
		greed_floor += 1
		greed_mult = 1.0 + float(greed_floor - 1) * 0.5
		nodes.append(_build_greed_node(greed_floor))
	node_index += 1
	_emit_node_changed()
	return get_current_node()


func claim_greed_pot(keep_all: bool) -> Dictionary:
	var factor: float = 1.0 if keep_all else 0.5
	var claimed: Dictionary = {
		"gold": roundi(float(greed_pot["gold"]) * factor),
		"upgradeStones": roundi(float(greed_pot["upgradeStones"]) * factor),
		"gems": roundi(float(greed_pot["gems"]) * factor),
	}
	var sm: Node = get_tree().root.get_node("SaveManager")
	for k: String in ["gold", "upgradeStones", "gems"]:
		if int(claimed[k]) > 0:
			sm.call("add_currency", k, int(claimed[k]), false)
	sm.call("save_game")
	active_run = false
	mode = "STAGE"
	return claimed


func roll_blessing_choices(count: int = 3, min_rarity: String = "COMMON") -> Array[Dictionary]:
	var dm: Node = get_tree().root.get_node("DataManager")
	var all_list: Array[Dictionary] = dm.call("get_all_blessings")
	var rank: Dictionary = {"COMMON": 0, "RARE": 1, "EPIC": 2}
	var min_r: int = int(rank.get(min_rarity, 0))
	var pool: Array[Dictionary] = []
	for bl: Dictionary in all_list:
		if int(rank.get(str(bl.get("rarity", "COMMON")), 0)) >= min_r:
			pool.append(bl)
	if pool.is_empty():
		pool = all_list.duplicate()
	pool.shuffle()
	var out: Array[Dictionary] = []
	for i: int in range(mini(count, pool.size())):
		out.append(pool[i])
	return out


func add_blessing(blessing_id: String) -> Dictionary:
	var dm: Node = get_tree().root.get_node("DataManager")
	var bl: Dictionary = dm.call("get_blessing", blessing_id)
	if not bl.is_empty():
		active_blessings.append(bl)
	return bl


func set_active_contract(contract_id: String) -> void:
	active_contract.clear()
	var dm: Node = get_tree().root.get_node("DataManager")
	for c: Variant in dm.call("get_expedition_contracts"):
		if typeof(c) == TYPE_DICTIONARY and str((c as Dictionary).get("id", "")) == contract_id:
			active_contract = (c as Dictionary).duplicate(true)
			return


## Blessings, the contract and the mutator of this run as one effect list (stat bonuses and battle triggers).
func run_effects() -> RunEffects:
	return RunEffects.build(active_blessings, active_contract, mutator)


func compute_blessing_modifiers() -> Dictionary:
	return run_effects().mods()


## HP, AP and the rest of the hero's state for the next node ({} on the first).
func carry_for_next_node() -> Dictionary:
	var c: Dictionary = hero_carry.duplicate(true)
	if persistent_hp >= 0: c["hp"] = persistent_hp
	if persistent_ap >= 0: c["ap"] = persistent_ap
	return c


## What the bag shows: the stage reward shared over its battle nodes (the cleared share) plus the run's bonus loot; in Greed, the pot.
func bag_totals() -> Dictionary:
	if mode == "GREED":
		return {"gold": int(greed_pot["gold"]), "upgradeStones": int(greed_pot["upgradeStones"]), "gems": int(greed_pot["gems"])}
	var r: Dictionary = stage_data.get("rewards", {}) as Dictionary
	var n: int = maxi(1, battle_node_count())
	var share: float = float(mini(battles_cleared, n)) / float(n)
	return {
		"gold": roundi(float(r.get("gold", 0)) * share) + int(bonus_loot.get("gold", 0)),
		"upgradeStones": roundi(float(r.get("upgradeStones", 0)) * share) + int(bonus_loot.get("upgradeStones", 0)),
		"gems": 0,
	}


func battle_node_count() -> int:
	var n: int = 0
	for nd: Variant in nodes:
		if str((nd as Dictionary).get("type", "BATTLE")) == "BATTLE": n += 1
	return n


func apply_campfire(max_hp: int, max_ap: int, overcharge: bool) -> Dictionary:
	var cur_hp: int = max_hp if persistent_hp < 0 else persistent_hp
	var cur_ap: int = 3 if persistent_ap < 0 else persistent_ap
	if overcharge:
		persistent_hp = max_hp
		persistent_ap = mini(max_ap, cur_ap + 5)
	else:
		persistent_hp = mini(max_hp, cur_hp + maxi(1, roundi(float(max_hp) * 0.40)))
		persistent_ap = cur_ap
	return {"hp": persistent_hp, "ap": persistent_ap}


func apply_cursed_altar(max_hp: int) -> Dictionary:
	var cur_hp: int = max_hp if persistent_hp < 0 else persistent_hp
	persistent_hp = maxi(1, roundi(float(cur_hp) * 0.70))
	var picks: Array[Dictionary] = roll_blessing_choices(1, "EPIC")
	var chosen: Dictionary = add_blessing(str(picks[0]["id"])) if not picks.is_empty() else {}
	return {"hp": persistent_hp, "blessing": chosen}


func apply_merchant(max_ap: int) -> Dictionary:
	var sm: Node = get_tree().root.get_node("SaveManager")
	if not bool(sm.call("spend_currency", "gold", 80)):
		return {"bought": false}
	var cur_ap: int = 3 if persistent_ap < 0 else persistent_ap
	persistent_ap = mini(max_ap, cur_ap + 2)
	var picks: Array[Dictionary] = roll_blessing_choices(1, "RARE")
	var chosen: Dictionary = add_blessing(str(picks[0]["id"])) if not picks.is_empty() else {}
	return {"bought": true, "ap": persistent_ap, "blessing": chosen}


func _emit_node_changed() -> void:
	var cur: Dictionary = get_current_node()
	get_tree().root.get_node("EventBus").emit_signal("expedition_node_changed", node_index, nodes.size(), str(cur.get("type", "COMPLETE")))
