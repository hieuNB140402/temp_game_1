class_name RunRules
extends RefCounted
## The run rules that change the fight itself, read from the folded RunEffects of the fight (data/modes.json `curses`, the Endless
## ladder, data/expedition.json `mutators`). Each is one call from the FSM, the resolver or EnemyMoves:
##   enemyTempo            every enemy hit comes sooner and its clips play faster (multiplied with a Frenzy's speed)
##   variants.feintChance  one hit of an attack becomes a feint: the enemy fakes the strike when it was due, and the real one lands
##                         FEINT_MS later (the feint the data already knows: a jerk at impact - feintOffsetMs); later hits move too
##   variants.echoChance   an attack's last hit comes again once more, weaker, with its own cue (Void Curse)
##   hazard                Infernal Ground: every `everyTurns` enemy turns the ground erupts under the hero after the enemy's hits;
##                         it cannot be parried, only dodged
##   healMult              every heal on the hero is cut (No Respite)
##   enemyHpMult           the enemy's HP (Iron Hide)
##   skillHpCostPct / skillDmgPct   Blood Sacrifice: a skill that costs AP also costs this share of max HP (never below 1) and hits harder
##   apGainDelta / parryApDelta / perfectParryApDelta   Frozen Soul: less AP from skills and parries, more from a Perfect Parry
##   skillsLocked          No Skills (Trial Tower): skills that cost AP are sealed; the basic attack and EXECUTE stay
##   defenseOnly           "DODGE" / "PARRY" (Trial Tower): the other defence is sealed (its button too)
##   perfectOnly           Perfect (Boss Rush): a plain parry or dodge is a hit; only a Perfect is safe (the HUD says NOT PERFECT)
## A battle node may also dress its enemy (`dress`): a bounty's target, the Boss Rush finale (its name, title, stats, Frenzy).
## A rule always shows itself: feints and echoes have their own cues, an eruption has its glowing ground. Spec: docs/ai_specs/09_modes.md.

const FEINT_MS: int = 550
const ECHO_GAP_MS: int = 380    # the echo's cue comes this long after the hit it repeats lands
const ECHO_LEAD_MS: int = 760   # and it lands this long after its cue
const ECHO_DMG: float = 0.7


static func tempo(fsm: BattleFSM) -> float:
	return maxf(0.1, (fsm.run_fx.product("enemyTempo") if fsm.run_fx != null else 1.0) * fsm.affixes.tempo)   # a Survival enemy's Swift


## Variants and the eruption on an attack lined up for the enemy's turn number `turn` (1 = its first turn against this hero).
## Openers and reactions are left alone: they are scripted moments.
static func vary(fsm: BattleFSM, atk: Dictionary, turn: int, rng: RandomNumberGenerator = null) -> Dictionary:
	if fsm.run_fx == null or atk.is_empty() or atk.has("opener") or not atk.has("hits"): return atk
	var fx: RunEffects = fsm.run_fx
	var r: RandomNumberGenerator = rng if rng != null else _rng()
	var out: Dictionary = atk
	var feint: float = minf(0.6, fx.total_in("variants", "feintChance"))
	if feint > 0.0 and r.randf() < feint: out = _with_feint(out, r)
	var echo: float = minf(0.6, fx.total_in("variants", "echoChance"))
	if echo > 0.0 and r.randf() < echo: out = _with_echo(out)
	var hz: Dictionary = fx.first("hazard")
	if not hz.is_empty() and turn > 0 and turn % maxi(1, int(hz.get("everyTurns", 3))) == 0: out = _with_eruption(out, hz)
	return out


static func _with_feint(atk: Dictionary, r: RandomNumberGenerator) -> Dictionary:
	var out: Dictionary = atk.duplicate(true)
	var open: Array[int] = []
	var hits: Array = out["hits"] as Array
	for i: int in hits.size():
		var h: Dictionary = hits[i] as Dictionary
		if not h.has("feintOffsetMs") and not bool(h.get("hazard", false)): open.append(i)
	if open.is_empty(): return atk
	var at: int = open[r.randi() % open.size()]
	for j: int in range(at, hits.size()):
		var h: Dictionary = hits[j] as Dictionary
		h["impactTimeMs"] = int(h.get("impactTimeMs", 0)) + FEINT_MS
		if j > at: h["telegraphCueMs"] = int(h.get("telegraphCueMs", 0)) + FEINT_MS
	(hits[at] as Dictionary)["feintOffsetMs"] = FEINT_MS   # the fake comes when the hit was due
	out["varied"] = true
	return out


static func _with_echo(atk: Dictionary) -> Dictionary:
	var out: Dictionary = atk.duplicate(true)
	var hits: Array = out["hits"] as Array
	var last: Dictionary = hits[hits.size() - 1] as Dictionary
	if bool(last.get("hazard", false)): return atk
	var e: Dictionary = last.duplicate(true)
	e.erase("feintOffsetMs")
	e["telegraphCueMs"] = int(last.get("impactTimeMs", 0)) + ECHO_GAP_MS
	e["impactTimeMs"] = int(e["telegraphCueMs"]) + ECHO_LEAD_MS
	e["damageMultiplier"] = snappedf(float(last.get("damageMultiplier", 1.0)) * ECHO_DMG, 0.01)
	e["statusEffect"] = null
	e["echo"] = true
	hits.append(e)
	out["varied"] = true
	return out


