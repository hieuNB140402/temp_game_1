class_name SurvivalRun
extends RefCounted
## Survival Arena (17.8, data/modes.json `survival`): waves back to back, one enemy a wave with affixes (EnemyAffixes) drawn from five
## (Regenerating, Guarded, Furious, Hexing, Swift; none twice in a wave): `affixCount` says how many from which wave (1, then 2 from
## wave 5, 3 from wave 10). Every `bossEvery`-th wave the enemy is a boss (the listed bosses in turn), else Malvok as an Elite. The hero's HP and state carry from wave to wave; after each wave a share of Max HP comes back, and every `pickEvery`
## waves one of three (a RARE Blessing, a rest, the spoils); at most `maxBlessings` Blessings (the oldest fades). Strength follows the
## highest stage cleared (BountyRun.target_node) times the arena's scale, growing a little per wave up to a cap; from wave `rules.from`
## a rule of the Abyss's ladder joins every `rules.every` waves. Free and unlimited; one Second Wind a run, then the run ends.
## Rewards, paid at once and kept on a fall: weekly milestones (the first time waves 5, 10, 15, 20 are cleared in a week: gold and
## stones at the stage's rate times the milestone's multiplier, gems; 20 adds a Golden Key; the week turns Monday 00:00) and first-ever
## milestones (gems, a Relic at 10, a Golden Key at 20). Record: the best wave. Save `survival` {week, claimed, first, best, runs}.
## Spec: docs/ai_specs/09_modes.md.

const LOOT: Array[String] = ["gold", "upgradeStones", "gems", "goldenKeys"]

var wave: int = 1        # the wave being fought
var cleared: int = 0     # waves cleared this run
var rules: Array[Dictionary] = []       # the Abyss ladder rules in force (source SURVIVAL)
var new_rules: Array[Dictionary] = []   # the ones that joined on this wave (the call names them)
var paid: Dictionary = {"gold": 0, "upgradeStones": 0, "gems": 0, "goldenKeys": 0}   # what this run's milestones and spoils paid
var spoils_ready: int = 0   # gold the spoils card gives after this milestone (0: the week's reward was claimed before)
var hits: int = 0
var new_best: bool = false   # this run passed the record
var lv: Dictionary = {}     # the stage the strength follows (BountyRun.level at the start)
var rng := RandomNumberGenerator.new()
var seed_base: int = 0   # the affixes of each wave follow it


static func cfg() -> Dictionary: return ModeCatalog.cfg().get("survival", {}) as Dictionary
static func _now(now: int) -> int: return int(ModeCatalog._sm().call("get_now_unix", now))
static func week_index(now: int = -1) -> int: return GameClock.week_index(_now(now))
static func reset_text(now: int = -1) -> String: return GameClock.span_text(GameClock.next_week_in(_now(now)))


## This week's milestones and the records (the claims start over each week; first-ever milestones and the best wave are kept).
static func store(now: int = -1) -> Dictionary:
	var data: Dictionary = ModeCatalog._sm().get("data") as Dictionary
	if typeof(data.get("survival")) != TYPE_DICTIONARY: data["survival"] = {}
	var s: Dictionary = data["survival"] as Dictionary
	var w: int = week_index(now)
	if int(s.get("week", -100000)) != w: s["week"] = w; s["claimed"] = []
	for k: String in ["claimed", "first"]: if typeof(s.get(k)) != TYPE_ARRAY: s[k] = []
	s["best"] = int(s.get("best", 0)); s["runs"] = int(s.get("runs", 0))
	return s


static func best_wave() -> int: return int(store()["best"])
static func can_start() -> bool: return ModeCatalog.is_open("SURVIVAL")
static func is_claimed(w: int) -> bool: return (store()["claimed"] as Array).has(w)
static func first_done(w: int) -> bool: return (store()["first"] as Array).has(w)


static func milestones() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for m: Variant in cfg().get("milestones", []) as Array: out.append(m as Dictionary)
	return out


static func milestone_at(w: int) -> Dictionary:
	for m: Dictionary in milestones():
		if int(m.get("wave", 0)) == w: return m
	return {}


## The next milestone wave after `w` (0 past the last).
static func next_milestone(w: int) -> int:
	for m: Dictionary in milestones():
		if int(m.get("wave", 0)) > w: return int(m["wave"])
	return 0


