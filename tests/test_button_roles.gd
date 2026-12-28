extends SceneTree
## Phase 4A ROLE AUDIT, part 1 (docs/ai_specs/10_redesign.md section 7): the Home hub and its popups, the Shop, the Hero tab and its gear
## screens, the skill tree, the Relics, the Modes and Talents tabs and the mode sheets. Every Button of every screen has a role, an accent
## or a card mark; a corner X is danger; a modal dialog has at most one primary; WATCH AD is reward; a disabled button shows its locked
## face. The battle side is tests/test_button_roles_battle.gd; the checks live in tests/button_audit.gd.
##   godot --headless --fixed-fps 30 --path . -s tests/test_button_roles.gd        (prints BUTTONROLES1 pass=N fail=M)

const Audit = preload("res://tests/button_audit.gd")

var a: Audit


func _initialize() -> void:
	a = Audit.new(self)
	await a.wait(2)
	await t_self_check()
	await t_home()
	await t_popups()
	await t_shop()
	await t_hero()
	await t_items()
	await t_skills()
	await t_modes()
	await t_sheets()
	a.finish()
	print("BUTTONROLES1 pass=%d fail=%d" % [a.ok, a.bad])
	quit(1 if a.bad > 0 else 0)


## The audit must catch what it is for: a button with no role, a corner X that is not danger, a WATCH AD that is not reward, two primaries in
## one dialog, and a disabled button that still wears its live face.
func t_self_check() -> void:
	var host := Control.new()
	root.add_child(host)
	var vb := VBoxContainer.new()
	host.add_child(vb)
	var good := Button.new(); ButtonKit.assign(good, "primary"); good.text = "OK"
	vb.add_child(good)
	a.quiet = true
	a.screen("self", host)
	var clean: int = a.last_problems.size()
	var plain := Button.new(); plain.text = "NO ROLE"
	var x := Button.new(); ButtonKit.assign(x, "secondary"); x.text = "X"
	var ad := Button.new(); ButtonKit.assign(ad, "primary"); ad.text = "WATCH AD"
	var live := Button.new(); ButtonKit.assign(live, "secondary"); live.text = "LIVE"
	live.disabled = true
	live.add_theme_stylebox_override("disabled", ButtonKit.box("secondary", "normal"))   # a locked button that kept its live face
	for b: Button in [plain, x, ad, live]: vb.add_child(b)
	await a.wait(3)
	a.screen("self", host)
	var found: String = str(a.last_problems)
	a.quiet = false
	a.chk("self-check: a clean dialog has no problem", clean == 0)
	a.chk("self-check: it catches no role, a bad X, a bad WATCH AD, two primaries and a live-looking locked button  %s" % found, a.last_problems.size() == 6 and found.contains("NO ROLE"))
	host.queue_free()
	await a.wait(2)


func _popup(home: MainHome, key: String, path: String) -> Control:
	home.call("_open_popup", key, path)
	await a.wait(24)
	return (home.get("_popups") as Dictionary).get(key) as Control


