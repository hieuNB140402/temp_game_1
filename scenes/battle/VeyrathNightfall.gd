class_name VeyrathNightfall
extends RefCounted
## The mechanics of Veyrath's Đêm Tàn Cánh Rách (data/enemies.json atk_veyrath_nightfall: his Phase 2 opener, six hits), hooked into
## EnemyPassives (shape_hit, on_hit_landed, on_turn_end); a hit's "ignoreDefRatio" is read by CombatFormula.resolve_enemy_hit. Hit fields:
##   "drain": r                Hút Hồn (EnemyPassives, "drainEvent" nightfall_drain): the enemy heals r x the damage the hit deals
##   "consumeMiasma": b        the finisher eats every Tử Khí stack on the hero (EnemyPassives "deathMiasma"): it deals 1 + b x stacks,
##                             in place of the stacks' usual bonus, and the MIASMA status is gone
##   "lowHpIgnoreDef": {"below": f, "ratio": r}   on a hero under f of his max HP the hit ignores r of his defence
##   "fear": {"vuln": v, "turns": n, "ap": a}     Sợ Hãi: the hero status FEAR (src: the enemy's id): every hit of that enemy deals v more
##                             through the hero's next n turns, and he loses a AP as his next turn comes (in place of "less defence",
##                             like skill 2's Armor Break; numbers provisional)
## The HUD side is VeyrathNightfallHud (EventBus.enemy_passive "nightfall_drain" (HP healed), "nightfall_consume" (stacks eaten),
## "nightfall_fear" (turns), "nightfall_fear_ap" (AP lost), "nightfall_pierce" (% of defence ignored)).

const FEAR: String = "FEAR"


## The hero's Fear from this enemy, or {}.
static func fear(fsm: BattleFSM) -> Dictionary:
	var src: String = str(fsm.enemy_data.get("id", ""))
	for st: Variant in fsm._statuses["player"]:
		if typeof(st) == TYPE_DICTIONARY and str((st as Dictionary).get("type", "")) == FEAR and str((st as Dictionary).get("src", "")) == src:
			return st as Dictionary
	return {}


## The enemy turns Fear still makes worse, the current one included (it ticks at the start of the hero's turn), 0 when none.
static func fear_turns(fsm: BattleFSM) -> int:
	var f: Dictionary = fear(fsm)
	return 0 if f.is_empty() else maxi(0, int(f.get("duration", 0)) - (1 if bool(f.get("apDue", false)) else 0))


## An enemy hit about to land (after Tử Khí's bonus, which a finisher replaces): Fear, the eaten stacks, the low-HP pierce.
static func shape_hit(fsm: BattleFSM, hit: Dictionary) -> Dictionary:
	var f: Dictionary = fear(fsm)
	var low: Dictionary = hit.get("lowHpIgnoreDef", {}) as Dictionary
	var pierce: bool = not low.is_empty() and float(fsm.player_hp) < float(fsm.player_max_hp) * float(low.get("below", 0.3))
	if f.is_empty() and not hit.has("consumeMiasma") and not pierce:
		return hit
	var out: Dictionary = hit.duplicate()
	var m: float = 1.0 + float(f.get("vuln", 0.0))
	if hit.has("consumeMiasma"): m *= 1.0 + float(hit["consumeMiasma"]) * float(EnemyPassives.miasma_stacks(fsm._statuses["player"]))
	out["damageMultiplier"] = float(hit.get("damageMultiplier", 1.0)) * m
	if pierce:
		out["ignoreDefRatio"] = clampf(float(low.get("ratio", 1.0)), 0.0, 1.0)
		fsm._autoload("EventBus").emit_signal("enemy_passive", "nightfall_pierce", roundi(float(out["ignoreDefRatio"]) * 100.0))
	return out


## A hit landed (damage after the hero's shields): the finisher eats the stacks and leaves Fear; a draining hit heals the enemy.
static func on_hit_landed(fsm: BattleFSM, hit: Dictionary, damage: int) -> void:
	var bus: Node = fsm._autoload("EventBus")
	var list: Array = fsm._statuses["player"]
	if hit.has("consumeMiasma"):
		var n: int = EnemyPassives.miasma_stacks(list)
		for i: int in range(list.size() - 1, -1, -1):
			if typeof(list[i]) == TYPE_DICTIONARY and str((list[i] as Dictionary).get("type", "")) == "MIASMA": list.remove_at(i)
		if n > 0: bus.emit_signal("enemy_passive", "nightfall_consume", n)
	var fr: Dictionary = hit.get("fear", {}) as Dictionary
	if not fr.is_empty() and fsm.player_hp > 0:
		var old: Dictionary = fear(fsm)
		if not old.is_empty(): list.erase(old)
		var turns: int = maxi(1, int(fr.get("turns", 2)))
		list.append({"type": FEAR, "src": str(fsm.enemy_data.get("id", "")), "vuln": float(fr.get("vuln", 0.15)), "ap": int(fr.get("ap", 1)),
			"apDue": true, "damagePerTurn": 0, "duration": turns + 1})
		bus.emit_signal("enemy_passive", "nightfall_fear", turns)


## The enemy's turn ended: a fresh Fear takes its AP as the hero's turn comes (once).
static func on_turn_end(fsm: BattleFSM, was_player: bool) -> void:
	if was_player: return
	var f: Dictionary = fear(fsm)
	if f.is_empty() or not bool(f.get("apDue", false)): return
	f["apDue"] = false
	var n: int = mini(int(f.get("ap", 1)), fsm.player_ap)
	if n > 0: fsm.toll.debuff(fsm, "FEAR", n, 0, func() -> void: fsm._set_player_ap(fsm.player_ap - n))
	fsm._autoload("EventBus").emit_signal("enemy_passive", "nightfall_fear_ap", n)
