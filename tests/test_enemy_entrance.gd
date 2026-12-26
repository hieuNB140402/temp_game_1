extends "res://tests/test_fight_flow.gd"
## An enemy comes into every fight (UnitEntrance.foe, the rig clip "enter"): the skills wait, he ends in his place, a tap hurries both, and he comes again in the next fight;
## one without the clip stands ready as before.   godot --headless --fixed-fps 60 --path . -s tests/test_enemy_entrance.gd   (FOE=<id,...> for some; prints FOETEST pass=N fail=M)

const MAX_SECS: Dictionary = {"B": 1.3, "A": 1.6, "S": 2.3, "SS": 2.6}
const LONGER: Dictionary = {"enemy_veyrath": 3.1, "enemy_azkarn": 2.6, "enemy_syzareth": 4.8, "enemy_welltaster": 1.65}   # approved at this length by the owner


func _initialize() -> void: _go.call_deferred()


func _go() -> void:
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	for e: Dictionary in (JSON.parse_string(FileAccess.get_file_as_string("res://data/enemies.json")) as Dictionary)["enemies"] as Array:
		var id: String = str(e["id"])
		if OS.has_environment("FOE") and not id in OS.get_environment("FOE").split(","): continue
		if not FileAccess.file_exists("res://assets/sprites/units/%s/rig/rig.json" % id): continue
		await _enters(id, str(e.get("rank", "B")))
	print("FOETEST pass=%d fail=%d" % [checks - fails, fails])
	quit(1 if fails > 0 else 0)


func _start(id: String) -> void:
	fsm.start_expedition_node("hero_aldric_veyr", {"chapter": 0, "stage": 0, "rewards": {}}, {"type": "BATTLE", "role": "NORMAL", "enemyId": id}, RunEffects.build([], {}, "NONE"), {})
	hud.sync_combat_actors()


func _enters(id: String, rank: String) -> void:
	sm.set("data", sm.call("create_default_save"))
	em.call("start_stage_expedition", 1, 1)
	await _battle(0)
	for tap: bool in [false, true]:   # the hero came in with the scene: from here on only the enemy does
		if UnitEntrance.of(hud.hero_actor) != null: UnitEntrance.hurry(hud)
		_start(id)
		var who: UnitActor = hud.enemy_actor
		var e: UnitEntrance = UnitEntrance.of(who)
		ok((e != null) == who.rig_view().rig.has_anim(UnitEntrance.CLIP), "%s: comes in only with a clip of his own" % id)
		if e != null:
			var secs: float = who.rig_view().rig.duration(UnitEntrance.CLIP)
			ok(secs <= float(LONGER.get(id, MAX_SECS.get(rank, 1.3))), "%s: %.2f s is not too long" % [id, secs])
			ok(who.visual_root.modulate.a == 0.0, "%s: not seen before he comes" % id)
			if not tap: ok(_spun(id) == "", "%s: no joint ends a whole turn away from the idle, or it spins back (%s)" % [id, _spun(id)])
			var stands: Array = (who.rig_view().rig.meta["enter"] as Dictionary).get("still", []) as Array if who.rig_view().rig.meta.has("enter") else []
			if stands.size() > 0: ok(FxFlip.available(str(stands[0])) and e._stands.size() in [3, 4], "%s: the picture that stands in his place" % id)
			for l: Variant in FxLayers.layers("state_%s_enter" % id): ok((l as Dictionary).has("fx") and not str((l as Dictionary).get("anchor", "")).begins_with("point:"), "%s: a layer that a tap can end" % id)
			var n: int = 0
			while UnitEntrance.of(who) != null and n < 400:
				if n % 15 == 0: ok(not hud.decision_box.visible, "%s: no skills while he comes in" % id)
				if tap and n == 12:
					var ev := InputEventMouseButton.new(); ev.button_index = MOUSE_BUTTON_LEFT; ev.pressed = true
					hud._turn_plate.gui_input.emit(ev)
				await process_frame
				n += 1
			ok(n < 20 if tap else absf(float(n) / 60.0 - secs) < 0.2, "%s: %s (%d frames)" % [id, "a tap ends it" if tap else "it takes as long as its clip", n])
			ok(e == null or not is_instance_valid(e) or not is_instance_valid(e._still), "%s: that picture is gone" % id)
			ok(who.position.distance_to(who._home_pos) < 1.0 and who.current_pose == "idle" and who.visual_root.modulate.a == 1.0, "%s: stands in his place, seen" % id)
		var g: int = 0
		while not hud.decision_box.visible and g < 400: await process_frame; g += 1
		ok(hud.decision_box.visible, "%s: the hero's turn comes" % id)


## The joints that end the clip half a turn or more from 0: the game blends the angles as numbers, so they would turn all the way round.
func _spun(id: String) -> String:
	var out: PackedStringArray = []
	var clip: Dictionary = ((JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/units/%s/rig/rig.json" % id)) as Dictionary)["anims"] as Dictionary)[UnitEntrance.CLIP]
	for tr: Dictionary in clip["tracks"] as Array:
		if tr.has("part") and tr.has("keys") and absf(float(((tr["keys"] as Array)[-1] as Array)[3])) > 180.0: out.append("%s %d" % [tr["part"], int(((tr["keys"] as Array)[-1] as Array)[3])])
	return ", ".join(out)
