extends "res://tools/sim/abyss_sim.gd"
## Bounty Hunt simulation: bots fight each day's three bounties (data/modes.json `bounty`, BountyRun) with the real BattleFSM, one duel
## at full HP with the bounty's trait and sealed rules, at a given progress level (the highest stage cleared). A BountyWatch counts the
## hero's turns, the hits taken and the Perfects; the conditions are judged as the game judges them. Reports, per level and tier, how
## often the fight is won, how often the bounty is claimed (every condition met), each condition's pass rate, and the counts a won
## fight needs (to set the conditions' N). Bots do not play to the conditions (they take every Execution offered, as always).
##   godot --headless --path . -s tools/sim/bounty_sim.gd -- <days> <parry sigma ms> [policies: basic,build1,build2] [levels=1:5,1:10,...]
##     [fooled=0.3] [scales=0.9,1.0,1.1 (the tiers' statScale)] [n=turns.HARD.8,perfects.HARD.3 (conditions' N)]   (overrides in memory only)
## Run it under a memory cap (systemd-run --user --scope -p MemoryMax=2G); each fight ends its frame.

var _fsm_seen: BattleFSM
var _watch: BountyWatch


func _initialize() -> void:
	await process_frame
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var days: int = int(args[0]) if args.size() > 0 else 20
	var sigma: float = float(args[1]) if args.size() > 1 else 70.0
	var policies: PackedStringArray = args[2].split(",") if args.size() > 2 and not args[2].contains("=") else PackedStringArray(["basic", "build1", "build2"])
	var levels: PackedStringArray = PackedStringArray(["1:5", "1:10", "2:5", "2:10", "3:5"])
	for a: String in args:
		if a.begins_with("fooled="): fooled = float(a.trim_prefix("fooled="))
		elif a.begins_with("levels="): levels = a.trim_prefix("levels=").split(",")
		elif a.begins_with("scales="):
			var sc: PackedStringArray = a.trim_prefix("scales=").split(",")
			var tiers: Array = BountyRun.cfg().get("tiers", []) as Array
			for i: int in mini(sc.size(), tiers.size()): (tiers[i] as Dictionary)["statScale"] = float(sc[i])
		elif a.begins_with("n="):
			for part: String in a.trim_prefix("n=").split(","):
				for v: Variant in BountyRun.cfg().get("conditions", []) as Array:
					if str((v as Dictionary)["id"]) == part.get_slice(".", 0): ((v as Dictionary)["n"] as Dictionary)[part.get_slice(".", 1)] = int(part.get_slice(".", 2))
	root.child_entered_tree.connect(func(n: Node) -> void:   # the fight's FSM joins the tree before it starts: the watch counts from its first turn
		if n is BattleFSM:
			_fsm_seen = n as BattleFSM
			if _watch != null: _watch._fsm = _fsm_seen)
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://sim_save_tmp_bounty_%d.dat" % OS.get_process_id()
	sm.reset_save()
	var dm: Node = root.get_node("DataManager")
	var bus: Node = root.get_node("EventBus")
	var tiers: Array = BountyRun.cfg().get("tiers", []) as Array
	print("bounty sim: %d days, sigma %d, fooled %.2f, tier scales %s, N %s" % [days, roundi(sigma), fooled, JSON.stringify(tiers.map(func(t: Variant) -> float: return float((t as Dictionary)["statScale"]))),
		JSON.stringify((BountyRun.cfg().get("conditions", []) as Array).filter(func(c: Variant) -> bool: return (c as Dictionary).has("n")).map(func(c: Variant) -> String: return "%s %s" % [str((c as Dictionary)["id"]), JSON.stringify((c as Dictionary)["n"])]))])
	var cond_all: Dictionary = {}   # "TIER/cond" -> [fights, passed]
	var need: Dictionary = {}       # "TIER/turns|hits|perfects" -> counts in won fights
	for lk: String in levels:
		var lv: Dictionary = dm.get_stage(int(lk.get_slice(":", 0)), int(lk.get_slice(":", 1)))
		var line: Array[String] = []
		for policy: String in policies:
			var per: Array[String] = []
			for ti: int in tiers.size():
				var fights: int = 0; var won: int = 0; var claimed: int = 0
				for d: int in range(days):
					var b: Dictionary = BountyRun.board("sim%d" % d, lv)[ti]
					seed(9000 + d * 37 + ti * 7 + lk.hash() % 1000)
					_watch = BountyWatch.new([], null)
					_watch.attach(bus)
					var r: Dictionary = _fight(policy, 0, 0, sigma, dm, BountyRun.node_of(b), RunEffects.build([], {}, "NONE", BountyRun.effects_of(b)), {}, ST)
					var ek: int = _fsm_seen.mech.execution_kills if is_instance_valid(_fsm_seen) else 0
					_watch.detach()
					await process_frame   # end the frame: the fight's queued free and deferred calls run, as in the game (else memory piles up)
					var w: BountyWatch = _watch; _watch = null
					var win: bool = bool(r["won"])
					fights += 1; won += 1 if win else 0
					var ok: bool = win
					for v: Variant in b["conditions"] as Array:
						var c: Dictionary = v as Dictionary
						var id: String = str(c["id"]); var n: int = int(c.get("n", 0))
						var met: bool = win
						match id:
							"turns": met = win and w.turns <= n
							"hits": met = win and w.hits <= n
							"perfects": met = win and w.perfects >= n
							"execution": met = win and ek > 0
						var key: String = "%s/%s" % [str(b["tier"]), id]
						var ca: Array = cond_all.get(key, [0, 0]) as Array
						cond_all[key] = [int(ca[0]) + 1, int(ca[1]) + (1 if met else 0)]
						ok = ok and met
					if win:
						for id: String in ["turns", "hits", "perfects"]:
							var k: String = "%s/%s" % [str(b["tier"]), id]
							var arr: Array = need.get(k, []) as Array
							arr.append(int(w.get(id))); need[k] = arr
					claimed += 1 if ok else 0
				per.append("%s %3d%%/%3d%%" % [str((tiers[ti] as Dictionary)["id"]).left(1), roundi(100.0 * won / maxf(1, fights)), roundi(100.0 * claimed / maxf(1, fights))])
			line.append("%-6s %s" % [policy, "  ".join(per)])
		print("level %-4s | won/claimed  %s" % [lk, "  |  ".join(line)])
	var keys: Array = cond_all.keys(); keys.sort()
	var cl: Array[String] = []
	for k: Variant in keys: cl.append("%s %d%% (%d)" % [str(k), roundi(100.0 * float((cond_all[k] as Array)[1]) / maxf(1, float((cond_all[k] as Array)[0]))), int((cond_all[k] as Array)[0])])
	print("pass per condition  " + "  ".join(cl))
	var nk: Array = need.keys(); nk.sort()
	for k: Variant in nk:
		var a: Array = need[k] as Array; a.sort()
		print("won fights %-16s p10 %2d  p25 %2d  median %2d  p75 %2d  p90 %2d" % [str(k), int(a[a.size() / 10]), int(a[a.size() / 4]), int(a[a.size() / 2]), int(a[a.size() * 3 / 4]), int(a[a.size() * 9 / 10])])
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("SIMDONE")
	quit()
