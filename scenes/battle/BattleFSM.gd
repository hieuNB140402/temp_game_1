class_name BattleFSM
extends Node
## Decoupled 11-state Turn-Based + Real-Time Parry/Dodge combat FSM (Mixed Combo, Feints, Shields, Mutators, no QTE).

enum State {
	BATTLE_INIT, TURN_START, PLAYER_DECISION, PLAYER_ACTION,
	ENEMY_TELEGRAPH, ENEMY_HIT_RESOLVE, PLAYER_COUNTERATTACK,
	POST_ACTION_CHECK, REVIVE_PROMPT, BATTLE_VICTORY, BATTLE_DEFEAT,
}

const PLAYER_IMPACT_MS: int = 340
const PLAYER_ACTION_DURATION_MS: int = 850
const ENEMY_TELEGRAPH_HOLD_MS: int = 450
const COUNTER_IMPACT_MS: int = 260
const COUNTER_LEAD_MS: int = 300   # the parry beat (clash, freeze, slow-mo) plays before the counter starts; BattleHUD delays the dash by the same amount
const COUNTER_DURATION_MS: int = 750
const PARRY_BREAK_DAMAGE: int = 20
const PERFECT_PARRY_BREAK_DAMAGE: int = 32

@export var auto_process: bool = true
var current_state: State = State.BATTLE_INIT
var timing: TimingController = TimingController.new()
var hero_data: Dictionary = {}
var player_stats: Dictionary = {}
var stage_data: Dictionary = {}
var enemy_data: Dictionary = {}
var active_attack: Dictionary = {}
var waves: Array = []
var wave_index: int = 0
var player_hp: int = 1
var player_max_hp: int = 1
var player_ap: int = 3
var player_max_ap: int = 9
var enemy_hp: int = 1
var enemy_max_hp: int = 1
var enemy_break: int = 0
var enemy_max_break: int = 100
var enemy_shield: int = 0
var enemy_max_shield: int = 0
var enemy_phase: int = 1
var stage_mutator: String = "NONE"
var enemy_atk_scale: float = 1.0
var is_player_turn: bool = true
var hit_index: int = 0
var all_hits_parried: bool = true
var revive_used: bool = false
var force_crit_override: int = -1
var _active_skill: Dictionary = {}
var _state_elapsed_ms: int = 0
var _enemy_p2_ratio: float = 0.0
var _stunned: Dictionary = {"player": false, "enemy": false}
var _statuses: Dictionary = {"player": [], "enemy": []}
var _buffs: Array = []
var _flags: Dictionary = {"impactDone": false, "hitCue": false, "feintCue": false, "strikeCue": false, "anyParry": false, "reviveGrace": false, "committed": false}

func _process(delta: float) -> void:
	if auto_process: step_combat(int(round(delta * 1000.0)))

func change_state(next_state: State) -> void:
	current_state = next_state; _state_elapsed_ms = 0; _autoload("EventBus").emit_signal("battle_state_changed", int(next_state))

func start_battle(hero_id: String, chapter: int, stage: int) -> void:
	var st_data: Dictionary = _autoload("DataManager").call("get_stage", chapter, stage)
	_init_combat(hero_id, st_data, st_data.get("waves", []), str(st_data.get("mutator", "NONE")), -1, -1, {}, 1.0, false)

func start_expedition_node(hero_id: String, st_data: Dictionary, node_cfg: Dictionary, mut: String, carry_hp: int, carry_ap: int, bl_mods: Dictionary, contract_atk_mult: float = 1.0, used_revive: bool = false) -> void:
	_init_combat(hero_id, st_data, [node_cfg], mut, carry_hp, carry_ap, bl_mods, float(node_cfg.get("statScale", 1.0)) * maxf(0.1, contract_atk_mult), used_revive)

func _init_combat(hero_id: String, st_data: Dictionary, wave_list: Array, mut: String, carry_hp: int, carry_ap: int, bl_mods: Dictionary, atk_sc: float, used_revive: bool) -> void:
	change_state(State.BATTLE_INIT)
	var loaded: Dictionary = CombatFormula.load_hero_combat_stats(_autoload("DataManager"), _autoload("InventoryManager"), hero_id)
	hero_data = SkillEffects.hero_with_loadout(loaded["hero"], hero_id); player_stats = CombatFormula.apply_blessing_modifiers(loaded["stats"], bl_mods)
	stage_data = st_data; stage_mutator = mut; enemy_atk_scale = atk_sc
	player_max_hp = int(player_stats["maxHp"]); player_hp = player_max_hp if carry_hp < 0 else clampi(carry_hp, 1, player_max_hp)
	player_max_ap = int(player_stats["maxAp"]); player_ap = int(player_stats["startAp"]) if carry_ap < 0 else clampi(carry_ap, 0, player_max_ap)
	_stunned = {"player": false, "enemy": false}; _statuses = {"player": [], "enemy": []}; _buffs = []
	revive_used = used_revive; _flags["committed"] = false; waves = wave_list; wave_index = 0; _spawn_wave(0)
	_autoload("EventBus").emit_signal("unit_hp_changed", true, player_hp, player_max_hp)
	_autoload("EventBus").emit_signal("player_ap_changed", player_ap, player_max_ap)
	is_player_turn = true; _enter_turn_start()

