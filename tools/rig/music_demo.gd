extends SceneTree
## Records the music in the real game: Home for a while, then the bot plays. Prints when the scene, the fight or the track changes.
##   $G --path <copy> --fixed-fps 60 --write-movie <out.avi> -s tools/rig/music_demo.gd -- <seed> <seconds> <home seconds>
const Bot = preload("res://tests/autoplay/Bot.gd")


func _initialize() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	await process_frame
	await process_frame
	var bot := Bot.new(self, int(a[0]))
	bot.setup_save()
	change_scene_to_file("res://scenes/home/MainHome.tscn")
	var t: float = 0.0
	var dt: float = 1.0 / float(a[3]) if a.size() > 3 else 1.0 / 60.0
	var last: String = ""
	var am: Node = root.get_node("AudioManager")
	var state: Array = [0]
	root.get_node("EventBus").connect("battle_state_changed", func(s: int) -> void: if s == BattleFSM.State.BATTLE_INIT or s == BattleFSM.State.BATTLE_VICTORY or s == BattleFSM.State.BATTLE_DEFEAT: state[0] = s; print("  %.1f %s" % [t, BattleFSM.State.keys()[s]]))
	while t < float(a[1]):
		await process_frame
		t += dt
		if t > float(a[2]): bot.tick(dt)
		var now: String = "%s | %s" % [current_scene.name if current_scene != null else "-", am.music.current]
		if now != last: last = now; print("%.1f %s @%.1f" % [t, now, am.music.deck().get_playback_position()])
	root.get_node("SaveManager").set("save_path", "user://save.dat")
	quit()