func t_home() -> void:
	a.rich_save()
	var home: MainHome = await a.make_home()
	a.screen("Home hub", home.home_view, false)
	a.screen("Home top bar", home.top_bar, false)
	var prim: int = 0
	for b: Node in home.home_view.find_children("*", "Button", true, false):
		if Audit.role_of(b as Button) == "primary": prim += 1
	a.chk("Home: PLAY is the one primary of the hub (%d)" % prim, prim == 1 and Audit.role_of(a.find(home.home_view, "PLAY")) == "primary")
	a.chk("Home: a finished quest is the one gold face, DAILY waits with its dot", Audit.role_of(home.home_view.next_goal) == "reward" and Audit.role_of(home.home_view.daily_btn) == "secondary" and home.home_view.daily_btn.dot.visible)
	while str(NextGoalBar.pick().get("kind", "")) == "QUEST": NextGoalBar.take(NextGoalBar.pick()["quest"])
	home.call("_refresh_badges")
	a.chk("Home: the gift waiting turns DAILY reward (gold), QUESTS stays secondary", Audit.role_of(home.home_view.daily_btn) == "reward" and Audit.role_of(a.find(home.home_view, "QUESTS")) == "secondary")
	var prev: Button = home.home_view.find_child("PrevStageBtn", true, false) as Button
	var nxt: Button = home.home_view.find_child("NextStageBtn", true, false) as Button
	a.chk("Home: the stage arrows are open in the middle of the list (stage 1-5 of 12 open)", not prev.disabled and not nxt.disabled)
	var prog: Dictionary = a.sm.data["progression"]
	prog["selectedChapter"] = 1; prog["selectedStage"] = 1
	home.call("_refresh_hero_and_stage")
	await a.wait(4)
	a.chk("Home: the first stage locks the left arrow only", prev.disabled and not nxt.disabled)
	prog["selectedChapter"] = 2; prog["selectedStage"] = 2
	home.call("_refresh_hero_and_stage")
	await a.wait(4)
	a.chk("Home: the newest stage locks the right arrow only", nxt.disabled and not prev.disabled)
	a.screen("Home hub, arrows locked", home.home_view, false)
	a.chk("Home: the green plus of a currency chip is a deliberate accent", home.top_bar.find_child("GoldPlusBtn", true, false).has_meta(&"btn_accent"))
	HomeModals.open(home.settings_modal)
	await a.wait(20)
	a.screen("Settings", home.settings_modal)
	a.expect("Settings", home.settings_modal, "X", "danger")
	var first: Button = a.find(home.settings_modal, "30 FPS")
	var second: Button = a.find(home.settings_modal, "60 FPS")
	var picked: Button = first if bool(first.get_meta(&"btn_selected")) else second
	var other: Button = second if picked == first else first
	a.chk("Settings: the FPS choice picked is the lit tile", bool(picked.get_meta(&"btn_selected")) and (picked.get_theme_stylebox("normal") as StoneFrame).kind == "card_pick" and not bool(other.get_meta(&"btn_selected")) and (other.get_theme_stylebox("normal") as StoneFrame).kind == "slot")
	other.pressed.emit()
	await a.wait(4)
	a.chk("Settings: picking the other one moves the light", bool(other.get_meta(&"btn_selected")) and not bool(picked.get_meta(&"btn_selected")))
	Engine.max_fps = 0
	var lang: DropPick = home.settings_modal.find_child("LanguageRow", true, false) as DropPick
	lang.pressed.emit()
	await a.wait(4)
	a.screen("Settings, the languages", lang.list)
	a.chk("Settings: the list has every language, the one in use is lit", lang.list.find_children("Option*", "Button", true, false).size() == Loc.LANGS.size() and bool((lang.list.find_child("Option%d" % Loc.LANGS.find(Loc.lang()), true, false) as Button).get_meta(&"btn_selected")))
	(lang.list.find_child("Option%d" % lang.picked, true, false) as Button).pressed.emit()
	a.chk("Settings: picking the same language only closes the list", lang.list == null)
	lang.toggle()
	HomeModals.close(home.settings_modal)
	await a.wait(30)
	a.chk("Settings: closing the dialog closes the open list too", lang.list == null)
	await a.clean()


