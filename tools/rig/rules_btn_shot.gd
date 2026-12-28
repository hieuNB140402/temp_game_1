extends "res://tools/rig/buttons_screens_base.gd"
## The rules button beside the "?" of the Perfect bar, its blinking dot, and the same after it was read (run it like buttons_screens_*.gd).
func _tag() -> String: return "rulesbtn"
func _groups() -> Array[String]: return ["modes"]

func _tap(c: Control) -> void:
	var at: Vector2 = root.get_screen_transform() * c.get_global_rect().get_center()
	for down: bool in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT; e.pressed = down; e.position = at; e.global_position = at
		Input.parse_input_event(e); await _wait(2)

func g_modes() -> void:
	var k: int = 1
	for s: Array in [["bossrush", func() -> void: em.call("start_bossrush", "CURSED")], ["bounty", func() -> void: em.call("start_bounty", 2)],
			["stage13", func() -> void: em.call("start_stage_expedition", 1, 3)], ["survival", func() -> void: em.call("start_survival", 41)]]:
		rich_save(); (s[1] as Callable).call()
		var scn: Node = keep((load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate())
		root.add_child(scn); current_scene = scn
		await _wait(150)
		var ov: ExpeditionOverlay = scn.find_children("*", "ExpeditionOverlay", true, false)[0] as ExpeditionOverlay
		var hud: BattleHUD = ov._hud as BattleHUD
		var btn: Button = hud.get_parent().find_child("RulesBtn", true, false) as Button
		snap(k, str(s[0])); k += 1
		print(s[0], " btn ", btn.is_visible_in_tree(), " ", btn.get_global_rect())
		if s[0] == "bossrush":
			for i: int in 14: await _wait(3); snap(50 + i, "blink")
		if btn.is_visible_in_tree():
			await _tap(btn); await _wait(15)
			print("  tap opens the rules ", hud.get_node_or_null("RunSheet") != null)
			if hud.get_node_or_null("RunSheet") != null: (hud.get_node("RunSheet") as RunSheet).close()
			await _wait(6); snap(k + 20, str(s[0]) + "_read")
		paused = false; em.set("active_run", false); scn.queue_free(); await _wait(4)
