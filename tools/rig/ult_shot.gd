extends "res://tools/rig/deck_shot.gd"
## The EXECUTE button (the ultimate) as it comes up, each hero: `a` Aldric, `s` the Samurai, `t` Althea, `v` Valeria, `few` three skills; FILM=1 saves the frames of its coming.
##   godot --path <copy> --resolution 1080x2160 --fixed-fps 30 -s tools/rig/ult_shot.gd -- <out dir> [a s t v few]

func _groups() -> Array[String]: return ["a", "s", "t", "v", "few"]


func _show(hero: String, n: int, tag: String) -> void:
	var hud: BattleHUD = await _fight(hero, n, 5)
	hud.fsm.enemy_break = hud.fsm.enemy_max_break
	if OS.has_environment("FILM"): await _film(hud, tag)
	else: hud.fsm.mech.stagger(hud.fsm); hud.fsm.change_state(BattleFSM.State.PLAYER_DECISION); await _wait(50)
	root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, tag])


func _film(hud: BattleHUD, tag: String) -> void:
	for i: int in range(96):
		if i == 8: hud.fsm.mech.stagger(hud.fsm); hud.fsm.change_state(BattleFSM.State.PLAYER_DECISION)
		await process_frame
		if i % 2 == 0:
			var im: Image = root.get_viewport().get_texture().get_image()
			im.save_png("%s/%s_%03d.png" % [out, tag, i / 2])


func g_a() -> void: await _show("hero_aldric_veyr", 6, "a")
func g_s() -> void: await _show("hero_hellfire_samurai", 6, "s")
func g_t() -> void: await _show("hero_althea_cineris", 6, "t")
func g_v() -> void: await _show("hero_valeria_veyr", 6, "v")
func g_few() -> void: await _show("hero_aldric_veyr", 3, "few")