func t_popups() -> void:
	a.rich_save()
	var home: MainHome = await a.make_home()
	var pop: Control = await _popup(home, "daily", "res://scenes/home/DailyLoginPopup.tscn")
	a.screen("Daily login", pop)
	a.expect("Daily login", pop, "CLAIM", "primary")   # owner 2026-12-21: CLAIM is the main button, the x2 ad stays a reward
	a.expect("Daily login", pop, "x2", "reward")
	(a.sm.data["dailyLogin"] as Dictionary)["lastClaimDayKey"] = str(a.sm.call("get_day_key", int(a.sm.call("get_now_unix"))))
	pop.call("refresh")
	await a.wait(8)
	a.screen("Daily login, claimed (the time until the next one)", pop)
	pop.visible = false
	pop = await _popup(home, "quests", "res://scenes/home/QuestsPopup.tscn")
	a.screen("Quests", pop, false)
	a.chk("Quests: BACK beside the title", pop.find_child("BackBtn", true, false) != null)
	a.chk("Quests: every CLAIM is reward", pop.find_children("Claim*", "Button", true, false).size() > 1 and pop.find_children("Claim*", "Button", true, false).all(func(b: Node) -> bool: return Audit.role_of(b as Button) == "reward"))
	a.per_card("Quests", pop.find_children("*", "QuestCard", true, false))
	pop.visible = false
	pop = await _popup(home, "afk", "res://scenes/home/AFKChestPopup.tscn")
	a.screen("AFK chest", pop)
	a.expect("AFK chest", pop, "CLAIM", "primary")
	a.chk("AFK chest: the ad is reward, X is danger", Audit.role_of(pop.find_child("FastForwardBtn", true, false) as Button) == "reward" and Audit.role_of(a.find_x(pop)) == "danger")
	(a.sm.data["afkRewards"] as Dictionary)["lastClaimTimestamp"] = int(a.sm.call("get_now_unix"))
	pop.call("refresh")
	await a.wait(8)
	a.screen("AFK chest, empty (CLAIM locked)", pop)
	pop.visible = false
	home.call("_open_boost", "gold")
	await a.wait(24)
	var boost: Control = (home.get("_popups") as Dictionary).get("boost") as Control
	a.screen("Ad boost (the plus dialog)", boost)
	a.expect("Ad boost", boost, "WATCH AD", "reward")
	a.chk("Ad boost: X is danger", Audit.role_of(a.find_x(boost)) == "danger")
	var claims: Dictionary = {}
	for o: Dictionary in Economy.daily_ad_offers(): claims[str(o["id"])] = int(o["limitPerDay"])
	var ms: Dictionary = a.sm.data["adMilestones"]
	ms["dailyDayKey"] = str(a.sm.call("get_day_key", int(a.sm.call("get_now_unix")))); ms["dailyShopClaims"] = claims
	boost.call("refresh")
	await a.wait(8)
	a.screen("Ad boost, no ads left (WATCH AD locked)", boost)
	a.chk("Ad boost: its own hand dimming is gone, the kit dims the content once", ButtonKit.is_dimmed(a.find(boost, "NO ADS LEFT")))
	boost.visible = false
	Torches.store()["left"] = 0
	home.home_view.trial.pressed.emit()
	await process_frame
	var tb: HeroTrialBoard = home.popup_host.get_node("HeroTrialBoard") as HeroTrialBoard
	a.screen("Hero trial", tb)
	a.expect("Hero trial", tb, "WATCH AD", "reward")
	var mine: String = str(root.get_node("SaveManager").get("data")["roster"]["selectedHeroId"])
	HeroTrial.start("hero_althea_cineris"); HeroUnlock.select(mine)
	tb.open()
	a.screen("Hero trial, his time running", tb)
	a.expect("Hero trial, his time running", tb, "CHOOSE", "primary")
	tb.visible = false
	root.get_node("SaveManager").get("data")["roster"]["heroTrial"] = {"heroId": "", "expiresAt": 0}
	var torches: TorchBoard = TorchBoard.open_on(home.popup_host)
	await a.wait(24)
	a.screen("Torches, none left", torches)
	a.chk("Torches: the ad is Reward, X is danger", Audit.role_of(torches.watch) == "reward" and Audit.role_of(a.find_x(torches)) == "danger")
	Torches.store()["left"] = 5
	torches.refresh()
	await a.wait(8)
	a.screen("Torches, all burning (the ad locked)", torches)
	torches.visible = false
	var orphan: Control = (load("res://scenes/home/AdRewardsPopup.tscn") as PackedScene).instantiate() as Control
	home.popup_host.add_child(orphan)
	await a.wait(24)
	a.screen("Ad rewards (the screen only tests open)", orphan)
	await a.clean()


