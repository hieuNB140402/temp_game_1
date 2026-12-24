extends SceneTree
## Phase 3 (economy): every economy number is data/economy.json (docs/ai_specs/03_data_and_signals.md). The file loads, the start wallet,
## the AFK rate by the stage's place in the campaign list, the Daily Login table, the ad offers and tiers (a data-added golden key offer
## pays), the gear upgrade cost and cap, the gear roll by the stage's equipmentDropChance, the chest-ad gate and the hero trial's end.
##   godot --headless --path . -s tests/test_economy.gd        (prints ECONOMYTEST pass=N fail=M)
const ALD: String = "hero_aldric_veyr"
const HELL: String = "hero_hellfire_samurai"

var ok: int = 0
var bad: int = 0
var sm: Node
var rs: Node
var im: Node
var dm: Node
var em: Node
var t0: int = 0


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func near(a: float, b: float, eps: float = 0.0001) -> bool:
	return absf(a - b) <= eps


func cur(key: String) -> int:
	return int(sm.call("get_currency", key))


## A new save and the data as the file has it (a section bends the data; the next one starts again from the file). `base`: the save's clock.
func fresh(base: int = -1) -> void:
	dm.call("reload_all")
	sm.reset_save(base if base > 0 else t0)


func _initialize() -> void:
	for _i: int in range(2): await process_frame
	sm = root.get_node("SaveManager"); rs = root.get_node("RetentionSystem"); im = root.get_node("InventoryManager"); dm = root.get_node("DataManager"); em = root.get_node("ExpeditionManager")
	sm.save_path = "user://test_economy_tmp.dat"
	GameClock.tz_override = 0
	t0 = (int(Time.get_unix_time_from_system()) / 86400 + 1) * 86400 + 3600   # tomorrow 01:00 (UTC, tz_override 0): a fixed hour, so no day turns in a section
	test_pinned()
	test_data()
	test_afk()
	test_login_and_ads()
	test_upgrade()
	test_gear_roll()
	test_chest_ad_gate()
	test_hero_trial()
	await test_popups()
	dm.call("reload_all")
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_economy_tmp.dat"))
	print("ECONOMYTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


## The numbers of the economy sim (Phase 3, docs/ai_specs/12_economy.md, tools/sim/apply_economy.py). When the economy is retuned this block
## is the one to update; every other check below reads the data.
func test_pinned() -> void:
	fresh()
	var e: Dictionary = dm.call("get_economy")
	chk("start wallet 250 / 60 / 5 / 1 / 0 / 0", Economy.start_wallet() == {"gold": 250, "gems": 60, "upgradeStones": 5, "standardKeys": 1, "goldenKeys": 0, "hellEmber": 0})
	var a: Dictionary = e["afk"]
	chk("AFK: 12 h, Fast Forward is the Gold ad offer, 0.3 + 0.11 Gold and 0.01 + 0.003 Stones a minute per stage", int(a["maxSeconds"]) == 43200 and Economy.fast_forward_offer_id() == "ad_daily_gold" and near(float(a["goldPerMinBase"]), 0.3) and near(float(a["goldPerMinPerStage"]), 0.11) and near(float(a["stonesPerMinBase"]), 0.01) and near(float(a["stonesPerMinPerStage"]), 0.003))
	var sums: Dictionary = {}
	for row: Dictionary in Economy.daily_login_days():
		for r: Dictionary in ([row, row["extra"]] if row.has("extra") else [row]): sums[r["currency"]] = int(sums.get(r["currency"], 0)) + int(r["amount"])
	chk("Daily Login: 28 days pay 24500 Gold, 110 Stones, 1010 Gems, 12 keys and 4 golden keys, x2 with the ad", sums == {"gold": 24500, "upgradeStones": 110, "gems": 1010, "standardKeys": 12, "goldenKeys": 4} and Economy.daily_login_multiplier() == 2)
	var offers: Array = []
	for o: Dictionary in Economy.daily_ad_offers():
		offers.append("%s %s %d x%d" % [o["id"], o["currency"], int(o["amount"]), int(o["limitPerDay"])])
	chk("ad offers: Gold 1000 x3, Gems 20 x3, a golden key x1 a day", offers == ["ad_daily_gold gold 1000 x3", "ad_daily_gems gems 20 x3", "ad_daily_key goldenKeys 1 x1"])
	var tiers: Array = []
	for t: Dictionary in Economy.weekly_ad_tiers():
		tiers.append("%d %s %d" % [int(t["ads"]), t["currency"], int(t["amount"])])
	chk("weekly tiers: 3 ads 60 Gems, 5 ads 2 keys, 10 ads 1 golden key, a 7 day window", tiers == ["3 gems 60", "5 standardKeys 2", "10 goldenKeys 1"] and Economy.weekly_window_seconds() == 604800)
	var up: Dictionary = e["upgrade"]
	chk("upgrade: 110 x level Gold, 2 + level Stones, cap 30 (no per-rank cap); relief 3 a day within 500 Gold and 10 Stones", int(up["goldPerLevel"]) == 110 and int(up["stonesBase"]) == 2 and int(up["stonesPerLevel"]) == 1 and int(up["maxLevel"]) == 30 and not up.has("maxLevelByRank") and Economy.relief() == {"perDay": 3, "maxMissingGold": 500, "maxMissingStones": 10})
	chk("stage run: fallback chance 0.45, 1 boss roll, 1 elite Stone, Blood Pact base 150 Gold and 8 Stones; hero trial 3600 s; the modes pay x0.5 Gold, x0.1 Stones, x0.4 Gems", near(float(e["stageRun"]["gearRollChance"]), 0.45) and int(e["stageRun"]["bossGearRolls"]) == 1 and Economy.elite_stones() == 1 and near(float(e["modeRewards"]["goldMult"]), 0.5) and near(float(e["modeRewards"]["stonesMult"]), 0.1) and near(float(e["modeRewards"]["gemsMult"]), 0.4) and Economy.blood_pact_fallback() == {"gold": 150, "upgradeStones": 8} and Economy.hero_trial_seconds() == 3600)


func test_data() -> void:
	fresh()
	var eco: Dictionary = dm.call("get_economy")
	chk("economy.json loads with its sections", not eco.is_empty() and eco.has("startWallet") and eco.has("afk") and eco.has("dailyLogin") and eco.has("dailyAdOffers") and eco.has("weeklyAdTiers") and eco.has("upgrade") and eco.has("stageRun") and eco.has("heroTrialSeconds"))
	chk("a new save holds the start wallet of the data, all six currencies", sm.data["currencies"] == Economy.start_wallet() and (sm.data["currencies"] as Dictionary).size() == 6)
	dm.call("get_economy")["startWallet"]["gold"] = 777
	sm.reset_save(t0)
	chk("the start wallet follows the data", cur("gold") == 777)
	fresh()
	var src: String = (load("res://autoload/SaveManager.gd") as GDScript).source_code + (load("res://autoload/RetentionSystem.gd") as GDScript).source_code
	chk("no AFK cap constant is left in the scripts", not src.contains("MAX_AFK_SECONDS") and not src.contains("43200") and not src.contains("DAILY_LOGIN_TABLE"))


func test_afk() -> void:
	fresh()
	var afk: Dictionary = dm.call("get_economy")["afk"]
	var cases: Array = [[1, 1, 1], [1, 10, 10], [2, 1, 11], [2, 5, 15], [3, 1, 16], [3, 5, 20]]   # chapter, stage, its place in the campaign list
	for c: Array in cases:
		sm.data["progression"]["highestChapter"] = int(c[0]); sm.data["progression"]["highestStage"] = int(c[1])
		var r: Dictionary = rs.call("get_afk_rates_per_minute")
		var want_g: float = float(afk["goldPerMinBase"]) + float(afk["goldPerMinPerStage"]) * float(int(c[2]) - 1)
		var want_s: float = float(afk["stonesPerMinBase"]) + float(afk["stonesPerMinPerStage"]) * float(int(c[2]) - 1)
		chk("AFK at %d-%d is place %d of the list: base + step x (place - 1)" % [c[0], c[1], c[2]], Economy.stage_position(int(c[0]), int(c[1])) == int(c[2]) and near(float(r["goldPerMin"]), want_g) and near(float(r["stonesPerMin"]), want_s))
	sm.data["progression"]["highestChapter"] = 2; sm.data["progression"]["highestStage"] = 5
	var g25: float = float(rs.call("get_afk_rates_per_minute")["goldPerMin"])
	sm.data["progression"]["highestChapter"] = 3; sm.data["progression"]["highestStage"] = 1
	chk("3-1 is one step above 2-5, not nine (the chapters are no longer counted as 10 stages)", near(float(rs.call("get_afk_rates_per_minute")["goldPerMin"]) - g25, float(afk["goldPerMinPerStage"])))
	chk("a stage that is not in the list counts the stages up to it", Economy.stage_position(1, 11) == 10 and Economy.stage_position(9, 9) == 30 and Economy.stage_position(0, 0) == 1)
	sm.data["progression"]["highestChapter"] = 1; sm.data["progression"]["highestStage"] = 10
	var rate: Dictionary = rs.call("get_afk_rates_per_minute")
	sm.data["afkRewards"]["lastClaimTimestamp"] = t0
	var hour: Dictionary = rs.call("preview_afk_rewards", t0 + 3600)
	chk("an hour pays 60 x the rate", int(hour["gold"]) == floori(60.0 * float(rate["goldPerMin"])) and int(hour["upgradeStones"]) == floori(60.0 * float(rate["stonesPerMin"])) and not bool(hour["capped"]))
	var cap: int = int(afk["maxSeconds"])
	var full: Dictionary = rs.call("preview_afk_rewards", t0 + 3 * cap)
	chk("the window stops at the cap", int(full["elapsedSeconds"]) == cap and bool(full["capped"]) and int(full["gold"]) == floori(float(cap) / 60.0 * float(rate["goldPerMin"])))
	afk["maxSeconds"] = 7200
	chk("the cap is data (2 h) in the save's own clock too", int(sm.call("get_afk_elapsed_seconds", t0 + 3 * cap)) == 7200 and bool((rs.call("preview_afk_rewards", t0 + 3 * cap) as Dictionary)["capped"]))
	afk["maxSeconds"] = cap
	var g0: int = cur("gold")
	var tf: int = t0 + 200000   # later than the previews above: the clock never goes back
	var offer: Dictionary = Economy.daily_ad_offer(Economy.fast_forward_offer_id())
	var ff: Dictionary = rs.call("claim_afk_fast_forward", tf)
	chk("Fast Forward pays the Gold ad offer", bool(ff["claimed"]) and int(ff["gold"]) == int(offer["amount"]) and cur("gold") == g0 + int(ff["gold"]))
	var per_day: int = int(offer["limitPerDay"])
	for i: int in range(1, per_day):
		rs.call("claim_afk_fast_forward", tf + i)
	chk("as many a day as the offer says (the same limit as the Home plus chip), then none", int(rs.call("get_fast_forward_remaining", tf + per_day)) == 0 and int(rs.call("get_daily_ad_offer_remaining", Economy.fast_forward_offer_id(), tf + per_day)) == 0 and not bool((rs.call("claim_afk_fast_forward", tf + per_day + 1) as Dictionary)["claimed"]))
	for raw: Dictionary in dm.call("get_economy")["dailyAdOffers"]:
		if str(raw["id"]) == Economy.fast_forward_offer_id():
			raw["limitPerDay"] = per_day + 1
	chk("the daily limit is data", int(rs.call("get_fast_forward_remaining", tf + per_day + 2)) == 1)


func test_login_and_ads() -> void:
	fresh()
	var days: Array[Dictionary] = Economy.daily_login_days(1)
	var want_labels: Array = []
	for row: Dictionary in days:
		want_labels.append(Economy.label(str(row["currency"]), int(row["amount"])))
	var labels: Array = []
	for row: Dictionary in (rs.call("get_daily_login_status", t0) as Dictionary)["table"]:
		labels.append(str(row["label"]))
	chk("the Daily Login table is the data's, 28 days, labelled from currency and amount", days.size() == 28 and labels == want_labels and Economy.label("standardKeys", 2) == "2 Normal Keys" and Economy.label("goldenKeys", 1) == "1 Special Key" and Economy.label("gems", 1) == "1 Gem" and Economy.label("upgradeStones", 10) == "10 Stones")
	var c1: Dictionary = rs.call("claim_daily_login", false, t0)
	chk("day 1 pays its amount and day 2 is next", bool(c1["claimed"]) and str(c1["currency"]) == str(days[0]["currency"]) and int(c1["amount"]) == int(days[0]["amount"]) and int(c1["nextDay"]) == 2 and cur(str(days[0]["currency"])) == int(Economy.start_wallet()[str(days[0]["currency"])]) + int(days[0]["amount"]))
	chk("no second claim the same day", not bool((rs.call("claim_daily_login", false, t0 + 10) as Dictionary)["claimed"]))
	var mult: int = Economy.daily_login_multiplier()
	var c2: Dictionary = rs.call("claim_daily_login", true, t0 + 86400)
	chk("the ad multiplies the day's amount (day 2)", int(c2["amount"]) == int(days[1]["amount"]) * mult and str(c2["currency"]) == str(days[1]["currency"]))
	sm.data["dailyLogin"]["currentDay"] = days.size()
	var k0: int = cur(str(days[-1]["currency"]))
	rs.call("claim_daily_login", false, t0 + 2 * 86400, "CURRENCY")
	chk("the last day pays and the cycle goes back to day 1", cur(str(days[-1]["currency"])) == k0 + int(days[-1]["amount"]) and int(sm.data["dailyLogin"]["currentDay"]) == 1)
	dm.call("get_economy")["dailyLogin"]["days"].append({"day": 29, "currency": "gems", "amount": 5})
	sm.data["dailyLogin"]["currentDay"] = 28
	rs.call("claim_daily_login", false, t0 + 3 * 86400, "GEAR")
	chk("a day added to the data lengthens the cycle", int(sm.data["dailyLogin"]["currentDay"]) == 29 and (rs.call("get_daily_login_status", t0 + 3 * 86400) as Dictionary)["table"].size() == 29)
	fresh()
	var offers: Array = rs.call("daily_ad_offers", t0)
	var data_offers: Array[Dictionary] = Economy.daily_ad_offers()
	var same: bool = offers.size() == data_offers.size() and offers.size() >= 3
	for i: int in range(mini(offers.size(), data_offers.size())):
		var o: Dictionary = offers[i]; var d: Dictionary = data_offers[i]
		same = same and str(o["id"]) == str(d["id"]) and str(o["currency"]) == str(d["currency"]) and int(o["amount"]) == int(d["amount"]) and int(o["limit"]) == int(d["limitPerDay"]) and int(o["used"]) == 0 and int(o["left"]) == int(d["limitPerDay"])
	chk("daily_ad_offers() lists the data's offers {id, currency, amount, limit, used, left}", same)
	var gold: Dictionary = data_offers[0]
	var g1: int = cur(str(gold["currency"]))
	rs.call("claim_daily_ad_offer", str(gold["id"]), t0)
	var after: Dictionary = (rs.call("daily_ad_offers", t0) as Array)[0]
	chk("a claim pays the offer's amount and uses one", cur(str(gold["currency"])) == g1 + int(gold["amount"]) and int(after["used"]) == 1 and int(after["left"]) == int(gold["limitPerDay"]) - 1 and int(rs.call("get_daily_ad_offer_remaining", str(gold["id"]), t0)) == int(after["left"]))
	for _i: int in range(int(gold["limitPerDay"])):
		rs.call("claim_daily_ad_offer", str(gold["id"]), t0)
	chk("at the limit nothing more is paid, and an unknown offer pays nothing", cur(str(gold["currency"])) == g1 + int(gold["limitPerDay"]) * int(gold["amount"]) and not bool((rs.call("claim_daily_ad_offer", str(gold["id"]), t0) as Dictionary)["claimed"]) and int(rs.call("get_daily_ad_offer_remaining", "nope", t0)) == 0)
	(dm.call("get_economy")["dailyAdOffers"] as Array).append({"id": "ad_daily_golden", "currency": "goldenKeys", "amount": 1, "limitPerDay": 1})
	var keys0: int = cur("goldenKeys")
	chk("an offer added to the data is listed", (rs.call("daily_ad_offers", t0) as Array).size() == data_offers.size() + 1 and int(rs.call("get_daily_ad_offer_remaining", "ad_daily_golden", t0)) == 1)
	var key: Dictionary = rs.call("claim_daily_ad_offer", "ad_daily_golden", t0)
	chk("a golden key offer pays a golden key, once", bool(key["claimed"]) and cur("goldenKeys") == keys0 + 1 and not bool((rs.call("claim_daily_ad_offer", "ad_daily_golden", t0) as Dictionary)["claimed"]) and cur("goldenKeys") == keys0 + 1)
	chk("the next day the offers are back", int(rs.call("get_daily_ad_offer_remaining", str(gold["id"]), t0 + 86400)) == int(gold["limitPerDay"]))
	fresh()
	var tiers: Array[Dictionary] = Economy.weekly_ad_tiers()
	var lo: Dictionary = tiers[0]
	var need: int = int(lo["ads"])
	for i: int in range(need):   # counted ads: the offers of the day, then a second day's
		rs.call("record_ad_watched", t0 + i)
	var w0: int = cur(str(lo["currency"]))
	var weekly: Dictionary = rs.call("claim_weekly_ad_milestone", need, t0 + need)
	chk("the first weekly tier pays once its ads are watched", bool(weekly["claimed"]) and str(weekly["currency"]) == str(lo["currency"]) and int(weekly["amount"]) == int(lo["amount"]) and cur(str(lo["currency"])) == w0 + int(lo["amount"]))
	chk("... only once, and a tier that is not in the data pays nothing", not bool((rs.call("claim_weekly_ad_milestone", need, t0 + need + 1) as Dictionary)["claimed"]) and not bool((rs.call("claim_weekly_ad_milestone", need + 1000, t0 + need + 1) as Dictionary)["claimed"]))
	var asc: bool = true
	for i: int in range(1, tiers.size()):
		asc = asc and int(tiers[i]["ads"]) > int(tiers[i - 1]["ads"])
	chk("the tiers ascend", asc and tiers.size() == 3)
	var win: int = Economy.weekly_window_seconds()
	rs.call("record_ad_watched", t0 + win + 100)
	chk("the week turns after the data's window: the counter starts again", int(sm.data["adMilestones"]["weeklyAdsWatched"]) == 1 and (sm.data["adMilestones"]["claimedWeeklyTiers"] as Array).is_empty())


func _item_of_rank(rank: String) -> String:
	for t: Dictionary in dm.call("get_all_equipment"):
		if str(t["rank"]) == rank:
			return str(t["id"])
	return ""


func test_upgrade() -> void:
	fresh()
	var item: Dictionary = im.call("add_equipment_instance", _item_of_rank("R"), 1, false)
	var iid: String = str(item["instanceId"])
	var up: Dictionary = dm.call("get_economy")["upgrade"]
	var g_lv: int = int(up["goldPerLevel"]); var s_base: int = int(up["stonesBase"]); var s_lv: int = int(up["stonesPerLevel"])
	chk("level 1 to 2 costs goldPerLevel x 1 Gold and stonesBase + stonesPerLevel x 1 Stones", im.call("get_upgrade_cost", iid) == {"gold": g_lv, "upgradeStones": s_base + s_lv, "maxed": false})
	item["level"] = 5
	var c5: Dictionary = im.call("get_upgrade_cost", iid)
	chk("level 5 costs goldPerLevel x 5 Gold and stonesBase + stonesPerLevel x 5 Stones", int(c5["gold"]) == g_lv * 5 and int(c5["upgradeStones"]) == s_base + s_lv * 5)
	up["goldPerLevel"] = 100; up["stonesBase"] = 1; up["stonesPerLevel"] = 2
	var c5b: Dictionary = im.call("get_upgrade_cost", iid)
	chk("the cost is data (100 x level Gold, 1 + 2 x level Stones)", int(c5b["gold"]) == 500 and int(c5b["upgradeStones"]) == 11)
	fresh()
	var cap: int = int(dm.call("get_economy")["upgrade"]["maxLevel"])
	var sss: Dictionary = im.call("add_equipment_instance", _item_of_rank("SSS"), cap - 1, false)
	var rr: Dictionary = im.call("add_equipment_instance", _item_of_rank("R"), cap - 1, false)
	chk("one below the cap goes up for an R and an SSS item; the general cap is maxLevel", not bool(im.call("get_upgrade_cost", str(sss["instanceId"]))["maxed"]) and not bool(im.call("get_upgrade_cost", str(rr["instanceId"]))["maxed"]) and int(im.call("max_item_level")) == cap and int(im.call("max_item_level", rr)) == cap)
	sss["level"] = cap; rr["level"] = cap
	chk("the cap is the same for every rank, and an upgrade is refused", bool(im.call("get_upgrade_cost", str(sss["instanceId"]))["maxed"]) and bool(im.call("get_upgrade_cost", str(rr["instanceId"]))["maxed"]) and not bool((im.call("upgrade_item", str(rr["instanceId"])) as Dictionary)["upgraded"]))
	dm.call("get_economy")["upgrade"]["maxLevel"] = 12
	rr["level"] = 12
	chk("the cap is data (12)", bool(im.call("get_upgrade_cost", str(rr["instanceId"]))["maxed"]) and int(im.call("max_item_level", rr)) == 12 and GearInfo.max_level() == 12 and GearInfo.max_level(rr) == 12)
	dm.call("get_economy")["upgrade"]["maxLevelByRank"] = {"SSS": 40}
	sss["level"] = cap
	chk("maxLevelByRank sets one rank apart (SSS 40, the others 12)", not bool(im.call("get_upgrade_cost", str(sss["instanceId"]))["maxed"]) and int(im.call("max_item_level", sss)) == 40 and int(im.call("max_item_level", rr)) == 12 and int(im.call("max_item_level", _item_of_rank("SSS"))) == 40)
	fresh()
	var piece: Dictionary = im.call("add_equipment_instance", _item_of_rank("R"), 1, false)
	iid = str(piece["instanceId"])
	sm.data["currencies"]["gold"] = 0
	var rel: Dictionary = rs.call("evaluate_upgrade_relief", iid, t0)
	var lim: Dictionary = dm.call("get_economy")["upgrade"]["relief"]
	chk("relief: the Gold that is missing is offered while it is within the limits", bool(rel["eligible"]) and int(rel["missingGold"]) == g_lv and int(rel["missingStones"]) == 0 and g_lv <= int(lim["maxMissingGold"]))
	var ok_gold: int = int(lim["maxMissingGold"])
	lim["maxMissingGold"] = g_lv - 1
	chk("the relief limit is data (one Gold under the price: not eligible)", not bool((rs.call("evaluate_upgrade_relief", iid, t0) as Dictionary)["eligible"]))
	lim["maxMissingGold"] = ok_gold; lim["perDay"] = 1
	rs.call("claim_upgrade_relief", iid, t0)
	sm.data["currencies"]["gold"] = 0
	chk("the relief a day is data (1 a day: the second is refused)", not bool((rs.call("evaluate_upgrade_relief", iid, t0) as Dictionary)["eligible"]))


func test_gear_roll() -> void:
	fresh()
	seed(20261221)
	var worst: float = 0.0
	var mean_all: float = 0.0
	var n: int = 6000
	for st: Dictionary in dm.call("get_all_stages"):
		var want: float = float(st["rewards"]["equipmentDropChance"])
		var hits: int = 0
		for _i: int in range(n):
			hits += CombatFormula.gear_roll_count(st, false)
		worst = maxf(worst, absf(float(hits) / float(n) - want))
		mean_all += want / 20.0
	chk("each stage drops gear at its equipmentDropChance over %d seeded runs (worst gap %.3f)" % [n, worst], worst < 0.025)
	chk("the 20 stages drop %.4f gear a run on average from the data (the old code: 0.56)" % mean_all, mean_all > 0.0 and mean_all < 1.0)
	var sure: Dictionary = dm.call("get_stage", 1, 10)
	var all_one: bool = true
	var all_two: bool = true
	for _i: int in range(500):
		all_one = all_one and CombatFormula.gear_roll_count(sure, false) == 1
		all_two = all_two and CombatFormula.gear_roll_count(sure, true) == 2
	chk("a chance of 1.0 is a sure roll, and the double-loot ad adds one more", all_one and all_two)
	var bare: Dictionary = {"rewards": {"dropPool": ["eq_spear_s"]}}
	var hits_bare: int = 0
	for _i: int in range(n):
		hits_bare += CombatFormula.gear_roll_count(bare, false)
	chk("a stage without equipmentDropChance uses stageRun.gearRollChance", absf(float(hits_bare) / float(n) - float(dm.call("get_economy")["stageRun"]["gearRollChance"])) < 0.025)
	dm.call("get_economy")["stageRun"]["bossGearRolls"] = 3
	var boss_hits: int = 0
	var boss: Dictionary = {"isBoss": true, "rewards": {"equipmentDropChance": 0.5}}
	for _i: int in range(n):
		boss_hits += CombatFormula.gear_roll_count(boss, false)
	chk("an isBoss stage rolls bossGearRolls times (3 x 0.5 = 1.5 a run)", absf(float(boss_hits) / float(n) - 1.5) < 0.04)
	fresh()
	sm.data["inventory"] = []
	var rew: Dictionary = CombatFormula.commit_victory_to_save(sm, sure, true, {}, im)
	var dropped: Array = rew["droppedItems"]
	chk("a victory drops from the stage's pool: a sure roll + the ad = 2 items, saved to the bag", dropped.size() == 2 and (sm.data["inventory"] as Array).size() == 2 and (sure["rewards"]["dropPool"] as Array).has(dropped[0]))
	var e: Dictionary = dm.call("get_economy")["stageRun"]
	e["eliteStones"] = 9; e["bloodPactFallback"]["gold"] = 1
	chk("elite stones and the Blood Pact fallback are data", Economy.elite_stones() == 9 and int(Economy.blood_pact_fallback()["gold"]) == 1)


func test_chest_ad_gate() -> void:
	fresh()
	var box: Dictionary = dm.call("get_lootbox", "box_standard")
	var cd: int = int(box["adCooldownSeconds"])
	chk("a fresh save: the A chest can be opened by an ad at once", bool(im.call("can_open_free_ad", "box_standard", t0)) and int(im.call("free_ad_ready_in", "box_standard", t0)) == 0)
	chk("the S chest has no ad opening (-1)", not bool(im.call("can_open_free_ad", "box_golden", t0)) and int(im.call("free_ad_ready_in", "box_golden", t0)) == -1 and not bool(im.call("can_open_free_ad", "no_such_box", t0)))
	var o1: Dictionary = im.call("open_lootbox", "box_standard", "AD", t0)
	chk("the first free open works", bool(o1["opened"]))
	chk("then the cooldown shuts the button: ready in the cooldown (4 h)", not bool(im.call("can_open_free_ad", "box_standard", t0 + 60)) and int(im.call("free_ad_ready_in", "box_standard", t0 + 60)) == cd - 60)
	chk("the gate matches the payment: an open inside the cooldown fails", not bool((im.call("open_lootbox", "box_standard", "AD", t0 + 60) as Dictionary)["opened"]))
	chk("after the cooldown the second is open", bool(im.call("can_open_free_ad", "box_standard", t0 + cd)) and int(im.call("free_ad_ready_in", "box_standard", t0 + cd)) == 0)
	var o2: Dictionary = im.call("open_lootbox", "box_standard", "AD", t0 + cd)
	chk("the second free open works", bool(o2["opened"]))
	var to_day: int = GameClock.next_day_in(t0 + 2 * cd)
	var left: int = int(im.call("free_ad_ready_in", "box_standard", t0 + 2 * cd))
	chk("two used: shut for the day (ready in the time to tomorrow)", not bool(im.call("can_open_free_ad", "box_standard", t0 + 2 * cd)) and left == to_day and left > 0)
	chk("... and the open fails (the ad would be watched for nothing)", not bool((im.call("open_lootbox", "box_standard", "AD", t0 + 2 * cd + 1) as Dictionary)["opened"]))
	var tomorrow: int = t0 + 2 * cd + to_day + 1
	chk("tomorrow the A chest is open again", bool(im.call("can_open_free_ad", "box_standard", tomorrow)) and bool((im.call("open_lootbox", "box_standard", "AD", tomorrow) as Dictionary)["opened"]))


func test_hero_trial() -> void:
	var rt: int = int(Time.get_unix_time_from_system())
	fresh(rt)   # the real clock: the Hero tab below asks the real time
	var span: int = Economy.hero_trial_seconds()
	sm.data["roster"]["selectedHeroId"] = HELL
	sm.data["roster"]["heroTrial"] = {"heroId": HELL, "expiresAt": rt + span}
	chk("a running trial is left alone", not bool(sm.call("expire_hero_trial", rt + span - 1)) and str(sm.data["roster"]["selectedHeroId"]) == HELL and str(sm.data["roster"]["heroTrial"]["heroId"]) == HELL)
	chk("when its time is up the trial ends and the selected hero is the default hero", bool(sm.call("expire_hero_trial", rt + span)) and str(sm.data["roster"]["selectedHeroId"]) == ALD and str(sm.data["roster"]["heroTrial"]["heroId"]) == "" and int(sm.data["roster"]["heroTrial"]["expiresAt"]) == 0)
	chk("... and it ends only once", not bool(sm.call("expire_hero_trial", rt + 9999)))
	sm.data["roster"]["selectedHeroId"] = HELL; (sm.data["roster"]["unlockedHeroes"] as Array).append(HELL)
	sm.data["roster"]["heroTrial"] = {"heroId": HELL, "expiresAt": rt + 10}
	sm.call("expire_hero_trial", rt + 20)
	chk("a trial hero who was bought meanwhile stays selected, the record is cleared", str(sm.data["roster"]["selectedHeroId"]) == HELL and str(sm.data["roster"]["heroTrial"]["heroId"]) == "")
	fresh(rt)
	sm.data["roster"]["selectedHeroId"] = HELL
	sm.data["roster"]["heroTrial"] = {"heroId": HELL, "expiresAt": rt - 1}
	chk("SaveMigration alone does it too (the load path)", SaveMigration.expire_trial(sm.data, rt) and str(sm.data["roster"]["selectedHeroId"]) == ALD)
	sm.data["roster"]["selectedHeroId"] = HELL
	sm.data["roster"]["heroTrial"] = {"heroId": HELL, "expiresAt": rt - 1}
	em.call("start_stage_expedition", 1, 1)
	chk("a run starts with the default hero once the trial is over", str(sm.data["roster"]["selectedHeroId"]) == ALD and str(sm.data["roster"]["heroTrial"]["heroId"]) == "")
	em.set("active_run", false)
	var tab: HeroGearTab = load("res://scenes/home/HeroGearTab.tscn").instantiate() as HeroGearTab
	root.add_child(tab)
	await process_frame
	sm.data["roster"]["selectedHeroId"] = HELL
	sm.data["roster"]["heroTrial"] = {"heroId": HELL, "expiresAt": int(Time.get_unix_time_from_system()) - 5}
	tab.refresh()
	chk("the Hero tab ends an expired trial when it refreshes", str(sm.data["roster"]["selectedHeroId"]) == ALD)
	tab.call("_activate_trial_hero", HELL)
	var left_s: int = int(sm.data["roster"]["heroTrial"]["expiresAt"]) - int(Time.get_unix_time_from_system())
	chk("a new trial runs the data's seconds and the hero is selected", str(sm.data["roster"]["selectedHeroId"]) == HELL and left_s >= span - 2 and left_s <= span)
	tab.queue_free()
	await process_frame


func test_popups() -> void:
	fresh(int(Time.get_unix_time_from_system()))
	var q: Control = load("res://scenes/home/QuestsPopup.tscn").instantiate() as Control
	root.add_child(q)
	await process_frame
	q.call("open_page", "MILESTONES")
	chk("the quests come from data/quests.json (6) and no 4-quest fallback is left", (q.get("quest_list") as VBoxContainer).get_child_count() == 7 and not (q.get_script() as Script).get_script_constant_map().has("DEFAULT_QUESTS"))
	q.queue_free()
	var ads: Control = load("res://scenes/home/AdRewardsPopup.tscn").instantiate() as Control
	root.add_child(ads)
	await process_frame
	var texts: Array[String] = []
	for l: Node in (ads.get("offers_box") as Control).find_children("*", "Label", true, false):
		texts.append((l as Label).text)
	var data_offers: Array[Dictionary] = Economy.daily_ad_offers()
	var listed: bool = texts.size() == data_offers.size()
	for i: int in range(mini(texts.size(), data_offers.size())):
		listed = listed and texts[i].begins_with("+" + UiKit.fmt_int(int(data_offers[i]["amount"])))
	var tiers: Array[Dictionary] = Economy.weekly_ad_tiers()
	chk("FREE ADS lists the offers of the data (no amount is written in the script)", listed and texts.size() >= 3)
	chk("the weekly bar runs to the last tier and there is a button for each tier", (ads.get("weekly_lbl") as Label).text.ends_with("/ %d" % int(tiers[tiers.size() - 1]["ads"])) and (ads.get("tier_box") as Control).get_child_count() == tiers.size())
	(dm.call("get_economy")["dailyAdOffers"] as Array).append({"id": "ad_daily_golden", "currency": "goldenKeys", "amount": 1, "limitPerDay": 1})
	ads.call("refresh")
	await process_frame
	chk("an offer added to the data shows up in FREE ADS (the buttons of the old ones are freed a frame later)", (ads.get("offers_box") as Control).get_child_count() >= 4)
	ads.queue_free()
	await process_frame
