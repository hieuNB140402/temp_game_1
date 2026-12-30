class_name TrialRun
extends RefCounted
## Trial Tower (17.4, data/modes.json `trial`): a tower of 10 floors that changes every Monday 00:00 (device time). Each week its rules
## are drawn from the library by the week's number (the same tower for everyone that week), light to heavy (`slots`: the rule tiers
## of each floor; floors 8-10 stack two). One battle a floor, full HP, the hero's gear and Relics, no Blessings, no Second Wind;
## floor 5 is an Elite, floor 10 a Boss. Each floor's enemy is as strong as the campaign enemy of its role at the floor's reference stage
## (`refStages`, ModeScale) times `scaleMult`. A cleared floor stays cleared for the week. A try is counted when a fight starts and given
## back on a win (leaving or losing costs it): `lossesPerWeek` a week, plus one per rewarded ad, at most `adRetriesPerWeek`.
## The first clear of a floor in a week pays its reward; a replay pays `replayGoldPct` of its gold.
## Save `trial` {week, cleared, claimed, losses, ads, earned, best}. Spec: docs/ai_specs/09_modes.md.

const LOOT: Array[String] = ["gold", "upgradeStones", "gems", "goldenKeys"]

static var _cache_week: int = -100000
static var _cache_guest: bool = false
static var _cache: Array[Dictionary] = []


static func cfg() -> Dictionary: return ModeCatalog.cfg().get("trial", {}) as Dictionary
static func floors() -> int: return maxi(1, int(cfg().get("floors", 10)))


## Device time as seconds after the epoch, as the clock on the wall reads it (GameClock).
static func local_now(now: int = -1) -> int: return GameClock.local(int(ModeCatalog._sm().call("get_now_unix", now)))
static func week_index(now: int = -1) -> int: return GameClock.week_index(int(ModeCatalog._sm().call("get_now_unix", now)))
static func reset_in(now: int = -1) -> int: return GameClock.next_week_in(int(ModeCatalog._sm().call("get_now_unix", now)))
static func reset_text(now: int = -1) -> String: return GameClock.span_text(reset_in(now))   # "3D 4H", "5H 12M", "9M"


## This week's record; a new week starts it over (the best week is kept).
static func store(now: int = -1) -> Dictionary:
	var data: Dictionary = ModeCatalog._sm().get("data") as Dictionary
	var s: Dictionary = data.get("trial", {}) as Dictionary if typeof(data.get("trial")) == TYPE_DICTIONARY else {}
	var w: int = week_index(now)
	if int(s.get("week", -100000)) != w:
		s = {"week": w, "cleared": [], "claimed": [], "losses": 0, "ads": 0, "earned": {"gold": 0, "upgradeStones": 0, "gems": 0}, "best": int(s.get("best", 0))}
		data["trial"] = s
	return s


## The rule library, each rule resolved to a run effect (source TRIAL) with its id, name, desc, icon, tier and exclusions.
static func library() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for v: Variant in cfg().get("rules", []) as Array:
		var e: Dictionary = v as Dictionary
		var r: Dictionary = {}
		if e.has("curse"): r = ModeCatalog.curse(str(e["curse"])).duplicate(true); r.erase("rewardPct")
		elif e.has("mutator"):
			var m: Dictionary = ModeCatalog._dm().call("get_mutator", str(e["mutator"])) as Dictionary
			r = ModeCatalog.resolved({"id": "tr_" + str(e["mutator"]).to_lower(), "mutator": str(e["mutator"]), "name": str(m.get("name", "")), "desc": str(m.get("desc", ""))})
		else: r = e.duplicate(true)
		if r.is_empty(): continue
		for k: String in ["tier", "excludes", "icon"]: if e.has(k): r[k] = e[k]
		r["source"] = "TRIAL"
		out.append(r)
	return out


static func _clash(a: Dictionary, b: Dictionary) -> bool:
	return (a.get("excludes", []) as Array).has(str(b.get("id", ""))) or (b.get("excludes", []) as Array).has(str(a.get("id", "")))


