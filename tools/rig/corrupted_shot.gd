extends "res://tools/rig/deck_shot.gd"
## Valeria's corrupted form: how much more she deals stands on its icon and grows (frames g_###), then the explanation (sheet.png).
##   godot --path <copy> --resolution 540x1080 --fixed-fps 30 -s tools/rig/corrupted_shot.gd -- <out dir> v

func _groups() -> Array[String]: return ["v"]


func g_v() -> void:
	var hud: BattleHUD = await _fight("hero_valeria_veyr", 6, 9)
	var fsm: BattleFSM = hud.fsm
	var c: CrimsonCombat = fsm.mech.hero as CrimsonCombat
	fsm.enemy_max_hp = 90000; fsm.enemy_hp = 90000; fsm.enemy_max_break = 90000
	c.dark = true; c.dealt = c.form("dealt"); fsm.player_hp = c.edge(fsm)
	RigForm.wear(hud.hero_actor.rig_view().rig, "dark"); bus.emit_signal("unit_hp_changed", true, fsm.player_hp, fsm.player_max_hp)
	await _wait(50)
	var k: int = 0
	for turn: int in range(2):
		fsm.submit_player_action(str(fsm.hero_data["basicAttackId"]))
		for i: int in range(60):
			await process_frame
			if i % 2 == 0: root.get_viewport().get_texture().get_image().save_png("%s/g_%03d.png" % [out, k]); k += 1
		await run_state(fsm, BattleFSM.State.PLAYER_DECISION, 600); await _wait(40)
		fsm.player_hp = c.edge(fsm)
	fsm._heal_player(500); await _wait(12)
	root.get_viewport().get_texture().get_image().save_png("%s/full.png" % out)
	StatusSheet.open(hud, false); await _wait(20)
	root.get_viewport().get_texture().get_image().save_png("%s/sheet.png" % out)
