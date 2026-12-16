extends Node
## Retention economy loops: AFK Rewards, 7-day Daily Login, and Daily/Weekly Ad Milestones.

const MAX_AFK_SECONDS: int = 43200
const FAST_FORWARD_SECONDS: int = 7200
const FAST_FORWARD_DAILY_LIMIT: int = 3
const WEEKLY_RESET_SECONDS: int = 604800

const DAILY_LOGIN_TABLE: Array[Dictionary] = [
	{"day": 1, "currency": "gold", "amount": 300, "label": "300 Gold"},
	{"day": 2, "currency": "upgradeStones", "amount": 10, "label": "10 Stones"},
	{"day": 3, "currency": "gems", "amount": 50, "label": "50 Gems"},
	{"day": 4, "currency": "standardKeys", "amount": 2, "label": "2 Iron Keys"},
	{"day": 5, "currency": "gold", "amount": 600, "label": "600 Gold"},
	{"day": 6, "currency": "gems", "amount": 100, "label": "100 Gems"},
	{"day": 7, "currency": "goldenKeys", "amount": 1, "label": "1 Golden Key"},
]

const DAILY_AD_SHOP_OFFERS: Dictionary = {
	"ad_daily_gold": {"currency": "gold", "amount": 350, "dailyLimit": 2},
	"ad_daily_gems": {"currency": "gems", "amount": 30, "dailyLimit": 2},
	"ad_daily_stones": {"currency": "upgradeStones", "amount": 8, "dailyLimit": 2},
}

const WEEKLY_AD_MILESTONES: Dictionary = {
	3: {"currency": "gems", "amount": 60},
	5: {"currency": "standardKeys", "amount": 2},
	10: {"currency": "goldenKeys", "amount": 1},
}


func get_afk_rates_per_minute() -> Dictionary:
	var prog: Dictionary = SaveManager.data.get("progression", {})
	var ch: int = maxi(1, int(prog.get("highestChapter", 1)))
	var st: int = maxi(1, int(prog.get("highestStage", 1)))
	var stage_index: int = (ch - 1) * 10 + st
	var gold_per_min: float = 4.0 + float(stage_index - 1) * 1.5
	var stones_per_min: float = 0.25 + float(stage_index - 1) * 0.08
	return {
		"goldPerMin": gold_per_min,
		"stonesPerMin": stones_per_min,
	}


func preview_afk_rewards(now_ts: int = -1) -> Dictionary:
	var elapsed: int = SaveManager.get_afk_elapsed_seconds(now_ts)
	var rates: Dictionary = get_afk_rates_per_minute()
	var minutes: float = float(elapsed) / 60.0
	return {
		"elapsedSeconds": elapsed,
		"capped": elapsed >= MAX_AFK_SECONDS,
		"gold": int(floor(minutes * float(rates["goldPerMin"]))),
		"upgradeStones": int(floor(minutes * float(rates["stonesPerMin"]))),
	}


func claim_afk_rewards(now_ts: int = -1) -> Dictionary:
	var preview: Dictionary = preview_afk_rewards(now_ts)
	var elapsed: int = int(preview["elapsedSeconds"])
	if elapsed <= 0:
		return {"claimed": false, "gold": 0, "upgradeStones": 0}

	var now: int = SaveManager.get_now_unix(now_ts)
	var gold: int = int(preview["gold"])
	var stones: int = int(preview["upgradeStones"])
	var afk: Dictionary = SaveManager.data.get("afkRewards", {})
	afk["lastClaimTimestamp"] = now
	SaveManager.data["afkRewards"] = afk

	_grant_currencies({"gold": gold, "upgradeStones": stones}, now_ts)
	return {"claimed": true, "gold": gold, "upgradeStones": stones}


func get_fast_forward_remaining(now_ts: int = -1) -> int:
	if not SaveManager.evaluate_clock_integrity(now_ts):
		return 0
	var now: int = SaveManager.get_now_unix(now_ts)
	var day_key: String = SaveManager.get_day_key(now)
	var afk: Dictionary = SaveManager.data.get("afkRewards", {})
	if str(afk.get("lastFastForwardDayKey", "")) != day_key:
		return FAST_FORWARD_DAILY_LIMIT
	var used: int = int(afk.get("fastForwardUsedToday", 0))
	return maxi(0, FAST_FORWARD_DAILY_LIMIT - used)


