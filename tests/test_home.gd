extends SceneTree
## Headless tests for the Home hub laid out as the owner's mock-up (2026-12-21): the top bar (three chips, "+" on gold and gems
## only, numbers with separators), the watch-an-ad dialog behind a "+" (it spends the Shop's daily ad offers), and the keys held on the Shop
## tab, the AFK tab and gold AFK button, the hanging tabs and the fixed stack around PLAY.
##   godot --headless --path . -s tests/test_home.gd        (prints HOMETEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var sm: Node
var rs: Node
var mon: Node
var home: MainHome


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func _wait(n: int) -> void:
	for i: int in range(n): await process_frame


func _initialize() -> void:
	await _wait(2)
	sm = root.get_node("SaveManager"); rs = root.get_node("RetentionSystem"); mon = root.get_node("MonetizationManager")
	sm.save_path = "user://test_home_tmp.dat"
	sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_aldric_veyr"
	sm.data["currencies"]["gold"] = 50431
	mon.set("mock_ad_delay_sec", 0.01)
	home = load("res://scenes/home/MainHome.tscn").instantiate() as MainHome
	root.add_child(home)
	await _wait(20)
	await test_top_bar(); sm.data["progression"]["highestStage"] = 1; test_moon(); await test_boost(); await test_afk_board(); await test_shop_ads(); await test_stage(); await test_afk(); await test_today_and_goal(); await test_newcomer(); await test_hero_art()
	home.queue_free()
	await _wait(3)
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_home_tmp.dat"))
	print("HOMETEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_top_bar() -> void:
	var bar: HomeTopBar = home.top_bar
	chk("a new player sees no Torches: 1-1 to 1-4 cost none", not bar.torch_chip.visible and not (bar.get_node("TorchesPlusBtn") as Button).visible)
	sm.data["progression"]["highestStage"] = 5
	home.call("_refresh_currencies")
	await _wait(3)
	chk("thousands separators (50,431)", UiKit.fmt_int(50431) == "50,431" and UiKit.fmt_int(999) == "999" and UiKit.fmt_int(1234567) == "1,234,567" and UiKit.fmt_int(0) == "0")
	chk("the gold chip shows 50.4K", bar.gold_chip.value_label.text == UiKit.fmt_short(50431))
	chk("four chips: gold, gems, Hell Ember, Torches (no keys chip)", bar.find_children("*", "CurrencyChip", true, false).size() == 4 and bar.torch_chip.is_visible_in_tree() and bar.ember_chip.is_visible_in_tree() and bar.get("keys_chip") == null)
	chk("a + on gold, gems and Torches", bar.torch_chip.plus_badge != null and bar.gold_chip.plus_badge != null and bar.gems_chip.plus_badge != null and bar.ember_chip.plus_badge == null)
	for pair: Array in [["GoldPlusBtn", bar.gold_chip], ["GemsPlusBtn", bar.gems_chip], ["TorchesPlusBtn", bar.torch_chip]]:
		var tap: Button = bar.get_node(str(pair[0]))
		var chip: Control = pair[1] as Control
		chk("%s covers its whole chip and is a full touch target" % str(pair[0]), tap.size.y >= 96.0 and is_equal_approx(tap.size.x, chip.size.x)
			and tap.get_global_rect().grow(1.0).encloses(chip.get_global_rect()))


## The moon belongs to the background: under every view, and in sight under the goal bar on any screen.
func test_moon() -> void:
	var view: HomeStageView = home.home_view
	chk("Home's scenery, the moon with it, lies under the wallet band and every view", view.get_index() < home.top_bar.get_index() and view._back.get_index() == 0 and view._back._moon.get_index() == 0)
	for vp: Vector2 in [Vector2(1080, 1920), Vector2(1080, 2520), Vector2(1440, 1920), Vector2(1598, 1920), Vector2(1920, 1920)]:
		for foot: float in [286.0, 418.0]:
			var w: Rect2 = HomeScenery.wall_for(vp, foot)
			chk("%s, views down to %d: the background covers the screen and the moon is in sight" % [vp, foot], w.grow(1.0).encloses(Rect2(Vector2.ZERO, vp)) and w.position.y + HomeScenery.DISC_TOP * w.size.x / 1080.0 > foot)
	chk("a phone's background stays where it was", HomeScenery.wall_for(Vector2(1080, 1920), 418.0).position == Vector2.ZERO)
	chk("the picture lies where the moon and the torches count on it", home.bg_rect.get_global_rect().is_equal_approx(Rect2(view._back.wall_rect.position + view.global_position, view._back.wall_rect.size)))


func test_boost() -> void:
	var bar: HomeTopBar = home.top_bar
	(bar.get_node("GoldPlusBtn") as Button).pressed.emit()
	await _wait(6)
	var pop: AdBoostPopup = (home.get("_popups") as Dictionary).get("boost") as AdBoostPopup
	chk("+ on gold opens the dialog for gold", pop != null and pop.visible and pop.currency == "gold")
	if pop == null: return
	var watch: Button = pop.get_node("Card/VBox/WatchBtn")
	var gain: Label = pop.get("_gain")
	var left: AdPips = pop.pips
	var g_amt: int = int(Economy.daily_ad_offer("ad_daily_gold")["amount"])   # data/economy.json dailyAdOffers
	var g_lim: int = int(Economy.daily_ad_offer("ad_daily_gold")["limitPerDay"])
	chk("it offers FREE ADS' daily gold (%d, %d left)" % [g_amt, g_lim], gain.text == "+" + UiKit.fmt_short(g_amt) and left.left == g_lim and left.limit == g_lim and not watch.disabled)
	watch.pressed.emit()
	await create_timer(0.2).timeout
	Harvest.finish()   # the number counts up as the icons arrive (test_harvest)
	chk("watching the ad pays its gold", int(sm.call("get_currency", "gold")) == 50431 + g_amt and home.top_bar.gold_chip.value_label.text == UiKit.fmt_short(50431 + g_amt))
	chk("... and spends one of the day's two (shared with FREE ADS)", int(rs.call("get_daily_ad_offer_remaining", "ad_daily_gold")) == g_lim - 1 and left.left == g_lim - 1)
	for _i: int in range(g_lim - 1):
		watch.pressed.emit()
		await create_timer(0.2).timeout
	chk("the other ads pay again, then none is left", int(sm.call("get_currency", "gold")) == 50431 + g_lim * g_amt and watch.disabled and left.left == 0)
	watch.pressed.emit()
	await create_timer(0.2).timeout
	chk("a used-up offer pays nothing more", int(sm.call("get_currency", "gold")) == 50431 + g_lim * g_amt)
	chk("the phone's Back is the board's while it is open", not quit_on_go_back)
	pop.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	chk("Back closes it", not pop.visible)
	await _wait(2)
	chk("... and leaves the game again from Home", quit_on_go_back)
	(bar.get_node("GoldPlusBtn") as Button).pressed.emit()
	pop.close_btn.pressed.emit()
	chk("X hides it", not pop.visible)
	var gems0: int = int(sm.call("get_currency", "gems"))
	(bar.get_node("GemsPlusBtn") as Button).pressed.emit()
	await _wait(6)
	var m_amt: int = int(Economy.daily_ad_offer("ad_daily_gems")["amount"])
	chk("+ on gems opens the same dialog for gems (+%d)" % m_amt, pop.visible and pop.currency == "gems" and gain.text == "+" + UiKit.fmt_short(m_amt) and not watch.disabled)
	mon.set("simulate_offline", true)
	pop.refresh()
	chk("offline: no ad to watch", watch.disabled)
	mon.set("simulate_offline", false)
	pop.refresh()
	watch.pressed.emit()
	await create_timer(0.2).timeout
	chk("the gems ad pays its gems", int(sm.call("get_currency", "gems")) == gems0 + m_amt)
	pop.visible = false


## The AFK chest without words: hours and minutes, the two amounts in their frames, the Gold ad with its gems.
func test_afk_board() -> void:
	var held: Dictionary = sm.data["afkRewards"]
	held["lastClaimTimestamp"] = int(sm.call("get_now_unix")) - 5 * 3600 - 120
	home.home_view.afk_pressed.emit()
	await _wait(6)
	var pop: Control = (home.get("_popups") as Dictionary)["afk"] as Control
	var due: Dictionary = rs.call("preview_afk_rewards")
	var gold: CostChip = (pop.get("gains") as Dictionary)["gold"] as CostChip
	chk("the AFK chest reads 5:02 of 12:00", (pop.get("time_lbl") as Label).text == "5:02 / 12:00")
	chk("... and what lies in it", gold.value_label.text == "+" + UiKit.fmt_short(int(due["gold"])) and int(due["gold"]) > 0)
	var g0: int = int(sm.call("get_currency", "gold"))
	(pop.get("claim_btn") as Button).pressed.emit()
	await _wait(2)
	chk("CLAIM pays it and empties the chest", int(sm.call("get_currency", "gold")) == g0 + int(due["gold"]) and gold.value_label.text == "+0" and (pop.get("claim_btn") as Button).disabled)
	var pips: AdPips = pop.get("pips") as AdPips
	chk("its gems are the Gold ads left today", pips.left == int(rs.call("get_fast_forward_remaining")) and pips.limit > 0 and (pop.get("ff_btn") as Button).disabled == (pips.left == 0))
	pop.visible = false


func test_shop_ads() -> void:
	chk("no FREE ADS button on the Home view", home.home_view.find_child("FreeAdsBtn", true, false) == null)
	home.switch_tab("SHOP")
	await _wait(4)
	chk("the Shop has no FREE ADS card any more: its free rewards are a page of their own (tests/test_shop.gd)", home.shop_tab_host.find_child("FreeAdsBtn", true, false) == null and not (home.shop_tab_host.get_child(0) as ShopLootboxTab).has_signal("ads_pressed")
		and not (home.get("_popups") as Dictionary).has("ads") and home.shop_tab_host.find_children("AdRow_*", "PanelContainer", true, false).size() == (rs.call("daily_ad_offers") as Array).size())
	sm.data["currencies"]["standardKeys"] = 3; sm.data["currencies"]["goldenKeys"] = 0
	(home.shop_tab_host.get_child(0) as ShopLootboxTab).refresh()
	await _wait(3)
	var shr: ShopShrine = (home.shop_tab_host.get_child(0) as ShopLootboxTab).shrine
	shr.show_box("box_golden")
	chk("the S chest with no special key asks Gems", shr.box_id == "box_golden" and shr.mode_for(1) == "FALLBACK")
	shr.turn(1)
	chk("the A chest shows the 3 keys held, its button asks no price and is open", (shr.stage.find_child("KeysHeld", true, false) as CostChip).value_label.text == "3" and not shr.one_btn.label.visible and not shr.one_btn.disabled)
	home.switch_tab("HOME")
	await _wait(4)


func test_stage() -> void:
	var hv: HomeStageView = home.home_view
	var play: Button = hv.get_node("PlayBtn")
	var plate: Control = hv.get("_plate")
	var banner: Control = hv.get("_banner")
	var skills: Button = hv.get_node("SkillsBtn")
	var afk_tab: Button = hv.get_node("AfkTabBtn")
	chk("no logo on the Home view", hv.get("_logo") == null)
	chk("no second AFK button, no PACKS: there is no IAP", hv.find_child("AfkBtn", true, false) == null and hv.find_child("IapBtn", true, false) == null)
	var row: Array = hv.tabs.values()
	chk("the four screens are posters of one size, two in a row, between the name and the stage", row.size() == 4 and row.all(func(b: Button) -> bool: return b.size == (row[0] as Button).size and b.position.y >= plate.position.y + plate.size.y and b.position.y + b.size.y <= banner.position.y)
		and (row[1] as Button).position.y == (row[0] as Button).position.y and (row[2] as Button).position.x == (row[0] as Button).position.x)
	chk("the hero is not changed on Home", hv.find_child("PrevHeroBtn", true, false) == null and hv.find_child("HeroTapBtn", true, false) == null)
	for id: String in ["SHOP", "HERO", "MODES", "ARCHIVE"]:
		(hv.tabs[id] as Button).pressed.emit()
		await _wait(1)
		var host: Control = {"SHOP": home.shop_tab_host, "HERO": home.hero_tab_host, "MODES": home.modes_view, "ARCHIVE": home.archive_view}[id]
		var head: Button = host.find_child("BackBtn", true, false) as Button
		var away: bool = not hv.visible and head.is_visible_in_tree() and not home.top_bar.settings_btn.visible and not quit_on_go_back
		if id == "MODES":
			root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)   # the engine reads the flag right after this and quits when it is set
			chk("Back on MODES leads home without leaving the game", not quit_on_go_back)
		else: head.pressed.emit()
		await _wait(1)
		chk("%s opens from Home and BACK leads home" % id, away and hv.visible and home.top_bar.settings_btn.visible and quit_on_go_back)
	home.switch_tab("MODES")
	await _wait(3)
	var cards: Array = home.modes_view.tiles.values()
	var size_of: Callable = func(m: String) -> Vector2: return (home.modes_view.tiles[m] as Control).size
	chk("MODES: six posters, two sizes, no rules on them", cards.size() == 6 and size_of.call("TREASURE") == size_of.call("BOUNTY") and size_of.call("BOSS_RUSH") == size_of.call("SURVIVAL") and size_of.call("TRIAL") == size_of.call("ABYSS")
		and cards.all(func(c: ModeTile) -> bool: return c.find_children("*", "Label", true, false).all(func(l: Node) -> bool: return (l as Label).text != c.desc)))
	(cards[0].find_child("MoreBtn", true, false) as Button).pressed.emit()
	await _wait(1)
	var rules: Node = home.find_child("ModeInfoDialog", true, false)
	chk("more tells the rules of the mode", rules != null and (rules.find_child("ModeDesc", true, false) as Label).text == (cards[0] as ModeTile).desc)
	if rules != null: rules.free()
	(home.modes_view.find_child("BackBtn", true, false) as Button).pressed.emit()
	chk("BACK beside the title of MODES leads home", hv.visible)
	var card: Control = hv.get("_card")
	chk("common edges: the card, the posters, AFK and SKILLS", is_equal_approx((row[0] as Button).position.x, card.position.x) and is_equal_approx((row[1] as Button).position.x + (row[1] as Button).size.x, card.position.x + card.size.x)
		and is_equal_approx(afk_tab.position.x, card.position.x) and is_equal_approx(skills.position.x + skills.size.x, card.position.x + card.size.x))
	chk("the stage and PLAY stand on the card", card.get_rect().encloses(banner.get_rect()) and card.get_rect().encloses(play.get_rect()))
	chk("PLAY is the lowest", banner.position.y + banner.size.y < play.position.y)
	chk("AFK is a full touch target", afk_tab.size.y >= 96.0 and afk_tab.size.x >= 96.0)
	var got: Array[String] = []
	hv.afk_pressed.connect(func() -> void: got.append("afk"))
	afk_tab.pressed.emit()
	chk("the AFK tab opens the AFK chest", got.size() == 1)


