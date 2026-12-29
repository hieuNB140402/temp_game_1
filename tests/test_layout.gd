extends SceneTree
## Layout test: every screen at six aspect ratios, with and without a simulated notch, each in a SubViewport of that
## size. tests/layout/LayoutCheck.gd lists what it checks (safe area, touch size, overflow, clipped text, overlap).
##   godot --headless --path . -s tests/test_layout.gd            (exit 1 on any failure)
## ASPECT=<one of ASPECTS> checks that shape only: six runs side by side are the whole test.

const LayoutCheck = preload("res://tests/layout/LayoutCheck.gd")
const ASPECTS: Dictionary = {"1:1": Vector2(1920, 1920), "4:3": Vector2(1440, 1920), "16:9": Vector2(1080, 1920),
		"19.5:9": Vector2(1080, 2340), "20:9": Vector2(1080, 2400), "21:9": Vector2(1080, 2520)}
const INSETS: Dictionary = {"no notch": [0.0, 0.0], "notch": [132.0, 66.0]}
const POPUPS: Dictionary = {"daily": "DailyLoginPopup", "quests": "QuestsPopup", "afk": "AFKChestPopup",
		"ads": "AdRewardsPopup"}

var fails: PackedStringArray = []
var checked: int = 0


func _initialize() -> void:
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.set("save_path", "user://test_layout_tmp.dat")
	sm.call("reset_save")
	Loc.apply_env()   # BLADE_LANG=vi: the same states with Vietnamese text (longer words)
	(sm.get("data") as Dictionary)["roster"]["selectedHeroId"] = "hero_aldric_veyr"
	await _self_check()
	var sa: Node = root.get_node("SafeArea")
	for ins: String in INSETS:
		var v: Array = INSETS[ins]
		sa.call("simulate", float(v[0]), float(v[1]), 0.0, 0.0)
		for asp: String in ASPECTS:
			if OS.has_environment("ASPECT") and asp != OS.get_environment("ASPECT"): continue
			var vp: Vector2 = ASPECTS[asp]
			var safe: Rect2 = sa.call("content_rect", vp) as Rect2
			await _home("%s %s" % [asp, ins], vp, safe)
			await _battle("%s %s" % [asp, ins], vp, safe, true)
			await _battle("%s %s" % [asp, ins], vp, safe, false)
			await _treasure_map("%s %s" % [asp, ins], vp, safe)
			await _survival_field("%s %s" % [asp, ins], vp, safe)
	sa.call("clear_simulation")
	sm.set("save_path", "user://save.dat")
	await _wait(10)
	var stray: int = int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))   # made for a screen, then neither shown nor freed
	if stray > 0:
		Node.print_orphan_nodes()
		fails.append("%d nodes left outside the tree by the screens" % stray)
	var uniq: Dictionary = {}
	for f: String in fails:
		uniq[f] = true
	for f: String in uniq:
		print("FAIL ", f)
	print("layout: %d screen states checked, %d failures" % [checked, uniq.size()])
	quit(1 if not uniq.is_empty() else 0)


## The checks must catch what they are for: a button in the notch that is also too small.
func _self_check() -> void:
	var sv: SubViewport = _host(Vector2(1080, 1920))
	var b := Button.new()
	b.position = Vector2(100, 10)
	b.size = Vector2(200, 60)
	sv.add_child(b)
	await _wait(2)
	var got: String = "\n".join(LayoutCheck.run(b, Rect2(0, 132, 1080, 1722), "self-check"))
	if not got.contains("outside_safe") or not got.contains("small_target"):
		fails.append("self-check: LayoutCheck missed a button in the notch or a small one: " + got)
	sv.queue_free()


func _host(vp: Vector2) -> SubViewport:
	var sv := SubViewport.new()
	sv.size = Vector2i(vp)
	sv.disable_3d = true
	root.add_child(sv)
	return sv


func _wait(n: int) -> void:
	for i: int in range(n):
		await process_frame


func _check(scope: Node, safe: Rect2, where: String) -> void:
	checked += 1
	fails.append_array(LayoutCheck.run(scope, safe, where))