func claim_afk_fast_forward(now_ts: int = -1) -> Dictionary:
	if get_fast_forward_remaining(now_ts) <= 0:
		return {"claimed": false, "gold": 0, "upgradeStones": 0}

	var now: int = SaveManager.get_now_unix(now_ts)
	var day_key: String = SaveManager.get_day_key(now)
	var afk: Dictionary = SaveManager.data.get("afkRewards", {})
	if str(afk.get("lastFastForwardDayKey", "")) != day_key:
		afk["lastFastForwardDayKey"] = day_key
		afk["fastForwardUsedToday"] = 0
	afk["fastForwardUsedToday"] = int(afk.get("fastForwardUsedToday", 0)) + 1
	SaveManager.data["afkRewards"] = afk

	var rates: Dictionary = get_afk_rates_per_minute()
	var minutes: float = float(FAST_FORWARD_SECONDS) / 60.0
	var gold: int = int(round(minutes * float(rates["goldPerMin"])))
	var stones: int = int(round(minutes * float(rates["stonesPerMin"])))
	_grant_currencies({"gold": gold, "upgradeStones": stones}, now_ts)
	record_ad_watched(now_ts)
	return {"claimed": true, "gold": gold, "upgradeStones": stones}


func get_daily_login_status(now_ts: int = -1) -> Dictionary:
	var daily: Dictionary = SaveManager.data.get("dailyLogin", {})
	var current_day: int = clampi(int(daily.get("currentDay", 1)), 1, 7)
	var can_claim: bool = SaveManager.can_advance_daily_login(now_ts)
	return {
		"currentDay": current_day,
		"canClaim": can_claim,
		"table": DAILY_LOGIN_TABLE,
	}


func claim_daily_login(double_reward: bool = false, now_ts: int = -1) -> Dictionary:
	if not SaveManager.can_advance_daily_login(now_ts):
		return {"claimed": false}

	var now: int = SaveManager.get_now_unix(now_ts)
	var daily: Dictionary = SaveManager.data.get("dailyLogin", {})
	var current_day: int = clampi(int(daily.get("currentDay", 1)), 1, 7)
	var entry: Dictionary = DAILY_LOGIN_TABLE[current_day - 1]
	var mult: int = 2 if double_reward else 1
	var currency: String = str(entry["currency"])
	var amount: int = int(entry["amount"]) * mult

	daily["lastClaimDayKey"] = SaveManager.get_day_key(now)
	daily["lastClaimTimestamp"] = now
	daily["currentDay"] = 1 if current_day >= 7 else current_day + 1
	SaveManager.data["dailyLogin"] = daily

	_grant_currencies({currency: amount}, now_ts)
	if double_reward:
		record_ad_watched(now_ts)
	return {
		"claimed": true,
		"claimedDay": current_day,
		"nextDay": int(daily["currentDay"]),
		"currency": currency,
		"amount": amount,
	}


func get_daily_ad_offer_remaining(offer_id: String, now_ts: int = -1) -> int:
	if not DAILY_AD_SHOP_OFFERS.has(offer_id):
		return 0
	if not SaveManager.evaluate_clock_integrity(now_ts):
		return 0
	_refresh_ad_milestone_periods(now_ts)
	var claims: Dictionary = SaveManager.data.get("adMilestones", {}).get("dailyShopClaims", {})
	var limit: int = int(DAILY_AD_SHOP_OFFERS[offer_id]["dailyLimit"])
	return maxi(0, limit - int(claims.get(offer_id, 0)))


func claim_daily_ad_offer(offer_id: String, now_ts: int = -1) -> Dictionary:
	if get_daily_ad_offer_remaining(offer_id, now_ts) <= 0:
		return {"claimed": false}
	var offer: Dictionary = DAILY_AD_SHOP_OFFERS[offer_id]
	var milestones: Dictionary = SaveManager.data.get("adMilestones", {})
	var claims: Dictionary = milestones.get("dailyShopClaims", {})
	claims[offer_id] = int(claims.get(offer_id, 0)) + 1
	milestones["dailyShopClaims"] = claims
	SaveManager.data["adMilestones"] = milestones

	var currency: String = str(offer["currency"])
	var amount: int = int(offer["amount"])
	_grant_currencies({currency: amount}, now_ts)
	record_ad_watched(now_ts)
	return {"claimed": true, "currency": currency, "amount": amount}


func record_ad_watched(now_ts: int = -1) -> void:
	if not SaveManager.evaluate_clock_integrity(now_ts):
		return
	_refresh_ad_milestone_periods(now_ts)
	var milestones: Dictionary = SaveManager.data.get("adMilestones", {})
	milestones["weeklyAdsWatched"] = int(milestones.get("weeklyAdsWatched", 0)) + 1
	SaveManager.data["adMilestones"] = milestones
	SaveManager.save_game(now_ts)