func test_today_and_goal() -> void:
	var hv: HomeStageView = home.home_view
	var keep: Dictionary = (sm.data as Dictionary).duplicate(true)
	var cleared: Dictionary = {}
	sm.data["progression"]["clearedStages"] = cleared
	sm.data["claimedQuests"] = {}
	sm.data["inventory"] = []
	sm.data["adMilestones"]["weeklyAdsWatched"] = 0   # the ads of the tests before finish a quest of their own
	chk("a new player: the three modes of the day are locked", ["TREASURE", "BOUNTY", "TRIAL"].all(func(m: String) -> bool: return DayModes.left(m) == -1))
	var g: Dictionary = NextGoalBar.pick()
	chk("... and the first goal is stage 1-1 with its quest's Gold", str(g["kind"]) == "STAGE" and int(g["need"]) == 1 and str(g["currency"]) == "gold" and int(g["amount"]) == 1500)
	for i: int in range(1, 6): cleared["1:%d" % i] = true
	chk("1-5 cleared: a map and three bounties, the tower still locked", DayModes.left("TREASURE") == 1 and DayModes.left("BOUNTY") == 3 and DayModes.left("TRIAL") == -1)
	chk("a finished quest comes first", str(NextGoalBar.pick()["kind"]) == "QUEST")
	for q: String in ["q_clear_1", "q_clear_3", "q_clear_5"]: sm.data["claimedQuests"][q] = true
	g = NextGoalBar.pick()
	chk("then the next stage that opens a mode: 1-10, 5 of 10", str(g["kind"]) == "STAGE" and int(g["have"]) == 5 and int(g["need"]) == 10)
	home.call("_refresh_badges")
	await _wait(3)
	chk("the goal stands between DAILY and QUESTS", hv.next_goal.position.x >= hv.daily_btn.position.x + hv.daily_btn.size.x and hv.next_goal.position.x + hv.next_goal.size.x <= hv.quests_btn.position.x)
	var note: Label = (hv.tabs["MODES"] as HomeTile).note
	chk("the MODES poster tells what is left today: a map and three bounties", DayModes.all_left() == 4 and note.visible and note.text == Loc.t("TODAY: %d LEFT") % 4)
	hv.set_left(0)
	chk("nothing left, no note", not note.visible)
	for st: Dictionary in root.get_node("DataManager").call("get_all_stages"): cleared["%d:%d" % [int(st["chapter"]), int(st["stage"])]] = true
	sm.data["claimedQuests"]["q_clear_10"] = true
	chk("everything cleared: the hero's next level", str(NextGoalBar.pick()["kind"]) == "LEVEL")
	sm.data = keep
	home.call("_refresh_all")
	await _wait(3)