## The tower of week `week` (default: this week): one entry a floor {floor, role, enemyId, statScale, hpScale, atkScale, shieldLayers, rules}.
static func tower(week: int = -100000) -> Array[Dictionary]:
	var w: int = week if week > -100000 else week_index()
	var g: Dictionary = ModeCatalog.guest("TRIAL")
	if w == _cache_week and g.is_empty() != _cache_guest: return _cache   # the guest changes the top of the tower
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("trial_tower:%d" % w)
	var by_tier: Dictionary = {}
	for r: Dictionary in library():
		var t: int = int(r.get("tier", 1))
		if not by_tier.has(t): by_tier[t] = []
		(by_tier[t] as Array).append(r)
	for t: Variant in by_tier: _shuffle(by_tier[t] as Array, rng)
	var c: Dictionary = cfg()
	var pools: Dictionary = c.get("pools", {}) as Dictionary
	var normals: Array = (pools.get("NORMAL", []) as Array).duplicate()
	_shuffle(normals, rng)
	var out: Array[Dictionary] = []
	var used: Array[String] = []
	var ni: int = 0
	for f: int in range(1, floors() + 1):
		var slots: Array = c.get("slots", []) as Array
		var tiers: Array = slots[f - 1] as Array if f - 1 < slots.size() else [1]
		var role: String = role_of(f)
		var eid: String = ""
		if role == "NORMAL": eid = str(normals[ni % normals.size()]); ni += 1
		else:
			var p: Array = pools.get(role, []) as Array
			if role == "BOSS": p = ModeCatalog.bosses("TRIAL", p)
			eid = str(p[posmod(w, p.size())]) if not p.is_empty() else "enemy_gargoyle"   # the bosses take turns by week
		var out_of: Array[String] = used.duplicate()
		if eid == str(g.get("enemyId", "")):   # a rule that leaves his blows without an answer
			for id: Variant in g.get("without", []) as Array: out_of.append(str(id))
		var picks: Array[Dictionary] = _pick(tiers, 0, by_tier, out_of, [])
		for r: Dictionary in picks: used.append(str(r["id"]))
		var sc: Dictionary = scales(f, role, eid)
		out.append({"floor": f, "role": role, "enemyId": eid, "statScale": sc["statScale"], "hpScale": sc["hpScale"], "atkScale": sc["atkScale"], "shieldLayers": _shields(f, role), "rules": picks})
	_cache_week = w; _cache_guest = not g.is_empty(); _cache = out
	return out


## One unused rule per tier in `tiers`, no pair clashing; the first fitting choice in the shuffled order (a later slot that cannot be
## filled sends the earlier one to its next candidate). Empty when no choice fits.
static func _pick(tiers: Array, i: int, by_tier: Dictionary, used: Array[String], picks: Array[Dictionary]) -> Array[Dictionary]:
	if i >= tiers.size(): return picks
	for r: Variant in by_tier.get(int(tiers[i]), []) as Array:
		var rd: Dictionary = r as Dictionary
		if used.has(str(rd["id"])) or picks.any(func(p: Dictionary) -> bool: return _clash(p, rd)): continue
		var next: Array[Dictionary] = picks.duplicate(); next.append(rd)
		var got: Array[Dictionary] = _pick(tiers, i + 1, by_tier, used, next)
		if got.size() == tiers.size(): return got
	if i == 0: return picks
	var none: Array[Dictionary] = []
	return none


static func _shuffle(a: Array, rng: RandomNumberGenerator) -> void:
	for i: int in range(a.size() - 1, 0, -1):
		var j: int = rng.randi_range(0, i)
		var tmp: Variant = a[i]; a[i] = a[j]; a[j] = tmp


## The role of floor `f` (data `roles`: floor 5 an Elite, floor 10 the Boss, the rest NORMAL).
static func role_of(f: int) -> String: return str((cfg().get("roles", {}) as Dictionary).get(str(f), "NORMAL"))


## The campaign stage floor `f` is as strong as ("chapter:stage", data `refStages`, one a floor).
static func ref_stage(f: int) -> String:
	var a: Array = cfg().get("refStages", []) as Array
	return str(a[clampi(f, 1, a.size()) - 1]) if not a.is_empty() else ""


