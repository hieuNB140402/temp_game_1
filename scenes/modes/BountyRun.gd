class_name BountyRun
extends RefCounted
## Bounty Hunt (17.6, data/modes.json `bounty`): three bounties a day, Easy, Medium and Hard, the same for everyone that day (drawn by
## the day key). Each is one duel with a target (Malvok or a boss) under a trait (one rule of the library: faster, harder hits, more HP,
## echoes, erupting ground, more shields; the target takes the trait's epithet and tint) and conditions (win within N of your turns,
## take at most N hits, N Perfects before the kill, finish with EXECUTE, or a sealed rule of the Trial Tower). Hard has two. Breaking a
## condition fails the bounty at once (BountyWatch); tries are free and unlimited, each bounty pays once a day. Full HP, the hero's gear
## and Relics, no Blessings, no Second Wind. The target's strength and the reward follow the highest stage cleared: the target is as
## strong as it has been up to that stage (times the tier's scale), the reward is that stage's gold and stones times the tier's
## multiplier (Hard adds gems). All three in a day: `allClear` more. Save `bounty` {day, claimed, bonus, earned, total}.
## Spec: docs/ai_specs/09_modes.md.

const LOOT: Array[String] = ["gold", "upgradeStones", "hellEmber", "gems", "goldenKeys"]

static var _cache_key: String = ""
static var _cache: Array[Dictionary] = []


static func cfg() -> Dictionary: return ModeCatalog.cfg().get("bounty", {}) as Dictionary
static func _now(now: int) -> int: return int(ModeCatalog._sm().call("get_now_unix", now))
static func day_key(now: int = -1) -> String: return str(ModeCatalog._sm().call("get_day_key", _now(now)))
static func reset_text(now: int = -1) -> String: return GameClock.span_text(GameClock.next_day_in(_now(now)))   # "5H 12M"
static func count() -> int: return (cfg().get("tiers", []) as Array).size()


## Today's record; a new day starts it over (the bounties ever claimed are kept).
static func store(now: int = -1) -> Dictionary:
	var data: Dictionary = ModeCatalog._sm().get("data") as Dictionary
	if typeof(data.get("bounty")) != TYPE_DICTIONARY: data["bounty"] = {}
	var s: Dictionary = data["bounty"] as Dictionary
	var d: String = day_key(now)
	if str(s.get("day", "")) != d:
		s["day"] = d; s["claimed"] = []; s["bonus"] = false; s["earned"] = {"gold": 0, "upgradeStones": 0, "gems": 0}
	if typeof(s.get("claimed")) != TYPE_ARRAY: s["claimed"] = []
	if typeof(s.get("earned")) != TYPE_DICTIONARY: s["earned"] = {"gold": 0, "upgradeStones": 0, "gems": 0}
	s["total"] = int(s.get("total", 0))
	return s


# ------------------------------------------------------------------ Strength and reward follow the highest stage cleared

## The highest stage cleared (the first stage before any).
static func level() -> Dictionary:
	var all: Array = ModeCatalog._dm().call("get_all_stages") as Array
	var cleared: Dictionary = ((ModeCatalog._sm().get("data") as Dictionary).get("progression", {}) as Dictionary).get("clearedStages", {}) as Dictionary
	var best: Dictionary = (all[0] as Dictionary) if not all.is_empty() else {}
	for v: Variant in all:
		var st: Dictionary = v as Dictionary
		if bool(cleared.get("%d:%d" % [int(st.get("chapter", 0)), int(st.get("stage", 0))], false)): best = st
	return best


static func level_name(lv: Dictionary = {}) -> String:
	var l: Dictionary = lv if not lv.is_empty() else level()
	return "%d-%d" % [int(l.get("chapter", 1)), int(l.get("stage", 1))]


## The target as it stands at stage `lv`: the strongest it has been as an Elite or a Boss up to that stage (its role, stat scales and
## shields there); a target not met yet takes its first appearance. The search is ModeScale's: Boss Rush and Survival share it.
static func target_node(eid: String, lv: Dictionary) -> Dictionary: return ModeScale.best_node(eid, lv)


