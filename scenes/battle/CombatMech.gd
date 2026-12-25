class_name CombatMech
extends RefCounted
## The fight's shared mechanics, kept out of BattleFSM (data/mechanics.json, docs/ai_specs/07_combat_mechanics.md):
## - Stagger: a full Break gauge drops the enemy. It loses the rest of its combo (or its next turn) and stays down through
##   the hero's next turn, when EXECUTE is offered (the hero's `executionId` skill, 0 AP, once). The gauge empties as that turn ends.
## - Execution: after its blow, an enemy at or below its role's HP threshold dies outright; a kill by Execution adds gold.
## - Perfect Chain: a Perfect Parry / Perfect Dodge adds one, a plain one keeps it, a hit taken or a tap that locks out ends it;
##   milestones give the next hit extra damage, AP or Break.
## - Fog (a run effect's `timing`): strike cues come later, and their colour stops telling a parry from a dodge.
## - Status interactions (Bloodfire: a Bleed tick on an enemy that also burns deals extra per burn).

const PATH: String = "res://data/mechanics.json"
static var _cfg: Dictionary = {}

var chain: int = 0
var hit_bonus: float = 0.0   # extra damage of the next hit (a chain milestone)
var role: String = "NORMAL"   # NORMAL | ELITE | BOSS: picks the Execution's kill threshold
var stagger_turn: bool = false   # the hero's turn inside the Stagger has begun
var break_immune: int = 0   # enemy turns left in which the Break gauge takes nothing (the Stagger just ended)
var execute_used: bool = false
var execution_kills: int = 0
var _fog_hits: Dictionary = {}   # attack id -> its hits with the fog's late cues
var _cue_mult: float = 1.0   # fog: share of each strike's warning that is left (RunEffects.timing)
var _hide_type: bool = false
var blind: float = 1.0   # < 1 through an enemy turn under Veyrath's Mù Mờ (VeyrathGale): its cues come late (this share of the warning) and colourless
var hero: BastionCombat = null   # Aldric Veyr's statuses (heroes.json mechanic "bastion") Althea's (WardenCombat, "warden") or Valeria's (CrimsonCombat, "crimson"), made with the first enemy


## data/mechanics.json `stagger`: gaugeMult (every enemy's Break gauge), decayPct (lost after an enemy turn with no parry), immuneTurns (after a Stagger).
## `rank` is the enemy's rank (B normal, A elite, S boss): gaugeMultByRank[rank] when it has one, else gaugeMult.
static func gauge_mult(rank: String = "") -> float:
	var st: Dictionary = cfg().get("stagger", {}) as Dictionary
	return maxf(0.1, float((st.get("gaugeMultByRank", {}) as Dictionary).get(rank, st.get("gaugeMult", 1.0))))


static func decay_pct() -> float:
	return clampf(float((cfg().get("stagger", {}) as Dictionary).get("decayPct", 0.0)), 0.0, 1.0)


static func immune_turns() -> int:
	return maxi(0, int((cfg().get("stagger", {}) as Dictionary).get("immuneTurns", 0)))


static func cfg() -> Dictionary:
	if _cfg.is_empty():
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH)) if FileAccess.file_exists(PATH) else null
		_cfg = parsed as Dictionary if parsed is Dictionary else {"_": true}
	return _cfg


func on_enemy(fsm: BattleFSM, new_role: String) -> void:
	role = new_role
	if hero == null: hero = CrimsonCombat.create(fsm.hero_data)
	if hero != null: hero.reset_for_enemy()
	var t: Dictionary = fsm.run_fx.timing()
	_cue_mult = float(t["cueLeadMult"]); _hide_type = bool(t["hideCueType"])
	stagger_turn = false
	execute_used = false
	break_immune = 0
	_fog_hits.clear()
	_bus().emit_signal("enemy_staggered", false)   # a new enemy is on its feet
	_bus().emit_signal("enemy_break_immune_changed", 0)


# ------------------------------------------------------------------ Stagger and Execution

## The Break gauge is full: the enemy is staggered (once), its shield layers shatter.
func stagger(fsm: BattleFSM) -> void:
	if bool(fsm._stunned["enemy"]) or fsm.enemy_hp <= 0:
		return
	fsm._stunned["enemy"] = true
	stagger_turn = false
	execute_used = false
	fsm._strip_enemy_shield(fsm.enemy_shield)
	fsm.relics.gear.on_stagger(fsm)   # the Breaker Scroll's passive
	fsm.affixes.on_break(fsm)   # a Survival enemy's Guard breaks with it
	_bus().emit_signal("enemy_staggered", true)


func on_player_turn(fsm: BattleFSM) -> void:
	if bool(fsm._stunned["enemy"]):
		stagger_turn = true
	if hero != null: hero.on_player_turn(fsm)


