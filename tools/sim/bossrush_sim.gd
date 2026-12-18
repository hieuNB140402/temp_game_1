extends "res://tools/sim/abyss_sim.gd"
## Boss Rush simulation: bots run the rush (data/modes.json `bossrush`, BossRushRun) with the real BattleFSM, boss after boss with the
## hero's state carried, at a given progress level (the highest stage cleared), per variant. After each boss but the last the bot rests
## below 50% HP, else takes a random Blessing of the pick's rarity (never the spoils: they do not change the fight). One Second Wind a
## run (the ad is watched). Reports, per level, variant and policy: how often the rush is cleared, where the bots fall, the hits taken
## in a clear (median, FLAWLESS share), the Second Winds used and what the week's reward is.
##   godot --headless --path . -s tools/sim/bossrush_sim.gd -- <runs> <parry sigma ms> [policies: basic,build1,build2] [levels=2:5,3:3,3:5]
##     [variants=NORMAL,BRUTAL,PERFECT,CURSED] [scale=1.0 (the rush's statScale)] [brutal=1.3] [revive=1] [fooled=0.3]   (overrides in memory only)
## Run it under a memory cap (systemd-run --user --scope -p MemoryMax=2G); each fight ends its frame.

var _hits: int = 0


func _initialize() -> void:
	await process_frame
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var runs: int = int(args[0]) if args.size() > 0 else 20
	var sigma: float = float(args[1]) if args.size() > 1 else 70.0
	var policies: PackedStringArray = args[2].split(",") if args.size() > 2 and not args[2].contains("=") else PackedStringArray(["basic", "build1", "build2"])
	var levels: PackedStringArray = PackedStringArray(["2:5", "3:3", "3:5"])
	var variants: PackedStringArray = PackedStringArray(["NORMAL", "BRUTAL", "PERFECT", "CURSED"])
	var revives: int = 1
	for a: String in args:
		if a.begins_with("fooled="): fooled = float(a.trim_prefix("fooled="))
		elif a.begins_with("levels="): levels = a.trim_prefix("levels=").split(",")
		elif a.begins_with("variants="): variants = a.trim_prefix("variants=").split(",")
		elif a.begins_with("scale="): BossRushRun.cfg()["statScale"] = float(a.trim_prefix("scale="))
		elif a.begins_with("brutal="): BossRushRun.variant_def("BRUTAL")["statScale"] = float(a.trim_prefix("brutal="))
		elif a.begins_with("revive="): revives = int(a.trim_prefix("revive="))
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://sim_save_tmp_rush_%d.dat" % OS.get_process_id()
	var dm: Node = root.get_node("DataManager")
	root.get_node("EventBus").connect("defense_resolved", func(r: String, _d: int) -> void: if r == "HIT": _hits += 1)
	var rar: String = str((BossRushRun.cfg().get("pick", {}) as Dictionary).get("blessingRarity", "RARE"))
	var heal: float = float((BossRushRun.cfg().get("pick", {}) as Dictionary).get("healPct", 0.35))
	print("boss rush sim: %d runs, sigma %d, scale %.2f, brutal %.2f, revives %d, fooled %.2f" % [runs, roundi(sigma), float(BossRushRun.cfg().get("statScale", 1.0)), float(BossRushRun.variant_def("BRUTAL").get("statScale", 1.0)), revives, fooled])
	for lk: String in levels:
		_clear_to(sm, dm, int(lk.get_slice(":", 0)), int(lk.get_slice(":", 1)))
		for v: String in variants:
			var rew: Dictionary = BossRushRun.reward(v)
			var line: Array[String] = []
			for policy: String in policies:
				var cleared: int = 0; var fell: Dictionary = {}; var hits_won: Array[int] = []; var flawless: int = 0; var used: int = 0; var turns: int = 0
				for i: int in runs:
					seed(5000 + i * 31 + lk.hash() % 997 + v.hash() % 89)
					var r := BossRushRun.new(v, 7000 + i)
					var carry: Dictionary = {}
					var blessings: Array = []
					_hits = 0; revive_left = revives
					var won_all: bool = true
					for b: int in r.count():
						var res: Dictionary = _fight(policy, 0, 0, sigma, dm, r.node(b), RunEffects.build(blessings, {}, "NONE", r.effects()), carry, ST)
						await process_frame   # end the frame: the fight's queued free and deferred calls run, as in the game
						turns += int(res["turns"])
						if not bool(res["won"]):
							won_all = false; fell[b + 1] = int(fell.get(b + 1, 0)) + 1
							break
						carry = res["carry"] as Dictionary
						if r.is_last(b): break
						var max_hp: int = int(res["maxHp"])
						if float(carry.get("hp", max_hp)) / float(max_hp) < 0.5:
							carry["hp"] = mini(max_hp, int(carry.get("hp", max_hp)) + maxi(1, roundi(float(max_hp) * heal))); carry.erase("statuses")
						else: _bless(blessings, dm, rar)
					used += revives - revive_left
					if won_all:
						cleared += 1; hits_won.append(_hits); flawless += 1 if _hits == 0 else 0
				hits_won.sort()
				var med: String = str(hits_won[hits_won.size() / 2]) if not hits_won.is_empty() else "-"
				line.append("%-6s clear %3d%%  fell at %s  hits med %s  flawless %d%%  SW %.2f  %.1f t/run" % [policy, roundi(100.0 * cleared / maxf(1, runs)), JSON.stringify(fell), med,
					roundi(100.0 * flawless / maxf(1, runs)), float(used) / float(maxi(1, runs)), float(turns) / float(maxi(1, runs))])
			print("level %-4s %-7s week %s\n    %s" % [lk, v, BossRushRun.reward_text(rew), "\n    ".join(line)])
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("SIMDONE")
	quit()


func _clear_to(sm: Node, dm: Node, ch: int, st: int) -> void:
	sm.reset_save()
	for v: Variant in dm.call("get_all_stages") as Array:
		var s: Dictionary = v as Dictionary
		if int(s["chapter"]) < ch or (int(s["chapter"]) == ch and int(s["stage"]) <= st): sm.data["progression"]["clearedStages"]["%d:%d" % [int(s["chapter"]), int(s["stage"])]] = true


func _bless(blessings: Array, dm: Node, rar: String) -> void:
	var rank: Dictionary = {"COMMON": 0, "RARE": 1, "EPIC": 2}
	var pool: Array = []
	for bl: Dictionary in dm.get_all_blessings():
		if int(rank.get(str(bl.get("rarity", "COMMON")), 0)) >= int(rank.get(rar, 0)): pool.append(bl)
	if not pool.is_empty(): blessings.append(pool[randi() % pool.size()])