## The late targets (data `late`: Syzareth, Azkarn): on some days one of them takes the place of the target of tier `tier`, for a player who has cleared stage
## `after`. The day key gives one roll, each target owns its own `chance` of it in the order of the list, so never two on a day. {} when none is on the board
## of `day`. `without`: the conditions that would leave one of his blows without an answer, or that a fight so long cannot meet.
static func late_target(day: String, lv: Dictionary, tier: String) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("bounty late:" + day)
	var roll: float = rng.randf()
	for v: Variant in cfg().get("late", []) as Array:
		var l: Dictionary = v as Dictionary
		if roll < float(l["chance"]): return l if str(l["tier"]) == tier and ModeScale.stage_index(ModeScale.key_of(lv)) >= ModeScale.stage_index(str(l["after"])) else {}
		roll -= float(l["chance"])
	return {}


# ------------------------------------------------------------------ Today's three bounties

static func _shuffle(a: Array, rng: RandomNumberGenerator) -> void:
	for i: int in range(a.size() - 1, 0, -1):
		var j: int = rng.randi_range(0, i)
		var tmp: Variant = a[i]; a[i] = a[j]; a[j] = tmp


## A trait as shown and as fought: its epithet and tint, the name / desc / icon of the rule it brings, and that rule as a run effect.
static func trait_of(t: Dictionary) -> Dictionary:
	var out: Dictionary = t.duplicate(true)
	if t.has("curse"):
		var c: Dictionary = ModeCatalog.curse(str(t["curse"])).duplicate(true)
		c.erase("rewardPct"); c["source"] = "BOUNTY"
		out["effect"] = c
		for k: String in ["name", "desc", "icon"]: if not out.has(k): out[k] = c.get(k, "")
	return out


## The conditions the tier `tier` may draw from, each resolved: {id, name, desc (its number in), icon, n, rule (a sealed rule's effect)}.
static func _pool(tier: String) -> Array[Dictionary]:
	var lib: Dictionary = {}
	for r: Dictionary in TrialRun.library(): lib[str(r.get("id", ""))] = r
	var out: Array[Dictionary] = []
	for v: Variant in cfg().get("conditions", []) as Array:
		var c: Dictionary = (v as Dictionary).duplicate(true)
		if c.has("tiers") and not (c["tiers"] as Array).has(tier): continue
		if c.has("rule"):
			var r: Dictionary = (lib.get(str(c["rule"]), {}) as Dictionary).duplicate(true)
			if r.is_empty(): continue
			r["source"] = "BOUNTY"
			c["effect"] = r
			for k: String in ["name", "desc", "icon"]: c[k] = r.get(k, "")
		c["n"] = int((c.get("n", {}) as Dictionary).get(tier, 0))
		for k: String in ["desc", "short"]: if c.has(k): c[k] = Loc.t(str(c[k])) % int(c["n"]) if str(c[k]).contains("%d") else Loc.t(str(c[k]))   # "short": the poster's line; the text is built in the player's language
		out.append(c)
	return out


static func _clash(a: Dictionary, b: Dictionary) -> bool:
	if a.has("rule") and b.has("rule"): return true   # one sealed rule a bounty
	return (a.get("excludes", []) as Array).has(str(b.get("id", ""))) or (b.get("excludes", []) as Array).has(str(a.get("id", "")))


## Today's bounties (by the day key: the same targets, traits and conditions for everyone; strength and reward by the player's level).
static func today(now: int = -1) -> Array[Dictionary]:
	var lv: Dictionary = level()
	var day: String = day_key(now)
	var key: String = "%s|%s|%s" % [day, level_name(lv), Loc.lang()]
	if key != _cache_key: _cache = board(day, lv); _cache_key = key
	return _cache


