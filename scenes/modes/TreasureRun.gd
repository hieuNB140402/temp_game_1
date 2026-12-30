class_name TreasureRun
extends RefCounted
## Treasure Hunt (17.5, data/modes.json `treasure`): a branching map (TreasureMapGen) walked from the entrance to its boss, the player
## choosing each step: battles and Elites pay into the bag, traps (a gauntlet to dodge, TreasureOverlay), chests (one in four cursed:
## double loot for a Curse until the map ends), a merchant selling for the bag's gold, an altar (blood for a Blessing, or a Curse
## for more loot). The tier is picked from the chapters opened. One map a day plus one for an ad (GameClock's day); a map left
## mid-way is kept in the save and goes on where it was. The boss pays all of the bag; a fall keeps `fallKeepPct` of it. Gear and
## Relics found are the player's at once. Save `treasure` {day, used, ads, maps, cleared, run}. Spec: docs/ai_specs/09_modes.md.

const LOOT: Array[String] = ["gold", "upgradeStones", "gems", "standardKeys"]
const CHANCE: Dictionary = {"gems": "gemsChance", "standardKeys": "keyChance"}
const ROLE: Dictionary = {"BATTLE": "NORMAL", "ELITE": "ELITE", "BOSS": "BOSS"}

var run: Dictionary = {}   # the map in the save: tier, seed, rows, pos, visited, pending, bag, curses, blessings, hp, ap, carry, secondWind, done, found
var traps: int = 0      # the trap gauntlet now running: its traps and the perfect dodges so far (TreasureOverlay counts them)
var perfects: int = 0


static func cfg() -> Dictionary: return ModeCatalog.cfg().get("treasure", {}) as Dictionary
static func _sm() -> Node: return ModeCatalog._sm()
static func _root() -> Window: return (Engine.get_main_loop() as SceneTree).root
static func _save() -> void: _sm().call("save_game")
static func _zero() -> Dictionary: return {"gold": 0, "upgradeStones": 0, "gems": 0, "standardKeys": 0}


static func tier_def(t: int) -> Dictionary:
	for d: Variant in cfg().get("tiers", []) as Array:
		if int((d as Dictionary).get("id", 0)) == t: return d as Dictionary
	return {}


static func tier_open(t: int) -> bool:
	var st: String = str(tier_def(t).get("stage", ""))
	var cleared: Dictionary = ((_sm().get("data") as Dictionary).get("progression", {}) as Dictionary).get("clearedStages", {}) as Dictionary
	return not tier_def(t).is_empty() and (st.is_empty() or bool(cleared.get(st, false)))


static func top_tier() -> int:
	var best: int = 1
	for d: Variant in cfg().get("tiers", []) as Array:
		if tier_open(int((d as Dictionary)["id"])): best = maxi(best, int((d as Dictionary)["id"]))
	return best


## Today's record: a new day (GameClock) starts the count over; a map left mid-way stays.
static func store(now: int = -1) -> Dictionary:
	var data: Dictionary = _sm().get("data") as Dictionary
	if typeof(data.get("treasure")) != TYPE_DICTIONARY: data["treasure"] = {}
	var s: Dictionary = data["treasure"] as Dictionary
	var day: String = str(_sm().call("get_day_key", int(_sm().call("get_now_unix", now))))
	if str(s.get("day", "")) != day: s["day"] = day; s["used"] = 0; s["ads"] = 0
	for k: String in ["used", "ads", "maps", "cleared"]: s[k] = int(s.get(k, 0))
	if typeof(s.get("run")) != TYPE_DICTIONARY: s["run"] = {}
	return s


static func in_progress() -> bool: return not (store().get("run", {}) as Dictionary).is_empty()
static func maps_left() -> int: return maxi(0, int(cfg().get("mapsPerDay", 1)) + int(store()["ads"]) - int(store()["used"]))
static func ad_available() -> bool: return not in_progress() and maps_left() == 0 and int(store()["ads"]) < int(cfg().get("adMapsPerDay", 1))
static func new_day_text(now: int = -1) -> String: return GameClock.span_text(GameClock.next_day_in(int(_sm().call("get_now_unix", now))))
static func can_start(t: int) -> bool: return ModeCatalog.is_open("TREASURE") and tier_open(t) and not in_progress() and maps_left() > 0


