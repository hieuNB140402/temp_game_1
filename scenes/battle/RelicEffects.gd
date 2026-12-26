class_name RelicEffects
extends RefCounted
## The battle side of the Relics (data/relics.json; RelicVault.gd keeps the save side). `attach` puts the hero's equipped Relics into the
## fight's RunEffects as source RELIC (their stat `bonuses`: ATK, Max HP, Nghiệp Hỏa burn, Execution threshold and gold) and keeps the
## other effect keys as hooks, which BattleFSM and PlayerActionResolver call at their events:
##   perfectParryBreak {break}           a Perfect Parry deals more Break (Broken Bell)
##   perfectParryStrike {atk, engrave}  a Perfect Parry strikes back at once and engraves Nghiệp Hỏa, once per enemy turn (Branding Iron)
##   perfectDodge {ap, dmg}              a Perfect Dodge gives AP once per enemy turn, and the next skill hits harder (Phantom Feather)
##   counter {dmg, break}                the Counterattack hits harder and breaks more (Oathkeeper's Guard)
##   stanceDealt {stances, dmg}          more damage in these stances (Infernal Mask)
##   basicBleed {atk, turns}             the basic attack makes the enemy Bleed, refreshed by each basic attack (Serrated Tsuba)
##   bleedBreak {break} / bleedHeal {heal}  each Bleed tick on the enemy takes Break / heals the hero (Flaying Hook, Crimson Chalice)
##   reflect {pct}                       part of each hit that gets through goes back to the attacker (Soul Mirror)
## Every effect that acts says so with EventBus.relic_triggered (the HUD shows the Relic's name and what it did).

const BLEED_SRC: String = "relic"

var gear: GearPassives = GearPassives.new()   # the passives of the worn S, SS and SSS gear
var ids: Array[String] = []
var hooks: Dictionary = {}   # effect key -> {values} merged over the equipped Relics (each key belongs to one Relic)
var owner_of: Dictionary = {}   # effect key -> the Relic id it came from (for the HUD)
var _dodge_ap_used: bool = false
var _strike_used: bool = false
var _next_skill_pct: float = 0.0


## The hero's equipped Relics joined to `fx` (old RELIC entries removed first, so a reused effect list never counts them twice).
static func attach(fx: RunEffects) -> RelicEffects:
	var r: RelicEffects = from_loadout(RelicVault.loadout(), fx)
	r.gear = GearPassives.worn()
	return r


## The same from a loadout [{id, level, effect}] (tools/sim and the tests pass their own).
static func from_loadout(loadout: Array, fx: RunEffects) -> RelicEffects:
	var r := RelicEffects.new()
	var kept: Array[Dictionary] = []
	for e: Dictionary in fx.effects:
		if str(e.get("source", "")) != "RELIC": kept.append(e)
	fx.effects = kept
	for item: Variant in loadout:
		var it: Dictionary = item as Dictionary
		var eff: Dictionary = it.get("effect", {}) as Dictionary
		r.ids.append(str(it.get("id", "")))
		fx.add("RELIC", {"id": str(it.get("id", "")), "bonuses": eff.get("bonuses", {})})
		for k: Variant in eff:
			if str(k) != "bonuses": r.hooks[str(k)] = eff[k]; r.owner_of[str(k)] = str(it.get("id", ""))
	return r


func has(key: String) -> bool: return hooks.has(key)
func val(key: String, field: String, fallback: float = 0.0) -> float: return float((hooks.get(key, {}) as Dictionary).get(field, fallback))


func _say(key: String, text: String, on_enemy: bool) -> void:
	(Engine.get_main_loop() as SceneTree).root.get_node("EventBus").emit_signal("relic_triggered", str(owner_of.get(key, "")), text, on_enemy)


## A new turn: the once-per-enemy-turn effects are ready again when the enemy's turn begins.
func on_turn_start(player_turn: bool) -> void:
	if not player_turn: _dodge_ap_used = false; _strike_used = false


func on_parry(fsm: BattleFSM, perfect: bool) -> void:
	if not perfect: return
	if has("perfectParryBreak"):
		var b: int = roundi(val("perfectParryBreak", "break"))
		fsm._damage_enemy_break(b); _say("perfectParryBreak", "+%d BREAK" % b, true)
	if has("perfectParryStrike") and not _strike_used and fsm.enemy_hp > 0:
		_strike_used = true
		var dmg: int = _strike(fsm, val("perfectParryStrike", "atk"))
		if fsm.karma != null:
			fsm.karma.engrave(roundi(val("perfectParryStrike", "engrave", 1.0)))
			fsm._autoload("EventBus").emit_signal("karma_changed", fsm.karma.snapshot())
		_say("perfectParryStrike", Loc.t("BRAND -%d") % dmg, true)