## The board of day `day` at level `lv`.
static func board(day: String, lv: Dictionary) -> Array[Dictionary]:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("bounty:" + day)
	var c: Dictionary = cfg()
	var targets: Array = (c.get("targets", []) as Array).duplicate(); _shuffle(targets, rng)
	var traits: Array = (c.get("traits", []) as Array).duplicate(); _shuffle(traits, rng)
	var dm: Node = ModeCatalog._dm()
	var out: Array[Dictionary] = []
	var tiers: Array = c.get("tiers", []) as Array
	for i: int in tiers.size():
		var tier: Dictionary = tiers[i] as Dictionary
		var eid: String = str(targets[i % targets.size()])
		var tr: Dictionary = trait_of(traits[i % traits.size()] as Dictionary)
		var pool: Array[Dictionary] = _pool(str(tier["id"])); _shuffle(pool, rng)
		var late: Dictionary = late_target(day, lv, str(tier["id"]))
		if not late.is_empty():
			eid = str(late["enemyId"])
			tier = tier.merged({"statScale": float(late.get("statScale", 1.0))}, true)   # late_scale
			pool = pool.filter(func(q: Dictionary) -> bool: return not (late["without"] as Array).has(str(q["id"])))
		var conds: Array[Dictionary] = []
		for p: Dictionary in pool:
			if conds.size() >= int(tier.get("conditions", 1)): break
			if conds.any(func(q: Dictionary) -> bool: return _clash(p, q)): continue
			conds.append(p)
		var tn: Dictionary = target_node(eid, lv)
		var base: String = str((dm.call("get_enemy", eid) as Dictionary).get("name", eid))
		out.append({"index": i, "tier": str(tier["id"]), "tierName": str(tier.get("name", "")), "color": Color(str(tier.get("color", "#ffffff"))),
			"enemyId": eid, "baseName": base, "name": "%s %s" % [Loc.t(base), Loc.t(str(tr.get("epithet", "")))], "trait": tr, "conditions": conds,
			"role": str(tn["role"]), "tierScale": float(tier.get("statScale", 1.0)), "statScale": snappedf(float(tn["statScale"]) * float(tier.get("statScale", 1.0)), 0.01),
			"hpScale": snappedf(float(tn["hpScale"]) * float(tier.get("statScale", 1.0)), 0.01), "atkScale": snappedf(float(tn["atkScale"]) * float(tier.get("statScale", 1.0)), 0.01),
			"shieldLayers": int(tn["shieldLayers"]) + int(tr.get("shieldBonus", 0)), "reward": _reward(tier, lv)})
	return out


static func bounty(i: int) -> Dictionary:
	var t: Array[Dictionary] = today()
	return t[clampi(i, 0, t.size() - 1)] if not t.is_empty() else {}


## The battle node of bounty `i`: the target, its strength, and the name and title the HUD shows (the target's own name, its epithet in
## the title slot beside it, which trims itself before the name does: a long full name would overflow the enemy's card).
static func node(i: int) -> Dictionary: return node_of(bounty(i))


static func node_of(b: Dictionary) -> Dictionary:
	return {"type": "BATTLE", "role": b["role"], "enemyId": b["enemyId"], "statScale": b["statScale"], "hpScale": b["hpScale"], "atkScale": b["atkScale"], "shieldLayers": b["shieldLayers"],
		"name": b["baseName"], "title": str((b["trait"] as Dictionary).get("epithet", "")), "bounty": int(b["index"])}


## The run effects of bounty `i`: its trait's rule and its sealed rules (RunEffects.build's `extra`).
static func effects(i: int) -> Array[Dictionary]: return effects_of(bounty(i))


static func effects_of(b: Dictionary) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if b.is_empty(): return out
	var tr: Dictionary = b["trait"] as Dictionary
	if tr.has("effect"): out.append(tr["effect"] as Dictionary)
	for v: Variant in b["conditions"] as Array:
		if (v as Dictionary).has("effect"): out.append((v as Dictionary)["effect"] as Dictionary)
	return out


# ------------------------------------------------------------------ Claims and rewards

