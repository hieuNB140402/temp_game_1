extends SceneTree
## The Torches and the first win (PLAN Task 20.181): how they are counted (closed game, clock set back and forward, ads a day, an old save), what a run costs from every
## door into a stage (PLAY, CURSED, RETRY, NEXT STAGE, two quick taps) with real touches, their board, and what a first win and a later one pay.
##   godot --headless --fixed-fps 60 --path . -s tests/test_torches.gd        (prints TORCHES pass=N fail=M)
const PATH: String = "user://test_torches_tmp.dat"
const T0: int = 1893500000   # a day far ahead of the real clock
const HALF: int = 1800
var ok: int = 0
var bad: int = 0
var sm: Node
var em: Node
var dm: Node


func chk(what: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", what)


func frames(n: int) -> void:
	for _i: int in n: await process_frame


func touch(at: Vector2, down: bool) -> void:
	var ev := InputEventScreenTouch.new()
	ev.index = 0; ev.position = root.get_final_transform() * at; ev.pressed = down
	Input.parse_input_event(ev); Input.flush_buffered_events()


func tap(b: Control) -> void:
	var at: Vector2 = b.get_global_rect().get_center()
	touch(at, true); await frames(2); touch(at, false); await frames(1)


func fresh(now: int = -1) -> Dictionary:
	sm.call("reset_save", now)
	var d: Dictionary = sm.get("data")
	d["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate()}
	Torches._ticks = -1
	return d


func clear(d: Dictionary, upto: int) -> void:
	for i: int in range(1, upto + 1): d["progression"]["clearedStages"]["1:%d" % i] = true
	d["progression"]["highestStage"] = maxi(1, upto + 1)


func set_left(n: int, ads: int = 0) -> void:
	var s: Dictionary = Torches.store()
	s["left"] = n; s["part"] = 0; s["ads"] = ads; s["day"] = str(sm.call("get_day_key", int(sm.call("get_now_unix"))))


func have() -> int: return Torches.left()


func _initialize() -> void:
	await process_frame
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager"); dm = root.get_node("DataManager")
	sm.set("save_path", PATH)
	root.get_node("MonetizationManager").set("mock_ad_delay_sec", 0.05)
	counting(); clocks(); ads(); saves(); closed(); pays(); short_numbers()
	await home(); print("home ", ok)
	await cursed(); print("cursed ", ok)
	await battle(); print("battle ", ok)
	for s: String in ["", ".tmp", ".bak", ".bad"]: DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH + s))
	print("TORCHES pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func counting() -> void:
	fresh(T0)
	chk("the rule: five, one every 30 minutes, two ads a day", Torches.most() == 5 and Torches.each_sec() == HALF and Torches.ads_limit() == 2)
	chk("a new player has all five", Torches.left(T0) == 5 and Torches.next_in(T0) == 0)
	var free: bool = true
	for st: int in range(1, 5): free = free and Torches.is_free(1, st) and TorchBoard.sign_of(1, st).is_empty() and Torches.enter(1, st, T0)
	chk("1-1 to 1-4 are free", free and Torches.left(T0) == 5)
	(sm.get("data")["progression"]["clearedStages"] as Dictionary)["1:4"] = true
	chk("... also once they are won", Torches.enter(1, 4, T0) and Torches.left(T0) == 5)
	chk("... and nothing else", not Torches.is_free(2, 1) and not Torches.is_free(5, 4) and TorchBoard.sign_of(1, 5) == "torch")
	chk("1-5 costs one", Torches.enter(1, 5, T0) and Torches.left(T0) == 4 and Torches.next_in(T0) == HALF)
	chk("a second before the half hour nothing comes", Torches.left(T0 + HALF - 1) == 4 and Torches.next_in(T0 + HALF - 1) == 1)
	chk("at the half hour one comes", Torches.left(T0 + HALF) == 5 and Torches.next_in(T0 + HALF) == 0)
	var t: int = T0 + HALF
	for i: int in 5: chk("run %d may start" % (i + 1), Torches.enter(1, 6, t))
	chk("the sixth may not, and nothing is taken", not Torches.enter(1, 6, t) and Torches.left(t) == 0)
	chk("two and a half torches later: two, and half of the next", Torches.left(t + HALF * 5 / 2) == 2 and Torches.next_in(t + HALF * 5 / 2) == HALF / 2)
	chk("never more than five", Torches.left(t + 864000) == 5)
	chk("a full set stores no time: the next one spent takes the whole half hour", Torches.enter(1, 6, t + 864000 + 1000) and Torches.next_in(t + 864000 + 1000) == HALF)
	chk("the clock reads as minutes and seconds", Torches.clock_text(1781) == "29:41" and Torches.clock_text(9) == "0:09")


func empty_at(now: int) -> void:
	fresh(now)
	Torches.store(now, 0)
	var s: Dictionary = sm.get("data")["torches"]
	s["left"] = 0; s["part"] = 0


func clocks() -> void:
	empty_at(T0)
	chk("the clock a day back pays nothing", int(Torches.store(T0 - 86400, 0)["left"]) == 0)
	chk("... but an hour of play does: they are not stuck", int(Torches.store(T0 - 86400 + 3600, 3600000)["left"]) == 2)
	chk("the clock right again: that hour is not paid twice", int(Torches.store(T0, 3600000)["left"]) == 2)
	chk("... and goes on from there", int(Torches.store(T0 + HALF, 3600000 + HALF * 1000)["left"]) == 3)
	empty_at(T0)
	chk("the clock set an hour forward gives two", int(Torches.store(T0 + 3600, 0)["left"]) == 2)
	chk("set back: they stay two", int(Torches.store(T0, 0)["left"]) == 2)
	chk("forward again: not paid twice", int(Torches.store(T0 + 3600, 0)["left"]) == 2)
	empty_at(T0)
	for i: int in 3600: Torches.store(T0 - 500 + floori(i / 2.0), i * 500)
	chk("counted twice a second behind the clock, no second is lost or doubled", absi(int(sm.get("data")["torches"]["left"]) * HALF + int(sm.get("data")["torches"]["part"]) - 1800) <= 2)


func ads() -> void:
	empty_at(T0)
	Torches._ticks = -1
	chk("two ads are left", Torches.ads_left(T0) == 2 and Torches.can_refill(T0))
	chk("the first lights all five", Torches.refill(T0) and Torches.left(T0) == 5 and Torches.ads_left(T0) == 1)
	chk("with all five burning none is spent", not Torches.refill(T0) and Torches.ads_left(T0) == 1)
	Torches.enter(1, 6, T0)
	chk("the second", Torches.refill(T0) and Torches.ads_left(T0) == 0)
	Torches.enter(1, 6, T0)
	chk("no third today", not Torches.refill(T0) and Torches.left(T0) == 4)
	sm.call("save_game", T0); sm.call("load_game", T0)
	chk("... nor after a restart", Torches.ads_left(T0) == 0 and not Torches.refill(T0))
	chk("... nor with the clock a day back", Torches.ads_left(T0 - 86400) == 0)
	chk("two again tomorrow", Torches.ads_left(T0 + 86400) == 2)


func saves() -> void:
	empty_at(T0)
	Torches._ticks = -1
	sm.call("save_game", T0); sm.call("load_game", T0 + 3700)
	chk("the closed game: 3700 s are two torches and 100 s", Torches.left(T0 + 3700) == 2 and Torches.next_in(T0 + 3700) == HALF - 100)
	var d: Dictionary = fresh(T0)
	d.erase("torches"); clear(d, 9)
	sm.call("save_game", T0); sm.call("load_game", T0)
	chk("an old save has all five", Torches.left(T0) == 5 and Torches.ads_left(T0) == 2)
	chk("... and what it cleared counts as won", not StagePay.is_first(dm.call("get_stage", 1, 9)) and StagePay.is_first(dm.call("get_stage", 1, 10)))
	d = sm.get("data"); d["torches"] = "broken"
	chk("a broken record is a full one", Torches.left(T0) == 5)


## A game that closes in the first fight of a run gives its Torch back at the next start, once (Task 20.189).
func closed() -> void:
	chk("the numbers of the FSM's two endings", sm.get("BATTLE_WON") == BattleFSM.State.BATTLE_VICTORY and sm.get("BATTLE_LOST") == BattleFSM.State.BATTLE_DEFEAT)
	var bus: Node = root.get_node("EventBus")
	for end: Array in [["closed in the first fight", -1, 3], ["won first", BattleFSM.State.BATTLE_VICTORY, 2], ["lost first", BattleFSM.State.BATTLE_DEFEAT, 2], ["only asked for the Second Wind", BattleFSM.State.REVIVE_PROMPT, 3], ["back on Home first", -2, 2]]:
		clear(fresh(), 4); set_left(3)
		chk("%s: it begins" % end[0], Torches.enter(1, 7) and have() == 2)
		if int(end[1]) >= 0: bus.emit_signal("battle_state_changed", int(end[1]))
		elif int(end[1]) == -2: bus.emit_signal("home_entered")
		sm.call("load_game"); Torches.give_back()
		chk("%s: %d after the start" % [end[0], end[2]], have() == int(end[2]))
		sm.call("load_game"); Torches.give_back()
		chk("%s: and no more at the next" % end[0], have() == int(end[2]))
	clear(fresh(T0), 4)
	Torches.enter(1, 7, T0); sm.call("load_game", T0 + HALF)
	chk("a full set stays a full set", Torches.give_back(T0 + HALF) and Torches.left(T0 + HALF) == 5 and Torches.next_in(T0 + HALF) == 0)
	var d: Dictionary = fresh(T0)
	(d["torches"] as Dictionary).erase("owed"); sm.call("save_game", T0); sm.call("load_game", T0)
	chk("a save from before owes nothing", not Torches.give_back(T0))
	clear(fresh(), 0)
	Torches.enter(1, 1); sm.call("load_game")
	chk("a free stage gives none", not Torches.give_back() and have() == 5)


func pays() -> void:
	var d: Dictionary = fresh()
	var st: Dictionary = dm.call("get_stage", 1, 3)
	var r: Dictionary = st["rewards"]
	var one: Dictionary = CombatFormula.commit_victory_to_save(sm, st, false, {}, root.get_node("InventoryManager"))
	chk("first win: x4 Gold and Stones, x5 Hell Ember, its Gems, one piece of gear", int(one["gold"]) == int(r["gold"]) * 4 and int(one["upgradeStones"]) == int(r["upgradeStones"]) * 4 and int(one["hellEmber"]) == CombatFormula.ember_drop(st) * 5 and int(one["gems"]) >= int(r.get("firstClearGems", 0)) and (one["droppedItems"] as Array).size() == 1)
	var two: Dictionary = CombatFormula.commit_victory_to_save(sm, st, false, {}, root.get_node("InventoryManager"))
	chk("after it: a tenth of the Gold and nothing else", int(two["gold"]) == roundi(float(r["gold"]) * 0.1) and int(two["upgradeStones"]) == 0 and int(two["hellEmber"]) == 0 and int(two["gems"]) == 0 and (two["droppedItems"] as Array).is_empty())
	var three: Dictionary = CombatFormula.commit_victory_to_save(sm, st, true, {}, root.get_node("InventoryManager"))
	chk("the ad doubles that Gold and drops no gear", int(three["gold"]) == int(two["gold"]) * 2 and (three["droppedItems"] as Array).is_empty())
	clear(d, 10); d["progression"]["clearedStages"]["2:4"] = true
	for s: Dictionary in dm.call("get_all_stages"):
		if not StagePay.ends_chapter(s): continue
		if int(s["chapter"]) == 1: d["progression"]["clearedStages"].erase("1:10")   # the Relics open with it
		else: d["progression"]["clearedStages"]["1:10"] = true
		var got: bool = true
		for _i: int in 40: got = got and not StagePay.relic("BOSS", s, true).is_empty()
		chk("%s gives a Relic for sure at its first win" % StagePay.key(s), got)
		var none: bool = true
		for _i: int in 200: none = none and StagePay.relic("BOSS", s, false).is_empty()
		chk("... and none after it", none)
	var c: Dictionary = {"bonusKeys": 2, "stoneMult": 1.5, "goldMult": 1.5}
	chk("a Blood Contract of a stage won before offers no keys and Stones", int((StagePay.contracts([c], false)[0] as Dictionary)["bonusKeys"]) == 0 and is_equal_approx(float((StagePay.contracts([c], false)[0] as Dictionary)["stoneMult"]), 1.0) and StagePay.contracts([c], true)[0] == c)


func short_numbers() -> void:
	var dot: String = "," if Loc.is_vi() else "."
	for p: Array in [[0, "0"], [999, "999"], [1000, "1K"], [2388, "2#3K"], [12345, "12#3K"], [99999, "99#9K"], [100500, "100K"], [999999, "999K"], [1000000, "1M"], [1234567, "1#2M"], [2000000000, "2B"]]:
		chk("%d reads %s" % p, UiKit.fmt_short(int(p[0])) == str(p[1]).replace("#", dot))


# ------------------------------------------------------------------ The screens

func open_home(ch: int, st: int) -> MainHome:
	sm.get("data")["progression"]["selectedChapter"] = ch; sm.get("data")["progression"]["selectedStage"] = st
	change_scene_to_file("res://scenes/home/MainHome.tscn")
	for _i: int in 200:
		await process_frame
		if current_scene is MainHome and not bool(root.get_node("UiRouter").get("_busy")): break
	await frames(20)
	return current_scene as MainHome


func board(over: Node) -> TorchBoard:
	var b: TorchBoard = over.find_child("TorchBoard", true, false) as TorchBoard
	return b if b != null and b.visible else null


func to_battle() -> BattleHUD:
	for _i: int in 900:
		await process_frame
		if current_scene != null and current_scene.name == &"BattleScene" and not bool(root.get_node("UiRouter").get("_busy")):
			var hud: BattleHUD = current_scene.get_node("HUD") as BattleHUD
			if not hud.fsm.stage_data.is_empty() and hud.fsm.enemy_hp > 0: return hud
	return null


func home() -> void:
	clear(fresh(), 6)
	set_left(3)
	var h: MainHome = await open_home(1, 7)
	var chip: TorchChip = h.top_bar.torch_chip
	chk("the chip says 3/5 and the time", chip.value_label.text == "3/5" and chip.clock.text.begins_with("29:") or chip.clock.text == "30:00")
	await tap(chip)
	var b: TorchBoard = board(h)
	chk("a tap on the chip opens the board", b != null)
	await frames(20)
	chk("it says how many, and the ad how many it adds", b.count.text == "3/5" and b.watch.label.text == "+2" and b.torch.burns)
	await tap(b.close_btn if "close_btn" in b else b.find_child("*Close*", true, false) as Control)
	await frames(20)
	chk("its X closes it", board(h) == null)
	set_left(0)
	await tap(h.home_view._play)
	b = board(h)
	chk("PLAY with none left opens the board, not the stage", b != null and not bool(root.get_node("UiRouter").get("_busy")) and have() == 0)
	await frames(20)
	chk("the torch is out", not b.torch.burns and b.count.text == "0/5" and b.watch.label.text == "+5")
	chk("Back would not close the game under it", not (h.get_node("HomeBack") as HomeBack).may_leave())
	root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST); await frames(20)
	chk("Back closes the board", board(h) == null and is_instance_valid(h) and current_scene == h)
	await tap(h.home_view._play); await frames(20)
	b = board(h)
	touch(b.watch.get_global_rect().get_center(), true); await process_frame; touch(b.watch.get_global_rect().get_center(), false)
	await tap(b.watch)
	await frames(60)
	chk("the ad lights all five, two taps use one", have() == 5 and Torches.ads_left() == 1 and b.count.text == "5/5" and b.torch.burns)
	await frames(100)
	chk("and the board goes by itself", board(h) == null)
	set_left(0, 2)
	await tap(h.home_view._play); await frames(20)
	chk("with today's ads used up the button is dead", board(h).watch.disabled)
	board(h).visible = false
	set_left(4); UiTap.clock += 1.0   # a moment after the board
	touch(h.home_view._play.get_global_rect().get_center(), true); await process_frame; touch(h.home_view._play.get_global_rect().get_center(), false)
	await tap(h.home_view._play); await tap(h.home_view._play)
	chk("three quick taps on PLAY take one", have() == 3)
	var hud: BattleHUD = await to_battle()
	chk("the stage begins, for one", hud != null and have() == 3 and int(em.get("stage")) == 7)
	sm.call("load_game")
	chk("... which is in the save", have() == 3)
	hud.fsm.change_state(BattleFSM.State.BATTLE_DEFEAT); sm.call("load_game")
	chk("a real fight that is over leaves nothing to give back", not Torches.give_back() and have() == 3)


