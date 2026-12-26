extends "res://tools/rig/battle_read_shot.gd"
## Every fighter alone, standing, on a flat ground with its home line at y 1500: to read where its feet stand against the ground line.
##   -- <out dir> <0..3: which quarter of the fighters>

func _groups() -> Array[String]: return ["0", "1", "2", "3"]
func g_0() -> void: await _feet(0)
func g_1() -> void: await _feet(1)
func g_2() -> void: await _feet(2)
func g_3() -> void: await _feet(3)


func _feet(part: int) -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_gargoyle")
	hud.fsm.set_process(false)
	var stage := CanvasLayer.new(); stage.layer = 120; root.add_child(stage)
	var bg := ColorRect.new(); bg.color = Color(1, 0, 1); bg.size = Vector2(1080, 1920); stage.add_child(bg)
	var foe: UnitActor = hud.enemy_actor; var hero: UnitActor = hud.hero_actor
	foe.reparent(stage, false); hero.reparent(stage, false)
	var ids: Array = ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"] + dm.get("_enemies").keys()
	for i: int in range(part, ids.size(), 4):
		var id: String = ids[i]
		var is_hero: bool = id.begins_with("hero")
		var u: UnitActor = hero if is_hero else foe
		(foe if is_hero else hero).hide(); u.show()
		u.setup_unit(id, is_hero, false)
		u.position = Vector2(540, 1500); u._home_pos = u.position; u.set_pose("idle")
		(u.get_node("VisualRoot/Shadow") as CanvasItem).hide()
		for n: int in 3:
			await _wait(14)
			root.get_viewport().get_texture().get_image().get_region(Rect2i(140, 900, 800, 700)).save_png("%s/%s_%d.png" % [out, id, n])
