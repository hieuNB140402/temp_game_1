extends "res://tools/rig/buttons_screens_base.gd"
## Every place a hero's avatar is shown: the shop's doors and its HEROES page, the end of a run (experience), the Treasure map.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/avatar_shot.gd -- <out dir> [shop end map]

func _groups() -> Array[String]: return ["shop", "end", "map"]
func _tag() -> String: return "avatar_%d" % OS.get_process_id()


func _as(hero: String) -> void:
	rich_save()
	var r: Dictionary = (sm.data as Dictionary)["roster"] as Dictionary
	r["unlockedHeroes"] = ["hero_aldric_veyr", hero]; r["selectedHeroId"] = hero
	SaveMigration.sync_roster(sm.data, dm)


func _save(shot_name: String) -> void: root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, shot_name])


func g_shop() -> void:
	_as("hero_aldric_veyr")
	var tab: ShopLootboxTab = ShopLootboxTab.new()
	var bg := ColorRect.new(); bg.color = Color("16181b"); bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); root.add_child(bg); bg.add_child(tab)
	tab.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	await _wait(30)
	for p: String in ["CHESTS", "HEROES"]: tab.open_page(p); await _wait(20); _save("shop_" + p.to_lower())
	bg.queue_free()


func g_end() -> void:
	for hero: String in ["hero_althea_cineris", "hero_valeria_veyr"]:
		_as(hero)
		em.call("start_stage_expedition", 2, 2)
		var last: int = (em.get("nodes") as Array).size() - 1
		em.set("node_index", last); em.set("contract_prompted_for_node", last)
		((em.get("nodes") as Array)[last] as Dictionary)["enemyId"] = "enemy_malvok"
		var hud: BattleHUD = battle_hud(await make_battle(40, true))
		hud.fsm.enemy_hp = 0; hud.fsm._enter_post_action_check()
		await _wait(120); _save("end_" + hero)
		await _clean()


func g_map() -> void:
	_as("hero_hellfire_samurai")
	em.call("start_treasure", 3, 5)
	var sc: Node = await make_battle(48, false); await _wait(20)
	TreasureOverlay.show_map(overlay(sc)); await _wait(20); _save("map")
