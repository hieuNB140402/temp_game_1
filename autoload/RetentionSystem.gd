extends Node
## Retention economy loops: AFK Rewards, the Daily Login calendar and its milestones, and Daily/Weekly Ad Milestones. Every number is data/economy.json, read
## through Economy.gd: the AFK rate and cap, the Daily Login table, the ad offers and tiers, the relief limits.


## The AFK rate for the next stage to play, by its place in the campaign list (1..20), not by chapter x 10 + stage.
func get_afk_rates_per_minute() -> Dictionary:
	var prog: Dictionary = SaveManager.data.get("progression", {})
	return Economy.afk_rates(Economy.stage_position(maxi(1, int(prog.get("highestChapter", 1))), maxi(1, int(prog.get("highestStage", 1)))))


func preview_afk_rewards(now_ts: int = -1) -> Dictionary:
	var elapsed: int = SaveManager.get_afk_elapsed_seconds(now_ts)
	var rates: Dictionary = get_afk_rates_per_minute()
	var minutes: float = float(elapsed) / 60.0
	return {
		"elapsedSeconds": elapsed,
		"capped": elapsed >= Economy.afk_max_seconds(),
		"gold": int(floor(minutes * float(rates["goldPerMin"]))),
		"upgradeStones": int(floor(minutes * float(rates["stonesPerMin"]))),
	}


## The AFK chest calls the player to it once a quarter of its time has gone by: a few coins are not worth a light.
func afk_calls(now_ts: int = -1) -> bool:
	return SaveManager.get_afk_elapsed_seconds(now_ts) * 4 >= Economy.afk_max_seconds()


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
	DailyTasks.note("afk")

	_grant_currencies({"gold": gold, "upgradeStones": stones}, now_ts)
	return {"claimed": true, "gold": gold, "upgradeStones": stones}


## The AFK Fast Forward ad is the Gold ad offer of data/economy.json (`afk.fastForwardOfferId`): the same amount and the same daily limit as
## the "+" chip on Home and the Shop's free rewards.
func get_fast_forward_remaining(now_ts: int = -1) -> int:
	return get_daily_ad_offer_remaining(Economy.fast_forward_offer_id(), now_ts)


func claim_afk_fast_forward(now_ts: int = -1) -> Dictionary:
	var res: Dictionary = claim_daily_ad_offer(Economy.fast_forward_offer_id(), now_ts)
	if not bool(res.get("claimed", false)):
		return {"claimed": false, "gold": 0, "upgradeStones": 0}
	return {"claimed": true, "gold": int(res["amount"]) if str(res["currency"]) == "gold" else 0, "upgradeStones": 0}


func get_daily_login_status(now_ts: int = -1) -> Dictionary:
	var daily: Dictionary = _login_save()
	var table: Array[Dictionary] = Economy.daily_login_days(int(daily["calendars"]) + 1)
	return {
		"currentDay": clampi(int(daily.get("currentDay", 1)), 1, maxi(1, table.size())),
		"canClaim": SaveManager.can_advance_daily_login(now_ts),
		"table": table,
		"calendar": int(daily["calendars"]) + 1,
		"total": int(daily["total"]),
		"milestone": login_milestone(int(daily["milestones"])),
		"milestoneReady": int(daily["total"]) >= int(login_milestone(int(daily["milestones"])).get("days", 1 << 30)),
	}


func _login_save() -> Dictionary:
	var daily: Dictionary = SaveManager.data.get("dailyLogin", {})
	if int(daily.get("total", -1)) < 0: daily["total"] = maxi(0, int(daily.get("currentDay", 1)) - 1)   # a save from before the calendar
	for key: String in ["calendars", "milestones"]: daily[key] = int(daily.get(key, 0))
	SaveManager.data["dailyLogin"] = daily
	return daily


## Today's gift. `pick` names the choice on a day that has one (daily_picks); without it that day is not claimed. {claimed, claimedDay, nextDay,
## currency, amount (of the row, doubled by the ad), "item" (a gear instance) or "relic" (an id) for a pick}.
func claim_daily_login(double_reward: bool = false, now_ts: int = -1, pick: String = "") -> Dictionary:
	if not SaveManager.can_advance_daily_login(now_ts):
		return {"claimed": false}
	var now: int = SaveManager.get_now_unix(now_ts)
	var daily: Dictionary = _login_save()
	var table: Array[Dictionary] = Economy.daily_login_days(int(daily["calendars"]) + 1)
	if table.is_empty():
		return {"claimed": false}
	var current_day: int = clampi(int(daily.get("currentDay", 1)), 1, table.size())
	var entry: Dictionary = table[current_day - 1]
	var is_pick: bool = bool(entry.get("pick", false))
	if is_pick and not daily_picks().has(pick):
		return {"claimed": false, "reason": "PICK"}
	var mult: int = Economy.daily_login_multiplier() if double_reward and not is_pick else 1
	var out: Dictionary = {"claimed": true, "claimedDay": current_day, "currency": str(entry["currency"]), "amount": int(entry["amount"]) * mult}

	daily["lastClaimDayKey"] = SaveManager.get_day_key(now)
	daily["lastClaimTimestamp"] = now
	daily["total"] = int(daily["total"]) + 1
	if current_day >= table.size(): daily["calendars"] = int(daily["calendars"]) + 1
	daily["currentDay"] = 1 if current_day >= table.size() else current_day + 1
	out["nextDay"] = int(daily["currentDay"])

	var pay: Dictionary = {}
	if pick == "RELIC" and is_pick: out["relic"] = _give_relic()
	elif pick == "GEAR" and is_pick: out["item"] = _give_gear(Economy.daily_pick_gear())
	else: pay[out["currency"]] = out["amount"]
	if entry.has("extra"):
		var x: Dictionary = entry["extra"]
		pay[str(x["currency"])] = int(pay.get(str(x["currency"]), 0)) + int(x["amount"]) * mult
	_grant_currencies(pay, now_ts)
	if mult > 1:
		record_ad_watched(now_ts)
	return out


