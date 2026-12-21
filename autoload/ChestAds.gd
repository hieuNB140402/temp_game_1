class_name ChestAds
extends RefCounted
## The free-ad opening of a chest: data/lootboxes.json `dailyAdFreeLimit` a day and `adCooldownSeconds` between two (save:
## adMilestones.boxAdHistory[box id] = {dayKey, count, lastTs}). One reading serves the gate, so the Shop can grey the button before an
## ad plays (InventoryManager.can_open_free_ad), and the payment itself (InventoryManager.open_lootbox with "AD").

## {available, readyIn, used, limit}. readyIn: seconds until a free open is allowed (0 = now); -1 = not at all (the chest has no ad
## opening, or the clock was turned back). With the day's limit used up it is the time to the next day, or the cooldown if that is longer.
static func status(box: Dictionary, now_ts: int = -1) -> Dictionary:
	var limit: int = int(box.get("dailyAdFreeLimit", 0))
	var closed: Dictionary = {"available": false, "readyIn": -1, "used": 0, "limit": limit}
	if limit <= 0 or not SaveManager.evaluate_clock_integrity(now_ts):
		return closed
	var now: int = SaveManager.get_now_unix(now_ts)
	var rec: Dictionary = _history().get(str(box.get("id", "")), {})
	var used: int = int(rec.get("count", 0)) if str(rec.get("dayKey", "")) == SaveManager.get_day_key(now) else 0
	var last_ts: int = int(rec.get("lastTs", 0))
	var wait: int = maxi(0, int(box.get("adCooldownSeconds", 0)) - (now - last_ts)) if last_ts > 0 else 0
	if used >= limit:
		wait = maxi(wait, GameClock.next_day_in(now))
	return {"available": wait == 0, "readyIn": wait, "used": used, "limit": limit}


## Takes one free open if the gate allows it (and counts the ad for the weekly tiers): true when taken.
static func take(box: Dictionary, now_ts: int = -1) -> bool:
	var st: Dictionary = status(box, now_ts)
	if not bool(st["available"]):
		return false
	var now: int = SaveManager.get_now_unix(now_ts)
	var milestones: Dictionary = SaveManager.data.get("adMilestones", {})
	var history: Dictionary = _history()
	history[str(box.get("id", ""))] = {"dayKey": SaveManager.get_day_key(now), "count": int(st["used"]) + 1, "lastTs": now}
	milestones["boxAdHistory"] = history
	SaveManager.data["adMilestones"] = milestones
	RetentionSystem.record_ad_watched(now_ts)
	return true


static func _history() -> Dictionary:
	return (SaveManager.data.get("adMilestones", {}) as Dictionary).get("boxAdHistory", {}) as Dictionary
