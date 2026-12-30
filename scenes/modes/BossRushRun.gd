class_name BossRushRun
extends RefCounted
## Boss Rush (17.7, data/modes.json `bossrush`): the bosses back to back in a fixed order (since the 2026-12-21 redesign: Malvok, Vaelor,
## then the finale, Veyrath, "Abyssal Reaper"; the finale may carry a tint, extra shields and `enemy` overrides (stats, Frenzy) in the data,
## Veyrath carries none; a new rigged boss joins before the finale, up to `maxBosses`). The hero's HP and state carry from boss to boss; after each boss but the
## last, one of three: a RARE Blessing, a rest (heal and shake off ailments) or spoils (more of that boss's gold). Free and unlimited.
## Four variants: Normal, then (after the first Normal clear) Brutal (stronger, faster), Perfect (a plain parry or dodge is a hit) and
## Cursed (random Curses on the whole run). Each variant pays once a week (Monday 00:00, like the Trial Tower): each boss beaten adds its
## share of the variant's reward to the run's pot, paid with the gems only on a full clear; a fall pays nothing (one Second Wind a
## run). The first clear ever of a variant adds a Relic or a Golden Key. Records: the fewest hits taken in a clear, FLAWLESS at none.
## Strength and reward follow the highest stage cleared (like Bounty Hunt). Save `bossrush` {week, claimed, first, best, flawless, clears}.
## Spec: docs/ai_specs/09_modes.md.

const LOOT: Array[String] = ["gold", "upgradeStones", "gems", "goldenKeys"]

var variant: String = "NORMAL"
var bosses: Array[Dictionary] = []   # the battle nodes, in order
var curses: Array[Dictionary] = []   # Cursed: drawn when the run starts
var hits: int = 0                    # hits taken over the whole run (the record)
var beaten: int = 0
var claimable: bool = false          # this week's reward of the variant is still to be won
var pot: Dictionary = {"gold": 0, "upgradeStones": 0, "gems": 0}
var spoils: int = 0                  # spoils picked this run


static func cfg() -> Dictionary: return ModeCatalog.cfg().get("bossrush", {}) as Dictionary
static func _now(now: int) -> int: return int(ModeCatalog._sm().call("get_now_unix", now))
static func week_index(now: int = -1) -> int: return GameClock.week_index(_now(now))
static func reset_text(now: int = -1) -> String: return GameClock.span_text(GameClock.next_week_in(_now(now)))   # "3D 4H"


## This week's claims and the records (claims start over each week; first clears and records are kept).
static func store(now: int = -1) -> Dictionary:
	var data: Dictionary = ModeCatalog._sm().get("data") as Dictionary
	if typeof(data.get("bossrush")) != TYPE_DICTIONARY: data["bossrush"] = {}
	var s: Dictionary = data["bossrush"] as Dictionary
	var w: int = week_index(now)
	if int(s.get("week", -100000)) != w: s["week"] = w; s["claimed"] = []
	for k: String in ["claimed", "first", "flawless"]: if typeof(s.get(k)) != TYPE_ARRAY: s[k] = []
	if typeof(s.get("best")) != TYPE_DICTIONARY: s["best"] = {}
	s["clears"] = int(s.get("clears", 0))
	return s


# ------------------------------------------------------------------ Variants, claims, records

static func variants() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for v: Variant in cfg().get("variants", []) as Array: out.append(v as Dictionary)
	return out


static func variant_def(id: String) -> Dictionary:
	for v: Dictionary in variants():
		if str(v.get("id", "")) == id: return v
	return {}


static func _has(key: String, id: String) -> bool: return (store()[key] as Array).has(id)
static func is_claimed(id: String) -> bool: return _has("claimed", id)
static func first_done(id: String) -> bool: return _has("first", id)
static func is_flawless(id: String) -> bool: return _has("flawless", id)
static func claimed_count() -> int: return (store()["claimed"] as Array).size()
static func best_hits(id: String) -> int: return int((store()["best"] as Dictionary).get(id, -1))   # -1: never cleared
static func is_unlocked(id: String) -> bool:
	var need: String = str(variant_def(id).get("needs", ""))
	return need.is_empty() or first_done(need)
static func can_start(id: String) -> bool: return ModeCatalog.is_open("BOSS_RUSH") and not variant_def(id).is_empty() and is_unlocked(id)