func submit_player_action(skill_id: String) -> bool:
	if current_state != State.PLAYER_DECISION: return false
	if skill_id != str(hero_data.get("basicAttackId", "")) and not hero_data.get("skillIds", []).has(skill_id): return false
	var skill: Dictionary = _autoload("DataManager").call("get_skill", skill_id)
	var ap_cost: int = int(skill.get("apCost", 0))
	if skill.is_empty() or player_ap < ap_cost: return false
	_set_player_ap(player_ap - ap_cost + int(skill.get("apGain", 0)))
	_apply_cast_effects(skill); _active_skill = skill; _flags["impactDone"] = false; change_state(State.PLAYER_ACTION)
	_autoload("EventBus").emit_signal("player_action_started", str(skill.get("name", "")), false)
	return true

func get_active_skill() -> Dictionary: return _active_skill

func _apply_cast_effects(skill: Dictionary) -> void:
	var cost: int = SkillEffects.hp_cost(skill, player_hp)
	if cost > 0: player_hp -= cost; _autoload("EventBus").emit_signal("unit_hp_changed", true, player_hp, player_max_hp)
	SkillEffects.on_cast(skill, player_stats, _buffs, _statuses["player"])

func get_active_skill_anim() -> String: return str(_active_skill.get("anim", "strike"))

func submit_defense_tap(action: String) -> Dictionary:
	var hits: Array = active_attack.get("hits", [])
	if current_state != State.ENEMY_HIT_RESOLVE or hit_index >= hits.size(): return {"accepted": false}
	var hit: Dictionary = hits[hit_index]
	var res: Dictionary = timing.submit_defense_tap(action, hit, _state_elapsed_ms)
	var outcome: String = str(res.get("result", ""))
	if not bool(res.get("accepted", false)) or outcome == "MISS_WINDOW": return res
	var bus: Node = _autoload("EventBus")
	if outcome == "PERFECT_PARRY" or outcome == "PARRY":
		var is_perf: bool = (outcome == "PERFECT_PARRY")
		_flags["anyParry"] = true; var refl: Dictionary = SkillEffects.parry_reflect(_buffs)
		if not refl.is_empty(): (_statuses["enemy"] as Array).append(refl)
		_set_player_ap(player_ap + (2 if is_perf else 1) + int(player_stats.get("parryBonusAp", 0)))
		_damage_enemy_break(PERFECT_PARRY_BREAK_DAMAGE if is_perf else PARRY_BREAK_DAMAGE)
		if is_perf:
			_strip_enemy_shield(1)
			if stage_mutator == "POISON_MIASMA": (_statuses["player"] as Array).clear()
		var heal_pct: float = float(player_stats.get("parryHealPct", 0.0)) + (0.05 if (is_perf and stage_mutator == "POISON_MIASMA") else 0.0)
		if heal_pct > 0.0: _heal_player(maxi(1, roundi(float(player_max_hp) * heal_pct)))
		bus.emit_signal("defense_resolved", outcome, 0)
		# the parry feel (freeze, shake, zoom, flash, slow-mo) is ClashFx's job
	elif outcome == "PERFECT_DODGE" or outcome == "DODGE":
		if bool(hit.get("canParry", true)): all_hits_parried = false
		if outcome == "PERFECT_DODGE": _set_player_ap(player_ap + 1)
		bus.emit_signal("defense_resolved", outcome, 0)
	else: _apply_enemy_hit_to_player(hit)
	_advance_enemy_hit_or_finish()
	return res

func resolve_revive(accepted: bool) -> void:
	if current_state != State.REVIVE_PROMPT: return
	if not accepted: change_state(State.BATTLE_DEFEAT); return
	revive_used = true; _flags["reviveGrace"] = true; player_hp = maxi(1, roundi(float(player_max_hp) * 0.60))
	var em: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("ExpeditionManager")
	if em != null and bool(em.get("active_run")): em.set("second_wind_used", true)
	(_statuses["player"] as Array).clear(); is_player_turn = true
	_autoload("EventBus").emit_signal("unit_hp_changed", true, player_hp, player_max_hp)
	_enter_turn_start()

