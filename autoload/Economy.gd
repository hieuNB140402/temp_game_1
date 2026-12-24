class_name Economy
extends RefCounted
## Typed readers over data/economy.json (`DataManager.get_economy()`): the start wallet, AFK, Daily Login, the ad offers, the gear upgrade
## cost, the stage-run constants. No economy number lives in a script; the file is tuned by hand or by tools/sim/economy_sim.py.

const NAMES: Dictionary = {
	"gold": ["Gold", "Gold"], "gems": ["Gem", "Gems"], "upgradeStones": ["Stone", "Stones"],
	"standardKeys": ["Normal Key", "Normal Keys"], "goldenKeys": ["Special Key", "Special Keys"], "hellEmber": ["Hell Ember", "Hell Ember"],
}


static func cfg() -> Dictionary:
	var dm: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("DataManager")
	return dm.call("get_economy") as Dictionary if dm != null else {}


static func _sec(key: String) -> Dictionary:
	return cfg().get(key, {}) as Dictionary


static func _rows(raw: Variant) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for row: Variant in (raw as Array if typeof(raw) == TYPE_ARRAY else []):
		if typeof(row) == TYPE_DICTIONARY:
			out.append(row as Dictionary)
	return out


## A section of plain counts as ints (JSON reads every number as a float).
static func _ints(raw: Dictionary) -> Dictionary:
	var out: Dictionary = {}
	for key: Variant in raw.keys():
		out[str(key)] = int(raw[key])
	return out


## The currencies of a new save: {currency: amount}.
static func start_wallet() -> Dictionary: return _ints(_sec("startWallet"))


# ---- AFK chest ----
static func afk_max_seconds() -> int: return int(_sec("afk").get("maxSeconds", 0))
## The AFK Fast Forward button is one of the daily ad offers (same amount, same daily limit as the Home "+" chip): its id.
static func fast_forward_offer_id() -> String: return str(_sec("afk").get("fastForwardOfferId", ""))


## The stage's place in the campaign list (1-1 is 1, 1-10 is 10, 2-1 is 11, 3-5 is 20); a stage that is not listed counts the stages up to it.
static func stage_position(chapter: int, stage: int) -> int:
	var dm: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("DataManager")
	var stages: Array = dm.call("get_all_stages") as Array if dm != null else []
	var before: int = 0
	for i: int in range(stages.size()):
		var ch: int = int((stages[i] as Dictionary).get("chapter", 0))
		var st: int = int((stages[i] as Dictionary).get("stage", 0))
		if ch == chapter and st == stage:
			return i + 1
		if ch < chapter or (ch == chapter and st < stage):
			before += 1
	return maxi(1, before)


## {goldPerMin, stonesPerMin} while the next stage to play is number `position` in the campaign list.
static func afk_rates(position: int) -> Dictionary:
	var a: Dictionary = _sec("afk")
	var steps: float = float(maxi(1, position) - 1)
	return {
		"goldPerMin": float(a.get("goldPerMinBase", 0.0)) + steps * float(a.get("goldPerMinPerStage", 0.0)),
		"stonesPerMin": float(a.get("stonesPerMinBase", 0.0)) + steps * float(a.get("stonesPerMinPerStage", 0.0)),
	}


# ---- Daily Login, ad offers, weekly tiers ----
## The calendar of 28 days, each row {day, currency, amount, label} and maybe `extra` {currency, amount}, `big`, `pick`.
## Calendar 1 adds the newcomer gifts to its first days.
static func daily_login_days(calendar: int = 0) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var more: Dictionary = _sec("dailyLogin").get("newcomer", {}) if calendar == 1 else {}
	for row: Dictionary in _rows(_sec("dailyLogin").get("days", [])):
		var day: Dictionary = row.duplicate()
		if out.size() < (more.get("amounts", []) as Array).size():
			var n: int = int(more["amounts"][out.size()])
			if str(day["currency"]) == str(more["currency"]): day["amount"] = int(day["amount"]) + n
			else: day["extra"] = {"currency": str(more["currency"]), "amount": n}
		day["label"] = label(str(day.get("currency", "")), int(day.get("amount", 0)))
		out.append(day)
	return out