static func add_ad_map() -> void:
	var s: Dictionary = store()
	s["ads"] = mini(int(cfg().get("adMapsPerDay", 1)), int(s["ads"]) + 1)
	_save()


## A new map at tier `t` (one of today's maps is used).
static func begin(t: int, seed_value: int = 0) -> TreasureRun:
	var s: Dictionary = store()
	var c: Dictionary = cfg()
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value if seed_value != 0 else int(Time.get_ticks_usec()) ^ randi()
	var tr := TreasureRun.new()
	var rows: Array = TreasureMapGen.build(c.get("rows", []) as Array, rng, float(c.get("linkReach", 0.4)), float(c.get("extraLinkChance", 0.35)), int(c.get("maxSameInRow", 2)))
	tr.run = {"tier": t, "seed": int(rng.seed % 2147483647), "rows": rows, "pos": "0:0", "visited": ["0:0"], "pending": "", "bag": _zero(),
		"curses": [], "blessings": [], "hp": -1, "ap": -1, "carry": {}, "secondWind": false, "done": [], "found": []}
	s["run"] = tr.run; s["used"] = int(s["used"]) + 1; s["maps"] = int(s["maps"]) + 1
	_save()
	return tr


## The map in the save, where it was left.
static func resume() -> TreasureRun:
	var tr := TreasureRun.new()
	tr.run = store()["run"] as Dictionary
	return tr


func tier() -> int: return int(run.get("tier", 1))
func tdef() -> Dictionary: return tier_def(tier())
func rows() -> Array: return run.get("rows", []) as Array
func pos() -> String: return str(run.get("pos", "0:0"))
func pending() -> String: return str(run.get("pending", ""))
func bag() -> Dictionary: return run.get("bag", _zero()) as Dictionary
func visited(id: String) -> bool: return (run.get("visited", []) as Array).has(id)
func row_of(id: String) -> int: return int(id.get_slice(":", 0))


func node(id: String) -> Dictionary:
	var r: int = row_of(id)
	if r < 0 or r >= rows().size(): return {}
	for nd: Variant in rows()[r] as Array:
		if str((nd as Dictionary)["id"]) == id: return nd as Dictionary
	return {}


func current() -> Dictionary: return node(pos())
func choices() -> Array[String]:
	var out: Array[String] = []
	if not pending().is_empty(): return out
	for l: Variant in current().get("links", []) as Array: out.append(str(l))
	return out


## One die per node and purpose: the same roll after a resume.
func die(id: String, salt: String = "") -> RandomNumberGenerator:
	var r := RandomNumberGenerator.new()
	r.seed = hash("%d|%s|%s" % [int(run.get("seed", 1)), id, salt])
	return r


## The hero steps onto `id` (one of choices()); it stays pending until its battle or event is done.
func goto(id: String) -> void:
	run["pos"] = id; run["pending"] = id
	if not visited(id): (run["visited"] as Array).append(id)
	_save()


func finish_node() -> void:
	run["pending"] = ""
	_save()


func curse_defs() -> Array[Dictionary]: return CursedRun.picks(run.get("curses", []) as Array)
func reward_pct() -> float: return CursedRun.reward_pct(curse_defs())


func take_curse(em: Node, id: String) -> void:
	if not (run["curses"] as Array).has(id): (run["curses"] as Array).append(id)
	em.set("curses", curse_defs())
	_save()


## A Curse from the library not yet taken, the same one each time for this node (`salt`: the chest or the altar).
func curse_offer(id: String, salt: String) -> Dictionary:
	var pool: Array[Dictionary] = ModeCatalog.curses().filter(func(c: Dictionary) -> bool: return not (run["curses"] as Array).has(str(c["id"])))
	if pool.is_empty(): return {}
	return pool[die(id, salt).randi_range(0, pool.size() - 1)]


## The campaign stage tier `t` is as strong as ("chapter:stage", data `refStage`; the stage that opens the tier when there is none).
static func ref_stage(t: int) -> String:
	var d: Dictionary = tier_def(t)
	return str(d.get("refStage", d.get("stage", "")))


