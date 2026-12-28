extends "res://tools/rig/home_new_shot.gd"
## The hero trial on Home: the button, its board, on trial, on trial with another hero chosen, offline.
##   SHOT=<name> BLADE_LANG=vi godot --path <copy> --resolution 720x1280 --fixed-fps 30 -s tools/rig/home_trial_shot.gd -- <out dir> [home board running other offline film]


func _groups() -> Array[String]: return ["home", "board", "running", "other", "offline"]


func _view(state: String, on: String, chosen: String, board: bool) -> void:
	rich_save()
	if not on.is_empty(): HeroTrial.start(on)
	if not chosen.is_empty(): HeroUnlock.select(chosen)
	var home: MainHome = await make_home("HOME")
	await _wait(14)
	if board:
		home.home_view.trial.pressed.emit()
		await _wait(20)
	_cut_audit(state)
	root.get_viewport().get_texture().get_image().save_png("%s/%s_%s.png" % [out, OS.get_environment("SHOT"), state])
	home.queue_free(); await _wait(4)


func g_home() -> void: await _view("home", "", "", false)
func g_board() -> void: await _view("board", "", "", true)
func g_running() -> void: await _view("running", "hero_althea_cineris", "", false)
func g_other() -> void: await _view("other", "hero_althea_cineris", "hero_aldric_veyr", true)
func g_offline() -> void:
	mon.set("simulate_offline", true)
	await _view("offline", "", "", true)
	mon.set("simulate_offline", false)
