extends "res://tools/sim/abyss_sim.gd"
## Survival Arena simulation: bots fight wave after wave (data/modes.json `survival`, SurvivalRun) with the real BattleFSM and the
## enemy's affixes (EnemyAffixes), the hero's state carried, 20% of Max HP back after each wave; on a pick wave the bot rests below 50%
## HP, else takes a random Blessing of the pick's rarity (at most `maxBlessings`, the oldest fading; never the spoils: they do not change
## the fight). Second Winds a run: `revive` (default 1; 0 to compare). Reports, per policy: the waves cleared (p25 / median / p75), the
## share reaching each milestone, enemy actions per wave, and the waves lost by the affixes present (which ones end runs).
##   godot --headless --path . -s tools/sim/survival_sim.gd -- <runs> <parry sigma ms> [policies: basic,build1,build2]
##     [revive=1] [max=40] [scale=0.85] [growth=0.08] [cap=0] [affixes=1] [cut=0.6] [fury=1.4] [regen=0.3] [swift=1.2] [hexap=1]
##     [fooled=0.3]   (overrides in memory only; affixes=0 fights with none)
## Run it under a memory cap (systemd-run --user --scope -p MemoryMax=2G); each fight ends its frame.


func _set_affix(c: Dictionary, id: String, key: String, v: float) -> void:
	for a: Variant in c["affixes"] as Array:
		if str((a as Dictionary)["id"]) == id: (a as Dictionary)[key] = v


