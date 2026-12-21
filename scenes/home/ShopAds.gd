class_name ShopAds
extends RefCounted
## What the Shop asks of the ad economy, in one place: the daily ad offers (RetentionSystem.daily_ad_offers / claim_daily_ad_offer) and the
## A chest's free ad (InventoryManager.can_open_free_ad / free_ad_ready_in).


## The daily ad offers, each {id, currency, amount, limit, used, left}.
static func offers() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for v: Variant in _n("RetentionSystem").call("daily_ad_offers") as Array:
		out.append(v as Dictionary)
	return out


## Pays one daily offer (the reward is added to the wallet): {claimed, currency, amount}.
static func claim(offer_id: String) -> Dictionary:
	return _n("RetentionSystem").call("claim_daily_ad_offer", offer_id) as Dictionary


## The weekly ad tiers (Economy.weekly_ad_tiers, each {ads, currency, amount}) and this week's count: {watched, claimed (tier numbers taken), tiers}.
## The offer list is read first so the week's window is brought up to date (it resets the count and the claims once it is over).
static func weekly() -> Dictionary:
	_n("RetentionSystem").call("daily_ad_offers")
	var ms: Dictionary = ((_n("SaveManager").get("data") as Dictionary).get("adMilestones", {}) as Dictionary)
	return {"watched": int(ms.get("weeklyAdsWatched", 0)), "claimed": ms.get("claimedWeeklyTiers", []) as Array, "tiers": Economy.weekly_ad_tiers()}


## Takes a weekly tier's reward: {claimed, tier, currency, amount}.
static func claim_weekly(tier: int) -> Dictionary:
	return _n("RetentionSystem").call("claim_weekly_ad_milestone", tier) as Dictionary


## Is the box's free ad ready (its daily limit not reached, its cooldown over)?
static func can_open_free_ad(box_id: String) -> bool:
	return bool(_n("InventoryManager").call("can_open_free_ad", box_id))


## Seconds until the box's next free ad: 0 when it is ready, -1 when the box has none (or the clock was turned back).
static func free_ad_ready_in(box_id: String) -> int:
	return int(_n("InventoryManager").call("free_ad_ready_in", box_id))


## "3:59:12" or "12:05": a countdown for a button.
static func clock(seconds: int) -> String:
	var s: int = maxi(0, seconds)
	var h: int = s / 3600
	var m: int = (s % 3600) / 60
	return "%d:%02d:%02d" % [h, m, s % 60] if h > 0 else "%d:%02d" % [m, s % 60]


static func _n(node_name: String) -> Node:
	return (Engine.get_main_loop() as SceneTree).root.get_node(node_name)
