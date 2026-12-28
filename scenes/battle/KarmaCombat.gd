class_name KarmaCombat
extends RefCounted
## "Vô Vỏ Chi Kiếm", the Hellfire Samurai's battle mechanic: three stances (Tàn Tro / Hỏa Ngục / Luyện Ngục), Nghiệp Hỏa (karma) stacks on the enemy, a fire shield, Dấu Ấn (mark),
## Vỡ Giáp (brittle) and the A Tu La realm. BattleFSM owns one when the hero data says `mechanic == "karma"`; PlayerActionResolver calls into it. Numbers come from the hero's
## `mechanicConfig` (data/heroes.json) and from the `karma` block of each skill (data/skills.json); see docs/ai_specs/05_karma_stances.md.

enum Stance { ASH, INFERNO, PURGATORY, REALM }
const NAMES: Array[String] = ["ASH", "INFERNO", "PURGATORY", "REALM"]

var cfg: Dictionary = {}
var stance: Stance = Stance.ASH
var stacks: int = 0
var mark_turns: int = 0
var brittle_turns: int = 0
var shield: int = 0
var shield_turns: int = 0
var realm_turns: int = 0
var body_k: float = 1.0                       # the level of the skill that set each: Oni Possession, Karma Brand
var mark_k: float = 1.0
var body_turns: int = 0
var counter_last: bool = false   # a Counterattack landed in the enemy turn just before this one
var extra_ready: bool = false    # Dấu Ấn on a clean target: the next turn change is skipped once
var last_blast: int = 0          # stacks the latest blast set off (for the VFX)
var _counter_now: bool = false
var _extra_used: bool = false


static func create(hero_data: Dictionary) -> KarmaCombat:
	if str(hero_data.get("mechanic", "")) != "karma":
		return null
	var k := KarmaCombat.new()
	k.cfg = hero_data.get("mechanicConfig", {}) as Dictionary
	return k


func stance_name() -> String:
	return NAMES[int(stance)]


func _stance_cfg() -> Dictionary:
	return (cfg.get("stances", {}) as Dictionary).get(stance_name(), {}) as Dictionary


func max_stacks() -> int:
	return int(cfg.get("maxStacks", 9))


## A new enemy: what sat on the old one (Nghiệp Hỏa, the mark, Vỡ Giáp) is gone. What is on the hero (stance, fire shield,
## A Tu La turns, Quỷ Thần Nhập Thể) stays; across expedition nodes RunCarry puts it back on the new fight.
func reset_for_enemy() -> void:
	stacks = 0; mark_turns = 0; brittle_turns = 0
	counter_last = false; _counter_now = false; extra_ready = false; _extra_used = false
	notify(true)


# ------------------------------------------------------------------ conditions

## Does a `when` block hold (against the state in `ctx`)? Keys: stance (name or list), karmaMin, karmaZero, hpBelowPct, hasDebuff, counterLast, killed, any (list of when blocks).
func matches(when: Dictionary, ctx: Dictionary) -> bool:
	if when.has("any"):
		for w: Variant in when["any"] as Array:
			if matches(w as Dictionary, ctx):
				return true
		return false
	var now_stacks: int = int(ctx.get("stacks", stacks))   # the state BEFORE the action (ctx from PlayerActionResolver.ctx), so a bonus never sees its own effects
	if when.has("stance"):
		var want: Variant = when["stance"]
		var now_stance: String = str(ctx.get("stance", stance_name()))
		if not ((want as Array).has(now_stance) if want is Array else str(want) == now_stance):
			return false
	if now_stacks < int(when.get("karmaMin", 0)) or (bool(when.get("karmaZero", false)) and now_stacks != 0):
		return false
	if when.has("hpBelowPct") and float(ctx.get("hp_ratio", 1.0)) * 100.0 >= float(when["hpBelowPct"]):
		return false
	return (not bool(when.get("hasDebuff", false)) or bool(ctx.get("debuff", false))) and (not bool(when.get("counterLast", false)) or bool(ctx.get("counter_last", counter_last))) and (not bool(when.get("killed", false)) or bool(ctx.get("killed", false)))


## The skill's base karma block plus every matching bonus, folded into one plan. `post` = evaluate only the bonuses that depend on the outcome (`killed`), after the hit.
func plan(skill: Dictionary, ctx: Dictionary, post: bool = false) -> Dictionary:
	var block: Dictionary = skill.get("karma", {}) as Dictionary
	var out: Dictionary = {} if post else block.duplicate(true)
	out.erase("bonus")
	for b: Variant in block.get("bonus", []) as Array:
		var bonus: Dictionary = b as Dictionary
		var outcome_based: bool = JSON.stringify(bonus.get("when", {})).contains("killed")
		if outcome_based != post or not matches(bonus.get("when", {}) as Dictionary, ctx):
			continue
		for key: String in bonus:
			if key == "when":
				continue
			var val: Variant = bonus[key]
			if val is bool:
				out[key] = bool(out.get(key, false)) or bool(val)
			elif key == "costTo":
				out[key] = mini(int(out.get(key, 99)), int(val))
			elif key == "ignoreDef":
				out[key] = maxf(float(out.get(key, 0.0)), float(val))
			else:
				out[key] = float(out.get(key, 0.0)) + float(val)
	return out


