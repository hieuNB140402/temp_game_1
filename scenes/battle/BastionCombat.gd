class_name BastionCombat
extends RefCounted
## Aldric Veyr's "Bức Tường Nhật Thực" (heroes.json mechanic "bastion", art_src/hero_aldric/design_turns.md): six statuses from his design,
## his energy being the game's AP. CombatMech owns one (fsm.mech.hero) and calls in from its own hooks, so BattleFSM and the samurai's
## KarmaCombat (fsm.karma) are left as they are.
##   on the enemy:  ARMOR_BREAK (it takes +armorBreakTaken from the hero), WEAK (it deals -weakDealt), BLEED (the shared BLEED status of
##                  fsm._statuses: damagePerTurn = bleedPctAtk of ATK, bleedTurns long, at most bleedMax stacks)
##   on Aldric:     SHIELD (barrier HP, eats hits first), ATK_UP (+pct damage), COUNTER (a hit taken or a parry slashes back at once:
##                  counterMult ATK, counterBreak Break)
## A skill's "bastion" block says what it does (each key optional):
##   "armorBreak": turns   "weak": turns   "bleed": stacks ("bleedIfArmorBreak": more on an armor-broken enemy)
##   "refreshBleed": every Bleed stack back to its full time, "breakIfBleed": extra Break, both on a bleeding enemy
##   "apOnHit": AP back as it lands, "apIfDebuffed": that much instead on an armor-broken or weakened enemy
##   "breakIfWeak" / "apIfWeak": extra Break / AP on a weakened enemy
##   "breakPctIfDebuffs": [n, pct] more Break (pct of its own) with n debuffs on, "apOnBreak": AP back when it breaks the gauge
##   "apPerDefBuff": an AP for each of Shield / Counter he holds (up to this many), "weakIfShield": Weak (turns) while he holds a Shield
##   "dmgIfArmorBreak": more damage on an armor-broken enemy (on top of Armor Break's own), "detonateBleed": that many Bleed stacks burst
##   "atkUpMult": Atk Up counts this many times for the skill, "shieldToDamage": the whole Shield spent, this share of it as damage
##   "ignoreDefIfArmorBreak": more of the defence ignored on an armor-broken enemy, "dmgIfBleed" / "dmgIfAtkUp": more damage on a bleeding
##   enemy / under Atk Up, "dmgPerDebuff": [pct, cap] more damage for each kind of debuff on the enemy
##   "shieldPct": share of max HP ("shieldTurns": enemy turns it lasts, "shieldPctIfParried": more after a parry last enemy turn)
##   "atkUp": [pct, turns]   "counter": turns
## Enemy statuses and Aldric's Shield / Counter count enemy turns (down as the enemy's turn ends, Counter as his turn starts); Atk Up counts
## his own turns after the one it was cast in (down as each ends).

const DEBUFFS: Array[String] = ["ARMOR_BREAK", "WEAK"]

var cfg: Dictionary = {}
var debuffs: Dictionary = {}   # ARMOR_BREAK / WEAK -> enemy turns left
var shield: int = 0
var shield_max: int = 0
var shield_turns: int = 0          # enemy turns the Shield lasts (it goes as they run out)
var parried_last: bool = false     # a parry landed in the enemy's last turn (Lập Trận Thành Lũy's extra Shield)
var atk_up: float = 0.0
var atk_turns: int = 0            # Aldric's turns Atk Up still covers (counted down as each of his turns ends, not the one it was cast in)
var atk_fresh: bool = false
var counter_turns: int = 0
var counters: int = 0         # counter slashes so far (the HUD pops one for each new one)
var last_counter: int = 0     # its damage
var applied: Array[String] = []   # what the last action put on (the HUD's calls), cleared by the HUD
var weak_cut: int = 0             # damage Weak took off the enemy's last hit (the HUD's call), cleared by the HUD
var ap_back: int = 0              # AP the last skill gave back (the HUD's call)
var last_burst: int = 0           # what the last Bleed burst dealt
var bleeding: bool = false        # the enemy bleeds (kept by after_skill / on_turn_end for boost, which has no fsm)
var stunned_at_turn: bool = false # the enemy was already staggered as Aldric's turn began (apOnBreak counts only a Break made now)


static func create(hero_data: Dictionary) -> BastionCombat:
	if str(hero_data.get("mechanic", "")) != "bastion":
		return null
	var b := BastionCombat.new()
	b.cfg = hero_data.get("mechanicConfig", {}) as Dictionary
	return b


func reset_for_enemy() -> void:
	debuffs.clear(); shield = 0; shield_max = 0; shield_turns = 0; parried_last = false; atk_up = 0.0; atk_turns = 0; atk_fresh = false; counter_turns = 0; applied.clear()


