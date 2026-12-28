extends Node
## Roguelite 5-7 Node Mini-Expedition & Endless Abyss state coordinator. The Abyss's own rules (floors, ladder, Curses, banking,
## records) are AbyssRun's; this keeps what every run shares (HP / AP / state carried between nodes, Blessings, the bag).

var active_run: bool = false
var mode: String = "STAGE" # "STAGE" | "ABYSS" | "TRIAL" (a Trial Tower floor: `stage` is the floor) | "TREASURE" (a Treasure Hunt map) | "BOUNTY" (`stage`: the bounty) | "BOSSRUSH" | "SURVIVAL" | "PRACTICE" | "TUTORIAL"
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
var contract_prompted_for_node: int = -1

var active_blessings: Array[Dictionary] = []
var active_contract: Dictionary = {}
var bonus_loot: Dictionary = {"gold": 0, "upgradeStones": 0, "standardKeys": 0}

var abyss: AbyssRun = null
var treasure: TreasureRun = null   # Treasure Hunt: the map being walked (TreasureOverlay picks each node)
var rush: BossRushRun = null   # Boss Rush: the bosses in order, the hits, the pot
var survival: SurvivalRun = null   # Survival Arena: the waves, the rules joined, what the milestones paid
var last_faded: Array = []   # Blessings that faded at the last pick (the Abyss and the Arena hold only so many)
var curses: Array[Dictionary] = []   # Cursed Expedition: the Curses this stage run is played under (CursedRun.picks)
var last_clear: Dictionary = {}   # AbyssRun.on_clear of the floor just won (first-clear rewards, milestone)


## A campaign stage; `curse_ids` (a cleared stage, CURSED) plays it under those Curses for more loot (CursedRun).
func start_stage_expedition(ch: int, st: int, curse_ids: Array = []) -> void:
	var dm: Node = get_tree().root.get_node("DataManager")
	stage_data = dm.call("get_stage", ch, st)
	active_run = true
	mode = "STAGE"
	chapter = ch
	stage = st
	mutator = str(stage_data.get("mutator", "NONE"))
	nodes = (stage_data.get("nodes", []) as Array).duplicate(true)   # who stands where is fixed: tools/sim/stage_foes.py
	if nodes.is_empty():
		for w: Variant in stage_data.get("waves", ["enemy_gargoyle"]):
			nodes.append({"type": "BATTLE", "role": "NORMAL", "enemyId": str(w), "statScale": 1.0, "shieldLayers": 0})
	node_index = 0
	_reset_common_run_state(); bonus_loot["first"] = StagePay.is_first(stage_data)   # what this run pays (StagePay): decided as it begins
	if not curse_ids.is_empty() and CursedRun.available(ch, st):
		curses = CursedRun.picks(curse_ids)
		bonus_loot["cursePct"] = CursedRun.reward_pct(curses)   # CombatFormula.compute_victory_rewards multiplies gold, stones, Hell Ember
		bonus_loot["curseCount"] = curses.size()
		bonus_loot["markGems"] = CursedRun.mark_gems(stage_data, curses.size())
	_emit_node_changed()


## Endless Abyss from floor 1 (`seed_value` 0: a random descent). The stage data is a stand-in: an Abyss floor pays through AbyssRun.
func start_abyss(seed_value: int = 0) -> void:
	_begin_mode("ABYSS", "Endless Abyss")
	abyss = AbyssRun.new(); abyss.start(seed_value)
	nodes = [abyss.node()]; node_index = 0
	_emit_node_changed()


## Trial Tower floor `f` (TrialRun): one battle under that floor's rules, full HP, no Second Wind; the try is taken now.
func start_trial(f: int) -> void:
	_start_duel("TRIAL", f, "Trial Tower", TrialRun.node(f))
	TrialRun.begin(f)


## Bounty Hunt: bounty `i` of today (BountyRun), one duel.
func start_bounty(i: int) -> void: _start_duel("BOUNTY", i, "Bounty Hunt", BountyRun.begin(i))
func start_practice(node: Dictionary) -> void: _start_duel("PRACTICE", 0, "Practice", node)   # the ARCHIVE's practice: PracticeCoach
func start_tutorial(node: Dictionary) -> void: _start_duel("TUTORIAL", 0, "Ashbound Gate", node)   # a new player's teaching fight: TutorialCoach


## One fight at full HP, no Blessings, no Second Wind (a Trial floor, a bounty); `stage` holds `n`.
func _start_duel(m: String, n: int, title: String, node: Dictionary) -> void:
	_begin_mode(m, title); stage = n; stage_data["stage"] = n; nodes = [node]; node_index = 0; second_wind_used = true
	_emit_node_changed()


