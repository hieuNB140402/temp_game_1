class_name WardenCombat
extends BastionCombat
## Althea Cineris's mechanic (heroes.json mechanic "warden", art_src/hero_althea/source/design.md), in the same slot and hooks as Aldric's
## (fsm.mech.hero); the Ward is BastionCombat's shield, Astral Might its Atk Up.
##   on her:        MOONWICK (0 to moonwickMax embers, each +moonwickDmg spell damage, kept through the fight), WARD (barrier HP), IRON VEIL
##                  (hits on her -veilCut), ASTRAL MIGHT
##   on the enemy:  HEXBURN (the shared BURN status: hexPctAtk of ATK a turn, hexTurns long, at most hexMax stacks), MOONMARK (one mark, to be set
##                  off by later skills), ENFEEBLE (it deals -enfeebleCut), FRACTURE (it takes +fractureTaken)
##   SPELLMIRROR (on her): for mirrorTurns enemy turns, at most mirrorMax times, a hit taken or a parry is answered by a beam (mirrorHit /
##                  mirrorParry ATK and Break)
## A skill's "warden" block (each key optional):
##   "heal": [share of max HP, more for each Moonwick spent, how many it may spend, Ward share for each]   "mirror": true
##   "detonateMark": [more damage, extra Break, AP back] on a marked enemy (the mark is used up)   "astralMight": [pct, her turns]
##   "spendMoonwick": [how many at most, more damage for each]   "detonateHexburn": more damage for each flame, which all go out
##   "renewCurses": turns (Enfeeble and Fracture, if they are on)
##   "hexburn": stacks   "moonwick": embers gained   "moonmark" / "enfeeble" / "fracture": turns   "ward": [share of max HP, enemy turns]
##   "ironVeil": enemy turns   "dmgIfHexburn": more damage on a burning enemy   "refreshHexburn": every stack back to its full time

var moonwick: int = 0
var veil_turns: int = 0
var mirror_turns: int = 0
var mirror_left: int = 0
var burning: int = 0   # Hexburn stacks as her turn began (boost has no fsm)


static func create(hero_data: Dictionary) -> BastionCombat:
	if str(hero_data.get("mechanic", "")) != "warden":
		return BastionCombat.create(hero_data)
	var w := WardenCombat.new()
	w.cfg = hero_data.get("mechanicConfig", {}) as Dictionary
	return w


func reset_for_enemy() -> void:
	super()
	moonwick = 0; veil_turns = 0; burning = 0; mirror_turns = 0; mirror_left = 0


static func hex_stacks(fsm: BattleFSM) -> int:
	var n: int = 0
	for s: Variant in fsm._statuses["enemy"]:
		if s is Dictionary and str((s as Dictionary).get("source", "")) == "warden": n += 1
	return n


func boost(skill: Dictionary) -> Dictionary:
	var b: Dictionary = skill.get("warden", {}) as Dictionary
	var m: float = 1.0 + float(cfg.get("moonwickDmg", 0.04)) * float(moonwick)
	if has("FRACTURE"): m *= 1.0 + float(cfg.get("fractureTaken", 0.15))
	if atk_turns > 0: m *= 1.0 + atk_up
	if b.has("detonateMark") and has("MOONMARK"): m *= 1.0 + float((b["detonateMark"] as Array)[0])
	if b.has("spendMoonwick"): m *= 1.0 + float((b["spendMoonwick"] as Array)[1]) * float(mini(moonwick, int((b["spendMoonwick"] as Array)[0])))
	if b.has("detonateHexburn"): m *= 1.0 + float(b["detonateHexburn"]) * float(burning)
	if burning > 0: m *= 1.0 + float(b.get("dmgIfHexburn", 0.0))
	if is_equal_approx(m, 1.0): return skill
	var s: Dictionary = skill.duplicate()
	s["damageMultiplier"] = float(s.get("damageMultiplier", 1.0)) * m
	return s