func _home(tag: String, vp: Vector2, safe: Rect2) -> void:
	var sv: SubViewport = _host(vp)
	var sc: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	sv.add_child(sc)
	await _wait(30)
	for t: String in ["HOME", "SHOP", "HERO", "MODES", "ARCHIVE"]:
		sc.call("switch_tab", t)
		await _wait(12)
		_check(sc, safe, "%s home/%s" % [tag, t])
	await _shop_states(tag, sc, safe)
	await _hero_states(tag, sc, safe)
	await _archive_states(tag, sc, safe)
	sc.call("switch_tab", "HOME")
	await _wait(6)
	for m: String in ["SettingsModal"]:
		var modal: Control = sc.get_node(m)
		HomeModals.open(modal)
		await _wait(15)
		_check(modal, safe, "%s %s" % [tag, m])
		var lang: DropPick = modal.find_child("LanguageRow", true, false) as DropPick
		lang.toggle()
		await _wait(6)
		_check(lang.list, safe, "%s %s, the languages" % [tag, m])
		lang.toggle()
		HomeModals.close(modal)
		await _wait(15)
	for k: String in POPUPS:
		sc.call("_open_popup", k, "res://scenes/home/%s.tscn" % POPUPS[k])
		await _wait(15)
		var pop: Control = (sc.get("_popups") as Dictionary)[k]
		_check(pop, safe, "%s popup/%s" % [tag, k])
		pop.visible = false
	for cur: String in ["gold", "gems"]:   # the watch-an-ad dialog behind a "+" of the top bar
		sc.call("_open_boost", cur)
		await _wait(15)
		var boost: Control = (sc.get("_popups") as Dictionary)["boost"]
		_check(boost, safe, "%s boost/%s" % [tag, cur])
		boost.visible = false
	for left: int in [0, 3, 5]:   # the board of the Torches: none, some, all
		Torches.store()["left"] = left
		for trial_of: String in ["", "hero_althea_cineris"]:   # the hero trial: the offer, then his time, CHOOSE and UNLOCK
			if not trial_of.is_empty():
				var mine: String = str(root.get_node("SaveManager").get("data")["roster"]["selectedHeroId"])
				HeroTrial.start(trial_of); HeroUnlock.select(mine)
			(sc.get("home_view") as HomeStageView).trial.pressed.emit()
			for i: int in range(3): await process_frame
			var tb: HeroTrialBoard = (sc.get("popup_host") as Control).get_node("HeroTrialBoard") as HeroTrialBoard
			_check(tb, safe, "%s hero trial %s" % [tag, trial_of])
			tb.visible = false
		root.get_node("SaveManager").get("data")["roster"]["heroTrial"] = {"heroId": "", "expiresAt": 0}
		var torches: TorchBoard = TorchBoard.open_on(sc.get("popup_host") as Control)
		await _wait(15)
		_check(torches, safe, "%s torches/%d" % [tag, left])
		torches.visible = false
	sc.call("_open_skill_tree")
	await _wait(15)
	var host: Node = sc.get("popup_host")
	_check(host.get_child(host.get_child_count() - 1), safe, "%s skill tree" % tag)
	host.get_child(host.get_child_count() - 1).queue_free()   # the skill tree closes before Home is checked again
	var prog: Dictionary = root.get_node("SaveManager").get("data")["progression"]   # a cleared stage: the CURSED tab under the banner, the skulls, the Curse sheet
	for i: int in range(1, 11): prog["clearedStages"]["1:%d" % i] = true
	prog["selectedChapter"] = 1; prog["selectedStage"] = 9
	CursedRun.record("1:9", 3)
	sc.call("_refresh_hero_and_stage")
	await _wait(6)
	_check(sc, safe, "%s home/CURSED" % tag)
	sc.call("_open_cursed_picker")
	await _wait(15)
	_check(host.get_child(host.get_child_count() - 1), safe, "%s cursed sheet" % tag)
	host.get_child(host.get_child_count() - 1).queue_free()
	sc.call("switch_tab", "MODES")   # Treasure Hunt's vault sheet (1-10 cleared: two tiers open, one locked)
	await _wait(8)
	var modes: ModesTab = sc.find_children("*", "ModesTab", true, false)[0] as ModesTab
	modes.call("_on_treasure")
	await _wait(15)
	var sheets: Array[Node] = sc.find_children("*", "TreasureSheet", true, false)
	if sheets.is_empty(): fails.append("%s treasure sheet did not open" % tag)
	else: _check(sheets[0], safe, "%s treasure sheet" % tag); sheets[0].queue_free()
	modes.call("open_bounty")   # Bounty Hunt's board (three posters)
	await _wait(15)
	var boards: Array[Node] = sc.find_children("*", "BountySheet", true, false)
	if boards.is_empty(): fails.append("%s bounty board did not open" % tag)
	else: _check(boards[0], safe, "%s bounty board" % tag); boards[0].queue_free()
	for i: int in range(1, 6): prog["clearedStages"]["2:%d" % i] = true   # Boss Rush's board: 2-5 cleared, three variants still locked
	modes.refresh()
	modes.call("open_bossrush")
	await _wait(15)
	var rushes: Array[Node] = sc.find_children("*", "BossRushSheet", true, false)
	if rushes.is_empty(): fails.append("%s boss rush board did not open" % tag)
	else: _check(rushes[0], safe, "%s boss rush board" % tag); rushes[0].queue_free()
	modes.call("open_trial")
	await _wait(15)
	var towers: Array[Node] = sc.find_children("*", "TrialSheet", true, false)
	if towers.is_empty(): fails.append("%s trial tower did not open" % tag)
	else: _check(towers[0], safe, "%s trial tower" % tag); towers[0].queue_free()
	prog["clearedStages"] = {}; prog["selectedStage"] = 1; CursedRun.store()["marks"] = {}
	sv.queue_free()
	await _wait(2)