# ------------------------------------------------------------------ The bosses and the reward

## The bosses of the rush in order: the listed bosses (up to maxBosses - 1), then the finale.
static func roster() -> Array[String]:
	var out: Array[String] = []
	var c: Dictionary = cfg()
	for v: Variant in c.get("bosses", []) as Array:
		if out.size() < int(c.get("maxBosses", 5)) - 1: out.append(str(v))
	out.append(str(ModeCatalog.guest("BOSS_RUSH").get("enemyId", (c.get("finale", {}) as Dictionary).get("enemyId", "enemy_veyrath"))))   # the last boss, once beaten in the campaign, ends the rush
	return out


## The battle nodes of variant `id` at level `lv` (BountyRun.level): each boss as strong as it has been up to that stage (BountyRun.
## target_node), times the rush's scale and the variant's; the finale with its own name, title, stats, Frenzy and tint.
static func boss_nodes(id: String, lv: Dictionary) -> Array[Dictionary]:
	var c: Dictionary = cfg()
	var v: Dictionary = variant_def(id)
	var mult: float = float(c.get("statScale", 1.0)) * float(v.get("statScale", 1.0))
	var ids: Array[String] = roster()
	var out: Array[Dictionary] = []
	for i: int in ids.size():
		var tn: Dictionary = ModeCatalog.guest_scales("BOSS_RUSH", ids[i], BountyRun.target_node(ids[i], lv))
		var n: Dictionary = {"type": "BATTLE", "role": "BOSS", "enemyId": ids[i], "statScale": snappedf(float(tn["statScale"]) * mult, 0.01),
			"hpScale": snappedf(float(tn["hpScale"]) * mult, 0.01), "atkScale": snappedf(float(tn["atkScale"]) * mult, 0.01),
			"shieldLayers": int(tn["shieldLayers"]), "rush": i}
		if i == ids.size() - 1:
			var f: Dictionary = c.get("finale", {}) as Dictionary
			var e: Dictionary = ModeCatalog._dm().call("get_enemy", ids[i]) as Dictionary
			n.merge({"name": str(e.get("name", "")), "title": str(f.get("title", "")) if ids[i] == str(f.get("enemyId", "")) else str(e.get("title", "")), "enemy": (f.get("enemy", {}) as Dictionary).duplicate(true),
				"tint": str(f.get("tint", "#ffffff")), "finale": true}, true)
			n["shieldLayers"] = int(n["shieldLayers"]) + int(f.get("shieldBonus", 0))
		out.append(n)
	return out


## This week's reward of variant `id` at level `lv` as it is paid: that stage's gold and stones times the variant's multiplier, and its gems.
static func reward(id: String, lv: Dictionary = {}) -> Dictionary:
	var l: Dictionary = lv if not lv.is_empty() else BountyRun.level()
	var r: Dictionary = l.get("rewards", {}) as Dictionary
	var v: Dictionary = variant_def(id)
	var m: float = float(v.get("rewardMult", 1.0))
	return ModePay.scale({"gold": roundi(float(r.get("gold", 0)) * m / 10.0) * 10, "upgradeStones": roundi(float(r.get("upgradeStones", 0)) * m), "gems": int(v.get("gems", 0))})   # the modes' payout multiplier


## What the first clear ever of variant `id` adds ({relic: true} or {goldenKeys: 1}; any gold, stones or gems through the payout multiplier).
static func first_reward(id: String) -> Dictionary: return ModePay.scale(variant_def(id).get("firstClear", {}) as Dictionary)


# ------------------------------------------------------------------ A run

func _init(id: String = "NORMAL", seed_value: int = 0) -> void:
	variant = id
	bosses = boss_nodes(id, BountyRun.level())
	claimable = not is_claimed(id)
	var n: int = int(variant_def(id).get("curses", 0))
	if n > 0:
		var rng := RandomNumberGenerator.new()
		if seed_value != 0: rng.seed = seed_value
		else: rng.randomize()
		var pool: Array[Dictionary] = ModeCatalog.curses()
		BountyRun._shuffle(pool, rng)
		for c: Dictionary in pool.slice(0, mini(n, pool.size())):
			var cc: Dictionary = c.duplicate(true); cc["source"] = "CURSE"; curses.append(cc)


