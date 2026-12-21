extends "res://tools/sim/abyss_sim.gd"
## Trial Tower simulation: bots climb a week's tower (data/modes.json `trial`, TrialRun) with the real BattleFSM, one fight a floor,
## full HP, the floor's rules, no Blessings; a loss costs a try, a win keeps it. Over many weeks (each a different tower), reports how
## high each policy gets on the free tries alone and with every ad try, how many tries it spends, and each floor's win rate (with the
## rules that beat the bots most). Uses abyss_sim's human model (faster enemies widen the taps, a feint fools the bot).
##   godot --headless --path . -s tools/sim/trial_sim.gd -- <weeks> <parry sigma ms> [policies: basic,build1,build2] [fooled=0.3] [scales=0.9,0.9,...]
## Run it under a memory cap (systemd-run --user --scope -p MemoryMax=2G); each fight ends its frame.


func _initialize() -> void:
	await process_frame
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var weeks: int = int(args[0]) if args.size() > 0 else 10
	var sigma: float = float(args[1]) if args.size() > 1 else 70.0
	var policies: PackedStringArray = args[2].split(",") if args.size() > 2 and not args[2].contains("=") else PackedStringArray(["basic", "build1", "build2"])
	for a: String in args:   # scales=0.9,1.0,... tries other multipliers on the campaign nodes, one a floor (data `scaleMult`; in memory only)
		if a.begins_with("fooled="): fooled = float(a.trim_prefix("fooled="))
		elif a.begins_with("scales="): TrialRun.cfg()["scaleMult"] = Array(a.trim_prefix("scales=").split(",")).map(func(x: String) -> float: return float(x))
	TrialRun._cache_week = -100000
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://sim_save_tmp_trial_%d.dat" % OS.get_process_id()
	var dm: Node = root.get_node("DataManager")
	var free_tries: int = int(TrialRun.cfg().get("lossesPerWeek", 5))
	var all_tries: int = free_tries + int(TrialRun.cfg().get("adRetriesPerWeek", 10))
	var n_floors: int = TrialRun.floors()
	var week0: int = TrialRun.week_index()
	print("trial sim: %d weeks, sigma %d, fooled %.2f, tries %d free / %d with ads, scales %s" % [weeks, roundi(sigma), fooled, free_tries, all_tries, JSON.stringify(TrialRun.cfg()["scaleMult"])])
	var per_floor: Dictionary = {}   # floor -> [fights, wins]
	var rule_loss: Dictionary = {}   # rule id -> [fights, losses]
	for policy: String in policies:
		var reach_free: Array[int] = []
		var reach_all: Array[int] = []
		var ads_used: int = 0
		var paid: Dictionary = {"gold": 0, "upgradeStones": 0, "gems": 0}
		for w: int in range(weeks):
			var week: int = week0 + w
			sm.reset_save(); sm.data["progression"]["clearedStages"]["1:10"] = true
			var f: int = 1
			var losses: int = 0
			var free_top: int = -1
			var tries: int = 0
			while f <= n_floors and losses < all_tries:
				if losses >= free_tries and free_top < 0: free_top = f - 1
				seed(7000 + w * 131 + f * 17 + tries * 7)
				tries += 1
				var d: Dictionary = TrialRun.floor_def(f, week)
				var node: Dictionary = {"type": "BATTLE", "role": d["role"], "enemyId": d["enemyId"], "statScale": d["statScale"], "hpScale": d["hpScale"], "atkScale": d["atkScale"], "shieldLayers": d["shieldLayers"]}
				var rules: Array[Dictionary] = TrialRun.effects(f, week)
				var r: Dictionary = _fight(policy, 0, f, sigma, dm, node, RunEffects.build([], {}, "NONE", rules), {}, ST)
				await process_frame   # end the frame: the fight's queued free and deferred calls run, as in the game (else memory piles up)
				var won: bool = bool(r["won"])
				var pf: Array = per_floor.get(f, [0, 0]) as Array
				per_floor[f] = [int(pf[0]) + 1, int(pf[1]) + (1 if won else 0)]
				for rule: Dictionary in rules:
					var rl: Array = rule_loss.get(str(rule["id"]), [0, 0]) as Array
					rule_loss[str(rule["id"])] = [int(rl[0]) + 1, int(rl[1]) + (0 if won else 1)]
				if won:
					var rew: Dictionary = TrialRun.reward(f)
					for k: String in paid: paid[k] = int(paid[k]) + int(rew.get(k, 0))
					f += 1
				else: losses += 1
			if free_top < 0: free_top = f - 1
			reach_free.append(free_top); reach_all.append(f - 1)
			ads_used += maxi(0, losses - free_tries)
		print("%-7s free tries: %s | with ads: %s | ads used/week %.1f | paid/week %d gold %d stones %d gems" % [policy, _dist(reach_free, n_floors), _dist(reach_all, n_floors),
			float(ads_used) / float(weeks), int(paid["gold"]) / weeks, int(paid["upgradeStones"]) / weeks, int(paid["gems"]) / weeks])
	var fl: Array[String] = []
	for f: int in range(1, n_floors + 1):
		var pf: Array = per_floor.get(f, [0, 0]) as Array
		fl.append("%d:%d%%" % [f, roundi(100.0 * float(pf[1]) / float(maxi(1, int(pf[0]))))])
	print("win per fight by floor  " + "  ".join(fl))
	var worst: Array = rule_loss.keys()
	worst.sort_custom(func(a: Variant, b: Variant) -> bool: return _loss(rule_loss[a]) > _loss(rule_loss[b]))
	var wl: Array[String] = []
	for id: Variant in worst: wl.append("%s %d%% (%d)" % [str(id), roundi(100.0 * _loss(rule_loss[id])), int((rule_loss[id] as Array)[0])])
	print("loss per fight by rule  " + "  ".join(wl))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("SIMDONE")
	quit()


func _loss(a: Variant) -> float: return float((a as Array)[1]) / float(maxi(1, int((a as Array)[0])))


## "median 7, 10/10 in 35%" for floors reached.
func _dist(v: Array[int], top: int) -> String:
	var s: Array[int] = v.duplicate(); s.sort()
	var all: int = s.filter(func(x: int) -> bool: return x >= top).size()
	var mean: float = 0.0
	for x: int in s: mean += float(x)
	return "p25 %2d median %2d mean %4.1f, top in %3d%%" % [s[s.size() / 4], s[s.size() / 2], mean / float(maxi(1, s.size())), roundi(100.0 * float(all) / float(maxi(1, s.size())))]
