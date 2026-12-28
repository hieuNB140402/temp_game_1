class_name CrimsonCombat
extends BastionCombat
## Valeria Veyr's mechanic (heroes.json mechanic "crimson", art_src/hero_valeria/source/design.md), in the same slot and hooks as Aldric's (fsm.mech.hero):
##   CRIMSON MARK (on the enemy, at most markMax): each one bleeds markPctAtk of ATK as the enemy's turn starts; it never fades, only her heavy skills
##       spend it. A Mark is a BLEED status with source "crimson". Every parry puts on parryMarks and adds parryBreak to the gauge.
##   CORRUPTED FORM ("dark"): she deals +dealt, every attack heals steal of her max HP, and she takes +taken, to the end of the run. She enters it with Ashen Awakening, or by
##       herself (the same scene, then her turn goes on) once her HP is at atHp of its maximum; once in it the skill is locked (locks).
##       The change takes her HP down to atHp of its maximum, and no heal lifts it over that again (heal_room), nor while she waits at that edge to change;
##       what a heal has left over adds to the form's damage, up to dealtMax (take_heal).
## A skill's "crimson" block (each key optional):
##   "mark": Marks put on   "markIfParried": more after a parry in the last enemy turn   "breakIfParried": this share of its Break again after a parry
##   "breakPctIfMarks": [n, share] more Break with n Marks on   "breakIfMarks": [n, Break]   "weak": turns   "apIfMarked": AP back on a marked enemy
##   "dmgPerMark": more damage for each Mark, none spent   "spendIgnoreDef": [defence ignored, extra Break] for one Mark
##   "spendMarks": [how many at most, more damage each, heal each (share of max HP)]   "spendAll": [more damage each, Break each]   "awaken": true

const AWAKEN: String = "sk_valeria_awaken"

var marks: int = 0          # kept beside the statuses for boost(), which has no fsm
var dark: bool = false
var dealt: float = 0.0      # the form's extra damage (it starts higher with the skill's level and grows with the healing she cannot use)
var _paying: bool = false   # the change is taking her HP down just now
var _again: bool = false    # she changed by herself: her turn goes on after it


static func create(hero_data: Dictionary) -> BastionCombat:
	if str(hero_data.get("mechanic", "")) != "crimson": return WardenCombat.create(hero_data)
	var c := CrimsonCombat.new()
	c.cfg = hero_data.get("mechanicConfig", {}) as Dictionary
	return c


func reset_for_enemy() -> void:
	super()
	marks = 0   # the Marks fell with the enemy; the form stays


func form(key: String) -> float: return float((cfg.get("dark", {}) as Dictionary).get(key, 0.0))


static func mark_count(fsm: BattleFSM) -> int:
	var n: int = 0
	for s: Variant in fsm._statuses["enemy"]:
		if s is Dictionary and str((s as Dictionary).get("source", "")) == "crimson": n += 1
	return n


func add_marks(fsm: BattleFSM, n: int) -> void:
	var per: int = maxi(1, roundi(float(fsm.player_stats.get("attack", 0)) * float(cfg.get("markPctAtk", 0.05))))
	n = mini(n, int(cfg.get("markMax", 5)) - mark_count(fsm))
	for i: int in range(n): (fsm._statuses["enemy"] as Array).append({"type": "BLEED", "damagePerTurn": per, "duration": 9999, "source": "crimson"})
	marks = mark_count(fsm)
	if n > 0: applied.append("CRIMSON_MARK")


func spend_marks(fsm: BattleFSM, n: int) -> int:
	var list: Array = fsm._statuses["enemy"] as Array
	var gone: int = 0
	for i: int in range(list.size() - 1, -1, -1):
		if gone < n and list[i] is Dictionary and str((list[i] as Dictionary).get("source", "")) == "crimson": list.remove_at(i); gone += 1
	marks = mark_count(fsm)
	return gone


func boost(skill: Dictionary) -> Dictionary:
	var b: Dictionary = skill.get("crimson", {}) as Dictionary
	var m: float = 1.0 + (dealt if dark else 0.0)
	if marks > 0:
		m *= 1.0 + float(b.get("dmgPerMark", 0.0)) * float(marks)
		if b.has("spendMarks"): m *= 1.0 + float((b["spendMarks"] as Array)[1]) * float(mini(marks, int((b["spendMarks"] as Array)[0])))
		if b.has("spendAll"): m *= 1.0 + float((b["spendAll"] as Array)[0]) * float(marks)
	if is_equal_approx(m, 1.0) and not (marks > 0 and b.has("spendIgnoreDef")): return skill
	var s: Dictionary = skill.duplicate()
	s["damageMultiplier"] = float(s.get("damageMultiplier", 1.0)) * m
	if marks > 0 and b.has("spendIgnoreDef"): s["ignoreDefRatio"] = minf(1.0, float(s.get("ignoreDefRatio", 0.0)) + float((b["spendIgnoreDef"] as Array)[0]))
	return s