func claim_weekly_ad_milestone(tier: int, now_ts: int = -1) -> Dictionary:
	if not WEEKLY_AD_MILESTONES.has(tier) or not SaveManager.evaluate_clock_integrity(now_ts):
		return {"claimed": false}
	_refresh_ad_milestone_periods(now_ts)
	var milestones: Dictionary = SaveManager.data.get("adMilestones", {})
	var watched: int = int(milestones.get("weeklyAdsWatched", 0))
	var claimed_tiers: Array = milestones.get("claimedWeeklyTiers", [])
	if watched < tier or claimed_tiers.has(tier):
		return {"claimed": false}

	claimed_tiers.append(tier)
	milestones["claimedWeeklyTiers"] = claimed_tiers
	SaveManager.data["adMilestones"] = milestones

	var reward: Dictionary = WEEKLY_AD_MILESTONES[tier]
	var currency: String = str(reward["currency"])
	var amount: int = int(reward["amount"])
	_grant_currencies({currency: amount}, now_ts)
	return {"claimed": true, "tier": tier, "currency": currency, "amount": amount}


func _refresh_ad_milestone_periods(now_ts: int = -1) -> void:
	var now: int = SaveManager.get_now_unix(now_ts)
	var day_key: String = SaveManager.get_day_key(now)
	var milestones: Dictionary = SaveManager.data.get("adMilestones", {})
	if str(milestones.get("dailyDayKey", "")) != day_key:
		milestones["dailyDayKey"] = day_key
		milestones["dailyShopClaims"] = {}
	if str(milestones.get("upgradeReliefDayKey", "")) != day_key:
		milestones["upgradeReliefDayKey"] = day_key
		milestones["upgradeReliefUsedToday"] = 0
	var weekly_reset: int = int(milestones.get("weeklyResetTimestamp", 0))
	if weekly_reset <= 0 or (now - weekly_reset) >= WEEKLY_RESET_SECONDS:
		milestones["weeklyResetTimestamp"] = now
		milestones["weeklyAdsWatched"] = 0
		milestones["claimedWeeklyTiers"] = []
	SaveManager.data["adMilestones"] = milestones


func evaluate_upgrade_relief(instance_id: String, now_ts: int = -1) -> Dictionary:
	var cost: Dictionary = InventoryManager.get_upgrade_cost(instance_id)
	if bool(cost.get("maxed", true)):
		return {"eligible": false, "missingGold": 0, "missingStones": 0}
	var mg: int = maxi(0, int(cost["gold"]) - SaveManager.get_currency("gold"))
	var ms: int = maxi(0, int(cost["upgradeStones"]) - SaveManager.get_currency("upgradeStones"))
	var clock_ok: bool = SaveManager.evaluate_clock_integrity(now_ts)
	if clock_ok:
		_refresh_ad_milestone_periods(now_ts)
	var used: int = int(SaveManager.data.get("adMilestones", {}).get("upgradeReliefUsedToday", 0))
	var ok: bool = clock_ok and used < 3 and (mg > 0 or ms > 0) and mg <= 200 and ms <= 10
	return {"eligible": ok, "missingGold": mg, "missingStones": ms, "used": used}


func claim_upgrade_relief(instance_id: String, now_ts: int = -1) -> Dictionary:
	var rel: Dictionary = evaluate_upgrade_relief(instance_id, now_ts)
	if not bool(rel.get("eligible", false)):
		return {"claimed": false}
	var milestones: Dictionary = SaveManager.data.get("adMilestones", {})
	milestones["upgradeReliefUsedToday"] = int(milestones.get("upgradeReliefUsedToday", 0)) + 1
	milestones["weeklyAdsWatched"] = int(milestones.get("weeklyAdsWatched", 0)) + 1
	SaveManager.data["adMilestones"] = milestones
	_grant_currencies({"gold": int(rel["missingGold"]), "upgradeStones": int(rel["missingStones"])}, now_ts)
	return {"claimed": true, "gold": int(rel["missingGold"]), "upgradeStones": int(rel["missingStones"])}


func _grant_currencies(rewards: Dictionary, now_ts: int = -1) -> void:
	var currencies: Dictionary = SaveManager.data.get("currencies", {})
	var changed: bool = false
	for key: Variant in rewards.keys():
		var amt: int = int(rewards[key])
		if amt > 0:
			currencies[key] = int(currencies.get(key, 0)) + amt
			changed = true
	SaveManager.data["currencies"] = currencies
	if changed:
		EventBus.currencies_updated.emit(SaveManager.get_currencies())
	SaveManager.save_game(now_ts)
