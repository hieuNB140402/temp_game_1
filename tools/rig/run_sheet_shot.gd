extends "res://tools/rig/buttons_screens_base.gd"
## The top band's scroll button and the sheet it opens in every mode, the Perfect counter and its sheet (run it like buttons_screens_*.gd).
func _tag() -> String: return "sheet"
func _groups() -> Array[String]: return ["modes", "perfect"]

func _tap(c: Control) -> void:
	var at: Vector2 = root.get_screen_transform() * c.get_global_rect().get_center()
	for down: bool in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT; e.pressed = down; e.position = at; e.global_position = at
		Input.parse_input_event(e); await _wait(2)

func _fight() -> BattleHUD:
	var scn: Node = keep((load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate())
	root.add_child(scn); current_scene = scn
	await _wait(60)
	return (scn.find_children("*", "ExpeditionOverlay", true, false)[0] as ExpeditionOverlay)._hud as BattleHUD

func _drop(hud: BattleHUD) -> void:
	paused = false; em.set("active_run", false); hud.get_parent().queue_free(); await _wait(4)

func g_modes() -> void:
	var k: int = 1
	var starts: Array = [["bossrush", func() -> void: em.call("start_bossrush", "CURSED")], ["survival", func() -> void: em.call("start_survival", 41)],
		["bounty", func() -> void: em.call("start_bounty", 2)], ["trial", func() -> void: em.call("start_trial", 10)], ["abyss", func() -> void: em.call("start_abyss", 5)]]
	for s: Array in starts:
		rich_save(); (s[1] as Callable).call()
		if s[0] == "abyss":
			for c: Dictionary in ModeCatalog.curses().slice(0, 5): (em.get("abyss") as AbyssRun).take_curse(str(c["id"]))
		for id: String in ["bl_iron_resolve"]: em.call("add_blessing", id)
		var hud: BattleHUD = await _fight()
		var ov: ExpeditionOverlay = hud.get_parent().find_children("*", "ExpeditionOverlay", true, false)[0] as ExpeditionOverlay
		if k == 1: snap(k, "band")
		await _tap(ov._rules_btn); await _wait(20)
		print("OPEN ", s[0], " ", hud.get_node_or_null("RunSheet") != null, " paused ", paused)
		k += 1; snap(k, str(s[0]))
		if hud.get_node_or_null("RunSheet") != null: await _tap(hud.get_node("RunSheet").find_child("CloseBtn", true, false) as Control)
		await _wait(4); print("SHUT ", hud.get_node_or_null("RunSheet") == null, " paused ", paused)
		await _drop(hud)

func g_perfect() -> void:
	rich_save(); em.call("start_stage_expedition", 1, 3)
	var hud: BattleHUD = await _fight()
	var bar: PerfectChainBar = hud.find_children("*", "PerfectChainBar", true, false)[0] as PerfectChainBar
	snap(11, "bar0")
	for i: int in 4: hud.fsm.mech.on_defense(hud.fsm, "PERFECT_PARRY")
	await _wait(60); snap(12, "bar4")
	hud.fsm.mech.on_defense(hud.fsm, "PERFECT_PARRY"); hud.fsm.mech.on_defense(hud.fsm, "PERFECT_PARRY"); await _wait(10); snap(13, "paid6")
	await _wait(50); await _tap(bar); await _wait(20)
	print("OPEN perfect ", hud.get_node_or_null("RunSheet") != null)
	snap(14, "perfect")
