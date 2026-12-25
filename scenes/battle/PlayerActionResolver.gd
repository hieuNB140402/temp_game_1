class_name PlayerActionResolver
extends RefCounted
## The hero's side of a turn, moved out of BattleFSM to keep it small: a skill landing on the enemy (`resolve`, the blows themselves are HitChain's) and a parry landing on the hero (`on_parry`).
## It reads and writes the FSM's combat state directly and, for a hero with a mechanic (KarmaCombat), shapes the skill and applies the mechanic's after-effects.

## What a mechanic needs to know about the fight right now.
static func ctx(fsm: BattleFSM) -> Dictionary:
	var out: Dictionary = {"hp_ratio": float(fsm.player_hp) / float(maxi(1, fsm.player_max_hp)), "debuff": not (fsm._statuses["player"] as Array).is_empty(), "enemy_ratio": float(fsm.enemy_hp) / float(maxi(1, fsm.enemy_max_hp)), "killed": false}
	if fsm.karma != null: out.merge({"stacks": fsm.karma.stacks, "stance": fsm.karma.stance_name(), "counter_last": fsm.karma.counter_last})
	return out


static func on_parry(fsm: BattleFSM, outcome: String) -> void:
	var is_perf: bool = outcome == "PERFECT_PARRY"
	fsm._flags["anyParry"] = true
	var refl: Dictionary = SkillEffects.parry_reflect(fsm._buffs)
	if not refl.is_empty(): (fsm._statuses["enemy"] as Array).append(refl)
	var k: KarmaCombat = fsm.karma
	fsm._set_player_ap(fsm.player_ap + RunRules.parry_ap(fsm, is_perf) + (k.parry_ap_bonus() if k != null else 0))   # Frozen Soul changes it
	fsm._damage_enemy_break(BattleFSM.PERFECT_PARRY_BREAK_DAMAGE if is_perf else BattleFSM.PARRY_BREAK_DAMAGE)
	if is_perf: fsm._strip_enemy_shield(1)
	fsm.relics.on_parry(fsm, is_perf)   # Broken Bell, Branding Iron
	fsm.run_fx.fire("parry", fsm, {"perfect": is_perf})   # Blessings (heal, AP) and mutators (Poison Miasma: a perfect parry cleanses and heals)
	if k != null:
		var reflected: int = k.on_parry(fsm)
		if reflected > 0:
			fsm.enemy_hp = maxi(0, fsm.enemy_hp - reflected)
			fsm._autoload("EventBus").emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)
	fsm._autoload("EventBus").emit_signal("defense_resolved", outcome, 0)   # the parry feel (freeze, shake, zoom, flash, slow-mo) is ClashFx's job


## The whole skill at once, every blow of it (tests, sims without a clock). In a fight BattleFSM steps the same HitChain on the clip's clock.
static func resolve(fsm: BattleFSM, skill_in: Dictionary, extra_ap: int) -> void:
	HitChain.new(fsm, skill_in, extra_ap).run_all()


## The mechanic's after-effects of an action; returns the extra (blast) damage already taken off the enemy.
static func _after(fsm: BattleFSM, k: KarmaCombat, skill: Dictionary, plan: Dictionary, c: Dictionary, is_counter: bool, damaged: bool) -> int:
	var out: Dictionary = k.finish(fsm, skill, plan, is_counter, damaged)
	if int(out["extra_damage"]) > 0:
		fsm.enemy_hp = maxi(0, fsm.enemy_hp - int(out["extra_damage"]))
		fsm._autoload("EventBus").emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)
	if int(out["heal"]) > 0: fsm._heal_player(int(out["heal"]))
	if bool(out["cleanse"]): (fsm._statuses["player"] as Array).clear()
	var killed_ctx: Dictionary = c.duplicate()
	killed_ctx["killed"] = fsm.enemy_hp <= 0
	k.settle(fsm, k.plan(skill, killed_ctx, true))
	return int(out["extra_damage"])
