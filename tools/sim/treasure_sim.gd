extends "res://tools/sim/abyss_sim.gd"
## Treasure Hunt simulation: bots walk a day's map (data/modes.json `treasure`, TreasureRun) with the real BattleFSM: battles, elites
## and the boss as fights, trap gauntlets as dodge-only fights, chests (a cursed one opened while the bot holds under 2 Curses),
## the merchant (a draught below 60% HP, then a Blessing) and the altar (blood for a RARE Blessing above 70% HP). The hero's state
## is carried node to node; a fall pays `fallKeepPct` of the bag, the boss all of it. No Second Wind (an ad), so falls are an upper
## bound. Reports, per tier and policy: maps cleared, where they fell, what a map pays, and a replay of the tier's stage for scale.
##   godot --headless --path . -s tools/sim/treasure_sim.gd -- <maps> <parry sigma ms> [policies: basic,build1,build2] [tiers=1,2,3] [route=greedy|random] [fooled=0.3]
## Run it under a memory cap (systemd-run --user --scope -p MemoryMax=2G); each fight ends its frame.

const TST: Dictionary = {"chapter": 0, "stage": 0, "name": "Treasure Hunt", "mutator": "NONE", "rewards": {}}
var route: String = "greedy"
var perfect_dodges: int = 0


func _initialize() -> void:
	await process_frame
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var maps: int = int(args[0]) if args.size() > 0 else 10
	var sigma: float = float(args[1]) if args.size() > 1 else 70.0
	var policies: PackedStringArray = args[2].split(",") if args.size() > 2 and not args[2].contains("=") else PackedStringArray(["basic", "build1", "build2"])
	var tiers: Array[int] = [1, 2, 3]
	for a: String in args:
		if a.begins_with("tiers="): tiers.clear(); for t: String in a.trim_prefix("tiers=").split(","): tiers.append(int(t))
		elif a.begins_with("route="): route = a.trim_prefix("route=")
		elif a.begins_with("fooled="): fooled = float(a.trim_prefix("fooled="))
	root.get_node("EventBus").connect("defense_resolved", func(r: String, _d: int) -> void: if r == "PERFECT_DODGE": perfect_dodges += 1)
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://sim_save_tmp_treasure_%d.dat" % OS.get_process_id()
	var dm: Node = root.get_node("DataManager")
	print("treasure sim: %d maps, sigma %d, route %s, fooled %.2f (no Second Wind)" % [maps, roundi(sigma), route, fooled])
	for tier: int in tiers:
		var td: Dictionary = TreasureRun.tier_def(tier)
		var sk: PackedStringArray = str(td["stage"]).split(":")
		var rew: Dictionary = (dm.get_stage(int(sk[0]), int(sk[1])) as Dictionary).get("rewards", {}) as Dictionary
		print("-- tier %d %s (a replay of %s pays %s)" % [tier, str(td["name"]), str(td["stage"]), JSON.stringify(rew)])
		for policy: String in policies:
			var cleared: int = 0
			var fell: Dictionary = {}
			var paid: Dictionary = {"gold": 0, "upgradeStones": 0, "gems": 0, "standardKeys": 0}
			var found: int = 0; var relics: int = 0; var curses: int = 0; var buys: int = 0; var altars: int = 0
			var traps: int = 0; var trap_hp: float = 0.0; var nodes: Dictionary = {}
			for i: int in range(maps):
				sm.reset_save(); sm.data["progression"]["clearedStages"]["2:5"] = true; sm.data["progression"]["clearedStages"]["1:10"] = true
				seed(5000 + i * 97 + tier * 13)
				var tr: TreasureRun = TreasureRun.begin(tier, 5000 + i * 97 + tier * 13)
				var carry: Dictionary = {}
				var max_hp: int = 0
				var blessings: Array = []
				var won: bool = true
				while true:
					var ch: Array[String] = tr.choices()
					if ch.is_empty(): break
					var id: String = _pick_way(tr, ch, carry, max_hp)
					tr.goto(id)
					var nd: Dictionary = tr.node(id)
					var t: String = str(nd["type"])
					nodes[t] = int(nodes.get(t, 0)) + 1
					if t in ["BATTLE", "ELITE", "BOSS", "TRAP"]:
						var cfg: Dictionary = tr.trap_cfg(nd) if t == "TRAP" else tr.battle_cfg(nd)
						var hp0: float = float(carry.get("hp", max_hp)) / float(maxi(1, max_hp)) if max_hp > 0 else 1.0
						perfect_dodges = 0
						var r: Dictionary = _fight(policy, 0, 0, sigma, dm, cfg, RunEffects.build(blessings, {}, "NONE", tr.curse_defs()), carry, TST)
						await process_frame   # end the frame: the fight's queued free and deferred calls run
						max_hp = int(r["maxHp"])
						if not bool(r["won"]):
							won = false; fell[t] = int(fell.get(t, 0)) + 1
							break
						carry = r["carry"] as Dictionary
						if t == "TRAP":
							traps += 1; trap_hp += hp0 - float(r["hp"])
							if perfect_dodges >= int(cfg["traps"]): tr.take(tr.roll_loot("TRAP_PERFECT", id))
						else: tr.take(tr.roll_loot(t, id))
						if t == "BOSS": break
					elif t == "CHEST":
						var info: Dictionary = TreasureEvents.chest_info(tr, id)
						var c: Dictionary = info["curse"] as Dictionary
						if bool(info["cursed"]) and (tr.run["curses"] as Array).size() < 2:
							(tr.run["curses"] as Array).append(str(c["id"])); curses += 1
							tr.take(tr.roll_loot("CHEST", id, float((TreasureRun.cfg()["chest"] as Dictionary)["cursedMult"])))
						elif not bool(info["cursed"]): tr.take(tr.roll_loot("CHEST", id))
					elif t == "MERCHANT":
						for it: Dictionary in TreasureEvents.stock(tr):
							if int(tr.bag()["gold"]) < int(it["cost"]): continue
							var hpf: float = float(carry.get("hp", max_hp)) / float(maxi(1, max_hp)) if max_hp > 0 else 1.0
							if it.has("healPct") and hpf < 0.6:
								carry["hp"] = mini(max_hp, int(carry.get("hp", max_hp)) + ceili(float(max_hp) * float(it["healPct"]))); carry.erase("statuses")
							elif it.has("rarity"): _bless(blessings, str(it["rarity"]), dm)
							elif it.has("relic"):
								var rid: String = RelicVault.roll_drop("BOSS")
								if not rid.is_empty(): relics += 1
							else: continue
							tr.bag()["gold"] = int(tr.bag()["gold"]) - int(it["cost"]); buys += 1
					elif t == "ALTAR":
						var hp: int = int(carry.get("hp", max_hp))
						if max_hp > 0 and float(hp) / float(max_hp) > 0.7:
							carry["hp"] = hp - ceili(float(hp) * float((TreasureRun.cfg()["altar"] as Dictionary)["bloodPct"]))
							_bless(blessings, "RARE", dm); altars += 1
					tr.finish_node()
				var res: Dictionary = tr.finish(won)
				if won: cleared += 1
				for k: String in paid: paid[k] = int(paid[k]) + int((res["paid"] as Dictionary).get(k, 0))
				for f: Variant in res["found"] as Array:
					if str(f).begins_with("rl_"): relics += 1
					else: found += 1
			print("%-7s cleared %3d%% | fell on %s | paid/map %d gold %d stones %d gems %.2f keys | gear %.2f relics %.2f /map | curses %.2f buys %.2f altars %.2f | trap nodes %.1f/map, %.0f%% HP each" % [
				policy, roundi(100.0 * float(cleared) / float(maps)), JSON.stringify(fell), int(paid["gold"]) / maps, int(paid["upgradeStones"]) / maps, int(paid["gems"]) / maps,
				float(paid["standardKeys"]) / float(maps), float(found) / float(maps), float(relics) / float(maps), float(curses) / float(maps), float(buys) / float(maps),
				float(altars) / float(maps), float(traps) / float(maps), 100.0 * trap_hp / float(maxi(1, traps))])
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("SIMDONE")
	quit()


