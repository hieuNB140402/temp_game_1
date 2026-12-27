extends "res://tools/sim/combat_sim.gd"
## A whole stage as it is played, with the stage's own rule (miasma, fog, skies): HP, AP and statuses go from fight to fight, a random Blessing after each,
## the campfire (no ads) at both stops. Aldric with his free skills unless BUILD says otherwise.
##   godot --headless --path . -s tools/sim/stage_run_sim.gd -- <runs> <hero> <ch:st,...> <profile,...>
## profile: sigma in ms, with "s" for a sloppy player (10% forgets to tap, 12% parries a red hit, 55% dodges a gold one, 20% basic attacks when a skill is ready): 90,130,130s
## env GEAR: R level a stage (default REAL, what newcomer_gear.py says a player of 60 minutes a day has); SKILLS=<id@stage index,...>: tree skills owned from that stage on
## env OVR=<json {"1:2": {"NORMAL|ELITE|FINAL": [hpScale, atkScale, shieldLayers]}}>, MIASMA=<share a turn>, HEAL=<share a Perfect Parry gives back on top>, ANYPARRY=<share any Parry gives back>, REST=<campfire share> (REST2: only the stop before the finale), NOMUT=1, FOGHAND=<sigma factor in fog>
const REAL: Array[int] = [0, 1, 1, 1, 1, 1, 2, 2, 5, 11, 11, 11, 12, 13, 14, 18, 18, 19, 20, 21, 24, 26, 27, 29, 30, 30, 30, 30, 30, 30]
var slop: bool = false
var foggy: bool = false


func _initialize() -> void:
	await process_frame
	await process_frame
	var a: PackedStringArray = OS.get_cmdline_user_args(); var runs: int = int(a[0])
	hero_id = str(HEROES[a[1]]); sm = root.get_node("SaveManager"); dm = root.get_node("DataManager"); im = root.get_node("InventoryManager"); var em: Node = root.get_node("ExpeditionManager")
	sm.save_path = "user://sr.dat"; sm.reset_save(); sm.data["roster"]["selectedHeroId"] = hero_id
	var env: Callable = func(k: String) -> String: return OS.get_environment(k)
	if env.call("MIASMA") != "": ((dm.get_mutator("POISON_MIASMA") as Dictionary)["triggers"] as Array)[0]["loseMaxHpPct"] = float(env.call("MIASMA"))
	for h: Array in [["HEAL", true], ["ANYPARRY", false]]:
		if env.call(h[0]) == "": continue
		for t: Dictionary in (dm.get_mutator("POISON_MIASMA") as Dictionary)["triggers"]: if str(t["on"]) == "parry" and bool(t.get("perfect", false)) == bool(h[1]): t["healMaxHpPct"] = float(env.call(h[0]))
	var cx: Dictionary = dm.call("get_expedition_crossroads"); var rest: float = float(env.call("REST")) if env.call("REST") != "" else float(cx["campfireHealPct"]); var rest2: float = float(env.call("REST2")) if env.call("REST2") != "" else rest
	var ovr: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(env.call("OVR"))) as Dictionary if env.call("OVR") != "" else {}
	var skills: String = env.call("SKILLS") if env.call("SKILLS") != "" else "sk_aldric_rend@5,sk_aldric_pierce@14"
	var idx: int = -1
	for st: Dictionary in dm.get_all_stages():
		idx += 1
		var key: String = "%d:%d" % [int(st["chapter"]), int(st["stage"])]
		if not key in a[2].split(","): continue
		var level: int = int(env.call("GEAR").split(",")[idx]) if env.call("GEAR") != "" else REAL[idx]
		var own: Array = []
		for p: String in skills.split(","): if idx >= int(p.get_slice("@", 1)): own.append(p.get_slice("@", 0))
		OS.set_environment("PLUS", ",".join(own))
		_set_gear(level)
		if ovr.has(key):
			var bt: Array = (st["nodes"] as Array).filter(func(n: Dictionary) -> bool: return str(n["type"]) == "BATTLE")
			for i: int in range(bt.size()):
				var rk: String = "FINAL" if i == bt.size() - 1 else str(bt[i]["role"])
				if (ovr[key] as Dictionary).has(rk):
					var v: Array = ovr[key][rk]; bt[i]["hpScale"] = float(v[0]); bt[i]["atkScale"] = float(v[1]); bt[i]["shieldLayers"] = int(v[2])
		foggy = str(st.get("mutator", "")) == "BLIND_FOG"
		for prof: String in a[3].split(","):
			slop = prof.ends_with("s"); var sigma: float = float(prof.trim_suffix("s"))
			if foggy and env.call("FOGHAND") != "": sigma *= float(env.call("FOGHAND"))
			seed(int(env.call("SIMSEED")) * 1000 + idx)
			var won: int = 0; var hp: float = 0.0; var acts: Array = []; var secs: Array = []; var by: Dictionary = {}; var fa: Dictionary = {}; var lost: Dictionary = {}
			for r: int in range(runs):
				em.start_stage_expedition(int(st["chapter"]), int(st["stage"]))
				if env.call("NOMUT") == "1": em.mutator = "NONE"
				var act: int = 0; var ms: float = 0.0; var ok: bool = false; var stops: int = 0
				var max_hp: int = int(_hero_stats()["maxHp"]); var before: float = 1.0
				while true:
					var nd: Dictionary = em.get_current_node()
					if str(nd.get("type", "BATTLE")) != "BATTLE":
						stops += 1; cx["campfireHealPct"] = rest2 if str(nd["type"]) == "REST" else rest; em.apply_campfire(max_hp, 9, false)
						if em.persistent_hp > 0: before = float(em.persistent_hp) / float(max_hp)
					else:
						var f: Dictionary = _run(st, nd, sigma, em); act += int(f["actions"]); ms += float(f["ms"])
						var role: String = "FINAL" if em.is_final_node() else str(nd.get("role", ""))
						if not fa.has(role): fa[role] = [0, 0, 0.0]
						fa[role][0] += 1; fa[role][1] += int(f["actions"]); fa[role][2] += before - float(f["hp"]) / float(max_hp); before = float(f["hp"]) / float(max_hp)
						if not bool(f["won"]):
							lost[role] = int(lost.get(role, 0)) + 1; var who: String = str(nd["enemyId"]).replace("enemy_", ""); by[who] = int(by.get(who, 0)) + 1; break
						em.record_battle_clear(int(f["hp"]), int(f["ap"]), f["carry"])
						if em.is_final_node(): hp += float(f["hp"]) / float(max_hp); ok = true; break
						var picks: Array = em.roll_blessing_choices(3); em.add_blessing(str(picks[0]["id"]))
					em.advance_to_next_node()
				em.active_run = false
				if ok: won += 1; acts.append(act); secs.append(ms / 1000.0 + 4.0 * act)
				await process_frame
			acts.sort(); secs.sort()
			var per: Dictionary = {}
			for k: String in fa: per[k] = [snappedf(float(fa[k][1]) / float(fa[k][0]), 0.1), snappedf(float(fa[k][2]) / float(fa[k][0]), 0.01)]
			print("RUN " + JSON.stringify({"hero": a[1], "st": key, "p": prof, "seed": int(env.call("SIMSEED")), "gear": level, "n": runs, "won": won, "hp": snappedf(hp / maxf(1.0, won), 0.01), "acts": acts[acts.size() / 2] if won else 0, "min": snappedf(float(secs[secs.size() / 2]) / 60.0, 0.1) if won else 0.0, "per": per, "lost": lost, "by": by}))
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://sr.dat"))
	quit()