## The rank of the gear a pick day offers.
static func daily_pick_gear() -> String: return str(_sec("dailyLogin").get("pickGear", "SS"))
static func daily_login_multiplier() -> int: return maxi(1, int(_sec("dailyLogin").get("adMultiplier", 1)))


## The free-reward ad offers, each {id, currency, amount, limitPerDay}; RetentionSystem.daily_ad_offers adds what is used today.
static func daily_ad_offers() -> Array[Dictionary]: return _rows(cfg().get("dailyAdOffers", []))


static func daily_ad_offer(offer_id: String) -> Dictionary:
	for offer: Dictionary in daily_ad_offers():
		if str(offer.get("id", "")) == offer_id:
			return offer
	return {}


## The weekly ad tiers, each {ads, currency, amount}, in the file's order (the validator keeps it ascending).
static func weekly_ad_tiers() -> Array[Dictionary]: return _rows(cfg().get("weeklyAdTiers", []))


static func weekly_ad_tier(ads: int) -> Dictionary:
	for tier: Dictionary in weekly_ad_tiers():
		if int(tier.get("ads", 0)) == ads:
			return tier
	return {}


static func weekly_window_seconds() -> int: return int(cfg().get("weeklyAdWindowSeconds", 0))


# ---- Gear upgrade ----
## The level cap of a rank ("R" to "SSS"); upgrade.maxLevelByRank may set one rank apart, absent = the one cap.
static func max_level(rank: String = "") -> int:
	var up: Dictionary = _sec("upgrade")
	return int((up.get("maxLevelByRank", {}) as Dictionary).get(rank, up.get("maxLevel", 1)))


## Going from `level` to `level + 1`: {gold, upgradeStones}.
static func upgrade_cost(level: int) -> Dictionary:
	var up: Dictionary = _sec("upgrade")
	return {"gold": int(up.get("goldPerLevel", 0)) * level, "upgradeStones": int(up.get("stonesBase", 0)) + int(up.get("stonesPerLevel", 0)) * level}


## The upgrade-relief ad: {perDay, maxMissingGold, maxMissingStones}.
static func relief() -> Dictionary: return _ints(_sec("upgrade").get("relief", {}) as Dictionary)


# ---- Stage run ----
## The chance of one gear roll after a stage victory: the stage's rewards.equipmentDropChance, else stageRun.gearRollChance.
static func gear_roll_chance(stage_data: Dictionary) -> float:
	var rewards: Dictionary = stage_data.get("rewards", {}) as Dictionary
	return clampf(float(rewards.get("equipmentDropChance", _sec("stageRun").get("gearRollChance", 0.0))), 0.0, 1.0)


## How many times a stage victory rolls that chance: stageRun.bossGearRolls on an isBoss stage, else once.
static func gear_rolls(stage_data: Dictionary) -> int:
	return maxi(1, int(_sec("stageRun").get("bossGearRolls", 1))) if bool(stage_data.get("isBoss", false)) else 1


static func elite_stones() -> int: return int(_sec("stageRun").get("eliteStones", 0))


## {gold, upgradeStones}: the base a Blood Pact bonus multiplies when the stage lists no rewards.
static func blood_pact_fallback() -> Dictionary: return _ints(_sec("stageRun").get("bloodPactFallback", {}) as Dictionary)


static func hero_trial_seconds() -> int: return int(cfg().get("heroTrialSeconds", 0))


## "300 Gold", "1 Gem", "2 Normal Keys": a reward as text, from the currency key and the amount.
static func label(currency: String, amount: int) -> String:
	var names: Array = NAMES.get(currency, [currency, currency]) as Array
	return "%d %s" % [amount, Loc.t(str(names[0] if amount == 1 else names[1]))]
