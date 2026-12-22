class_name PlayerActionResolver
extends RefCounted
## The hero's side of a turn, moved out of BattleFSM to keep it small: a skill landing on the enemy (`resolve`) and a parry landing on the hero (`on_parry`).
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


static func resolve(fsm: BattleFSM, skill_in: Dictionary, extra_ap: int) -> void:
	var bus: Node = fsm._autoload("EventBus")
	var k: KarmaCombat = fsm.karma
	var is_counter: bool = fsm.current_state == BattleFSM.State.PLAYER_COUNTERATTACK
	var c: Dictionary = ctx(fsm)
	var plan: Dictionary = k.plan(skill_in, c) if k != null else {}
	if bool(skill_in.get("selfOnly", false)):
		if k != null: _after(fsm, k, skill_in, plan, c, is_counter, false)
		fsm.mech.after_skill(fsm, skill_in)   # Althea's own wards
		bus.emit_signal("player_action_impact", str(skill_in.get("name", "")), 0, false); bus.emit_signal("skill_vfx_requested", str(skill_in.get("vfxId", "")), false); return
	var skill: Dictionary = SkillEffects.prepare(skill_in, fsm.player_hp, fsm.player_max_hp, fsm.enemy_hp, fsm.enemy_max_hp)
	var damaging: bool = not bool(skill_in.get("noDamage", false))
	if k != null: skill = k.shape_skill(skill, plan, c)
	if damaging: skill = RunRules.shape_skill(fsm, fsm.affixes.guard(fsm, fsm.passives.guard(fsm, fsm.mech.boost(fsm.relics.shape(fsm, skill, is_counter)))), fsm.skill_cost(skill_in))   # Survival's Guarded; Blood Sacrifice   # a Perfect Chain milestone: this hit is stronger; Spined Carapace: a leap is not
	var res: Dictionary = {"damage": 0, "isCrit": false, "hp": fsm.enemy_hp, "phase": fsm.enemy_phase, "phaseChanged": false}
	if damaging:
		var shield_layers: int = 0 if bool(plan.get("ignoreShield", false)) else fsm.enemy_shield
		res = CombatFormula.resolve_skill_hit(fsm.player_stats, skill, fsm.enemy_data, fsm.enemy_hp, fsm.enemy_max_hp, fsm.enemy_phase, bool(fsm._stunned["enemy"]), 1 if bool(plan.get("forceCrit", false)) else fsm.force_crit_override, shield_layers, fsm._enemy_p2_ratio)
		res = VeyrathFrenzy.absorb(fsm, res)   # Lá Chắn Hồn Cốt takes the hit before HP
	fsm.enemy_hp = int(res["hp"]); fsm.enemy_phase = int(res["phase"])
	if bool(skill_in.get("execution", false)): fsm.mech.finish_execution(fsm)   # EXECUTE: an enemy left low dies outright
	if is_counter: fsm._strip_enemy_shield(1)
	if bool(res["phaseChanged"]):
		fsm.moves.on_phase_change(fsm)   # a phase opener (Malvok's Roar) or a new roll
		if fsm.enemy_phase == 2 and fsm.enemy_max_shield > 0:
			fsm.enemy_shield = k.shield_refresh(fsm.enemy_max_shield) if k != null else fsm.enemy_max_shield; bus.emit_signal("enemy_shield_changed", fsm.enemy_shield, fsm.enemy_max_shield)
	if extra_ap > 0: fsm._set_player_ap(fsm.player_ap + extra_ap)
	fsm._damage_enemy_break(int(skill.get("breakDamage", 0)))
	for st: Variant in skill.get("statusEffects", []):
		if typeof(st) == TYPE_DICTIONARY: (fsm._statuses["enemy"] as Array).append(st.duplicate())
	if damaging: fsm.relics.on_hit(fsm, skill_in)   # Serrated Tsuba: the basic attack makes the enemy Bleed
	fsm.mech.after_skill(fsm, skill_in)   # Aldric: what the skill's "bastion" block puts on
	var extra: int = _after(fsm, k, skill_in, plan, c, is_counter, damaging) if k != null else 0
	bus.emit_signal("player_action_impact", str(skill.get("name", "")), int(res["damage"]) + extra, bool(res["isCrit"]))
	var steal_ratio: float = float(skill.get("lifestealRatio", 0.0)) + float(fsm.player_stats.get("lifestealBonus", 0.0))
	if steal_ratio > 0.0 and int(res["damage"]) > 0: fsm._heal_player(maxi(1, roundi(float(res["damage"]) * steal_ratio)))
	var vfx_id: String = str(skill.get("vfxId", ""))
	if not vfx_id.is_empty(): bus.emit_signal("skill_vfx_requested", vfx_id, true)
	var det_type: String = str(skill.get("detonateStatus", ""))
	if not det_type.is_empty() and fsm.enemy_hp > 0:
		var det: Dictionary = CombatFormula.consume_status_burst(fsm._statuses["enemy"], det_type, float(skill.get("detonateMult", 1.5)))
		fsm._statuses["enemy"] = det["remaining"]
		if int(det["burst"]) > 0:
			fsm.enemy_hp = maxi(0, fsm.enemy_hp - int(det["burst"])); fsm._damage_enemy_break(25)
			bus.emit_signal("status_detonated", det_type, int(det["burst"]))
	if bool(res["isCrit"]): bus.emit_signal("hit_stop_requested", 0.05, 0.05); bus.emit_signal("camera_shake_requested", 10.0, 0.12)
	bus.emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)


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