## Milestone `m`'s weekly reward at stage `lv` as it is paid: that stage's gold and stones times its multiplier, its gems and keys.
static func reward(m: Dictionary, lv: Dictionary = {}) -> Dictionary:
	var l: Dictionary = lv if not lv.is_empty() else BountyRun.level()
	var r: Dictionary = l.get("rewards", {}) as Dictionary
	var k: float = float(m.get("rewardMult", 1.0))
	var out: Dictionary = {"gold": roundi(float(r.get("gold", 0)) * k / 10.0) * 10, "upgradeStones": roundi(float(r.get("upgradeStones", 0)) * k), "gems": int(m.get("gems", 0))}
	if int(m.get("goldenKeys", 0)) > 0: out["goldenKeys"] = int(m["goldenKeys"])
	return ModePay.scale(out)   # the modes' payout multiplier (economy.json modeRewards)


## What the first time ever milestone `m` is cleared adds ({gems}, a Relic, a Golden Key; gems through the payout multiplier).
static func first_reward(m: Dictionary) -> Dictionary: return ModePay.scale(m.get("first", {}) as Dictionary)


# ------------------------------------------------------------------ The waves

static func is_boss_wave(w: int) -> bool: return w > 0 and w % maxi(1, int(cfg().get("bossEvery", 5))) == 0
static func growth(w: int) -> float:
	var g: Dictionary = cfg().get("growth", {}) as Dictionary
	var v: float = 1.0 + float(g.get("perWave", 0.04)) * float(maxi(0, w - 1))
	return v if float(g.get("cap", 0.0)) <= 0.0 else minf(float(g["cap"]), v)   # cap 0: no ceiling


## The main target of wave `w`: the bosses in turn on a boss wave, else one of the arena's "mains" (the elites of Malvok's rank),
## drawn for that wave from the run's seed, so the wave call, the card and the fight agree.
static func main_of(w: int, seed_v: int = 0) -> String:
	var c: Dictionary = cfg()
	var bosses: Array = ModeCatalog.bosses("SURVIVAL", c.get("bosses", []) as Array)
	if is_boss_wave(w) and not bosses.is_empty():
		return str(bosses[(w / maxi(1, int(c.get("bossEvery", 5))) - 1) % bosses.size()])
	var mains: Array = c.get("mains", [c.get("main", "enemy_malvok")]) as Array
	return str(mains[absi(hash("%d|%d" % [seed_v, w])) % mains.size()])


func _init(seed_value: int = 0) -> void:
	if seed_value != 0: rng.seed = seed_value
	else: rng.randomize()
	seed_base = int(rng.randi())
	lv = BountyRun.level()
	store()["runs"] = int(store()["runs"]) + 1


## Wave `w`'s battle node (the current one by default): its enemy, its strength and its affixes in full.
func node(w: int = -1) -> Dictionary:
	var ww: int = wave if w < 0 else w
	var main_id: String = main_of(ww, seed_base)
	var tn: Dictionary = ModeCatalog.guest_scales("SURVIVAL", main_id, BountyRun.target_node(main_id, lv))
	var mult: float = float(cfg().get("statScale", 1.0)) * growth(ww)
	var sc: float = snappedf(float(tn["statScale"]) * mult, 0.01)
	var role: String = "BOSS" if is_boss_wave(ww) else "ELITE"
	return {"type": "BATTLE", "role": role, "enemyId": main_id, "statScale": sc, "hpScale": snappedf(float(tn["hpScale"]) * mult, 0.01), "atkScale": snappedf(float(tn["atkScale"]) * mult, 0.01), "shieldLayers": int(tn["shieldLayers"]), "wave": ww, "affixes": affixes_of(ww)}


## How many affixes wave `w` has (the last `affixCount` step it has reached).
static func affix_count(w: int) -> int:
	var n: int = 0
	for v: Variant in cfg().get("affixCount", []) as Array:
		if w >= int((v as Dictionary).get("from", 1)): n = int((v as Dictionary).get("count", 0))
	return n


## Wave `w`'s affixes, the same each time it is asked (drawn from the run's seed and the wave), none twice.
func affixes_of(w: int) -> Array:
	var pool: Array = (cfg().get("affixes", []) as Array).duplicate(true)
	var r := RandomNumberGenerator.new()
	r.seed = hash([seed_base, w])
	BountyRun._shuffle(pool, r)
	return pool.slice(0, mini(affix_count(w), pool.size()))


## Wave cleared: the next one, with any rule that joins there.
func next_node() -> Dictionary:
	wave += 1
	_join_rules(wave)
	return node()


