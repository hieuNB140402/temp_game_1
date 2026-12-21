extends "res://tools/sim/abyss_sim.gd"
## Cursed Expedition simulation: bots play whole campaign stages (every node, the hero's state carried, a random Blessing after
## each won battle, the free Campfire (expedition.json `crossroads`, 10%) at EVENT and REST nodes, no Second Wind) with no Curse, then with random sets of 1, 2
## and 3 Curses (and the hardest 3 if asked), and report the run's win rate and its loot against a plain run:
## loot = win rate x (1 + the Curses' %). Uses abyss_sim's human model (faster enemies widen the taps, a feint fools the bot).
##   godot --headless --path . -s tools/sim/cursed_sim.gd -- <runs per cell> <parry sigma ms> [stages: 1:3,2:5 | all] [policies] [hard]


func _initialize() -> void:
	await process_frame
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var runs: int = int(args[0]) if args.size() > 0 else 10
	var sigma: float = float(args[1]) if args.size() > 1 else 70.0
	var only: PackedStringArray = args[2].split(",") if args.size() > 2 and args[2] != "all" else PackedStringArray()
	var policies: PackedStringArray = args[3].split(",") if args.size() > 3 else PackedStringArray(["basic", "build1", "build2"])
	var sets: Array = ["none", 1, 2, 3]
	if args.has("hard"): sets.append("hard")
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://sim_save_tmp_cursed_%d.dat" % OS.get_process_id()
	var dm: Node = root.get_node("DataManager")
	print("cursed sim: %d runs, sigma %d, fooled %.2f" % [runs, roundi(sigma), fooled])
	print("stage  policy  | " + " | ".join(sets.map(func(s: Variant) -> String: return "%-22s" % ("plain" if str(s) == "none" else "%s curses" % str(s)))))
	var total: Dictionary = {}   # set -> [runs, wins, loot ratio sum]
	for st: Dictionary in dm.get_all_stages():
		var key: String = "%d:%d" % [int(st["chapter"]), int(st["stage"])]
		if not only.is_empty() and not only.has(key): continue
		for policy: String in policies:
			var row: Array[String] = []
			var base_win: float = -1.0
			for set_v: Variant in sets:
				var wins: int = 0
				var pct_sum: float = 0.0
				for i: int in range(runs):
					sm.reset_save()
					seed(4000 + i * 7 + int(st["stage"]) * 101 + int(st["chapter"]) * 1009)
					var cs: Array[Dictionary] = _pick(set_v)
					var pct: float = CursedRun.reward_pct(cs)
					if _run(policy, st, sigma, dm, cs): wins += 1; pct_sum += pct
					await process_frame   # end the frame: queued frees and deferred calls run, as in the game (else GBs pile up)
				var wr: float = float(wins) / float(runs)
				if base_win < 0.0: base_win = wr
				var loot: float = (wr + pct_sum / float(runs)) / maxf(0.01, base_win)   # sum over wins of (1 + pct), against the plain win rate
				row.append("win %3d%%  loot x%4.2f      " % [roundi(wr * 100.0), loot])
				var t: Array = total.get(str(set_v), [0, 0, 0.0]) as Array
				total[str(set_v)] = [int(t[0]) + runs, int(t[1]) + wins, float(t[2]) + loot]
			print("%-6s %-7s | %s" % [key, policy, " | ".join(row)])
	var cells: int = maxi(1, int((total["none"] as Array)[0]) / runs)
	var all_row: Array[String] = []
	for set_v: Variant in sets:
		var t: Array = total[str(set_v)] as Array
		all_row.append("win %3d%%  loot x%4.2f      " % [roundi(100.0 * float(t[1]) / float(t[0])), float(t[2]) / float(cells)])
	print("%-14s | %s" % ["ALL", " | ".join(all_row)])
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("mech ", JSON.stringify(mech))
	print("SIMDONE")
	quit()


## "none": no Curse; n: n distinct Curses at random; "hard": the three +25% FOE Curses with the most bite.
func _pick(set_v: Variant) -> Array[Dictionary]:
	if str(set_v) == "none": return []
	if str(set_v) == "hard": return CursedRun.picks(["cu_hastened", "cu_void", "cu_burning_floor"])
	var ids: Array = []
	for c: Dictionary in ModeCatalog.curses(): ids.append(str(c["id"]))
	ids.shuffle()
	return CursedRun.picks(ids.slice(0, int(set_v)))


## One whole stage run; true when its last node is won.
func _run(policy: String, st: Dictionary, sigma: float, dm: Node, cs: Array[Dictionary]) -> bool:
	var carry: Dictionary = {}
	var blessings: Array = []
	var max_hp: int = 0
	for n: Variant in st.get("nodes", []) as Array:
		var node: Dictionary = n as Dictionary
		if str(node.get("type", "BATTLE")) != "BATTLE":
			if max_hp > 0: carry["hp"] = mini(max_hp, int(carry.get("hp", max_hp)) + roundi(float(max_hp) * float(dm.get_expedition_crossroads()["campfireHealPct"])))   # the free Campfire
			continue
		var r: Dictionary = _fight(policy, int(st["chapter"]), int(st["stage"]), sigma, dm, node, RunEffects.build(blessings, {}, str(st.get("mutator", "NONE")), cs), carry, st)
		_count("fight_turns", int(r["turns"]))
		if not bool(r["won"]): return false
		carry = r["carry"] as Dictionary; max_hp = int(r["maxHp"])
		var pool: Array = dm.get_all_blessings()
		blessings.append(pool[randi() % pool.size()])
	return true
