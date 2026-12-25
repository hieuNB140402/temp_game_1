extends "res://tests/test_fight_flow.gd"
## A hero comes into the fight (UnitEntrance, the rig clip "enter"): the skills wait for it, he ends in his place, a tap hurries it, it comes once a battle; a hero without the
## clip stands ready as before.   godot --headless --fixed-fps 60 --path . -s tests/test_entrance.gd   (HERO=<id> for one; prints ENTERTEST pass=N fail=M)

const MAX_SECS: float = 2.6   # nobody wants to wait longer for the first turn


func _initialize() -> void: _go.call_deferred()


func _go() -> void:
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	for h: Dictionary in root.get_node("DataManager").call("get_all_heroes") as Array:
		var id: String = str(h["id"])
		if OS.has_environment("HERO") and OS.get_environment("HERO") != id: continue
		await _enters(id, false)
		await _enters(id, true)
	print("ENTERTEST pass=%d fail=%d" % [checks - fails, fails])
	quit(1 if fails > 0 else 0)


func _enters(id: String, tap: bool) -> void:
	sm.set("data", sm.call("create_default_save"))
	var roster: Dictionary = (sm.get("data") as Dictionary)["roster"] as Dictionary
	if not (roster["unlockedHeroes"] as Array).has(id): (roster["unlockedHeroes"] as Array).append(id)
	roster["selectedHeroId"] = id
	em.call("start_stage_expedition", 1, 1)
	var sc: Node = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate()
	root.add_child(sc); current_scene = sc
	hud = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD if not sc.find_children("*", "BattleHUD", true, false).is_empty() else sc.get_node("BattleHUD") as BattleHUD
	fsm = hud.fsm
	var who: UnitActor = hud.hero_actor
	var has: bool = who.rig_view().rig.has_anim(UnitEntrance.CLIP)
	var e: UnitEntrance = UnitEntrance.of(who)
	ok((e != null) == has, "%s: comes in only with a clip of his own" % id)
	if (who.rig_view().rig.meta.get("enter", {}) as Dictionary).has("shakes"):
		for l: Variant in FxLayers.layers("state_%s_enter" % id): ok((l as Dictionary).has("fx") and not str((l as Dictionary).get("anchor", "")).begins_with("point:"), "%s: a layer that a tap can end" % id)
	if e != null:
		ok(who.visual_root.modulate.a == 0.0, "%s: not seen before he comes" % id)
		var secs: float = who.rig_view().rig.duration(UnitEntrance.CLIP)
		ok(secs <= MAX_SECS, "%s: %.2f s is not too long" % [id, secs])
		var shadow: Node2D = who.get_node("VisualRoot/Shadow") as Node2D
		var rest: Vector2 = shadow.position if e._rest.is_empty() else e._rest[0]
		var n: int = 0
		var brought: Array = e._mine
		while UnitEntrance.of(who) != null and n < 400:
			ok(not hud.decision_box.visible, "%s: no skills while he comes in" % id) if n % 20 == 0 else null
			if tap and n == 12:
				var ev := InputEventMouseButton.new(); ev.button_index = MOUSE_BUTTON_LEFT; ev.pressed = true
				hud._turn_plate.gui_input.emit(ev)
			await process_frame
			n += 1
		ok(n < 20 if tap else absf(float(n) / 60.0 - secs) < 0.2, "%s: %s (%d frames)" % [id, "a tap ends it" if tap else "it takes as long as its clip", n])
		ok(who.position.distance_to(who._home_pos) < 1.0 and who.current_pose == "idle" and who.visual_root.modulate.a == 1.0, "%s: stands in his place, seen" % id)
		if tap: ok(brought.all(func(b: Variant) -> bool: return not is_instance_valid(b) or (b as Node).is_queued_for_deletion()), "%s: a tap takes the effects and the dark along" % id)
		ok(shadow == null or shadow.position.distance_to(rest) < 0.1, "%s: his shadow is under him" % id)
	var g: int = 0
	while not hud.decision_box.visible and g < 400: await process_frame; g += 1
	ok(hud.decision_box.visible, "%s: his turn comes" % id)
	hud.sync_combat_actors()
	ok(UnitEntrance.of(who) == null, "%s: once a battle" % id)
	sc.free()
	await process_frame