func count() -> int: return bosses.size()
func node(i: int) -> Dictionary: return bosses[clampi(i, 0, bosses.size() - 1)]
func is_last(i: int) -> bool: return i >= bosses.size() - 1


## The variant's rules as run effects (RunEffects.build's `extra`): Brutal's tempo, Perfect's rule, Cursed's Curses.
func effects() -> Array[Dictionary]:
	var v: Dictionary = variant_def(variant)
	var out: Array[Dictionary] = []
	var e: Dictionary = {"source": "BOSSRUSH", "id": "br_" + variant.to_lower()}
	if float(v.get("enemyTempo", 0.0)) > 0.0: e["enemyTempo"] = float(v["enemyTempo"])
	if bool(v.get("perfectOnly", false)): e["perfectOnly"] = 1.0
	if e.size() > 2: out.append(e)
	out.append_array(curses)
	return out


## Boss `i`'s share of the week's gold and stones (none once claimed): the reward spread over the bosses, the rounding on the last.
func share(i: int) -> Dictionary:
	var out: Dictionary = {"gold": 0, "upgradeStones": 0}
	if not claimable: return out
	var r: Dictionary = reward(variant)
	for k: String in out: out[k] = floori(float(int(r[k])) * float(i + 1) / float(count())) - floori(float(int(r[k])) * float(i) / float(count()))
	return out


## The spoils after boss `i`: this much more gold.
func spoils_gold(i: int) -> int: return roundi(float(int(share(i)["gold"])) * float((cfg().get("pick", {}) as Dictionary).get("spoilsPct", 0.5)))


func take_spoils(i: int) -> int:
	var g: int = spoils_gold(i)
	pot["gold"] = int(pot["gold"]) + g; spoils += 1
	return g


## Boss `i` is beaten: its share goes into the pot; the last one ends the run (`finish`). Returns {boss, last, share, (finish)}.
func on_clear(i: int) -> Dictionary:
	beaten = i + 1
	var sh: Dictionary = share(i)
	for k: String in sh: pot[k] = int(pot.get(k, 0)) + int(sh[k])
	var out: Dictionary = {"boss": i, "last": is_last(i), "share": sh}
	if is_last(i): out.merge(finish(true))
	return out


## The run ends. A clear pays the pot and the gems (when the week's reward was still to be won), and the first clear's extra; it keeps
## the records. A fall pays nothing. Returns {won, paid, first, firstReward, record, flawless, hits}.
func finish(won: bool) -> Dictionary:
	var out: Dictionary = {"won": won, "paid": {}, "first": false, "firstReward": {}, "record": false, "flawless": false, "hits": hits}
	if not won: return out
	var s: Dictionary = store()
	var paid: Dictionary = pot.duplicate()
	if claimable:
		paid["gems"] = int(reward(variant)["gems"]); (s["claimed"] as Array).append(variant); claimable = false
	if not first_done(variant):
		(s["first"] as Array).append(variant); out["first"] = true
		var fr: Dictionary = first_reward(variant)
		if bool(fr.get("relic", false)):
			var rid: String = RelicVault.roll_drop("BOSS", null, true)
			if not rid.is_empty(): fr["relicId"] = rid; fr["relicNew"] = bool(RelicVault.grant(rid, false).get("new", false))
		out["firstReward"] = fr
		for k: String in LOOT: if int(fr.get(k, 0)) > 0: paid[k] = int(paid.get(k, 0)) + int(fr[k])
	var best: int = best_hits(variant)
	if best < 0 or hits < best: (s["best"] as Dictionary)[variant] = hits; out["record"] = true
	if hits == 0 and not is_flawless(variant): (s["flawless"] as Array).append(variant)
	out["flawless"] = hits == 0
	s["clears"] = int(s["clears"]) + 1
	var sm: Node = ModeCatalog._sm()
	for k: String in LOOT: if int(paid.get(k, 0)) > 0: sm.call("add_currency", k, int(paid[k]), false)
	sm.call("save_game")
	out["paid"] = paid
	return out


## The strip's bag: what this run will pay on a clear so far.
func bag() -> Dictionary: return pot.duplicate()


## "+2000 GOLD  •  +96 STONES  •  +40 GEMS"
static func reward_text(rew: Dictionary) -> String: return TrialRun.reward_text(rew)