func t_shop() -> void:
	a.rich_save()
	var home: MainHome = await a.make_home("SHOP")
	var tab: ShopLootboxTab = home.shop_tab_host.get_child(0) as ShopLootboxTab
	a.screen("Shop tab (rich)", tab, false)
	var shr: ShopShrine = tab.shrine
	a.chk("Shop: the S chest's OPEN x1 is special (violet), OPEN x10 secondary", shr.box_id == "box_golden" and Audit.role_of(shr.one_btn) == "special" and Audit.role_of(shr.ten_btn) == "secondary")
	shr.show_box("box_standard")
	await a.wait(4)
	a.screen("Shop tab, the A chest", tab, false)
	a.chk("Shop: the A chest's OPEN x1 is primary, OPEN x10 secondary, the FREE ad reward", Audit.role_of(shr.one_btn) == "primary" and Audit.role_of(shr.ten_btn) == "secondary" and Audit.role_of(shr.ad_btn) == "reward")
	for p: String in ["HEROES", "KEYS", "REWARDS"]:
		tab.open_page(p)
		await a.wait(4)
		a.screen("Shop page " + p, tab, false)
	tab.call("_show_rates", "box_golden")
	await a.wait(4)
	var rates: Node = home.find_child("ChestRatesDialog", true, false)
	a.screen("Shop drop rates", rates)
	rates.free()
	a.sm.data["currencies"]["goldenKeys"] = 10
	tab.call("_open_ten", "box_golden", "PRIMARY")
	await a.wait(4)
	var ten: Node = home.find_child("ChestShow", true, false)
	(ten as ChestShow).skip()
	a.screen("Shop ten openings", ten)
	ten.free()
	var buy: Button = tab.find_child("BuyBtn_hero_hellfire_samurai", true, false) as Button
	a.chk("Shop: BUY is primary", buy != null and Audit.role_of(buy) == "primary")
	a.chk("Shop: every weekly tier button is reward (locked or open)", tab.find_children("WeeklyBtn_*", "Button", true, false).filter(func(b: Node) -> bool: return Audit.role_of(b as Button) != "reward").is_empty())
	a.chk("Shop: a locked weekly tier shows the locked reward face", a._locked_ok(tab.find_children("WeeklyBtn_*", "Button", true, false).filter(func(b: Node) -> bool: return (b as Button).disabled)[0] as Button))
	home.queue_free()
	await a.wait(4)
	a.rich_save()
	var cur: Dictionary = a.sm.data["currencies"]
	cur["gold"] = 40; cur["gems"] = 5; cur["standardKeys"] = 0; cur["goldenKeys"] = 0
	home = await a.make_home("SHOP")
	tab = home.shop_tab_host.get_child(0) as ShopLootboxTab
	a.screen("Shop tab (poor: every price locked)", tab, false)
	a.mon.set("simulate_offline", true)
	tab.refresh()
	await a.wait(8)
	a.screen("Shop tab (offline: every ad locked)", tab, false)
	await a.clean()


func t_hero() -> void:
	a.rich_save()
	var home: MainHome = await a.make_home("HERO")
	var tab: HeroGearTab = home.hero_tab_host.get_child(0) as HeroGearTab
	a.screen("Hero tab", tab, false)
	a.expect("Hero tab", tab, "UPGRADE", "reward")
	a.expect("Hero tab", tab, "MERGE", "primary")
	a.expect("Hero tab", tab, "CHANGE HERO", "primary")
	tab.open_bag()
	await a.wait(14)
	a.screen("the bag pulled out", tab.get("_drawer") as Control, true)
	a.chk("Hero tab: the chip picked is the selected face, a bag cell is a card", tab.find_child("Chip_ALL", true, false).get_theme_stylebox("normal") == ButtonKit.box("secondary", "selected"))
	tab.put_bag_away()
	tab.call("_open_picker")
	await a.wait(14)
	var pick: HeroPicker = tab.get("_picker") as HeroPicker
	a.screen("CHOOSE A HERO", pick, true)
	a.expect("CHOOSE A HERO", pick, "UNLOCK", "secondary")
	a.expect("CHOOSE A HERO", pick, "FREE TRIAL", "reward")
	a.chk("CHOOSE A HERO: only the hero in use has the gold frame", ["hero_aldric_veyr", "hero_hellfire_samurai"].map(func(h: String) -> bool: return (pick.find_child("Hero_%s" % h, true, false).get("_frame") as Control).self_modulate == HeroCard.IN_USE) == [true, false])
	pick.close()
	await a.wait(3)
	a.mon.set("simulate_offline", true)
	a.sm.data["currencies"]["gems"] = 3000
	tab.call("_open_picker")
	await a.wait(14)
	a.screen("CHOOSE A HERO, Gems for one, offline (the trial ad locked)", tab.get("_picker"), true)
	HeroUnlock.present(tab, "hero_hellfire_samurai", tab.get_global_rect(), tab.refresh)
	var bought: HeroUnlockShow = home.popup_host.get_child(-1) as HeroUnlockShow
	bought.set("_hurry", true)
	for i: int in range(90): if bought.plate == null: await a.wait(1)
	await a.wait(40)
	a.screen("a hero just bought", bought, true)
	a.expect("a hero just bought", bought, "CONTINUE", "primary")
	a.expect("a hero just bought", bought, "SKILLS", "secondary")
	bought.continue_btn.pressed.emit()
	await a.wait(2)
	await a.clean()


