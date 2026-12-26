extends SceneTree
## Headless tests for Treasure Hunt (17.5) and the shared calendar: GameClock's local day (never going back), the map generator
## (rows, links, no crossing trails, everything reachable), today's maps and the ad map, tiers, battle and trap nodes, loot and the
## bag, the payout (all after the boss, half after a fall), the trap gauntlet in the FSM, ExpeditionManager's Treasure run, the
## chest / merchant / altar, the map screen, the Modes card and the tier sheet.
##   godot --headless --path . -s tests/test_treasure.gd        (prints TREASURETEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var sm: Node
var dm: Node
var em: Node


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


## A merchant's price at the tier's loot: the table's price times it times the modes' gold multiplier, in fives, never below 1.
func shop_price(base: float, loot: float) -> int: return maxi(1, roundi(base * loot * ModePay.mult("gold") / 5.0) * 5)


func fresh_save(cleared_to: int = 10) -> void:
	sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	for i: int in range(1, cleared_to + 1): sm.data["progression"]["clearedStages"]["1:%d" % i] = true


func _initialize() -> void:
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager"); dm = root.get_node("DataManager"); em = root.get_node("ExpeditionManager")
	sm.save_path = "user://test_treasure_tmp.dat"
	GameClock.tz_override = 420
	test_clock(); test_map(); test_today(); test_nodes(); test_scales(); test_loot(); await test_trap_fsm(); test_run(); await test_events(); await test_screens()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_treasure_tmp.dat"))
	print("TREASURETEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_clock() -> void:
	fresh_save()
	var t: int = Time.get_unix_time_from_datetime_string("2026-12-18T17:30:00")   # 00:30 on the 19th at UTC+7
	chk("the day is the device's: 00:30 local is the new day", sm.call("get_day_key", t) == "2026-12-19")
	chk("... 23:59 local the day before", sm.call("get_day_key", t - 1860) == "2026-12-19" and GameClock.day_key(t - 1860) == "2026-12-18")
	chk("the day key never goes back (the time zone moved west)", sm.call("get_day_key", t - 86400) == "2026-12-19")
	chk("the next day is 23H 30M away", GameClock.next_day_in(t) == 84600 and GameClock.span_text(GameClock.next_day_in(t)) == "23H 30M")
	chk("the week turns on Monday 00:00 local", GameClock.week_index(Time.get_unix_time_from_datetime_string("2026-12-20T17:00:00")) == GameClock.week_index(t) + 1)


func test_map() -> void:
	var c: Dictionary = TreasureRun.cfg()
	var rows_cfg: Array = c["rows"] as Array
	var good: int = 0
	var types_seen: Dictionary = {}
	for sd: int in range(1, 301):
		var rng := RandomNumberGenerator.new(); rng.seed = sd
		var rows: Array = TreasureMapGen.build(rows_cfg, rng, float(c["linkReach"]), float(c["extraLinkChance"]), int(c["maxSameInRow"]))
		var fine: bool = rows.size() == rows_cfg.size() and (rows[0] as Array).size() == 1 and str((rows[0] as Array)[0]["type"]) == "START" and (rows[-1] as Array).size() == 1 and str((rows[-1] as Array)[0]["type"]) == "BOSS"
		var incoming: Dictionary = {}
		for r: int in range(rows.size()):
			var row: Array = rows[r] as Array
			if r > 0 and r < rows.size() - 1: fine = fine and row.size() >= 2 and row.size() <= 3
			var count: Dictionary = {}
			for nd: Variant in row:
				var d: Dictionary = nd as Dictionary
				count[d["type"]] = int(count.get(d["type"], 0)) + 1; types_seen[d["type"]] = true
				if r < rows.size() - 1: fine = fine and not (d["links"] as Array).is_empty()
				for l: Variant in d["links"] as Array: incoming[str(l)] = true; fine = fine and int(str(l).get_slice(":", 0)) == r + 1
			if count.size() > 1: for k: Variant in count: fine = fine and int(count[k]) <= (1 if str(k) == "MERCHANT" else 2)
			if r < rows.size() - 1:   # no two trails between these rows cross
				for a: Variant in row:
					for l1: Variant in (a as Dictionary)["links"] as Array:
						for b: Variant in row:
							for l2: Variant in (b as Dictionary)["links"] as Array:
								var x1: float = float((rows[r + 1] as Array)[int(str(l1).get_slice(":", 1))]["x"]); var x2: float = float((rows[r + 1] as Array)[int(str(l2).get_slice(":", 1))]["x"])
								if (float((a as Dictionary)["x"]) - float((b as Dictionary)["x"])) * (x1 - x2) < 0.0: fine = false
			for nd: Variant in row: if r > 0: fine = fine and incoming.has(str((nd as Dictionary)["id"]))
		var from_start: Array[String] = TreasureMapGen.reachable_from(rows, "0:0")
		var total: int = 0
		for row: Variant in rows: total += (row as Array).size()
		fine = fine and from_start.size() == total
		for row: Variant in rows:
			for nd: Variant in row as Array: fine = fine and TreasureMapGen.reachable_from(rows, str((nd as Dictionary)["id"])).has("%d:0" % (rows.size() - 1))
		if fine: good += 1
	chk("300 maps: entrance to boss, 2-3 nodes a row, caps kept, trails never cross, every node reachable and leading to the boss", good == 300)
	chk("every node type shows up", types_seen.has_all(["BATTLE", "ELITE", "TRAP", "CHEST", "MERCHANT", "ALTAR"]))
	var r1 := RandomNumberGenerator.new(); r1.seed = 42; var r2 := RandomNumberGenerator.new(); r2.seed = 42
	chk("the same seed draws the same map", str(TreasureMapGen.build(rows_cfg, r1)) == str(TreasureMapGen.build(rows_cfg, r2)))


func test_today() -> void:
	fresh_save(4)
	chk("shut before 1-5", not ModeCatalog.is_open("TREASURE") and not TreasureRun.can_start(1))
	fresh_save(5)
	chk("1-5 opens tier 1 only", TreasureRun.tier_open(1) and not TreasureRun.tier_open(2) and TreasureRun.top_tier() == 1)
	fresh_save(10)
	chk("1-10 opens tier 2", TreasureRun.tier_open(2) and not TreasureRun.tier_open(3) and TreasureRun.top_tier() == 2)
	chk("one map a day, no ad yet", TreasureRun.maps_left() == 1 and not TreasureRun.ad_available() and TreasureRun.can_start(2))
	var tr: TreasureRun = TreasureRun.begin(2, 11)
	chk("a map started: none left, in progress", TreasureRun.maps_left() == 0 and TreasureRun.in_progress() and not TreasureRun.can_start(2))
	chk("no ad map while one is in progress", not TreasureRun.ad_available())
	chk("the map in the save goes on where it was", TreasureRun.resume().pos() == "0:0" and str(TreasureRun.resume().rows()) == str(tr.rows()))
	tr.finish(true)
	chk("after it, one more map for an ad", TreasureRun.ad_available())
	TreasureRun.add_ad_map(); TreasureRun.add_ad_map()
	chk("the ad gives one map, at most one a day", TreasureRun.maps_left() == 1 and int(TreasureRun.store()["ads"]) == 1)
	TreasureRun.begin(2, 12)
	var st: Dictionary = TreasureRun.store()
	st["day"] = "2000-01-01"
	chk("a new day: today's count starts over, the map in progress stays", TreasureRun.maps_left() == 1 and TreasureRun.in_progress())
	TreasureRun.store()["run"] = {}


func test_nodes() -> void:
	fresh_save(10)
	var tr: TreasureRun = TreasureRun.begin(2, 21)
	chk("the hero starts at the entrance with 2-3 ways on", tr.pos() == "0:0" and tr.choices().size() >= 2 and tr.choices().size() <= 3)
	var first: String = tr.choices()[0]
	tr.goto(first)
	chk("stepping on a node: it is pending, no way on until it is done", tr.pending() == first and tr.choices().is_empty() and tr.visited(first))
	var b: Dictionary = tr.battle_cfg(tr.node(first))
	var n110: Dictionary = ModeScale.role_node((dm.call("get_all_stages") as Array)[9] as Dictionary, "NORMAL")   # tier 2's reference stage is 1-10
	chk("row 1 is a battle from tier 2's pool at its scale (1-10's normal node times 0.85, HP and attack)", str(b["role"]) == "NORMAL" and (tr.tdef()["pools"]["NORMAL"] as Array).has(b["enemyId"]) and is_equal_approx(float(b["hpScale"]), snappedf(float(n110["hpScale"]) * 0.85, 0.01)) and is_equal_approx(float(b["atkScale"]), snappedf(float(n110["atkScale"]) * 0.85, 0.01)))
	chk("the same node always holds the same foe", str(tr.battle_cfg(tr.node(first))) == str(b))
	var boss: Dictionary = tr.battle_cfg({"id": "8:0", "type": "BOSS"})
	chk("the boss: BOSS role, tier 2's keeper (Veyrath), shields", str(boss["role"]) == "BOSS" and str(boss["enemyId"]) == "enemy_veyrath" and int(boss["shieldLayers"]) == 2)
	var tiers: Array = (TreasureRun.cfg()["tiers"] as Array)
	var kept: PackedStringArray = ["enemy_gargoyle", "enemy_kobold_mage", "enemy_spearman", "enemy_skullbeak", "enemy_lantern_warlock", "enemy_eclipse_cantor", "enemy_gravelayer", "enemy_pyre_eater", "enemy_welltaster", "enemy_eclipsed_knight", "enemy_sunpiercer", "enemy_bloodmail", "enemy_half_given", "enemy_malvok", "enemy_vaelor", "enemy_veyrath"]
	var b_only: bool = true; var a_only: bool = true; var no_gone: bool = true; var gear_ok: bool = true
	for t: Variant in tiers:
		var pl: Dictionary = (t as Dictionary)["pools"] as Dictionary
		b_only = b_only and (pl["NORMAL"] as Array) == ["enemy_gargoyle", "enemy_kobold_mage", "enemy_spearman", "enemy_skullbeak", "enemy_lantern_warlock", "enemy_eclipse_cantor", "enemy_gravelayer", "enemy_pyre_eater", "enemy_welltaster", "enemy_eclipsed_knight", "enemy_sunpiercer", "enemy_bloodmail", "enemy_half_given"]
		a_only = a_only and (pl["ELITE"] as Array) == ["enemy_malvok", "enemy_vaelor"]
		for role: String in pl: for eid: Variant in pl[role] as Array: no_gone = no_gone and kept.has(str(eid))
		for g: Variant in (t as Dictionary)["gear"] as Array: gear_ok = gear_ok and str((dm.call("get_equipment", str(g)) as Dictionary).get("rank", "")) == "S"
	chk("every tier's pools: the thirteen B enemies, Malvok or Vaelor as Elite, no removed enemy", tiers.size() == 3 and b_only and a_only and no_gone)
	chk("the tier bosses: Malvok or Vaelor at tier 1, Veyrath alone at tiers 2 and 3", ((tiers[0] as Dictionary)["pools"]["BOSS"] as Array) == ["enemy_malvok", "enemy_vaelor"] and ((tiers[1] as Dictionary)["pools"]["BOSS"] as Array) == ["enemy_veyrath"] and ((tiers[2] as Dictionary)["pools"]["BOSS"] as Array) == ["enemy_veyrath"])
	chk("the tiers' gear is rank S at most (the S items, no repeat)", gear_ok)
	var trap: Dictionary = tr.trap_cfg({"id": "3:1", "type": "TRAP"})
	var e: Dictionary = dm.call("get_enemy", "trap_gauntlet")
	var hits: Array = ((e["attacks"] as Array)[0] as Dictionary)["hits"] as Array
	chk("a trap node: a 3-5 trap gauntlet put in DataManager", bool(e.get("trap", false)) and hits.size() >= 3 and hits.size() <= 5 and int(trap["traps"]) == hits.size())
	chk("... every trap dodge only, a share of Max HP, fire or blade", hits.all(func(h: Dictionary) -> bool: return not bool(h["canParry"]) and bool(h["canDodge"]) and bool(h["hazard"]) and float(h["maxHpPct"]) > 0.0 and str(h["trap"]) in ["fire", "blade"]))
	tr.finish_node()
	chk("done: the ways on open", not tr.choices().is_empty())
	TreasureRun.store()["run"] = {}


## A tier's foes are the campaign nodes of the tier's reference stage (data `refStage`: 1-5, 1-10, 2-5) times its `scaleMult` per role.
func test_scales() -> void:
	var all: Array = dm.call("get_all_stages") as Array
	var tiers: Array = TreasureRun.cfg()["tiers"] as Array
	var refs: Array[String] = ["1:5", "1:10", "2:5"]
	var good: bool = true; var mean_ok: bool = true; var bosses: bool = true
	chk("3 tiers with their reference stage and no old statScale", tiers.size() == 3 and tiers.all(func(t: Variant) -> bool: return not (t as Dictionary).has("statScale")) and refs == [str((tiers[0] as Dictionary)["refStage"]), str((tiers[1] as Dictionary)["refStage"]), str((tiers[2] as Dictionary)["refStage"])])
	for t: int in range(1, tiers.size() + 1):
		var st: Dictionary = all[ModeScale.stage_index(refs[t - 1])] as Dictionary
		var mm: Dictionary = (tiers[t - 1] as Dictionary)["scaleMult"] as Dictionary
		for role: String in ["NORMAL", "ELITE", "BOSS"]:
			var nd: Dictionary = ModeScale.pack(ModeScale.role_node(st, role))
			var sc: Dictionary = TreasureRun.scales(t, role, "enemy_veyrath" if role == "BOSS" and t > 1 else ("enemy_malvok" if role != "NORMAL" else "enemy_gargoyle"))
			if not (is_equal_approx(float(sc["hpScale"]), snappedf(float(nd["hpScale"]) * float(mm[role]), 0.01)) and is_equal_approx(float(sc["atkScale"]), snappedf(float(nd["atkScale"]) * float(mm[role]), 0.01))): good = false
			if absf(float(sc["statScale"]) - sqrt(float(sc["hpScale"]) * float(sc["atkScale"]))) > 0.02 * float(sc["statScale"]): mean_ok = false
		var boss_node: Dictionary = ModeScale.role_node(st, "BOSS")
		bosses = bosses and ModeScale.fields(boss_node, "enemy_veyrath" if t > 1 else "enemy_malvok")
	chk("every tier and role: the campaign node at the tier's reference stage times scaleMult (HP and attack)", good)
	chk("... statScale is the mean of the two", mean_ok)
	chk("the tier bosses stand as 1-5's Malvok finale, 1-10's and 2-5's Veyrath", bosses)
	chk("normal foes are lighter than their node (0.85), elites and bosses as they are", is_equal_approx(float(TreasureRun.scales(2, "NORMAL")["hpScale"]) / float(ModeScale.role_node(all[9] as Dictionary, "NORMAL")["hpScale"]), 0.85) and is_equal_approx(float(TreasureRun.scales(2, "ELITE", "enemy_malvok")["hpScale"]), float(ModeScale.pack(ModeScale.role_node(all[9] as Dictionary, "ELITE"))["hpScale"])))
	var tr: TreasureRun = TreasureRun.begin(3, 41)
	var bc: Dictionary = tr.battle_cfg({"id": "8:0", "type": "BOSS"})
	var sc3: Dictionary = TreasureRun.scales(3, "BOSS", "enemy_veyrath")
	chk("a tier 3 boss node carries hpScale and atkScale (the fight reads them)", is_equal_approx(float(bc["hpScale"]), float(sc3["hpScale"])) and is_equal_approx(float(bc["atkScale"]), float(sc3["atkScale"])) and is_equal_approx(float(bc["statScale"]), float(sc3["statScale"])))
	TreasureRun.store()["run"] = {}


func test_loot() -> void:
	fresh_save(10)
	var tr: TreasureRun = TreasureRun.begin(1, 31)
	var a: Dictionary = tr.roll_loot("BATTLE", "1:0")
	var bt: Array = ((TreasureRun.cfg()["loot"] as Dictionary)["BATTLE"] as Dictionary)["gold"] as Array
	chk("the same node rolls the same loot, the table's gold [70, 100] times the payout multiplier", str(a) == str(tr.roll_loot("BATTLE", "1:0")) and int(a["gold"]) >= ModePay.amount("gold", float(bt[0])) and int(a["gold"]) <= ModePay.amount("gold", float(bt[1])))
	var dbl: Dictionary = tr.roll_loot("BATTLE", "1:0", 2.0)
	chk("a cursed chest's mult doubles it", int(dbl["gold"]) == roundi(float(int(a["gold"]) * 2)) or absi(int(dbl["gold"]) - 2 * int(a["gold"])) <= 1)
	tr.run["tier"] = 2
	chk("a richer tier pays more", int(tr.roll_loot("BATTLE", "1:0")["gold"]) > int(a["gold"]))
	tr.run["tier"] = 1
	tr.run["curses"] = ["cu_wrath"]
	chk("a Curse adds its share", int(tr.roll_loot("BATTLE", "1:0")["gold"]) > int(a["gold"]))
	tr.run["curses"] = []
	var boss: Dictionary = tr.roll_loot("BOSS", "8:0")
	chk("the boss's chest always holds gear and a key", boss.has("gear") and int(boss.get("standardKeys", 0)) == 1)
	var inv0: int = (root.get_node("InventoryManager").call("get_inventory") as Array).size()
	tr.take(boss); tr.take({"gold": 101, "upgradeStones": 5})
	chk("loot into the bag; gear into the inventory at once", int(tr.bag()["gold"]) == int(boss["gold"]) + 101 and (root.get_node("InventoryManager").call("get_inventory") as Array).size() == inv0 + 1 and (tr.run["found"] as Array).size() == 1)
	var g0: int = int(sm.call("get_currency", "gold"))
	var bag: Dictionary = tr.bag().duplicate()
	var res: Dictionary = tr.finish(false)
	chk("a fall keeps half the bag (rounded down)", int(res["paid"]["gold"]) == int(bag["gold"]) / 2 and int(sm.call("get_currency", "gold")) == g0 + int(bag["gold"]) / 2 and not TreasureRun.in_progress())
	TreasureRun.add_ad_map()
	var tr2: TreasureRun = TreasureRun.begin(1, 32)
	tr2.take({"gold": 300, "gems": 7})
	var g1: int = int(sm.call("get_currency", "gold"))
	tr2.finish(true)
	chk("the boss beaten: all of the bag", int(sm.call("get_currency", "gold")) == g1 + 300 and int(TreasureRun.store()["cleared"]) == 1)


func test_trap_fsm() -> void:
	chk("both traps have their sheets", TrapFx.SHEETS.all(func(n: String) -> bool: return FxFlip.available(TrapFx.DIR + n)))
	fresh_save(10)
	var tr: TreasureRun = TreasureRun.begin(1, 41)
	var node_cfg: Dictionary = tr.trap_cfg({"id": "2:0", "type": "TRAP"})
	var fsm := BattleFSM.new(); fsm.auto_process = false; root.add_child(fsm)
	fsm.start_expedition_node("hero_hellfire_samurai", {"chapter": 0, "stage": 0, "rewards": {}}, node_cfg, RunEffects.build([], {}, "NONE"))
	chk("the gauntlet springs first: no hero turn", not fsm.is_player_turn and fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.TURN_START])
	var hp0: int = fsm.player_hp
	var g: int = 0
	while g < 2000 and not fsm.current_state in [BattleFSM.State.BATTLE_VICTORY, BattleFSM.State.BATTLE_DEFEAT, BattleFSM.State.REVIVE_PROMPT]:
		fsm.step_combat(16); g += 1
	var n: int = int(node_cfg["traps"])
	chk("every trap taken: %d x 12%% Max HP, then the node is won" % n, fsm.current_state == BattleFSM.State.BATTLE_VICTORY and hp0 - fsm.player_hp == n * ceili(float(fsm.player_max_hp) * 0.12))
	fsm.queue_free()
	var f2 := BattleFSM.new(); f2.auto_process = false; root.add_child(f2)
	f2.start_expedition_node("hero_hellfire_samurai", {"chapter": 0, "stage": 0, "rewards": {}}, node_cfg, RunEffects.build([], {}, "NONE"), {"hp": 5}, true)
	g = 0
	while g < 2000 and not f2.current_state in [BattleFSM.State.BATTLE_VICTORY, BattleFSM.State.BATTLE_DEFEAT, BattleFSM.State.REVIVE_PROMPT]:
		f2.step_combat(16); g += 1
	chk("traps can kill", f2.current_state == BattleFSM.State.BATTLE_DEFEAT and f2.player_hp <= 0)
	f2.queue_free()
	TreasureRun.store()["run"] = {}
	await process_frame


