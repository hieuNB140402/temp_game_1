class_name SaveMigration
extends RefCounted

## Keeps the save's roster in line with heroes.json after a load: a hero that is no longer in the game
## (heroes.json `retiredHeroes`) leaves the roster, its gear goes back to the bag (the items stay in the
## inventory, only the hero's equipped map is dropped), a refund it lists is paid once, and the selected hero
## falls back to the first hero in the game. FREE heroes are added as before. A hero trial (the ad's free play of a locked hero,
## roster.heroTrial {heroId, expiresAt}) ends when its time is up (`expire_trial`).

const DEFAULT_HERO := "hero_aldric_veyr"


static func sync_roster(data: Dictionary, dm: Node, now: int = -1) -> void:
	var known: Array[String] = []
	for h: Dictionary in dm.call("get_all_heroes"):
		known.append(str(h.get("id", "")))
	if known.is_empty():
		return
	var roster: Dictionary = data.get("roster", {})
	var unlocked: Array = roster.get("unlockedHeroes", [])
	_refund_retired(data, unlocked, dm)
	var kept: Array = []
	for hid: Variant in unlocked:
		if known.has(str(hid)) and not kept.has(str(hid)):
			kept.append(str(hid))
	for h: Dictionary in dm.call("get_all_heroes"):
		var hid: String = str(h.get("id", ""))
		if str(h.get("unlockType", "")) == "FREE" and not kept.has(hid):
			kept.append(hid)
	roster["unlockedHeroes"] = kept
	var equipped: Dictionary = roster.get("equipped", {})
	for hid: Variant in equipped.keys():
		if not known.has(str(hid)):
			equipped.erase(hid)
	roster["equipped"] = equipped
	var sel: String = str(roster.get("selectedHeroId", ""))
	if not kept.has(sel):
		roster["selectedHeroId"] = DEFAULT_HERO if kept.has(DEFAULT_HERO) else (str(kept[0]) if not kept.is_empty() else known[0])
	var trial: Dictionary = roster.get("heroTrial", {})
	if not str(trial.get("heroId", "")).is_empty() and not known.has(str(trial.get("heroId", ""))):
		trial["heroId"] = ""; trial["expiresAt"] = 0; roster["heroTrial"] = trial
	data["roster"] = roster
	expire_trial(data, now if now >= 0 else int(Time.get_unix_time_from_system()))


## Ends a hero trial whose `expiresAt` has passed (time never goes back: the latest time the save has seen counts): the record is cleared
## and, when the trial hero is still locked and still the selected one, the selection falls back to the default hero. True when a trial ended.
static func expire_trial(data: Dictionary, now: int) -> bool:
	var roster: Dictionary = data.get("roster", {})
	var trial: Dictionary = roster.get("heroTrial", {})
	var hid: String = str(trial.get("heroId", ""))
	var seen: int = int((data.get("antiCheat", {}) as Dictionary).get("maxTimestampEverSeen", 0))
	if hid.is_empty() or maxi(now, seen) < int(trial.get("expiresAt", 0)):
		return false
	roster["heroTrial"] = {"heroId": "", "expiresAt": 0}
	var unlocked: Array = roster.get("unlockedHeroes", [])
	if str(roster.get("selectedHeroId", "")) == hid and not unlocked.has(hid):
		roster["selectedHeroId"] = DEFAULT_HERO if unlocked.has(DEFAULT_HERO) or unlocked.is_empty() else str(unlocked[0])
	data["roster"] = roster
	return true


## Pays a retired hero's refund (heroes.json `retiredHeroes[].refund`, e.g. the Gems it was bought with) once.
static func _refund_retired(data: Dictionary, unlocked: Array, dm: Node) -> void:
	var mig: Dictionary = data.get("migrations", {})
	var paid: Array = mig.get("retiredHeroesRefunded", [])
	var cur: Dictionary = data.get("currencies", {})
	for r: Dictionary in dm.call("get_retired_heroes"):
		var hid: String = str(r.get("id", ""))
		if not unlocked.has(hid) or paid.has(hid):
			continue
		var refund: Dictionary = r.get("refund", {})
		for key: Variant in refund.keys():
			cur[str(key)] = int(cur.get(str(key), 0)) + int(refund[key])
		paid.append(hid)
	data["currencies"] = cur
	mig["retiredHeroesRefunded"] = paid
	data["migrations"] = mig