func _dialog(tab: HeroGearTab, cls: String) -> Node:
	return a.last_of(GearInfo.popup_host(tab), cls)


func t_items() -> void:
	a.rich_save()
	var home: MainHome = await a.make_home("HERO")
	var tab: HeroGearTab = home.hero_tab_host.get_child(0) as HeroGearTab
	for case: Array in [["haori_a", "EQUIP", "primary"], ["cleaver", "UNEQUIP", "secondary"]]:
		tab.call("_open_item", a.ids[str(case[0])])
		await a.wait(22)
		var d: Node = _dialog(tab, "ItemDialog")
		a.screen("Item dialog (%s)" % str(case[1]), d)
		a.chk("Item dialog: the picture button (UPGRADE) is reward", Audit.role_of(d.find_child("UpgradeBtn", true, false) as Button) == "reward")
		a.expect("Item dialog", d, "X", "danger")
		a.expect_exact("Item dialog", d, str(case[1]), str(case[2]))
		d.call("close")
		await a.wait(6)
	tab.call("_open_upgrade", a.ids["katana_c"])
	await a.wait(22)
	var up: Node = _dialog(tab, "UpgradeScreen")
	a.screen("Upgrade screen", up)
	a.chk("Upgrade screen: the back arrow is secondary", Audit.role_of(up.find_child("BackBtn", true, false) as Button) == "secondary")
	a.expect("Upgrade screen", up, "UPGRADE", "reward")
	up.call("_select", a.ids["haori_s"])
	await a.wait(10)
	a.screen("Upgrade screen, short of stones (UPGRADE locked, the relief ad up)", up)
	a.expect("Upgrade screen", up, "Watch ad", "reward")
	a.chk("Upgrade screen: UPGRADE is locked and shows the locked reward face", (up.find_child("UpgradeBtn", true, false) as Button).disabled and ButtonKit.is_dimmed(up.find_child("UpgradeBtn", true, false) as Button))
	up.call("_select", a.ids["maxed"])
	await a.wait(10)
	a.screen("Upgrade screen, maxed", up)
	up.call("close")
	await a.wait(6)
	tab.call("_open_merge")
	await a.wait(22)
	var mg: Node = _dialog(tab, "MergeScreen")
	a.screen("Merge screen", mg)
	a.chk("Merge screen: BACK is secondary", Audit.role_of(mg.find_child("BackBtn", true, false) as Button) == "secondary")
	a.chk("Merge screen: MERGE is primary", Audit.role_of(mg.find_child("MergeBtn", true, false) as Button) == "primary")
	a.expect("Merge screen", mg, "QUICK MERGE", "secondary")
	mg.call("_on_merge_all")
	await a.wait(10)
	a.screen("Quick merge board", mg.get_child(mg.get_child_count() - 1))
	a.expect("Quick merge board", mg.get_child(mg.get_child_count() - 1), "MERGE ALL", "primary")
	mg.call("close")
	await a.wait(6)
	tab.call("_on_stats_pressed")
	await a.wait(22)
	var st: Node = _dialog(tab, "StatsDialog")
	a.screen("Stats dialog", st)
	a.expect("Stats dialog", st, "X", "danger")
	a.expect("Stats dialog", st, "RESET", "secondary")
	st.call("close")
	tab.set("_viewed_hero_id", "hero_hellfire_samurai")
	tab.call("_on_story_pressed")
	await a.wait(22)
	var story: Node = _dialog(tab, "StoryDialog")
	a.screen("Story dialog", story)
	a.expect("Story dialog", story, "X", "danger")
	await a.clean()


func _tree(home: MainHome) -> Node:
	home.call("_open_skill_tree")
	await a.wait(18)
	return a.last_of(home.popup_host, "SkillTreePopup")


func _pick(pop: Node, node_id: String) -> void:
	pop.set("_sel", node_id)
	pop.call("_refresh")
	await a.wait(8)


