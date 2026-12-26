extends SceneTree
## Who stands where in the campaign (the owner, 2026-12-26; tools/sim/stage_foes.py): fixed, no enemy twice in a stage, two stages in a row share none; the modes still read rank A numbers.
##   godot --headless --path . -s tests/test_stage_foes.gd

var bad: int = 0


func chk(what: String, ok: bool) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok: bad += 1


func _initialize() -> void:
	await process_frame
	await process_frame
	var dm: Node = root.get_node("DataManager")
	var em: Node = root.get_node("ExpeditionManager")
	var rank: Callable = func(id: String) -> String: return str((dm.call("get_enemy", id) as Dictionary).get("rank", ""))
	var before: Array = []
	var twice: Array = []; var again: Array = []; var moved: Array = []; var wrong: Array = []; var soft: Array = []; var last_a: Dictionary = {}; var close: Array = []
	var i: int = 0
	for st: Dictionary in dm.call("get_all_stages"):
		var key: String = "%d-%d" % [int(st["chapter"]), int(st["stage"])]
		var fights: Array = (st["nodes"] as Array).filter(func(n: Dictionary) -> bool: return str(n["type"]) == "BATTLE")
		var ids: Array = fights.map(func(n: Dictionary) -> String: return str(n["enemyId"]))
		for id: String in ids:
			if ids.count(id) > 1: twice.append(key)
			if before.has(id): again.append("%s %s" % [key, id])
			if rank.call(id) == "A":
				if last_a.has(id) and i - int(last_a[id]) < 2: close.append(key)
				last_a[id] = i
		for run: int in 3:
			em.call("start_stage_expedition", int(st["chapter"]), int(st["stage"]))
			if (em.get("nodes") as Array).filter(func(n: Dictionary) -> bool: return str(n["type"]) == "BATTLE").map(func(n: Dictionary) -> String: return str(n["enemyId"])) != ids: moved.append(key)
		for n: Dictionary in fights:
			var ordinary: bool = rank.call(ids[ids.size() - 1]) == "A"   # no boss ends it
			var b: bool = rank.call(str(n["enemyId"])) == "B"
			if n.has("enemyPool") or b != (str(n["role"]) == "NORMAL" or (str(n["role"]) == "ELITE" and ordinary)): wrong.append(key)
			if str(n["role"]) == "ELITE":
				if b and not n.has("guard"): wrong.append(key + " guard")
				if int(n["shieldLayers"]) < 1: soft.append(key)
		before = ids; i += 1
	em.set("active_run", false)
	chk("30 stages, no enemy twice in one %s" % str(twice), i == 30 and twice.is_empty())
	chk("two stages in a row share no enemy %s" % str(again), again.is_empty())
	chk("Malvok and Vaelor take turns %s" % str(close), close.is_empty() and last_a.size() == 2)
	chk("a run meets exactly who the data names, every time %s" % str(moved), moved.is_empty())
	chk("rank B in the normal fights and as the elite of an ordinary stage, rank A before a boss %s" % str(wrong), wrong.is_empty())
	chk("every elite has a shield %s" % str(soft), soft.is_empty())
	chk("1-1 opens with the Gravelayer", str(((dm.call("get_stage", 1, 1) as Dictionary)["nodes"] as Array)[0]["enemyId"]) == "enemy_gravelayer")
	var e: Dictionary = ModeScale.role_node(dm.call("get_stage", 2, 1) as Dictionary, "ELITE")
	var g: Dictionary = ModeScale.node_at("ELITE", "enemy_malvok", ModeScale.stage_index("2:1"))
	chk("the modes read the rank A numbers of an elite place (2-1: x4.14 / x2.01)", is_equal_approx(float(g["hpScale"]), 4.14) and is_equal_approx(float(g["atkScale"]), 2.01) and not is_equal_approx(float(e["hpScale"]), 4.14))
	var m: Dictionary = ModeScale.best_node("enemy_malvok", dm.call("get_stage", 3, 4)); var v: Dictionary = ModeScale.best_node("enemy_vaelor", dm.call("get_stage", 3, 4))
	chk("Malvok and Vaelor are as strong as each other in the modes (%s)" % str(m), m == v and str(m["stage"]) == "3:4" and str(m["role"]) == "BOSS")
	print("test_stage_foes: %s" % ("ALL PASS" if bad == 0 else "%d FAILED" % bad))
	quit(1 if bad else 0)
