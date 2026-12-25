extends "res://tools/rig/battle_read_shot.gd"
## The gear passives for review: rounds in a fight (frames for a GIF) and the gear screens. Groups: thorns, violet, ward (GIF frames in <out>/<group>_%04d.jpg), screens.
var f: int = 0
var worn: Array = []

func _groups() -> Array[String]: return ["thorns", "violet", "ward", "screens"]


func _wear(ids: Array) -> void:
	var im: Node = root.get_node("InventoryManager")
	for id: Variant in ids: im.call("equip_item", str((im.call("add_equipment_instance", str(id), 30, false) as Dictionary)["instanceId"]))


func _fight(hero: String, enemy: String) -> BattleHUD:
	rich_save({"both_heroes": true})
	(sm.data["roster"] as Dictionary)["selectedHeroId"] = hero
	_wear(worn)
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	((em.get("nodes") as Array)[0] as Dictionary)["enemyId"] = enemy
	var hud: BattleHUD = battle_hud(await make_battle(48))
	await _wait(24)
	return hud


func _snap(name_: String, n: int) -> void:
	await process_frame
	if n % 2 == 0:
		var img: Image = root.get_viewport().get_texture().get_image()
		img.resize(540, 960, Image.INTERPOLATE_BILINEAR)
		img.save_jpg(out + "/%s_%04d.jpg" % [name_, f], 0.92); f += 1


## One round: a skill, then the enemy's attack answered with `how` ("" = nothing), then a moment of the next turn.
func _round(name_: String, gear: Array, how: String, hp: float) -> void:
	f = 0
	worn = gear
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_gargoyle")
	var fsm: BattleFSM = hud.fsm
	if hp < 1.0:
		fsm.player_hp = roundi(float(fsm.player_max_hp) * hp)
		root.get_node("EventBus").emit_signal("unit_hp_changed", true, fsm.player_hp, fsm.player_max_hp)
	fsm.enemy_atk_scale = 6.0 if hp < 1.0 else 1.0
	fsm.enemy_max_hp = 90000; fsm.enemy_hp = 90000
	fsm.submit_player_action(str(fsm.hero_data["basicAttackId"]))
	var tapped: int = -1
	var acted: int = 0
	for i: int in range(900):
		await _snap(name_, i) if i > 12 else await process_frame
		var st: int = fsm.current_state
		if st == BattleFSM.State.ENEMY_HIT_RESOLVE:
			if acted % 2 == 0: acted += 1
			var h: Dictionary = (fsm.active_attack["hits"] as Array)[fsm.hit_index] as Dictionary
			if how != "" and fsm.hit_index != tapped and fsm._state_elapsed_ms >= int(h["impactTimeMs"]) - 20:
				tapped = fsm.hit_index
				hud._submit_defense(how if how == "DODGE" or bool(h.get("canParry", true)) else "DODGE")
		elif st == BattleFSM.State.PLAYER_DECISION and acted % 2 == 1:
			acted += 1; tapped = -1
			if acted == (4 if hp < 1.0 else 2):
				for j: int in range(44): await _snap(name_, j)
				break
			fsm.skip_turn()
	print("frames ", name_, " ", f)


func g_thorns() -> void: await _round("thorns", ["eq_sword_sss", "eq_warplate_sss", "eq_sapphire_ring_sss", "eq_taiji_sss"], "PARRY", 1.0)
func g_violet() -> void: await _round("violet", ["eq_spear_ss", "eq_cloak_ss", "eq_bracelet_ss", "eq_seal_ss"], "DODGE", 1.0)
func g_ward() -> void: await _round("ward", ["eq_katana_sss", "eq_plate_sss", "eq_ruby_ring_sss", "eq_seal_sss"], "", 0.34)


func g_screens() -> void:
	_wear(["eq_plate_sss"])
	var im: Node = root.get_node("InventoryManager")
	var bg := ColorRect.new()
	bg.color = Color("17141c"); bg.size = Vector2(1080, 1920)
	root.add_child(bg)
	var one := func(id: String) -> String: return str((im.call("add_equipment_instance", id, 12, false) as Dictionary)["instanceId"])
	for id: String in ["eq_bracelet_ss", "eq_plate_sr"]:
		var d := ItemDialog.new(); root.add_child(d); d.open_for(one.call(id)); await _still("item_" + id); d.queue_free()
	var u := UpgradeScreen.new(); root.add_child(u); u.open_for(one.call("eq_taiji_s")); await _still("upgrade"); u.queue_free()
	for i: int in range(3): one.call("eq_scroll_s")
	var m := MergeScreen.new(); root.add_child(m); m.open()
	for i: int in range(3): await process_frame
	m.show_group("TALISMAN|S"); await _still("merge"); m.queue_free()
	var l := ArchiveLexicon.new(); root.add_child(l); l.open_for("LEXICON")
	for i: int in range(6): await process_frame
	var sc: ScrollContainer = l.find_children("*", "ScrollContainer", true, false)[0] as ScrollContainer
	sc.scroll_vertical = 99999; await _still("lexicon")


func _still(name_: String) -> void:
	for i: int in range(20): await process_frame
	root.get_viewport().get_texture().get_image().save_png(out + "/" + name_ + ".png")