func t_skills() -> void:
	a.rich_save()
	var home: MainHome = await a.make_home()
	var pop: Node = await _tree(home)
	a.screen("Skill tree (nothing picked)", pop)
	a.chk("Skill tree: the back arrow has a role", Audit.role_of(pop.find_child("BackBtn", true, false) as Button) != "")
	await _pick(pop, "n_pierce")
	a.screen("Skill tree: a skill ready to unlock", pop)
	a.chk("Skill tree: the opening price is the primary button", (pop.find_child("UnlockBtn", true, false) as Button).is_visible_in_tree() and Audit.role_of(pop.find_child("UnlockBtn", true, false) as Button) == "primary")
	await _pick(pop, "n_shieldslam")
	a.screen("Skill tree: a skill locked (UNLOCK locked, it shows why)", pop)
	await _pick(pop, "n_ram")
	a.screen("Skill tree: an equipped skill", pop)
	a.expect_exact("Skill tree", pop, "UNEQUIP", "secondary")
	root.get_node("SkillTreeManager").call("toggle_equip", "hero_aldric_veyr", "sk_aldric_ram")
	await _pick(pop, "n_ram")
	a.screen("Skill tree: an unequipped skill", pop)
	a.expect_exact("Skill tree", pop, "EQUIP", "primary")
	pop.call("_on_close")
	await a.wait(6)
	a.rich_save()
	home.queue_free()
	await a.wait(4)
	home = await a.make_home("HERO")
	var tab: HeroGearTab = home.hero_tab_host.get_child(0) as HeroGearTab
	tab.open_relic_slot(0)
	await a.wait(22)
	var rp: Node = _dialog(tab, "RelicPopup")
	a.screen("Relic popup", rp, false)
	a.chk("Relic popup: BACK is secondary", Audit.role_of(rp.find_child("BackBtn", true, false) as Button) == "secondary")
	a.expect("Relic popup", rp, "TAKE OUT", "secondary")
	a.expect("Relic popup", rp, "UPGRADE", "reward")
	for id: String in RelicVault.owned_ids():
		if not RelicVault.equipped().has(id): rp.call("_on_pick", id)
	await a.wait(4)
	a.expect("Relic popup", rp, "EQUIP", "primary")
	rp.call("close")
	await a.clean()


func t_modes() -> void:
	a.rich_save({"all_cleared": true})
	var home: MainHome = await a.make_home("MODES")
	a.screen("Modes tab (every mode open)", home.modes_view, false)
	var tr: Dictionary = TreasureRun.store()
	tr["ads"] = 0; tr["used"] = int(TreasureRun.cfg().get("mapsPerDay", 1))   # the day's maps are used, the ad map is not
	home.modes_view.refresh()
	await a.wait(6)
	(home.modes_view.tiles["TREASURE"] as Button).pressed.emit()
	await a.wait(8)
	var info: Node = a.last_of(home.popup_host, "ModeInfoDialog")
	a.screen("Mode rules (a map to win with an ad)", info)
	a.expect("Mode rules", info, "+1 MAP", "reward")
	info.call("close")
	await a.wait(4)
	a.screen("Modes tab (a Treasure map to win with an ad)", home.modes_view, false)
	a.sm.reset_save()
	home.queue_free()
	await a.wait(4)
	home = await a.make_home("MODES")
	a.screen("Modes tab (all locked)", home.modes_view, false)
	a.chk("Modes tab: a locked mode tells what opens it", home.modes_view.tiles.values().all(func(t: ModeTile) -> bool: return not t.can_start and t.lock_label.text.begins_with("CLEAR ")))
	home.queue_free()
	await a.wait(4)
	a.rich_save()
	home = await a.make_home("ARCHIVE")
	a.screen("Archive tab", home.archive_view, false)
	ArchiveBook.note_met("enemy_malvok")
	home._open_archive("MONSTERS")
	await a.wait(8)
	var shelf: ArchiveShelf = home.popup_host.get_child(home.popup_host.get_child_count() - 1) as ArchiveShelf
	a.screen("Archive: the monsters", shelf, true)
	shelf.read("enemy_malvok")
	await a.wait(8)
	var page: ArchiveEntry = shelf.get_child(shelf.get_child_count() - 1) as ArchiveEntry
	a.chk("Archive page: CLAIM is primary", Audit.role_of(page.claim_btn) == "primary")
	a.screen("Archive: the page of an enemy", page, true)
	shelf.queue_free()
	await a.wait(4)
	for section: String in ["FEATS", "RECORDS", "LEXICON", "CHRONICLE", "RELICS", "PRACTICE"]:
		home._open_archive(section)
		await a.wait(8)
		var top: GearSheet = home.popup_host.get_child(home.popup_host.get_child_count() - 1) as GearSheet
		a.screen("Archive: %s" % section, top, false)
		a.chk("Archive: %s: BACK stands beside the title" % section, top.find_child("BackBtn", true, false) != null)
		if section == "PRACTICE":
			(top as ArchiveShelf).read("enemy_malvok")
			await a.wait(8)
			a.screen("Archive: the attacks to train", top.get_child(top.get_child_count() - 1), true)
		top.queue_free()
		await a.wait(4)
	await a.clean()