func on_dodge(fsm: BattleFSM) -> void:
	if not has("perfectDodge"): return
	_next_skill_pct = val("perfectDodge", "dmg")
	var text: String = Loc.t("NEXT SKILL +%d%%") % roundi(_next_skill_pct * 100.0)
	if not _dodge_ap_used:
		_dodge_ap_used = true
		fsm._set_player_ap(fsm.player_ap + roundi(val("perfectDodge", "ap", 1.0))); text = "+%d AP, %s" % [roundi(val("perfectDodge", "ap", 1.0)), text]
	_say("perfectDodge", text, false)


## The hero's damaging action, before it lands: the Counterattack, stance and Perfect Dodge bonuses.
func shape(fsm: BattleFSM, skill: Dictionary, is_counter: bool) -> Dictionary:
	var mult: float = gear.dealt(fsm, is_counter)
	var s: Dictionary = skill
	if is_counter and has("counter"):
		mult *= 1.0 + val("counter", "dmg"); s = skill.duplicate(); s["breakDamage"] = int(s.get("breakDamage", 0)) + roundi(val("counter", "break"))
	if has("stanceDealt") and fsm.karma != null and ((hooks["stanceDealt"] as Dictionary).get("stances", []) as Array).has(fsm.karma.stance_name()):
		mult *= 1.0 + val("stanceDealt", "dmg")
	if _next_skill_pct > 0.0 and not is_counter:
		mult *= 1.0 + _next_skill_pct; _next_skill_pct = 0.0
	if is_equal_approx(mult, 1.0): return s
	if s == skill: s = skill.duplicate()
	s["damageMultiplier"] = float(s.get("damageMultiplier", 1.0)) * mult
	return s


## After the hero's hit: the basic attack makes the enemy Bleed (one Bleed of the Relic, refreshed).
func on_hit(fsm: BattleFSM, skill: Dictionary, crit: bool = false, is_counter: bool = false) -> void:
	gear.on_hit(fsm, crit, is_counter)
	if not has("basicBleed") or fsm.enemy_hp <= 0 or str(skill.get("id", "")) != str(fsm.hero_data.get("basicAttackId", "")): return
	var list: Array = fsm._statuses["enemy"]
	for i: int in range(list.size() - 1, -1, -1):
		if str((list[i] as Dictionary).get("src", "")) == BLEED_SRC: list.remove_at(i)
	var per: int = maxi(1, roundi(float(fsm.player_stats.get("attack", 0)) * val("basicBleed", "atk")))
	list.append({"type": "BLEED", "src": BLEED_SRC, "damagePerTurn": per, "duration": roundi(val("basicBleed", "turns", 2.0))})
	_say("basicBleed", Loc.t("BLEED %d") % per, true)


## The enemy's statuses ticked (`before` is the list as it was): each Bleed takes Break; the hero is healed once.
func on_enemy_tick(fsm: BattleFSM, before: Array) -> void:
	var bleeds: int = 0
	for st: Variant in before:
		if str((st as Dictionary).get("type", "")) == "BLEED": bleeds += 1
	if bleeds <= 0: return
	if has("bleedBreak") and fsm.enemy_hp > 0:
		var b: int = roundi(val("bleedBreak", "break")) * bleeds
		fsm._damage_enemy_break(b); _say("bleedBreak", "+%d BREAK" % b, true)
	if has("bleedHeal") and fsm.player_hp > 0:
		var h: int = maxi(1, roundi(float(fsm.player_max_hp) * val("bleedHeal", "heal")))   # once a turn, however many Bleeds: Valeria's Marks never fade
		fsm._heal_player(h); _say("bleedHeal", "", false)   # the heal shows its own number


## A hit got through for `damage`: part of it goes back to the attacker.
func on_hit_taken(fsm: BattleFSM, damage: int) -> void:
	if not has("reflect") or damage <= 0 or fsm.enemy_hp <= 0: return
	var back: int = maxi(1, roundi(float(damage) * val("reflect", "pct")))
	fsm.enemy_hp = maxi(0, fsm.enemy_hp - back)
	fsm._autoload("EventBus").emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)
	_say("reflect", Loc.t("REFLECT %d") % back, true)


## A blow of `atk_mult` x ATK through the enemy's defence (crits do not apply).
func _strike(fsm: BattleFSM, atk_mult: float) -> int:
	var def: float = float((fsm.enemy_data.get("baseStats", {}) as Dictionary).get("defense", 0))
	var dmg: int = maxi(1, roundi(float(fsm.player_stats.get("attack", 0)) * atk_mult * CombatFormula.calc_defense_mitigation(def)))
	fsm.enemy_hp = maxi(0, fsm.enemy_hp - dmg)
	fsm._autoload("EventBus").emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)
	return dmg
