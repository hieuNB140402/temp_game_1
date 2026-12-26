extends SceneTree
## The unlock of a hero (HeroUnlockShow) with its sounds, for a movie, no music: HERO=<id> godot --path <copy> --resolution 540x960 --fixed-fps 60 --write-movie <file>.avi -s res://tools/rig/unlock_sound.gd

func _initialize() -> void:
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://unlock_tmp.dat"
	sm.reset_save(); Loc.apply_env()
	sm.call("add_currency", "gems", 9000)
	root.get_node("AudioManager").call("set_music_volume", 0.0)
	var home: MainHome = (load("res://scenes/home/MainHome.tscn") as PackedScene).instantiate() as MainHome
	root.add_child(home); current_scene = home
	home.switch_tab("HERO")
	var tab: Object = home.hero_tab_host.get_child(0)
	tab.call("_open_picker")
	for i: int in range(40): await process_frame
	tab.call("_on_unlock_pressed", OS.get_environment("HERO"))
	for i: int in range(420): await process_frame
	quit()