static func _with_eruption(atk: Dictionary, hz: Dictionary) -> Dictionary:
	var out: Dictionary = atk.duplicate(true)
	var hits: Array = out["hits"] as Array
	var last_ms: int = int((hits[hits.size() - 1] as Dictionary).get("impactTimeMs", 0)) if not hits.is_empty() else 0
	var cue: int = last_ms + int(hz.get("gapMs", 450))
	hits.append({"telegraphCueMs": cue, "impactTimeMs": cue + int(hz.get("leadMs", 900)), "damageMultiplier": float(hz.get("damageMultiplier", 0.9)),
		"canParry": false, "canDodge": true, "statusEffect": null, "hazard": true})
	out["erupts"] = true
	return out


static func heal(fsm: BattleFSM, amount: int) -> int:
	return roundi(float(amount) * fsm.run_fx.product("healMult")) if fsm.run_fx != null else amount


static func enemy_hp_mult(fsm: BattleFSM) -> float:
	return fsm.run_fx.product("enemyHpMult") if fsm.run_fx != null else 1.0


## Blood Sacrifice: the HP a skill costing `ap_cost` takes (0 when none; never brings the hero below 1).
static func skill_hp_cost(fsm: BattleFSM, ap_cost: int) -> int:
	if fsm.run_fx == null or ap_cost <= 0: return 0
	var pct: float = fsm.run_fx.total("skillHpCostPct")
	return mini(fsm.player_hp - 1, maxi(1, roundi(float(fsm.player_max_hp) * pct))) if pct > 0.0 else 0


## Blood Sacrifice: a skill that costs AP hits harder. Under the bright moon (SkyRule) every blow does.
static func shape_skill(fsm: BattleFSM, skill: Dictionary, ap_cost: int) -> Dictionary:
	var pct: float = fsm.run_fx.total("skillDmgPct") if fsm.run_fx != null and ap_cost > 0 else 0.0
	var moon: float = fsm.run_fx.sky.hero_mult() if fsm.run_fx != null and fsm.run_fx.sky != null else 1.0
	if pct <= 0.0 and moon <= 1.0: return skill
	var out: Dictionary = skill.duplicate()
	out["damageMultiplier"] = float(skill.get("damageMultiplier", 1.0)) * (1.0 + pct) * moon
	return out


## Frozen Soul: the AP a skill gives back (never below 0) and the AP a parry gives.
static func skill_ap_gain(fsm: BattleFSM, base: int) -> int:
	return maxi(0, base + roundi(fsm.run_fx.total("apGainDelta"))) if fsm.run_fx != null and base > 0 else base


static func parry_ap(fsm: BattleFSM, perfect: bool) -> int:
	var base: int = 2 if perfect else 1
	if fsm.run_fx == null: return base
	return maxi(0, base + roundi(fsm.run_fx.total("perfectParryApDelta" if perfect else "parryApDelta")))


## No Skills: a skill that costs AP is sealed (the basic attack never is).
static func skill_locked(fsm: BattleFSM, skill: Dictionary) -> bool:
	if fsm.mech != null and fsm.mech.hero != null and fsm.mech.hero.locks(skill): return true   # Ashen Awakening once Valeria has changed
	if fsm.run_fx == null or fsm.run_fx.total("skillsLocked") <= 0.0: return false
	return str(skill.get("id", "")) != str(fsm.hero_data.get("basicAttackId", "")) and int(skill.get("apCost", 0)) > 0


## Dodge Only / Parry Only: false for the sealed defence.
static func defense_allowed(fsm: BattleFSM, action: String) -> bool:
	if fsm.run_fx == null: return true
	for e: Dictionary in fsm.run_fx.effects:
		if e.has("defenseOnly"): return str(e["defenseOnly"]) == action
	return true


## Perfect: the timing's answer `res` to a tap, as the fight takes it. A plain PARRY or DODGE becomes a hit (`res` then reads IMPERFECT).
static func strict(fsm: BattleFSM, res: Dictionary) -> String:
	var r: String = str(res.get("result", ""))
	if fsm.run_fx == null or fsm.run_fx.total("perfectOnly") <= 0.0 or not r in ["PARRY", "DODGE"]: return r
	res["result"] = "IMPERFECT"
	return "HIT"


## The enemy of a battle node: its own name and title, and the node's `enemy` fields over the data's (the Boss Rush finale's stats,
## Frenzy and tier).
static func dress(enemy: Dictionary, node: Dictionary) -> Dictionary:
	if not node.has("name") and not node.has("enemy"): return enemy
	var out: Dictionary = enemy.duplicate(true)
	if node.has("name"): out["name"] = node["name"]; out["title"] = node.get("title", "")
	var ov: Dictionary = node.get("enemy", {}) as Dictionary
	for k: Variant in ov: out[k] = (ov[k] as Variant)
	return out


static func _rng() -> RandomNumberGenerator:
	var r := RandomNumberGenerator.new()
	r.randomize()
	return r
