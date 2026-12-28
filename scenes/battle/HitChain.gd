class_name HitChain
extends RefCounted
## One action of the hero landing on the enemy, blow by blow (docs/ai_specs/01, "Every blow by itself"). BattleFSM steps it on the clip's clock; PlayerActionResolver.resolve
## runs it at once. What a skill is worth (bonuses, what it spends) is settled as its first blow lands and shared out: each of the `hits` blows has its part of the damage and of
## the Break, its own critical roll, and meets the enemy as it stands then (its shield layers, a Stagger the blow before caused, a Guard that has just broken).
## Everything that comes after a skill (statuses, AP, wards, a phase change, the lifesteal) waits for the last blow, so nothing cuts into the clip.
## An enemy that falls early stays up to the end of the clip: the blows left show their number and take nothing.

const TAIL_MS: int = 250   # the turn never passes sooner than this after the last blow

var count: int = 1
var at: Array[int] = []    # when each blow lands, ms from the start of the action
var total: int = 0         # what the blows did, together
var _fsm: BattleFSM
var _in: Dictionary = {}
var _skill: Dictionary = {}
var _plan: Dictionary = {}
var _ctx: Dictionary = {}
var _extra_ap: int = 0
var _counter: bool = false
var _damaging: bool = true
var _next: int = 0
var _any_crit: bool = false
var _phase_due: bool = false
var _impacted: bool = false
var _extra: int = 0
var _guarded: bool = false
var _dealt: float = 1.0


func _init(fsm: BattleFSM, skill_in: Dictionary, extra_ap: int, impact_ms: int = 0) -> void:
	_fsm = fsm; _in = skill_in; _extra_ap = extra_ap
	_counter = fsm.current_state == BattleFSM.State.PLAYER_COUNTERATTACK
	at = SkillEffects.hit_times(skill_in, impact_ms)
	count = at.size()


func last_ms() -> int: return at[count - 1]


## Everything due by `now`; true once the last blow and the impact cue are both over.
func step(now: int, impact_ms: int) -> bool:
	while _next < count and now >= at[_next]:
		if count > 1 and not _impacted and impact_ms < at[_next]: _impact()
		_blow()
	if not _impacted and now >= impact_ms and (count > 1 or _next > 0): _impact()
	return _next >= count and _impacted


func run_all() -> void:
	while _next < count: _blow()
	if not _impacted: _impact()


func _open() -> void:
	var k: KarmaCombat = _fsm.karma
	_ctx = PlayerActionResolver.ctx(_fsm)
	_plan = k.plan(_in, _ctx) if k != null else {}
	if bool(_in.get("selfOnly", false)): return
	_skill = SkillEffects.prepare(_in, _fsm.player_hp, _fsm.player_max_hp, _fsm.enemy_hp, _fsm.enemy_max_hp)
	_damaging = not bool(_in.get("noDamage", false))
	if k != null: _skill = k.shape_skill(_skill, _plan, _ctx)
	if not _damaging: return
	_guarded = _fsm.affixes.guard_up; _dealt = _fsm.relics.gear.dealt(_fsm, _counter)
	_skill = RunRules.shape_skill(_fsm, _fsm.affixes.guard(_fsm, _fsm.passives.guard(_fsm, _fsm.mech.boost(_fsm.relics.shape(_fsm, _skill, _counter)))), _fsm.skill_cost(_in))   # Survival's Guarded; Blood Sacrifice; a Perfect Chain milestone


## This blow's part of the skill, against the enemy as it stands now.
func _share(i: int) -> Dictionary:
	var m: float = float(_skill.get("damageMultiplier", 1.0)) * SkillEffects.part(_in, i)
	if i == 0: m *= float(_skill.get("firstHit", 1.0))   # what is promised to "the next hit" (a Perfect milestone, the Karma Brand); "the next skill" is in every blow
	if _guarded and not _fsm.affixes.guard_up: m /= 1.0 - clampf(_fsm.affixes.num("GUARD", "cut", 0.6), 0.0, 0.95)   # the Guard broke under an earlier blow
	var now: float = _fsm.relics.gear.dealt(_fsm, _counter)   # a gear passive that waits for a Stagger or for low HP wakes up in the middle
	if _dealt > 0.0 and not is_equal_approx(now, _dealt): m *= now / _dealt
	var out: Dictionary = _skill.duplicate()
	out["damageMultiplier"] = m
	return out


func _blow() -> void:
	if _next == 0: _open()
	var i: int = _next
	_next += 1
	var bus: Node = _fsm._autoload("EventBus")
	if bool(_in.get("selfOnly", false)):
		if _fsm.karma != null: PlayerActionResolver._after(_fsm, _fsm.karma, _in, _plan, _ctx, _counter, false)
		_fsm.mech.after_skill(_fsm, _in)   # Althea's own wards
		return
	var last: bool = i == count - 1
	var alive: bool = _fsm.enemy_hp > 0
	var res: Dictionary = {"damage": 0, "isCrit": false}
	if _damaging: res = _strike(alive, i)
	if last and bool(_in.get("execution", false)): _fsm.mech.finish_execution(_fsm)   # EXECUTE: an enemy left low dies outright
	if last: _close(alive)
	elif alive: _take_break(i)
	if count == 1: return   # its number comes with the HP (BattleHUD); _impact follows at once
	bus.emit_signal("player_hit_landed", int(res["damage"]), bool(res["isCrit"]), i, count, total)
	bus.emit_signal("unit_hp_changed", false, _fsm.enemy_hp, _fsm.enemy_max_hp)
	if last: _steal()


