class_name AbyssRun
extends RefCounted
## One descent of the Endless Abyss (data/modes.json `abyss`), held by ExpeditionManager while the run lasts.
## Floors come one at a time: an Elite every `eliteEvery`, a Boss every `bossEvery`, the rest from the normal pool. Enemy stats follow the
## campaign (ModeScale): floor 1 is as strong as stage `refStart` of stages.json, floor `floorsToEnd` as stage `refEnd` (the last), the
## campaign node of the floor's role times `scaleMult`; past that they grow `beyondPerFloor` a floor up to `beyondCap` times the last
## stage's, and the Abyss gets harder by its `ladder`: rules that join at set floors (faster enemies, feints,
## echoes, and mutators drawn from `pool`). Each floor's loot goes into the stretch; every `milestoneEvery` floors the stretch is banked
## and the player picks a Blessing, a rest, a Curse (more loot for the rest of the run), or retreats with everything. A fall keeps
## what is banked. Records (best floor, first-clear rewards) go to the save at once: data.abyss {bestFloor, claimed, runs}.
## Spec: docs/ai_specs/09_modes.md.

const LOOT_KEYS: Array[String] = ["gold", "upgradeStones", "gems", "hellEmber"]

var floor_num: int = 1
var cleared: int = 0
var rules: Array[Dictionary] = []    # ladder rules in force (source ABYSS)
var curses: Array[Dictionary] = []   # Curses taken (source CURSE)
var new_rules: Array[Dictionary] = []   # rules that joined on the current floor (the HUD announces them)
var stretch: Dictionary = {}
var banked: Dictionary = {}
var rng := RandomNumberGenerator.new()
var _last_enemy: String = ""


static func cfg() -> Dictionary: return ModeCatalog.cfg().get("abyss", {}) as Dictionary


static func store() -> Dictionary:
	var data: Dictionary = ModeCatalog._sm().get("data") as Dictionary
	if not data.has("abyss"): data["abyss"] = {"bestFloor": 0, "claimed": [], "runs": 0}
	return data["abyss"] as Dictionary


static func best_floor() -> int: return int(store().get("bestFloor", 0))


func start(seed_value: int = 0) -> void:
	if seed_value != 0: rng.seed = seed_value
	else: rng.randomize()
	floor_num = 1; cleared = 0; rules.clear(); curses.clear(); new_rules.clear(); _last_enemy = ""
	stretch = _zero(); banked = _zero()
	store()["runs"] = int(store().get("runs", 0)) + 1


static func _zero() -> Dictionary: return {"gold": 0, "upgradeStones": 0, "gems": 0, "hellEmber": 0, "relics": []}


static func role_of(f: int) -> String:
	var c: Dictionary = cfg()
	if f % maxi(1, int(c.get("bossEvery", 10))) == 0: return "BOSS"
	if f % maxi(1, int(c.get("eliteEvery", 5))) == 0: return "ELITE"
	return "NORMAL"


## The campaign stage floor `f` is as strong as, as a place in stages.json: `refStart` on floor 1, `refEnd` from floor `floorsToEnd` on.
static func ref_index(f: int) -> int:
	var s: Dictionary = cfg().get("scale", {}) as Dictionary
	var a: int = int(s.get("refStart", 0)); var b: int = int(s.get("refEnd", a))
	var span: int = maxi(1, int(s.get("floorsToEnd", 2)) - 1)
	return clampi(a + floori(float(maxi(0, f - 1)) * float(b - a) / float(span)), mini(a, b), maxi(a, b))


## Past floor `floorsToEnd` the last stage's numbers grow by this factor: 1 + `beyondPerFloor` a floor, up to `beyondCap`.
static func beyond_mult(f: int) -> float:
	var s: Dictionary = cfg().get("scale", {}) as Dictionary
	var past: int = f - int(s.get("floorsToEnd", f))
	return 1.0 if past <= 0 else minf(float(s.get("beyondCap", 1.0)), 1.0 + float(s.get("beyondPerFloor", 0.0)) * float(past))