## An enemy of `role` and id `eid` in this tier: {statScale, hpScale, atkScale}, the campaign node of its role (Veyrath: the nearest
## chapter-final stage at or before the reference) times the tier's `scaleMult` (for the role).
static func scales(t: int, role: String, eid: String = "") -> Dictionary:
	var mm: Variant = tier_def(t).get("scaleMult", 1.0)   # a number for every role, or one a role
	var m: float = float((mm as Dictionary).get(role, 1.0)) if typeof(mm) == TYPE_DICTIONARY else float(mm)
	return ModeCatalog.guest_scales("TREASURE", eid, ModeScale.times(ModeScale.node_at(role, eid, ModeScale.stage_index(ref_stage(t))), m))


## What BattleFSM fights on a battle node: an enemy from the tier's pool for its role, the tier's scale and shields.
func battle_cfg(nd: Dictionary) -> Dictionary:
	var role: String = str(ROLE.get(str(nd["type"]), "NORMAL"))
	var pool: Array = (tdef().get("pools", {}) as Dictionary).get(role, ["enemy_gargoyle"]) as Array
	if role == "BOSS" and (ModeCatalog.guest("TREASURE").get("tiers", []) as Array).has(float(tier())): pool = ModeCatalog.bosses("TREASURE", pool)
	var eid: String = str(pool[die(str(nd["id"]), "enemy").randi_range(0, pool.size() - 1)])
	var sc: Dictionary = scales(tier(), role, eid)
	return {"type": "BATTLE", "role": role, "enemyId": eid, "statScale": sc["statScale"], "hpScale": sc["hpScale"], "atkScale": sc["atkScale"],
		"shieldLayers": int((tdef().get("shields", {}) as Dictionary).get(role, 0)), "treasureId": str(nd["id"])}


## The enemies of the map in the rows not yet reached, and of the node at hand.
func foes_ahead() -> Array[String]:
	var out: Array[String] = []
	for r: int in range(row_of(pos()), rows().size()):
		for nd: Variant in rows()[r] as Array:
			if ROLE.has(str((nd as Dictionary)["type"])): out.append(str(battle_cfg(nd as Dictionary)["enemyId"]))
	return out


## A trap node: a stand-in enemy (put in DataManager) whose one attack is 3-5 traps, each a hazard hit (dodge only) for a share of
## Max HP; the hero has no turn and the node is won when the last trap is past (EnemyMoves.finish).
func trap_cfg(nd: Dictionary) -> Dictionary:
	var t: Dictionary = cfg().get("traps", {}) as Dictionary
	var r: RandomNumberGenerator = die(str(nd["id"]), "trap")
	var kinds: Dictionary = t.get("kinds", {"fire": {"leadMs": 760}}) as Dictionary
	var span: Array = t.get("count", [3, 5]) as Array
	var hits: Array = []
	var at: int = int(t.get("firstCueMs", 600))
	for i: int in range(r.randi_range(int(span[0]), int(span[1]))):
		var kind: String = str(kinds.keys()[r.randi_range(0, kinds.size() - 1)])
		var lead: int = roundi(float((kinds[kind] as Dictionary).get("leadMs", 700)) * float(tdef().get("trapLeadMult", 1.0)))
		hits.append({"telegraphCueMs": at, "impactTimeMs": at + lead, "damageMultiplier": 1.0, "maxHpPct": float(t.get("maxHpPct", 0.12)),
			"canParry": false, "canDodge": true, "statusEffect": null, "hazard": true, "trap": kind})
		at += int(t.get("gapMs", 1500))
	_root().get_node("DataManager").call("put_enemy", "trap_gauntlet", {"id": "trap_gauntlet", "name": "Trap Gauntlet", "tier": "TRAP", "trap": true,
		"baseStats": {"maxHp": 1, "attack": 1, "defense": 0, "maxBreakGauge": 999}, "phase2ThresholdHpRatio": 0.0,
		"attacks": [{"id": "atk_trap_gauntlet", "intentIcon": "SLASH", "phase": 1, "weight": 1, "holdMs": 300, "hits": hits}]})
	return {"type": "BATTLE", "role": "TRAP", "enemyId": "trap_gauntlet", "statScale": 1.0, "shieldLayers": 0, "treasureId": str(nd["id"]), "traps": hits.size()}