## What the player may choose on a pick day: a Relic only while one is missing.
func daily_picks() -> Array[String]:
	var out: Array[String] = ["GEAR", "CURRENCY"]
	if not _missing_relics().is_empty(): out.push_front("RELIC")
	return out


func _missing_relics() -> Array[String]:
	var out: Array[String] = []
	for r: Dictionary in DataManager.get_all_relics():
		if RelicVault.level(str(r["id"])) <= 0: out.append(str(r["id"]))
	return out


func _give_relic() -> String:
	var id: String = _missing_relics().pick_random()
	RelicVault.grant(id, false)
	return id


func _give_gear(rank: String) -> Dictionary:
	return InventoryManager.add_equipment_instance(InventoryManager._pick_template_for_rank(rank), 1, false)


## The gift number `i` (from 0) for days claimed ever: {days, currency, amount, maybe `gear`: a rank}. After the last row one comes every `repeat.every` days.
func login_milestone(i: int) -> Dictionary:
	var sec: Dictionary = Economy.cfg().get("dailyLogin", {})
	var rows: Array = sec.get("milestones", [])
	if i < rows.size(): return rows[i]
	var rep: Dictionary = sec.get("repeat", {})
	if rows.is_empty() or rep.is_empty(): return {}
	return {"days": int((rows[-1] as Dictionary)["days"]) + int(rep["every"]) * (i - rows.size() + 1), "currency": str(rep["currency"]), "amount": int(rep["amount"])}


func claim_login_milestone(now_ts: int = -1) -> Dictionary:
	if not bool(get_daily_login_status(now_ts)["milestoneReady"]): return {"claimed": false}
	var daily: Dictionary = _login_save()
	var m: Dictionary = login_milestone(int(daily["milestones"]))
	daily["milestones"] = int(daily["milestones"]) + 1
	var out: Dictionary = {"claimed": true, "days": int(m["days"]), "currency": str(m["currency"]), "amount": int(m["amount"])}
	if m.has("gear"): out["item"] = _give_gear(str(m["gear"]))
	_grant_currencies({out["currency"]: out["amount"]}, now_ts)
	return out


## The free-reward ad offers (data/economy.json dailyAdOffers) with today's use: {id, currency, amount, limit, used, left}.
func daily_ad_offers(now_ts: int = -1) -> Array[Dictionary]:
	var clock_ok: bool = SaveManager.evaluate_clock_integrity(now_ts)
	if clock_ok:
		_refresh_ad_milestone_periods(now_ts)
	var claims: Dictionary = SaveManager.data.get("adMilestones", {}).get("dailyShopClaims", {})
	var out: Array[Dictionary] = []
	for offer: Dictionary in Economy.daily_ad_offers():
		var oid: String = str(offer.get("id", ""))
		var limit: int = int(offer.get("limitPerDay", 0))
		var used: int = int(claims.get(oid, 0)) if clock_ok else limit
		out.append({"id": oid, "currency": str(offer.get("currency", "")), "amount": int(offer.get("amount", 0)), "limit": limit, "used": used, "left": maxi(0, limit - used)})
	return out


func get_daily_ad_offer_remaining(offer_id: String, now_ts: int = -1) -> int:
	for offer: Dictionary in daily_ad_offers(now_ts):
		if str(offer["id"]) == offer_id:
			return int(offer["left"])
	return 0


## Pays one use of an offer, in any currency of the data (a golden key offer works like a Gold one).
func claim_daily_ad_offer(offer_id: String, now_ts: int = -1) -> Dictionary:
	if get_daily_ad_offer_remaining(offer_id, now_ts) <= 0:
		return {"claimed": false}
	var offer: Dictionary = Economy.daily_ad_offer(offer_id)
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
	var reward: Dictionary = Economy.weekly_ad_tier(tier)
	if reward.is_empty() or not SaveManager.evaluate_clock_integrity(now_ts):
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
	if weekly_reset <= 0 or (now - weekly_reset) >= Economy.weekly_window_seconds():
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
	var lim: Dictionary = Economy.relief()
	var ok: bool = clock_ok and used < int(lim.get("perDay", 0)) and (mg > 0 or ms > 0) and mg <= int(lim.get("maxMissingGold", 0)) and ms <= int(lim.get("maxMissingStones", 0))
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