## The Shop's page (one scroll of two parts) at its top, middle and bottom, with the strip of a chest that did not open, a hero for sale, the A chest's free ad
## on its cooldown, the owner's ad offers and the weekly bonus half taken (Gold x3, Gems x3, one special key); short screens scroll, so each position is checked.
func _shop_states(tag: String, sc: Node, safe: Rect2) -> void:
	var sm: Node = root.get_node("SaveManager")
	var eco: Dictionary = root.get_node("DataManager").call("get_economy") as Dictionary
	var saved_offers: Variant = eco.get("dailyAdOffers")
	var saved_wallet: Dictionary = (sm.data["currencies"] as Dictionary).duplicate()
	eco["dailyAdOffers"] = [{"id": "ad_daily_gold", "currency": "gold", "amount": 350, "limitPerDay": 3}, {"id": "ad_daily_gems", "currency": "gems", "amount": 30, "limitPerDay": 3},
			{"id": "ad_daily_key", "currency": "goldenKeys", "amount": 1, "limitPerDay": 1}]
	for k: String in ["gold", "gems", "standardKeys", "goldenKeys"]:
		(sm.data["currencies"] as Dictionary)[k] = {"gold": 12000, "gems": 900, "standardKeys": 3, "goldenKeys": 2}[k]
	(sm.data["pityCounters"] as Dictionary)["box_golden"] = 17
	var now: int = int(sm.call("get_now_unix"))
	(sm.data["adMilestones"] as Dictionary)["boxAdHistory"] = {"box_standard": {"dayKey": str(sm.call("get_day_key", now)), "count": 1, "lastTs": now - 60}}
	var tiers: Array[Dictionary] = Economy.weekly_ad_tiers()   # the weekly bonus: the first tier taken, the second open, the rest shut
	(sm.data["adMilestones"] as Dictionary)["weeklyAdsWatched"] = int(tiers[1]["ads"]); (sm.data["adMilestones"] as Dictionary)["claimedWeeklyTiers"] = [int(tiers[0]["ads"])]
	sc.call("switch_tab", "SHOP")
	await _wait(8)
	var tab: ShopLootboxTab = (sc.get("shop_tab_host") as Control).get_child(0) as ShopLootboxTab
	tab.call("_open_box", "box_golden", "PRIMARY")
	var show: ChestShow = sc.find_child("ChestShow", true, false) as ChestShow
	show.skip()
	await _wait(4)
	_check(show, safe, "%s shop/one opening" % tag)
	show.close()
	Harvest.finish()   # the piece on its way to the bag is no button
	await _wait(8)
	for p: String in ["strip", "box_golden", "box_standard", "HEROES", "KEYS", "REWARDS"]:
		if p.begins_with("box"): tab.shrine.show_box(p)
		elif p == "strip": tab.shrine.stage.answer({"opened": false, "reason": "PAYMENT_FAILED"})
		else: tab.open_page(p)
		await _wait(4)
		var far: int = int(tab.scroll.get_v_scroll_bar().max_value) if tab.scroll.visible else 0
		for at: int in ([0, far] if far > tab.scroll.size.y else [0]):
			tab.scroll.scroll_vertical = at
			await _wait(3)
			_check(sc, safe, "%s shop/%s at %d" % [tag, p, at])
	tab.open_page("CHESTS")
	tab.call("_show_rates", "box_golden")
	await _wait(8)
	_check(sc.find_child("ChestRatesDialog", true, false) as Control, safe, "%s shop/drop rates" % tag)
	sc.find_child("ChestRatesDialog", true, false).free()
	(sm.data["currencies"] as Dictionary)["goldenKeys"] = 10
	tab.call("_open_ten", "box_golden", "PRIMARY")
	show = sc.find_child("ChestShow", true, false) as ChestShow
	show.skip()
	await _wait(4)
	_check(show, safe, "%s shop/ten openings" % tag)
	show.free()
	eco["dailyAdOffers"] = saved_offers
	sm.data["currencies"] = saved_wallet
	(sm.data["pityCounters"] as Dictionary)["box_golden"] = 0
	(sm.data["adMilestones"] as Dictionary)["boxAdHistory"] = {}
	(sm.data["adMilestones"] as Dictionary)["weeklyAdsWatched"] = 0; (sm.data["adMilestones"] as Dictionary)["claimedWeeklyTiers"] = []
	sm.data["inventory"] = []
	tab.refresh()
	await _wait(3)