func after_skill(fsm: BattleFSM, skill: Dictionary) -> void:
	if dark and float(skill.get("damageMultiplier", 0.0)) > 0.0: fsm._heal_player(roundi(float(fsm.player_max_hp) * form("steal")))
	var b: Dictionary = skill.get("crimson", {}) as Dictionary
	if b.is_empty(): return
	var n: int = mark_count(fsm)   # the conditions look at the enemy as the skill landed
	var own: float = float(skill.get("breakDamage", 0))
	var more: float = own * float(b.get("breakIfParried", 0.0)) if parried_last else 0.0
	if b.has("breakPctIfMarks") and n >= int((b["breakPctIfMarks"] as Array)[0]): more += own * float((b["breakPctIfMarks"] as Array)[1])
	if b.has("breakIfMarks") and n >= int((b["breakIfMarks"] as Array)[0]): more += float((b["breakIfMarks"] as Array)[1])
	if b.has("spendIgnoreDef") and spend_marks(fsm, 1) > 0: more += float((b["spendIgnoreDef"] as Array)[1])
	if b.has("spendAll"): more += float((b["spendAll"] as Array)[1]) * float(spend_marks(fsm, n))
	if b.has("spendMarks"):
		var sm: Array = b["spendMarks"] as Array
		var gone: int = spend_marks(fsm, int(sm[0]))
		if gone > 0 and float(sm[2]) > 0.0: fsm._heal_player(roundi(float(fsm.player_max_hp) * float(sm[2]) * float(gone)))
	if more > 0.0: fsm._damage_enemy_break(roundi(more))
	if int(b.get("apIfMarked", 0)) > 0 and n > 0:
		fsm._set_player_ap(fsm.player_ap + int(b["apIfMarked"])); ap_back = int(b["apIfMarked"]); applied.append("AP")
	var put: int = int(b.get("mark", 0)) + (int(b.get("markIfParried", 0)) if parried_last else 0)
	if put > 0: add_marks(fsm, put)
	if int(b.get("weak", 0)) > 0: _debuff("WEAK", int(b["weak"]))
	if bool(b.get("awaken", false)) and not dark:
		dark = true; dealt = form("dealt") * float(b.get("awakenK", 1.0)); applied.append("CORRUPTED")
		if fsm.player_hp > edge(fsm):
			fsm.player_hp = edge(fsm); _paying = true
			fsm._autoload("EventBus").emit_signal("unit_hp_changed", true, fsm.player_hp, fsm.player_max_hp)
			_paying = false


## The form lasts to the end of the run: RunCarry takes it into the next fight. What she was healed on the way over the edge counts as any other heal.
func carried() -> Dictionary: return {"dark": dark, "dealt": dealt}


func carry_on(fsm: BattleFSM, was: Dictionary) -> void:
	if not bool(was.get("dark", false)): return
	dark = true; dealt = float(was.get("dealt", form("dealt")))
	var spare: int = fsm.player_hp - edge(fsm)
	if spare > 0:
		fsm.player_hp = edge(fsm); take_heal(fsm, spare)


func pays_hp() -> bool: return _paying
func edge(fsm: BattleFSM) -> int: return maxi(1, int(float(fsm.player_max_hp) * form("atHp")))


func heal_room(fsm: BattleFSM) -> int:
	if not dark and (fsm.player_hp <= 0 or fsm.player_hp > edge(fsm)): return super(fsm)
	return maxi(0, edge(fsm) - fsm.player_hp)


## What a heal cannot give her in the form makes her blows heavier: each 1% of her max HP over the edge = overheal x 1% more damage, dealtMax in all.
func take_heal(fsm: BattleFSM, amount: int) -> int:
	var in_hp: int = mini(amount, heal_room(fsm))
	if dark and amount > in_hp: dealt = maxf(dealt, minf(form("dealtMax"), dealt + form("overheal") * float(amount - in_hp) / float(fsm.player_max_hp)))
	return in_hp


## The enemy's hit on her: Weak cuts it, the corrupted form lets more through.
func incoming(res: Dictionary, hp_before: int) -> Dictionary:
	if dark and int(res.get("damage", 0)) > 0:
		res = res.duplicate(); res["damage"] = roundi(float(res["damage"]) * (1.0 + form("taken")))
		res["hp"] = maxi(0, hp_before - int(res["damage"]))
	return super(res, hp_before)


func on_defense(fsm: BattleFSM, outcome: String) -> void:
	if not outcome in ["PARRY", "PERFECT_PARRY"]: return
	parried_last = true
	if fsm.enemy_hp <= 0: return
	add_marks(fsm, int(cfg.get("parryMarks", 1)))
	fsm._damage_enemy_break(int(cfg.get("parryBreak", 0)))


func on_player_turn(fsm: BattleFSM) -> void:
	super(fsm)
	marks = mark_count(fsm)


## Ashen Awakening is of no use to her once she has changed.
func locks(skill: Dictionary) -> bool: return dark and bool((skill.get("crimson", {}) as Dictionary).get("awaken", false))


## With that much HP she changes as her turn begins.
func wakes(fsm: BattleFSM, hp: int) -> bool: return not dark and not _again and hp > 0 and hp <= edge(fsm)


## Her HP is at the edge as her turn begins: she changes by herself. True = the turn starts with the scene (BattleFSM).
func turn_scene(fsm: BattleFSM) -> bool:
	if not wakes(fsm, fsm.player_hp): return false
	_again = true
	fsm._active_skill = SkillLevels.of(str(fsm.hero_data.get("id", "")), AWAKEN)
	fsm._flags["impactDone"] = false
	fsm.change_state(BattleFSM.State.PLAYER_ACTION)
	fsm._autoload("EventBus").emit_signal.call_deferred("player_action_started", str(fsm._active_skill.get("name", "")), false)   # a new fight builds her figure after its first turn has begun: the scene is played on that one
	return true


func consume_extra_action() -> bool:
	var a: bool = _again and dark
	if a: _again = false
	return a
