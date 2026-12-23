extends "res://tools/rig/battle_read_shot.gd"
## The Perfect Chain counter over the AP row and the "+n (energy)" that a parry wins.
##   BLADE_LANG=vi godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/parry_gain_shot.gd -- <out dir>
func _tag() -> String: return "gain"


func _groups() -> Array[String]: return ["gain"]


func g_gain() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_kobold_mage")
	hud.fsm._set_player_ap(4)
	hud.fsm.mech.chain = 4
	root.get_node("EventBus").emit_signal("perfect_chain_changed", 4, 0)
	await _wait(6)
	snap(1, "player_turn")
	hud.fsm._stunned["enemy"] = true
	(hud.get_node("CombatMechHud") as CombatMechHud)._refresh_execute()
	await _wait(30)
	snap(2, "execute")
	hud.fsm._stunned["enemy"] = false
	(hud.get_node("CombatMechHud") as CombatMechHud)._refresh_execute()
	var kinds: Array[String] = ["PERFECT_PARRY", "PARRY"]
	for turn: int in range(8):
		if kinds.is_empty(): break
		hud.fsm.player_hp = hud.fsm.player_max_hp
		hud.fsm.skip_turn()
		for i: int in range(900):
			await process_frame
			var hits: Array = hud.fsm.active_attack.get("hits", []) as Array
			if not kinds.is_empty() and hud.fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and hud.fsm.hit_index < hits.size():
				var h: Dictionary = hits[hud.fsm.hit_index] as Dictionary
				var left: int = int(h["impactTimeMs"]) - int(hud.fsm._state_elapsed_ms)
				if bool(h.get("canParry", true)) and left <= (30 if kinds[0] == "PERFECT_PARRY" else 105):
					hud._submit_defense("PARRY")
					var k: String = kinds.pop_front()
					for n: int in range(14):
						await process_frame
						if n == 9: snap(10 + (2 - kinds.size()) * 10 + n, "%s_%d" % [k, n])
			if hud.fsm.current_state == BattleFSM.State.PLAYER_DECISION and i > 20: break
		snap(50, "after")