func commit_victory_rewards(double_loot: bool, bonus_loot: Dictionary = {}) -> Dictionary:
	if current_state != State.BATTLE_VICTORY or bool(_flags["committed"]): return {}
	_flags["committed"] = true
	return CombatFormula.commit_victory_to_save(_autoload("SaveManager"), stage_data, double_loot, bonus_loot, _autoload("InventoryManager"))

func step_combat(delta_ms: int) -> void:
	if delta_ms <= 0: return
	_state_elapsed_ms += delta_ms
	match current_state:
		State.PLAYER_ACTION: _step_action_timeline(_active_skill, PLAYER_IMPACT_MS + SkillEffects.timeline_extra_ms(_active_skill), PLAYER_ACTION_DURATION_MS + SkillEffects.timeline_extra_ms(_active_skill))
		State.ENEMY_TELEGRAPH:
			if _state_elapsed_ms >= ENEMY_TELEGRAPH_HOLD_MS: _begin_enemy_hit_resolve()
		State.ENEMY_HIT_RESOLVE: _process_enemy_hit_timeline()
		State.PLAYER_COUNTERATTACK: _step_action_timeline(_active_skill, COUNTER_IMPACT_MS + COUNTER_LEAD_MS, COUNTER_DURATION_MS + COUNTER_LEAD_MS)

func _enter_turn_start() -> void:
	change_state(State.TURN_START); _tick_active_statuses()
	if is_player_turn: SkillEffects.tick_buffs(player_stats, _buffs)
	if is_player_turn and stage_mutator == "POISON_MIASMA" and player_hp > 1 and not bool(_flags.get("reviveGrace", false)):
		player_hp = maxi(1, player_hp - maxi(1, roundi(float(player_max_hp) * 0.05)))
		_autoload("EventBus").emit_signal("unit_hp_changed", true, player_hp, player_max_hp)
	_flags["reviveGrace"] = false
	if player_hp <= 0 or enemy_hp <= 0: _enter_post_action_check(); return
	var key: String = "player" if is_player_turn else "enemy"
	if bool(_stunned[key]):
		_stunned[key] = false
		if not is_player_turn: enemy_break = 0; _autoload("EventBus").emit_signal("enemy_break_changed", 0, enemy_max_break)
		is_player_turn = not is_player_turn; _enter_turn_start(); return
	if is_player_turn:
		change_state(State.PLAYER_DECISION)
		_autoload("EventBus").emit_signal("enemy_intent_updated", str(active_attack.get("intentIcon", "SLASH")), active_attack.get("hits", []).size()); return
	hit_index = 0; all_hits_parried = true; _flags["anyParry"] = false
	_flags["hitCue"] = false; _flags["feintCue"] = false; _flags["strikeCue"] = false
	change_state(State.ENEMY_TELEGRAPH)

func _begin_enemy_hit_resolve() -> void:
	timing.begin_enemy_combo(int(player_stats["parryWindowMs"]), int(player_stats["dodgeWindowMs"]), 0); change_state(State.ENEMY_HIT_RESOLVE)

func _step_action_timeline(skill: Dictionary, impact_ms: int, duration_ms: int) -> void:
	if not bool(_flags["impactDone"]) and _state_elapsed_ms >= impact_ms:
		_flags["impactDone"] = true
		_resolve_skill_against_enemy(skill, int(skill.get("apGain", 0)) if current_state == State.PLAYER_COUNTERATTACK else 0)
	if _state_elapsed_ms >= duration_ms: _enter_post_action_check()

func _process_enemy_hit_timeline() -> void:
	var p: Dictionary = timing.poll_enemy_hit(active_attack.get("hits", []), hit_index, bool(_flags["hitCue"]), bool(_flags["strikeCue"]), _state_elapsed_ms, int(player_stats["parryWindowMs"]), int(player_stats["dodgeWindowMs"]), bool(_flags["feintCue"]))
	if bool(p["done"]): _enter_post_action_check(); return
	var bus: Node = _autoload("EventBus")
	if bool(p["fireCue"]): _flags["hitCue"] = true; bus.emit_signal("enemy_telegraph_cue", bool(p["canParry"]), int(p["timeToImpactMs"]))
	if bool(p.get("fireFeint", false)): _flags["feintCue"] = true; bus.emit_signal("enemy_feint_cue", int(p["timeToImpactMs"]))
	if bool(p["fireStrikeFrame"]): _flags["strikeCue"] = true; bus.emit_signal("enemy_strike_frame_started", bool(p["canParry"]), int(p["activeWindowMs"]))
	if bool(p["timedOut"]): _apply_enemy_hit_to_player(p["hit"]); _advance_enemy_hit_or_finish()

