class_name TutorialNeeds
extends RefCounted
## What a lesson of the teaching fight needs before it can be done: the Break bar where it should be, an enemy who still stands, the AP. Without it a lesson could never end:
## a player who parries well staggered him before his time, and then the bar took nothing for two turns and EXECUTE never came.

const EARLY_CAP: int = 75         # % of the bar, until the lesson that breaks him


## As the hero's turn begins, or a `tell` has been read.
static func meet(c: TutorialCoach, s: Dictionary) -> void:
	var f: BattleFSM = c.fsm
	var down: bool = bool(f._stunned["enemy"])
	if bool(s.get("breaks", false)) and not down:
		var least: int = roundi(float(f.enemy_max_break) * float(TutorialCoach.cfg()["breakAt"]))
		f.mech.break_immune = 0
		c._emit("enemy_break_immune_changed", [0])
		if f.enemy_break < least: f.enemy_break = least; c._emit("enemy_break_changed", [least, f.enemy_max_break])
	elif "EXECUTE" in (s["press"] as Array) and not down:   # it must be there, whatever has happened
		f.mech.break_immune = 0
		f._damage_enemy_break(f.enemy_max_break)
	if f.enemy_hp < f.enemy_max_hp * 3 / 10: f.enemy_hp = f.enemy_max_hp * 3 / 10; c._emit("unit_hp_changed", [false, f.enemy_hp, f.enemy_max_hp])
	_afford(c, s)


## He can always pay for what the lesson asks.
static func _afford(c: TutorialCoach, s: Dictionary) -> void:
	var need: int = 0
	for k: Variant in s["press"]:
		if c._hud._skill_btn_map.has(str(k)): need = maxi(need, c.fsm.skill_cost((c._hud._skill_btn_map[str(k)] as Dictionary)["skill"] as Dictionary))
		elif str(k) == "SKILLS": need = 4
	if c.fsm.player_ap < need: c.fsm._set_player_ap(need)


## Every frame: he is not staggered before the lesson that breaks him.
static func hold_break(c: TutorialCoach) -> void:
	var steps: Array = TutorialCoach.cfg()["steps"] as Array
	for i: int in range(c.index, steps.size()):
		if not bool((steps[i] as Dictionary).get("breaks", false)): continue
		var most: int = c.fsm.enemy_max_break * EARLY_CAP / 100
		if c.fsm.enemy_break > most and c.fsm.enemy_break < c.fsm.enemy_max_break and i > c.index: c.fsm.enemy_break = most; c._emit("enemy_break_changed", [most, c.fsm.enemy_max_break])
		return