## The Hero tab with a full bag (worn gear on both heroes, three merge-able copies, a Relic), its dialogs and screens, and a hero not yet unlocked.
func _hero_states(tag: String, sc: Node, safe: Rect2) -> void:
	var im: Node = root.get_node("InventoryManager")
	var sm: Node = root.get_node("SaveManager")
	var ids: Array[String] = []
	(sm.data["roster"] as Dictionary)["unlockedHeroes"] = ["hero_aldric_veyr", "hero_hellfire_samurai"]   # a new save has only Aldric open
	for t: Array in [["eq_katana_r", 1], ["eq_katana_r", 3], ["eq_katana_r", 1], ["eq_sword_ss", 7], ["eq_plate_s", 4],
			["eq_plate_ss", 2], ["eq_ruby_ring_r", 1], ["eq_bracelet_ss", 1], ["eq_soulstone_s", 3], ["eq_soulstone_ss", 6],
			["eq_spear_s", 9], ["eq_scroll_r", 1], ["eq_taiji_sr", 1], ["eq_pendant_s", 5], ["eq_katana_sss", 1], ["eq_soulstone_sss", 1]]:   # every rank, SSS (red) too
		ids.append(str((im.call("add_equipment_instance", t[0], t[1], false) as Dictionary)["instanceId"]))
	for k: int in [3, 4, 7, 9]:
		im.call("equip_item", ids[k])
	im.call("equip_item", ids[10])
	RelicVault.grant("rl_cursed_crown", false)
	(sm.data["progression"] as Dictionary)["clearedStages"]["1:10"] = true   # the first Relic slot opens
	sc.call("switch_tab", "HERO")
	await _wait(12)
	var tab: HeroGearTab = (sc.get("hero_tab_host") as Control).get_child(0) as HeroGearTab
	tab.refresh()
	await _wait(10)
	_check(sc, safe, "%s hero/full bag" % tag)
	tab.open_bag()
	await _wait(14)
	_check(tab.get("_drawer"), safe, "%s hero/the bag pulled out" % tag)
	tab.put_bag_away()
	var host: Node = sc.get("popup_host")
	var opens: Dictionary = {"item dialog": func() -> void: tab.call("_open_item", ids[1]), "worn item dialog": func() -> void: tab.call("_open_item", ids[3]),
			"stats dialog": func() -> void: tab.call("_on_stats_pressed"), "story dialog": func() -> void: tab.set("_viewed_hero_id", "hero_hellfire_samurai"); tab.call("_on_story_pressed"), "upgrade screen": func() -> void: tab.call("_open_upgrade", ids[3]),
			"merge screen": func() -> void: tab.call("_open_merge"),
			"quick merge": func() -> void:
				tab.call("_open_merge")
				var last: Node = GearInfo.popup_host(tab)
				(last.get_child(last.get_child_count() - 1) as MergeScreen)._on_merge_all(), "relic list": func() -> void: tab.call("open_relic_slot", 0)}
	for k: String in opens:
		(opens[k] as Callable).call()
		await _wait(15)
		if host.get_child_count() == 0:
			fails.append("%s hero/%s did not open" % [tag, k])
			continue
		var top: Node = host.get_child(host.get_child_count() - 1)
		_check(top.get("_board") if k == "quick merge" else top, safe, "%s hero/%s" % [tag, k])
		top.queue_free()
		await _wait(3)
	tab.call("_open_picker")
	await _wait(15)
	_check(tab.get("_picker"), safe, "%s hero/list" % tag)
	tab.go_back()
	tab.call("_open_upgrade", ids[3])
	(host.get_child(-1) as UpgradeScreen).call("_open_bag")
	await _wait(15)
	_check(host.get_child(-1).get("_drawer"), safe, "%s hero/upgrade screen, the whole bag" % tag)
	host.get_child(-1).queue_free()
	await _wait(3)
	(sm.data["roster"] as Dictionary)["unlockedHeroes"] = ["hero_aldric_veyr"]
	tab.refresh()
	tab.call("_open_picker")   # three heroes locked: UNLOCK and FREE TRIAL in their rows
	await _wait(12)
	_check(tab.get("_picker"), safe, "%s hero/list, locked heroes" % tag)
	tab.go_back()
	HeroUnlock.present(tab, "hero_valeria_veyr", tab.get_global_rect(), tab.refresh)   # a hero just bought, at the end of her entrance
	var bought: HeroUnlockShow = host.get_child(-1) as HeroUnlockShow
	bought.set("_hurry", true)
	for i: int in range(90): if bought.plate == null: await process_frame
	await _wait(40)
	_check(bought, safe, "%s hero/just bought" % tag)
	bought.continue_btn.pressed.emit()
	await _wait(3)
	tab.call("_activate_trial_hero", "hero_hellfire_samurai")
	await _wait(12)
	_check(sc, safe, "%s hero/on trial" % tag)
	tab.call("_open_picker")
	await _wait(12)
	_check(tab.get("_picker"), safe, "%s hero/list on trial" % tag)
	tab.go_back()
	(sm.data["roster"] as Dictionary)["heroTrial"] = {"heroId": "", "expiresAt": 0}
	(sm.data["roster"] as Dictionary)["unlockedHeroes"] = ["hero_aldric_veyr", "hero_hellfire_samurai"]
	tab.call("_on_hero_picked", "hero_hellfire_samurai")
	await _wait(6)
	sm.data["inventory"] = []
	sm.data["roster"]["worn"] = {}
	sm.data.erase("relics")
	(sm.data["progression"] as Dictionary)["clearedStages"].erase("1:10")
	tab.refresh()
	await _wait(4)


