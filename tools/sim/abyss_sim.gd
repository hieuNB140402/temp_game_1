extends "res://tools/sim/karma_sim.gd"
## Endless Abyss simulation: bots descend from floor 1 with the real BattleFSM and AbyssRun (data/modes.json), the hero's state
## carried floor to floor, until they fall or reach the cap. Reports how deep each policy gets and what a run pays.
##   godot --headless --path . -s tools/sim/abyss_sim.gd -- <runs> <parry sigma ms> [policies: basic,build1,build2] [curses=never|always|once|rest] [cap=60] [fooled=0.3]
## (curses=once: one Curse at the first milestone, then Blessings; curses=rest: never a Blessing nor a Curse, only rests)
## At a milestone the bot rests below 55% HP, else takes a Curse (curses=always) or a random Blessing of the milestone's rarity.
## Human model on top of karma_sim's: a faster enemy (tempo, Frenzy) spreads the taps (sigma x speed^1.5), and a feint fools the bot
## with probability `fooled` (it taps at the fake, N(0, sigma) around it). Fog is not modelled (the bot always knows parry from dodge).

const ST: Dictionary = {"chapter": 0, "stage": 0, "name": "Endless Abyss", "mutator": "NONE", "rewards": {}}
var fooled: float = 0.3


func _tap_offset(fsm: BattleFSM, hit: Dictionary, sigma: float) -> float:
	var s: float = sigma * pow(maxf(1.0, float(fsm.active_attack.get("speed", 1.0))), 1.5)
	if hit.has("feintOffsetMs") and randf() < fooled: return -float(hit["feintOffsetMs"]) + _gauss(s)
	return float(TimingController.AIM_MS["PARRY" if bool(hit.get("canParry", true)) else "DODGE"]) + _gauss(s)


func _initialize() -> void:
	await process_frame
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var runs: int = int(args[0]) if args.size() > 0 else 10
	var sigma: float = float(args[1]) if args.size() > 1 else 70.0
	var policies: PackedStringArray = args[2].split(",") if args.size() > 2 and not args[2].contains("=") else PackedStringArray(["basic", "build1", "build2"])
	var curse_mode: String = "never"
	var cap: int = 60
	for a: String in args:
		if a.begins_with("curses="): curse_mode = a.trim_prefix("curses=")
		elif a.begins_with("cap="): cap = int(a.trim_prefix("cap="))
		elif a.begins_with("fooled="): fooled = float(a.trim_prefix("fooled="))
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://sim_save_tmp_abyss_%d.dat" % OS.get_process_id()
	var dm: Node = root.get_node("DataManager")
	print("abyss sim: %d runs, sigma %d, curses %s, cap %d, fooled %.2f" % [runs, roundi(sigma), curse_mode, cap, fooled])
	for policy: String in policies:
		var reached: Array[int] = []
		var turns: int = 0
		var floors: int = 0
		var gold: int = 0
		var gems: int = 0
		var deaths: Dictionary = {}   # role of the floor they fell on
		var rules_at_death: int = 0
		for i: int in range(runs):
			sm.reset_save(); sm.data["progression"]["clearedStages"]["1:10"] = true
			seed(1000 + i)
			var ab := AbyssRun.new()
			ab.start(1000 + i)
			var carry: Dictionary = {}
			var blessings: Array = []
			var node: Dictionary = ab.node()
			while true:
				var r: Dictionary = _fight(policy, 0, 0, sigma, dm, node, RunEffects.build(blessings, {}, "NONE", ab.effects()), carry, ST)
				await process_frame   # end the frame: the fight's queued free and deferred calls run, as in the game (else memory piles up)
				turns += int(r["turns"]); floors += 1
				if not bool(r["won"]):
					reached.append(ab.cleared); deaths[str(node["role"])] = int(deaths.get(str(node["role"]), 0)) + 1; rules_at_death += ab.rules.size()
					var paid: Dictionary = ab.pay(false); gold += int(paid.get("gold", 0)); gems += int(paid.get("gems", 0))
					break
				ab.on_clear(str(node["role"]))
				carry = r["carry"] as Dictionary
				if ab.is_milestone(): _milestone(ab, carry, int(r["maxHp"]), blessings, curse_mode, dm)
				if ab.cleared >= cap:
					reached.append(cap)
					var paid2: Dictionary = ab.pay(true); gold += int(paid2.get("gold", 0)); gems += int(paid2.get("gems", 0))
					break
				node = ab.next_floor()
		reached.sort()
		var n: int = reached.size()
		var mean: float = 0.0
		for v: int in reached: mean += float(v)
		print("%-7s floors cleared: p10 %2d  p25 %2d  median %2d  p75 %2d  p90 %2d  mean %4.1f  max %2d | %.1f turns/floor | paid/run %d gold %d gems | fell on %s | rules at death %.1f" % [
			policy, reached[n / 10], reached[n / 4], reached[n / 2], reached[(3 * n) / 4], reached[mini(n - 1, (9 * n) / 10)], mean / float(n), reached[n - 1],
			float(turns) / float(maxi(1, floors)), gold / maxi(1, runs), gems / maxi(1, runs), JSON.stringify(deaths), float(rules_at_death) / float(maxi(1, n))])
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("SIMDONE")
	quit()


func _milestone(ab: AbyssRun, carry: Dictionary, max_hp: int, blessings: Array, curse_mode: String, dm: Node) -> void:
	var hp: int = int(carry.get("hp", max_hp))
	if float(hp) / float(max_hp) < 0.55:
		carry["hp"] = mini(max_hp, hp + roundi(float(max_hp) * ab.heal_pct())); carry.erase("statuses")
		return
	if curse_mode == "rest": return
	if curse_mode == "always" or (curse_mode == "once" and ab.curses.is_empty()):
		var offers: Array[Dictionary] = ab.offer_curses()
		if not offers.is_empty(): ab.take_curse(str(offers[randi() % offers.size()]["id"])); return
	var rank: Dictionary = {"COMMON": 0, "RARE": 1, "EPIC": 2}
	var pool: Array = []
	for bl: Dictionary in dm.get_all_blessings():
		if int(rank.get(str(bl.get("rarity", "COMMON")), 0)) >= int(rank.get(ab.blessing_rarity(), 0)): pool.append(bl)
	if not pool.is_empty(): blessings.append(pool[randi() % pool.size()])
	AbyssRun.trim_blessings(blessings)