func _touch(at: Vector2) -> void:
	UiTap.clock += 1.0   # a moment after the last page
	for down: bool in [true, false]:
		var e := InputEventScreenTouch.new()
		e.pressed = down; e.position = root.get_final_transform() * at
		Input.parse_input_event(e)
		await _wait(2)


## Home for a new player: the road over PLAY, one gold face at a time, a reward taken on the bar, the lock on MODES.
func test_newcomer() -> void:
	var hv: HomeStageView = home.home_view
	var tile: HomeTile = hv.tabs["MODES"] as HomeTile
	var lock: Control = tile.get("_lock") as Control
	sm.reset_save()
	home.call("_refresh_all"); await _wait(3)
	chk("nothing won: five stages, the first stands out", hv.road.kinds == (["NORMAL", "NORMAL", "NORMAL", "NORMAL", "BOSS"] as Array[String]) and hv.road.at == 0)
	chk("MODES is shut and says 1-5", lock.visible and (tile.get("_lock_at") as Label).text == "1-5")
	chk("the daily gift is the one gold face", hv.daily_btn.get("_ready_on") and hv.daily_btn.dot.visible and str(hv.next_goal.goal["kind"]) == "STAGE")
	var prog: Dictionary = sm.data["progression"]
	(prog["clearedStages"] as Dictionary)["1:1"] = true
	prog["highestStage"] = 2; prog["selectedStage"] = 2
	(sm.data["afkRewards"] as Dictionary)["lastClaimTimestamp"] = int(sm.call("get_now_unix")) - 4 * 3600
	home.call("_refresh_all"); await _wait(3)
	chk("1-1 won: a check, PLAY's stage beside it", hv.road.kinds[0] == "WON" and hv.road.at == 1)
	chk("a finished quest takes the gold; DAILY and the chest keep their dots", not hv.daily_btn.get("_ready_on") and hv.daily_btn.dot.visible and (hv.get("_afk_tab") as HomeSlab).dot.visible)
	var gold: int = int(sm.call("get_currency", "gold"))
	await _touch(hv.next_goal.get_global_rect().get_center())
	Harvest.finish(); await _wait(4)
	chk("a tap on the bar pays the quest there and then", int(sm.call("get_currency", "gold")) == gold + 1500 and bool(sm.data["claimedQuests"].get("q_clear_1", false)))
	chk("... no page opens, and the gold goes on to DAILY", not home.popup_host.get_children().any(func(p: Node) -> bool: return (p as Control).visible) and hv.daily_btn.get("_ready_on"))
	var at: Vector2 = hv.road.get_global_rect().position
	await _touch(at + hv.road.spot(0.0)); await _wait(2)
	chk("a tap on 1-1 chooses it", int(prog["selectedStage"]) == 1 and hv.stage_lbl.text.begins_with("1-1"))
	await _touch(at + hv.road.spot(3.0)); await _wait(2)
	chk("a stage not open yet cannot be chosen", int(prog["selectedStage"]) == 1)
	(sm.data["afkRewards"] as Dictionary)["lastClaimTimestamp"] = int(sm.call("get_now_unix")) - 1200
	home.call("_refresh_badges")
	chk("a chest of twenty minutes does not call", not (hv.get("_afk_tab") as HomeSlab).dot.visible)
	(prog["clearedStages"] as Dictionary)["1:5"] = true
	prog["highestStage"] = 7; prog["selectedStage"] = 7
	home.call("_refresh_all"); await _wait(3)
	chk("1-5 won: MODES opens; the road shows 1-6 to 1-10", not lock.visible and hv.road.at == 1 and (hv.road.get("_names") as Array)[4].text == "1-10")


