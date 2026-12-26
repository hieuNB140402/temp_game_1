class_name RunCarry
extends RefCounted
## What the hero takes from one expedition node to the next: HP, AP, statuses (burn, bleed...) and self buffs with the turns
## they have left, a stun, for the Hellfire Samurai the stance, fire shield, A Tu La turns and Quỷ Thần Nhập Thể, and for
## Valeria Veyr the Corrupted form with the damage it has gathered.
## What sits on the enemy (Nghiệp Hỏa, Dấu Ấn, Vỡ Giáp) dies with that enemy. ExpeditionManager keeps the dictionary between
## nodes and drops it on a new run or a defeat.

const KARMA_KEYS: Array[String] = ["shield", "shield_turns", "realm_turns", "body_turns"]


static func capture(fsm: BattleFSM) -> Dictionary:
	var out: Dictionary = {
		"hp": fsm.player_hp,
		"ap": fsm.player_ap,
		"statuses": (fsm._statuses["player"] as Array).duplicate(true),
		"buffs": fsm._buffs.duplicate(true),
		"stunned": bool(fsm._stunned["player"]),
		"chain": fsm.mech.chain,
	}
	if fsm.karma != null:
		var kc: Dictionary = {"stance": int(fsm.karma.stance)}
		for key: String in KARMA_KEYS:
			kc[key] = int(fsm.karma.get(key))
		kc["body_k"] = fsm.karma.body_k
		out["karma"] = kc
	if fsm.mech.hero is CrimsonCombat: out["crimson"] = (fsm.mech.hero as CrimsonCombat).carried()
	return out


## Puts a captured state back on a freshly started fight (after the stats are built and the enemy spawned, before the first turn).
static func restore(fsm: BattleFSM, carry: Dictionary) -> void:
	if carry.is_empty():
		return
	for st: Variant in carry.get("statuses", []) as Array:
		(fsm._statuses["player"] as Array).append((st as Dictionary).duplicate(true))
	for b: Variant in carry.get("buffs", []) as Array:
		var buff: Dictionary = (b as Dictionary).duplicate(true)   # the buff's stat change is put back on the new stats
		fsm.player_stats["attack"] = int(fsm.player_stats["attack"]) + int(buff.get("atkDelta", 0))
		fsm.player_stats["parryWindowMs"] = int(fsm.player_stats["parryWindowMs"]) + int(buff.get("parryDelta", 0))
		fsm._buffs.append(buff)
	fsm._stunned["player"] = bool(carry.get("stunned", false))
	fsm.mech.chain = int(carry.get("chain", 0))
	if fsm.mech.hero is CrimsonCombat: (fsm.mech.hero as CrimsonCombat).carry_on(fsm, carry.get("crimson", {}) as Dictionary)
	var kc: Dictionary = carry.get("karma", {}) as Dictionary
	if fsm.karma != null and not kc.is_empty():
		fsm.karma.stance = clampi(int(kc.get("stance", 0)), 0, KarmaCombat.NAMES.size() - 1) as KarmaCombat.Stance
		for key: String in KARMA_KEYS:
			fsm.karma.set(key, int(kc.get(key, 0)))
		fsm.karma.body_k = float(kc.get("body_k", 1.0))
		fsm.karma.notify(true)   # `reset`: the HUD and aura show it, the stance sound does not replay
