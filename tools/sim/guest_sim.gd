extends "res://tools/sim/bounty_late_sim.gd"
## The last boss as a guest of the modes (data/modes.json `guest`): what he does to a player who has cleared 5-5, in the gear of that stage, beside the boss whose place he takes.
##   godot --headless --path . -s tools/sim/guest_sim.gd -- <runs> <sigma ms> <hero> <spots: TRIAL,ABYSS20,ABYSS40,ABYSS60,TREASURE,RUSH_NORMAL,RUSH_BRUTAL,SURVIVAL,BOUNTY> <who: usual|guest> [hp mult] [atk mult]
## One fight at full HP for the first five; the rush with its HP carried and the 35% rest after each boss; the arena wave after wave to wave 20 (20% healed a wave, a rest every fifth).
const ST: Dictionary = {"chapter": 0, "stage": 0, "name": "Mode", "mutator": "NONE", "rewards": {}}
var hurt: int = 0


func _run(node: Dictionary, effects: Array[Dictionary], sigma: float, carry: Dictionary) -> Dictionary:
	var fsm := BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_expedition_node(hero_id, ST, node, RunEffects.build([], {}, "NONE", effects), carry)
	fsm.hero_data["skillIds"] = ({"aldric": ALDRIC_BUILD, "samurai": SAMURAI_BUILD, "althea": ALTHEA_BUILD, "valeria": VALERIA_BUILD}[HEROES.find_key(hero_id)] as Array).duplicate()
	var acts: int = 0; var steps: int = 0; var tapped: int = -1; var offset: float = 0.0; var act: String = "PARRY"
	while steps < 80000 and acts < 200:
		steps += 1
		var s: int = fsm.current_state
		if s in [BattleFSM.State.BATTLE_VICTORY, BattleFSM.State.BATTLE_DEFEAT, BattleFSM.State.REVIVE_PROMPT]: break
		if s == BattleFSM.State.PLAYER_DECISION:
			acts += 1
			if fsm.mech.can_execute(fsm): fsm.mech.try_execute(fsm)
			elif not fsm.submit_player_action(_choose(fsm)): fsm.submit_player_action(str(fsm.hero_data.get("basicAttackId", "")))
		elif s == BattleFSM.State.ENEMY_HIT_RESOLVE:
			var hits: Array = fsm.active_attack.get("hits", []) as Array
			if fsm.hit_index < hits.size():
				var hit: Dictionary = hits[fsm.hit_index]
				if tapped != fsm.hit_index:
					tapped = fsm.hit_index
					offset = _gauss(sigma * pow(maxf(1.0, float(fsm.active_attack.get("speed", 1.0))), 1.5))
					act = "PARRY" if bool(hit.get("canParry", true)) else "DODGE"
					if not RunRules.defense_allowed(fsm, act): act = "DODGE" if RunRules.defense_allowed(fsm, "DODGE") else ""
				if not act.is_empty() and offset > -9999.0 and float(fsm._state_elapsed_ms) >= float(hit.get("impactTimeMs", 0)) + float(TimingController.AIM_MS[act]) + offset:
					fsm.submit_defense_tap(act); offset = -99999.0
		else: tapped = -1
		fsm.step_combat(20)
	var out: Dictionary = {"won": fsm.current_state == BattleFSM.State.BATTLE_VICTORY, "acts": acts, "hp": float(fsm.player_hp) / float(fsm.player_max_hp), "max": fsm.player_max_hp, "carry": RunCarry.capture(fsm), "id": str(fsm.enemy_data.get("id", ""))}
	fsm.queue_free()
	return out


func _heal(r: Dictionary, share: float) -> Dictionary:
	var c: Dictionary = r["carry"] as Dictionary
	c["hp"] = mini(int(r["max"]), int(c.get("hp", r["max"])) + roundi(float(r["max"]) * share))
	return c


