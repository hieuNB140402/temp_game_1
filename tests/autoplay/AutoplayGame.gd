extends Node
## On-device autoplay, made by AutoplayRunner in a build that has the "autoplay" feature tag
## (export preset "Android Autoplay": its own package, so the real game and its save are never touched).
## It runs the same bot as tests/autoplay/autoplay.gd in real time, prints the report to logcat (tag "godot")
## every 2 minutes and at the end, writes it to user://autoplay_report.txt, then quits.

const ErrLog = preload("res://tests/autoplay/ErrLog.gd")
const Bot = preload("res://tests/autoplay/Bot.gd")
const Report = preload("res://tests/autoplay/Report.gd")
const PerfProbe = preload("res://tests/autoplay/PerfProbe.gd")
const HOME: String = "res://scenes/home/MainHome.tscn"
const BUDGET_SEC: float = 900.0

var _log: ErrLog
var _bot: Bot
var _perf: PerfProbe
var _next_report: float = 120.0
var _seed: int = 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_seed = int(Time.get_unix_time_from_system()) % 100000
	_log = ErrLog.new()
	OS.add_logger(_log)
	await get_tree().process_frame
	var bot := Bot.new(get_tree(), _seed)
	bot.setup_save()   # before the splash screen asks which hero is in use
	while get_tree().current_scene == null or get_tree().current_scene.scene_file_path != HOME: await get_tree().process_frame   # the splash screen, as in the real game
	_bot = bot
	FrameRate.lock(60, get_node("/root/SaveManager").get("data") as Dictionary)   # the budgets were set at 60 fps
	_perf = PerfProbe.new()
	_log.context = func() -> String: return " | ".join(_bot.recent)
	print("AUTOPLAY_START seed=%d budget=%.0fs" % [_seed, BUDGET_SEC])


func _process(delta: float) -> void:
	if _bot == null:
		return
	var dt: float = delta / maxf(0.01, Engine.time_scale)   # the bot's clock is real time, like a player's
	_log.now_s = _bot.t
	_bot.tick(dt)
	_perf.sample(_bot.t, str(_bot.recent.back()) if not _bot.recent.is_empty() else "")
	var sc: Node = get_tree().current_scene
	if sc != null and sc.name == &"MainHome" and int(_bot.checks.node_marks.size()) < 400 and not sc.has_meta(&"ap_marked"):
		sc.set_meta(&"ap_marked", true)
		_bot.checks.mark_nodes()
	if _bot.t >= _next_report or _bot.t >= BUDGET_SEC:
		_next_report += 120.0
		var txt: String = Report.text(_log, _bot, _seed, _bot.t, _perf)
		for line: String in txt.split("\n"):
			print(line)
		var f := FileAccess.open("user://autoplay_report.txt", FileAccess.WRITE)
		if f != null:
			f.store_string(txt)
			f.close()
		if _bot.t >= BUDGET_SEC:
			set_process(false)
			print("AUTOPLAY_FINISHED")
			get_tree().quit()