func cost(skill: Dictionary, ctx: Dictionary) -> int:
	var base: int = int(skill.get("apCost", 0))
	return mini(base, int(plan(skill, ctx).get("costTo", base)))


func ap_gain_bonus(skill: Dictionary) -> int:
	return int(((skill.get("karma", {}) as Dictionary).get("apGainIn", {}) as Dictionary).get(stance_name(), 0))


func parry_ap_bonus() -> int:
	return int(_stance_cfg().get("parryApBonus", 0))


# ------------------------------------------------------------------ numbers

func dealt_mult() -> float:
	var m: float = float(_stance_cfg().get("dealt", 1.0))
	if brittle_turns > 0:
		m *= float(cfg.get("brittleTaken", 1.25))
	return m


## The Nghiệp Hỏa burn at the start of the enemy's turn (the FSM takes the damage off); announced for the effects.
func burn(stats: Dictionary) -> int:
	var dmg: int = stacks * maxi(1, roundi(float(cfg.get("burnPctAtk", 0.18)) * float(stats.get("attack", 0)) * (1.0 + float(stats.get("karmaBurnPct", 0.0)))))   # Ashen Heart
	if dmg > 0:
		var bus: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("EventBus")
		if bus != null:
			bus.emit_signal("karma_burn", stacks, dmg)
	return dmg


## Nghiệp Hỏa makes the enemy's mechanic shield come back thinner at phase 2.
func shield_refresh(max_layers: int) -> int:
	return clampi(ceili(float(max_layers) * (1.0 - float(cfg.get("shieldRefreshCutPerStack", 0.1)) * float(stacks))), 1, max_layers) if max_layers > 0 else 0


## An enemy hit on the hero: a fire-shield layer eats it, otherwise the stance scales it. `res` is CombatFormula.resolve_enemy_hit's result.
func modify_incoming(res: Dictionary, hp_before: int) -> Dictionary:
	if shield > 0:
		shield -= 1
		notify()
		return {"damage": 0, "hp": hp_before, "status": {}, "blocked": true}
	var dmg: int = maxi(1, roundi(float(res["damage"]) * float(_stance_cfg().get("taken", 1.0))))
	return {"damage": dmg, "hp": maxi(0, hp_before - dmg), "status": res.get("status", {}), "blocked": false}


## The skill with this action's multipliers applied: bonuses, per-stack / lost-HP / stack scaling, stance, mark and Vỡ Giáp; plan can raise the armour ignore.
func shape_skill(skill: Dictionary, plan_dict: Dictionary, ctx: Dictionary) -> Dictionary:
	var out: Dictionary = skill.duplicate(true)
	var block: Dictionary = skill.get("karma", {}) as Dictionary
	var mult: float = float(out.get("damageMultiplier", 1.0)) + float(plan_dict.get("mult", 0.0))
	mult *= 1.0 + float(block.get("perStackMult", 0.0)) * float(stacks)
	mult += float(block.get("lostHpMult", 0.0)) * (1.0 - float(ctx.get("enemy_ratio", 1.0))) + float(block.get("stackMult", 0.0)) * float(stacks)
	out["damageMultiplier"] = mult * dealt_mult()
	if mark_turns > 0: out["firstHit"] = float(out.get("firstHit", 1.0)) * (1.0 + (float(cfg.get("markDealt", 1.5)) - 1.0) * mark_k)   # the Mark: the next hit, so one blow (HitChain)
	out["ignoreDefRatio"] = maxf(float(out.get("ignoreDefRatio", 0.0)), float(plan_dict.get("ignoreDef", 0.0)))
	return out


# ------------------------------------------------------------------ after the action

func engrave(count: int) -> void:
	stacks = clampi(stacks + count, 0, max_stacks())