## Boss Rush, variant `variant` (BossRushRun): the bosses back to back, HP carried, one Second Wind.
func start_bossrush(variant: String, seed_value: int = 0) -> void:
	_begin_mode("BOSSRUSH", "Boss Rush")
	rush = BossRushRun.new(variant, seed_value)
	nodes = rush.bosses.duplicate(true); node_index = 0
	_emit_node_changed()


## Treasure Hunt: a new map at tier `tier` (TreasureRun.begin), or with 0 the map left in the save, where it was.
func start_treasure(tier: int = 0, seed_value: int = 0) -> void:
	_begin_mode("TREASURE", "Treasure Hunt")
	treasure = TreasureRun.begin(tier, seed_value) if tier > 0 else TreasureRun.resume()
	treasure.apply(self)
	nodes = [{"type": "MAP"}]; node_index = 0
	_emit_node_changed()


## Survival Arena (SurvivalRun): wave 1 walks in; HP carried from wave to wave, one Second Wind.
func start_survival(seed_value: int = 0) -> void:
	_begin_mode("SURVIVAL", "Survival Arena")
	survival = SurvivalRun.new(seed_value)
	nodes = [survival.node()]; node_index = 0
	_emit_node_changed()


func _begin_mode(m: String, title: String) -> void:
	active_run = true; mode = m; chapter = 0; stage = 0; mutator = "NONE"; last_clear = {}
	stage_data = {"chapter": 0, "stage": 0, "name": Loc.t(title), "mutator": "NONE", "rewards": {}}
	_reset_common_run_state()


func _reset_common_run_state() -> void:
	persistent_hp = -1; persistent_ap = -1; hero_carry = {}; battles_cleared = 0
	second_wind_used = false; contract_prompted_for_node = -1; SaveManager.expire_hero_trial()   # a hero trial that is over ends before the run
	active_blessings.clear(); active_contract.clear(); curses.clear()
	bonus_loot = {"gold": 0, "upgradeStones": 0, "standardKeys": 0}


func get_current_node() -> Dictionary: return (nodes[node_index] as Dictionary) if node_index >= 0 and node_index < nodes.size() else {"type": "COMPLETE"}


func is_final_node() -> bool:
	return mode == "STAGE" and node_index >= nodes.size() - 1


## A battle node is won. `carry` is RunCarry.capture of the fight; it goes into the next node. Elite loot (Hell Ember, +4 Upgrade Stones)
## goes into the bag (bonus_loot), paid with the stage at the end of the run and lost with it on a defeat.
func record_battle_clear(saved_hp: int, saved_ap: int, carry: Dictionary = {}, execution_kills: int = 0) -> Dictionary:
	persistent_hp = maxi(1, saved_hp)
	persistent_ap = maxi(0, saved_ap)
	hero_carry = carry.duplicate(true)
	hero_carry.erase("hp"); hero_carry.erase("ap")
	battles_cleared += 1; var first: bool = pays_first()
	if mode == "STAGE" and str(get_current_node().get("role", "")) == "ELITE":
		bonus_loot["hellEmber"] = int(bonus_loot.get("hellEmber", 0)) + roundi(float((DataManager.get_ember_drops() as Dictionary).get("eliteNode", 0)) * StagePay.mult("ember", first))
		bonus_loot["upgradeStones"] = int(bonus_loot["upgradeStones"]) + roundi(float(Economy.elite_stones()) * StagePay.mult("stones", first))
	var relic: String = StagePay.relic(str(get_current_node().get("role", "")), stage_data, first) if mode == "STAGE" else ""
	if not relic.is_empty(): bonus_loot["relics"] = (bonus_loot.get("relics", []) as Array) + [relic]   # into the bag, like the Elite's stones
	var hero: String = str(get_tree().root.get_node("SaveManager").get("data").get("roster", {}).get("selectedHeroId", ""))
	for foe: Variant in [get_current_node(), get_current_node().get("becomes")]: if foe != null: ArchiveBook.note_win(str((foe as Dictionary).get("enemyId", "")), hero if foe == get_current_node() else "")   # Syzareth and the king inside him: one fight, two fallen
	var exec_pct: float = (float(MechCfg.cfg().get("execution", {}).get("killBonusGoldPct", 0.0)) + RelicVault.bonus("executeGoldPct")) * float(execution_kills)   # kills by EXECUTE: extra gold (Headsman's Seal adds)
	var gold_pct: float = float(compute_blessing_modifiers().get("goldPct", 0.0)) if mode == "STAGE" else 0.0   # Gilded Hand: pays for the battles won after the pick
	if mode == "STAGE": bonus_loot["gold"] = int(bonus_loot["gold"]) + roundi(float(StagePay.base(stage_data, first)["gold"]) * (exec_pct + gold_pct) / float(maxi(1, battle_node_count())))
	elif mode == "ABYSS": last_clear = abyss.on_clear(str(get_current_node().get("role", "NORMAL")), execution_kills)
	elif mode == "TRIAL": last_clear = TrialRun.on_clear(stage)
	elif mode == "BOUNTY": last_clear = BountyRun.on_clear(stage)
	elif mode == "TREASURE": last_clear = treasure.on_clear(self)
	elif mode == "BOSSRUSH": last_clear = rush.on_clear(node_index)
	elif mode == "SURVIVAL": last_clear = survival.on_clear()
	var contract_epic: bool = false
	if not active_contract.is_empty():
		var base_r: Dictionary = StagePay.base(stage_data, first) if mode == "STAGE" and stage_data.has("rewards") else Economy.blood_pact_fallback()
		var g_add: int = roundi(float(base_r["gold"]) * maxf(0.0, float(active_contract.get("goldMult", 1.0)) - 1.0))
		var s_add: int = roundi(float(base_r["upgradeStones"]) * maxf(0.0, float(active_contract.get("stoneMult", 1.0)) - 1.0))
		bonus_loot["gold"] = int(bonus_loot["gold"]) + g_add
		bonus_loot["upgradeStones"] = int(bonus_loot["upgradeStones"]) + s_add
		bonus_loot["standardKeys"] = int(bonus_loot["standardKeys"]) + (int(active_contract.get("bonusKeys", 0)) if first else 0)
		contract_epic = bool(active_contract.get("guaranteedEpicBlessing", false))
		active_contract.clear()
	return {"guaranteedEpic": contract_epic}


