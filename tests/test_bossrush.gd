extends SceneTree
## Headless tests for Boss Rush (17.7): the bosses in order (Malvok, Vaelor, then the finale, Veyrath: the 2026-12-21 redesign) and their
## strength by the highest stage cleared, the finale (name, title, no overrides, shields), the variants (unlocks, rules as run effects, Cursed's draw), the pot (shares, spoils), a
## clear (the week's reward once, the first clear's extra, the record, FLAWLESS), a fall, the week turn, Perfect's rule and the
## finale's dress in the fight, the Modes card, the board and its card, and a whole rush in the battle scene (the pick after each
## boss, rest and spoils, the clear, a fall).
##   godot --headless --path . -s tests/test_bossrush.gd        (prints RUSHTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var sm: Node
var dm: Node
var em: Node


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


## A fresh save, every stage up to chapter `ch` stage `st` cleared.
func fresh_save(ch: int = 2, st: int = 5) -> void:
	sm.reset_save()
	for v: Variant in dm.call("get_all_stages") as Array:
		var s: Dictionary = v as Dictionary
		if int(s["chapter"]) < ch or (int(s["chapter"]) == ch and int(s["stage"]) <= st): sm.data["progression"]["clearedStages"]["%d:%d" % [int(s["chapter"]), int(s["stage"])]] = true


