extends SceneTree
## Skill levels (data/skill_tree.json `levels`, SkillTreeManager, SkillLevels): price, cap, save, and what a level does to every skill and in a real fight.
##   godot --headless --path . -s tests/test_skill_levels.gd        (prints SKILLLEVELTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var sm: Node
var stm: Node
var dm: Node
const ALDRIC: String = "hero_aldric_veyr"
const SAMURAI: String = "hero_hellfire_samurai"


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func _initialize() -> void:
	await process_frame
	sm = root.get_node("SaveManager"); stm = root.get_node("SkillTreeManager"); dm = root.get_node("DataManager")
	sm.set("save_path", "user://test_skill_levels.dat")
	sm.call("reset_save")
	_buying()
	_every_skill()
	_texts()
	await _fights()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_skill_levels.dat"))
	print("SKILLLEVELTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _buying() -> void:
	var cfg: Dictionary = dm.call("get_skill_levels")
	var steps: Array = cfg["goldPerAp"]
	chk("one price a level", steps.size() == int(cfg["max"]) - 1)
	var sid: String = "sk_aldric_combo"   # 3 AP, free from the start
	chk("a starter skill is level 1", int(stm.call("get_level", ALDRIC, sid)) == 1)
	chk("a locked skill is level 0 and has no price", int(stm.call("get_level", ALDRIC, "sk_aldric_heaven")) == 0 and int(stm.call("level_cost", ALDRIC, "sk_aldric_heaven")) == 0)
	sm.get("data")["currencies"]["gold"] = 10
	chk("no Gold, no level", not bool(stm.call("level_up", ALDRIC, sid)) and int(stm.call("get_level", ALDRIC, sid)) == 1 and int(sm.call("get_currency", "gold")) == 10)
	sm.get("data")["currencies"]["gold"] = 100000
	for i: int in range(steps.size()):
		var before: int = int(sm.call("get_currency", "gold"))
		chk("level %d is bought at its price" % (i + 2), bool(stm.call("level_up", ALDRIC, sid)) and before - int(sm.call("get_currency", "gold")) == int(steps[i]) * 3)
	chk("the top level sells nothing", int(stm.call("level_cost", ALDRIC, sid)) == 0 and not bool(stm.call("level_up", ALDRIC, sid)))
	stm.call("toggle_equip", ALDRIC, sid)
	chk("taking it out keeps the level", int(stm.call("get_level", ALDRIC, sid)) == int(cfg["max"]))
	sm.call("save_game"); sm.call("load_game")
	chk("the save keeps the level", int(stm.call("get_level", ALDRIC, sid)) == int(cfg["max"]))
	chk("another skill is untouched", int(stm.call("get_level", ALDRIC, "sk_aldric_ram")) == 1)


## Every skill of the three trees grows its main number at every level, and nothing it must not.
func _every_skill() -> void:
	for hid: String in [ALDRIC, SAMURAI, "hero_althea_cineris", "hero_valeria_veyr"]:
		var mech: Dictionary = (dm.call("get_hero", hid) as Dictionary).get("mechanicConfig", {})
		for n: Dictionary in (stm.call("get_tree_def", hid) as Dictionary)["nodes"]:
			var sk: Dictionary = dm.call("get_skill", str(n["skillId"]))
			var was: String = JSON.stringify(sk)
			var last: float = 0.0
			for lv: int in range(1, 6):
				var now: Dictionary = SkillLevels.at(sk, lv)
				var v: float = str(SkillTreeDetail.main_number(now, mech)[1]).to_float()
				chk("%s level %d is stronger" % [sk["id"], lv], v > last)
				last = v
				chk("%s level %d keeps AP and Break" % [sk["id"], lv], now["apCost"] == sk["apCost"] and now.get("breakDamage", 0) == sk.get("breakDamage", 0))
			chk("%s: the data itself is not changed" % sk["id"], JSON.stringify(dm.call("get_skill", str(n["skillId"]))) == was)


func _texts() -> void:
	var cfg: Dictionary = dm.call("get_skill_levels")
	for sid: String in cfg["textNumbers"]:
		var all: String = str((dm.call("get_skill", sid) as Dictionary).get("info", ""))
		for hid: String in [ALDRIC, SAMURAI, "hero_althea_cineris", "hero_valeria_veyr"]: all += SkillInfo.tree_desc(hid, sid, self)
		var first: String = str((cfg["textNumbers"][sid] as Array)[0])
		chk("%s: its text has the number that grows" % sid, all.contains(first))
		chk("%s: the text follows the level" % sid, SkillLevels.text(all, sid, 5) != all and SkillLevels.text(all, sid, 1) == all)


## The same blow in a real fight, level 1 and level 5: the damage is up by the factor.
func _fights() -> void:
	var stage: Dictionary = (dm.call("get_all_stages") as Array)[0]
	var node: Dictionary = {}
	for n: Variant in stage["nodes"] as Array:
		if str((n as Dictionary).get("type", "")) == "BATTLE": node = (n as Dictionary).duplicate(true); break
	node["hpScale"] = 200.0
	var got: Array[int] = []
	for lv: int in [1, 5]:
		SkillLevels.sim_level = lv
		var fsm := BattleFSM.new()
		fsm.auto_process = false
		root.add_child(fsm)
		fsm.start_expedition_node(ALDRIC, stage, node, RunEffects.build([], {}, "NONE"), {})
		fsm.force_crit_override = 0
		var guard: int = 0
		while fsm.current_state != BattleFSM.State.PLAYER_DECISION and guard < 5000: fsm.step_combat(20); guard += 1
		var hp: int = fsm.enemy_hp
		chk("the skill is accepted at level %d" % lv, fsm.submit_player_action("sk_aldric_ram"))
		while fsm.enemy_hp == hp and guard < 10000: fsm.step_combat(20); guard += 1
		got.append(hp - fsm.enemy_hp)
		fsm.queue_free()
		await process_frame
	SkillLevels.sim_level = 0
	var k: float = float(got[1]) / float(maxi(1, got[0]))
	print("level 1 hits for %d, level 5 for %d (x%.2f)" % [got[0], got[1], k])
	chk("level 5 hits about %.0f%% harder" % ((SkillLevels.factor(5) - 1.0) * 100.0), absf(k - SkillLevels.factor(5)) < 0.12)