func test_afk() -> void:
	var hv: HomeStageView = home.home_view
	var amount: Label = (hv.get("_afk_tab") as HomeSlab).sub_label
	hv.set_afk(0)
	chk("nothing waiting: a dim +0", amount.text == "+0" and amount.modulate != Color.WHITE)
	hv.set_afk(28800)
	chk("a reward waits: a bright +28.8K on the tab", amount.text == "+28.8K" and amount.modulate == Color.WHITE)
	hv.set_afk(0)
	chk("claimed: dim again", amount.modulate != Color.WHITE)
	chk("SKILLS counts the filled slots", (hv.get("_skills_btn") as HomeSlab).sub_label.text == "3 / 6")
	var stm: Node = root.get_node("SkillTreeManager")
	var who: String = str((root.get_node("SaveManager").get("data") as Dictionary)["roster"]["selectedHeroId"])
	var taken: String = (stm.call("get_loadout", who) as Array)[0]
	(hv.get_node("SkillsBtn") as Button).pressed.emit()
	await _wait(2)
	stm.call("toggle_equip", who, taken)
	var tree: Node = home.popup_host.find_children("*", "SkillTreePopup", true, false)[0]
	(tree.find_child("PassiveBar", true, false) as Button).pressed.emit()
	await _wait(2)
	root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	chk("Back over the skills closes the passive first", not quit_on_go_back and not tree.is_queued_for_deletion())
	await _wait(12)
	root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	chk("Back closes the skills and does not leave the game", not quit_on_go_back and tree.is_queued_for_deletion())
	await _wait(2)
	chk("Home again: Back may leave the game", quit_on_go_back)
	chk("a skill taken off in the tree is off the count at once", (hv.get("_skills_btn") as HomeSlab).sub_label.text == "2 / 6")
	stm.call("toggle_equip", who, taken)


