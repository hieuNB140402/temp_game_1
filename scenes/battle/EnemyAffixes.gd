class_name EnemyAffixes
extends RefCounted
## A Survival Arena enemy's affixes, out of BattleFSM (one instance per wave, like EnemyPassives). The wave's battle node lists them in
## full under "affixes" (data/modes.json survival.affixes, drawn by SurvivalRun); an enemy without any has an empty set and every call
## below does nothing.
##   REGEN  once a wave, when its turn starts below `below` of its Max HP, it heals `healPct` of its Max HP. A staggered enemy loses its
##          turn, so it cannot mend while staggered
##   GUARD  the hero's damaging skills deal `cut` less until the enemy's first Break (CombatMech.stagger calls on_break); Break itself
##          is not cut, so breaking it is the answer
##   FURY   its hits deal `atkMult` x (BattleFSM._apply_enemy_hit_to_player)
##   HEX    the first hit of each of its attacks that lands (damage after the hero's shields > 0) makes the hero Bleed (`bleedAtk` x its
##          attack a turn for `bleedTurns` turns) and drains `apDrain` AP
##   SWIFT  its attacks come sooner and its clips play faster: `tempo` x (RunRules.tempo)
## The HUD side is AffixHud (EventBus.enemy_affix: "REGEN" healed, "GUARD" cut %, "GUARD_BROKEN", "HEX" AP drained).

const BLEED_SRC: String = "hex"

var ids: Array[String] = []
var defs: Dictionary = {}   # id -> its entry
var regen_used: bool = false
var guard_up: bool = false
var atk_mult: float = 1.0
var tempo: float = 1.0
var _hexed: bool = false   # this attack has hexed already


func _init(list: Array = []) -> void:
	for v: Variant in list:
		if typeof(v) != TYPE_DICTIONARY: continue
		var id: String = str((v as Dictionary).get("id", ""))
		if id.is_empty() or defs.has(id): continue
		ids.append(id)
		defs[id] = v as Dictionary
	guard_up = defs.has("GUARD")
	atk_mult = maxf(0.1, num("FURY", "atkMult", 1.0))
	tempo = maxf(0.1, num("SWIFT", "tempo", 1.0))


func has(id: String) -> bool: return defs.has(id)
func num(id: String, key: String, fallback: float) -> float: return float((defs.get(id, {}) as Dictionary).get(key, fallback))


## The enemy is about to act (it is not staggered): a new attack may hex again; Regenerating mends once, below its threshold.
func on_enemy_turn(fsm: BattleFSM) -> void:
	_hexed = false
	if not has("REGEN") or regen_used or fsm.enemy_hp <= 0: return
	if float(fsm.enemy_hp) >= float(fsm.enemy_max_hp) * num("REGEN", "below", 0.5): return
	regen_used = true
	var amount: int = mini(fsm.enemy_max_hp - fsm.enemy_hp, maxi(1, roundi(float(fsm.enemy_max_hp) * num("REGEN", "healPct", 0.3))))
	fsm.enemy_hp += amount
	var bus: Node = fsm._autoload("EventBus")
	bus.emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)
	bus.emit_signal("enemy_affix", "REGEN", amount)


## A damaging skill of the hero's about to land: Guarded cuts it until the first Break.
func guard(fsm: BattleFSM, skill: Dictionary) -> Dictionary:
	if not guard_up: return skill
	var cut: float = clampf(num("GUARD", "cut", 0.6), 0.0, 0.95)
	var out: Dictionary = skill.duplicate()
	out["damageMultiplier"] = float(skill.get("damageMultiplier", 1.0)) * (1.0 - cut)
	fsm._autoload("EventBus").emit_signal("enemy_affix", "GUARD", roundi(cut * 100.0))
	return out


## The Break gauge filled (CombatMech.stagger): the Guard is gone for the rest of the wave.
func on_break(fsm: BattleFSM) -> void:
	if not guard_up: return
	guard_up = false
	fsm._autoload("EventBus").emit_signal("enemy_affix", "GUARD_BROKEN", 0)


## One of its hits landed on the hero (`damage` after the hero's shields): Hexing's Bleed and drain, once an attack.
func on_hit_landed(fsm: BattleFSM, damage: int) -> void:
	if not has("HEX") or _hexed or damage <= 0 or fsm.player_hp <= 0: return
	_hexed = true
	var atk: float = float((fsm.enemy_data.get("baseStats", {}) as Dictionary).get("attack", 20)) * maxf(0.1, fsm.enemy_atk_scale)
	(fsm._statuses["player"] as Array).append({"type": "BLEED", "src": BLEED_SRC, "damagePerTurn": maxi(1, roundi(atk * num("HEX", "bleedAtk", 0.12))),
		"duration": int(num("HEX", "bleedTurns", 2))})
	var n: int = mini(int(num("HEX", "apDrain", 1)), fsm.player_ap)
	if n > 0: fsm._set_player_ap(fsm.player_ap - n)
	fsm._autoload("EventBus").emit_signal("enemy_affix", "HEX", n)