func has(kind: String) -> bool:
	return int(debuffs.get(kind, 0)) > 0


func bleed_stacks(fsm: BattleFSM) -> int:
	var n: int = 0
	for s: Variant in fsm._statuses["enemy"]:
		if s is Dictionary and str((s as Dictionary).get("type", "")) == "BLEED": n += 1
	return n


## The hero's damage on the enemy: Armor Break makes it take more, Atk Up makes him hit harder.
func boost(skill: Dictionary) -> Dictionary:
	var m: float = 1.0
	if has("ARMOR_BREAK"): m *= 1.0 + float(cfg.get("armorBreakTaken", 0.2))
	var bb: Dictionary = skill.get("bastion", {}) as Dictionary
	if atk_turns > 0: m *= 1.0 + atk_up * float(bb.get("atkUpMult", 1.0))
	if has("ARMOR_BREAK") and float(bb.get("dmgIfArmorBreak", 0.0)) > 0.0: m *= 1.0 + float(bb["dmgIfArmorBreak"])
	if float(bb.get("dmgIfBleed", 0.0)) > 0.0 and bleeding: m *= 1.0 + float(bb["dmgIfBleed"])
	if float(bb.get("dmgIfAtkUp", 0.0)) > 0.0 and atk_turns > 0: m *= 1.0 + float(bb["dmgIfAtkUp"])
	if bb.has("dmgPerDebuff"):   # each kind of debuff on the enemy, up to the cap
		var per: Array = bb["dmgPerDebuff"] as Array
		m *= 1.0 + minf(float(per[1]), float(per[0]) * float(int(has("ARMOR_BREAK")) + int(bleeding) + int(has("WEAK"))))
	var pierce: float = float(bb.get("ignoreDefIfArmorBreak", 0.0)) if has("ARMOR_BREAK") else 0.0
	if pierce > 0.0:
		skill = skill.duplicate()
		skill["ignoreDefRatio"] = minf(1.0, float(skill.get("ignoreDefRatio", 0.0)) + pierce)
	if is_equal_approx(m, 1.0): return skill
	var s: Dictionary = skill.duplicate()
	s["damageMultiplier"] = float(s.get("damageMultiplier", 1.0)) * m
	return s


## After a skill has landed: what its "bastion" block puts on the enemy and on Aldric.
func after_skill(fsm: BattleFSM, skill: Dictionary) -> void:
	var b: Dictionary = skill.get("bastion", {}) as Dictionary
	if b.is_empty(): return
	var bled: int = bleed_stacks(fsm)   # the conditions look at the enemy as the skill landed, before its own statuses
	var n_debuffs: int = int(has("ARMOR_BREAK")) + int(bled > 0) + int(has("WEAK"))
	if b.has("breakPctIfDebuffs") and n_debuffs >= int((b["breakPctIfDebuffs"] as Array)[0]):
		fsm._damage_enemy_break(roundi(float(skill.get("breakDamage", 0)) * float((b["breakPctIfDebuffs"] as Array)[1]))); applied.append("BREAK_UP")
	if int(b.get("apOnBreak", 0)) > 0 and bool(fsm._stunned["enemy"]) and not stunned_at_turn:
		fsm._set_player_ap(fsm.player_ap + int(b["apOnBreak"])); ap_back = int(b["apOnBreak"]); applied.append("AP")
	if bool(b.get("refreshBleed", false)) and bled > 0: refresh_bleed(fsm)
	if int(b.get("breakIfBleed", 0)) > 0 and bled > 0: fsm._damage_enemy_break(int(b["breakIfBleed"]))
	var gain: int = int(b.get("apOnHit", 0))
	if int(b.get("apIfDebuffed", 0)) > 0 and (has("ARMOR_BREAK") or has("WEAK")): gain = int(b["apIfDebuffed"])
	if has("WEAK"):
		gain += int(b.get("apIfWeak", 0))
		if int(b.get("breakIfWeak", 0)) > 0: fsm._damage_enemy_break(int(b["breakIfWeak"]))
	if gain > 0:
		fsm._set_player_ap(fsm.player_ap + gain); ap_back = gain; applied.append("AP")
	if int(b.get("apPerDefBuff", 0)) > 0:   # one AP for each guard he holds (Shield, Counter), up to the cap
		var defs: int = mini(int(shield > 0) + int(counter_turns > 0), int(b["apPerDefBuff"]))
		if defs > 0: fsm._set_player_ap(fsm.player_ap + defs); ap_back = defs; applied.append("AP")
	if int(b.get("weakIfShield", 0)) > 0 and shield > 0: _debuff("WEAK", int(b["weakIfShield"]))
	if int(b.get("detonateBleed", 0)) > 0 and bled > 0: detonate_bleed(fsm, int(b["detonateBleed"]))
	if float(b.get("shieldToDamage", 0.0)) > 0.0 and shield > 0:   # the whole Shield given up: a share of it lands as damage
		var extra: int = roundi(float(shield) * float(b["shieldToDamage"]))
		shield = 0; shield_turns = 0
		fsm.enemy_hp = maxi(0, fsm.enemy_hp - extra); last_burst = extra; applied.append("SHIELD_SPENT")
		fsm._autoload("EventBus").emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)
	if int(b.get("armorBreak", 0)) > 0: _debuff("ARMOR_BREAK", int(b["armorBreak"]))
	if int(b.get("weak", 0)) > 0: _debuff("WEAK", int(b["weak"]))
	if int(b.get("bleed", 0)) > 0: add_bleed(fsm, int(b["bleed"]) + (int(b.get("bleedIfArmorBreak", 0)) if has("ARMOR_BREAK") else 0))
	if float(b.get("shieldPct", 0.0)) > 0.0:
		var pct: float = float(b["shieldPct"]) + (float(b.get("shieldPctIfParried", 0.0)) if parried_last else 0.0)
		shield += roundi(float(fsm.player_max_hp) * pct); shield_max = maxi(shield_max, shield); applied.append("SHIELD")
		shield_turns = maxi(shield_turns, int(b.get("shieldTurns", 99)))
	if b.has("atkUp"):
		var au: Array = b["atkUp"] as Array
		atk_up = maxf(atk_up if atk_turns > 0 else 0.0, float(au[0])); atk_turns = maxi(atk_turns, int(au[1])); atk_fresh = true; applied.append("ATK_UP")
	if int(b.get("counter", 0)) > 0:
		counter_turns = maxi(counter_turns, int(b["counter"])); applied.append("COUNTER")   # enemy turns: it goes as his turn starts