func _join_rules(w: int) -> void:
	new_rules.clear()
	var rc: Dictionary = cfg().get("rules", {}) as Dictionary
	var from: int = int(rc.get("from", 11)); var every: int = maxi(1, int(rc.get("every", 5)))
	if w < from or (w - from) % every != 0: return
	var ladder: Array = AbyssRun.cfg().get("ladder", []) as Array
	var k: int = (w - from) / every
	var st: Dictionary = (ladder[k] as Dictionary) if k < ladder.size() else (AbyssRun.cfg().get("surge", {}) as Dictionary)
	var r: Dictionary = _from_pool(st) if bool(st.get("fromPool", false)) else st.duplicate(true)
	if r.is_empty(): return
	for key: String in ["floor", "from", "every", "fromPool"]: r.erase(key)
	r["id"] = "%s_sv%d" % [str(r.get("id", "rule")), w]; r["source"] = "SURVIVAL"; r["since"] = w
	rules.append(r); new_rules.append(r)


func _from_pool(step: Dictionary) -> Dictionary:
	var taken: Array[String] = []
	for e: Dictionary in rules: if not str(e.get("mutator", "")).is_empty(): taken.append(str(e["mutator"]))
	var left: Array[String] = []
	for m: Variant in AbyssRun.cfg().get("pool", []) as Array: if not taken.has(str(m)): left.append(str(m))
	if left.is_empty(): return {}
	var mid: String = left[rng.randi() % left.size()]
	var out: Dictionary = (ModeCatalog._dm().call("get_mutator", mid) as Dictionary).duplicate(true)
	out["mutator"] = mid; out["id"] = str(step.get("id", mid))
	return out


func effects() -> Array[Dictionary]: return rules.duplicate()


# ------------------------------------------------------------------ Clears, milestones, the end

## The wave is won: the record, and at a milestone its weekly reward (first time this week) and its first-ever extra, paid at once.
## Returns {wave, record, milestone, weekly, first, pick}.
func on_clear() -> Dictionary:
	cleared = wave
	var s: Dictionary = store()
	var out: Dictionary = {"wave": wave, "record": false, "milestone": {}, "weekly": {}, "first": {}, "pick": is_pick_wave(wave)}
	if cleared > int(s["best"]): s["best"] = cleared; out["record"] = true; new_best = true
	spoils_ready = 0
	var m: Dictionary = milestone_at(wave)
	if not m.is_empty():
		out["milestone"] = m
		if not is_claimed(wave):
			var wk: Dictionary = reward(m, lv)
			(s["claimed"] as Array).append(wave); _pay(wk); out["weekly"] = wk
			spoils_ready = roundi(float(int(wk.get("gold", 0))) * float(pick_cfg().get("spoilsPct", 0.5)))
		if not first_done(wave):
			var fr: Dictionary = first_reward(m)
			if bool(fr.get("relic", false)):
				var rid: String = RelicVault.roll_drop("BOSS", null, true)
				if not rid.is_empty(): fr["relicId"] = rid; fr["relicNew"] = bool(RelicVault.grant(rid, false).get("new", false))
			(s["first"] as Array).append(wave); _pay(fr); out["first"] = fr
	ModeCatalog._sm().call("save_game")
	return out


func _pay(rew: Dictionary) -> void:
	var sm: Node = ModeCatalog._sm()
	for k: String in LOOT:
		if int(rew.get(k, 0)) <= 0: continue
		paid[k] = int(paid.get(k, 0)) + int(rew[k]); sm.call("add_currency", k, int(rew[k]), false)


static func between() -> Dictionary: return cfg().get("between", {}) as Dictionary
static func pick_cfg() -> Dictionary: return between().get("pick", {}) as Dictionary
static func is_pick_wave(w: int) -> bool: return w > 0 and w % maxi(1, int(between().get("pickEvery", 5))) == 0
static func heal_pct() -> float: return float(between().get("healPct", 0.2))


## The spoils card: this milestone's share of gold, now (0 when the week's reward was claimed before this run reached it).
func take_spoils() -> int:
	var g: int = spoils_ready
	if g > 0: _pay({"gold": g}); spoils_ready = 0
	return g


## The run is over (the hero fell): the waves cleared and the record; what was paid stays paid.
func finish() -> Dictionary:
	return {"wave": cleared, "best": best_wave(), "record": new_best, "paid": paid.duplicate(), "hits": hits}


func bag() -> Dictionary: return paid.duplicate()


## "+900 GOLD  •  +42 STONES  •  +20 GEMS"
static func reward_text(rew: Dictionary) -> String: return TrialRun.reward_text(rew)


## The Arena lets a hero hold only `maxBlessings`: past that the oldest fades. Returns the ones that faded.
static func trim_blessings(list: Array) -> Array:
	var gone: Array = []
	var cap: int = int(between().get("maxBlessings", 0))
	while cap > 0 and list.size() > cap: gone.append(list.pop_front())
	return gone
