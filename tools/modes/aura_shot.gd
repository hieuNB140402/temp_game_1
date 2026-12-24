extends "res://tools/modes/survival_shot.gd"
## A Survival enemy's affix auras for review: the affixes joined by "+" are the scenes, e.g. GUARD, REGEN+FURY+HEX; "@enemy_id" picks who wears them.
## godot --path <proj> --resolution 540x960 --fixed-fps 30 -s tools/modes/aura_shot.gd -- <out dir> GUARD REGEN@enemy_veyrath ...
## 60 frames standing, then what the affix does (soaks and breaks, mends, lands a hex).


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	sm.save_path = "user://aura_shot_tmp.dat"
	for s: String in args.slice(1):
		var ids: Array = Array(s.get_slice("@", 0).split("+"))
		var dir: String = "%s/%s" % [args[0], s.replace("+", "_").replace("@", "_")]
		DirAccess.make_dir_recursive_absolute(dir)
		await _sv_battle(1, ids)
		var hud: BattleHUD = current_scene.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
		if s.contains("@"):
			fsm.enemy_data = (root.get_node("DataManager").call("get_enemy", s.get_slice("@", 1)) as Dictionary).duplicate(true)
			hud.enemy_actor.setup_unit(s.get_slice("@", 1), false, false)
			AffixHud.attach(hud, fsm)
		for k: int in range(45): await process_frame
		var f: int = 0
		print("enemy ", hud.enemy_actor.global_position, " scale ", hud.enemy_actor.scale)
		var bus: Node = root.get_node("EventBus")
		for k: int in range(240 if ids == ["HEX"] else 120):
			if k == 60:
				if ids.has("GUARD"): bus.emit_signal("enemy_affix", "GUARD", 60)
				if ids.has("HEX"): bus.emit_signal("enemy_affix", "HEX", 1)
				if ids.has("REGEN"): fsm.affixes.regen_used = true; bus.emit_signal("enemy_affix", "REGEN", 300)
			if k == 84 and ids.has("GUARD"): fsm.affixes.guard_up = false; bus.emit_signal("enemy_affix", "GUARD_BROKEN", 0)
			await process_frame
			_snap("%s/g_%03d.png" % [dir, f]); f += 1
		print("DONE ", s)
		current_scene.queue_free(); current_scene = null
		for i: int in range(5): await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("ALL DONE")
	quit()