func _strike(alive: bool, i: int) -> Dictionary:
	var layers: int = 0 if bool(_plan.get("ignoreShield", false)) else _fsm.enemy_shield
	var res: Dictionary = CombatFormula.resolve_skill_hit(_fsm.player_stats, _share(i), _fsm.enemy_data, _fsm.enemy_hp, _fsm.enemy_max_hp, _fsm.enemy_phase, bool(_fsm._stunned["enemy"]), 1 if bool(_plan.get("forceCrit", false)) else _fsm.force_crit_override, layers, _fsm._enemy_p2_ratio)
	if alive:
		res = VeyrathFrenzy.absorb(_fsm, res)   # Lá Chắn Hồn Cốt takes the hit before HP
		_fsm.enemy_hp = int(res["hp"])
		if bool(res["phaseChanged"]): _phase_due = true
	total += int(res["damage"])
	_any_crit = _any_crit or bool(res["isCrit"])
	return res


## Blow i's part of the Break: the parts add up to the skill's own number.
func _take_break(i: int) -> void:
	var all: int = int(_skill.get("breakDamage", 0))
	var before: float = 0.0
	for j: int in i: before += SkillEffects.part(_in, j)
	var part: int = roundi(float(all) * (before + SkillEffects.part(_in, i))) - roundi(float(all) * before)
	if part > 0: _fsm._damage_enemy_break(part)


## The last blow is in: what the skill does besides its damage.
func _close(alive: bool) -> void:
	var f: BattleFSM = _fsm
	var bus: Node = f._autoload("EventBus")
	var k: KarmaCombat = f.karma
	if _counter: f._strip_enemy_shield(1)
	if _phase_due and f.enemy_hp > 0:
		f.enemy_phase = 2
		f.moves.on_phase_change(f)   # a phase opener (Malvok's Roar) or a new roll
		if f.enemy_max_shield > 0:
			f.enemy_shield = k.shield_refresh(f.enemy_max_shield) if k != null else f.enemy_max_shield; bus.emit_signal("enemy_shield_changed", f.enemy_shield, f.enemy_max_shield)
	if _extra_ap > 0: f._set_player_ap(f.player_ap + _extra_ap)
	if alive: _take_break(count - 1)
	for st: Variant in _skill.get("statusEffects", []):
		if typeof(st) == TYPE_DICTIONARY: (f._statuses["enemy"] as Array).append((st as Dictionary).duplicate())
	if _damaging: f.relics.on_hit(f, _in, _any_crit, _counter)   # Serrated Tsuba: the basic attack makes the enemy Bleed
	f.mech.after_skill(f, _in)   # Aldric: what the skill's "bastion" block puts on
	_extra = PlayerActionResolver._after(f, k, _in, _plan, _ctx, _counter, _damaging) if k != null else 0
	if _extra > 0 and count > 1: bus.emit_signal("unit_hp_changed", false, f.enemy_hp, f.enemy_max_hp)


func _steal() -> void:
	var ratio: float = float(_skill.get("lifestealRatio", 0.0)) + float(_fsm.player_stats.get("lifestealBonus", 0.0))
	if ratio > 0.0 and total > 0: _fsm._heal_player(maxi(1, roundi(float(total) * ratio)))


## The skill's "impact" beat (its impactMs): the slash, its sound and the effects that hang on it.
func _impact() -> void:
	_impacted = true
	var bus: Node = _fsm._autoload("EventBus")
	if bool(_in.get("selfOnly", false)):
		bus.emit_signal("player_action_impact", str(_in.get("name", "")), 0, false); bus.emit_signal("skill_vfx_requested", str(_in.get("vfxId", "")), false); return
	bus.emit_signal("player_action_impact", str(_in.get("name", "")), total + _extra, _any_crit)
	if count == 1: _steal()
	var vfx_id: String = str(_in.get("vfxId", ""))
	if not vfx_id.is_empty(): bus.emit_signal("skill_vfx_requested", vfx_id, true)
	if count == 1: _detonate(bus)
	if count == 1: bus.emit_signal("unit_hp_changed", false, _fsm.enemy_hp, _fsm.enemy_max_hp)


func _detonate(bus: Node) -> void:
	var kind: String = str(_skill.get("detonateStatus", ""))
	if kind.is_empty() or _fsm.enemy_hp <= 0: return
	var det: Dictionary = CombatFormula.consume_status_burst(_fsm._statuses["enemy"], kind, float(_skill.get("detonateMult", 1.5)))
	_fsm._statuses["enemy"] = det["remaining"]
	if int(det["burst"]) <= 0: return
	_fsm.enemy_hp = maxi(0, _fsm.enemy_hp - int(det["burst"])); _fsm._damage_enemy_break(25)
	bus.emit_signal("status_detonated", kind, int(det["burst"]))