## What `after_skill` will add to the damage of `skill` by itself (for SkillFacts.estimate): the Bleed it sets off and the Shield it gives up.
func extra_damage(fsm: BattleFSM, skill: Dictionary) -> int:
	var b: Dictionary = skill.get("bastion", {}) as Dictionary
	var out: int = roundi(float(shield) * float(b.get("shieldToDamage", 0.0)))
	var n: int = int(b.get("detonateBleed", 0))
	var list: Array = fsm._statuses["enemy"] as Array
	for i: int in range(list.size() - 1, -1, -1):
		if n <= 0 or not list[i] is Dictionary or str((list[i] as Dictionary).get("type", "")) != "BLEED": continue
		out += int((list[i] as Dictionary).get("damagePerTurn", 0)) * maxi(1, int((list[i] as Dictionary).get("duration", 1))); n -= 1
	return out


func _debuff(kind: String, turns: int) -> void:
	debuffs[kind] = maxi(int(debuffs.get(kind, 0)), turns)
	applied.append(kind)


func add_bleed(fsm: BattleFSM, stacks: int) -> void:
	var per: int = maxi(1, roundi(float(fsm.player_stats.get("attack", 0)) * float(cfg.get("bleedPctAtk", 0.08))))
	var room: int = int(cfg.get("bleedMax", 5)) - bleed_stacks(fsm)
	for i: int in range(mini(stacks, room)):
		(fsm._statuses["enemy"] as Array).append({"type": "BLEED", "damagePerTurn": per, "duration": int(cfg.get("bleedTurns", 3)), "source": "bastion"})
	if mini(stacks, room) > 0: applied.append("BLEED")


## n Bleed stacks burst now: each deals what it had left (damage per turn x turns left) at once and is gone.
func detonate_bleed(fsm: BattleFSM, n: int) -> void:
	var list: Array = fsm._statuses["enemy"] as Array
	var dmg: int = 0
	for i: int in range(list.size() - 1, -1, -1):   # `extra_damage` counts the same way
		var st: Variant = list[i]
		if n > 0 and st is Dictionary and str((st as Dictionary).get("type", "")) == "BLEED":
			dmg += int((st as Dictionary).get("damagePerTurn", 0)) * maxi(1, int((st as Dictionary).get("duration", 1)))
			list.remove_at(i); n -= 1
	if dmg <= 0: return
	fsm.enemy_hp = maxi(0, fsm.enemy_hp - dmg)
	last_burst = dmg; applied.append("BLEED_BURST")
	fsm._autoload("EventBus").emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)