static func _reward(tier: Dictionary, lv: Dictionary) -> Dictionary:
	var r: Dictionary = lv.get("rewards", {}) as Dictionary
	var m: float = float(tier.get("rewardMult", 1.0))
	var out: Dictionary = {"gold": roundi(float(r.get("gold", 0)) * m / 10.0) * 10, "upgradeStones": roundi(float(r.get("upgradeStones", 0)) * m)}
	for k: String in ["hellEmber", "gems"]: if int(tier.get(k, 0)) > 0: out[k] = int(tier[k])
	return ModePay.scale(out)   # the modes' payout multiplier (economy.json modeRewards): what the poster shows is what is paid


## The bonus for all three bounties of a day (data `allClear`), as it is paid.
static func all_clear() -> Dictionary: return ModePay.scale((cfg().get("allClear", {}) as Dictionary).duplicate())


static func is_claimed(i: int) -> bool: return (store()["claimed"] as Array).any(func(x: Variant) -> bool: return int(x) == i)   # JSON gives floats
static func claimed_count() -> int: return (store()["claimed"] as Array).size()
static func can_start(i: int) -> bool: return ModeCatalog.is_open("BOUNTY") and i >= 0 and i < count() and not is_claimed(i)


## The first unclaimed bounty after `i` (wrapping), -1 when all are claimed.
static func next_open(i: int) -> int:
	for k: int in range(1, count() + 1):
		var j: int = posmod(i + k, count())
		if not is_claimed(j): return j
	return -1


static var _begun: Dictionary = {}   # the bounty being fought: {day, first, reward}; a fight may run past midnight


## A bounty's fight starts: its battle node.
static func begin(i: int) -> Dictionary:
	_begun = {"day": str(store()["day"]), "first": not is_claimed(i), "reward": (bounty(i)["reward"] as Dictionary).duplicate()}
	return node(i)


## Bounty `i` is won with its conditions met: its reward is paid at once; the third claim of the day pays `allClear` too.
## Returns {index, first, reward, bonus}.
static func on_clear(i: int) -> Dictionary:
	var s: Dictionary = store()
	var late: bool = not _begun.is_empty() and str(_begun["day"]) != str(s["day"])   # begun before midnight: yesterday's order is paid, today's three stay open
	var first: bool = bool(_begun["first"]) if late else not is_claimed(i)
	var rew: Dictionary = {} if not first else ((_begun["reward"] if late else bounty(i)["reward"]) as Dictionary).duplicate()
	_begun = {}
	if late: s = s.duplicate(true)
	var bonus: Dictionary = {}
	if first:
		(s["claimed"] as Array).append(i)
		s["total"] = int(s["total"]) + 1
		if not late and claimed_count() >= count() and not bool(s["bonus"]):
			s["bonus"] = true; bonus = all_clear()
	var sm: Node = ModeCatalog._sm()
	var earned: Dictionary = s["earned"] as Dictionary
	for d: Dictionary in [rew, bonus]:
		for k: String in LOOT:
			var n: int = int(d.get(k, 0))
			if n <= 0: continue
			sm.call("add_currency", k, n, false)
			if earned.has(k): earned[k] = int(earned[k]) + n
	sm.call("save_game")
	return {"index": i, "first": first, "reward": rew, "bonus": bonus}


## What the bounties paid today (the strip's bag).
static func earned() -> Dictionary: return (store()["earned"] as Dictionary).duplicate()


## "+750 GOLD  •  +35 STONES  •  +25 GEMS  •  +1 SPECIAL KEY"
static func reward_text(rew: Dictionary) -> String: return TrialRun.reward_text(rew)


## The conditions in a line: "Win within 7 of your turns + No Skills".
static func condition_names(b: Dictionary) -> String:
	var n: Array[String] = []
	for v: Variant in b.get("conditions", []) as Array:
		var c: Dictionary = v as Dictionary
		n.append(str(c.get("desc", "")) if not c.has("rule") else Loc.t(str(c.get("name", ""))))
	return "  +  ".join(n)