## The enemy of a Boss floor (the bosses take turns).
static func boss_enemy(f: int) -> String:
	var pool: Array = ModeCatalog.bosses("ABYSS", (cfg().get("pools", {}) as Dictionary).get("BOSS", []) as Array)
	return str(pool[(floori(float(f) / float(maxi(1, int(cfg().get("bossEvery", 10))))) - 1) % pool.size()]) if not pool.is_empty() else ""


## The enemy's strength on floor `f`: {statScale, hpScale, atkScale}, the campaign node of its role (and enemy: a Boss floor's Veyrath
## stands as the nearest chapter-final stage at or before the reference) times `scaleMult`, the role's multiplier and the growth past the last stage.
static func scales(f: int, role: String, eid: String = "") -> Dictionary:
	var s: Dictionary = cfg().get("scale", {}) as Dictionary
	var e: String = eid if not eid.is_empty() else (boss_enemy(f) if role == "BOSS" else "")
	var m: float = float(s.get("scaleMult", 1.0)) * float((s.get("roleMult", {}) as Dictionary).get(role, 1.0)) * beyond_mult(f)
	return ModeCatalog.guest_scales("ABYSS", e, ModeScale.times(ModeScale.node_at(role, e, ref_index(f)), m))


## The enemy's stat scale on floor `f` (the geometric mean of its HP and attack scales: what a screen may print).
static func scale_of(f: int, role: String) -> float: return float(scales(f, role)["statScale"])


static func shields_of(f: int, role: String) -> int:
	var n: int = 0
	for step: Variant in (cfg().get("shields", {}) as Dictionary).get(role, []) as Array:
		if f >= int((step as Array)[0]): n = int((step as Array)[1])
	return n


## The battle node of the current floor (a new enemy each time, never the same twice in a row).
func node() -> Dictionary:
	var role: String = role_of(floor_num)
	var pool: Array = ((cfg().get("pools", {}) as Dictionary).get(role, []) as Array).duplicate()
	if role == "BOSS": pool = [boss_enemy(floor_num)]
	elif pool.size() > 1: pool.erase(_last_enemy)
	var eid: String = str(pool[rng.randi() % pool.size()])
	_last_enemy = eid
	var sc: Dictionary = scales(floor_num, role, eid)
	return {"type": "BATTLE", "role": role, "enemyId": eid, "statScale": sc["statScale"], "hpScale": sc["hpScale"], "atkScale": sc["atkScale"], "shieldLayers": shields_of(floor_num, role), "floor": floor_num}


## The enemies of the next `n` floors, as next_floor() will draw them; nothing moves. A Curse taken on the way may change a draw: that enemy is then read as he comes.
func peek(n: int) -> Array[String]:
	var was: Array = [rng.state, floor_num, _last_enemy, rules.duplicate(), new_rules.duplicate()]; var out: Array[String] = []
	for i: int in range(n): out.append(str(next_floor()["enemyId"]))
	rng.state = int(was[0]); floor_num = int(was[1]); _last_enemy = str(was[2]); rules.assign(was[3] as Array); new_rules.assign(was[4] as Array)
	return out

## Moves to the next floor; the ladder rules due there join (new_rules).
func next_floor() -> Dictionary:
	floor_num += 1
	_join_rules(floor_num)
	return node()


func _join_rules(f: int) -> void:
	new_rules.clear()
	for step: Variant in cfg().get("ladder", []) as Array:
		var st: Dictionary = step as Dictionary
		if int(st.get("floor", 0)) != f: continue
		var r: Dictionary = _from_pool(st) if bool(st.get("fromPool", false)) else st.duplicate(true)
		if r.is_empty(): continue
		r["source"] = "ABYSS"; r["since"] = f
		rules.append(r); new_rules.append(r)
	var sg: Dictionary = cfg().get("surge", {}) as Dictionary   # past the ladder, the same rule again every few floors
	if not sg.is_empty() and f >= int(sg.get("from", 51)) and (f - int(sg.get("from", 51))) % maxi(1, int(sg.get("every", 5))) == 0:
		var s: Dictionary = sg.duplicate(true)
		s.erase("from"); s.erase("every")
		s["id"] = "%s_%d" % [str(sg.get("id", "ab_surge")), f]; s["source"] = "ABYSS"; s["since"] = f
		rules.append(s); new_rules.append(s)


