class_name BattleFSM
extends Node
## Decoupled 11-state Turn-Based + Real-Time Parry/Dodge combat FSM (Mixed Combo, Feints, Shields, Mutators, no QTE).

enum State {
	BATTLE_INIT, TURN_START, PLAYER_DECISION, PLAYER_ACTION, ENEMY_TELEGRAPH, ENEMY_HIT_RESOLVE, PLAYER_COUNTERATTACK, POST_ACTION_CHECK, REVIVE_PROMPT, BATTLE_VICTORY, BATTLE_DEFEAT,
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
var enemy_hp_floor: int = 0   # 1 in practice: whatever hits it, the enemy never dies (PracticeCoach)
var enemy_hp: int = 1:
	set(value): enemy_hp = maxi(enemy_hp_floor, value)
var enemy_max_hp: int = 1
var enemy_break: int = 0
var enemy_max_break: int = 100
var enemy_shield: int = 0
var enemy_max_shield: int = 0
var enemy_phase: int = 1
var stage_mutator: String = "NONE"
var run_fx: RunEffects = RunEffects.new()   # Blessings, contract and mutator of this fight (stat bonuses and event triggers)
var enemy_atk_scale: float = 1.0
var is_player_turn: bool = true
var hit_index: int = 0
var all_hits_parried: bool = true
var revive_used: bool = false
var force_crit_override: int = -1
var _active_skill: Dictionary = {}
var _state_elapsed_ms: int = 0
var _ms_carry: float = 0.0
var _enemy_p2_ratio: float = 0.0
var _stunned: Dictionary = {"player": false, "enemy": false}
var _statuses: Dictionary = {"player": [], "enemy": []}
var karma: KarmaCombat = null   # hero mechanic (Vô Vỏ Chi Kiếm) when the hero data has one
var mech: CombatMech = CombatMech.new()   # Stagger and Execution, Perfect Chain, fog cues, status interactions (data/mechanics.json)
var moves: EnemyMoves = EnemyMoves.new()   # the enemy's attack choice, phase openers, Frenzy and reactions (data/enemies.json)
var passives: EnemyPassives = EnemyPassives.new()   # the enemy's passives: Serrated Rust, Spined Carapace (data/enemies.json)
var affixes: EnemyAffixes = EnemyAffixes.new()   # Survival Arena: the enemy's affixes (none elsewhere)
var relics: RelicEffects = RelicEffects.new()   # the hero's equipped Relics: stat bonuses through run_fx, battle hooks (data/relics.json)
var toll := StageToll.new(); var _buffs: Array = []; var _chain: HitChain   # the hero's action as it lands
var _flags: Dictionary = {"impactDone": false, "hitCue": false, "feintCue": false, "strikeCue": false, "anyParry": false, "reviveGrace": false, "committed": false}

func _process(delta: float) -> void:
	if not auto_process: return
	_ms_carry += delta * 1000.0   # the rest of a millisecond is kept: rounding each frame ran 2% fast at 60 Hz and 4% slow at 120 Hz, away from the clips
	var ms: int = int(_ms_carry + 0.0001); _ms_carry -= float(ms)
	step_combat(ms)

func change_state(next_state: State) -> void:
	current_state = next_state; _state_elapsed_ms = 0; _autoload("EventBus").emit_signal("battle_state_changed", int(next_state))

func start_battle(hero_id: String, chapter: int, stage: int) -> void:
	var st_data: Dictionary = _autoload("DataManager").call("get_stage", chapter, stage)
	_init_combat(hero_id, st_data, st_data.get("waves", []), RunEffects.build([], {}, str(st_data.get("mutator", "NONE"))), {}, 1.0, false)

## One expedition node. `carry` is RunCarry.capture of the last node (empty on the first): HP, AP, statuses, buffs, stance...
func start_expedition_node(hero_id: String, st_data: Dictionary, node_cfg: Dictionary, fx: RunEffects, carry: Dictionary = {}, used_revive: bool = false) -> void:
	_init_combat(hero_id, st_data, [node_cfg], fx, carry, float(node_cfg.get("atkScale", node_cfg.get("statScale", 1.0))) * maxf(0.1, fx.enemy_atk_mult()), used_revive)

func _init_combat(hero_id: String, st_data: Dictionary, wave_list: Array, fx: RunEffects, carry: Dictionary, atk_sc: float, used_revive: bool) -> void:
	toll.clear(); change_state(State.BATTLE_INIT)
	var loaded: Dictionary = CombatFormula.load_hero_combat_stats(_autoload("DataManager"), _autoload("InventoryManager"), hero_id)
	relics = RelicEffects.attach(fx)   # before fx.mods(): the Relics' bonuses count in the stats
	hero_data = SkillEffects.hero_with_loadout(loaded["hero"], hero_id); player_stats = CombatFormula.apply_blessing_modifiers(loaded["stats"], fx.mods())
	stage_data = st_data; run_fx = fx; stage_mutator = fx.mutator; enemy_atk_scale = atk_sc
	player_max_hp = int(player_stats["maxHp"]); player_hp = player_max_hp if int(carry.get("hp", -1)) < 0 else clampi(int(carry["hp"]), 1, player_max_hp)
	player_max_ap = int(player_stats["maxAp"]); player_ap = int(player_stats["startAp"]) if int(carry.get("ap", -1)) < 0 else clampi(int(carry["ap"]), 0, player_max_ap)
	_stunned = {"player": false, "enemy": false}; _statuses = {"player": [], "enemy": []}; _buffs = []; karma = KarmaCombat.create(hero_data); mech = CombatMech.new()
	revive_used = used_revive; _flags["committed"] = false; waves = wave_list; wave_index = 0; _spawn_wave(0); RunCarry.restore(self, carry)
	_autoload("EventBus").emit_signal("unit_hp_changed", true, player_hp, player_max_hp)
	_autoload("EventBus").emit_signal("player_ap_changed", player_ap, player_max_ap)
	is_player_turn = not bool(enemy_data.get("trap", false)); _enter_turn_start()   # a trap gauntlet (Treasure Hunt) springs first

func submit_player_action(skill_id: String) -> bool:
	if current_state != State.PLAYER_DECISION: return false
	if skill_id != str(hero_data.get("basicAttackId", "")) and not hero_data.get("skillIds", []).has(skill_id): return false
	var skill: Dictionary = SkillLevels.of(str(hero_data.get("id", "")), skill_id)
	var ap_cost: int = skill_cost(skill)
	if skill.is_empty() or player_ap < ap_cost or RunRules.skill_locked(self, skill): return false
	_set_player_ap(player_ap - ap_cost + RunRules.skill_ap_gain(self, int(skill.get("apGain", 0))) + (karma.ap_gain_bonus(skill) if karma != null else 0))
	var blood: int = RunRules.skill_hp_cost(self, ap_cost)   # Blood Sacrifice
	if blood > 0: player_hp -= blood; _autoload("EventBus").emit_signal("unit_hp_changed", true, player_hp, player_max_hp)
	_apply_cast_effects(skill); relics.gear.on_cast(self, ap_cost); _active_skill = skill; _flags["impactDone"] = false; moves.on_hero_skill(self, skill); change_state(State.PLAYER_ACTION)
	_autoload("EventBus").emit_signal("player_action_started", str(skill.get("name", "")), false)
	return true

## "Skip turn": no action and no AP; the turn passes to the enemy (an extra action from Nghiệp Hỏa Ấn is given up with it).
func skip_turn() -> bool:
	if current_state != State.PLAYER_DECISION: return false
	if karma != null: karma.extra_ready = false
	_autoload("EventBus").emit_signal("player_turn_skipped"); _enter_post_action_check()
	return true

## AP a skill costs right now (a hero mechanic can change it: Phệ Hỏa Hồi Nguyên in Hỏa Ngục, Nghịch Lân after a Counterattack).
func skill_cost(skill: Dictionary) -> int: return int(skill.get("apCost", 0)) if karma == null else karma.cost(skill, PlayerActionResolver.ctx(self))

func get_active_skill() -> Dictionary: return _active_skill

func _apply_cast_effects(skill: Dictionary) -> void:
	var cost: int = SkillEffects.hp_cost(skill, player_hp)
	if cost > 0: player_hp -= cost; _autoload("EventBus").emit_signal("unit_hp_changed", true, player_hp, player_max_hp)
	SkillEffects.on_cast(skill, player_stats, _buffs, _statuses["player"])

func get_active_skill_anim() -> String: return str(_active_skill.get("anim", "strike"))

func submit_defense_tap(action: String) -> Dictionary:
	var hits: Array = active_attack.get("hits", [])
	if current_state != State.ENEMY_HIT_RESOLVE or hit_index >= hits.size() or not RunRules.defense_allowed(self, action): return {"accepted": false}
	var hit: Dictionary = hits[hit_index]
	var res: Dictionary = timing.submit_defense_tap(action, hit, _state_elapsed_ms, int((hits[hit_index + 1] as Dictionary).get("impactTimeMs", -1)) if hit_index + 1 < hits.size() else -1, int((hits[hit_index - 1] as Dictionary).get("impactTimeMs", -1)) if hit_index > 0 else -1)
	var outcome: String = RunRules.strict(self, res); mech.on_defense(self, outcome); relics.gear.on_defense(self, outcome)   # the Perfect Chain; Boss Rush's Perfect makes a plain parry or dodge a hit
	if not bool(res.get("accepted", false)) or outcome == "MISS_WINDOW": return res
	var bus: Node = _autoload("EventBus")
	if outcome == "PERFECT_PARRY" or outcome == "PARRY":
		PlayerActionResolver.on_parry(self, outcome)
	elif outcome == "PERFECT_DODGE" or outcome == "DODGE":
		if bool(hit.get("canParry", true)) and not (hit.has("graveDodge") and hit_index == hits.size() - 1): all_hits_parried = false   # leaping over the last blow keeps the counter: he strikes from the air (AirCounter)
		if outcome == "PERFECT_DODGE": _set_player_ap(player_ap + 1); relics.on_dodge(self); VeyrathSoulEye.on_perfect_dodge(self, hit)   # the soul chain dodged: the combo ends
		bus.emit_signal("defense_resolved", outcome, 0)
	else: _apply_enemy_hit_to_player(hit)
	_advance_enemy_hit_or_finish()
	return res

func revive_hp() -> int: return clampi(roundi(float(player_max_hp) * 0.60), 1, mech.heal_room(self))   # Valeria in her Corrupted form: her ceiling
func resolve_revive(accepted: bool) -> void:
	if current_state != State.REVIVE_PROMPT: return
	if not accepted: change_state(State.BATTLE_DEFEAT); return
	revive_used = true; _flags["reviveGrace"] = true; player_hp = revive_hp()
	var em: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("ExpeditionManager")
	if em != null and bool(em.get("active_run")): em.set("second_wind_used", true)
	(_statuses["player"] as Array).clear(); is_player_turn = true; _autoload("EventBus").emit_signal("unit_hp_changed", true, player_hp, player_max_hp)
	_enter_turn_start()

func commit_victory_rewards(double_loot: bool, bonus_loot: Dictionary = {}, drops: Variant = null) -> Dictionary:
	if current_state != State.BATTLE_VICTORY or bool(_flags["committed"]): return {}
	_flags["committed"] = true
	return CombatFormula.commit_victory_to_save(_autoload("SaveManager"), stage_data, double_loot, mech.victory_loot(self, bonus_loot), _autoload("InventoryManager"), drops)

func step_combat(delta_ms: int) -> void:
	if delta_ms <= 0: return
	_state_elapsed_ms += delta_ms
	match current_state:
		State.PLAYER_ACTION: _step_action_timeline(_active_skill, SkillEffects.land_ms(_active_skill, PLAYER_IMPACT_MS), PLAYER_ACTION_DURATION_MS + SkillEffects.timeline_extra_ms(_active_skill) + int(_active_skill.get("tailMs", 0)))
		State.TURN_START: toll.step(self); moves.rest_over(self)
		State.ENEMY_TELEGRAPH:
			if _state_elapsed_ms >= moves.hold_ms(self): _begin_enemy_hit_resolve()
		State.ENEMY_HIT_RESOLVE: _process_enemy_hit_timeline()
		State.PLAYER_COUNTERATTACK: _step_action_timeline(_active_skill, COUNTER_IMPACT_MS + COUNTER_LEAD_MS, COUNTER_DURATION_MS + COUNTER_LEAD_MS)

func _enter_turn_start() -> void:
	_flags["rest"] = false; change_state(State.TURN_START); _tick_active_statuses()
	if not is_player_turn or not toll.holds(): _turn_effects()   # what the enemy left on him takes its share first, each seen by itself

func _turn_effects() -> void:
	if karma != null: karma.on_turn_start(is_player_turn)
	relics.on_turn_start(is_player_turn); relics.gear.on_turn_start(self, is_player_turn)
	if is_player_turn: SkillEffects.tick_buffs(player_stats, _buffs); mech.on_player_turn(self)
	if not bool(_flags.get("reviveGrace", false)): run_fx.fire("turn_start", self, {"player": is_player_turn})   # the turn right after a revive is spared
	_flags["reviveGrace"] = false
	if player_hp <= 0 or enemy_hp <= 0: _enter_post_action_check()
	elif not is_player_turn or not toll.begins(): open_turn()

## The turn itself, once the place has taken its toll (StageToll).
func open_turn() -> void:
	if bool(_stunned["enemy"]) and not is_player_turn: is_player_turn = true; _enter_turn_start(); return   # a staggered enemy loses its turn; it gets up when the hero's next turn ends (CombatMech)
	if bool(_stunned["player"]) and is_player_turn: _stunned["player"] = false; is_player_turn = false; _enter_turn_start(); return
	if is_player_turn:
		if mech.hero != null and mech.hero.turn_scene(self): return   # Valeria changes by herself, then acts
		change_state(State.PLAYER_DECISION)
		_autoload("EventBus").emit_signal("enemy_intent_updated", str(active_attack.get("intentIcon", "SLASH")), active_attack.get("hits", []).size()); return
	hit_index = 0; all_hits_parried = true; _flags["anyParry"] = false; _flags["hitCue"] = false; _flags["feintCue"] = false; _flags["strikeCue"] = false; _flags["rest"] = true   # a short rest after the hero's turn, then EnemyMoves.rest_over starts the attack

func _begin_enemy_hit_resolve() -> void:
	var over: int = maxi(0, _state_elapsed_ms - moves.hold_ms(self))   # the last frame ran past the hold: the hits keep the clips' clock
	timing.begin_enemy_combo(int(player_stats["parryWindowMs"]), int(player_stats["dodgeWindowMs"]), 0); change_state(State.ENEMY_HIT_RESOLVE); _state_elapsed_ms = over

func _step_action_timeline(skill: Dictionary, impact_ms: int, duration_ms: int) -> void:
	if not bool(_flags["impactDone"]):   # a new action: its blows land one by one (HitChain)
		_flags["impactDone"] = true; _chain = HitChain.new(self, skill, int(skill.get("apGain", 0)) if current_state == State.PLAYER_COUNTERATTACK else 0, impact_ms)
	if _chain.step(_state_elapsed_ms, impact_ms) and _state_elapsed_ms >= maxi(duration_ms, _chain.last_ms() + (HitChain.TAIL_MS if _chain.count > 1 else 0)): _enter_post_action_check()

func _process_enemy_hit_timeline() -> void:
	var p: Dictionary = timing.poll_enemy_hit(mech.cue_hits(active_attack), hit_index, bool(_flags["hitCue"]), bool(_flags["strikeCue"]), _state_elapsed_ms, int(player_stats["parryWindowMs"]), int(player_stats["dodgeWindowMs"]), bool(_flags["feintCue"]))
	if bool(p["done"]): _enter_post_action_check(); return
	var bus: Node = _autoload("EventBus")
	if bool(p["fireCue"]): _flags["hitCue"] = true; bus.emit_signal("enemy_telegraph_cue", bool(p["canParry"]), int(p["timeToImpactMs"]))
	if bool(p.get("fireFeint", false)): _flags["feintCue"] = true; bus.emit_signal("enemy_feint_cue", int(p["timeToImpactMs"]))
	if bool(p["fireStrikeFrame"]): _flags["strikeCue"] = true; bus.emit_signal("enemy_strike_frame_started", bool(p["canParry"]), int(p["activeWindowMs"]))
	if bool(p["timedOut"]) or timing.given_up(int((p["hit"] as Dictionary).get("impactTimeMs", 0)), _state_elapsed_ms): _apply_enemy_hit_to_player(p["hit"]); _advance_enemy_hit_or_finish()

func _advance_enemy_hit_or_finish() -> void:
	var both_up: bool = player_hp > 0 and enemy_hp > 0   # a parry's reflected fire (Quỷ Thần Nhập Thể) can kill the enemy mid-combo
	if both_up and hit_index + 1 < active_attack.get("hits", []).size() and not bool(_stunned["enemy"]):   # a stagger cuts the combo short
		hit_index += 1; _flags["hitCue"] = false; _flags["feintCue"] = false; _flags["strikeCue"] = false; return
	if both_up and all_hits_parried and bool(_flags["anyParry"]):
		_active_skill = _autoload("DataManager").call("get_skill", str(hero_data.get("counterAttackId", "")))
		_flags["impactDone"] = false; change_state(State.PLAYER_COUNTERATTACK); var bus: Node = _autoload("EventBus")
		if karma != null: karma.on_counter_triggered()
		bus.emit_signal("counterattack_triggered"); bus.emit_signal("player_action_started", str(_active_skill.get("name", "Counter")), true)
		return
	_enter_post_action_check()

func _enter_post_action_check() -> void:
	change_state(State.POST_ACTION_CHECK); moves.finish(self); relics.gear.on_check(self)   # back from a reaction: the hero's turn goes on
	if enemy_hp > 0 and enemy_break >= enemy_max_break: mech.stagger(self)
	if moves.react(self): return   # the enemy answers the hero's skill at once (Malvok's Thrown Lock after U Minh Bộ)
	if enemy_hp <= 0 and SecondLife.begins(self): return   # Syzareth: the king comes out of him
	if enemy_hp <= 0:
		if wave_index + 1 < waves.size(): wave_index += 1; _spawn_wave(wave_index); is_player_turn = true; _enter_turn_start()
		else: change_state(State.BATTLE_VICTORY)
		return
	if player_hp <= 0: change_state(State.REVIVE_PROMPT if not revive_used else State.BATTLE_DEFEAT); return
	if is_player_turn and ((karma != null and karma.consume_extra_action()) or (mech.hero != null and mech.hero.consume_extra_action())):   # Nghiệp Hỏa Ấn on a clean target: act again, the enemy turn is skipped once
		change_state(State.PLAYER_DECISION); _autoload("EventBus").emit_signal("enemy_intent_updated", str(active_attack.get("intentIcon", "SLASH")), active_attack.get("hits", []).size()); return
	mech.on_turn_end(self, is_player_turn); passives.on_turn_end(self, is_player_turn); is_player_turn = not is_player_turn
	if is_player_turn: active_attack = moves.next(self)
	_enter_turn_start()

func _resolve_skill_against_enemy(skill_in: Dictionary, extra_ap: int) -> void: PlayerActionResolver.resolve(self, skill_in, extra_ap)

func _apply_enemy_hit_to_player(hit: Dictionary) -> void:
	all_hits_parried = false; mech.on_defense(self, "HIT"); relics.gear.on_defense(self, "HIT")
	var res: Dictionary = CombatFormula.resolve_enemy_hit(enemy_data, passives.shape_hit(self, hit), player_stats, player_hp, enemy_atk_scale * affixes.atk_mult * run_fx.foe_mult())
	res = relics.gear.incoming(mech.incoming(karma.modify_incoming(res, player_hp) if karma != null else res, player_hp), self)   # Aldric's Weak and Shield
	player_hp = int(res["hp"])
	if not (res["status"] as Dictionary).is_empty(): (_statuses["player"] as Array).append(res["status"])
	passives.on_hit_landed(self, hit, int(res["damage"])); relics.on_hit_taken(self, int(res["damage"])); affixes.on_hit_landed(self, int(res["damage"]))   # Serrated Rust leaves a Bleed stack; Soul Mirror sends some back; Hexing
	var bus: Node = _autoload("EventBus")
	bus.emit_signal("unit_hp_changed", true, player_hp, player_max_hp)
	bus.emit_signal("defense_resolved", "HIT", int(res["damage"])); bus.emit_signal("camera_shake_requested", 6.0, 0.12)

func _spawn_wave(idx: int) -> void:
	var rw: Variant = waves[idx] if idx < waves.size() else ""
	var is_dict: bool = (typeof(rw) == TYPE_DICTIONARY); enemy_data = _autoload("DataManager").call("get_enemy", str((rw as Dictionary).get("enemyId", "")) if is_dict else str(rw))
	if is_dict: enemy_data = RunRules.dress(enemy_data, rw as Dictionary)   # a bounty's target, the Boss Rush finale
	var scale: float = float((rw as Dictionary).get("hpScale", (rw as Dictionary).get("statScale", 1.0))) if is_dict else 1.0   # a node scales HP by hpScale and attack by atkScale, each defaulting to statScale
	var ov_sh: int = int((rw as Dictionary).get("shieldLayers", -1)) if is_dict else -1
	var is_boss: bool = (str((rw as Dictionary).get("role", "")) == "BOSS") if is_dict else (str(enemy_data.get("tier", "")) == "BOSS")
	var w: Dictionary = CombatFormula.build_enemy_wave(enemy_data, scale * RunRules.enemy_hp_mult(self), ov_sh, is_boss)
	enemy_max_hp = int(w["maxHp"]); enemy_hp = int(w["hp"]); enemy_max_break = int(w["maxBreak"])
	enemy_max_shield = int(w["shieldLayers"]); enemy_shield = enemy_max_shield; _enemy_p2_ratio = float(w["p2Ratio"])
	enemy_break = 0; enemy_phase = 1; _stunned["enemy"] = false; moves = EnemyMoves.new(); passives = EnemyPassives.new(enemy_data)
	affixes = EnemyAffixes.new(((rw as Dictionary).get("affixes", []) as Array) if is_dict else [])
	(_statuses["enemy"] as Array).clear(); active_attack = RunRules.vary(self, moves.shaped(self, w["attack"]), 1)
	if karma != null: karma.reset_for_enemy()
	mech.on_enemy(self, str((rw as Dictionary).get("role", "NORMAL")) if is_dict else str(enemy_data.get("tier", "NORMAL")))
	var bus: Node = _autoload("EventBus")
	bus.emit_signal("unit_hp_changed", false, enemy_hp, enemy_max_hp)
	bus.emit_signal("enemy_break_changed", 0, enemy_max_break); bus.emit_signal("enemy_shield_changed", enemy_shield, enemy_max_shield)

func _tick_active_statuses() -> void:
	var key: String = "player" if is_player_turn else "enemy"; var list: Array[Dictionary] = []
	for item: Variant in _statuses[key]: list.append(item)
	var tick: Dictionary = CombatFormula.tick_status_list(list)
	_statuses[key] = tick["remaining"]
	if is_player_turn: for kind: String in (tick["by"] as Dictionary): toll.debuff(self, kind, int(tick["by"][kind]), int(tick["by"][kind]))
	else: enemy_hp = maxi(0, enemy_hp - int(tick["dot"]) - (karma.burn(player_stats) if karma != null else 0) - mech.interactions(self, list)); relics.on_enemy_tick(self, list)
	_autoload("EventBus").emit_signal("unit_hp_changed", is_player_turn, player_hp if is_player_turn else enemy_hp, player_max_hp if is_player_turn else enemy_max_hp)

func _heal_player(amount_in: int) -> void:
	var amount: int = mech.take_heal(self, RunRules.heal(self, EnemyPassives.heal_amount(self, amount_in))) if player_hp > 0 else 0   # Rust and a run's rule (No Respite) cut every heal; Valeria's form has a ceiling
	if amount <= 0 or player_hp <= 0: return
	player_hp = mini(player_max_hp, player_hp + amount); var bus: Node = _autoload("EventBus")
	bus.emit_signal("unit_hp_changed", true, player_hp, player_max_hp); bus.emit_signal("unit_healed", true, amount)

func _strip_enemy_shield(layers: int) -> void:
	if layers <= 0 or enemy_shield <= 0: return
	enemy_shield = maxi(0, enemy_shield - layers); _autoload("EventBus").emit_signal("enemy_shield_changed", enemy_shield, enemy_max_shield)

func _set_player_ap(val: int) -> void:
	player_ap = clampi(val, 0, player_max_ap); _autoload("EventBus").emit_signal("player_ap_changed", player_ap, player_max_ap)

func _damage_enemy_break(amount: int) -> void:
	if mech.break_immune > 0: return   # just after a Stagger the gauge takes nothing (data/mechanics.json stagger.immuneTurns)
	var res: Dictionary = CombatFormula.apply_break_damage(enemy_break, enemy_max_break, amount, float(player_stats["breakDamageMult"])); enemy_break = int(res["break"])
	if bool(res["broken"]): mech.stagger(self)
	_autoload("EventBus").emit_signal("enemy_break_changed", enemy_break, enemy_max_break)

func _autoload(node_name: String) -> Node: return (Engine.get_main_loop() as SceneTree).root.get_node(node_name)
