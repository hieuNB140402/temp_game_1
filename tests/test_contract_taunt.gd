extends "res://tests/test_fight_flow.gd"
## Who keeps turning the Blood Contract down is mocked by the skull (ContractTaunt), by finger: from the third refusal on, never twice running, never with the same line;
## each way out of it leads where it says. BLADE_LANG=<code> checks the words' room in that language.
##   godot --headless --fixed-fps 60 --path . -s tests/test_contract_taunt.gd        (prints TAUNTTEST pass=N fail=M)


func _initialize() -> void: _go.call_deferred()


func _tap_at(at: Vector2) -> void:
	_touch(0, root.get_final_transform() * at, true); await _frames(3)
	_touch(0, root.get_final_transform() * at, false); await _frames(3)


func _tap(c: Control) -> void: await _tap_at(c.get_global_rect().get_center())
func _dlg() -> ContractTaunt: return hud.get_node_or_null("ContractTaunt") as ContractTaunt
func _pick(id: String) -> Control: return hud._exp_overlay._sheet.find_child("Bless_" + id, true, false) as Control
func _started() -> bool: return not hud._exp_overlay._sheet.is_open() and _dlg() == null and str(fsm.enemy_data.get("id", "")) != ""


## The elite node of a stage, its contracts dealt.
func _offer() -> void:
	em.call("start_stage_expedition", 1, 1)
	if current_scene != null: current_scene.queue_free(); current_scene = null; await _frames(3)
	var last: int = (em.get("nodes") as Array).size() - 1
	em.set("node_index", last); em.set("contract_prompted_for_node", -1)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	await _frames(20); _take(sc); await _frames(60)


func _say(n: int, quiet: bool = false) -> void:   # n refusals so far, and the next one is sure to be mocked
	ContractTaunt.book()["n"] = n; ContractTaunt.book()["quiet"] = quiet
	(ContractTaunt.cfg())["chance"] = 1.0


func _go() -> void:
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	sm.set("save_path", "user://contract_taunt_test.dat")
	var d: Dictionary = sm.call("create_default_save")
	d["tutorial"]["step"] = "DONE"; d.erase("contractRefusals")
	var lang: String = Loc.sanitize(OS.get_environment("BLADE_LANG"))
	d["settings"]["language"] = lang; sm.set("data", d); Loc.set_language(lang)
	var asked: float = float(ContractTaunt.cfg()["chance"])
	_rule(asked)
	await _offer()
	_say(0)
	ok(_pick("decline") != null and _pick("ct_blood_bounty") != null, "the contracts are dealt")
	await _tap(_pick("decline")); await _frames(60)
	ok(_dlg() == null and _started(), "the first refusal: the fight begins")
	await _offer(); _say(2)
	await _tap(_pick("decline")); await _frames(60)
	ok(_dlg() != null, "the third one is mocked")
	if _dlg() == null: _end(); return
	_room()
	ok(em.get("active_contract").is_empty() and hud.get_node("PauseMenu") != null, "nothing is signed")
	await _tap(_dlg().find_child("RefuseBtn", true, false) as Control); await _frames(60)
	ok(_started(), "JUST FIGHT: the fight begins")
	ok(await _ready_to_act(), "and the hero has his turn")
	await _offer(); _say(5, true)
	await _tap(_pick("decline")); await _frames(60)
	ok(_dlg() == null and _started(), "never twice running")
	await _offer(); _say(5)
	await _tap(_pick("decline")); await _frames(60)
	await _tap(_dlg().find_child("SignBtn", true, false) as Control); await _frames(60)
	ok(_dlg() == null and hud._exp_overlay._sheet.is_open() and _pick("ct_blood_bounty") != null, "LOOK AGAIN deals them again")
	await _tap(_pick("ct_blood_bounty")); await _frames(60)
	ok(str((em.get("active_contract") as Dictionary).get("id", "")) == "ct_blood_bounty" and _started(), "and one can be signed")
	ok(int(ContractTaunt.book()["n"]) == 0, "which wipes the count")
	for way: String in ["X", "outside", "back"]:
		await _offer(); _say(5)
		await _tap(_pick("decline")); await _frames(60)
		ok(_dlg() != null, "%s: it speaks" % way)
		if _dlg() == null: continue
		match way:
			"X": await _tap(_dlg()._close)
			"outside": await _tap_at(Vector2(540.0, 60.0))
			"back": hud._pause.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
		await _frames(60)
		ok(_dlg() == null and _started() and not paused, "%s: one touch and the fight begins, no pause menu" % way)
	(ContractTaunt.cfg())["chance"] = asked
	_end()


## The counting by itself, over many refusals.
func _rule(chance: float) -> void:
	ContractTaunt.rng.seed = 7
	var said: int = 0; var could: int = 0; var last: String = ""; var was: bool = false; var ids: Dictionary = {}
	for i: int in range(3000):
		var line: Dictionary = ContractTaunt.refused()
		if i < 2: ok(line.is_empty(), "refusal %d is let pass" % (i + 1))
		elif not was: could += 1
		if not line.is_empty():
			if was or str(line["id"]) == last: ok(false, "twice running, or the same line again: %s" % line["id"])
			said += 1; last = str(line["id"]); ids[last] = true
		was = not line.is_empty()
	ok(absf(float(said) / float(could) - chance) < 0.04, "about %.0f%% of them are mocked (%d of %d)" % [chance * 100.0, said, could])
	ok(ids.size() == (ContractTaunt.cfg()["lines"] as Array).size(), "every line is heard")
	ContractTaunt.signed()
	ok(int(ContractTaunt.book()["n"]) == 0, "a signed contract starts the count again")


## Every line stands whole on the board, and the board on the screen.
func _room() -> void:
	var t: ContractTaunt = _dlg(); var l: Label = t.find_child("Line", true, false) as Label
	for d: Dictionary in ContractTaunt.cfg()["lines"] as Array:
		l.text = str(d["text"])
		ok(l.get_line_count() <= 2, "%s: %d lines" % [d["id"], l.get_line_count()])
	ok(t.get_viewport_rect().encloses(t._card.get_global_rect()), "the board is on the screen")
	for id: String in ["RefuseBtn", "SignBtn"]:
		var b: SlateButton = t.find_child(id, true, false) as SlateButton
		ok(b.label.get_combined_minimum_size().x <= b.size.x - 40.0, "%s: its words fit (%.0f in %.0f)" % [id, b.label.get_combined_minimum_size().x, b.size.x])
	ok(absf((t.find_child("RefuseBtn", true, false) as Control).size.x - (t.find_child("SignBtn", true, false) as Control).size.x) <= 2.0, "both buttons are one size")


func _end() -> void:
	print("TAUNTTEST pass=%d fail=%d" % [checks - fails, fails])
	quit(1 if fails > 0 else 0)
