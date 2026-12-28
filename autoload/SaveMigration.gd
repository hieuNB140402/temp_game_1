class_name SaveMigration
extends RefCounted

## Keeps the save's roster in line with heroes.json after a load: a hero that is no longer in the game
## (heroes.json `retiredHeroes`) leaves the roster (what he wore stays in the bag), a refund it lists is paid once, and the selected hero
## falls back to the first hero in the game. FREE heroes are added as before. A hero trial (the ad's free play of a locked hero,
## roster.heroTrial {heroId, expiresAt}) ends when its time is up (`expire_trial`). `rename_gear` turns the old 20 items into the new ones.

const DEFAULT_HERO := "hero_aldric_veyr"
## The free skills that cost something now, by the mark a save carries once it was given them: Aldric's until 2026-12-25, the others' until 2026-12-28.
const OLD_STARTERS: Dictionary = {
	"aldricStarters": {"hero_aldric_veyr": ["n_rend", "n_bulwark"]},
	"branchStarters": {"hero_hellfire_samurai": ["n_guard", "n_mark"], "hero_althea_cineris": ["n_ac_moonmark", "n_ac_aegis"], "hero_valeria_veyr": ["n_vv_riposte", "n_vv_wave"]},
}
## The 20 items before 2026-12-23 and the new item each became: the same slot and rank, the nearest leaning.
const OLD_GEAR: Dictionary = {
	"eq_iron_katana": "eq_katana_r",
	"eq_grave_cleaver": "eq_spear_sr",
	"eq_oathbreaker_blade": "eq_spear_s",
	"eq_crimson_reaper": "eq_sword_ss",
	"eq_eclipse_reaver": "eq_katana_sss",
	"eq_tattered_haori": "eq_plate_r",
	"eq_penitent_shroud": "eq_cloak_sr",
	"eq_crypt_plate": "eq_plate_s",
	"eq_sovereign_mail": "eq_plate_ss",
	"eq_hellforged_plate": "eq_plate_sss",
	"eq_bone_signet": "eq_ruby_ring_r",
	"eq_iron_band": "eq_sapphire_ring_sr",
	"eq_blood_loop": "eq_pendant_s",
	"eq_eclipse_band": "eq_bracelet_ss",
	"eq_dying_sun_band": "eq_pendant_sss",
	"eq_ember_charm": "eq_scroll_r",
	"eq_ashen_rosary": "eq_taiji_sr",
	"eq_void_bell": "eq_soulstone_s",
	"eq_warden_seal": "eq_soulstone_ss",
	"eq_black_sun_heart": "eq_soulstone_sss",
}


## Every old item id in the save (the bag, the gear found in an open run) becomes the new one; levels, instance ids and who wears what stay.
static func rename_gear(v: Variant) -> Variant:
	if v is Dictionary:
		for k: Variant in (v as Dictionary).keys():
			v[k] = rename_gear(v[k])
	elif v is Array:
		for i: int in range((v as Array).size()):
			v[i] = rename_gear(v[i])
	elif v is String and OLD_GEAR.has(v):
		return OLD_GEAR[v]
	return v


## A save from before the tutorial belongs to someone who knows the game: he is not taught, only the settings offer it.
static func no_tutorial(data: Dictionary) -> void:
	if not data.has("tutorial"): data["tutorial"] = {"step": "DONE", "gift": true, "sword": "", "seen": ["SHOP", "QUESTS", "ARCHIVE", "UPGRADE"]}


## A save from before the free skills of a hero became one whole branch keeps the two that were free, for each hero the player owns (once: the mark says it is done).
static func keep_old_starters(data: Dictionary) -> void:
	var mig: Dictionary = data.get("migrations", {}) as Dictionary
	var trees: Dictionary = data.get("skillTree", {}) as Dictionary
	var owned: Array = (data.get("roster", {}) as Dictionary).get("unlockedHeroes", []) as Array
	for mark: String in OLD_STARTERS:
		if mig.has(mark): continue
		mig[mark] = true
		for hero: String in OLD_STARTERS[mark]:
			if hero != DEFAULT_HERO and not owned.has(hero): continue
			var his: Dictionary = trees.get(hero, {}) as Dictionary
			var open: Array = his.get("unlocked", []) as Array
			for id: String in OLD_STARTERS[mark][hero]:
				if not open.has(id): open.append(id)
			his["unlocked"] = open; trees[hero] = his
	data["migrations"] = mig; data["skillTree"] = trees