func _battle(tag: String, vp: Vector2, safe: Rect2, expedition: bool) -> void:
	if expedition:
		root.get_node("ExpeditionManager").call("start_stage_expedition", 1, 1)
	else:
		root.get_node("ExpeditionManager").set("active_run", false)
	var sv: SubViewport = _host(vp)
	var bs: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	sv.add_child(bs)
	await _wait(40)
	var hud: CanvasLayer = null
	var fsm: BattleFSM = null
	for n: Node in bs.find_children("*", "", true, false):
		if n is CanvasLayer and n.get_script() == preload("res://scenes/battle/BattleHUD.gd"):
			hud = n as CanvasLayer
		if n is BattleFSM:
			fsm = n as BattleFSM
	var kind: String = "expedition" if expedition else "single"
	if expedition:
		_check(hud, safe, "%s battle/%s decision" % [tag, kind])
		var strip: Control = hud.find_child("ExpeditionStrip", true, false) as Control   # between the cards and the banner
		for p: String in ["TopBars/HeroCard", "TopBars/EnemyCard", "StateBannerBg"]:
			if strip == null or not strip.visible or strip.get_global_rect().intersects(hud.get_node(p).get_global_rect()):
				fails.append("%s expedition strip missing or over %s" % [tag, p])
		var dec: Control = hud.get_node("BottomPanel/PlayerDecisionBox")
		var dfn: Control = hud.get_node("BottomPanel/DefenseButtons")
		dec.visible = false
		dfn.visible = true
		await _wait(4)
		_check(hud, safe, "%s battle/%s defense" % [tag, kind])
		dfn.visible = false
		dec.visible = true
		var pause: PauseMenu = hud.find_child("PauseMenu", true, false) as PauseMenu
		pause.open()
		await _wait(15)
		_check(pause, safe, "%s battle/pause" % tag)
		pause.close()
		await _wait(10)
		hud.get("_exp_overlay").call("_open_blessing_picker", "NORMAL", false)
		await create_timer(0.8).timeout   # the cards slide up (0.34 s): by time, as fast frames finish 45 of them sooner
		await _wait(2)
		_check(hud.get("_exp_overlay") as Node, safe, "%s battle/blessing" % tag)
	else:
		for st: int in [BattleFSM.State.BATTLE_VICTORY, BattleFSM.State.BATTLE_DEFEAT]:
			fsm.change_state(st)
			await _wait(40)
			_check(hud.get_node("ModalOverlay"), safe, "%s battle/%s" % [tag, BattleFSM.State.keys()[st]])
	sv.queue_free()
	await _wait(2)