func _initialize() -> void:
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager"); dm = root.get_node("DataManager"); em = root.get_node("ExpeditionManager")
	sm.save_path = "user://test_bossrush_tmp.dat"
	GameClock.tz_override = 420
	test_roster(); test_variants(); test_pot(); test_week(); test_rules(); await test_card(); await test_sheet(); await test_fight(); await test_cursed_words(); await test_fall()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_bossrush_tmp.dat"))
	print("RUSHTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_roster() -> void:
	fresh_save()
	chk("the bosses in order: Malvok, Vaelor, Veyrath last, no one else", ",".join(BossRushRun.roster()) == "enemy_malvok,enemy_vaelor,enemy_veyrath")
	var lv: Dictionary = BountyRun.level()
	var ns: Array[Dictionary] = BossRushRun.boss_nodes("NORMAL", lv)
	chk("three boss nodes", ns.size() == 3 and ns.all(func(n: Dictionary) -> bool: return str(n["role"]) == "BOSS" and str(n["type"]) == "BATTLE"))
	var ok_scale: bool = true
	var k: float = float(BossRushRun.cfg().get("statScale", 1.0))
	for n: Dictionary in ns: if not is_equal_approx(float(n["statScale"]), snappedf(float(BountyRun.target_node(str(n["enemyId"]), lv)["statScale"]) * k, 0.01)): ok_scale = false
	chk("each as strong as it has been up to 2-5 (times the rush's scale)", ok_scale)
	var fin: Dictionary = ns[ns.size() - 1]
	chk("the finale: Veyrath, Abyssal Reaper, no extra shield", bool(fin["finale"]) and str(fin["enemyId"]) == "enemy_veyrath" and str(fin["name"]) == "Veyrath" and str(fin["title"]) == "Abyssal Reaper" and int(fin["shieldLayers"]) == int(BountyRun.target_node("enemy_veyrath", lv)["shieldLayers"]))
	chk("... as the data has him: no stat or Frenzy override, no tint", (fin["enemy"] as Dictionary).is_empty() and str(fin["tint"]) == "#ffffff")
	chk("the two before him are not finales", not bool(ns[0].get("finale", false)) and not bool(ns[1].get("finale", false)) and str(ns[0]["enemyId"]) == "enemy_malvok" and str(ns[1]["enemyId"]) == "enemy_vaelor")
	var br: Array[Dictionary] = BossRushRun.boss_nodes("BRUTAL", lv)
	chk("Brutal: 25% stronger", absf(float(br[1]["statScale"]) - float(ns[1]["statScale"]) * 1.25) <= 0.011)
	fresh_save(3, 5)
	chk("stronger with more stages cleared", float(BossRushRun.boss_nodes("NORMAL", BountyRun.level())[1]["statScale"]) > float(ns[1]["statScale"]))


func test_variants() -> void:
	fresh_save(2, 4)
	chk("closed before 2-5", not BossRushRun.can_start("NORMAL"))
	fresh_save()
	chk("Normal open after 2-5, the others locked", BossRushRun.can_start("NORMAL") and not BossRushRun.can_start("BRUTAL") and not BossRushRun.is_unlocked("CURSED"))
	(BossRushRun.store()["first"] as Array).append("NORMAL")
	chk("a Normal clear opens the three", BossRushRun.can_start("BRUTAL") and BossRushRun.can_start("PERFECT") and BossRushRun.can_start("CURSED"))
	chk("Normal brings no rule", BossRushRun.new("NORMAL").effects().is_empty())
	var b: Array[Dictionary] = BossRushRun.new("BRUTAL").effects()
	chk("Brutal: the bosses strike sooner", b.size() == 1 and is_equal_approx(float(b[0]["enemyTempo"]), 1.15))
	chk("Perfect: its rule", float(BossRushRun.new("PERFECT").effects()[0].get("perfectOnly", 0.0)) > 0.0)
	var c1: BossRushRun = BossRushRun.new("CURSED", 11)
	var c2: BossRushRun = BossRushRun.new("CURSED", 11)
	var ids: Array = []
	for c: Dictionary in c1.curses: ids.append(c["id"])
	chk("Cursed: three different Curses, as run effects", c1.curses.size() == 3 and ids[0] != ids[1] and ids[1] != ids[2] and ids[0] != ids[2] and c1.effects().size() == 3)
	chk("... the same seed, the same draw", JSON.stringify(c1.curses) == JSON.stringify(c2.curses))
	var differs: bool = false
	for s: int in range(12, 30): if JSON.stringify(BossRushRun.new("CURSED", s).curses) != JSON.stringify(c1.curses): differs = true
	chk("... drawn anew each run", differs)


func test_pot() -> void:
	fresh_save()
	var r: BossRushRun = BossRushRun.new("NORMAL")
	var rew: Dictionary = BossRushRun.reward("NORMAL")
	var rw25: Dictionary = BountyRun.level().get("rewards", {}) as Dictionary   # stage 2-5's table, x2 for Normal, then the modes' payout multiplier (economy.json modeRewards)
	var vdef: Dictionary = BossRushRun.variant_def("NORMAL")
	chk("the week's reward follows 2-5: its gold x2, the variant's gems, through the payout multiplier", BountyRun.level_name() == "2-5" and int(rew["gold"]) == ModePay.amount("gold", float(roundi(float(rw25["gold"]) * float(vdef["rewardMult"]) / 10.0) * 10)) and int(rew["upgradeStones"]) == ModePay.amount("upgradeStones", float(roundi(float(rw25["upgradeStones"]) * float(vdef["rewardMult"])))) and int(rew["gems"]) == ModePay.amount("gems", float(vdef["gems"])))
	var g: int = 0
	for i: int in r.count(): g += int(r.share(i)["gold"])
	chk("the shares add up to the week's gold", g == int(rew["gold"]))
	var lc: Dictionary = r.on_clear(0)
	chk("a boss down: its share in the pot", int(r.pot["gold"]) == int(r.share(0)["gold"]) and not bool(lc["last"]))
	var sp: int = r.take_spoils(0)
	chk("spoils: half that share more", sp == roundi(float(int(r.share(0)["gold"])) * 0.5) and int(r.pot["gold"]) == int(r.share(0)["gold"]) + sp)
	for i: int in range(1, r.bosses.size() - 1): r.on_clear(i)   # the bosses between the first and the finale (Vaelor)
	r.hits = 0
	var gems0: int = int(sm.call("get_currency", "gems")); var gold0: int = int(sm.call("get_currency", "gold"))
	lc = r.on_clear(r.bosses.size() - 1)
	var paid: Dictionary = lc["paid"] as Dictionary
	chk("the last boss ends the run, a clear", bool(lc["last"]) and bool(lc["won"]))
	chk("it pays the pot and the gems", int(sm.call("get_currency", "gold")) - gold0 == int(rew["gold"]) + sp and int(sm.call("get_currency", "gems")) - gems0 == int(rew["gems"]))
	chk("the first clear adds a Relic", bool(lc["first"]) and (lc["firstReward"] as Dictionary).has("relicId"))
	chk("the week is claimed, the record kept, FLAWLESS", BossRushRun.is_claimed("NORMAL") and BossRushRun.best_hits("NORMAL") == 0 and BossRushRun.is_flawless("NORMAL") and bool(lc["flawless"]))
	var r2: BossRushRun = BossRushRun.new("NORMAL")
	chk("a replay this week: nothing to win, no spoils", not r2.claimable and int(r2.share(0)["gold"]) == 0 and r2.spoils_gold(0) == 0)
	r2.hits = 3
	for i: int in r2.count(): lc = r2.on_clear(i)
	chk("... it pays nothing, the record stays the best", (lc["paid"] as Dictionary).values().all(func(x: Variant) -> bool: return int(x) == 0) and BossRushRun.best_hits("NORMAL") == 0 and not bool(lc["record"]))
	var r3: BossRushRun = BossRushRun.new("BRUTAL")
	r3.on_clear(0); r3.hits = 2
	var res: Dictionary = r3.finish(false)
	chk("a fall pays nothing and claims nothing", (res["paid"] as Dictionary).is_empty() and not BossRushRun.is_claimed("BRUTAL") and BossRushRun.best_hits("BRUTAL") == -1)


func test_week() -> void:
	fresh_save()
	var now: int = int(Time.get_unix_time_from_system())
	var s: Dictionary = BossRushRun.store(now)
	s["claimed"] = ["NORMAL"]; s["first"] = ["NORMAL"]; (s["best"] as Dictionary)["NORMAL"] = 2
	chk("the same week keeps its claims", BossRushRun.store(now)["claimed"] == ["NORMAL"])
	var n: Dictionary = BossRushRun.store(now + 7 * 86400)
	chk("a new week: the claims start over, first clears and records kept", (n["claimed"] as Array).is_empty() and (n["first"] as Array).has("NORMAL") and int((n["best"] as Dictionary)["NORMAL"]) == 2)
	chk("the countdown to the new week", BossRushRun.reset_text(now).length() > 0)


func test_rules() -> void:
	fresh_save()
	var fsm := BattleFSM.new(); fsm.auto_process = false; root.add_child(fsm)
	fsm.run_fx = RunEffects.build([], {}, "NONE", BossRushRun.new("PERFECT").effects())
	var res: Dictionary = {"result": "PARRY", "accepted": true}
	chk("Perfect: a plain parry is a hit, the tap reads IMPERFECT", RunRules.strict(fsm, res) == "HIT" and str(res["result"]) == "IMPERFECT")
	res = {"result": "PERFECT_DODGE"}
	chk("... a Perfect stays one", RunRules.strict(fsm, res) == "PERFECT_DODGE")
	fsm.run_fx = RunEffects.build([], {}, "NONE", [])
	res = {"result": "DODGE"}
	chk("without the rule a dodge is a dodge", RunRules.strict(fsm, res) == "DODGE")
	fsm.queue_free()
	em.call("start_bossrush", "NORMAL")
	chk("a rush: its mode, three nodes, a Second Wind", str(em.get("mode")) == "BOSSRUSH" and (em.get("nodes") as Array).size() == 3 and not bool(em.get("second_wind_used")))
	chk("the big label and the strip", ExpeditionModalBuilder.format_floor(em) == "BOSS 1/3" and ExpeditionModalBuilder.format_strip_text(em) == "0 HITS")
	var fin: Dictionary = (em.get("nodes") as Array)[2] as Dictionary
	var f2 := BattleFSM.new(); f2.auto_process = false; root.add_child(f2)
	f2.start_expedition_node("hero_hellfire_samurai", em.get("stage_data"), fin, em.call("run_effects"), {}, false)
	var vh: int = int(((dm.call("get_enemy", "enemy_veyrath") as Dictionary)["baseStats"] as Dictionary)["maxHp"])
	chk("the finale in the fight: Veyrath, Abyssal Reaper, his own HP times the scale", str(f2.enemy_data["name"]) == "Veyrath" and str(f2.enemy_data["title"]) == "Abyssal Reaper" and f2.enemy_max_hp == roundi(float(vh) * float(fin["hpScale"])))
	chk("... his own phase 2 at 50%, no Frenzy added", is_equal_approx(f2._enemy_p2_ratio, 0.5) and not f2.enemy_data.has("frenzy"))
	chk("... the data's own Veyrath untouched", str((dm.call("get_enemy", "enemy_veyrath") as Dictionary).get("title", "")) == "Abyssal Reaper" and int(((dm.call("get_enemy", "enemy_veyrath") as Dictionary)["baseStats"] as Dictionary)["maxHp"]) == vh)
	f2.queue_free()
	em.set("active_run", false)


func test_card() -> void:
	fresh_save(2, 4)
	var tab := ModesTab.new()
	tab.size = Vector2(1080, 1600)
	root.add_child(tab)
	await process_frame
	chk("the card is locked before 2-5", not tab.tiles["BOSS_RUSH"].can_start and tab.tiles["BOSS_RUSH"].lock_label.text == "CLEAR 2-5" and tab.tiles["BOSS_RUSH"].marks().is_empty())
	fresh_save()
	tab.refresh()
	chk("open after: its count and the time left on the group's line", tab.tiles["BOSS_RUSH"].can_start and tab.tiles["BOSS_RUSH"].marks() == ["0/4"] and tab.week_left.text == BossRushRun.reset_text())
	chk("the tab scrolls its cards", tab.find_child("ModesScroll", true, false) != null)
	tab.queue_free()


func test_sheet() -> void:
	fresh_save()
	var sh := BossRushSheet.new()
	root.add_child(sh)
	sh.open()
	await process_frame
	await process_frame
	chk("four banners, Normal first and in hand", sh.banners.size() == 4 and str(sh.banners.keys()[0]) == "NORMAL" and sh.picked == "NORMAL")
	chk("CHALLENGE on Normal", not (sh.find_child("RushGo_NORMAL", true, false) as Button).disabled)
	sh.banners["BRUTAL"].pressed.emit()
	await process_frame
	chk("a shut variant tells what opens it, CHALLENGE is shut", (sh.find_child("RushGo_BRUTAL", true, false) as Button).disabled and _texts(sh._foot).contains("CLEAR BOSS RUSH FIRST"))
	sh.banners["NORMAL"].pressed.emit()
	await process_frame
	chk("the pay is the week's reward and the first clear's Relic", sh.find_child("RelicChip", true, false) != null and _texts(sh._foot).contains(UiKit.fmt_short(int(BossRushRun.reward("NORMAL")["gold"]))))
	sh._tell()
	await process_frame
	chk("the note names the bosses in order", _texts(sh.note).contains("3. Veyrath"))
	sh.note.close()
	var got: Array = []
	sh.started.connect(func(v: String) -> void: got.append(v))
	(sh.find_child("RushGo_NORMAL", true, false) as Button).pressed.emit()
	chk("CHALLENGE hands over its variant", got == ["NORMAL"])
	var r: BossRushRun = BossRushRun.new("NORMAL")
	r.hits = 2
	for i: int in r.count(): r.on_clear(i)
	sh.refresh()
	await process_frame
	chk("after a clear: claimed, the record, the variants open", _texts(sh._foot).contains("CLAIMED THIS WEEK") and _texts(sh.banners["NORMAL"]).contains("2") and sh.find_child("RelicChip", true, false) == null)
	sh.pick("CURSED")
	chk("... and CURSED can start", not (sh.find_child("RushGo_CURSED", true, false) as Button).disabled)
	sh.queue_free()


func _kill(fsm: BattleFSM) -> void:
	fsm.enemy_hp = 0
	fsm.change_state(BattleFSM.State.BATTLE_VICTORY)


## A whole rush in the battle scene: hits counted, the pick after each boss (spoils, then rest), the clear.
func test_fight() -> void:
	fresh_save()
	em.call("start_bossrush", "NORMAL")
	var bs: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(bs)
	for i: int in 20: await process_frame
	var ov: ExpeditionOverlay = bs.find_children("*", "ExpeditionOverlay", true, false)[0] as ExpeditionOverlay
	var fsm: BattleFSM = ov._fsm
	var r: BossRushRun = em.get("rush") as BossRushRun
	chk("a plain rush has no rule: no scroll button", not ov._rules_btn.visible)
	chk("the first boss walks in: Malvok", str(fsm.enemy_data["id"]) == "enemy_malvok" and ov._floor_lbl.text == "BOSS 1/3")
	root.get_node("EventBus").emit_signal("defense_resolved", "HIT", 10)
	chk("a hit is counted on the strip", r.hits == 1 and ov._strip_lbl.text.ends_with("1 HIT"))
	_kill(fsm)
	await create_timer(1.2).timeout
	var cards: Array = ov._sheet.find_children("Bless_*", "Button", true, false)
	chk("three cards: a Blessing, rest, spoils", cards.size() == 3 and ov._sheet.find_child("Bless_br_rest", true, false) != null and ov._sheet.find_child("Bless_br_spoils", true, false) != null)
	var bl_ids: Array = cards.map(func(c: Button) -> String: return str(c.name).trim_prefix("Bless_")).filter(func(id: String) -> bool: return not id.begins_with("br_"))
	chk("... the Blessing card is one RARE Blessing that pays in a rush (never Gilded Hand), one pick, no ad button", bl_ids.size() == 1 and str(dm.get_blessing(str(bl_ids[0])).get("rarity", "")) == "RARE" and str(bl_ids[0]) != "bl_gilded_hand" and (ov._sheet.get("_ads") as Node).get_child_count() == 0)
	var gold0: int = int(r.pot["gold"])
	ov._on_pick_blessing("br_spoils")
	await create_timer(1.3).timeout   # the spoils fly from the fallen boss, then the next walks in
	await _next_fight(fsm)
	chk("spoils: more gold in the pot, the second boss walks in: Vaelor", int(r.pot["gold"]) > gold0 and int(em.get("node_index")) == 1 and str(fsm.enemy_data["id"]) == "enemy_vaelor")
	fsm.player_hp = 50
	_kill(fsm)
	await create_timer(1.2).timeout
	ov._on_pick_blessing("br_rest")
	await create_timer(1.3).timeout
	await _next_fight(fsm)
	chk("rest: healed, the finale walks in: Veyrath, Abyssal Reaper", int(em.get("persistent_hp")) > 50 and str(fsm.enemy_data["id"]) == "enemy_veyrath" and str(fsm.enemy_data["title"]) == "Abyssal Reaper" and ov._floor_lbl.text == "BOSS 3/3")
	_kill(fsm)
	await create_timer(1.8).timeout
	var es: EndScreen = (ov._hud as BattleHUD).end_screen
	chk("the clear: its card, the week claimed", es.title_lbl.text.begins_with("BOSS RUSH CLEARED") and BossRushRun.is_claimed("NORMAL") and _texts(es.btn_box).contains("AGAIN"))
	chk("... the first clear named", es.note_lbl != null and es.note_lbl.text == "First clear!" and es.loot != null)
	em.set("active_run", false)
	bs.queue_free()
	for i: int in 3: await process_frame


## A Cursed Rush: the call names its Curses, the hero's icons tell them; the longest title stays inside the card, which clears the calls.
func test_cursed_words() -> void:
	fresh_save()
	em.call("start_bossrush", "CURSED")
	var bs: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(bs)
	for i: int in 20: await process_frame
	var ov: ExpeditionOverlay = bs.find_children("*", "ExpeditionOverlay", true, false)[0] as ExpeditionOverlay
	var cs: Array[Dictionary] = (em.get("rush") as BossRushRun).curses
	var rows: Array[Dictionary] = StatusBook.hero(ov._fsm)
	chk("each Curse has its icon and its words under the hero's HP bar", cs.size() == 3 and cs.all(func(c: Dictionary) -> bool: return rows.any(func(it: Dictionary) -> bool: return str(it["kind"]) == str(c["id"]) and not bool(it["good"]) and not str(it["desc"]).is_empty())))
	var calls: Array = ov.get_children().filter(func(c: Node) -> bool: return c.has_meta(&"toast"))
	chk("one call, three lines at most", calls.size() == 1 and _texts(calls[0] as Node).strip_edges().split("\n").size() <= 3)
	var hud: BattleHUD = ov._hud as BattleHUD
	var help: Rect2 = (hud.find_child("PerfectHelp", true, false) as Control).get_global_rect(); var scroll: Rect2 = (ov._rules_btn.get_node("Face") as Control).get_global_rect()
	chk("the scroll button stands beside the Perfect bar's ?, its red dot lit (%s, %s, %s)" % [help, scroll, ov._rules_btn._dot.visible], ov._rules_btn.is_visible_in_tree() and scroll.size == help.size and is_equal_approx(scroll.position.y, help.position.y) and is_equal_approx(scroll.position.x - help.end.x, PerfectChainBar.SIGN_GAP) and ov._rules_btn._dot.visible)
	ov._rules_btn.pressed.emit()
	var sheet: RunSheet = hud.get_node_or_null("RunSheet") as RunSheet
	chk("it opens the rules, the fight waits", sheet != null and paused)
	chk("... every Curse by name", sheet != null and cs.all(func(c: Dictionary) -> bool: return _texts(sheet).contains(str(c["name"]))))
	root.propagate_notification(Node.NOTIFICATION_APPLICATION_PAUSED)
	chk("leaving the app while reading keeps the sheet, no pause menu on it", paused and hud.get_node_or_null("RunSheet") == sheet and not (hud.find_child("PauseMenu", true, false) as PauseMenu)._overlay.visible)
	(hud.find_child("PauseMenu", true, false) as PauseMenu)._back()
	chk("Back closes it and the fight goes on, no pause menu", hud.get_node_or_null("RunSheet") == null and not paused and not (hud.find_child("PauseMenu", true, false) as PauseMenu)._overlay.visible)
	ov.refresh_strip()
	chk("the rules were read: the dot is out", not ov._rules_btn._dot.visible)
	ov._rules_btn._key = ""; ov._rules_btn._read = "other rules"; ov.refresh_strip()
	chk("... and lit again when they change", ov._rules_btn._dot.visible)
	var bar: PerfectChainBar = hud.find_children("*", "PerfectChainBar", true, false)[0] as PerfectChainBar
	bar.show_count(0, false); var t0: String = bar._told
	bar.show_count(3, false); var t3: String = bar._told
	chk("the Perfect bar names its next reward (%s, %s)" % [t0, t3], t0.contains("20%") and t3.contains("+1 AP"))
	bar.tapped.emit()
	sheet = hud.get_node_or_null("RunSheet") as RunSheet
	chk("a tap on it explains the three rewards", sheet != null and ["3 in a row", "6 in a row", "9 in a row"].all(func(x: String) -> bool: return _texts(sheet).contains(x)))
	if sheet != null: (sheet.find_child("CloseBtn", true, false) as Button).pressed.emit()
	chk("CLOSE: the fight goes on", not paused)
	ov.open_board({"title": "WANDERING MERCHANT", "prop": "STALL", "tiles": [{"id": "x", "icon": "star", "big": "1", "sub": "HP"}], "main": {"text": "BUY"}, "leave": {"text": "MOVE ON", "act": Callable()}})
	chk("a board clears the call", ov.get_children().filter(func(c: Node) -> bool: return c.has_meta(&"toast")).is_empty())
	ov._board.dismiss()
	ov._sheet.open("TAKE A CURSE", [ModeCatalog.card(cs[0]), ModeCatalog.card(cs[1])] as Array[Dictionary], false, false, true, "BACK", func() -> void: pass)
	for i: int in 3: await process_frame
	var row: Rect2 = ov._sheet._row.get_global_rect(); var mid: float = ov.get_viewport_rect().size.x * 0.5
	var c0: Rect2 = (ov._sheet._row.get_child(0) as Control).get_global_rect(); var c1: Rect2 = (ov._sheet._row.get_child(1) as Control).get_global_rect()
	chk("two cards sit in the middle", absf(row.get_center().x - mid) < 2.0 and absf((c0.get_center().x + c1.get_center().x) * 0.5 - mid) < 12.0)
	em.set("active_run", false)
	bs.queue_free()
	for i: int in 3: await process_frame


## A fall ends the run: nothing paid, try again.
func test_fall() -> void:
	fresh_save()
	em.call("start_bossrush", "NORMAL")
	var bs: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(bs)
	for i: int in 20: await process_frame
	var ov: ExpeditionOverlay = bs.find_children("*", "ExpeditionOverlay", true, false)[0] as ExpeditionOverlay
	var gold0: int = int(sm.call("get_currency", "gold"))
	ov._fsm.player_hp = 0
	ov._fsm.change_state(BattleFSM.State.BATTLE_DEFEAT)
	await create_timer(0.6).timeout
	await create_timer(HeroStateFx.death_secs((ov._hud as BattleHUD).hero_actor) + 0.3).timeout   # the screen waits for his fall
	var es: EndScreen = (ov._hud as BattleHUD).end_screen
	chk("a fall: its card, nothing paid", es.title_lbl.text == "FALLEN AT BOSS 1/3" and int(sm.call("get_currency", "gold")) == gold0 and not BossRushRun.is_claimed("NORMAL"))
	(es.find_child("AgainBtn", true, false) as Button).pressed.emit()
	for i: int in 4: await process_frame
	chk("TRY AGAIN: a new run from the first boss", int(em.get("node_index")) == 0 and (em.get("rush") as BossRushRun).hits == 0 and not es.is_visible_in_tree())
	em.set("active_run", false)
	bs.queue_free()
	for i: int in 3: await process_frame


func _texts(n: Node) -> String:
	var t: String = ""
	for l: Node in n.find_children("*", "Label", true, false): t += (l as Label).text + "\n"
	for b: Node in n.find_children("*", "Button", true, false): t += (b as Button).text + "\n"
	return t


## The next fight begins once the fallen enemy is gone.
func _next_fight(f: BattleFSM) -> void:
	for i: int in range(50):
		if f.current_state != BattleFSM.State.BATTLE_VICTORY: break
		await create_timer(0.1).timeout
	await process_frame; await process_frame   # the old marks on his card go with the frame