func _run(stage: Dictionary, node: Dictionary, sigma: float, em: Node) -> Dictionary:
	var fsm := BattleFSM.new(); fsm.auto_process = false; root.add_child(fsm)
	fsm.start_expedition_node(hero_id, stage, node, em.run_effects(), em.carry_for_next_node())
	fsm.hero_data["skillIds"] = _starter_build() if OS.get_environment("BUILD") != "full" else ({"aldric": ALDRIC_BUILD, "samurai": SAMURAI_BUILD, "althea": ALTHEA_BUILD, "valeria": VALERIA_BUILD}[HEROES.find_key(hero_id)] as Array).duplicate()
	var basic: String = str(fsm.hero_data.get("basicAttackId", ""))
	var actions: int = 0; var ms: float = 0.0; var tapped: int = -1; var offset: float = 0.0; var act: String = "PARRY"; var steps: int = 0
	while steps < 90000 and actions < 150:
		steps += 1; var s: int = fsm.current_state
		if s in [BattleFSM.State.BATTLE_VICTORY, BattleFSM.State.BATTLE_DEFEAT, BattleFSM.State.REVIVE_PROMPT]: break
		if s == BattleFSM.State.PLAYER_DECISION:
			actions += 1
			if fsm.mech.can_execute(fsm): fsm.mech.try_execute(fsm)
			elif slop and randf() < 0.2 or not fsm.submit_player_action(_mine(fsm, basic)): fsm.submit_player_action(basic)
		elif s == BattleFSM.State.ENEMY_HIT_RESOLVE:
			var hits: Array = fsm.active_attack.get("hits", []) as Array
			if fsm.hit_index < hits.size():
				var hit: Dictionary = hits[fsm.hit_index]
				if tapped != fsm.hit_index:
					tapped = fsm.hit_index; offset = _gauss(sigma)
					var gold: bool = bool(hit.get("canParry", true))
					act = "PARRY" if gold else "DODGE"
					if slop:
						if gold and randf() < 0.55: act = "DODGE"
						elif not gold and randf() < 0.12: act = "PARRY"
						if randf() < 0.1: offset = -99999.0
					if foggy and not gold and OS.get_environment("FOGHAND") != "" and randf() < 0.25: act = "PARRY"   # the glow does not tell the kind
				if float(fsm._state_elapsed_ms) >= float(hit.get("impactTimeMs", 0)) + float(TimingController.AIM_MS[act]) + offset and offset > -9999.0: fsm.submit_defense_tap(act); offset = -99999.0
		else: tapped = -1
		fsm.step_combat(20); ms += 20.0
	var out: Dictionary = {"won": fsm.current_state == BattleFSM.State.BATTLE_VICTORY, "actions": actions, "ms": ms, "hp": fsm.player_hp, "ap": fsm.player_ap, "carry": RunCarry.capture(fsm)}
	fsm.queue_free(); return out


func _mine(fsm: BattleFSM, basic: String) -> String: return _choose(fsm) if OS.get_environment("BUILD") == "full" else _choose_starter(fsm, basic)
