class_name VeyrathFrenzy
extends RefCounted
## Veyrath's Loạn Trảm Oan Hồn (data/enemies.json attack "atk_veyrath_frenzy"), out of BattleFSM. Static hooks, no state of its own:
##   Xé Giáp   a hit with "rendDef": {"minMiasma", "dmgBonus"} that lands while the hero carries at least minMiasma Tử Khí stacks
##             deals dmgBonus more (+15%; the owner chose this over ignoring 35% defence, which made only about +7%).
##   Lá Chắn Hồn Cốt   an attack with "boneShield": {"perHitMaxHp", "turns"}: when the enemy's turn ends, every one of its hits that
##             landed (damage > 0) adds perHitMaxHp x the enemy's max HP to a shield: an enemy status {"type": "BONE_SHIELD", "amount",
##             "max", "duration": turns}, so it ticks away at the start of his turns (gone when his `turns`th turn after it begins).
##             A new cast rebuilds the shield from its own hits (an old one is dropped; with no hit landed there is none).
##             The shield takes the hero's skill and counter damage before HP (absorb, from PlayerActionResolver.resolve).
## The landed hits are counted in the FSM's meta "frenzy_landed" = [the enemy's turn number (EnemyMoves.turns), count].
## The HUD side is VeyrathFrenzyHud (EventBus.enemy_passive "frenzy_shield", "frenzy_denied", "frenzy_absorb", "frenzy_break", "frenzy_rend").

const SHIELD: String = "BONE_SHIELD"
const META: String = "frenzy_landed"


## The shield left on the enemy (0 when none).
static func shield(fsm: BattleFSM) -> int:
	var st: Dictionary = _status(fsm)
	return int(st.get("amount", 0)) if not st.is_empty() else 0


## Turns of the shield left (the enemy turns it still lasts into), 0 when none.
static func shield_turns(fsm: BattleFSM) -> int:
	return int(_status(fsm).get("duration", 0))


## An enemy hit about to land (EnemyPassives.shape_hit): Xé Giáp.
static func rend(fsm: BattleFSM, hit: Dictionary) -> Dictionary:
	var rd: Dictionary = hit.get("rendDef", {}) as Dictionary
	if rd.is_empty(): return hit
	var n: int = EnemyPassives.miasma_stacks(fsm._statuses["player"] as Array)
	if n < int(rd.get("minMiasma", 2)): return hit
	var out: Dictionary = hit.duplicate()
	out["damageMultiplier"] = float(hit.get("damageMultiplier", 1.0)) * (1.0 + clampf(float(rd.get("dmgBonus", 0.15)), 0.0, 2.0))   # owner: +15%, not a defence cut
	fsm._autoload("EventBus").emit_signal("enemy_passive", "frenzy_rend", n)
	return out


## An enemy hit landed (EnemyPassives.on_hit_landed): counted toward the shield if the attack raises one.
static func on_hit_landed(fsm: BattleFSM, _hit: Dictionary, damage: int) -> void:
	if damage <= 0 or not fsm.active_attack.has("boneShield"): return
	var c: Array = fsm.get_meta(META, [-1, 0]) as Array
	var n: int = int(c[1]) if int(c[0]) == fsm.moves.turns else 0
	fsm.set_meta(META, [fsm.moves.turns, n + 1])


## A turn ended (EnemyPassives.on_turn_end): after the enemy's attack, the shield rises from its landed hits.
static func on_turn_end(fsm: BattleFSM, was_player: bool) -> void:
	var cfg: Dictionary = fsm.active_attack.get("boneShield", {}) as Dictionary
	if was_player or cfg.is_empty() or fsm.enemy_hp <= 0: return
	var c: Array = fsm.get_meta(META, [-1, 0]) as Array
	var n: int = int(c[1]) if int(c[0]) == fsm.moves.turns else 0
	fsm.set_meta(META, [-1, 0])
	var list: Array = fsm._statuses["enemy"]
	for i: int in range(list.size() - 1, -1, -1):
		if typeof(list[i]) == TYPE_DICTIONARY and str((list[i] as Dictionary).get("type", "")) == SHIELD: list.remove_at(i)
	var amount: int = roundi(float(fsm.enemy_max_hp) * float(cfg.get("perHitMaxHp", 0.04)) * float(n))
	var bus: Node = fsm._autoload("EventBus")
	if amount <= 0:
		bus.emit_signal("enemy_passive", "frenzy_denied", 0)
		return
	list.append({"type": SHIELD, "amount": amount, "max": amount, "hits": n, "damagePerTurn": 0, "duration": int(cfg.get("turns", 2))})
	bus.emit_signal("enemy_passive", "frenzy_shield", amount)


## A hero hit's result on the enemy (CombatFormula.resolve_skill_hit, before it is applied): the shield takes what it can.
static func absorb(fsm: BattleFSM, res: Dictionary) -> Dictionary:
	var st: Dictionary = _status(fsm)
	var dmg: int = int(res.get("damage", 0))
	if st.is_empty() or dmg <= 0: return res
	var took: int = mini(int(st.get("amount", 0)), dmg)
	var out: Dictionary = res.duplicate()
	out["damage"] = dmg - took
	out["hp"] = maxi(0, fsm.enemy_hp - (dmg - took))
	var hp: int = int(out["hp"])
	var p2: float = fsm._enemy_p2_ratio
	out["phase"] = 2 if (fsm.enemy_phase == 1 and p2 > 0.0 and hp > 0 and float(hp) / float(maxi(1, fsm.enemy_max_hp)) <= p2) else fsm.enemy_phase
	out["phaseChanged"] = int(out["phase"]) != fsm.enemy_phase
	st["amount"] = int(st["amount"]) - took
	var bus: Node = fsm._autoload("EventBus")
	bus.emit_signal("enemy_passive", "frenzy_absorb", took)
	if int(st["amount"]) <= 0:
		(fsm._statuses["enemy"] as Array).erase(st)
		bus.emit_signal("enemy_passive", "frenzy_break", 0)
	return out


static func _status(fsm: BattleFSM) -> Dictionary:
	for st: Variant in fsm._statuses["enemy"]:
		if typeof(st) == TYPE_DICTIONARY and str((st as Dictionary).get("type", "")) == SHIELD: return st as Dictionary
	return {}