func _advance_enemy_hit_or_finish() -> void:
	if player_hp > 0 and hit_index + 1 < active_attack.get("hits", []).size():
		hit_index += 1; _flags["hitCue"] = false; _flags["feintCue"] = false; _flags["strikeCue"] = false; return
	if player_hp > 0 and all_hits_parried and bool(_flags["anyParry"]):
		_active_skill = _autoload("DataManager").call("get_skill", str(hero_data.get("counterAttackId", "")))
		_flags["impactDone"] = false; change_state(State.PLAYER_COUNTERATTACK)
		var bus: Node = _autoload("EventBus")
		bus.emit_signal("counterattack_triggered"); bus.emit_signal("player_action_started", str(_active_skill.get("name", "Counter")), true)
		return
	_enter_post_action_check()

func _enter_post_action_check() -> void:
	change_state(State.POST_ACTION_CHECK)
	if enemy_hp > 0 and enemy_break >= enemy_max_break: _stunned["enemy"] = true
	if enemy_hp <= 0:
		if wave_index + 1 < waves.size(): wave_index += 1; _spawn_wave(wave_index); is_player_turn = true; _enter_turn_start()
		else: change_state(State.BATTLE_VICTORY)
		return
	if player_hp <= 0: change_state(State.REVIVE_PROMPT if not revive_used else State.BATTLE_DEFEAT); return
	is_player_turn = not is_player_turn
	if is_player_turn: active_attack = CombatFormula.roll_weighted_attack(enemy_data.get("attacks", []), enemy_phase)
	_enter_turn_start()

func _resolve_skill_against_enemy(skill_in: Dictionary, extra_ap: int) -> void:
	if bool(skill_in.get("selfOnly", false)): _autoload("EventBus").emit_signal("player_action_impact", str(skill_in.get("name", "")), 0, false); _autoload("EventBus").emit_signal("skill_vfx_requested", str(skill_in.get("vfxId", "")), false); return
	var skill: Dictionary = SkillEffects.prepare(skill_in, player_hp, player_max_hp, enemy_hp, enemy_max_hp)
	var res: Dictionary = CombatFormula.resolve_skill_hit(player_stats, skill, enemy_data, enemy_hp, enemy_max_hp, enemy_phase, bool(_stunned["enemy"]), force_crit_override, enemy_shield, _enemy_p2_ratio)
	enemy_hp = int(res["hp"]); enemy_phase = int(res["phase"])
	if current_state == State.PLAYER_COUNTERATTACK: _strip_enemy_shield(1)
	if bool(res["phaseChanged"]):
		active_attack = CombatFormula.roll_weighted_attack(enemy_data.get("attacks", []), enemy_phase)
		if enemy_phase == 2 and enemy_max_shield > 0:
			enemy_shield = enemy_max_shield; _autoload("EventBus").emit_signal("enemy_shield_changed", enemy_shield, enemy_max_shield)
	if extra_ap > 0: _set_player_ap(player_ap + extra_ap)
	_damage_enemy_break(int(skill.get("breakDamage", 0)))
	for st: Variant in skill.get("statusEffects", []):
		if typeof(st) == TYPE_DICTIONARY: (_statuses["enemy"] as Array).append(st.duplicate())
	var bus: Node = _autoload("EventBus")
	bus.emit_signal("player_action_impact", str(skill.get("name", "")), int(res["damage"]), bool(res["isCrit"]))
	var steal_ratio: float = float(skill.get("lifestealRatio", 0.0)) + float(player_stats.get("lifestealBonus", 0.0))
	if steal_ratio > 0.0 and int(res["damage"]) > 0: _heal_player(maxi(1, roundi(float(res["damage"]) * steal_ratio)))
	var vfx_id: String = str(skill.get("vfxId", ""))
	if not vfx_id.is_empty(): bus.emit_signal("skill_vfx_requested", vfx_id, true)
	var det_type: String = str(skill.get("detonateStatus", ""))
	if not det_type.is_empty() and enemy_hp > 0:
		var det: Dictionary = CombatFormula.consume_status_burst(_statuses["enemy"], det_type, float(skill.get("detonateMult", 1.5)))
		_statuses["enemy"] = det["remaining"]
		if int(det["burst"]) > 0:
			enemy_hp = maxi(0, enemy_hp - int(det["burst"])); _damage_enemy_break(25)
			bus.emit_signal("status_detonated", det_type, int(det["burst"]))
	if bool(res["isCrit"]): bus.emit_signal("hit_stop_requested", 0.05, 0.05); bus.emit_signal("camera_shake_requested", 10.0, 0.12)
	bus.emit_signal("unit_hp_changed", false, enemy_hp, enemy_max_hp)