## The multiplier on the campaign node at floor `f`: data `scaleMult`, one number for every floor or a list with one a floor.
static func scale_mult(f: int) -> float:
	var m: Variant = cfg().get("scaleMult", 1.0)
	if typeof(m) == TYPE_ARRAY and not (m as Array).is_empty(): return float((m as Array)[clampi(f, 1, (m as Array).size()) - 1])
	return float(m) if typeof(m) != TYPE_ARRAY else 1.0


## The enemy's strength on floor `f`: {statScale, hpScale, atkScale}, the campaign node of its role (and enemy: Veyrath on the top floor)
## at the floor's reference stage times `scaleMult`. An empty `eid` takes the first enemy of the role's pool.
static func scales(f: int, role: String, eid: String = "") -> Dictionary:
	var pool: Array = (cfg().get("pools", {}) as Dictionary).get(role, []) as Array
	var e: String = eid if not eid.is_empty() else (str(pool[0]) if not pool.is_empty() else "")
	return ModeCatalog.guest_scales("TRIAL", e, ModeScale.times(ModeScale.node_at(role, e, ModeScale.stage_index(ref_stage(f))), scale_mult(f)))


## The enemy's stat scale on floor `f` (the geometric mean of its HP and attack scales: what a screen may print).
static func scale_of(f: int, role: String = "") -> float: return float(scales(f, role if not role.is_empty() else role_of(f))["statScale"])


static func _shields(f: int, role: String) -> int:
	var n: int = 0
	for step: Variant in (cfg().get("shields", {}) as Dictionary).get(role, []) as Array:
		if f >= int((step as Array)[0]): n = int((step as Array)[1])
	return n


static func floor_def(f: int, week: int = -100000) -> Dictionary:
	var t: Array[Dictionary] = tower(week)
	return t[clampi(f, 1, t.size()) - 1]


## The battle node of floor `f` this week.
static func node(f: int) -> Dictionary:
	var d: Dictionary = floor_def(f)
	return {"type": "BATTLE", "role": d["role"], "enemyId": d["enemyId"], "statScale": d["statScale"], "hpScale": d["hpScale"], "atkScale": d["atkScale"], "shieldLayers": d["shieldLayers"], "floor": f}


## The rules of floor `f` as run effects (RunEffects.build's `extra`).
static func effects(f: int, week: int = -100000) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for r: Variant in floor_def(f, week)["rules"] as Array: out.append(r as Dictionary)
	return out


static func rule_names(f: int) -> String:
	var n: Array[String] = []
	for r: Dictionary in effects(f): n.append(Loc.t(str(r.get("name", ""))))
	return " + ".join(n)


# ------------------------------------------------------------------ Tries, clears, rewards

static func _has(a: Variant, f: int) -> bool: return (a as Array).any(func(x: Variant) -> bool: return int(x) == f)   # JSON gives floats


static var _begun: Dictionary = {}   # the floor being fought: {week, first}; a fight may run past Monday 00:00


static func next_floor() -> int:
	for f: int in range(1, floors() + 1): if not is_cleared(f): return f
	return floors() + 1
static func is_cleared(f: int) -> bool: return _has(store()["cleared"], f)
static func is_claimed(f: int) -> bool: return _has(store()["claimed"], f)
static func tries_left() -> int: return int(cfg().get("lossesPerWeek", 5)) + int(store()["ads"]) - int(store()["losses"])
static func ad_available() -> bool: return tries_left() <= 0 and int(store()["ads"]) < int(cfg().get("adRetriesPerWeek", 10))
static func ads_left() -> int: return int(cfg().get("adRetriesPerWeek", 10)) - int(store()["ads"])


## A floor may be fought: the mode is open, a try is left, and it is a cleared floor or the next one.
static func can_start(f: int) -> bool:
	return ModeCatalog.is_open("TRIAL") and f >= 1 and f <= mini(next_floor(), floors()) and tries_left() > 0