## The hero as a pixel figure or as his painting: a touch on the small button changes both screens, and the save keeps it.
func test_hero_art() -> void:
	var v: HomeStageView = home.home_view
	var stage: HeroStage = home.find_children("*", "HeroStage", true, false)[0] as HeroStage
	var seen := func(a: HeroArt, on: bool, back: CanvasItem) -> bool: return (a.get("_pic") as Control).visible == on and back.visible != on
	chk("a new save shows the pixel figure", not HeroArt.painted() and seen.call(v.art, false, v.hero_preview.get_parent()))
	for on: bool in [true, false]:
		var at: Vector2 = v.art.switch_btn.get_global_rect().get_center()
		UiTap.clock += 1.0
		for down: bool in [true, false]:
			var ev := InputEventMouseButton.new()
			ev.button_index = MOUSE_BUTTON_LEFT; ev.pressed = down; ev.position = at; ev.global_position = at
			root.push_input(ev, true)
			await _wait(2)
		chk("a touch on the button: %s" % ("his painting" if on else "the pixel figure again"), HeroArt.painted() == on and seen.call(v.art, on, v.hero_preview.get_parent()))
		chk("... on the HERO screen too", seen.call(stage.art, on, stage.preview.get_parent()))
	for id: String in HeroCard.ORDER: chk("%s has a painting and a pixel head" % id, ResourceLoader.exists(HeroArt.PAINT % id) and ResourceLoader.exists(HeroArt.HEAD % id))