func after_skill(fsm: BattleFSM, skill: Dictionary) -> void:
	var b: Dictionary = skill.get("warden", {}) as Dictionary
	if b.is_empty(): return
	if bool(b.get("refreshHexburn", false)) and hex_stacks(fsm) > 0:
		for st: Variant in fsm._statuses["enemy"]:
			if st is Dictionary and str((st as Dictionary).get("source", "")) == "warden": (st as Dictionary)["duration"] = int(cfg.get("hexTurns", 2))
		applied.append("HEX_REFRESH")
	if b.has("spendMoonwick"): moonwick -= mini(moonwick, int((b["spendMoonwick"] as Array)[0]))
	if b.has("detonateHexburn") and hex_stacks(fsm) > 0:
		fsm._statuses["enemy"] = (fsm._statuses["enemy"] as Array).filter(func(st: Variant) -> bool: return not (st is Dictionary and str((st as Dictionary).get("source", "")) == "warden"))
		applied.append("HEX_BURST")
	if b.has("renewCurses"):
		for k: String in ["ENFEEBLE", "FRACTURE"]:
			if not has(k): continue
			debuffs[k] = maxi(int(debuffs[k]), int(b["renewCurses"]))
			if not applied.has("CURSES"): applied.append("CURSES")
	if b.has("detonateMark") and has("MOONMARK"):
		var dm: Array = b["detonateMark"] as Array
		debuffs.erase("MOONMARK")
		fsm._damage_enemy_break(int(dm[1]))
		applied.append("MARK_BURST")
		if int(dm[2]) > 0: fsm._set_player_ap(fsm.player_ap + int(dm[2])); ap_back = int(dm[2]); applied.append("AP")
	if b.has("heal"):
		var hl: Array = b["heal"] as Array
		var spent: int = mini(moonwick, int(hl[2]))
		moonwick -= spent
		fsm._heal_player(roundi(float(fsm.player_max_hp) * (float(hl[0]) + float(hl[1]) * float(spent))))
		if spent > 0: add_ward(fsm, float(hl[3]) * float(spent), 2)
	if bool(b.get("mirror", false)):
		mirror_turns = int(cfg.get("mirrorTurns", 2)); mirror_left = int(cfg.get("mirrorMax", 2)); applied.append("SPELLMIRROR")
	if b.has("astralMight"):
		var am: Array = b["astralMight"] as Array
		atk_up = maxf(atk_up if atk_turns > 0 else 0.0, float(am[0])); atk_turns = maxi(atk_turns, int(am[1])); atk_fresh = true; applied.append("ASTRAL_MIGHT")
	if int(b.get("hexburn", 0)) > 0: add_hexburn(fsm, int(b["hexburn"]))
	for k: String in ["moonmark", "enfeeble", "fracture"]:
		if int(b.get(k, 0)) > 0: _debuff(k.to_upper(), int(b[k]))
	if b.has("ward"): add_ward(fsm, float((b["ward"] as Array)[0]), int((b["ward"] as Array)[1]))
	if int(b.get("ironVeil", 0)) > 0:
		veil_turns = maxi(veil_turns, int(b["ironVeil"])); applied.append("IRON_VEIL")
	if int(b.get("moonwick", 0)) > 0: gain_moonwick(int(b["moonwick"]))
	burning = hex_stacks(fsm)


func gain_moonwick(n: int) -> void:
	var before: int = moonwick
	moonwick = mini(int(cfg.get("moonwickMax", 5)), moonwick + n)
	if moonwick > before: applied.append("MOONWICK")


func add_ward(fsm: BattleFSM, pct: float, turns: int) -> void:
	shield += roundi(float(fsm.player_max_hp) * pct)
	shield_max = maxi(shield_max, shield)
	shield_turns = maxi(shield_turns, turns)
	applied.append("WARD")