## Treasure Hunt's map, laid over the battle screen below the expedition strip.
func _treasure_map(tag: String, vp: Vector2, safe: Rect2) -> void:
	var prog: Dictionary = root.get_node("SaveManager").get("data")["progression"]
	for i: int in range(1, 11): prog["clearedStages"]["1:%d" % i] = true
	root.get_node("ExpeditionManager").call("start_treasure", 2, 7)
	var sv: SubViewport = _host(vp)
	var bs: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	sv.add_child(bs)
	await _wait(40)
	var maps: Array[Node] = bs.find_children("*", "TreasureMap", true, false)
	if maps.is_empty() or not (maps[0] as Control).visible:
		fails.append("%s treasure map did not show" % tag)
	else:
		var m: TreasureMap = maps[0] as TreasureMap
		_check(m, safe, "%s battle/treasure map" % tag)
		for b: Button in m._btns.values():   # the plate of every name fits its button, and no button lies on the next one
			var cap: Label = b.find_children("*", "Label", true, false)[0] as Label
			if cap.get_minimum_size().x > b.size.x: fails.append("%s treasure map: %s is wider than its node" % [tag, cap.atr(cap.text)])
			if m._btns.values().any(func(o: Button) -> bool: return o != b and o.position.y == b.position.y and o.get_rect().intersects(b.get_rect())): fails.append("%s treasure map: two nodes overlap" % tag)
		var strip: Control = bs.find_child("ExpeditionStrip", true, false) as Control
		if strip != null and strip.visible and strip.get_global_rect().intersects(Rect2(m.get_global_transform() * m._box.position, m._box.size).grow(10.0)):
			fails.append("%s treasure map under the expedition strip" % tag)
	root.get_node("ExpeditionManager").set("active_run", false)
	TreasureRun.store()["run"] = {}; TreasureRun.store()["used"] = 0; TreasureRun.store()["maps"] = 0
	prog["clearedStages"] = {}
	sv.queue_free()
	await _wait(2)