func advance_to_next_node() -> Dictionary:
	if mode == "ABYSS": nodes.append(abyss.next_floor())
	elif mode == "SURVIVAL": nodes.append(survival.next_node())
	node_index += 1
	_emit_node_changed()
	return get_current_node()


## The Abyss run ends: what is banked is paid, plus the stretch on a retreat (or the insurance ad after a fall).
func end_abyss(keep_stretch: bool) -> Dictionary:
	var paid: Dictionary = abyss.pay(keep_stretch) if abyss != null else {}
	active_run = false
	mode = "STAGE"
	return paid


## A milestone rest (the Abyss's share, or `pct`: Boss Rush): heals a share of max HP and clears the hero's statuses.
func apply_abyss_rest(max_hp: int, pct: float = -1.0) -> int:
	var cur: int = max_hp if persistent_hp < 0 else persistent_hp
	persistent_hp = mini(max_hp, cur + maxi(1, roundi(float(max_hp) * (pct if pct >= 0.0 else abyss.heal_pct()))))
	hero_carry.erase("statuses")
	return persistent_hp


func roll_blessing_choices(count: int = 3, min_rarity: String = "COMMON") -> Array[Dictionary]:
	var dm: Node = get_tree().root.get_node("DataManager")
	var all_list: Array[Dictionary] = dm.call("get_all_blessings")
	var rank: Dictionary = {"COMMON": 0, "RARE": 1, "EPIC": 2}
	var min_r: int = int(rank.get(min_rarity, 0))
	var pool: Array[Dictionary] = []
	for bl: Dictionary in all_list:
		if int(rank.get(str(bl.get("rarity", "COMMON")), 0)) >= min_r and (not bl.has("modes") or mode in (bl["modes"] as Array)):   # `modes`: a Blessing only where its effect pays (Gilded Hand: stage runs)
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
	last_faded = AbyssRun.trim_blessings(active_blessings) if mode == "ABYSS" else (SurvivalRun.trim_blessings(active_blessings) if mode == "SURVIVAL" else [])   # the oldest fades past the cap
	return bl


func set_active_contract(contract_id: String) -> void:
	active_contract.clear()
	var dm: Node = get_tree().root.get_node("DataManager")
	for c: Variant in dm.call("get_expedition_contracts"):
		if typeof(c) == TYPE_DICTIONARY and str((c as Dictionary).get("id", "")) == contract_id:
			active_contract = (c as Dictionary).duplicate(true)
			return


## Blessings, the contract and the mutator of this run as one effect list (stat bonuses and battle triggers).
func run_effects() -> RefCounted:   # a RunEffects, by its path: naming it here would read the whole battle before the splash screen
	var extra: Array = TrialRun.effects(stage) if mode == "TRIAL" else (BountyRun.effects(stage) if mode == "BOUNTY" else (abyss.effects() if mode == "ABYSS" and abyss != null else (rush.effects() if mode == "BOSSRUSH" else (survival.effects() if mode == "SURVIVAL" else curses))))   # Treasure: its Curses
	return (load("res://scenes/battle/RunEffects.gd") as GDScript).call("build", active_blessings, active_contract, mutator, extra)