func cursed() -> void:
	clear(fresh(), 10)
	set_left(0)
	var h: MainHome = await open_home(1, 7)
	await tap(h.home_view._cursed); await frames(20)
	var p: CursedPicker = h.popup_host.get_children().filter(func(n: Node) -> bool: return n is CursedPicker)[0] as CursedPicker
	p.started.emit(["cu_wrath"]); await frames(3)
	chk("a Cursed run with none left opens the board", board(h) != null and not bool(root.get_node("UiRouter").get("_busy")))
	set_left(2); board(h).visible = false
	p.started.emit(["cu_wrath"])
	chk("... and costs one", have() == 1)
	await to_battle()
	chk("it pays as a stage won before", not bool((em.get("bonus_loot") as Dictionary)["first"]) and (em.get("curses") as Array).size() == 1)


func win(hud: BattleHUD) -> void:
	for _i: int in 200:
		if UnitEntrance.of(hud.hero_actor) == null: break
		await process_frame
	hud.fsm.enemy_hp = 0; hud.fsm._enter_post_action_check()
	for _i: int in 600:
		await process_frame
		if not hud._won.is_empty() and hud.end_screen.find_child("NextStageBtn", true, false) != null: break
	await frames(60)


func battle() -> void:
	clear(fresh(), 5)
	set_left(2)
	var h: MainHome = await open_home(1, 6)
	await tap(h.home_view._play)
	var hud: BattleHUD = await to_battle()
	chk("1-6 begins, one is left", have() == 1)
	hud.fsm.player_hp = 0; hud.fsm.change_state(BattleFSM.State.BATTLE_DEFEAT)
	await frames(240)
	var retry: Button = hud.end_screen.find_child("RetryBtn", true, false) as Button
	chk("RETRY shows what it costs", (retry as ShopButton)._icon.visible)
	touch(retry.get_global_rect().get_center(), true); await process_frame; touch(retry.get_global_rect().get_center(), false)
	await process_frame
	if is_instance_valid(retry) and retry.is_visible_in_tree(): await tap(retry)
	chk("RETRY twice in a hurry takes one", have() == 0)
	await frames(200)
	hud.fsm.player_hp = 0; hud.fsm.change_state(BattleFSM.State.BATTLE_DEFEAT)
	await frames(240)
	retry = hud.end_screen.find_child("RetryBtn", true, false) as Button
	await tap(retry); await frames(20)
	var b: TorchBoard = board(hud)
	chk("RETRY with none left opens the board over the fight", b != null and hud.fsm.current_state == BattleFSM.State.BATTLE_DEFEAT)
	await tap(b.watch); await frames(180)
	chk("the ad works there too, and leaves the player on RETRY", have() == 5 and board(hud) == null and retry.is_visible_in_tree())
	await tap(retry); await frames(10)
	chk("... which begins", have() == 4 and hud.fsm.current_state != BattleFSM.State.BATTLE_DEFEAT)
	em.set("node_index", (em.get("nodes") as Array).size() - 1); em.set("contract_prompted_for_node", (em.get("nodes") as Array).size() - 1)
	await win(hud)
	chk("a first win", bool(hud._won["pay"]["first"]) and hud._drops.size() == 1)
	var next: Button = hud.end_screen.find_child("NextStageBtn", true, false) as Button
	set_left(0)
	await tap(next); await frames(20)
	chk("NEXT STAGE with none left opens the board", board(hud) != null and not bool(root.get_node("UiRouter").get("_busy")))
	var over: PackedStringArray = []   # drawn over the board, whatever its place in the tree
	for c: Node in hud.end_screen.find_children("*", "CanvasItem", true, false) + [hud.end_screen]:
		if (c as CanvasItem).z_index > 0 and (c as CanvasItem).is_visible_in_tree(): over.append(str(c.name))
	chk("nothing of the end screen shows through it: %s" % ", ".join(over), over.is_empty() and hud.end_screen.find_child("ExpCard", true, false) != null)
	board(hud).visible = false
	set_left(3); UiTap.clock += 1.0
	await tap(next); await tap(next)
	chk("NEXT STAGE takes one", have() == 2)
	hud = await to_battle()
	chk("1-7 begins", hud != null and int(em.get("stage")) == 7 and have() == 2)
	await free_play()
	em.call("start_abyss", 1)
	chk("a mode takes none", have() == 0)