func test_run() -> void:
	fresh_save(10)
	em.call("start_treasure", 2, 51)
	var tr: TreasureRun = em.get("treasure") as TreasureRun
	chk("a Treasure run: mode, the map, a map used", str(em.get("mode")) == "TREASURE" and tr != null and TreasureRun.maps_left() == 0)
	chk("the strip and the big number", ExpeditionModalBuilder.format_strip_text(em) == "TREASURE: DROWNED CATHEDRAL" and ExpeditionModalBuilder.format_floor(em) == "ROW 0/8")
	tr.goto(tr.choices()[0])
	em.call("record_battle_clear", 333, 4, {"stance": 2})
	var lc: Dictionary = em.get("last_clear")
	chk("a battle won: its loot into the bag, the hero's state in the map", int(lc["loot"]["gold"]) > 0 and int((em.call("bag_totals") as Dictionary)["gold"]) == int(lc["loot"]["gold"]) and int(tr.run["hp"]) == 333 and tr.pending().is_empty())
	tr.take_curse(em, "cu_wrath")
	em.call("add_blessing", "bl_iron_resolve"); tr.capture(em)
	em.set("active_run", false)
	em.call("start_treasure", 0)
	var tr2: TreasureRun = em.get("treasure") as TreasureRun
	chk("going on with the map: position, HP, Blessings and Curses back", tr2.pos() == tr.pos() and int(em.get("persistent_hp")) == 333 and (em.get("active_blessings") as Array).size() == 1 and (em.get("curses") as Array).size() == 1)
	chk("its Curses are in the fights", (em.call("run_effects") as RunEffects).effects.size() >= 1)
	chk("the strip shows the Curse's extra loot", ExpeditionModalBuilder.format_strip_text(em).ends_with("+20%"))
	em.set("active_run", false)