func _initialize() -> void:
	await process_frame
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var runs: int = int(args[0]) if args.size() > 0 else 20
	var sigma: float = float(args[1]) if args.size() > 1 else 70.0
	var policies: PackedStringArray = args[2].split(",") if args.size() > 2 and not args[2].contains("=") else PackedStringArray(["basic", "build1", "build2"])
	var revives: int = 1
	var max_wave: int = 40
	var c: Dictionary = SurvivalRun.cfg()
	for a: String in args:
		if a.begins_with("fooled="): fooled = float(a.trim_prefix("fooled="))
		elif a.begins_with("revive="): revives = int(a.trim_prefix("revive="))
		elif a.begins_with("max="): max_wave = int(a.trim_prefix("max="))
		elif a.begins_with("scale="): c["statScale"] = float(a.trim_prefix("scale="))
		elif a.begins_with("growth="): (c["growth"] as Dictionary)["perWave"] = float(a.trim_prefix("growth="))
		elif a.begins_with("cap="): (c["growth"] as Dictionary)["cap"] = float(a.trim_prefix("cap="))
		elif a.begins_with("affixes=") and int(a.trim_prefix("affixes=")) == 0: c["affixCount"] = []
		elif a.begins_with("cut="): _set_affix(c, "GUARD", "cut", float(a.trim_prefix("cut=")))
		elif a.begins_with("fury="): _set_affix(c, "FURY", "atkMult", float(a.trim_prefix("fury=")))
		elif a.begins_with("regen="): _set_affix(c, "REGEN", "healPct", float(a.trim_prefix("regen=")))
		elif a.begins_with("swift="): _set_affix(c, "SWIFT", "tempo", float(a.trim_prefix("swift=")))
		elif a.begins_with("hexap="): _set_affix(c, "HEX", "apDrain", float(a.trim_prefix("hexap=")))
	max_turns = 200
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://sim_save_tmp_surv_%d.dat" % OS.get_process_id()
	var dm: Node = root.get_node("DataManager")
	sm.reset_save()
	for v: Variant in dm.call("get_all_stages") as Array:
		var s: Dictionary = v as Dictionary
		sm.data["progression"]["clearedStages"]["%d:%d" % [int(s["chapter"]), int(s["stage"])]] = true   # Survival opens after 3-5: always the top level
	var p: Dictionary = SurvivalRun.pick_cfg()
	var rar: String = str(p.get("blessingRarity", "RARE"))
	var rest: float = float(p.get("healPct", 0.35))
	var heal: float = SurvivalRun.heal_pct()
	var marks: Array[int] = []
	for m: Dictionary in SurvivalRun.milestones(): marks.append(int(m["wave"]))
	var fxs: Array[String] = []
	for a: Variant in c["affixes"] as Array:
		var d: Dictionary = a as Dictionary
		fxs.append("%s %s" % [str(d["id"]).to_lower(), str(d.get("cut", d.get("atkMult", d.get("healPct", d.get("tempo", d.get("apDrain", "")))))) ])
	print("survival sim: %d runs, sigma %d, revives %d, scale %.2f, growth %.2f cap %.2f, affix count %s, affixes %s, fooled %.2f, max wave %d" % [runs, roundi(sigma), revives,
		float(c["statScale"]), float(c["growth"]["perWave"]), float(c["growth"]["cap"]), str((c.get("affixCount", []) as Array).map(func(v: Variant) -> String: return "%d@%d" % [int((v as Dictionary)["count"]), int((v as Dictionary)["from"])])), ", ".join(fxs), fooled, max_wave])
	for policy: String in policies:
		var reached: Array[int] = []; var at_ms: Dictionary = {}; var used: int = 0; var acts: int = 0; var waves_fought: int = 0; var lost_to: Dictionary = {}
		for i: int in runs:
			seed(9000 + i * 37 + policy.hash() % 101)
			var r := SurvivalRun.new(8000 + i)
			var carry: Dictionary = {}
			var blessings: Array = []
			revive_left = revives
			var n: Dictionary = r.node()
			while r.wave <= max_wave:
				var res: Dictionary = _fight(policy, 0, 0, sigma, dm, n, RunEffects.build(blessings, {}, "NONE", r.effects()), carry, ST)
				await process_frame   # end the frame: the fight's queued free and deferred calls run, as in the game
				acts += int(res["turns"]); waves_fought += 1
				if not bool(res["won"]):
					for a: Variant in n.get("affixes", []) as Array: lost_to[str((a as Dictionary)["id"])] = int(lost_to.get(str((a as Dictionary)["id"]), 0)) + 1
					break
				r.cleared = r.wave
				carry = res["carry"] as Dictionary
				var max_hp: int = int(res["maxHp"])
				var hp: int = int(carry.get("hp", max_hp))
				carry["hp"] = mini(max_hp, hp + roundi(float(max_hp) * heal))
				if SurvivalRun.is_pick_wave(r.wave):
					if float(carry["hp"]) / float(max_hp) < 0.5:
						carry["hp"] = mini(max_hp, int(carry["hp"]) + maxi(1, roundi(float(max_hp) * rest))); carry.erase("statuses")
					else:
						_bless(blessings, dm, rar); SurvivalRun.trim_blessings(blessings)
				n = r.next_node()
			used += revives - revive_left
			reached.append(r.cleared)
			for w: int in marks: if r.cleared >= w: at_ms[w] = int(at_ms.get(w, 0)) + 1
		reached.sort()
		var q := func(f: float) -> int: return reached[clampi(int(f * float(reached.size())), 0, reached.size() - 1)]
		var ms: Array[String] = []
		for w: int in marks: ms.append("%d:%d%%" % [w, roundi(100.0 * float(at_ms.get(w, 0)) / float(maxi(1, runs)))])
		print("%-6s waves p25/med/p75 %d/%d/%d  max %d  reach %s  SW %.2f  %.1f enemy acts/wave  lost with %s" % [policy, q.call(0.25), q.call(0.5), q.call(0.75), reached.back(),
			" ".join(ms), float(used) / float(maxi(1, runs)), float(acts) / float(maxi(1, waves_fought)), str(lost_to)])
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("SIMDONE")
	quit()


func _bless(blessings: Array, dm: Node, rar: String) -> void:
	var rank: Dictionary = {"COMMON": 0, "RARE": 1, "EPIC": 2}
	var pool: Array = []
	for bl: Dictionary in dm.get_all_blessings():
		if int(rank.get(str(bl.get("rarity", "COMMON")), 0)) >= int(rank.get(rar, 0)): pool.append(bl)
	if not pool.is_empty(): blessings.append(pool[randi() % pool.size()])
