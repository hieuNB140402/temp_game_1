extends SceneTree
## The harvest of a claim outside a fight (Harvest): every place that pays starts one, the number shown runs from the old one to the save's and never past it,
## and closing, tapping fast or spending in the middle leaves every chip at the save's number.   --fixed-fps 60

var sm: Node
var im: Node
var home: MainHome
var fails: int = 0
var checks: int = 0


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok: fails += 1; print("FAIL: ", what)


func _initialize() -> void:
	await _wait(2)
	sm = root.get_node("SaveManager"); im = root.get_node("InventoryManager")
	sm.save_path = "user://test_harvest.dat"
	sm.reset_save()
	home = load("res://scenes/home/MainHome.tscn").instantiate() as MainHome
	root.add_child(home)
	current_scene = home
	await _wait(8)
	await _afk()
	await _boost()
	await _daily()
	await _quests()
	await _archive()
	await _shop()
	await _relief()
	await _sounds()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("test_harvest: %d checks, %d failures" % [checks, fails])
	quit(1 if fails > 0 else 0)


func _wait(n: int) -> void:
	for i: int in range(n): await process_frame


func _live() -> Harvest: return Harvest._live if is_instance_valid(Harvest._live) else null
func _have(cur: String) -> int: return int(sm.call("get_currency", cur))
func _digits(t: String) -> int: return int(t.replace(",", "").replace(".", "").replace("×", "").replace("+", ""))
func _gold_reads(n: int) -> bool: return home.top_bar.gold_chip.value_label.text == UiKit.fmt_short(n)   # the top bar writes 12,345 as 12.3K
func _gems_reads(n: int) -> bool: return home.top_bar.gems_chip.value_label.text == UiKit.fmt_short(n)


## A harvest runs for `want` and nothing else; it ends by itself with every chip right.
func _follow(what: String, want: Array[String], was: Dictionary) -> void:
	var h: Harvest = _live()
	_check(h != null, what + ": plays")
	if h == null: return
	var kinds: Array = h.slots.keys()
	kinds.sort(); want.sort()
	_check(kinds == want, "%s: brings %s, wanted %s" % [what, kinds, want])
	for cur: String in want:
		_check(roundi((h.slots[cur] as Harvest.Slot).n) == int(was.get(cur, 0)), "%s: %s starts at the old number" % [what, cur])
	var last: Dictionary = {}
	var guard: int = 0
	var chips: Dictionary = {}
	for cur: String in want: chips[cur] = (h.slots[cur] as Harvest.Slot).chip
	var ran: bool = true
	while is_instance_valid(h) and not h.is_queued_for_deletion() and guard < 400:
		for cur: String in h.slots:
			var n: float = (h.slots[cur] as Harvest.Slot).n
			ran = ran and n >= float(last.get(cur, 0.0)) and n <= float(int(Harvest.purse()[cur]))
			last[cur] = n
		guard += 1
		await process_frame
	_check(ran, what + ": the numbers only rise, never past the save")
	_check(guard < 240, "%s: over in time (%d frames)" % [what, guard])
	for cur: String in want: _check(int(last.get(cur, -1)) == int(Harvest.purse()[cur]), "%s: %s ends at the save" % [what, cur])
	for cur: String in chips:
		if is_instance_valid(chips[cur]): _check((chips[cur] as Control).z_index == 0 and (chips[cur] as Control).scale == Vector2.ONE, "%s: the %s chip is put back" % [what, cur])
	await _wait(2)
	_check(_gold_reads(_have("gold")) and _gems_reads(_have("gems")), what + ": the top bar is right")


func _popup(key: String, path: String) -> Control:
	home.call("_open_popup", key, path)
	await _wait(4)
	return (home.get("_popups") as Dictionary)[key] as Control


func _afk() -> void:
	var pop: Control = await _popup("afk", "res://scenes/home/AFKChestPopup.tscn")
	var ago: Callable = func() -> void: (sm.data["afkRewards"] as Dictionary)["lastClaimTimestamp"] = int(sm.call("get_now_unix")) - 6 * 3600
	ago.call()
	var was: Dictionary = Harvest.purse()
	pop.call("_on_claim")
	_check(_gold_reads(int(was["gold"])), "the top bar still shows the old gold as the icons leave")
	await _follow("AFK", ["gold", "upgradeStones"], was)
	was = Harvest.purse()
	pop.set("_waiting_ad", true)
	pop.call("_on_ad_rewarded", "afk_fast_forward")
	await _follow("AFK ad", ["gold"], was)
	ago.call()   # closed in the middle
	pop.call("_on_claim")
	await _wait(25)
	pop.visible = false
	await _wait(3)
	_check(_live() == null, "closing the board ends the harvest")
	_check(_gold_reads(_have("gold")), "closed in the middle: the gold is right")
	pop.visible = true
	ago.call()   # gold spent in the middle
	pop.call("_on_claim")
	await _wait(10)
	sm.call("spend_currency", "gold", _have("gold"))
	await _wait(3)
	_check(_gold_reads(0), "spent in the middle: never more than the save (%s)" % home.top_bar.gold_chip.value_label.text)
	await _wait(120)
	_check(_gold_reads(_have("gold")), "spent in the middle: right at the end")
	pop.call("_on_claim")   # nothing gathered: nothing plays
	_check(_live() == null, "nothing paid, nothing plays")
	pop.visible = false