## A fight starts: it takes a try (given back on a win).
static func begin(f: int) -> void:
	_begun = {"week": int(store()["week"]), "first": not is_claimed(f)}
	store()["losses"] = int(store()["losses"]) + 1
	ModeCatalog._sm().call("save_game")


static func add_ad_retry() -> void:
	if int(store()["ads"]) < int(cfg().get("adRetriesPerWeek", 10)): store()["ads"] = int(store()["ads"]) + 1
	ModeCatalog._sm().call("save_game")


## The first-clear reward of floor `f` as it is paid: gold, stones, and gems / a Golden Key / a Relic where the data says so.
static func reward(f: int) -> Dictionary:
	var rw: Dictionary = cfg().get("rewards", {}) as Dictionary
	var out: Dictionary = {}
	for k: String in ["gold", "upgradeStones"]:
		var a: Array = rw.get(k, []) as Array
		if f - 1 < a.size(): out[k] = int(a[f - 1])
	for k: String in ["gems", "goldenKeys"]:
		var n: int = int((rw.get(k, {}) as Dictionary).get(str(f), 0))
		if n > 0: out[k] = n
	if _has(rw.get("relicRoll", []), f): out["relic"] = true
	return ModePay.scale(out)   # the modes' payout multiplier (economy.json modeRewards); a replay's gold is a share of this, so it is scaled too


## A floor is won: the try comes back; the first clear this week pays its reward (a Relic rolled here), a replay its share of gold.
## Paid at once. Returns {floor, first, reward}.
static func on_clear(f: int) -> Dictionary:
	var s: Dictionary = store()
	var late: bool = not _begun.is_empty() and int(_begun["week"]) != int(s["week"])   # begun last week: paid as it was then, and this week's tower stays untouched
	var first: bool = bool(_begun["first"]) if late else not _has(s["claimed"], f)
	_begun = {}
	if late: s = s.duplicate(true)
	s["losses"] = maxi(0, int(s["losses"]) - 1)
	var rew: Dictionary = reward(f) if first else {"gold": roundi(float(reward(f).get("gold", 0)) * float(cfg().get("replayGoldPct", 0.2)))}
	if first:
		(s["claimed"] as Array).append(f)
		if bool(rew.get("relic", false)):
			var rid: String = RelicVault.roll_drop("BOSS", null, true)
			if not rid.is_empty(): rew["relicId"] = rid; rew["relicNew"] = bool(RelicVault.grant(rid, false).get("new", false))
	if not _has(s["cleared"], f): (s["cleared"] as Array).append(f)
	s["best"] = maxi(int(s.get("best", 0)), (s["cleared"] as Array).size())
	var sm: Node = ModeCatalog._sm()
	var earned: Dictionary = s["earned"] as Dictionary
	for k: String in LOOT:
		var n: int = int(rew.get(k, 0))
		if n <= 0: continue
		sm.call("add_currency", k, n, false)
		if earned.has(k): earned[k] = int(earned[k]) + n
	sm.call("save_game")
	return {"floor": f, "first": first, "reward": rew}


## What the tower paid this week (the strip's bag).
static func earned() -> Dictionary: return (store()["earned"] as Dictionary).duplicate()


## "+300 GOLD  •  +12 STONES  •  +40 GEMS  •  +1 SPECIAL KEY  •  RELIC"
static func reward_text(rew: Dictionary) -> String:
	var parts: Array[String] = []
	for it: Array in [["gold", "GOLD"], ["upgradeStones", "STONES"], ["hellEmber", "HELL EMBER"], ["gems", "GEMS"], ["goldenKeys", "SPECIAL KEY"]]:
		if int(rew.get(it[0], 0)) > 0: parts.append("+%s %s" % [UiKit.fmt_short(int(rew[it[0]])), Loc.t(str(it[1]))])
	if rew.has("relicId"): parts.append(Loc.t("RELIC: %s") % Loc.up(str(RelicVault.def(str(rew["relicId"])).get("name", ""))))
	elif bool(rew.get("relic", false)): parts.append(Loc.t("A RELIC"))
	return "  •  ".join(parts)