func test_events() -> void:
	fresh_save(10)
	em.call("start_treasure", 2, 61)
	var tr: TreasureRun = em.get("treasure") as TreasureRun
	var ov := ExpeditionOverlay.new(); root.add_child(ov)
	await process_frame
	var cursed_id: String = ""
	for sd: int in range(62, 400):
		for row: Variant in tr.rows():
			for nd: Variant in row as Array:
				if cursed_id.is_empty() and bool(TreasureEvents.chest_info(tr, str((nd as Dictionary)["id"]))["cursed"]): cursed_id = str((nd as Dictionary)["id"])
		if not cursed_id.is_empty(): break
		tr.run["seed"] = sd
	chk("a cursed chest offers a Curse not taken yet", not cursed_id.is_empty() and not (TreasureEvents.chest_info(tr, cursed_id)["curse"] as Dictionary).is_empty())
	var plain: Dictionary = tr.roll_loot("CHEST", cursed_id)
	var c: Dictionary = TreasureEvents.chest_info(tr, cursed_id)["curse"] as Dictionary
	tr.run["pending"] = cursed_id
	TreasureEvents.open_chest(ov, tr, cursed_id, c)
	chk("broken chains: the Curse taken, double loot", (tr.run["curses"] as Array).has(c["id"]) and int(tr.bag()["gold"]) > int(plain["gold"]) * 2 - 2)
	var stock: Array[Dictionary] = TreasureEvents.stock(tr)
	var loot2: float = float(tr.tdef()["loot"])
	var wares: Array = TreasureRun.cfg()["merchant"] as Array
	var prices_ok: bool = true
	for k: int in range(stock.size()): if int(stock[k]["cost"]) != shop_price(float((wares[k] as Dictionary)["price"]), loot2): prices_ok = false
	chk("the merchant at tier 2: no Relic, prices by the tier and by the modes' gold multiplier (in fives)", stock.size() == 3 and prices_ok)
	var d0: int = int(stock[0]["cost"])
	tr.bag()["gold"] = d0 + 10; em.set("persistent_hp", 100)
	var mx: int = int(ov._current_hero_stats()["maxHp"])
	chk("a draught bought: healed 40%, the gold spent (the price shown), sold out", TreasureEvents.buy(ov, tr, "4:0", stock[0]) and int(em.get("persistent_hp")) == mini(mx, 100 + ceili(mx * 0.4)) and int(tr.bag()["gold"]) == 10 and (tr.run["done"] as Array).has("4:0|heal"))
	chk("not enough gold: nothing", not TreasureEvents.buy(ov, tr, "4:0", stock[1]))
	var eco: Dictionary = dm.call("get_economy") as Dictionary
	var had: bool = eco.has("modeRewards"); var kept: Dictionary = (eco["modeRewards"] as Dictionary).duplicate() if had else {}
	var t1: TreasureRun = TreasureRun.begin(1, 93)   # tier 1: loot x1.0, so the price is the data price times the multiplier
	var data_price: float = float((wares[0] as Dictionary)["price"])
	eco["modeRewards"] = {"goldMult": 2.0, "stonesMult": 1.0, "gemsMult": 1.0}
	var dear: int = int(TreasureEvents.stock(t1)[0]["cost"])
	t1.bag()["gold"] = dear; var paid_x2: bool = TreasureEvents.buy(ov, t1, "4:2", TreasureEvents.stock(t1)[0]) and int(t1.bag()["gold"]) == 0
	eco.erase("modeRewards")
	var plain_price: int = int(TreasureEvents.stock(t1)[0]["cost"])
	if had: eco["modeRewards"] = kept
	chk("the merchant: x2 on gold doubles a price and that price is paid; no block is the data price", dear == int(data_price) * 2 and paid_x2 and plain_price == int(data_price))
	TreasureRun.store()["run"] = tr.run
	tr.run["tier"] = 3
	chk("tier 3 sells a Relic", TreasureEvents.stock(tr).size() == 4)
	tr.run["tier"] = 2
	em.set("persistent_hp", 400)
	TreasureEvents.altar(ov, tr, {"id": "2:1", "type": "ALTAR"})
	var b0: int = (em.get("active_blessings") as Array).size()
	chk("the altar's board says the price", ov._board.is_open() and ov._board.find_children("*", "Label", true, false).any(func(l: Node) -> bool: return (l as Label).text == "-100 HP"))
	(ov._board.find_child("EventMain0", true, false) as Button).pressed.emit()
	chk("blood at the altar: 25% of HP for a RARE Blessing", int(em.get("persistent_hp")) == 300 and (em.get("active_blessings") as Array).size() == b0 + 1)
	var tall: Array[String] = []   # the longest Curse still fits half a board, in both languages
	for lang: String in ["en", "vi"]:
		TranslationServer.set_locale(lang)
		for cu: Dictionary in ModeCatalog.curses():
			var host := Control.new(); root.add_child(host)
			EventTile.note(host, TreasureEvents._curse_note(cu), Rect2(0, 0, 493, 140))
			var words: Array[Node] = host.find_children("*", "Label", true, false)
			await process_frame
			var last: Label = words[words.size() - 1] as Label
			if last.position.y + last.get_minimum_size().y > 146.0: tall.append("%s %s %d" % [lang, str(cu["id"]), roundi(last.position.y + last.get_minimum_size().y)])
			host.free()
	TranslationServer.set_locale("en")
	chk("every Curse fits the altar's plate %s" % [tall], tall.is_empty())
	ov.queue_free()
	em.set("active_run", false)
	TreasureRun.store()["run"] = {}
	for i: int in range(80): await process_frame


