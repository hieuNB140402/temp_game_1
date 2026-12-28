extends SceneTree
## Between two fights of a run nothing is read from the disk (PLAN Task 20.231): the Loading screen knows every enemy (RunFoes), what is beaten goes only when the next one
## comes in, and the hero is not built anew.
##   godot --headless --fixed-fps 60 --path . -s tests/test_run_ahead.gd

var passed: int = 0
var failed: int = 0
var em: Node


func chk(what: String, ok: bool) -> void:
	if ok: passed += 1
	else: failed += 1; print("FAIL ", what)


func _initialize() -> void:
	await process_frame
	em = root.get_node("ExpeditionManager")
	var sm: Node = root.get_node("SaveManager")
	sm.set("save_path", "user://run_ahead.dat"); sm.call("reset_save")
	(sm.get("data") as Dictionary)["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate() + ["RULES"]}
	_modes()
	_warm()
	await _hero()
	print("pass=%d fail=%d" % [passed, failed])
	quit(1 if failed > 0 else 0)


func _modes() -> void:
	for ch: int in range(1, 6):
		for st: int in ([1, 5, 10] if ch == 1 else [1, 5]):
			em.call("start_stage_expedition", ch, st)
			var all: Array = (em.get("nodes") as Array).map(func(n: Variant) -> String: return str((n as Dictionary).get("enemyId", ""))).filter(func(s: String) -> bool: return not s.is_empty())
			chk("%d-%d: every enemy is known, the first one first" % [ch, st], RunFoes.ahead(em) == Array(all, TYPE_STRING, &"", null))
	for sd: int in [3, 11, 29]:
		em.call("start_abyss", sd)
		var ab: AbyssRun = em.get("abyss") as AbyssRun
		for f: int in range(24):
			var was: Array = [ab.rng.state, ab.floor_num, ab.rules.size(), ab.new_rules.size()]
			var told: Array[String] = ab.peek(RunFoes.FLOORS)
			chk("Abyss %d, floor %d: looking ahead moves nothing" % [sd, f + 1], was == [ab.rng.state, ab.floor_num, ab.rules.size(), ab.new_rules.size()])
			em.call("advance_to_next_node")
			chk("... and tells the truth", str((em.call("get_current_node") as Dictionary)["enemyId"]) == told[0])
	em.call("start_survival", 5)
	var foes: Array[String] = RunFoes.ahead(em)
	for w: int in range(12):
		chk("Arena, wave %d: he was read" % (w + 1), str((em.call("get_current_node") as Dictionary)["enemyId"]) in foes)
		em.call("advance_to_next_node")
	em.call("start_bossrush", "normal", 4)
	chk("Boss Rush: every boss", RunFoes.ahead(em).size() >= 2)
	em.call("start_treasure", 1, 77)
	var tr: TreasureRun = em.get("treasure") as TreasureRun
	foes = RunFoes.ahead(em)
	chk("Treasure Hunt: the enemy of every room of the map", tr.rows().all(func(r: Variant) -> bool: return (r as Array).all(func(nd: Variant) -> bool: return not TreasureRun.ROLE.has(str((nd as Dictionary)["type"])) or str(tr.battle_cfg(nd as Dictionary)["enemyId"]) in foes)) and foes.size() > 1)


func _warm() -> void:
	em.call("start_stage_expedition", 1, 5)
	var ids: Array[String] = RunFoes.ahead(em)
	FxWarm.run(ids)
	chk("all of the run are kept", FxWarm._kept == ids and RigFile.room >= ids.size() + 2)
	FxWarm.ahead(em)
	chk("the beaten one stays while he falls", ids[0] in FxWarm._kept)
	FxWarm.enemy(ids[1])
	chk("... and goes as the next one comes in", not ids[0] in FxWarm._kept and ids.slice(1).all(func(i: String) -> bool: return i in FxWarm._kept))
	chk("the hero's own rig is never crowded out", RigFile.room >= ids.size() + 2)
	FxWarm.release(); RigFile.trim()
	chk("Home keeps none", FxWarm._kept.is_empty() and RigFile.room == RigFile.KEEP)


func _hero() -> void:
	var u: UnitActor = (load("res://scenes/battle/UnitActor.tscn") as PackedScene).instantiate() as UnitActor
	root.add_child(u)
	chk("nobody stands there yet", not UnitStance.stand_again(u, "hero_valeria_veyr", ""))
	u.setup_unit("hero_valeria_veyr", true, false)
	var rv: RigView = u.rig_view()
	var size: Vector2 = u.visual_root.scale
	u.set_pose("stunned"); u.rest_pose = "stunned"
	await process_frame
	chk("the same hero stands up again", UnitStance.stand_again(u, "hero_valeria_veyr", "") and u.rig_view() == rv and u.current_pose == "idle" and u.rest_pose == "idle" and u.visual_root.scale == size)
	chk("another one is built", not UnitStance.stand_again(u, "hero_aldric_veyr", ""))
	chk("her other form is built", not UnitStance.stand_again(u, "hero_valeria_veyr", "dark"))
	RigForm.wear(rv.rig, "dark")
	chk("changed, she stays as she is", UnitStance.stand_again(u, "hero_valeria_veyr", "dark") and u.rig_view() == rv and RigForm.worn(rv.rig) == "dark")
	u.set_pose("defeated")
	chk("the fallen one is built", not UnitStance.stand_again(u, "hero_valeria_veyr", "dark"))
	u.queue_free()
	await process_frame
