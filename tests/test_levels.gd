extends SceneTree
## Headless tests for hero levels (data/hero_levels.json, HeroLevels, StatsDialog, ExpCard): the curve, points, reset, gifts, an old save, a won fight, the screen.
##   godot --headless --path . -s tests/test_levels.gd        (prints LEVELTEST pass=N fail=M)
const ALDRIC: String = "hero_aldric_veyr"
const SAMURAI: String = "hero_hellfire_samurai"
var ok: int = 0
var bad: int = 0
var sm: Node


func chk(what: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", what)


func _wait(n: int) -> void:
	for i: int in range(n): await process_frame


func gold() -> int: return int(sm.call("get_currency", "gold"))


func _initialize() -> void:
	await process_frame
	sm = root.get_node("SaveManager")
	sm.save_path = "user://test_levels.dat"
	sm.reset_save()
	_curve()
	_points()
	_gifts()
	_old_save()
	await _fight()
	await _screen()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("LEVELTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _curve() -> void:
	chk("a new hero is level 1 with no point", HeroLevels.level(ALDRIC) == 1 and HeroLevels.free_points(ALDRIC) == 0 and not HeroLevels.gift_waits(ALDRIC))
	for l: int in range(1, 31): chk("level %d starts at its experience" % l, HeroLevels.level_of(HeroLevels.xp_at(l)) == l and (l == 1 or HeroLevels.level_of(HeroLevels.xp_at(l) - 1) == l - 1))
	chk("the last level is 30", HeroLevels.max_level() == 30 and HeroLevels.level_of(99999999) == 30)
	chk("a boss pays more than an elite, an elite more than a normal enemy", HeroLevels.fight_xp("BOSS", 1) > HeroLevels.fight_xp("ELITE", 1) and HeroLevels.fight_xp("ELITE", 1) > HeroLevels.fight_xp("NORMAL", 1))
	chk("a later stage pays more", HeroLevels.fight_xp("BOSS", 20) > HeroLevels.fight_xp("BOSS", 1))
	var got: Dictionary = HeroLevels.grant(ALDRIC, HeroLevels.xp_at(4) + 5)
	chk("experience lifts the level", int(got["gain"]) == HeroLevels.xp_at(4) + 5 and HeroLevels.level(ALDRIC) == 4 and HeroLevels.free_points(ALDRIC) == 3)
	chk("the bar shows the way to the next level", HeroLevels.progress(ALDRIC) == {"level": 4, "have": 5, "need": HeroLevels.need(4)})
	chk("each hero has a level of his own", HeroLevels.level(SAMURAI) == 1)


func _points() -> void:
	var dm: Node = root.get_node("DataManager"); var im: Node = root.get_node("InventoryManager")
	var before: Dictionary = CombatFormula.load_hero_combat_stats(dm, im, ALDRIC)["stats"]
	chk("no more points than he has", not HeroLevels.spend(ALDRIC, {"attack": 4}) and not HeroLevels.spend(ALDRIC, {"attack": 5, "maxHp": -2}) and not HeroLevels.spend(ALDRIC, {"startAp": 1}) and HeroLevels.free_points(ALDRIC) == 3)
	chk("three points are placed", HeroLevels.spend(ALDRIC, {"attack": 1, "maxHp": 1, "critRate": 1}) and HeroLevels.free_points(ALDRIC) == 0)
	var after: Dictionary = CombatFormula.load_hero_combat_stats(dm, im, ALDRIC)["stats"]
	chk("each raises its stat, the rest stays", int(after["attack"]) > int(before["attack"]) and int(after["maxHp"]) > int(before["maxHp"]) and float(after["critRate"]) > float(before["critRate"]) and int(after["defense"]) == int(before["defense"]))
	chk("the points are saved", sm.call("load_game") and int(HeroLevels.spent(ALDRIC)["attack"]) == 1 and HeroLevels.level(ALDRIC) == 4)
	var base: Dictionary = {"maxHp": 1000, "attack": 100, "defense": 100, "critRate": 0.99, "critDamage": 1.6}
	var full: Dictionary = HeroLevels.apply(SAMURAI, base, {"critRate": 2})
	chk("a crit rate past 100% becomes crit damage", is_equal_approx(float(full["critRate"]), 1.0) and float(full["critDamage"]) > 1.6)
	for p: Variant in HeroLevels.point_kinds():
		for n: int in range(1, 30):
			var stat: String = str((p as Dictionary)["stat"])
			var low: Dictionary = {"maxHp": 450, "attack": 48, "defense": 22, "critRate": 0.1, "critDamage": 1.6}
			chk("point %d of %s is worth something" % [n, stat], float(HeroLevels.apply(SAMURAI, low, {stat: n})[stat]) > float(HeroLevels.apply(SAMURAI, low, {stat: n - 1})[stat]))
	var g: int = gold()
	chk("the first reset is free", HeroLevels.reset_cost(ALDRIC) == 0 and HeroLevels.reset(ALDRIC) and HeroLevels.free_points(ALDRIC) == 3 and gold() == g)
	chk("nothing to reset", not HeroLevels.can_reset(ALDRIC))
	HeroLevels.spend(ALDRIC, {"defense": 3})
	sm.data["currencies"]["gold"] = 0
	chk("the next one costs Gold he does not have", HeroLevels.reset_cost(ALDRIC) == 1000 and not HeroLevels.reset(ALDRIC) and HeroLevels.free_points(ALDRIC) == 0)
	sm.data["currencies"]["gold"] = 1500
	chk("paid, it gives the points back", HeroLevels.reset(ALDRIC) and gold() == 500 and HeroLevels.free_points(ALDRIC) == 3)


func _gifts() -> void:
	var first: Dictionary = HeroLevels.gifts()[0] as Dictionary
	chk("no gift before its level", HeroLevels.take_gifts(ALDRIC).is_empty())
	HeroLevels.grant(ALDRIC, 99999999)
	chk("the experience stops at the last level", HeroLevels.level(ALDRIC) == 30 and int(HeroLevels.grant(ALDRIC, 100)["gain"]) == 0 and HeroLevels.free_points(ALDRIC) == 29)
	var g: int = gold()
	chk("a gift is paid once", ArchiveBook.has_waiting("HEROES") and int(ArchiveBook.claim("HEROES", ALDRIC)["gold"]) >= 11500 and gold() >= g + 11500 and not HeroLevels.gift_waits(ALDRIC) and HeroLevels.take_gifts(ALDRIC).is_empty())
	sm.call("load_game")
	chk("and stays paid after a load", HeroLevels.is_paid(ALDRIC, first))


func _old_save() -> void:
	sm.reset_save()
	(sm.data["roster"] as Dictionary).erase("levels")
	(sm.data["archive"] as Dictionary)["wins"] = {ALDRIC: 40}
	var credit: int = 40 * int(HeroLevels.cfg()["creditXp"])
	chk("an old save is credited for the wins on record", HeroLevels.level(ALDRIC) == HeroLevels.level_of(credit) and HeroLevels.level(ALDRIC) > 1)
	HeroLevels.grant(ALDRIC, 10)
	(sm.data["archive"] as Dictionary)["wins"][ALDRIC] = 500
	chk("only once", int(HeroLevels.grant(ALDRIC, 0)["to"]) == credit + 10)


func _fight() -> void:
	sm.reset_save()
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 1)
	var host := Control.new()
	root.add_child(host)
	HeroLevels.begin_run()
	HeroLevels.win(em, ALDRIC)
	chk("a won fight pays the hero", int(HeroLevels.progress(ALDRIC)["have"]) == HeroLevels.fight_xp("NORMAL", 1))
	HeroLevels.win(em, ALDRIC)
	host.visible = false
	ExpCard.show_on(host)
	await _wait(3)
	var card: ExpCard = host.get_node_or_null("ExpCard") as ExpCard
	chk("the end of the run shows the sum of its fights", card != null and int((card.get("_run") as Dictionary)["gain"]) == 2 * HeroLevels.fight_xp("NORMAL", 1))
	chk("it waits for the result card", card.modulate.a == 0.0)
	host.visible = true
	await create_timer(2.5).timeout
	chk("then plays to the end", card.modulate.a == 1.0 and int(HeroLevels.progress(ALDRIC)["have"]) == int((card.get("_bar") as LevelBar).bar.value))
	host.visible = false
	await _wait(2)
	chk("and goes with the result card", host.get_node_or_null("ExpCard") == null)
	host.visible = true
	ExpCard.show_on(host)
	chk("shown once a run, nothing earned shows nothing", host.get_node_or_null("ExpCard") == null)
	sm.reset_save(); HeroLevels.win(em, ALDRIC)
	(em.get("nodes") as Array)[0]["enemyId"] = "trap_gauntlet"
	HeroLevels.win(em, ALDRIC)
	chk("a trap pays nothing", int(HeroLevels.progress(ALDRIC)["have"]) == HeroLevels.fight_xp("NORMAL", 1))
	for m: String in ["ABYSS", "SURVIVAL", "BOUNTY", "TRIAL", "TREASURE", "BOSSRUSH"]:
		em.set("mode", m)
		chk("%s has a place on the scale" % m, HeroLevels.position_of(em) >= 1 and HeroLevels.position_of(em) <= 20)
	em.set("mode", "STAGE"); em.set("active_run", false)
	host.queue_free()
	await _wait(2)


func _screen() -> void:
	sm.reset_save()
	HeroLevels.grant(ALDRIC, HeroLevels.xp_at(5))
	var home: MainHome = load("res://scenes/home/MainHome.tscn").instantiate() as MainHome
	root.add_child(home)
	current_scene = home
	await _wait(5)
	home.switch_tab("HERO")
	await _wait(8)
	var tab: HeroGearTab = home.hero_tab_host.get_child(0) as HeroGearTab
	chk("the STATS button has its dot", (tab.get("_stage") as HeroStage).stats_btn.dot.visible)
	tab.call("_on_stats_pressed")
	await _wait(5)
	var d: StatsDialog = GearInfo.popup_host(tab).find_children("*", "StatsDialog", true, false).back() as StatsDialog
	var plus: Button = d.find_child("Plus_attack", true, false) as Button
	var confirm: Button = d.find_child("ConfirmBtn", true, false) as Button
	chk("nothing to confirm yet", confirm.disabled and not plus.disabled)
	for i: int in range(4):
		plus.button_down.emit(); plus.button_up.emit()
	chk("four points set aside, none left", plus.disabled and not confirm.disabled and HeroLevels.free_points(ALDRIC) == 4)
	(d.find_child("Minus_attack", true, false) as Button).button_down.emit()
	(d.find_child("Minus_attack", true, false) as Button).button_up.emit()
	chk("one taken back", not plus.disabled and (d.find_child("Next_attack", true, false) as Label).visible)
	confirm.pressed.emit()
	chk("confirmed", int(HeroLevels.spent(ALDRIC).get("attack", 0)) == 3 and HeroLevels.free_points(ALDRIC) == 1 and confirm.disabled)
	var g: int = gold()
	chk("the gifts are not on this screen", d.find_child("Gift_5", true, false) == null and gold() == g)
	plus.button_down.emit(); plus.button_up.emit()
	d.close()
	await _wait(3)
	chk("closing lets go of what was not confirmed", HeroLevels.free_points(ALDRIC) == 1)
	var page := ArchiveEntry.new()
	home.add_child(page)
	page.open_for("HEROES", ALDRIC)
	await _wait(3)
	chk("the hero's page has the six gifts", page.find_child("Gift_5", true, false) != null and page.find_child("Gift_30", true, false) != null and not page.claim_btn.disabled)
	page.claim_btn.pressed.emit()
	chk("CLAIM takes the level 5 gift too", gold() >= g + 500 and not HeroLevels.gift_waits(ALDRIC) and page.claim_btn.disabled)
	home.queue_free()
	await _wait(3)
