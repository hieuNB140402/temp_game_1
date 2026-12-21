extends SceneTree
## Demo capture of the redesign's Phase 2 (PLAN Task 19.2), run on a copy:
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s res://tools/rig/balance_shot.gd -- <out dir> <scenes: immune,blessings,crossroads>
## immune: the battle screen with the enemy's Break gauge part full and then dimmed by the 2-turn immunity after a Stagger; blessings: the pick sheet with one card
## of each rarity; crossroads: the Ashen Crossroads event.

var out: String = ""


func _snap(name: String) -> void:
	root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, name])


func _wait(n: int) -> void:
	for i: int in range(n): await process_frame


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	var which: PackedStringArray = (args[1] if args.size() > 1 else "immune,blessings,crossroads").split(",")
	DirAccess.make_dir_recursive_absolute(out)
	await _wait(2)
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://balance_shot_tmp.dat"
	sm.reset_save()
	sm.data["currencies"]["gold"] = 500
	for s: String in which:
		await _scene(s)
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://balance_shot_tmp.dat"))
	print("DONE")
	quit()


func _scene(which: String) -> void:
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 3)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc)
	current_scene = sc
	await _wait(40)
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var hud: BattleHUD = sc.get_node("HUD") as BattleHUD
	var ov: ExpeditionOverlay = hud.get("_exp_overlay") as ExpeditionOverlay
	var bus: Node = root.get_node("EventBus")
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 900:
		await process_frame
		g += 1
	match which:
		"immune":
			fsm.enemy_break = int(float(fsm.enemy_max_break) * 0.62)
			bus.emit_signal("enemy_break_changed", fsm.enemy_break, fsm.enemy_max_break)
			await _wait(30)
			_snap("break_gauge_filling")
			fsm.enemy_break = 0
			fsm.mech.break_immune = 2
			bus.emit_signal("enemy_break_changed", 0, fsm.enemy_max_break)
			bus.emit_signal("enemy_break_immune_changed", 2)
			await _wait(30)
			_snap("break_immune_2")
		"blessings":
			var dm: Node = root.get_node("DataManager")
			fsm.enemy_hp = 0
			fsm._enter_post_action_check()
			await _wait(60)
			ov.set("_blessing_choices", [dm.call("get_blessing", "bl_iron_resolve"), dm.call("get_blessing", "bl_gilded_hand"), dm.call("get_blessing", "bl_spirit_surge")] as Array[Dictionary])
			ov.call("_render_blessing_modal", false)
			await _wait(40)
			_snap("blessing_pick")
		"crossroads":
			ov.call("_show_event_modal", false)
			await _wait(40)
			_snap("crossroads")
	sc.queue_free()
	await _wait(4)
