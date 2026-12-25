extends SceneTree
## Headless tests for the Cursed Expedition (17.3): CursedRun (who may play it, picks, the extra loot, the stage marks and their
## gems), ExpeditionManager's Cursed stage run, the victory rewards and their commit, the battle lines, the Home tab and the
## Curse sheet.
##   godot --headless --path . -s tests/test_cursed.gd        (prints CURSEDTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var sm: Node
var dm: Node
var em: Node


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


## A save that cleared 1-1 .. 1-N (1-10 opens the mode).
func fresh_save(up_to: int = 10) -> void:
	sm.reset_save()
	for i: int in range(1, up_to + 1): sm.data["progression"]["clearedStages"]["1:%d" % i] = true


func _initialize() -> void:
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager"); dm = root.get_node("DataManager"); em = root.get_node("ExpeditionManager")
	sm.save_path = "user://test_cursed_tmp.dat"
	test_rules(); test_marks(); test_run(); test_rewards(); test_lines(); await test_home(); await test_picker()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_cursed_tmp.dat"))
	print("CURSEDTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_rules() -> void:
	fresh_save(9)
	chk("the mode is shut before 1-10", not ModeCatalog.is_open("CURSED") and not CursedRun.available(1, 3))
	fresh_save(10)
	chk("open after 1-10 on a cleared stage", CursedRun.available(1, 3) and CursedRun.available(1, 10))
	chk("... not on a stage never cleared", not CursedRun.available(2, 1))
	chk("up to 3 Curses, full mark 3", CursedRun.max_curses() == 3 and CursedRun.full_mark() == 3)
	var p: Array[Dictionary] = CursedRun.picks(["cu_wrath", "nope", "cu_wrath", "cu_iron_hide", "cu_hastened", "cu_void"])
	chk("picks drop unknown ids and repeats, and stop at 3", p.size() == 3 and str(p[0]["id"]) == "cu_wrath" and str(p[2]["id"]) == "cu_hastened")
	chk("each pick is a CURSE effect", str(p[0].get("source", "")) == "CURSE")
	chk("a picked mutator Curse carries its rule", CursedRun.picks(["cu_burning_floor"])[0].has("hazard"))
	chk("the extra loot sums the picks (20+15+25 = 60%)", is_equal_approx(CursedRun.reward_pct(p), 0.6))
	CursedRun.remember(["cu_void", "bogus", "cu_wrath"])
	chk("the last pick is remembered, unknown ids dropped", Array(CursedRun.last_pick()) == ["cu_void", "cu_wrath"])


func test_marks() -> void:
	fresh_save(10)
	var s13: Dictionary = dm.call("get_stage", 1, 3)
	chk("no mark yet", CursedRun.mark(1, 3) == 0)
	chk("fewer than 3 Curses pay no mark gems", CursedRun.mark_gems(s13, 2) == 0)
	var fc13: float = float((s13["rewards"] as Dictionary)["firstClearGems"]) * float(CursedRun.cfg()["fullMarkGemsMult"])
	chk("3 Curses pay the stage's first-clear gems (x fullMarkGemsMult), through the modes' payout multiplier", CursedRun.mark_gems(s13, 3) == ModePay.amount("gems", fc13) and CursedRun.mark_gems(s13, 3) > 0)
	chk("record: a new best", CursedRun.record("1:3", 2) and CursedRun.mark(1, 3) == 2)
	chk("record: a lower count changes nothing", not CursedRun.record("1:3", 1) and CursedRun.mark(1, 3) == 2)
	chk("record: 3 is the full mark", CursedRun.record("1:3", 3) and CursedRun.mark(1, 3) == 3)
	chk("the full mark pays once", CursedRun.mark_gems(s13, 3) == 0)


func test_run() -> void:
	fresh_save(10)
	em.call("start_stage_expedition", 1, 3, ["cu_wrath", "cu_iron_hide", "cu_hastened"])
	var bl: Dictionary = em.get("bonus_loot")
	chk("a Cursed stage run holds its 3 Curses", (em.get("curses") as Array).size() == 3 and str(em.get("mode")) == "STAGE")
	chk("the bag knows the extra, the count and the mark gems", is_equal_approx(float(bl.get("cursePct", 0)), 0.6) and int(bl.get("curseCount", 0)) == 3 and int(bl.get("markGems", 0)) == CursedRun.mark_gems(dm.call("get_stage", 1, 3), 3))
	var fx: RunEffects = em.call("run_effects")
	chk("the fight gets the Curses (ATK x1.2)", is_equal_approx(fx.enemy_atk_mult(), 1.2))
	chk("... and the HP rule (x1.25)", is_equal_approx(fx.product("enemyHpMult"), 1.25))
	em.call("record_battle_clear", 300, 3, {})
	var r: Dictionary = (dm.call("get_stage", 1, 3) as Dictionary).get("rewards", {})
	var share: float = 1.0 / float(em.call("battle_node_count"))
	chk("the bag grows by the Curses' extra", int((em.call("bag_totals") as Dictionary).get("gold", 0)) == roundi(float(r["gold"]) * share * 1.6))
	em.call("start_stage_expedition", 2, 1, ["cu_wrath"])
	chk("a stage never cleared ignores the Curses", (em.get("curses") as Array).is_empty() and not (em.get("bonus_loot") as Dictionary).has("cursePct"))
	em.call("start_stage_expedition", 1, 3)
	chk("a plain run of a cleared stage has none", (em.get("curses") as Array).is_empty())
	em.call("start_stage_expedition", 1, 3, ["cu_wrath"])
	em.call("start_abyss", 3)
	chk("the Abyss drops the stage's Curses", (em.get("curses") as Array).is_empty())


func test_rewards() -> void:
	fresh_save(10)
	var s13: Dictionary = dm.call("get_stage", 1, 3)
	var cleared: Dictionary = sm.data["progression"]["clearedStages"]
	var plain: Dictionary = CombatFormula.compute_victory_rewards(s13, cleared, false, {})
	var bonus: Dictionary = {"gold": 40, "upgradeStones": 4, "cursePct": 0.6, "curseCount": 3, "markGems": 35}
	var cur: Dictionary = CombatFormula.compute_victory_rewards(s13, cleared, false, bonus)
	var g13: int = int((s13["rewards"] as Dictionary)["gold"])   # the stage gold is data (the economy sim retunes it)
	var st13: int = int((s13["rewards"] as Dictionary)["upgradeStones"])
	chk("gold: (stage gold + 40) x 1.6", int(cur["gold"]) == roundi(float(g13 + 40) * 1.6))
	chk("stones: (stage stones + 4) x 1.6", int(cur["upgradeStones"]) == roundi(float(st13 + 4) * 1.6))
	chk("Hell Ember grows too", int(cur["hellEmber"]) == roundi(float(plain["hellEmber"]) * 1.6))
	chk("gems: the mark gems join (stage gems 0)", int(cur["gems"]) == int(plain["gems"]) + 35)
	var dbl: Dictionary = CombatFormula.compute_victory_rewards(s13, cleared, true, bonus)
	chk("x2 loot doubles the cursed gold, not the mark gems", int(dbl["gold"]) == roundi(float(g13 + 40) * 1.6) * 2 and int(dbl["gems"]) == int(plain["gems"]) * 2 + 35)
	var gems0: int = int(sm.call("get_currency", "gems"))
	var rew: Dictionary = CombatFormula.commit_victory_to_save(sm, s13, false, bonus)
	chk("commit pays the mark gems", int(sm.call("get_currency", "gems")) == gems0 + int(rew["gems"]) and int(rew["gems"]) >= 35)
	chk("commit records the mark", bool(rew.get("newCurseMark", false)) and CursedRun.mark(1, 3) == 3)
	chk("a plain clear records nothing", not CombatFormula.commit_victory_to_save(sm, s13, false, {}).has("newCurseMark"))


func test_lines() -> void:
	fresh_save(10)
	em.call("start_stage_expedition", 1, 3, ["cu_wrath", "cu_hastened"])
	chk("the strip tags the run", CursedOverlay.strip_tag(em) == "  •  [CURSED x2 +45%]")
	chk("... and reads in the node text", ExpeditionModalBuilder.format_strip_text(em).ends_with("[CURSED x2 +45%]"))
	chk("the victory card names the extra", CursedOverlay.victory_lines(em.get("bonus_loot")).contains("Cursed x2: +45%"))
	chk("the mark line shows with mark gems", CursedOverlay.victory_lines({"curseCount": 3, "cursePct": 0.6, "markGems": 35}).contains("FIRST CLEAR WITH 3 CURSES: +35 Gems"))
	chk("no lines outside a Cursed run", CursedOverlay.victory_lines({}) == "")
	em.call("start_stage_expedition", 1, 3)
	chk("no strip tag on a plain run", CursedOverlay.strip_tag(em) == "")


func test_home() -> void:
	fresh_save(10)
	CursedRun.record("1:3", 2)
	var hv := HomeStageView.new()
	hv.size = Vector2(1080, 1500)
	root.add_child(hv)
	await process_frame
	var play: Button = hv.get_node("PlayBtn")
	var cursed: Button = hv.get_node("CursedBtn")
	var banner: Control = hv.get("_banner")
	hv.set_stage("1-11 Nowhere", false, "NONE", 0, false)
	var play_at: Rect2 = play.get_rect()
	chk("no CURSED button on a stage not cleared: PLAY is as wide as the card lets it", not cursed.visible and play.position.x + play.size.x > hv.size.x - 60.0)
	hv.set_stage("1-3 Bone Yard", false, "NONE", CursedRun.mark(1, 3), CursedRun.available(1, 3))
	chk("the CURSED button shows on a cleared stage beside PLAY, which makes room", cursed.visible and play.position == play_at.position and play.position.x + play.size.x < cursed.position.x
		and is_equal_approx(cursed.position.y, play.position.y) and is_equal_approx(cursed.position.x + cursed.size.x, play_at.end.x))
	chk("... under the stage", banner.position.y + banner.size.y <= cursed.position.y)
	var tags: HBoxContainer = hv.get("_tags")
	var txt: String = ""
	for c: Node in tags.get_children(): if c is Label: txt += (c as Label).text
	chk("the banner shows the mark (CURSED x2)", txt.contains("CURSED x2"))
	hv.queue_free()


func test_picker() -> void:
	fresh_save(10)
	CursedRun.remember(["cu_void"])
	var pick := CursedPicker.new()
	root.add_child(pick)
	pick.open_for(1, 3)
	await process_frame
	chk("the sheet opens with the last pick", Array(pick.picked) == ["cu_void"])
	chk("it lists every Curse", pick._list.get_child_count() == ModeCatalog.curses().size())
	var got: Array = []
	pick.started.connect(func(ids: Array) -> void: got.append_array(ids))   # a lambda captures by value: fill, never reassign
	for id: String in ["cu_wrath", "cu_iron_hide", "cu_hastened"]:
		await process_frame
		(pick._list.get_node("Curse_" + id) as Button).pressed.emit()
	await process_frame
	chk("at most 3: the 4th tap is refused", pick.picked.size() == 3 and not pick.picked.has("cu_hastened"))
	chk("the other rows are shut at 3", (pick._list.get_node("Curse_cu_hastened") as Button).disabled)
	chk("START shows the total (25+20+15)", pick._start.text == "START  +60% LOOT" and not pick._start.disabled)
	(pick._list.get_node("Curse_cu_void") as Button).pressed.emit()
	await process_frame
	chk("a tap drops a Curse", not pick.picked.has("cu_void") and pick.picked.size() == 2)
	pick._start.pressed.emit()
	chk("START hands over the pick", got == ["cu_wrath", "cu_iron_hide"])
	for id: String in pick.picked.duplicate(): (pick._list.get_node("Curse_" + id) as Button).pressed.emit(); await process_frame
	chk("no Curse: START is shut", pick._start.disabled and pick._start.text == "PICK A CURSE")
	pick.queue_free()