func _sheet(home: MainHome, cls: String, opener: Callable) -> Node:
	opener.call()
	await a.wait(26)
	return a.last_of(home.popup_host, cls)


func _picked(sh: BossRushSheet, id: String) -> Button:
	sh.pick(id)
	return sh.find_child("RushGo_" + id, true, false) as Button


func t_sheets() -> void:
	a.rich_save({"all_cleared": true})
	var home: MainHome = await a.make_home("MODES")
	var modes: ModesTab = home.modes_view
	var sh: Node = await _sheet(home, "BountySheet", modes.open_bounty)
	a.screen("Bounty sheet", sh, false)
	a.chk("Bounty sheet: BACK stands beside the title", sh.find_child("BackBtn", true, false) != null)
	a.expect("Bounty sheet", sh, "FIGHT", "primary")
	sh.call("_on_close")
	await a.wait(6)
	sh = await _sheet(home, "BossRushSheet", modes.open_bossrush)
	a.screen("Boss Rush sheet", sh, false)
	a.chk("Boss Rush sheet: BACK stands beside the title", sh.find_child("BackBtn", true, false) != null)
	a.expect("Boss Rush sheet", sh, "CHALLENGE", "primary")
	var st: Dictionary = BossRushRun.store()
	(st["first"] as Array).append("NORMAL"); (st["claimed"] as Array).append("NORMAL"); (st["best"] as Dictionary)["NORMAL"] = 4
	sh.call("_on_close")
	await a.wait(6)
	modes.refresh()
	sh = await _sheet(home, "BossRushSheet", modes.open_bossrush)
	a.screen("Boss Rush sheet, a week claimed (that CHALLENGE is the plain secondary)", sh, false)
	a.chk("Boss Rush sheet: a claimed week keeps a secondary CHALLENGE, an open one stays primary", Audit.role_of(_picked(sh as BossRushSheet, "NORMAL")) == "secondary" and Audit.role_of(_picked(sh as BossRushSheet, "BRUTAL")) == "primary")
	sh.call("_on_close")
	await a.wait(6)
	sh = await _sheet(home, "TrialSheet", modes.open_trial)
	a.screen("Trial sheet", sh, false)
	a.chk("Trial sheet: BACK stands beside the title", sh.find_child("BackBtn", true, false) != null)
	a.expect("Trial sheet", sh, "FIGHT", "primary")
	sh.call("_on_close")
	await a.wait(6)
	var trial: Dictionary = TrialRun.store()
	trial["losses"] = TrialRun.tries_left() + int(trial["losses"])   # no tries left: FIGHT locks and +1 TRY [WATCH AD] shows
	modes.refresh()
	sh = await _sheet(home, "TrialSheet", modes.open_trial)
	a.screen("Trial sheet, no tries left", sh, false)
	a.chk("Trial sheet: one more try is reward", Audit.role_of(sh.find_child("TrialAdBtn", true, false) as Button) == "reward")
	sh.call("_on_close")
	await a.wait(6)
	modes.call("_on_treasure")
	await a.wait(26)
	sh = a.last_of(home.popup_host, "TreasureSheet")
	a.screen("Treasure sheet", sh)
	a.chk("Treasure sheet: BACK stands beside the title", sh.find_child("BackBtn", true, false) != null)
	a.expect("Treasure sheet", sh, "START HUNT", "primary")
	sh.call("_on_close" if sh.has_method("_on_close") else "queue_free")
	await a.wait(6)
	home.queue_free()
	await a.wait(4)
	a.rich_save()
	home = await a.make_home()
	home.call("_open_cursed_picker")
	await a.wait(24)
	sh = a.last_of(home.popup_host, "CursedPicker")
	a.screen("Cursed picker", sh)
	a.chk("Cursed picker: BACK stands beside the title", sh.find_child("BackBtn", true, false) != null)
	a.expect("Cursed picker", sh, "PICK A CURSE", "special")
	sh.call("_on_close")
	await a.clean()