func compute_blessing_modifiers() -> Dictionary:
	return run_effects().call("mods") as Dictionary


## HP, AP and the rest of the hero's state for the next node ({} on the first).
func carry_for_next_node() -> Dictionary:
	var c: Dictionary = hero_carry.duplicate(true)
	if persistent_hp >= 0: c["hp"] = persistent_hp
	if persistent_ap >= 0: c["ap"] = persistent_ap
	return c


## What the bag shows: the stage reward shared over its battle nodes (the cleared share) plus the run's bonus loot (times the Curses' extra in a
## Cursed run); in the Abyss, its pot (banked + stretch).
func bag_totals() -> Dictionary:
	if mode == "ABYSS":
		return abyss.pot()
	if mode == "TRIAL": return TrialRun.earned()   # what the tower paid this week
	if mode == "BOUNTY": return BountyRun.earned()   # what the bounties paid today
	if mode == "TREASURE": return treasure.bag()
	if mode == "BOSSRUSH": return rush.bag()   # what a clear would pay so far
	if mode == "SURVIVAL": return survival.bag()   # what the milestones paid this run
	var r: Dictionary = StagePay.base(stage_data, pays_first())
	var n: int = maxi(1, battle_node_count())
	var share: float = float(mini(battles_cleared, n)) / float(n)
	var cp: float = 1.0 + float(bonus_loot.get("cursePct", 0.0))   # a Cursed run: its Curses' extra loot grows with the bag
	return {
		"gold": roundi((float(r.get("gold", 0)) * share + float(bonus_loot.get("gold", 0))) * cp),
		"upgradeStones": roundi((float(r.get("upgradeStones", 0)) * share + float(bonus_loot.get("upgradeStones", 0))) * cp),
		"gems": 0,
	}


func pays_first() -> bool: return bool(bonus_loot.get("first", StagePay.is_first(stage_data)))
func battle_node_count() -> int:
	var n: int = 0
	for nd: Variant in nodes:
		if str((nd as Dictionary).get("type", "BATTLE")) == "BATTLE": n += 1
	return n


## The Campfire and the Sacred Bonfire (`overcharge`, the ad): a small heal, the Bonfire's a little bigger plus AP. Numbers: expedition.json `crossroads`.
func apply_campfire(max_hp: int, max_ap: int, overcharge: bool) -> Dictionary:
	var cx: Dictionary = DataManager.get_expedition_crossroads(); var cur_ap: int = 3 if persistent_ap < 0 else persistent_ap
	var cur_hp: int = max_hp if persistent_hp < 0 else persistent_hp
	persistent_hp = mini(max_hp, cur_hp + maxi(1, roundi(float(max_hp) * float(cx["bonfireHealPct" if overcharge else "campfireHealPct"]))))
	persistent_ap = mini(max_ap, cur_ap + int(cx["bonfireAp"])) if overcharge else cur_ap
	return {"hp": persistent_hp, "ap": persistent_ap}


func apply_cursed_altar(max_hp: int) -> Dictionary:
	var cur_hp: int = max_hp if persistent_hp < 0 else persistent_hp
	persistent_hp = maxi(1, roundi(float(cur_hp) * (1.0 - float(DataManager.get_expedition_crossroads()["altarHpCostPct"]))))
	var picks: Array[Dictionary] = roll_blessing_choices(1, "EPIC")
	var chosen: Dictionary = add_blessing(str(picks[0]["id"])) if not picks.is_empty() else {}
	return {"hp": persistent_hp, "blessing": chosen}


func apply_merchant(max_ap: int) -> Dictionary:
	var sm: Node = get_tree().root.get_node("SaveManager"); var cx: Dictionary = DataManager.get_expedition_crossroads()
	if not bool(sm.call("spend_currency", "gold", int(cx["merchantGold"]))):
		return {"bought": false}
	persistent_ap = mini(max_ap, (3 if persistent_ap < 0 else persistent_ap) + int(cx["merchantAp"]))
	var picks: Array[Dictionary] = roll_blessing_choices(1, "RARE")
	var chosen: Dictionary = add_blessing(str(picks[0]["id"])) if not picks.is_empty() else {}
	return {"bought": true, "ap": persistent_ap, "blessing": chosen}


func _emit_node_changed() -> void:
	var cur: Dictionary = get_current_node()
	get_tree().root.get_node("EventBus").emit_signal("expedition_node_changed", node_index, nodes.size(), str(cur.get("type", "COMPLETE")))
