extends SceneTree
## The Daily Login calendar (28 days, the pick on day 28, the gifts for total days) and the daily tasks.
##   godot --headless --path . -s tests/test_daily.gd        (prints DAILYTEST pass=N fail=M)
const DAY: int = 86400

var ok: int = 0
var bad: int = 0
var sm: Node
var rs: Node


func _initialize() -> void: _run.call_deferred()


func chk(what: String, good: bool) -> void:
	if good: ok += 1
	else: bad += 1; print("FAIL ", what)


func cur(c: String) -> int: return int(sm.call("get_currency", c))
func tasks_of(ids: Array) -> void: DailyTasks._today()["ids"] = ids


func _run() -> void:
	sm = root.get_node("SaveManager"); rs = root.get_node("RetentionSystem")
	sm.set("save_path", "user://test_daily_tmp.dat")
	var t0: int = int(Time.get_unix_time_from_system())
	sm.call("reset_save", t0)
	calendar(t0)
	old_save(t0)
	milestones(t0)
	tasks()
	await screens()
	await quests_screen()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_daily_tmp.dat"))
	print("DAILYTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func calendar(t0: int) -> void:
	var before: Dictionary = (sm.call("get_currencies") as Dictionary).duplicate()
	var want: Dictionary = {}
	var t: int = t0
	for i: int in 27:
		var row: Dictionary = Economy.daily_login_days(1)[i]
		for r: Dictionary in ([row, row["extra"]] if row.has("extra") else [row]): want[r["currency"]] = int(want.get(r["currency"], 0)) + int(r["amount"])
		if i == 9: t += 5 * DAY   # five days away: nothing is lost
		chk("day %d is claimed" % (i + 1), int((rs.call("claim_daily_login", false, t) as Dictionary).get("claimedDay", 0)) == i + 1)
		t += DAY
	var paid: bool = true
	for c: String in want: paid = paid and cur(c) - int(before.get(c, 0)) == int(want[c])
	chk("27 days pay the rows and their extras", paid)
	chk("day 28 is not claimed without a choice", not bool((rs.call("claim_daily_login", false, t) as Dictionary)["claimed"]) and int((rs.call("get_daily_login_status", t) as Dictionary)["total"]) == 27)
	var relics: int = RelicVault.owned_ids().size()
	var res: Dictionary = rs.call("claim_daily_login", true, t, "RELIC")
	chk("the Relic is a new one, and the ad does not double a choice", res.has("relic") and RelicVault.owned_ids().size() == relics + 1)
	var st: Dictionary = rs.call("get_daily_login_status", t)
	chk("then calendar 2 starts on day 1, 28 days in all", int(st["calendar"]) == 2 and int(st["currentDay"]) == 1 and int(st["total"]) == 28 and not bool(st["canClaim"]))
	sm.get("data")["dailyLogin"]["currentDay"] = 28
	var gear: Dictionary = (rs.call("claim_daily_login", false, t + DAY, "GEAR") as Dictionary)["item"]
	var g1: int = 0; var g2: int = 0
	for i: int in 5:
		for r: Dictionary in [Economy.daily_login_days(1)[i], Economy.daily_login_days(1)[i].get("extra", {})]: if str(r.get("currency", "")) == "gems": g1 += int(r["amount"])
		if str(Economy.daily_login_days(2)[i]["currency"]) == "gems": g2 += int(Economy.daily_login_days(2)[i]["amount"])
	chk("only the first calendar has the 480 newcomer Gems", g1 == g2 + 480 and not Economy.daily_login_days(2)[0].has("extra"))
	chk("the gear is rank SS", str(root.get_node("InventoryManager").call("rank_of", gear)) == "SS")
	for r: Dictionary in root.get_node("DataManager").call("get_all_relics"): RelicVault.grant(str(r["id"]), false)
	chk("with every Relic owned that choice closes", rs.call("daily_picks") == ["GEAR", "CURRENCY"])


func old_save(t0: int) -> void:
	sm.call("reset_save", t0)
	sm.get("data")["dailyLogin"] = {"currentDay": 5, "lastClaimDayKey": "", "lastClaimTimestamp": 0}
	(sm.get("data") as Dictionary).erase("dailyTasks")
	var st: Dictionary = rs.call("get_daily_login_status", t0)
	chk("an older save goes on from its day with the days it claimed", int(st["currentDay"]) == 5 and int(st["total"]) == 4 and int(st["calendar"]) == 1)
	chk("and gets its tasks", DailyTasks.list().size() == 5)


func milestones(t0: int) -> void:
	sm.call("reset_save", t0)
	var d: Dictionary = sm.get("data")["dailyLogin"]
	d["total"] = 6
	chk("day 6: the 7-day gift waits", not bool((rs.call("claim_login_milestone", t0) as Dictionary)["claimed"]))
	d["total"] = 14
	var g: int = cur("standardKeys")
	chk("both gifts passed are paid, one after the other", int((rs.call("claim_login_milestone", t0) as Dictionary)["days"]) == 7 and int((rs.call("claim_login_milestone", t0) as Dictionary)["days"]) == 14 and cur("standardKeys") == g + 8)
	chk("and not a third", not bool((rs.call("claim_login_milestone", t0) as Dictionary)["claimed"]))
	d["total"] = 365; d["milestones"] = 6
	chk("365 days give rank SSS gear", str(root.get_node("InventoryManager").call("rank_of", (rs.call("claim_login_milestone", t0) as Dictionary)["item"])) == "SSS")
	chk("after the last one a gift comes every 100 days", int((rs.call("get_daily_login_status", t0) as Dictionary)["milestone"]["days"]) == 465)


func tasks() -> void:
	sm.call("reset_save", int(Time.get_unix_time_from_system()))
	var seen: Dictionary = {}
	var fine: bool = true
	for i: int in 200:
		var ids: Array[String] = DailyTasks.draw("d%d" % i)
		fine = fine and ids.size() == 5 and not ids.has("mode_win")
		for id: String in ids: seen[id] = true
	chk("five tasks every day, no mode task while no mode is open, and every other task comes up", fine and seen.size() == (DailyTasks.cfg()["pool"] as Array).size() - 1)
	chk("the same day draws the same tasks", DailyTasks.draw("x") == DailyTasks.draw("x"))
	tasks_of(["win_fights", "perfect", "flawless", "elite", "upgrade"])
	DailyTasks.note_fight(false, "", {"perfectParry": 3, "hits": 2})
	DailyTasks.note_fight(true, "ELITE", {"perfectParry": 2, "perfectDodge": 3})
	var by: Dictionary = {}
	for t: Dictionary in DailyTasks.list(): by[t["id"]] = t
	chk("a lost fight counts its Perfects but no win", int(by["perfect"]["have"]) == 8 and int(by["win_fights"]["have"]) == 1 and bool(by["flawless"]["done"]) and int(by["elite"]["have"]) == 1)
	chk("40 points open two chests, once each", DailyTasks.points() == 40 and bool(DailyTasks.claim(0)["claimed"]) and not bool(DailyTasks.claim(0)["claimed"]) and DailyTasks.has_waiting() and bool(DailyTasks.claim(1)["claimed"]) and not DailyTasks.has_waiting() and not bool(DailyTasks.claim(2)["claimed"]))
	sm.call("save_game"); sm.call("load_game")
	chk("a chest taken stays taken after a load", DailyTasks.chest_state(0) == "open" and DailyTasks.points() == 40)
	sm.get("data")["dailyTasks"]["day"] = "2000-01-01"
	chk("a new day starts at 0 with its chests shut", DailyTasks.points() == 0 and DailyTasks.chest_state(0) == "locked")
	tasks_of(["afk", "upgrade", "chest", "win_fights", "parry"])
	sm.get("data")["afkRewards"]["lastClaimTimestamp"] = int(Time.get_unix_time_from_system()) - 7200
	rs.call("claim_afk_rewards")
	for c: String in ["gold", "upgradeStones", "standardKeys"]: sm.call("add_currency", c, 5000, false)
	var im: Node = root.get_node("InventoryManager")
	im.call("open_lootbox", "box_standard")
	im.call("upgrade_item", str((im.call("get_inventory") as Array)[0]["instanceId"]))
	chk("the AFK chest, a chest and an upgrade count", DailyTasks.points() == 60)


func screens() -> void:
	sm.call("reset_save", int(Time.get_unix_time_from_system()))
	var pop: Control = (load("res://scenes/home/DailyLoginPopup.tscn") as PackedScene).instantiate() as Control
	root.add_child(pop)
	await process_frame
	pop.get("claim_btn").pressed.emit()
	chk("CLAIM takes day 1 and locks", int(sm.get("data")["dailyLogin"]["currentDay"]) == 2 and (pop.get("claim_btn") as Button).disabled)
	chk("28 days on one page, then the time until the next gift instead of the buttons", (pop.get("_cells") as Array).size() == 28 and not (pop.get("claim_btn") as Button).is_visible_in_tree() and (pop.get("time_lbl") as Label).is_visible_in_tree() and not (pop.get("time_lbl") as Label).text.is_empty())
	chk("day 1 is ticked, day 2 is next", (pop.get("_cells")[0] as DayCell).state == DayCell.PAST and (pop.get("_cells")[1] as DayCell).state == DayCell.NEXT)
	pop.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	chk("the phone's Back closes the page", not pop.visible)
	pop.visible = true
	sm.get("data")["dailyLogin"] = {"currentDay": 28, "lastClaimDayKey": "", "lastClaimTimestamp": 0, "total": 27, "calendars": 0, "milestones": 2}
	pop.call("refresh")
	pop.get("claim_btn").pressed.emit()
	await process_frame
	var dialog: Node = pop.get_child(-1)
	chk("day 28 asks first and hides the ad", dialog is DailyPickDialog and not (pop.get("double_btn") as Button).visible and int(sm.get("data")["dailyLogin"]["total"]) == 27)
	chk("three cards, TAKE is shut until one is lit", dialog.find_children("*", "PickCard", true, false).size() == 3 and (dialog as DailyPickDialog).take_btn.disabled)
	var full: DailyPickDialog = DailyPickDialog.make({"currency": "gems", "amount": 300}, ["GEAR", "CURRENCY"])
	pop.add_child(full)
	await process_frame
	chk("with every Relic owned its card is shut", (full.find_child("RELIC", true, false) as PickCard).disabled and not (full.find_child("GEAR", true, false) as PickCard).disabled)
	pop.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)   # Back closes the choice first, not the page
	chk("Back over the choice leaves the page open", pop.visible)
	full.queue_free()
	(pop.get("claim_btn") as Button).pressed.emit()
	await process_frame
	dialog = pop.get_child(-1) as Control
	(dialog.find_child("GEAR", true, false) as Button).pressed.emit()
	chk("a tap only lights a card: nothing is taken yet", int(sm.get("data")["dailyLogin"]["total"]) == 27 and not (dialog as DailyPickDialog).take_btn.disabled)
	(dialog as DailyPickDialog).take_btn.pressed.emit()
	chk("the choice pays and is named", int(sm.get("data")["dailyLogin"]["calendars"]) == 1 and (pop.get("status_lbl") as Label).text.contains("(SS)"))
	pop.queue_free()
	await process_frame


