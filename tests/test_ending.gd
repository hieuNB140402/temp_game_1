extends SceneTree
## The ending of the campaign (Ending, PLAN Task 20.164): it follows the first win of 5-5 only, with what was won in the save before it begins; SKIP asks once; an old save that has 5-5
## is not made to see it and finds it in the chronicle; every scene has its art, its lines in Vietnamese and a beat longer than its voice; four heroes, each a part of his own.
##   godot --headless --fixed-fps 60 --path . -s tests/test_ending.gd        (prints ENDTEST pass=N fail=M)
const PATH: String = "user://test_ending.dat"
var ok: int = 0
var bad: int = 0
var sm: Node
var em: Node


func chk(what: String, good: bool) -> void:
	if good: ok += 1
	else:
		bad += 1
		print("FAIL ", what)


func frames(n: int) -> void:
	for _i: int in n: await process_frame


func until(what: Callable, n: int = 1500) -> bool:
	for _i: int in n:
		if bool(what.call()): return true
		await process_frame
	return false


func tap(at: Vector2) -> void:
	for down: bool in [true, false]:
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_LEFT; ev.pressed = down; ev.position = at; ev.global_position = at
		root.push_input(ev, true)
		await process_frame


func _initialize() -> void:
	await process_frame
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	sm.set("save_path", PATH)
	data()
	await first_win()
	await second_win()
	await again()
	for s: String in ["", ".tmp", ".bak", ".bad"]: DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH + s))
	print("ENDTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func data() -> void:
	var vi: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/i18n/vi_tutorial.json")) as Dictionary
	var heroes: Array = Ending.PARTS.keys()
	chk("every hero has an ending", (JSON.parse_string(FileAccess.get_file_as_string("res://data/heroes.json")) as Dictionary)["heroes"].all(func(h: Dictionary) -> bool: return heroes.has(str(h["id"]))))
	var ids: Dictionary = {}
	for h: String in heroes:
		for id: String in Ending.PARTS[h]: ids[id] = true
		var last: Dictionary = Cutscene.scenes()[(Ending.PARTS[h] as Array).back()] as Dictionary
		chk("%s ends with the name of the game" % h, ((last["beats"] as Array).back()["cues"] as Array).any(func(c: Dictionary) -> bool: return c.has("title")))
		chk("%s stands in it" % h, (last["men"] as Array).any(func(m: Dictionary) -> bool: return str(m["unit"]) == h))
	for id: String in ids:
		var beats: Array = Cutscene.scenes()[id]["beats"] as Array
		for i: int in beats.size():
			var b: Dictionary = beats[i] as Dictionary
			for c: Dictionary in b["cues"]:
				if c.has("fx"): chk("%s: %s is there" % [id, c["fx"]], ResourceLoader.exists("res://assets/sprites/vfx/%s/sheet.png" % str(c["fx"])))
				chk("%s %d: a cue falls inside its beat" % [id, i], float(c["t"]) <= float(b["secs"]))
			if not b.has("say"): continue
			chk("Vietnamese: %s" % b["say"], JSON.stringify(vi).contains(JSON.stringify(b["say"])))
			var voice: String = Cutscene.VOICE % [id, i + 1]
			chk("%s is read" % voice, ResourceLoader.exists(voice) and (load(voice) as AudioStream).get_length() - 0.6 + Cutscene.VOICE_AT < float(b["secs"]))


## A won 5-5 with hero `h`, `had`: it was won before.
func win(h: String, had: bool) -> BattleHUD:
	sm.call("reset_save")
	var d: Dictionary = sm.get("data") as Dictionary
	d["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate()}
	d["roster"]["selectedHeroId"] = h
	if had: d["progression"]["clearedStages"]["5:5"] = true
	em.call("start_stage_expedition", 5, 5)
	var last: int = (em.get("nodes") as Array).size() - 1
	em.set("node_index", last); em.set("contract_prompted_for_node", last)
	change_scene_to_file("res://scenes/battle/BattleScene.tscn")
	await frames(3)
	var hud: BattleHUD = current_scene.get_node("HUD") as BattleHUD
	await until(func() -> bool: return not hud.fsm.stage_data.is_empty() and hud.fsm.enemy_hp > 0)
	await frames(10)
	hud.fsm.change_state(BattleFSM.State.BATTLE_VICTORY)
	await frames(8)
	return hud


func first_win() -> void:
	var was: int = 0
	var hud: BattleHUD = await win("hero_valeria_veyr", false)
	var e: Ending = hud.get_node_or_null("Ending") as Ending
	chk("the first win of 5-5 has its ending", e != null)
	if e == null: return
	chk("... before the result", not hud.modal_overlay.visible)
	was = int(sm.call("get_currency", "gold"))
	sm.call("load_game")   # the game is closed in the middle of it
	chk("what was won is in the save already", was > 0 and int(sm.call("get_currency", "gold")) == was and (sm.get("data")["progression"]["clearedStages"] as Dictionary).has("5:5"))
	await until(func() -> bool: return e.scene != null and e.scene.beat >= 0)
	await frames(30)
	chk("the morning first", e.scene._id == "end_morning")
	await tap(e.scene.skip_btn.get_global_rect().get_center())
	await frames(20)
	root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await frames(5)
	chk("the phone's Back changes nothing under the question", e.board != null and root.find_children("*", "StoryBoard", true, false).size() == 1 and not root.find_children("*", "PauseMenu", true, false).any(func(p: Node) -> bool: return (p as PauseMenu)._overlay != null and (p as PauseMenu)._overlay.visible))
	chk("SKIP asks", e.board != null and e.board.buttons.size() == 2)
	await tap(e.board.buttons[0].get_global_rect().get_center())
	await frames(5)
	chk("... and it goes on", e.board == null and e.scene != null and e.scene.is_processing())
	var seen: Array[String] = []
	var named: Array[bool] = [false]
	for _i: int in 6000:   # by taps to the end
		if not is_instance_valid(e) or e.scene == null and hud.modal_overlay.visible: break
		if e.scene != null:
			if not seen.has(e.scene._id): seen.append(e.scene._id)
			if is_instance_valid(e._name): named[0] = true
			if e.scene._t > 0.6 and _i % 20 == 0: await tap(Vector2(400, 1500))
		await process_frame
	chk("all of her scenes in their order %s" % str(seen), seen == (Ending.PARTS["hero_valeria_veyr"] as Array))
	chk("the name of the game was shown", named[0])
	await frames(40)
	chk("then the result, with the fight behind it", hud.modal_overlay.visible and not hud.has_node("Ending") and (hud.enemy_actor.get_parent() as CanvasItem).visible)
	chk("nothing paid twice", int(sm.call("get_currency", "gold")) == was)


func second_win() -> void:
	var hud: BattleHUD = await win("hero_aldric_veyr", true)
	chk("a save that has 5-5 is not made to see it", not hud.has_node("Ending") and hud.modal_overlay.visible)


func again() -> void:
	var page := ArchiveChronicle.new()
	var host := Control.new()
	host.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(host); host.add_child(page)
	page.open_for("CHRONICLE")
	await frames(20)
	page.open_chapter(1); await frames(3)
	chk("no ending at another passage", page.find_child("EndingButton", true, false) == null)
	page.open_chapter(5); page.read(4); await frames(5)
	var b: Button = page.find_child("EndingButton", true, false) as Button
	chk("the chronicle shows it at 5-5", b != null and b.is_visible_in_tree())
	if b == null: return
	b.pressed.emit()
	await frames(5)
	var e: Ending = page.get_node_or_null("Ending") as Ending
	chk("it plays over the page", e != null)
	await until(func() -> bool: return e.scene != null and e.scene.beat >= 0)
	await frames(30)
	for _i: int in 2: root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)   # as the phone sends it: to the whole tree
	await frames(20)
	chk("Back asks, the page stays", e.board != null and e.board.is_inside_tree() and not page.is_queued_for_deletion())
	await tap(e.board.buttons[1].get_global_rect().get_center())
	chk("skipped: the page is there again", await until(func() -> bool: return not page.has_node("Ending"), 200))
	host.queue_free()