## A mutator from the pool not already in force (by the ladder or a Curse), under its own name.
func _from_pool(step: Dictionary) -> Dictionary:
	var taken: Array[String] = active_mutators()
	var left: Array[String] = []
	for m: Variant in cfg().get("pool", []) as Array:
		if not taken.has(str(m)): left.append(str(m))
	if left.is_empty(): return {}
	var mid: String = left[rng.randi() % left.size()]
	var out: Dictionary = (ModeCatalog._dm().call("get_mutator", mid) as Dictionary).duplicate(true)
	out["mutator"] = mid; out["id"] = str(step.get("id", mid))
	return out


func active_mutators() -> Array[String]:
	var out: Array[String] = []
	for e: Dictionary in rules + curses:
		if not str(e.get("mutator", "")).is_empty(): out.append(str(e["mutator"]))
	return out


## Everything the Abyss adds to the fight, for RunEffects.build(..., extra).
func effects() -> Array:
	return rules + curses


func reward_pct() -> float:
	var t: float = 0.0
	for c: Dictionary in curses: t += float(c.get("rewardPct", 0.0))
	return t


## The loot of clearing the current floor as it is paid, Curses counted and the modes' payout multiplier applied (Relics rolled apart).
func floor_loot(role: String, execution_kills: int = 0) -> Dictionary:
	var rw: Dictionary = cfg().get("rewards", {}) as Dictionary
	var mult: float = float((rw.get("roleMult", {}) as Dictionary).get(role, 1.0)) * (1.0 + reward_pct())
	var g: Array = rw.get("gold", [70, 8]) as Array
	var s: Array = rw.get("upgradeStones", [3, 0.25]) as Array
	var gold: float = (float(g[0]) + float(g[1]) * float(floor_num)) * mult
	gold *= 1.0 + float(MechCfg.cfg().get("execution", {}).get("killBonusGoldPct", 0.0)) * float(execution_kills)   # a kill by EXECUTE pays more, as in a stage
	return {"gold": ModePay.amount("gold", gold), "upgradeStones": ModePay.amount("upgradeStones", (float(s[0]) + float(s[1]) * float(floor_num)) * mult),
		"gems": ModePay.amount("gems", float((rw.get("gems", {}) as Dictionary).get(role, 0)) * (1.0 + reward_pct())), "hellEmber": int((rw.get("hellEmber", {}) as Dictionary).get(role, 0))}


## The current floor is won: its loot joins the stretch (a Relic may drop on an Elite or Boss floor), the record moves and any
## first-clear reward for this floor is paid at once. Returns {loot, relic, firstClear: [entries paid], milestone: bool}.
func on_clear(role: String, execution_kills: int = 0, relic_rng: RandomNumberGenerator = null) -> Dictionary:
	cleared = floor_num
	var loot: Dictionary = floor_loot(role, execution_kills)
	for k: String in LOOT_KEYS: stretch[k] = int(stretch.get(k, 0)) + int(loot.get(k, 0))
	var roll: String = str(((cfg().get("rewards", {}) as Dictionary).get("relicRoll", {}) as Dictionary).get(role, ""))
	var relic: String = RelicVault.roll_drop(roll, relic_rng) if not roll.is_empty() else ""
	if not relic.is_empty(): (stretch["relics"] as Array).append(relic)
	var paid: Array[Dictionary] = _record(floor_num)
	if is_milestone(): bank()   # a milestone keeps everything so far, whatever happens deeper
	return {"loot": loot, "relic": relic, "firstClear": paid, "milestone": is_milestone()}


func is_milestone() -> bool:
	return cleared > 0 and cleared % maxi(1, int(cfg().get("milestoneEvery", 5))) == 0


