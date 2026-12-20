class_name VeyrathSoulEye
extends RefCounted
## Veyrath's Nhãn Hồn Phệ Mệnh (attack "atk_veyrath_souleye", data/enemies.json): the mechanics, out of BattleFSM. Each hit names what it does:
##   "curse": {"type": "HEAL_BLOCK", "healMult", "turns"}   a hit that lands (damage > 0) puts a hero status on, or renews it: every heal on
##            {"type": "WEAKEN", "dmgMult", "turns"}           the hero x healMult (EnemyPassives.heal_amount reads it), or every hero skill
##                                                            deals dmgMult of its damage (weaken, through EnemyPassives.guard), for `turns`
##                                                            hero turns. Renewing never stacks.
##   "bind": true          the soul chain: landing binds the hero, so the next hit of this attack cannot be dodged (only parried).
##   "breakOnPerfectDodge" a PERFECT dodge of this hit ends the attack there: the hits after it never come (BattleFSM's dodge line calls in).
##   "drain": ratio        Hút Hồn (EnemyPassives, "drainEvent" souleye_drain): Veyrath heals that share of the damage it deals.
## The bind lives on the attack in play only: the FSM's active_attack is swapped for a copy (the data's attack is shared) whose next hit
## has canDodge false and "bound" true. Events (EventBus.enemy_passive): "souleye_heal_block" / "souleye_weaken" (turns), "souleye_bind",
## "souleye_break", "souleye_drain" (HP healed), "souleye_weak_hit" (% cut), "souleye_heal_cut" (HP lost). The HUD is VeyrathSoulEyeHud.

const HEAL_BLOCK: String = "HEAL_BLOCK"
const WEAKEN: String = "WEAKEN"
const SRC: String = "souleye"


## An enemy hit landed on the hero (EnemyPassives.on_hit_landed, after the hero's shields).
static func on_hit_landed(fsm: BattleFSM, hit: Dictionary, damage: int) -> void:
	if damage <= 0: return
	var bus: Node = fsm._autoload("EventBus")
	var curse: Dictionary = hit.get("curse", {}) as Dictionary
	if not curse.is_empty(): _curse(fsm, curse)
	if bool(hit.get("bind", false)) and fsm.hit_index + 1 < (fsm.active_attack.get("hits", []) as Array).size():
		var atk: Dictionary = fsm.active_attack.duplicate()
		var hits: Array = (atk.get("hits", []) as Array).duplicate()
		var next: Dictionary = (hits[fsm.hit_index + 1] as Dictionary).duplicate()
		next["canDodge"] = false
		next["bound"] = true
		hits[fsm.hit_index + 1] = next
		atk["hits"] = hits
		fsm.active_attack = atk
		bus.emit_signal("enemy_passive", "souleye_bind", 1)


static func _curse(fsm: BattleFSM, curse: Dictionary) -> void:
	var kind: String = str(curse.get("type", ""))
	var list: Array = fsm._statuses["player"]
	for i: int in range(list.size() - 1, -1, -1):   # renewed, never stacked
		if typeof(list[i]) == TYPE_DICTIONARY and str((list[i] as Dictionary).get("type", "")) == kind: list.remove_at(i)
	var turns: int = int(curse.get("turns", 2))
	var st: Dictionary = {"type": kind, "src": SRC, "damagePerTurn": 0, "duration": turns + 1}   # it ticks at the start of the hero's turn
	if kind == HEAL_BLOCK: st["healMult"] = float(curse.get("healMult", 0.15))
	elif kind == WEAKEN: st["dmgMult"] = float(curse.get("dmgMult", 0.8))
	else: return
	list.append(st)
	fsm._autoload("EventBus").emit_signal("enemy_passive", "souleye_heal_block" if kind == HEAL_BLOCK else "souleye_weaken", turns)


## A PERFECT dodge (BattleFSM.submit_defense_tap): a hit marked breakOnPerfectDodge ends the attack, the hits after it are dropped.
static func on_perfect_dodge(fsm: BattleFSM, hit: Dictionary) -> void:
	var hits: Array = fsm.active_attack.get("hits", []) as Array
	if not bool(hit.get("breakOnPerfectDodge", false)) or fsm.hit_index + 1 >= hits.size(): return
	var atk: Dictionary = fsm.active_attack.duplicate()
	atk["hits"] = hits.slice(0, fsm.hit_index + 1)
	atk["broken"] = true
	fsm.active_attack = atk
	fsm._autoload("EventBus").emit_signal("enemy_passive", "souleye_break", hits.size() - fsm.hit_index - 1)


## A hero skill about to land (EnemyPassives.guard): Suy Yếu cuts it.
static func weaken(fsm: BattleFSM, skill: Dictionary) -> Dictionary:
	var m: float = 1.0
	for st: Variant in fsm._statuses["player"]:
		if typeof(st) == TYPE_DICTIONARY and str((st as Dictionary).get("type", "")) == WEAKEN: m *= float((st as Dictionary).get("dmgMult", 1.0))
	if m >= 1.0: return skill
	var out: Dictionary = skill.duplicate()
	out["damageMultiplier"] = float(skill.get("damageMultiplier", 1.0)) * m
	fsm._autoload("EventBus").emit_signal("enemy_passive", "souleye_weak_hit", roundi((1.0 - m) * 100.0))
	return out


## Hero turns left of a curse that the hero will still act in (0 when none), as EnemyPassives.rust_turns.
static func turns(fsm: BattleFSM, kind: String) -> int:
	for st: Variant in fsm._statuses["player"]:
		if typeof(st) == TYPE_DICTIONARY and str((st as Dictionary).get("type", "")) == kind:
			return maxi(0, int((st as Dictionary).get("duration", 0)) - (0 if fsm.is_player_turn else 1))
	return 0


## The hero is held by the soul chain: the hit coming next is the bound one.
static func bound(fsm: BattleFSM) -> bool:
	var hits: Array = fsm.active_attack.get("hits", []) as Array
	return fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE] and fsm.hit_index < hits.size() \
			and bool((hits[fsm.hit_index] as Dictionary).get("bound", false))


## A heal on the hero was cut while Cấm Hồi Phục holds (EnemyPassives.heal_amount tells the HUD).
static func heal_cut(fsm: BattleFSM, lost: int) -> bool:
	if not _has(fsm, HEAL_BLOCK): return false
	fsm._autoload("EventBus").emit_signal("enemy_passive", "souleye_heal_cut", lost)
	return true


static func _has(fsm: BattleFSM, kind: String) -> bool:
	for st: Variant in fsm._statuses["player"]:
		if typeof(st) == TYPE_DICTIONARY and str((st as Dictionary).get("type", "")) == kind: return true
	return false
