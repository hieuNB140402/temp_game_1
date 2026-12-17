extends SceneTree
## Autoplay: a bot plays the real game from the Home screen for a budget of game seconds and reports every engine /
## script error, broken invariant, stuck state and what it covered. Use a fixed frame rate so game time is exact:
##   godot --headless --fixed-fps 60 --path . -s tests/autoplay/autoplay.gd -- <seed> <game seconds>
## (or under a window / Xvfb without --headless to draw as well). Exit code 1 when anything was found.

const ErrLog = preload("res://tests/autoplay/ErrLog.gd")
const Bot = preload("res://tests/autoplay/Bot.gd")
const Report = preload("res://tests/autoplay/Report.gd")
const PerfProbe = preload("res://tests/autoplay/PerfProbe.gd")

var log: ErrLog
var bot: Bot
var perf: PerfProbe


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var seed_v: int = int(args[0]) if args.size() > 0 else 1
	var budget: float = float(args[1]) if args.size() > 1 else 600.0
	log = ErrLog.new()
	OS.add_logger(log)
	await process_frame
	await process_frame
	bot = Bot.new(self, seed_v)
	bot.setup_save()
	perf = PerfProbe.new()
	log.context = func() -> String: return " | ".join(bot.recent)
	change_scene_to_file("res://scenes/home/MainHome.tscn")
	var dt: float = 1.0 / 60.0   # --fixed-fps 60: every frame is 1/60 s of game time
	var last_home: int = 0
	while bot.t < budget:
		await process_frame
		log.now_s = bot.t
		bot.tick(dt)
		perf.sample(bot.t, str(bot.recent.back()) if not bot.recent.is_empty() else "")
		if current_scene != null and current_scene.name == &"MainHome" and current_scene.get_instance_id() != last_home:
			last_home = current_scene.get_instance_id()
			bot.checks.mark_nodes()
	_report(seed_v, budget)
	var found: bool = not log.snapshot().is_empty() or not bot.checks.violations.is_empty()
	found = found or (perf.enforce == "block" and perf.over > 0)
	root.get_node("SaveManager").set("save_path", "user://save.dat")
	OS.remove_logger(log)
	quit(1 if found else 0)


func _report(seed_v: int, budget: float) -> void:
	print(Report.text(log, bot, seed_v, budget, perf))
