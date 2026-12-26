extends "res://tools/rig/battle_read_shot.gd"
## A real fight with each enemy, both at rest, to compare how the two stand.  HERO=<id>  -- <out dir> <0..3: which quarter of the enemies>

func _groups() -> Array[String]: return ["0", "1", "2", "3"]
func g_0() -> void: await _line(0)
func g_1() -> void: await _line(1)
func g_2() -> void: await _line(2)
func g_3() -> void: await _line(3)


func _line(part: int) -> void:
	var hero: String = OS.get_environment("HERO") if OS.has_environment("HERO") else "hero_aldric_veyr"
	var ids: Array = dm.get("_enemies").keys()
	var hud: BattleHUD = await _fight(hero, str(ids[part]))
	hud.fsm.set_process(false)
	await _wait(90)
	for i: int in range(part, ids.size(), 4):
		hud.enemy_actor.setup_unit(str(ids[i]), false, false)
		hud.enemy_actor.position = hud.enemy_actor._home_pos
		hud.enemy_actor.set_pose("idle"); hud.hero_actor.set_pose("idle")
		await _wait(20)
		root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, ids[i]])
		print("LINE ", ids[i], " ", hud.hero_actor.position, " ", hud.enemy_actor.position)
