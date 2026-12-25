extends SceneTree
## How long the splash screen, Home, the Loading screen and a fight take to open, in real time, and the longest picture in each. Not with --fixed-fps.
##   ... --path <copy> --resolution 540x960 -s tools/rig/boot_time.gd -- [ch:st] [hero id]

var _worst: float = 0.0
var _last: int = 0


func _tick() -> void:
	var now: int = Time.get_ticks_usec()
	_worst = maxf(_worst, float(now - _last) / 1000.0)
	_last = now


func _until(ok: Callable, what: String) -> void:
	var t0: int = Time.get_ticks_msec()
	_worst = 0.0; _last = Time.get_ticks_usec()
	while not ok.call(): await process_frame
	print("%-34s %6d ms, longest picture %5.0f ms, video memory %4.0f MB" % [what, Time.get_ticks_msec() - t0, _worst, float(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)) / 1048576.0])


func _initialize() -> void:
	process_frame.connect(_tick)
	var a: PackedStringArray = OS.get_cmdline_user_args()
	var st: String = a[0] if a.size() > 0 else "1:1"
	await process_frame
	if a.size() > 1: ((root.get_node("SaveManager").get("data") as Dictionary)["roster"] as Dictionary)["selectedHeroId"] = a[1]
	var here: Callable = func(n: StringName) -> bool: return current_scene != null and current_scene.name == n
	var idle: Callable = func() -> bool: return not bool(root.get_node("UiRouter").get("_busy"))
	if ResourceLoader.exists("res://scenes/boot/Splash.tscn"):
		change_scene_to_file("res://scenes/boot/Splash.tscn")
		await _until(here.bind(&"Splash"), "splash up")
		await _until(func() -> bool: return bool(here.call(&"MainHome")) and bool(idle.call()), "splash to Home")
	else:
		change_scene_to_file("res://scenes/home/MainHome.tscn")
		await _until(here.bind(&"MainHome"), "Home")
	await _until(func() -> bool: return Time.get_ticks_msec() > 0 and _wait(60), "a second of Home")
	root.get_node("ExpeditionManager").call("start_stage_expedition", int(st.get_slice(":", 0)), int(st.get_slice(":", 1)))
	root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn")
	await _until(func() -> bool: return bool(here.call(&"BattleScene")) and bool(idle.call()), "PLAY to the fight")
	_n = 0
	await _until(func() -> bool: return _wait(240), "4 s of the fight")
	quit()


var _n: int = 0
func _wait(k: int) -> bool:
	_n += 1
	return _n > k