func add_hexburn(fsm: BattleFSM, stacks: int) -> void:
	var per: int = maxi(1, roundi(float(fsm.player_stats.get("attack", 0)) * float(cfg.get("hexPctAtk", 0.12))))
	var list: Array = fsm._statuses["enemy"] as Array
	for i: int in range(mini(stacks, int(cfg.get("hexMax", 3)) - hex_stacks(fsm))):
		list.append({"type": "BURN", "damagePerTurn": per, "duration": int(cfg.get("hexTurns", 2)), "source": "warden"})
	for st: Variant in list:   # a new flame feeds the old ones: they all last the full time again
		if st is Dictionary and str((st as Dictionary).get("source", "")) == "warden": (st as Dictionary)["duration"] = int(cfg.get("hexTurns", 2))
	applied.append("HEXBURN")


## The enemy's hit on her, after the formula: Enfeeble and Iron Veil cut it, then the Ward eats what it can.
func incoming(res: Dictionary, hp_before: int) -> Dictionary:
	var dmg: int = int(res.get("damage", 0))
	if dmg <= 0: return res
	var m: float = 1.0
	if has("ENFEEBLE"): m *= 1.0 - float(cfg.get("enfeebleCut", 0.2))
	if veil_turns > 0: m *= 1.0 - float(cfg.get("veilCut", 0.2))
	dmg = maxi(1, roundi(float(dmg) * m))
	var eaten: int = mini(shield, dmg)
	shield -= eaten
	dmg -= eaten
	var out: Dictionary = res.duplicate()
	out["damage"] = dmg; out["absorbed"] = eaten; out["hp"] = maxi(0, hp_before - dmg)
	return out


## The Spellmirror answers a hit taken or a parry at once, the parry harder.
func on_defense(fsm: BattleFSM, outcome: String) -> void:
	if mirror_left <= 0 or fsm.enemy_hp <= 0 or not outcome in ["HIT", "PARRY", "PERFECT_PARRY"]: return
	var v: Array = cfg.get("mirrorHit" if outcome == "HIT" else "mirrorParry", [0.6, 10]) as Array
	var res: Dictionary = CombatFormula.resolve_skill_hit(fsm.player_stats, boost({"id": "spellmirror", "name": "Spellmirror", "damageMultiplier": float(v[0]), "hits": 1}),
		fsm.enemy_data, fsm.enemy_hp, fsm.enemy_max_hp, fsm.enemy_phase, bool(fsm._stunned["enemy"]), fsm.force_crit_override, fsm.enemy_shield, fsm._enemy_p2_ratio)
	fsm.enemy_hp = int(res["hp"])
	fsm._damage_enemy_break(int(v[1]))
	mirror_left -= 1
	if mirror_left <= 0: mirror_turns = 0
	counters += 1
	last_counter = int(res["damage"])
	fsm._autoload("EventBus").emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)


func on_turn_end(from_player: bool) -> void:
	super(from_player)
	if from_player: return
	if veil_turns > 0: veil_turns -= 1
	if mirror_turns > 0:
		mirror_turns -= 1
		if mirror_turns <= 0: mirror_left = 0


func on_player_turn(fsm: BattleFSM) -> void:
	super(fsm)
	burning = hex_stacks(fsm)


func enemy_chips(fsm: BattleFSM) -> Array:
	var out: Array = []
	var hx: int = hex_stacks(fsm)
	if hx > 0: out.append(["x%d" % hx, "HEXBURN"])
	for k: String in ["MOONMARK", "ENFEEBLE", "FRACTURE"]:
		if has(k): out.append([str(int(debuffs[k])), k])
	return out


func hero_chips() -> Array:
	var out: Array = []
	if moonwick > 0: out.append(["x%d" % moonwick, "MOONWICK"])
	if shield > 0: out.append([str(shield), "WARD"])
	if veil_turns > 0: out.append([str(veil_turns), "IRON_VEIL"])
	if mirror_left > 0: out.append(["x%d" % mirror_left, "SPELLMIRROR"])
	if atk_turns > 0: out.append(["+%d%%" % roundi(atk_up * 100.0), "ASTRAL_MIGHT"])
	return out