## Everything that happens after an action's damage: stacks, absorb, blast, shield, mark, Vỡ Giáp, stance, AP, extra action. Returns {"extra_damage", "heal", "cleanse"}.
func finish(fsm: BattleFSM, skill: Dictionary, plan_dict: Dictionary, is_counter: bool, damaged: bool) -> Dictionary:
	var out: Dictionary = {"extra_damage": 0, "heal": 0, "cleanse": false}
	var stats: Dictionary = fsm.player_stats
	var st_cfg: Dictionary = _stance_cfg()
	if is_counter and bool(st_cfg.get("counterDouble", false)):
		stacks = mini(stacks * 2, max_stacks())
	if damaged:
		var count: float = float(plan_dict.get("engrave", 0.0)) + float(st_cfg.get("engrave", 0.0))
		if mark_turns > 0:
			count *= 2.0
			mark_turns = 0
		if not bool(plan_dict.get("blast", false)): engrave(roundi(count))   # the cut of Netherworld Step sets off the fire that is there and adds none
	var absorbed: int = mini(int(plan_dict.get("absorb", 0)), stacks)
	if absorbed > 0:
		stacks -= absorbed
		out["heal"] = roundi(float(fsm.player_max_hp) * float(plan_dict.get("healPctPerAbsorb", 0.0)) * float(absorbed))
	var blasting: bool = bool(plan_dict.get("blast", false))
	if blasting or (is_counter and bool(st_cfg.get("counterBlast", false))):
		last_blast = stacks
		out["extra_damage"] = roundi(float(stacks) * float(cfg.get("blastTrueDmgPerStackAtk", 0.6)) * float(plan_dict.get("blastK", 1.0)) * float(stats["attack"]))
		if blasting and stance != Stance.REALM:
			stacks = 0
	if plan_dict.has("shield"):
		shield += int(plan_dict["shield"])
		shield_turns = 1
	brittle_turns = maxi(brittle_turns, int(plan_dict.get("brittle", 0)))
	if plan_dict.has("body"): body_k = float(plan_dict.get("bodyK", 1.0))
	body_turns = maxi(body_turns, int(plan_dict.get("body", 0)))
	out["cleanse"] = bool(plan_dict.get("cleanse", false))
	if bool(plan_dict.get("extraAction", false)) and not _extra_used and not is_counter:
		extra_ready = true
		_extra_used = true
	_change_stance(str(plan_dict.get("stanceTo", "")), int(plan_dict.get("realm", 0)))
	settle(fsm, plan_dict)
	return out


## AP given back by a plan (conditional AP gain, refunds) and the marks it puts on the enemy. Also run for the outcome-based bonuses (`killed`) once the damage is in.
func settle(fsm: BattleFSM, plan_dict: Dictionary) -> void:
	var ap: int = int(plan_dict.get("apGain", 0)) + int(plan_dict.get("refundAp", 0))
	if ap > 0:
		fsm._set_player_ap(fsm.player_ap + ap)
	if plan_dict.has("mark"): mark_k = float(plan_dict.get("markK", 1.0))
	elif mark_turns <= 0: mark_k = 1.0
	mark_turns = maxi(mark_turns, maxi(int(plan_dict.get("mark", 0)), int(plan_dict.get("autoMark", 0))))
	notify()


func _change_stance(to: String, realm_len: int) -> void:
	if to.is_empty() or (realm_turns > 0 and to != "REALM"):
		return   # the A Tu La realm holds both stances until it ends
	stance = NAMES.find(to) as Stance
	if to == "REALM":
		realm_turns = maxi(realm_turns, realm_len)


## Quỷ Thần Nhập Thể: a parry sets the blade off against the attacker. Returns the damage dealt (0 if the buff is not active).
func on_parry(fsm: BattleFSM) -> int:
	if body_turns <= 0:
		return 0
	engrave(1)
	var dmg: int = CombatFormula.calculate_damage(float(fsm.player_stats["attack"]), float(cfg.get("reflectMult", 0.8)) * body_k, float(fsm.enemy_data.get("baseStats", {}).get("defense", 0)), 0.0, false, 1.0, false)
	notify()
	var bus: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("EventBus")
	if bus != null:
		bus.emit_signal("karma_reflect", dmg)
	return dmg


func on_counter_triggered() -> void:
	_counter_now = true


## Called by the FSM at every turn start (is_player = whose turn begins).
func on_turn_start(is_player: bool) -> void:
	if not is_player:
		counter_last = false
		return
	_extra_used = false
	counter_last = _counter_now
	_counter_now = false
	mark_turns = maxi(0, mark_turns - 1)
	brittle_turns = maxi(0, brittle_turns - 1)
	body_turns = maxi(0, body_turns - 1)
	if shield_turns > 0:
		shield_turns -= 1
		if shield_turns == 0:
			shield = 0
	if realm_turns > 0:
		realm_turns -= 1
		if realm_turns == 0:
			stance = Stance.ASH
	notify()


func consume_extra_action() -> bool:
	var ready: bool = extra_ready
	extra_ready = false
	return ready


func snapshot() -> Dictionary:
	return {"stance": int(stance), "stance_name": stance_name(), "stacks": stacks, "mark_turns": mark_turns, "shield": shield, "realm_turns": realm_turns, "brittle_turns": brittle_turns, "body_turns": body_turns, "counter_last": counter_last, "last_blast": last_blast, "extra_ready": extra_ready}


func notify(is_reset: bool = false) -> void:   # `reset` marks a new enemy: listeners (sounds) must not treat the stance / shield going back as a change
	var bus: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("EventBus")
	if bus != null:
		var state: Dictionary = snapshot()
		if is_reset:
			state["reset"] = true
		bus.emit_signal("karma_changed", state)