func _boost() -> void:
	home.call("_open_boost", "gems")
	await _wait(4)
	var pop: AdBoostPopup = (home.get("_popups") as Dictionary)["boost"] as AdBoostPopup
	var was: Dictionary = Harvest.purse()
	pop.set("_waiting", true)
	pop.call("_on_ad_rewarded", pop.get("_offer"))
	await _follow("the + of the wallet", ["gems"], was)
	pop.visible = false


func _login(day: int, total: int, gifts: int) -> void:
	sm.data["dailyLogin"] = {"currentDay": day, "total": total, "calendars": 1, "milestones": gifts, "lastClaimDayKey": "", "lastClaimTimestamp": 0}


func _daily() -> void:
	_login(14, 13, 1)
	var pop: Control = await _popup("daily", "res://scenes/home/DailyLoginPopup.tscn")
	var was: Dictionary = Harvest.purse()
	pop.call("_claim", false)
	await _follow("Daily, two gifts", ["goldenKeys", "standardKeys"], was)
	was = Harvest.purse()
	pop.call("_on_milestone")
	await _follow("the days' gift", ["standardKeys"], was)
	for kind: String in ["RELIC", "GEAR", "CURRENCY"]:
		_login(28, 27, 2)
		pop.call("refresh")
		was = Harvest.purse()
		pop.call("_claim", false, kind)
		await _follow("day 28, " + kind, [str({"RELIC": "relic", "GEAR": "gear", "CURRENCY": "gems"}[kind])], was)
	pop.visible = false


func _quests() -> void:
	for t: Dictionary in DailyTasks.list(): DailyTasks.note(str(t["id"]), 999)
	sm.data["claimedQuests"] = {}
	for k: String in ["1:1", "1:2", "1:3", "1:4", "1:5", "1:6", "1:7", "1:8", "1:9", "1:10"]: ((sm.data["progression"] as Dictionary)["clearedStages"] as Dictionary)[k] = true
	var pop: Control = await _popup("quests", "res://scenes/home/QuestsPopup.tscn")
	var was: Dictionary = Harvest.purse()
	for i: int in range(3): pop.call("_claim_chest", i)   # three at once, faster than any finger
	await _follow("three chests at once", ["gems", "gold", "hellEmber"], was)
	for q: Dictionary in NextGoalBar.quests():
		if not str(q["id"]) in ["q_clear_1", "q_clear_10"]: continue
		was = Harvest.purse()
		pop.call("_claim_quest", q)
		await _follow("milestone " + str(q["id"]), [str(q["currency"])], was)
	var wallet: Dictionary = pop.get("_wallet") as Dictionary
	for cur: String in wallet: _check((wallet[cur] as CostChip).value_label.text == UiKit.fmt_short(_have(cur)), "QUESTS shows the save's " + cur)
	pop.visible = false


func _archive() -> void:
	home.switch_tab("ARCHIVE")
	var page := ArchiveEntry.new()
	home.popup_host.add_child(page)
	page.open_for("HEROES", "hero_aldric_veyr")
	await _wait(4)
	var was: Dictionary = Harvest.purse()
	(page.find_child("Take_Goal0", true, false) as Button).pressed.emit()
	await _follow("one gift of a page of the ARCHIVE", ["gems", "gold"], was)
	((sm.data["archive"] as Dictionary)["wins"] as Dictionary)["hero_aldric_veyr"] = 500
	page.refresh()
	was = Harvest.purse()
	page.claim_btn.pressed.emit()
	await _follow("a page of the ARCHIVE", ["gems", "gold"], was)
	page.close()
	await _wait(2)
	((sm.data["archive"] as Dictionary)["stats"] as Dictionary)["wins"] = 5000
	var feats := ArchiveFeats.new()
	home.popup_host.add_child(feats)
	feats.open_for("FEATS")
	await _wait(4)
	was = Harvest.purse()
	feats.call("_on_claim")
	_check(_live() != null, "achievements: plays")
	await _wait(8)
	feats.close()   # the page itself goes
	await _wait(3)
	_check(_live() == null and _gold_reads(_have("gold")) and _gems_reads(_have("gems")), "the page closed in the middle: all is right")