## With none left a new player still plays 1-3, again after a defeat, and goes on to 1-4; 1-5 asks for one.
func free_play() -> void:
	clear(fresh(), 2)
	set_left(0)
	var h: MainHome = await open_home(1, 3)
	await tap(h.home_view._play)
	var hud: BattleHUD = await to_battle()
	chk("1-3 begins with no Torch", hud != null and int(em.get("stage")) == 3 and have() == 0)
	hud.fsm.player_hp = 0; hud.fsm.change_state(BattleFSM.State.BATTLE_DEFEAT)
	await frames(240)
	var retry: Button = hud.end_screen.find_child("RetryBtn", true, false) as Button
	chk("RETRY shows no Torch there", not (retry as ShopButton)._icon.visible)
	await tap(retry); await frames(10)
	chk("... and begins", board(hud) == null and hud.fsm.current_state != BattleFSM.State.BATTLE_DEFEAT)
	em.set("node_index", (em.get("nodes") as Array).size() - 1); em.set("contract_prompted_for_node", (em.get("nodes") as Array).size() - 1)
	await win(hud)
	await tap(hud.end_screen.find_child("NextStageBtn", true, false) as Control)
	hud = await to_battle()
	chk("NEXT STAGE goes to 1-4 with none", hud != null and int(em.get("stage")) == 4 and have() == 0)
	em.set("node_index", (em.get("nodes") as Array).size() - 1); em.set("contract_prompted_for_node", (em.get("nodes") as Array).size() - 1)
	await win(hud)
	await tap(hud.end_screen.find_child("NextStageBtn", true, false) as Control); await frames(20)
	chk("... and 1-5 asks for one", board(hud) != null and not bool(root.get_node("UiRouter").get("_busy")))
