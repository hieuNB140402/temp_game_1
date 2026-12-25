extends SceneTree
## Films the splash screen and the Loading screen as they really run (their timing included), through Home and PLAY.
## xvfb-run ... --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/boot_shot.gd -- <out dir> [ch:st | ABYSS | SURVIVAL | TREASURE ...] [hero id]
## Env SKIP=splash: only the Loading screen.

var out: String
var n: int = 0


func snap(tag: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s_%03d.png" % [out, tag, n])
	n += 1


func _initialize() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	out = a[0]
	var what: String = a[1] if a.size() > 1 else "1:1"
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	var data: Dictionary = root.get_node("SaveManager").get("data") as Dictionary
	if not OS.get_environment("BLADE_LANG").is_empty(): Loc.apply_env()
	if a.size() > 2:
		(data["roster"] as Dictionary)["selectedHeroId"] = a[2]
	if OS.get_environment("SKIP") != "splash":
		change_scene_to_file("res://scenes/boot/Splash.tscn")
		while current_scene == null or current_scene.name != &"Splash": await process_frame
		while current_scene == null or current_scene.name == &"Splash": await snap("splash")
		for _i: int in 14: await snap("splash")
	else:
		change_scene_to_file("res://scenes/home/MainHome.tscn")
		for _i: int in 30: await process_frame
	n = 0
	var em: Node = root.get_node("ExpeditionManager")
	if what.contains(":"): em.call("start_stage_expedition", int(what.get_slice(":", 0)), int(what.get_slice(":", 1)))
	elif what == "TREASURE": em.call("start_treasure", 1)
	elif what == "BOSSRUSH": em.call("start_bossrush", "NORMAL")
	elif what == "BOUNTY": em.call("start_bounty", 3)
	elif what == "TRIAL": em.call("start_trial", 5)
	elif what == "SURVIVAL": em.call("start_survival")
	else: em.call("start_abyss")
	root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn")
	while current_scene == null or current_scene.name != &"BattleScene": await snap("load")
	for _i: int in 20: await snap("load")
	quit()