## A turn passes to the other side. When the hero's turn inside a Stagger ends, the enemy gets up and its gauge empties.
func on_turn_end(fsm: BattleFSM, from_player: bool) -> void:
	if hero != null: hero.on_turn_end(from_player)
	if from_player and stagger_turn and bool(fsm._stunned["enemy"]):
		fsm._stunned["enemy"] = false
		stagger_turn = false
		fsm.enemy_break = 0
		var bus: Node = _bus()
		bus.emit_signal("enemy_break_changed", 0, fsm.enemy_max_break)
		bus.emit_signal("enemy_staggered", false)
		break_immune = immune_turns()   # it has just got up: its gauge takes nothing for the next enemy turns
		bus.emit_signal("enemy_break_immune_changed", break_immune)
	elif not from_player:
		_enemy_turn_ended(fsm)


## An enemy turn is over: the immunity counts down; otherwise a gauge the hero did not feed (no parry this turn) loses `decayPct` of what is in it.
func _enemy_turn_ended(fsm: BattleFSM) -> void:
	var bus: Node = _bus()
	if break_immune > 0:
		break_immune -= 1
		bus.emit_signal("enemy_break_immune_changed", break_immune)
	elif fsm.enemy_break > 0 and not bool(fsm._stunned["enemy"]) and not bool(fsm._flags["anyParry"]) and decay_pct() > 0.0:
		fsm.enemy_break = maxi(0, int(floor(float(fsm.enemy_break) * (1.0 - decay_pct()))))
		bus.emit_signal("enemy_break_changed", fsm.enemy_break, fsm.enemy_max_break)


func execution_skill(fsm: BattleFSM) -> Dictionary:
	var id: String = str(fsm.hero_data.get("executionId", ""))
	return {} if id.is_empty() else (fsm._autoload("DataManager").call("get_skill", id) as Dictionary)


func can_execute(fsm: BattleFSM) -> bool:
	return fsm.current_state == BattleFSM.State.PLAYER_DECISION and fsm.is_player_turn and bool(fsm._stunned["enemy"]) \
		and not execute_used and fsm.enemy_hp > 0 and not execution_skill(fsm).is_empty()


## EXECUTE: the hero's execution skill as the turn's action (0 AP, once per Stagger).
func try_execute(fsm: BattleFSM) -> bool:
	if not can_execute(fsm):
		return false
	var sk: Dictionary = execution_skill(fsm)
	execute_used = true
	fsm._active_skill = sk
	fsm._flags["impactDone"] = false
	fsm.change_state(BattleFSM.State.PLAYER_ACTION)
	_bus().emit_signal("player_action_started", str(sk.get("name", "")), false)
	return true


func kill_threshold() -> float:
	return float((cfg().get("execution", {}).get("killThresholdByRole", {}) as Dictionary).get(role, 0.0))


## After the Execution's blow: an enemy left at or below the threshold dies outright.
func finish_execution(fsm: BattleFSM) -> void:
	if fsm.enemy_hp > 0 and float(fsm.enemy_hp) <= float(fsm.enemy_max_hp) * (kill_threshold() + float(fsm.player_stats.get("executeThreshold", 0.0))):   # Headsman's Seal
		fsm.enemy_hp = 0
	var killed: bool = fsm.enemy_hp <= 0
	if killed:
		execution_kills += 1
	_bus().emit_signal("execution_landed", killed)


## Gold for kills by Execution: killBonusGoldPct of the stage's gold, times `share` (an expedition node's part of the stage).
func kill_bonus(stage: Dictionary, share: float = 1.0, extra_pct: float = 0.0) -> Dictionary:
	var pct: float = float(cfg().get("execution", {}).get("killBonusGoldPct", 0.0)) + extra_pct   # extra: Headsman's Seal
	var gold: int = roundi(float((stage.get("rewards", {}) as Dictionary).get("gold", 0)) * pct * share * float(execution_kills))
	return {"gold": gold} if gold > 0 else {}


## A single battle's loot with its Execution gold added (an expedition adds it node by node, ExpeditionManager.record_battle_clear).
func victory_loot(fsm: BattleFSM, bonus_loot: Dictionary) -> Dictionary:
	var em: Node = fsm._autoload("ExpeditionManager")
	if em != null and bool(em.get("active_run")):
		return bonus_loot
	var out: Dictionary = bonus_loot.duplicate()
	var add: Dictionary = kill_bonus(fsm.stage_data, 1.0 / maxf(1.0, float(fsm.waves.size())), float(fsm.player_stats.get("executeGoldPct", 0.0)))
	for k: Variant in add:
		out[k] = int(out.get(k, 0)) + int(add[k])
	return out


# ------------------------------------------------------------------ Perfect Chain

func on_defense(fsm: BattleFSM, outcome: String) -> void:
	if fsm.run_fx.sky != null: fsm.run_fx.sky.on_defense(outcome)   # a Perfect puts the black flames out
	if hero != null: hero.on_defense(fsm, outcome)   # Aldric's Counter slashes back
	if outcome == "PERFECT_PARRY" or outcome == "PERFECT_DODGE":
		chain += 1
		var hit: int = 0
		var wrap: bool = false
		for m: Variant in cfg().get("perfectChain", {}).get("milestones", []):
			var md: Dictionary = m as Dictionary
			if int(md.get("at", 0)) != chain:
				continue
			hit = chain
			wrap = bool(md.get("wrap", false))
			hit_bonus = maxf(hit_bonus, float(md.get("nextHitDamagePct", 0.0)))
			if int(md.get("gainAp", 0)) > 0: fsm._set_player_ap(fsm.player_ap + int(md["gainAp"]))
			if int(md.get("breakDamage", 0)) > 0: fsm._damage_enemy_break(int(md["breakDamage"]))
		_bus().emit_signal("perfect_chain_changed", chain, hit)
		if wrap:
			chain = 0
	elif (outcome == "HIT" or outcome == "MISS_WINDOW") and chain > 0:
		chain = 0
		_bus().emit_signal("perfect_chain_changed", 0, 0)