func _shop() -> void:
	home.switch_tab("SHOP")
	var tab: ShopLootboxTab = home.shop_tab_host.get_child(0) as ShopLootboxTab
	sm.call("add_currency", "gems", 9000)
	sm.call("add_currency", "gold", 90000)
	await _wait(4)
	var was: Dictionary = Harvest.purse()
	tab.open_page("KEYS")
	await _wait(3)
	tab.call("_on_buy_keys", "normalKey", 5)
	await _follow("keys bought", ["standardKeys"], was)
	tab.open_page("REWARDS")
	await _wait(3)
	var r: ShopRewards = tab.get("_rewards") as ShopRewards
	was = Harvest.purse()
	r.set("_pending", "ad_daily_key")
	r.call("_on_ad_rewarded", "ad_daily_key")
	await _follow("a free reward", ["goldenKeys"], was)
	(sm.data["adMilestones"] as Dictionary)["weeklyAdsWatched"] = 3
	tab.refresh()
	await _wait(2)
	was = Harvest.purse()
	(r.find_child("WeeklyBtn_3", true, false) as Button).pressed.emit()
	await _follow("the weekly bonus", ["gems"], was)
	tab.open_page("CHESTS")
	await _wait(3)
	was = Harvest.purse()
	tab.call("_open_box", tab.shrine.box_id, "FALLBACK")
	await _wait(6)
	_check(_live() == null, "a chest waits for CONTINUE")
	(root.find_child("ChestShow", true, false) as ChestShow).close()
	await _follow("a chest", ["gear"], was)
	was = Harvest.purse()
	tab.call("_open_ten", tab.shrine.box_id, "FALLBACK")
	await _wait(6)
	_check(_live() == null, "ten chests wait for CONTINUE")
	(root.find_child("ChestShow", true, false) as ChestShow).close()
	_check(_live() != null and _live().bits.count_of("gear") == ChestTen.COUNT, "ten pieces fly")
	await _follow("ten chests", ["gear"], was)
	for i: int in range(3): tab.call("_open_box", tab.shrine.box_id, "FALLBACK"); await _wait(4)   # fast taps
	(root.find_child("ChestShow", true, false) as ChestShow).close()
	home.switch_tab("HOME")
	await _wait(3)
	_check(_live() == null and _gems_reads(_have("gems")), "leaving the Shop in the middle: the gems are right")


func _relief() -> void:
	var item: Dictionary = im.call("add_equipment_instance", "eq_sword_sr", 10, false)
	var up := UpgradeScreen.new()
	home.popup_host.add_child(up)
	var cost: Dictionary = im.call("get_upgrade_cost", str(item["instanceId"]))
	(sm.data["currencies"] as Dictionary)["upgradeStones"] = int(cost["upgradeStones"]) - 1
	up.open_for(str(item["instanceId"]))
	await _wait(6)
	var was: Dictionary = Harvest.purse()
	up.set("_pending_relief", str(item["instanceId"]))
	up.call("_on_ad_rewarded", "upgrade_relief_pack")
	await _follow("the relief pack", ["upgradeStones"], was)
	up.close()


## Each kind is heard as itself, a heap does not pile up, and the sounds go with the harvest and with the volume (HarvestSound).
func _sounds() -> void:
	Harvest.finish()
	var am: Node = root.get_node("AudioManager")
	var map: Dictionary = (root.get_node("DataManager").call("get_audio_map") as Dictionary)["harvest"] as Dictionary
	var land: Dictionary = map["land"] as Dictionary
	for cur: String in HarvestBits.SPARK: _check(land.has(cur), "sound: %s has one" % cur)
	var keys: Array = [map["leave"], map["chainDown"], map["chainUp"]]
	for l: Array in land.values(): keys.append_array(l)
	for k: String in keys: _check(not (am.call("sound", k) as Dictionary).is_empty(), "sound: %s is loaded" % k)
	am.set("muted", false)
	am.call("set_sfx_volume", 0.8)
	home.switch_tab("HOME")
	await _wait(4)
	var middle := Rect2(400.0, 900.0, 200.0, 100.0)
	for cur: String in ["gold", "gems", "upgradeStones", "standardKeys", "goldenKeys", "hellEmber"]:
		var was: Dictionary = Harvest.purse()
		sm.call("add_currency", cur, 40)
		Harvest.play(home, middle, was, {"gold": home.top_bar.gold_chip, "gems": home.top_bar.gems_chip})
		var snd: HarvestSound = _live().sound
		_check(snd.played == ([map["leave"]] if cur in ["gold", "gems"] else [map["leave"], map["chainDown"]]) or snd.played == [map["chainDown"], map["leave"]], "sound: %s leaves (%s)" % [cur, snd.played])
		for i: int in range(80): await process_frame
		var heard: Array = snd.played.filter(func(k: String) -> bool: return (land[cur] as Array).has(k))
		_check(heard.size() >= 2 and heard.size() <= 7, "sound: eight %s are heard %d times" % [cur, heard.size()])
		_check(snd.played.all(func(k: String) -> bool: return k in land[cur] or k in [map["leave"], map["chainDown"], map["chainUp"]]), "sound: nothing else with %s" % cur)
		_check(snd.get_child_count() == HarvestSound.VOICES, "sound: a set number of voices")
		Harvest.finish()
		await _wait(2)
		_check(not is_instance_valid(snd), "sound: gone with the harvest")
	am.call("set_sfx_volume", 0.0)
	var before: Dictionary = Harvest.purse()
	sm.call("add_currency", "gold", 40)
	Harvest.play(home, middle, before, {"gold": home.top_bar.gold_chip})
	var quiet: HarvestSound = _live().sound
	await _wait(60)
	_check(quiet.played.is_empty(), "sound: silent at volume 0")
	Harvest.finish()
	am.call("set_sfx_volume", 0.8)