## Survival Arena's enemy card with three affix icons (the most a wave has): the card keeps its height, the icons sit inside it, the hold
## card opens inside the safe area.
func _survival_field(tag: String, vp: Vector2, safe: Rect2) -> void:
	var prog: Dictionary = root.get_node("SaveManager").get("data")["progression"]
	for v: Variant in root.get_node("DataManager").call("get_all_stages") as Array:
		var st: Dictionary = v as Dictionary
		prog["clearedStages"]["%d:%d" % [int(st["chapter"]), int(st["stage"])]] = true
	root.get_node("ExpeditionManager").call("start_survival", 5)
	var sv: SubViewport = _host(vp)
	var bs: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	sv.add_child(bs)
	await _wait(60)
	var hud: BattleHUD = bs.get_node("HUD") as BattleHUD
	var ah: AffixHud = hud.get_node_or_null("AffixHud") as AffixHud
	if ah == null or ah.fsm.affixes.ids.is_empty(): fails.append("%s survival affixes did not show" % tag)
	else:
		var card_h: float = hud.enemy_card.size.y
		ah.fsm.affixes = EnemyAffixes.new((SurvivalRun.cfg()["affixes"] as Array).slice(0, 3))
		AffixHud.attach(hud, ah.fsm)
		await _wait(3)
		_check(hud, safe, "%s battle/survival" % tag)
		var cr: Rect2 = hud.enemy_card.get_global_rect()
		if absf(hud.enemy_card.size.y - card_h) > 0.5: fails.append("%s survival: the enemy card grew with three affixes (%.0f -> %.0f)" % [tag, card_h, hud.enemy_card.size.y])
		StatusSheet.open(hud, true)
		await _wait(4)
		var sheet: Node = hud.get_node_or_null("StatusSheet")
		if sheet != null:
			if not safe.encloses((sheet.get_child(0) as Control).get_global_rect()): fails.append("%s survival: the status sheet outside the safe area" % tag)
			sheet.free()
	root.get_node("ExpeditionManager").set("active_run", false)
	prog["clearedStages"] = {}
	sv.queue_free()
	await _wait(2)


## The shelves of the ARCHIVE and the page of an enemy and a hero.
func _archive_states(tag: String, sc: Node, safe: Rect2) -> void:
	ArchiveBook.note_met("enemy_malvok")
	for row: Array in [["MONSTERS", "enemy_malvok"], ["HEROES", "hero_aldric_veyr"]]:
		sc.call("_open_archive", row[0])
		await _wait(8)
		var host: Node = (sc as MainHome).popup_host
		var shelf: ArchiveShelf = host.get_child(host.get_child_count() - 1) as ArchiveShelf
		_check(shelf, safe, "%s archive/%s" % [tag, row[0]])
		shelf.read(str(row[1]))
		await _wait(8)
		_check(shelf.get_child(shelf.get_child_count() - 1), safe, "%s archive/%s" % [tag, row[1]])
		shelf.queue_free()
		await _wait(2)
	var data: Dictionary = root.get_node("SaveManager").get("data") as Dictionary   # a long life: big numbers, rewards waiting, every passage told
	var was: Array = [(data["archive"] as Dictionary).duplicate(true), (data["progression"] as Dictionary)["clearedStages"]]
	ArchiveBook.note_stats({"parry": 88888, "perfectParry": 1200, "dodge": 77777, "perfectDodge": 900, "stagger": 480, "execute": 460, "flawless": 88, "losses": 1234}, {"bestHit": 1234567, "bestChain": 188})
	var told: Dictionary = {}
	for part: Variant in ArchiveBook.cfg()["chronicle"] as Array: told[str((part as Dictionary).get("stage", "")).replace("-", ":")] = true
	(data["progression"] as Dictionary)["clearedStages"] = told
	for section: String in ["FEATS", "RECORDS", "LEXICON", "CHRONICLE", "RELICS", "PRACTICE"]:
		sc.call("_open_archive", section)
		await _wait(8)
		var screens: Node = (sc as MainHome).popup_host
		var screen: GearSheet = screens.get_child(screens.get_child_count() - 1) as GearSheet
		_check(screen, safe, "%s archive/%s" % [tag, section])
		if section == "PRACTICE":
			(screen as ArchiveShelf).read("enemy_malvok")
			await _wait(8)
			_check(screen.get_child(screen.get_child_count() - 1), safe, "%s archive/drill" % tag)
		screen.queue_free()
		await _wait(2)
	data["archive"] = was[0]
	(data["progression"] as Dictionary)["clearedStages"] = was[1]