## A roll of `kind` (data `loot`) for node `id`: times the tier's loot, the Curses' extra and `mult` (a cursed chest), then the modes' payout
## multiplier (ModePay): this is the one place the bag's gold, stones and gems are made, so the bag and the end-of-map payout are not scaled again.
func roll_loot(kind: String, id: String, mult: float = 1.0) -> Dictionary:
	var l: Dictionary = (cfg().get("loot", {}) as Dictionary).get(kind, {}) as Dictionary
	var r: RandomNumberGenerator = die(id, "loot:" + kind)
	var f: float = float(tdef().get("loot", 1.0)) * (1.0 + reward_pct()) * mult
	var out: Dictionary = {}
	for k: String in LOOT:
		if not l.has(k) or (CHANCE.has(k) and l.has(CHANCE[k]) and r.randf() >= float(l[CHANCE[k]])): continue
		var span: Array = l[k] as Array
		var n: float = float(r.randi_range(int(span[0]), int(span[1])))
		out[k] = roundi(n * mult) if k == "standardKeys" else ModePay.amount(k, n * f)
	if r.randf() < float(l.get("gearChance", 0.0)):
		var gear: Array = tdef().get("gear", []) as Array
		if not gear.is_empty(): out["gear"] = str(gear[r.randi_range(0, gear.size() - 1)])
	if r.randf() < float(tdef().get("relicChance", 0.0)) * float(l.get("relicMult", 0.0)):
		var rid: String = RelicVault.roll_drop("ELITE", r, true)
		if not rid.is_empty(): out["relic"] = rid
	return out


## Into the bag (gold, stones, gems, keys); gear and Relics are the player's at once (listed in `found`).
func take(loot: Dictionary) -> Dictionary:
	var b: Dictionary = bag()
	for k: String in LOOT: b[k] = int(b.get(k, 0)) + int(loot.get(k, 0))
	run["bag"] = b
	if loot.has("gear"):
		_root().get_node("InventoryManager").call("add_equipment_instance", str(loot["gear"]), 1, false)
		(run["found"] as Array).append(str(loot["gear"]))
	if loot.has("relic"):
		RelicVault.grant(str(loot["relic"]), false)
		(run["found"] as Array).append(str(loot["relic"]))
	_save()
	return loot


## The hero's state between nodes, kept in the map (a resume restores it).
func capture(em: Node) -> void:
	run["hp"] = int(em.get("persistent_hp")); run["ap"] = int(em.get("persistent_ap"))
	run["carry"] = (em.get("hero_carry") as Dictionary).duplicate(true)
	run["secondWind"] = bool(em.get("second_wind_used"))
	var ids: Array = []
	for b: Variant in em.get("active_blessings") as Array: ids.append(str((b as Dictionary).get("id", "")))
	run["blessings"] = ids
	_save()


func apply(em: Node) -> void:
	em.set("persistent_hp", int(run.get("hp", -1))); em.set("persistent_ap", int(run.get("ap", -1)))
	em.set("hero_carry", (run.get("carry", {}) as Dictionary).duplicate(true))
	em.set("second_wind_used", bool(run.get("secondWind", false)))
	em.set("curses", curse_defs())
	(em.get("active_blessings") as Array).clear()
	for id: Variant in run.get("blessings", []) as Array: em.call("add_blessing", str(id))


## A battle or trap node won (a gauntlet with every trap perfectly dodged pays a bonus): its loot into the bag.
func on_clear(em: Node) -> Dictionary:
	var perfect: bool = traps > 0 and perfects >= traps
	var nd: Dictionary = current()
	var t: String = str(nd.get("type", "BATTLE"))
	var kind: String = t if ROLE.has(t) else ("TRAP_PERFECT" if t == "TRAP" and perfect else "")
	var loot: Dictionary = take(roll_loot(kind, str(nd["id"]))) if not kind.is_empty() else {}
	capture(em)
	run["pending"] = ""
	_save()
	return {"type": t, "loot": loot, "perfect": perfect}


## The map ends: the bag is paid (all of it after the boss, `fallKeepPct` after a fall) and the map is gone from the save.
func finish(won: bool) -> Dictionary:
	var keep: float = 1.0 if won else float(cfg().get("fallKeepPct", 0.5))
	var paid: Dictionary = {}
	for k: String in LOOT:
		paid[k] = floori(float(bag().get(k, 0)) * keep)
		if int(paid[k]) > 0: _sm().call("add_currency", k, int(paid[k]), false)
	var s: Dictionary = store()
	s["run"] = {}
	if won: s["cleared"] = int(s["cleared"]) + 1
	_save()
	return {"won": won, "paid": paid, "found": (run.get("found", []) as Array).duplicate()}
