extends "res://tools/rig/buttons_screens_d.gd"
## The settings on Home and the pause of a fight at any window size: 1 settings, 2 with the sound off and the other picks, 6 the languages, 7 the list with seven of them, 3 pause, 4 the music off, 5 LEAVE?
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/settings_shot.gd -- <out dir> [settings] [pause]


func _tag() -> String: return "settings"
func _groups() -> Array[String]: return ["settings", "pause"]


func g_settings() -> void:
	rich_save({"all_cleared": true})
	var home: MainHome = await make_home("HOME")
	HomeModals.open(home.settings_modal)
	(home.settings_modal.find_child("EffectsRow", true, false) as VolumeRow).show_volume(0.55)
	await _wait(20)
	snap(1, "settings")
	(home.settings_modal.find_child("EffectsRow", true, false) as VolumeRow).show_volume(0.0)
	(home.settings_modal.find_child("FrameRateRow", true, false) as PickTiles).light(0)
	await _wait(4)
	snap(2, "settings_off")
	var lang: DropPick = home.settings_modal.find_child("LanguageRow", true, false) as DropPick
	lang.toggle()
	await _wait(8)
	snap(6, "languages")
	lang.toggle()
	lang.options.append_array(["Español", "Português", "Français", "Deutsch", "Bahasa Indonesia"] as Array[String])   # samples: does a long list hold?
	lang.toggle()
	await _wait(8)
	snap(7, "seven_languages")
	lang.toggle()


func g_pause() -> void:
	var sc: Node = await _stage_battle()
	var pause: PauseMenu = battle_hud(sc).get("_pause") as PauseMenu
	pause.open()
	pause._sfx.show_volume(0.55)
	await _wait(14)
	snap(3, "pause")
	pause._music.show_volume(0.0)
	await _wait(4)
	snap(4, "pause_off")
	pause._show_confirm()
	await _wait(8)
	snap(5, "leave")
	pause.close()