func _initialize() -> void:
	await process_frame
	await process_frame
	var a: PackedStringArray = OS.get_cmdline_user_args()
	hero_id = str(HEROES[a[2]])
	dm = root.get_node("DataManager"); im = root.get_node("InventoryManager"); sm = root.get_node("SaveManager")
	bal = JSON.parse_string(FileAccess.get_file_as_string("res://data/balance.json")) as Dictionary
	sm.save_path = "user://sim_guest_%d.dat" % OS.get_process_id(); sm.reset_save()
	for st: Variant in dm.get_all_stages(): sm.data["progression"]["clearedStages"][ModeScale.key_of(st as Dictionary)] = true
	_set_gear(int((bal["gearLevels"] as Array)[29]))
	var g: Dictionary = ModeCatalog.cfg()["guest"] as Dictionary
	if a[4] == "usual": g["after"] = "never"
	for m: Variant in (g["modes"] as Dictionary).values():
		if a.size() > 5: (m as Dictionary)["hp"] = float(a[5])
		if a.size() > 6: (m as Dictionary)["atk"] = float(a[6])
	var sigma: float = float(a[1]); var n: int = int(a[0])
	for spot: String in a[3].split(","):
		seed(77)
		var won: int = 0; var acts: Array[int] = []; var left: float = 0.0; var fell: Dictionary = {}; var line: String = ""
		for i: int in n:
			if spot.begins_with("RUSH"):
				var r := BossRushRun.new(spot.trim_prefix("RUSH_"), 100 + i); var carry: Dictionary = {}; var ok: bool = true
				for b: int in r.count():
					var f: Dictionary = _run(r.node(b), r.effects(), sigma, carry); await process_frame
					if not bool(f["won"]): ok = false; fell[b + 1] = int(fell.get(b + 1, 0)) + 1; break
					carry = _heal(f, 0.35)
					if r.is_last(b): acts.append(int(f["acts"])); left += float(f["hp"])
				won += 1 if ok else 0
			elif spot == "SURVIVAL":
				var r2 := SurvivalRun.new(8000 + i); var c2: Dictionary = {}; var nd: Dictionary = r2.node()
				while r2.wave <= 20:
					var f2: Dictionary = _run(nd, r2.effects(), sigma, c2); await process_frame
					if not bool(f2["won"]): fell[r2.wave] = int(fell.get(r2.wave, 0)) + 1; break
					r2.cleared = r2.wave
					if r2.wave in [10, 20]: acts.append(int(f2["acts"]))
					c2 = _heal(f2, SurvivalRun.heal_pct() + (0.35 if SurvivalRun.is_pick_wave(r2.wave) else 0.0))
					if r2.wave == 20: won += 1; break
					nd = r2.next_node()
			else:
				var node: Dictionary = {}; var fx1: Array[Dictionary] = []
				if spot == "TRIAL": node = {"role": "BOSS", "enemyId": str(g["enemyId"]) if a[4] == "guest" else "enemy_veyrath"}; node.merge(TrialRun.scales(10, "BOSS", str(node["enemyId"]))); node["shieldLayers"] = 3
				elif spot == "TREASURE": node = {"role": "BOSS", "enemyId": str(g["enemyId"]) if a[4] == "guest" else "enemy_veyrath"}; node.merge(TreasureRun.scales(3, "BOSS", str(node["enemyId"]))); node["shieldLayers"] = 3
				else:
					var ab := AbyssRun.new(); ab.start(500 + i)
					for fl: int in int(spot.trim_prefix("ABYSS")) - 1: node = ab.next_floor()
					fx1 = ab.rules
				node["type"] = "BATTLE"
				var f3: Dictionary = _run(node, fx1, sigma, {}); await process_frame
				if bool(f3["won"]): won += 1; acts.append(int(f3["acts"])); left += float(f3["hp"])
				line = "%s hp x%.1f atk x%.2f" % [str(f3["id"]).trim_prefix("enemy_"), float(node["hpScale"]), float(node["atkScale"])]
		acts.sort()
		print("G %-12s %-8s s%s %-6s won %3d%%  actions %3s  hp left %2d%%  fell %s  %s" % [spot, a[2], a[1], a[4], roundi(100.0 * won / n), str(acts[acts.size() / 2]) if not acts.is_empty() else "-", roundi(100.0 * left / maxi(1, won)), JSON.stringify(fell), line])
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	quit()