## Every Bleed stack he put on lasts its full time again.
func refresh_bleed(fsm: BattleFSM) -> void:
	for st: Variant in fsm._statuses["enemy"]:
		if st is Dictionary and str((st as Dictionary).get("type", "")) == "BLEED": (st as Dictionary)["duration"] = int(cfg.get("bleedTurns", 3))
	applied.append("BLEED_REFRESH")


## The enemy's hit on Aldric, after the formula: Weak cuts it, then the Shield eats what it can.
func incoming(res: Dictionary, hp_before: int) -> Dictionary:
	var dmg: int = int(res.get("damage", 0))
	if dmg <= 0: return res
	if has("WEAK"):
		var cut: int = maxi(1, roundi(float(dmg) * (1.0 - float(cfg.get("weakDealt", 0.25)))))
		weak_cut = dmg - cut
		dmg = cut
	var eaten: int = mini(shield, dmg)
	shield -= eaten
	dmg -= eaten
	var out: Dictionary = res.duplicate()
	out["damage"] = dmg
	out["absorbed"] = eaten
	out["hp"] = maxi(0, hp_before - dmg)
	return out


## Counter: a hit taken or a parry, while it holds, slashes back at once.
func on_defense(fsm: BattleFSM, outcome: String) -> void:
	if outcome in ["PARRY", "PERFECT_PARRY"]: parried_last = true
	if counter_turns <= 0 or fsm.enemy_hp <= 0 or not outcome in ["HIT", "PARRY", "PERFECT_PARRY"]: return
	var sk: Dictionary = boost({"id": "bastion_counter", "name": "Bastion Counter", "damageMultiplier": float(cfg.get("counterMult", 0.7)), "hits": 1})
	var res: Dictionary = CombatFormula.resolve_skill_hit(fsm.player_stats, sk, fsm.enemy_data, fsm.enemy_hp, fsm.enemy_max_hp, fsm.enemy_phase,
		bool(fsm._stunned["enemy"]), fsm.force_crit_override, fsm.enemy_shield, fsm._enemy_p2_ratio)
	fsm.enemy_hp = int(res["hp"])
	fsm._damage_enemy_break(int(cfg.get("counterBreak", 12)))
	counters += 1
	last_counter = int(res["damage"])
	fsm._autoload("EventBus").emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)


func on_turn_end(from_player: bool) -> void:
	if from_player:
		parried_last = false   # it counts for the hero's turn right after the parry
		if atk_fresh: atk_fresh = false
		elif atk_turns > 0:
			atk_turns -= 1
			if atk_turns <= 0: atk_up = 0.0
		return
	if shield_turns > 0:
		shield_turns -= 1
		if shield_turns <= 0: shield = 0
	for k: Variant in debuffs.keys():
		debuffs[k] = int(debuffs[k]) - 1
		if int(debuffs[k]) <= 0: debuffs.erase(k)


func on_player_turn(fsm: BattleFSM) -> void:
	stunned_at_turn = bool(fsm._stunned["enemy"])
	bleeding = bleed_stacks(fsm) > 0
	if counter_turns > 0: counter_turns -= 1


## A hero whose mechanic has more to say about the turn (Valeria Veyr): a skill of no use now, a scene that opens the turn, a turn that goes on after it.
func locks(_skill: Dictionary) -> bool: return false
func turn_scene(_fsm: BattleFSM) -> bool: return false
func consume_extra_action() -> bool: return false
func heal_room(_fsm: BattleFSM) -> int: return 1 << 30   # how much a heal may still give (Valeria's corrupted form has a ceiling)
func take_heal(_fsm: BattleFSM, amount: int) -> int: return amount   # what of a heal goes into the HP
func pays_hp() -> bool: return false   # the HP just lost is the price of the hero's own skill, not a blow


## For the HUD: [[label, kind], ...] under the enemy and under Aldric.
func enemy_chips(fsm: BattleFSM) -> Array:
	var out: Array = []
	if has("ARMOR_BREAK"): out.append([Loc.t("ARMOR BREAK %d") % int(debuffs["ARMOR_BREAK"]), "ARMOR_BREAK"])
	var bl: int = bleed_stacks(fsm)
	if bl > 0: out.append([Loc.t("BLEED x%d") % bl, "BLEED"])
	if has("WEAK"): out.append([Loc.t("WEAK %d") % int(debuffs["WEAK"]), "WEAK"])
	return out


func hero_chips() -> Array:
	var out: Array = []
	if shield > 0: out.append([Loc.t("SHIELD %d") % shield, "SHIELD"])
	if atk_turns > 0: out.append(["ATK +%d%% %d" % [roundi(atk_up * 100.0), atk_turns], "ATK_UP"])
	if counter_turns > 0: out.append([Loc.t("COUNTER %d") % counter_turns, "COUNTER"])
	return out