func test_screens() -> void:
	fresh_save(10)
	var tr: TreasureRun = TreasureRun.begin(2, 71)
	var m := TreasureMap.new(); root.add_child(m); m.size = Vector2(1080, 1920)
	m.show_run(tr)
	await process_frame
	var total: int = 0; var live: int = 0
	for row: Variant in tr.rows(): total += (row as Array).size()
	for b: Node in m.find_children("MapNode_*", "Button", true, false):
		if not (b as Button).disabled: live += 1
	chk("the map: a button per node, only the ways on live", m.find_children("MapNode_*", "Button", true, false).size() == total and live == tr.choices().size())
	var signs: Array = TreasureMap.OWN.map(func(t: String) -> String: return str(TreasureMap.ICONS[t]))
	chk("the map: its pieces are on the sheet, and the portrait is the hero in play", signs.all(func(n: String) -> bool: return TreasureMapArt.PIECE.has(n)) and tr.rows().all(func(row: Array) -> bool: return row.all(func(nd: Dictionary) -> bool: return TreasureMapArt.PIECE.has(m._room(str(nd["id"]))))) and m._face.resource_name.contains(str(sm.data["roster"]["selectedHeroId"])))
	var picked: Array[String] = []
	m.chosen.connect(func(id: String) -> void: picked.append(id))
	(m.find_child("MapNode_" + tr.choices()[0].replace(":", "_"), true, false) as Button).pressed.emit()
	await create_timer(1.0).timeout
	chk("a tap: the helm walks, then the node is chosen", picked == [tr.choices()[0]] and not m.visible)
	m.queue_free()
	TreasureRun.store()["run"] = {}
	fresh_save(10)
	var tab := ModesTab.new(); root.add_child(tab)
	await process_frame
	var tile: ModeTile = tab.tiles["TREASURE"]
	chk("the poster: a map today", tile.can_start and tile.marks() == ["1"] and not tile.gem.visible)
	TreasureRun.begin(1, 72); tab.refresh()
	chk("a map in progress: its row and a dot", tile.can_start and tile.marks()[0].begins_with("0/") and tile.gem.visible)
	TreasureRun.resume().finish(false); tab.refresh()
	chk("none left: one more for an ad", not tile.can_start and tile.marks() == ["0", "+1"])
	tile.pressed.emit()
	var info: ModeInfoDialog = tab.find_child("ModeInfoDialog", true, false) as ModeInfoDialog
	chk("... a tap tells the rules and offers it", info != null and info.find_child("OfferBtn", true, false) != null)
	if info != null: info.free()
	tab._on_ad("treasure_map")
	chk("the ad granted: a map again", tile.can_start and tile.marks() == ["1"])
	TreasureRun.begin(1, 73); TreasureRun.resume().finish(true); tab.refresh()
	chk("all used: the wait for a new day", not tile.can_start and tile.marks() == ["0"] and tab.day_left.text == TreasureRun.new_day_text())
	tab.queue_free()
	fresh_save(10)
	var sh := TreasureSheet.new(); root.add_child(sh); sh.open()
	await process_frame
	chk("the sheet: three vaults, tier 3 locked, tier 2 picked, START live", sh.gates.size() == 3 and (sh.find_child("TreasureTier_3", true, false) as Button).disabled and sh._tier == 2 and not sh._start.disabled)
	var got: Array[int] = []
	sh.started.connect(func(t: int) -> void: got.append(t))
	(sh.find_child("TreasureTier_1", true, false) as Button).pressed.emit()
	sh._start.pressed.emit()
	chk("START HUNT sends the picked tier", got == [1])
	for i: int in range(5): await process_frame