## The marks of a new save, which has nothing to keep.
static func starter_marks() -> Dictionary:
	var out: Dictionary = {}
	for mark: String in OLD_STARTERS: out[mark] = true
	return out


## A save that had cleared the last stage there was goes on when newer chapters were added: the stage after the last cleared one opens.
static func open_next_stage(data: Dictionary, dm: Node) -> void:
	var prog: Dictionary = data.get("progression", {}) as Dictionary
	var ch: int = int(prog.get("highestChapter", 1)); var st: int = int(prog.get("highestStage", 1))
	if dm == null or not (prog.get("clearedStages", {}) as Dictionary).has("%d:%d" % [ch, st]): return
	for next: Vector2i in [Vector2i(ch, st + 1), Vector2i(ch + 1, 1)]:
		if (dm.call("get_stage", next.x, next.y) as Dictionary).is_empty(): continue
		prog["highestChapter"] = next.x; prog["highestStage"] = next.y
		return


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
	var sel: String = str(roster.get("selectedHeroId", ""))
	if not kept.has(sel):
		roster["selectedHeroId"] = DEFAULT_HERO if kept.has(DEFAULT_HERO) else (str(kept[0]) if not kept.is_empty() else known[0])
	var trial: Dictionary = roster.get("heroTrial", {})
	if not str(trial.get("heroId", "")).is_empty() and not known.has(str(trial.get("heroId", ""))):
		trial["heroId"] = ""; trial["expiresAt"] = 0; roster["heroTrial"] = trial
	data["roster"] = roster
	_share_worn(data, dm, known)
	expire_trial(data, now if now >= 0 else int(Time.get_unix_time_from_system()))


## Until 2026-12-24 each hero wore his own gear and Relics (roster.equipped, relics.equipped: hero id -> ...). Now one set serves them all:
## what the selected hero wore, and in a slot he left free the best piece another hero wore. The rest stays in the bag.
static func _share_worn(data: Dictionary, dm: Node, known: Array[String]) -> void:
	var roster: Dictionary = data["roster"]
	var first: Array[String] = [str(roster.get("selectedHeroId", ""))]
	for hid: String in known:
		if not first.has(hid): first.append(hid)
	if roster.has("equipped"):
		var per_hero: Dictionary = roster["equipped"]
		var value: Dictionary = {}   # instance id -> how good it is
		for it: Variant in data.get("inventory", []):
			var item: Dictionary = it as Dictionary
			var rank: String = str((dm.call("get_equipment", str(item.get("templateId", ""))) as Dictionary).get("rank", "R"))
			value[str(item.get("instanceId", ""))] = RankStyle.gear_index(rank) * 1000 + int(item.get("level", 1))
		var worn: Dictionary = roster.get("worn", {})
		for slot: String in ["WEAPON", "ARMOR", "RING", "TALISMAN"]:
			if not str(worn.get(slot, "")).is_empty(): continue
			var best: String = ""
			for hid: String in first:
				var iid: String = str((per_hero.get(hid, {}) as Dictionary).get(slot, ""))
				if value.has(iid) and int(value[iid]) > int(value.get(best, -1)): best = iid
				if hid == first[0] and not best.is_empty(): break
			worn[slot] = best
		roster["worn"] = worn
		roster.erase("equipped")
	var relics: Dictionary = data.get("relics", {})
	if relics.has("equipped"):
		var sets: Dictionary = relics["equipped"]
		var on: Array = relics.get("worn", [])
		for hid: String in first:
			var his: Array = sets.get(hid, [])
			for i: int in range(his.size()):
				if on.size() <= i: on.append("")
				if str(on[i]).is_empty() and not on.has(his[i]): on[i] = str(his[i])
		relics["worn"] = on
		relics.erase("equipped")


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
