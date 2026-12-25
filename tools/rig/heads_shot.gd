extends "res://tools/rig/battle_read_shot.gd"
## Every fighter alone, standing, on a flat ground: to read how high its head is (HitNumbers' HEAD table).  -- <out dir>

func _groups() -> Array[String]: return ["heads"]


func g_heads() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_gargoyle")
	hud.fsm.set_process(false)
	var stage := CanvasLayer.new(); stage.layer = 120; root.add_child(stage)
	var bg := ColorRect.new(); bg.color = Color(1, 0, 1); bg.size = Vector2(1080, 1920); stage.add_child(bg)
	var foe: UnitActor = hud.enemy_actor; var hero: UnitActor = hud.hero_actor
	foe.reparent(stage, false); hero.reparent(stage, false)
	for id: String in dm.get("_enemies").keys() + ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]:
		var is_hero: bool = id.begins_with("hero")
		var u: UnitActor = hero if is_hero else foe
		(foe if is_hero else hero).hide(); u.show()
		u.setup_unit(id, is_hero, false)
		u.position = Vector2(540, 1500); u._home_pos = u.position; u.set_pose("idle")
		await _wait(20)
		root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, id])
		print("HEAD ", id)