## What a chain milestone gives, for the HUD's call ("NEXT HIT +20%", "+1 AP", "BREAK +40").
static func milestone_text(at: int) -> String:
	var parts: Array[String] = []
	for m: Variant in cfg().get("perfectChain", {}).get("milestones", []):
		var md: Dictionary = m as Dictionary
		if int(md.get("at", 0)) != at:
			continue
		if float(md.get("nextHitDamagePct", 0.0)) > 0.0: parts.append(Loc.t("NEXT HIT +%d%%") % roundi(float(md["nextHitDamagePct"]) * 100.0))
		if int(md.get("gainAp", 0)) > 0: parts.append("+%d AP" % int(md["gainAp"]))
		if int(md.get("breakDamage", 0)) > 0: parts.append("BREAK +%d" % int(md["breakDamage"]))
	return " ".join(parts)


## The next hit after a chain milestone lands harder: "firstHit", the first blow of the skill only (HitChain); Aldric's Armor Break and Atk Up on top.
func boost(skill: Dictionary) -> Dictionary:
	if hero != null: skill = hero.boost(skill)
	if hit_bonus <= 0.0:
		return skill
	var s: Dictionary = skill.duplicate()
	s["firstHit"] = float(s.get("firstHit", 1.0)) * (1.0 + hit_bonus)
	hit_bonus = 0.0
	return s


## After a skill lands (PlayerActionResolver): Aldric's statuses from its "bastion" block.
func after_skill(fsm: BattleFSM, skill: Dictionary) -> void:
	if hero != null: hero.after_skill(fsm, skill)


## The enemy's hit on the hero after the formula (BattleFSM): Aldric's Weak and Shield.
func incoming(res: Dictionary, hp_before: int) -> Dictionary:
	return hero.incoming(res, hp_before) if hero != null else res


func take_heal(fsm: BattleFSM, amount: int) -> int: return hero.take_heal(fsm, amount) if hero != null else amount
func heal_room(fsm: BattleFSM) -> int: return hero.heal_room(fsm) if hero != null else 1 << 30


# ------------------------------------------------------------------ Fog (late, colourless cues)

## The hits the timing poll should use: under fog (a run effect's timing.cueLeadMult < 1) each cue comes later.
func cue_hits(attack: Dictionary) -> Array:
	var hits: Array = attack.get("hits", []) as Array
	var mult: float = minf(_cue_mult, blind)
	if mult >= 1.0:
		return hits
	var key: String = str(attack.get("id", "")) + "#" + str(hits.size()) + "#" + str(mult)
	if not _fog_hits.has(key):
		var out: Array = []
		for h: Variant in hits:
			var d: Dictionary = (h as Dictionary).duplicate()
			var impact: int = int(d.get("impactTimeMs", 0))
			d["telegraphCueMs"] = maxi(0, impact - roundi(float(impact - int(d.get("telegraphCueMs", 0))) * mult))
			out.append(d)
		_fog_hits[key] = out
	return _fog_hits[key] as Array


## Fog over the field (CombatMechHud): a run effect makes the cues later or hides their kind.
func fog_on() -> bool:
	return _cue_mult < 1.0 or _hide_type


## Fog: the strike cue must not show whether the hit can be parried (BattleHUD, BattleJuiceController); the sound still does.
func hides_cue_type() -> bool:
	return _hide_type or blind < 1.0


# ------------------------------------------------------------------ Status interactions

## Extra damage at the enemy's turn start from status interactions, read on its statuses before they tick.
func interactions(fsm: BattleFSM, before: Array) -> int:
	var total: int = 0
	for r: Variant in cfg().get("statusInteractions", []):
		var rule: Dictionary = r as Dictionary
		var has_on: bool = false
		var burns: int = 0
		for st: Variant in before:
			var t: String = str((st as Dictionary).get("type", ""))
			has_on = has_on or t == str(rule.get("on", ""))
			burns += 1 if t == str(rule.get("with", "")) else 0
		if bool(rule.get("karmaStacksCountAsBurn", false)) and fsm.karma != null:
			burns += fsm.karma.stacks
		if has_on and burns > 0:
			var dmg: int = burns * int(rule.get("damagePerBurn", 0))
			if dmg > 0:
				total += dmg
				_bus().emit_signal("status_detonated", str(rule.get("id", "")), dmg)
	return total


func _bus() -> Node:
	return (Engine.get_main_loop() as SceneTree).root.get_node("EventBus")
