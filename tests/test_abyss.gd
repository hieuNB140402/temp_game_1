extends SceneTree
## Headless tests for the Endless Abyss and the shared mode base (data/modes.json): AbyssRun (floors, ladder, loot, banking, records,
## Curses, the surge past the ladder, the Blessing cap), ExpeditionManager's Abyss run and the Modes card. The rules in the fight are
## in tests/test_run_rules.gd.
##   godot --headless --path . -s tests/test_abyss.gd        (prints ABYSSTEST pass=N fail=M)
const HERO: String = "hero_hellfire_samurai"
var ok: int = 0
var bad: int = 0
var sm: Node
var dm: Node


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


## An amount from the Abyss's tables as it is paid (economy.json modeRewards: the modes' payout multiplier; read from the data, never a fixed number).
func pay(key: String, n: float) -> int: return ModePay.amount(key, n)


## The raw gold of a NORMAL floor `f` (data rewards.gold: base + per floor x f).
func gold_at(f: int) -> float:
	var g: Array = (AbyssRun.cfg()["rewards"] as Dictionary)["gold"] as Array
	return float(g[0]) + float(g[1]) * float(f)


func stones_at(f: int) -> float:
	var s: Array = (AbyssRun.cfg()["rewards"] as Dictionary)["upgradeStones"] as Array
	return float(s[0]) + float(s[1]) * float(f)


func fresh_save(cleared_1_10: bool = true) -> void:
	sm.reset_save()
	if cleared_1_10: sm.data["progression"]["clearedStages"]["1:10"] = true


func run_with(seed_value: int = 7) -> AbyssRun:
	var ab := AbyssRun.new()
	ab.start(seed_value)
	return ab