func _apply_enemy_hit_to_player(hit: Dictionary) -> void:
	all_hits_parried = false
	var res: Dictionary = CombatFormula.resolve_enemy_hit(enemy_data, hit, player_stats, player_hp, enemy_atk_scale)
	player_hp = int(res["hp"])
	if not (res["status"] as Dictionary).is_empty(): (_statuses["player"] as Array).append(res["status"])
	var bus: Node = _autoload("EventBus")
	bus.emit_signal("unit_hp_changed", true, player_hp, player_max_hp)
	bus.emit_signal("defense_resolved", "HIT", int(res["damage"])); bus.emit_signal("camera_shake_requested", 6.0, 0.12)

func _spawn_wave(idx: int) -> void:
	var rw: Variant = waves[idx] if idx < waves.size() else ""
	var is_dict: bool = (typeof(rw) == TYPE_DICTIONARY)
	enemy_data = _autoload("DataManager").call("get_enemy", str((rw as Dictionary).get("enemyId", "")) if is_dict else str(rw))
	var scale: float = float((rw as Dictionary).get("statScale", 1.0)) if is_dict else 1.0
	var ov_sh: int = int((rw as Dictionary).get("shieldLayers", -1)) if is_dict else -1
	var is_boss: bool = (str((rw as Dictionary).get("role", "")) == "BOSS") if is_dict else (str(enemy_data.get("tier", "")) == "BOSS")
	var w: Dictionary = CombatFormula.build_enemy_wave(enemy_data, scale, ov_sh, is_boss)
	enemy_max_hp = int(w["maxHp"]); enemy_hp = int(w["hp"]); enemy_max_break = int(w["maxBreak"])
	enemy_max_shield = int(w["shieldLayers"]); enemy_shield = enemy_max_shield; _enemy_p2_ratio = float(w["p2Ratio"])
	enemy_break = 0; enemy_phase = 1; _stunned["enemy"] = false
	(_statuses["enemy"] as Array).clear(); active_attack = w["attack"]
	var bus: Node = _autoload("EventBus")
	bus.emit_signal("unit_hp_changed", false, enemy_hp, enemy_max_hp)
	bus.emit_signal("enemy_break_changed", 0, enemy_max_break); bus.emit_signal("enemy_shield_changed", enemy_shield, enemy_max_shield)

func _tick_active_statuses() -> void:
	var key: String = "player" if is_player_turn else "enemy"
	var list: Array[Dictionary] = []
	for item: Variant in _statuses[key]: list.append(item)
	var tick: Dictionary = CombatFormula.tick_status_list(list)
	_statuses[key] = tick["remaining"]
	if is_player_turn: player_hp = maxi(0, player_hp - int(tick["dot"]))
	else: enemy_hp = maxi(0, enemy_hp - int(tick["dot"]))
	_autoload("EventBus").emit_signal("unit_hp_changed", is_player_turn, player_hp if is_player_turn else enemy_hp, player_max_hp if is_player_turn else enemy_max_hp)

func _heal_player(amount: int) -> void:
	if amount <= 0 or player_hp <= 0: return
	player_hp = mini(player_max_hp, player_hp + amount); var bus: Node = _autoload("EventBus")
	bus.emit_signal("unit_hp_changed", true, player_hp, player_max_hp); bus.emit_signal("unit_healed", true, amount)

func _strip_enemy_shield(layers: int) -> void:
	if layers <= 0 or enemy_shield <= 0: return
	enemy_shield = maxi(0, enemy_shield - layers); _autoload("EventBus").emit_signal("enemy_shield_changed", enemy_shield, enemy_max_shield)

func _set_player_ap(val: int) -> void:
	player_ap = clampi(val, 0, player_max_ap); _autoload("EventBus").emit_signal("player_ap_changed", player_ap, player_max_ap)

func _damage_enemy_break(amount: int) -> void:
	var res: Dictionary = CombatFormula.apply_break_damage(enemy_break, enemy_max_break, amount, float(player_stats["breakDamageMult"])); enemy_break = int(res["break"])
	if bool(res["broken"]): _stunned["enemy"] = true; _strip_enemy_shield(enemy_shield)
	_autoload("EventBus").emit_signal("enemy_break_changed", enemy_break, enemy_max_break)

func _autoload(node_name: String) -> Node: return (Engine.get_main_loop() as SceneTree).root.get_node(node_name)