func _record(f: int) -> Array[Dictionary]:
	var st: Dictionary = store()
	st["bestFloor"] = maxi(int(st.get("bestFloor", 0)), f)
	var claimed: Array = st.get("claimed", []) as Array
	var paid: Array[Dictionary] = []
	for e: Variant in cfg().get("firstClear", []) as Array:
		var fc: Dictionary = e as Dictionary
		if int(fc.get("floor", 0)) != f or claimed.has(f): continue
		claimed.append(f)
		var sm: Node = ModeCatalog._sm()
		var got: Dictionary = ModePay.scale(fc)   # the amounts as paid (the payout multiplier); the Relic and the key as they are
		for k: String in ["gems", "goldenKeys", "gold", "upgradeStones"]:
			if int(got.get(k, 0)) > 0: sm.call("add_currency", k, int(got[k]), false)
		if bool(fc.get("relic", false)):
			var rid: String = RelicVault.roll_drop("CHAPTER_BOSS", null, true)
			if not rid.is_empty(): got["relicId"] = rid; got["relicGrant"] = RelicVault.grant(rid, false)
		paid.append(got)
	st["claimed"] = claimed
	ModeCatalog._sm().call("save_game")
	return paid


func bank() -> void:
	for k: String in LOOT_KEYS: banked[k] = int(banked.get(k, 0)) + int(stretch.get(k, 0))
	banked["relics"] = (banked.get("relics", []) as Array) + (stretch.get("relics", []) as Array)
	stretch = _zero()


## Banked plus the stretch (what the bag shows).
func pot() -> Dictionary:
	var out: Dictionary = {}
	for k: String in LOOT_KEYS: out[k] = int(banked.get(k, 0)) + int(stretch.get(k, 0))
	out["relics"] = (banked.get("relics", []) as Array) + (stretch.get("relics", []) as Array)
	return out


## The run ends: pays what is banked, plus the stretch when `keep_stretch` (a retreat at a milestone, or the insurance ad).
func pay(keep_stretch: bool) -> Dictionary:
	var paid: Dictionary = pot() if keep_stretch else banked.duplicate(true)
	var sm: Node = ModeCatalog._sm()
	for k: String in LOOT_KEYS:
		if int(paid.get(k, 0)) > 0: sm.call("add_currency", k, int(paid[k]), false)
	for rid: Variant in paid.get("relics", []) as Array: RelicVault.grant(str(rid), false)
	sm.call("save_game")
	return paid


## Curses offered at a milestone: from the library, none already in force (nor a mutator the ladder brought), at most `curseOffers`.
var _offers: Array[Dictionary] = []
var _offers_at: int = -1


## The Curses offered at this milestone: the same ones until it is left (going back to the choice is no free reroll).
func offer_curses() -> Array[Dictionary]:
	if _offers_at == cleared: return _offers
	_offers = _draw_curses(); _offers_at = cleared
	return _offers


func _draw_curses() -> Array[Dictionary]:
	var m: Dictionary = cfg().get("milestone", {}) as Dictionary
	if curses.size() >= int(m.get("maxCurses", 5)): return []
	var taken: Array[String] = active_mutators()
	var ids: Array[String] = []
	for c: Dictionary in curses: ids.append(str(c.get("id", "")))
	var left: Array[Dictionary] = []
	for c: Dictionary in ModeCatalog.curses():
		if not ids.has(str(c.get("id", ""))) and not taken.has(str(c.get("mutator", ""))): left.append(c)
	var out: Array[Dictionary] = []
	while not left.is_empty() and out.size() < int(m.get("curseOffers", 2)):
		out.append(left.pop_at(rng.randi() % left.size()))
	return out


func take_curse(id: String) -> Dictionary:
	var c: Dictionary = ModeCatalog.curse(id)
	if c.is_empty(): return {}
	c["source"] = "CURSE"
	curses.append(c)
	_offers_at = -1   # a Curse taken: the next offers are drawn afresh
	return c


## The lowest Blessing rarity a milestone at this floor offers.
func blessing_rarity() -> String:
	var out: String = "COMMON"
	for step: Variant in (cfg().get("milestone", {}) as Dictionary).get("blessingRarity", []) as Array:
		if cleared >= int((step as Array)[0]): out = str((step as Array)[1])
	return out


func heal_pct() -> float: return float((cfg().get("milestone", {}) as Dictionary).get("healPct", 0.5))


## The Abyss lets a hero hold only `maxBlessings`: past that the oldest fades. Returns the ones that faded (the overlay names them).
static func trim_blessings(list: Array) -> Array:
	var gone: Array = []
	var cap: int = int((cfg().get("milestone", {}) as Dictionary).get("maxBlessings", 0))
	while cap > 0 and list.size() > cap: gone.append(list.pop_front())
	return gone