## The QUESTS screen: what stands on the plinth, what has a CLAIM, and that a claim pays once.
func quests_screen() -> void:
	sm.call("reset_save", int(Time.get_unix_time_from_system()))
	tasks_of(["win_fights", "parry", "stagger", "clear_stage", "chest"])
	var pop: Control = (load("res://scenes/home/QuestsPopup.tscn") as PackedScene).instantiate() as Control
	root.add_child(pop)
	await process_frame
	var altar: QuestAltar = pop.get("altar") as QuestAltar
	chk("a new day: the first chest on the plinth, one task missing, no CLAIM anywhere", altar.at == 0 and not altar.claim_btn.visible and altar.hint.text == Loc.n("%d MORE TASK TO OPEN IT", "%d MORE TASKS TO OPEN IT", 1) and (pop.get("miles") as Array).all(func(c: QuestCard) -> bool: return c.claim_btn == null))
	chk("five task cards and six milestones", (pop.get("tasks") as Array).size() == 5 and (pop.get("miles") as Array).size() == 6)
	for id: String in ["win_fights", "parry"]: DailyTasks.note(id, 99)
	pop.call("refresh")
	var gold: int = int(sm.call("get_currency", "gold"))
	altar.claim_btn.pressed.emit()
	chk("CLAIM pays the first chest and brings the second, ready too", int(sm.call("get_currency", "gold")) == gold + int((DailyTasks.chests()[0] as Dictionary)["amount"]) and altar.at == 1 and altar.claim_btn.visible)
	altar.claim_btn.pressed.emit()
	chk("the last chest asks for two more tasks", altar.at == 2 and not altar.claim_btn.visible and altar.hint.text == Loc.n("%d MORE TASK TO OPEN IT", "%d MORE TASKS TO OPEN IT", 2))
	for id: String in ["stagger", "clear_stage"]: DailyTasks.note(id, 99)
	pop.call("refresh")
	altar.claim_btn.pressed.emit()
	chk("after the last one the day is over", altar.hint.visible and altar.hint.text == "COME BACK TOMORROW" and not DailyTasks.has_waiting())
	sm.get("data")["progression"]["clearedStages"]["1:1"] = 1
	pop.call("refresh")
	gold = int(sm.call("get_currency", "gold"))
	var mile: QuestCard = (pop.get("miles") as Array)[0] as QuestCard
	mile.claim_btn.pressed.emit()
	mile.claim_pressed.emit()
	chk("a milestone pays once and shuts", int(sm.call("get_currency", "gold")) == gold + 1500 and ((pop.get("miles") as Array)[0] as QuestCard).claim_btn == null)
	pop.size = Vector2(1080.0, 1920.0)
	Loc.apply_env()   # BLADE_LANG=vi: the longer words
	var tight: Array[String] = []
	var pool: Array = DailyTasks.cfg()["pool"] as Array
	for i: int in range(0, pool.size(), 5):
		tasks_of(pool.slice(mini(i, pool.size() - 5)).slice(0, 5).map(func(t: Dictionary) -> String: return str(t["id"])))
		pop.call("refresh")
		for f: int in 4: await process_frame
		for c: QuestCard in (pop.get("tasks") as Array) + (pop.get("miles") as Array):
			var box: Control = c.get("_text") as Control
			if (box.get_child(0) as Label).get_minimum_size().y > box.size.y + 0.5: tight.append(str(c.name))
	chk("every task of the pool and every milestone fits its card %s" % str(tight), tight.is_empty())
	pop.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	chk("the phone's Back closes it", not pop.visible)
	pop.queue_free()
	await process_frame