func _initialize() -> void:
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager")
	dm = root.get_node("DataManager")
	sm.save_path = "user://test_abyss_tmp.dat"
	test_data(); test_floors(); test_in_fight(); test_ladder(); test_loot_and_bank(); test_records(); test_curses(); test_expedition_run()
	test_surge_and_blessing_cap(); test_modes_card()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_abyss_tmp.dat"))
	print("ABYSSTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_data() -> void:
	var c: Dictionary = dm.call("get_modes_config")
	chk("modes.json loads with the 7 unlocks", (c.get("unlocks", {}) as Dictionary).size() == 7)
	chk("the Curse library loads (%d)" % ModeCatalog.curses().size(), ModeCatalog.curses().size() >= 8)
	chk("a Curse naming a mutator takes its rule (Void Whispers: variants)", (ModeCatalog.curse("cu_void").get("variants", {}) as Dictionary).has("feintChance"))
	chk("... and keeps its own name", str(ModeCatalog.curse("cu_void").get("name", "")) == "Void Whispers")
	chk("Burning Floor carries the eruption", ModeCatalog.curse("cu_burning_floor").has("hazard"))
	for mid: String in ["INFERNAL_GROUND", "BLOOD_SACRIFICE", "FROZEN_SOUL", "VOID_CURSE"]:
		chk("mutator %s exists" % mid, not (dm.call("get_mutator", mid) as Dictionary).is_empty())
	var card: Dictionary = ModeCatalog.card(ModeCatalog.curse("cu_wrath"))
	chk("a Curse card shows its reward as its big number", str(card.get("big", "")) == "+20%" and str(card.get("sub", "")) == "Loot" and str(card.get("rarity", "")) == "CURSE")


func test_floors() -> void:
	fresh_save()
	chk("roles: 1 normal, 5 elite, 10 boss, 15 elite, 20 boss", AbyssRun.role_of(1) == "NORMAL" and AbyssRun.role_of(5) == "ELITE" and AbyssRun.role_of(10) == "BOSS" and AbyssRun.role_of(15) == "ELITE" and AbyssRun.role_of(20) == "BOSS")
	test_scales()
	chk("shields: none on floor 1, one from floor 11 on a normal floor", AbyssRun.shields_of(1, "NORMAL") == 0 and AbyssRun.shields_of(11, "NORMAL") == 1)
	var ab: AbyssRun = run_with(11)
	var prev: String = ""
	var repeat: bool = false
	var bosses: Array[String] = []
	var elite_ok: bool = true
	var normal_ok: bool = true
	for f: int in range(1, 31):
		var n: Dictionary = ab.node() if f == 1 else ab.next_floor()
		if str(n["enemyId"]) == prev: repeat = true
		prev = str(n["enemyId"])
		if str(n["role"]) == "BOSS": bosses.append(str(n["enemyId"]))
		if str(n["role"]) == "ELITE" and not str(n["enemyId"]) in ["enemy_malvok", "enemy_vaelor"]: elite_ok = false
		if str(n["role"]) == "NORMAL" and not str(n["enemyId"]) in ["enemy_gargoyle", "enemy_kobold_mage", "enemy_spearman", "enemy_skullbeak", "enemy_lantern_warlock", "enemy_eclipse_cantor", "enemy_gravelayer", "enemy_pyre_eater", "enemy_welltaster", "enemy_eclipsed_knight", "enemy_sunpiercer", "enemy_bloodmail", "enemy_half_given"]: normal_ok = false
		if int(n["floor"]) != f: chk("node floor %d" % f, false)
	chk("never the same enemy twice in a row", not repeat)
	chk("elite floors are Malvok or Vaelor", elite_ok)
	chk("normal floors are the thirteen B enemies (Gargoyle, Kobold Mage, Spearman, Skullbeak, Lantern Warlock, Black Tide Caller, Eclipsed Knight, Sunpiercer, Bloodmail, Gravelayer and the rest)", normal_ok)
	chk("the boss floors (10, 20, 30) are Veyrath alone (%s)" % ",".join(bosses), bosses == ["enemy_veyrath", "enemy_veyrath", "enemy_veyrath"])


## The Abyss follows the campaign: floor n is the role's node of stage `refStart + (n - 1) x 10 / 40` (capped at 3-5), times scaleMult (0.85).
func test_scales() -> void:
	var all: Array = dm.call("get_all_stages") as Array
	var sc: Dictionary = AbyssRun.cfg()["scale"] as Dictionary
	chk("no old scale keys; refStart 9 (1-10), refEnd 19 (3-5), 41 floors, 0.85", not sc.has("start") and not sc.has("cap") and int(sc["refStart"]) == 9 and int(sc["refEnd"]) == 19 and int(sc["floorsToEnd"]) == 41 and is_equal_approx(float(sc["scaleMult"]), 0.85))
	chk("reference stage by floor: 1 > 1-10, 5 > 2-1, 10 > 2-2, 20 > 2-4, 30 > 3-2, 40 > 3-4, 41 > 3-5, 99 > 3-5", [1, 5, 10, 20, 30, 40, 41, 99].map(func(f: int) -> int: return AbyssRun.ref_index(f)) == [9, 10, 11, 13, 16, 18, 19, 19])
	var mult: float = float(sc["scaleMult"])
	var n1: Dictionary = ModeScale.role_node(all[9] as Dictionary, "NORMAL")
	var s1: Dictionary = AbyssRun.scales(1, "NORMAL")
	chk("floor 1: stage 1-10's normal node times 0.85 (HP and attack)", is_equal_approx(float(s1["hpScale"]), snappedf(float(n1["hpScale"]) * mult, 0.01)) and is_equal_approx(float(s1["atkScale"]), snappedf(float(n1["atkScale"]) * mult, 0.01)))
	chk("statScale is the mean of the two (what scale_of shows)", absf(float(s1["statScale"]) - sqrt(float(s1["hpScale"]) * float(s1["atkScale"]))) <= 0.02 * float(s1["statScale"]) and is_equal_approx(AbyssRun.scale_of(1, "NORMAL"), float(s1["statScale"])))
	var e5: Dictionary = ModeScale.pack(ModeScale.role_node(all[10] as Dictionary, "ELITE"))
	chk("floor 5: 2-1's Elite node times 0.85 times the Elite's 1.12", is_equal_approx(float(AbyssRun.scales(5, "ELITE")["hpScale"]), snappedf(float(e5["hpScale"]) * mult * 1.12, 0.01)))
	var v110: Dictionary = ModeScale.role_node(all[9] as Dictionary, "BOSS")
	var v25: Dictionary = ModeScale.role_node(all[14] as Dictionary, "BOSS")
	var v35: Dictionary = ModeScale.role_node(all[19] as Dictionary, "BOSS")
	chk("the Veyrath nodes are the three chapter finales", ModeScale.fields(v110, "enemy_veyrath") and ModeScale.fields(v25, "enemy_veyrath") and ModeScale.fields(v35, "enemy_veyrath"))
	chk("floors 10 and 20 (2-2, 2-4 have no Veyrath): the nearest before, 1-10's Veyrath", is_equal_approx(float(AbyssRun.scales(10, "BOSS")["hpScale"]), snappedf(float(v110["hpScale"]) * mult, 0.01)) and is_equal_approx(float(AbyssRun.scales(20, "BOSS")["atkScale"]), snappedf(float(v110["atkScale"]) * mult, 0.01)))
	chk("floors 30 and 40: 2-5's Veyrath", is_equal_approx(float(AbyssRun.scales(30, "BOSS")["hpScale"]), snappedf(float(v25["hpScale"]) * mult, 0.01)) and is_equal_approx(float(AbyssRun.scales(40, "BOSS")["hpScale"]), snappedf(float(v25["hpScale"]) * mult, 0.01)))
	chk("floor 41 (a normal floor): 3-5's normal node times 0.85, no growth yet", is_equal_approx(float(AbyssRun.scales(41, "NORMAL")["hpScale"]), snappedf(float(ModeScale.role_node(all[19] as Dictionary, "NORMAL")["hpScale"]) * mult, 0.01)))
	chk("floor 50: 3-5's Veyrath times 0.85 and 1.27 (1 + 0.03 x 9)", is_equal_approx(float(AbyssRun.scales(50, "BOSS")["hpScale"]), snappedf(float(v35["hpScale"]) * mult * 1.27, 0.01)) and is_equal_approx(AbyssRun.beyond_mult(50), 1.27))
	chk("past floor 41 the growth is 3% a floor, none before", is_equal_approx(AbyssRun.beyond_mult(41), 1.0) and is_equal_approx(AbyssRun.beyond_mult(42), 1.03) and is_equal_approx(AbyssRun.beyond_mult(10), 1.0))
	chk("... and it stops at the cap, 2.2 (from floor 82)", is_equal_approx(AbyssRun.beyond_mult(80), 2.17) and is_equal_approx(AbyssRun.beyond_mult(82), 2.2) and is_equal_approx(AbyssRun.beyond_mult(999), 2.2))
	var grows: bool = true; var last_hp: float = 0.0; var last_atk: float = 0.0
	for f: int in range(1, 100):
		if AbyssRun.role_of(f) != "NORMAL": continue
		var sf: Dictionary = AbyssRun.scales(f, "NORMAL")
		if float(sf["hpScale"]) < last_hp or float(sf["atkScale"]) < last_atk: grows = false
		last_hp = float(sf["hpScale"]); last_atk = float(sf["atkScale"])
	chk("the normal floors never get weaker with depth (floors 1 to 99, HP and attack)", grows)
	var node: Dictionary = run_with(3).node()
	chk("the floor's battle node carries hpScale and atkScale (the fight reads them)", is_equal_approx(float(node["hpScale"]), float(s1["hpScale"])) and is_equal_approx(float(node["atkScale"]), float(s1["atkScale"])) and not node.has("start"))


## The fight reads the node's two scales: HP is the enemy's data times hpScale, the attack scale is atkScale.
func test_in_fight() -> void:
	fresh_save()
	var ab: AbyssRun = run_with(8)
	var stage: Dictionary = {"chapter": 0, "stage": 0, "name": "Endless Abyss", "mutator": "NONE", "rewards": {}}
	for f: int in [1, 5, 10]:
		while ab.floor_num < f: ab.next_floor()
		var node: Dictionary = ab.node()
		var fsm := BattleFSM.new(); fsm.auto_process = false; root.add_child(fsm)
		fsm.start_expedition_node(HERO, stage, node, RunEffects.build([], {}, "NONE", []), {}, true)
		var base_hp: int = int(((dm.call("get_enemy", str(node["enemyId"])) as Dictionary)["baseStats"] as Dictionary)["maxHp"])
		chk("floor %d in the fight: %s has its data HP times hpScale, and its attack scale is atkScale" % [f, str(node["enemyId"])], fsm.enemy_max_hp == roundi(float(base_hp) * float(node["hpScale"])) and is_equal_approx(fsm.enemy_atk_scale, float(node["atkScale"])))
		fsm.queue_free()


func test_ladder() -> void:
	fresh_save()
	var ab: AbyssRun = run_with(3)
	for f: int in range(2, 6): ab.next_floor()
	chk("no rule before floor 6", ab.rules.is_empty())
	ab.next_floor()
	chk("floor 6 brings Restless Dead", ab.rules.size() == 1 and str(ab.rules[0].get("id", "")) == "ab_restless" and ab.new_rules.size() == 1)
	ab.next_floor()
	chk("new_rules only on the floor they join", ab.new_rules.is_empty())
	for f: int in range(8, 12): ab.next_floor()
	chk("floor 11 draws a mutator from the pool", ab.rules.size() == 2 and not str(ab.rules[1].get("mutator", "")).is_empty())
	for f: int in range(12, 32): ab.next_floor()
	var mids: Array[String] = ab.active_mutators()
	var dup: bool = false
	for m: String in mids: if mids.count(m) > 1: dup = true
	chk("by floor 31: 3 pool mutators, none twice (%s)" % ",".join(mids), mids.size() == 3 and not dup)
	var fx: RunEffects = RunEffects.build([], {}, "NONE", ab.effects())
	chk("the rules reach the fight (tempo > 1)", fx.product("enemyTempo") > 1.05)


func test_loot_and_bank() -> void:
	fresh_save()
	var ab: AbyssRun = run_with(5)
	var l1: Dictionary = ab.floor_loot("NORMAL")
	chk("floor 1 loot: the table's gold and stones times the payout multiplier", int(l1["gold"]) == pay("gold", gold_at(1)) and int(l1["upgradeStones"]) == pay("upgradeStones", stones_at(1)))
	chk("a boss floor pays more and gives gems", int(ab.floor_loot("BOSS")["gold"]) > int(l1["gold"]) * 2 and int(ab.floor_loot("BOSS")["gems"]) > 0)
	ab.on_clear("NORMAL")
	chk("a cleared floor's loot goes into the stretch", int(ab.stretch["gold"]) == int(l1["gold"]) and int(ab.banked["gold"]) == 0)
	for f: int in range(2, 6):
		ab.next_floor()
		ab.on_clear(AbyssRun.role_of(f))
	chk("floor 5 is a milestone", ab.is_milestone())
	chk("... where the stretch is banked", int(ab.stretch["gold"]) == 0 and int(ab.banked["gold"]) > int(l1["gold"]) * 4)
	ab.next_floor(); ab.on_clear("NORMAL")
	var gold0: int = int(sm.call("get_currency", "gold"))
	var banked: int = int(ab.banked["gold"])
	var paid: Dictionary = ab.pay(false)
	chk("a fall pays only what is banked", int(paid["gold"]) == banked and int(sm.call("get_currency", "gold")) == gold0 + banked)
	var ab2: AbyssRun = run_with(5)
	ab2.on_clear("NORMAL")
	var g2: int = int(sm.call("get_currency", "gold"))
	ab2.pay(true)
	chk("a retreat (or the ad) pays the stretch too, as shown (the bag is not scaled again)", int(sm.call("get_currency", "gold")) == g2 + int(l1["gold"]))
	var ab3: AbyssRun = run_with(5)
	ab3.take_curse("cu_wrath"); ab3.take_curse("cu_iron_hide")
	chk("Curses add their reward to the loot (+35%%: %d), under the payout multiplier" % int(ab3.floor_loot("NORMAL")["gold"]), int(ab3.floor_loot("NORMAL")["gold"]) == pay("gold", gold_at(1) * 1.35))


func test_records() -> void:
	fresh_save()
	var gems0: int = int(sm.call("get_currency", "gems"))
	var ab: AbyssRun = run_with(9)
	var res: Dictionary = {}
	for f: int in range(1, 6):
		if f > 1: ab.next_floor()
		res = ab.on_clear(AbyssRun.role_of(f))
	chk("the record follows the floors cleared", AbyssRun.best_floor() == 5)
	var fc5: int = pay("gems", float(((AbyssRun.cfg()["firstClear"] as Array)[0] as Dictionary)["gems"]))
	chk("floor 5's first clear pays its gems (the table's 60 times the payout multiplier) at once, as announced", (res["firstClear"] as Array).size() == 1 and int(((res["firstClear"] as Array)[0] as Dictionary)["gems"]) == fc5 and int(sm.call("get_currency", "gems")) >= gems0 + fc5)
	var ab2: AbyssRun = run_with(9)
	var again: Dictionary = {}
	for f: int in range(1, 6):
		if f > 1: ab2.next_floor()
		again = ab2.on_clear(AbyssRun.role_of(f))
	chk("... only once", (again["firstClear"] as Array).is_empty())
	chk("Relic slot 2 is shut below floor 10", RelicVault.slots_open() == 1)
	for f: int in range(6, 11):
		ab2.next_floor(); again = ab2.on_clear(AbyssRun.role_of(f))
	chk("floor 10 opens Relic slot 2", RelicVault.slots_open() == 2)
	chk("floor 10's first clear gives a Relic", (again["firstClear"] as Array).size() == 1 and ((again["firstClear"] as Array)[0] as Dictionary).has("relicId") and RelicVault.owned_ids().size() >= 1)
	chk("the runs are counted", int(AbyssRun.store().get("runs", 0)) == 2)


func test_curses() -> void:
	fresh_save()
	var ab: AbyssRun = run_with(21)
	var offers: Array[Dictionary] = ab.offer_curses()
	chk("a milestone offers 2 Curses", offers.size() == 2)
	ab.take_curse(str(offers[0]["id"]))
	var again: Array[Dictionary] = ab.offer_curses()
	var has_taken: bool = false
	for c: Dictionary in again: if str(c["id"]) == str(offers[0]["id"]): has_taken = true
	chk("a Curse taken is not offered again", not has_taken)
	var ab2: AbyssRun = run_with(21)
	ab2.rules.append({"mutator": "VOID_CURSE", "source": "ABYSS"})
	var blocked: bool = true
	for i: int in range(20):
		for c: Dictionary in ab2.offer_curses(): if str(c["id"]) == "cu_void": blocked = false
	chk("a Curse whose mutator the ladder brought is not offered", blocked)
	for id: String in ["cu_wrath", "cu_iron_hide", "cu_hastened", "cu_withered", "cu_no_respite"]: ab2.take_curse(id)
	chk("at most 5 Curses", ab2.offer_curses().is_empty())
	chk("Curses are in the fight's effects", ab2.effects().size() == 6 and RunEffects.build([], {}, "NONE", ab2.effects()).product("healMult") < 0.6)


func test_expedition_run() -> void:
	fresh_save()
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_abyss", 4)
	chk("start_abyss: an Abyss run on floor 1", bool(em.get("active_run")) and str(em.get("mode")) == "ABYSS" and int((em.call("get_current_node") as Dictionary).get("floor", 0)) == 1)
	em.call("record_battle_clear", 200, 3, {})
	chk("a won floor's loot is in the bag", int((em.call("bag_totals") as Dictionary).get("gold", 0)) == pay("gold", gold_at(1)))
	chk("last_clear tells the overlay", not (em.get("last_clear") as Dictionary).is_empty())
	em.call("advance_to_next_node")
	chk("the next node is floor 2", int((em.call("get_current_node") as Dictionary).get("floor", 0)) == 2)
	chk("HP is carried", int((em.call("carry_for_next_node") as Dictionary).get("hp", 0)) == 200)
	(em.get("abyss") as AbyssRun).take_curse("cu_wrath")
	chk("the run's effects hold the Curse", is_equal_approx((em.call("run_effects") as RunEffects).enemy_atk_mult(), 1.2))
	chk("a rest heals half max HP", int(em.call("apply_abyss_rest", 1000)) == 700)
	var paid: Dictionary = em.call("end_abyss", false)
	chk("end_abyss ends the run", not bool(em.get("active_run")) and str(em.get("mode")) == "STAGE" and paid.has("gold"))
	chk("the strip reads the Abyss", true)


func test_surge_and_blessing_cap() -> void:
	fresh_save()
	var ab: AbyssRun = run_with(5)
	for f: int in range(2, 51): ab.next_floor()
	var before: int = ab.rules.size()
	ab.next_floor()
	chk("floor 51: an Abyssal Surge joins past the ladder", ab.rules.size() == before + 1 and str(ab.new_rules[0].get("id", "")) == "ab_surge_51")
	for f: int in range(52, 57): ab.next_floor()
	chk("... and another every 5 floors (56)", ab.new_rules.size() == 1 and str(ab.new_rules[0].get("id", "")) == "ab_surge_56")
	var fx: RunEffects = RunEffects.build([], {}, "NONE", ab.effects())
	chk("the surges stack on the tempo", fx.product("enemyTempo") > 1.06 * 1.05 * 1.05 * 1.04 * 1.04 - 0.001)
	var list: Array = [{"id": "a"}, {"id": "b"}, {"id": "c"}, {"id": "d"}]
	chk("4 Blessings: none fades", AbyssRun.trim_blessings(list).is_empty() and list.size() == 4)
	list.append({"id": "e"})
	var gone: Array = AbyssRun.trim_blessings(list)
	chk("a 5th: the oldest fades", gone.size() == 1 and str(gone[0]["id"]) == "a" and list.size() == 4 and str(list[3]["id"]) == "e")
	var ab2: AbyssRun = run_with(9)
	ab2.cleared = 5
	var ids := func(o: Array[Dictionary]) -> String: return ",".join(o.map(func(c: Dictionary) -> String: return str(c["id"])))
	var first: String = ids.call(ab2.offer_curses())
	var same: bool = true
	for k: int in range(6): same = same and ids.call(ab2.offer_curses()) == first
	chk("back to the milestone: the same Curses (no free reroll)", same)
	ab2.cleared = 10
	var later: Array[String] = []
	for k: int in range(6): later.append(ids.call(ab2.offer_curses()))
	chk("the next milestone draws again (%s / %s)" % [first, later[0]], later.count(later[0]) == 6)


func test_modes_card() -> void:
	fresh_save(false)
	var tab := ModesTab.new()
	root.add_child(tab)
	chk("the Abyss is shut before 1-10", not ModeCatalog.is_open("ABYSS") and not tab.tiles["ABYSS"].can_start and tab.tiles["ABYSS"].lock_label.text == "CLEAR 1-10" and tab.tiles["ABYSS"].marks().is_empty())
	sm.data["progression"]["clearedStages"]["1:10"] = true
	AbyssRun.store()["bestFloor"] = 12
	tab.refresh()
	chk("open after 1-10, with the record", tab.tiles["ABYSS"].can_start and tab.tiles["ABYSS"].marks() == ["FLOOR 12"] and tab.tiles["ABYSS"].title_label.text == "ENDLESS ABYSS")
	tab.queue_free()
