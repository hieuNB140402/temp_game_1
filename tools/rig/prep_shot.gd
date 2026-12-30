extends "res://tools/rig/buttons_screens_base.gd"
## The pages before a mode starts, at any window size (ScenePage): Bounty, Trial, Boss Rush, Treasure, Curses, in their states.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/prep_shot.gd -- <out dir> [bounty trial rush treasure cursed]

var home: MainHome


func _tag() -> String: return "prep"
func _groups() -> Array[String]: return ["bounty", "trial", "rush", "treasure", "cursed"]


## A taller window is saved as it is (TALL=1).
func snap(n: int, shot_name: String) -> void:
	if not OS.has_environment("TALL"): super(n, shot_name); return
	root.get_texture().get_image().save_png("%s/%02d_%s.png" % [out, n, shot_name])


## GUEST=1: 5-5 is cleared too, so Syzareth is among the bosses (ModeCatalog.guest).
func rich_save(opts: Dictionary = {}) -> void:
	super(opts)
	if not OS.has_environment("GUEST"): return
	for ch: int in [4, 5]:
		for st: int in range(1, 6): sm.data["progression"]["clearedStages"]["%d:%d" % [ch, st]] = true


func _open(kind: String, opener: Callable) -> Node:
	opener.call()
	await _wait(16)
	return last_of(home.popup_host, kind)


func g_bounty() -> void:
	rich_save({"all_cleared": true}); home = await make_home("MODES")
	var sh: BountySheet = await _open("BountySheet", home.modes_view.open_bounty) as BountySheet
	snap(1, "bounty")
	BountyRun.on_clear(0); sh.refresh(); await _wait(6)
	snap(2, "bounty_one_paid")
	sh.papers[2].pressed.emit(); await _wait(14)
	snap(3, "bounty_note")


func g_trial() -> void:
	rich_save({"all_cleared": true}); home = await make_home("MODES")
	var sh: TrialSheet = await _open("TrialSheet", home.modes_view.open_trial) as TrialSheet
	snap(4, "trial_new")
	for f: int in range(1, 4): TrialRun.begin(f); TrialRun.on_clear(f)
	sh.refresh(); await _wait(6)
	snap(5, "trial")
	for f: int in range(4, 10): TrialRun.begin(f); TrialRun.on_clear(f)
	var st: Dictionary = TrialRun.store(); st["losses"] = TrialRun.tries_left() + int(st["losses"])
	sh.refresh(); await _wait(6)
	snap(6, "trial_top_no_tries")
	sh.tiers[0].pressed.emit(); await _wait(14)
	snap(7, "trial_note")


func g_rush() -> void:
	rich_save({"all_cleared": true}); home = await make_home("MODES")
	var sh: BossRushSheet = await _open("BossRushSheet", home.modes_view.open_bossrush) as BossRushSheet
	snap(8, "rush")
	var st: Dictionary = BossRushRun.store()
	(st["first"] as Array).append("NORMAL"); (st["claimed"] as Array).append("NORMAL"); (st["best"] as Dictionary)["NORMAL"] = 4
	sh.pick("PERFECT"); sh.refresh(); await _wait(6)
	snap(9, "rush_perfect")
	sh.pick("NORMAL"); await _wait(6)
	snap(10, "rush_claimed")
	sh._tell(); await _wait(14)
	snap(11, "rush_note")


func g_treasure() -> void:
	rich_save(); home = await make_home("MODES")
	var sh: TreasureSheet = await _open("TreasureSheet", func() -> void: home.modes_view.call("_on_treasure")) as TreasureSheet
	snap(12, "treasure")
	sh.gates[0].pressed.emit(); await _wait(16)
	snap(13, "treasure_first")


func g_cursed() -> void:
	rich_save(); home = await make_home()
	var pick: CursedPicker = await _open("CursedPicker", func() -> void: home.call("_open_cursed_picker")) as CursedPicker
	snap(14, "cursed")
	for id: String in ["cu_void", "cu_hastened", "cu_burning_floor"]: (pick.slabs["%s" % id] as Button).pressed.emit(); await _wait(3)
	await _wait(6)
	snap(15, "cursed_full")