## The bot's way on: random, or greedy by HP (chests first, a merchant or an altar when they help, elites only when healthy).
func _pick_way(tr: TreasureRun, ch: Array[String], carry: Dictionary, max_hp: int) -> String:
	if route == "random": return ch[randi() % ch.size()]
	var hpf: float = float(carry.get("hp", max_hp)) / float(maxi(1, max_hp)) if max_hp > 0 else 1.0
	var best: String = ch[0]; var top: float = -99.0
	for id: String in ch:
		var t: String = str(tr.node(id)["type"])
		var s: float = {"CHEST": 5.0, "BATTLE": 2.5 if hpf > 0.45 else 1.5, "TRAP": 2.0 if hpf > 0.5 else 0.8, "ELITE": 3.0 if hpf > 0.75 else 0.3,
			"MERCHANT": 4.0 if hpf < 0.6 else 1.0, "ALTAR": 3.0 if hpf > 0.7 else 0.5, "BOSS": 9.0}.get(t, 1.0) as float
		s += randf() * 1.5
		if s > top: top = s; best = id
	return best


func _bless(blessings: Array, rarity: String, dm: Node) -> void:
	var pool: Array = (dm.get_all_blessings() as Array).filter(func(b: Dictionary) -> bool: return str(b.get("rarity", "COMMON")) == rarity)
	if not pool.is_empty(): blessings.append(pool[randi() % pool.size()])
