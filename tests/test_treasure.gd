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
	test_clock(); test_map(); test_today(); test_nodes(); test_loot(); await test_trap_fsm(); test_run(); await test_events(); await test_screens()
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
	chk("row 1 is a battle from tier 2's pool at its scale", str(b["role"]) == "NORMAL" and (tr.tdef()["pools"]["NORMAL"] as Array).has(b["enemyId"]) and is_equal_approx(float(b["statScale"]), 1.6))
	chk("the same node always holds the same foe", str(tr.battle_cfg(tr.node(first))) == str(b))
	var boss: Dictionary = tr.battle_cfg({"id": "8:0", "type": "BOSS"})
	chk("the boss: BOSS role, tier 2's keeper, shields", str(boss["role"]) == "BOSS" and str(boss["enemyId"]) in ["enemy_cathedral_warden", "enemy_veyrath"] and int(boss["shieldLayers"]) == 2)
	var trap: Dictionary = tr.trap_cfg({"id": "3:1", "type": "TRAP"})
	var e: Dictionary = dm.call("get_enemy", "trap_gauntlet")
	var hits: Array = ((e["attacks"] as Array)[0] as Dictionary)["hits"] as Array
	chk("a trap node: a 3-5 trap gauntlet put in DataManager", bool(e.get("trap", false)) and hits.size() >= 3 and hits.size() <= 5 and int(trap["traps"]) == hits.size())
	chk("... every trap dodge only, a share of Max HP, fire or blade", hits.all(func(h: Dictionary) -> bool: return not bool(h["canParry"]) and bool(h["canDodge"]) and bool(h["hazard"]) and float(h["maxHpPct"]) > 0.0 and str(h["trap"]) in ["fire", "blade"]))
	tr.finish_node()
	chk("done: the ways on open", not tr.choices().is_empty())
	TreasureRun.store()["run"] = {}


func test_loot() -> void:
	fresh_save(10)
	var tr: TreasureRun = TreasureRun.begin(1, 31)
	var a: Dictionary = tr.roll_loot("BATTLE", "1:0")
	chk("the same node rolls the same loot", str(a) == str(tr.roll_loot("BATTLE", "1:0")) and int(a["gold"]) >= 70 and int(a["gold"]) <= 100)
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
	chk("the merchant at tier 2: no Relic, prices by the tier", stock.size() == 3 and int(stock[0]["cost"]) == 190)
	tr.bag()["gold"] = 200; em.set("persistent_hp", 100)
	var mx: int = int(ov._current_hero_stats()["maxHp"])
	chk("a draught bought: healed 40%, the gold spent, sold out", TreasureEvents.buy(ov, tr, "4:0", stock[0]) and int(em.get("persistent_hp")) == mini(mx, 100 + ceili(mx * 0.4)) and int(tr.bag()["gold"]) == 10 and (tr.run["done"] as Array).has("4:0|heal"))
	chk("not enough gold: nothing", not TreasureEvents.buy(ov, tr, "4:0", stock[1]))
	tr.run["tier"] = 3
	chk("tier 3 sells a Relic", TreasureEvents.stock(tr).size() == 4)
	tr.run["tier"] = 2
	em.set("persistent_hp", 400)
	TreasureEvents.altar(ov, tr, {"id": "2:1", "type": "ALTAR"})
	var b0: int = (em.get("active_blessings") as Array).size()
	for bt: Node in ov._btn_box.get_children():
		if (bt as Button).text.begins_with("OFFER BLOOD"): (bt as Button).pressed.emit()
	chk("blood at the altar: 25% of HP for a RARE Blessing", int(em.get("persistent_hp")) == 300 and (em.get("active_blessings") as Array).size() == b0 + 1)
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
	chk("the card: HUNT, a map today", tab.treasure_card.button_label.text == "HUNT" and tab.treasure_info.text == "1 MAP LEFT TODAY")
	TreasureRun.begin(1, 72); tab.refresh()
	chk("a map in progress: CONTINUE, its row", tab.treasure_card.button_label.text == "CONTINUE" and tab.treasure_info.text.begins_with("MAP IN PROGRESS  •  ROW 0/"))
	TreasureRun.resume().finish(false); tab.refresh()
	chk("none left: one more for an ad", tab.treasure_card.button_label.text == "+1 MAP [AD]")
	tab._on_ad("treasure_map")
	chk("the ad granted: HUNT again", tab.treasure_card.button_label.text == "HUNT")
	TreasureRun.begin(1, 73); TreasureRun.resume().finish(true); tab.refresh()
	chk("all used: the wait for a new day", tab.treasure_card.button_label.text.begins_with("NEW MAP IN"))
	tab.queue_free()
	fresh_save(10)
	var sh := TreasureSheet.new(); root.add_child(sh); sh.open()
	await process_frame
	chk("the sheet: three vaults, tier 3 locked, tier 2 picked, START live", sh._rows.get_child_count() == 3 and (sh.find_child("TreasureTier_3", true, false) as Button).disabled and sh._tier == 2 and not sh._start.disabled)
	var got: Array[int] = []
	sh.started.connect(func(t: int) -> void: got.append(t))
	(sh.find_child("TreasureTier_1", true, false) as Button).pressed.emit()
	sh._start.pressed.emit()
	chk("START HUNT sends the picked tier", got == [1])
	for i: int in range(5): await process_frame
