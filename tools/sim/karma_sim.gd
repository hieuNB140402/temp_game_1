extends SceneTree
## Balance simulation: bots fight the real BattleFSM (no scene, no art) on every stage and report win rate / turns / HP left per policy.
##   godot --headless --path . -s tools/sim/karma_sim.gd -- <fights per cell> <parry sigma ms> [stage filter like 1:5,2:1 | malvok] [passives]
## "malvok" fights each expedition node where Malvok stands instead (the ELITE nodes), from full HP; [passives] replaces that enemy's "passives" for the run:
## "none", or a JSON object like {"serratedRust": {...}, "spinedCarapace": {...}} (EnemyPassives), to compare numbers before they go in the data.
## Any argument "relics=<id>:<level>,..." equips those Relics (data/relics.json, all 3 slots open) for every fight; its triggers are counted.
## Policies: basic (samurai basic only), build1 (Đảo Thế Kích Nổ), build2 (Kiếm Thánh Phản Kích).
## Parry model: every enemy hit is answered with a tap offset from its impact by N(0, sigma) ms (Dodge for unblockable hits); the FSM's timing controller decides the outcome.

var revive_left: int = 0   # Second Winds the bot may still take (a sim that models them sets it; 0: a revive prompt ends the fight)
var usage: Dictionary = {}   # policy -> {skill id: casts}
var mech: Dictionary = {}    # policy -> counts of the combat mechanics (data/mechanics.json): perfects, chain milestones, Executions, kills by Execution
var cur_policy: String = ""
var max_turns: int = 80   # enemy actions a fight may last (Survival: a guarded enemy late in a run can take long)

const POLICIES: Dictionary = {
	"basic": ["hero_hellfire_samurai", []],
	"build1": ["hero_hellfire_samurai", ["sk_karma_chain", "sk_karma_wave", "sk_karma_mark", "sk_karma_rush", "sk_karma_step", "sk_karma_sever"]],
	"build2": ["hero_hellfire_samurai", ["sk_karma_guard", "sk_karma_riposte", "sk_karma_body", "sk_karma_absorb", "sk_karma_step", "sk_karma_realm"]],
}


func _gauss(sigma: float) -> float:
	return sqrt(-2.0 * log(maxf(randf(), 0.0001))) * cos(TAU * randf()) * sigma


func _choose(policy: String, fsm: BattleFSM, dm: Node) -> String:
	var ap: int = fsm.player_ap
	var k: KarmaCombat = fsm.karma
	var loadout: Array = fsm.hero_data.get("skillIds", []) as Array
	var can := func(id: String) -> bool: return loadout.has(id) and ap >= fsm.skill_cost(dm.get_skill(id)) and not RunRules.skill_locked(fsm, dm.get_skill(id))   # No Skills seals it
	var basic: String = str(fsm.hero_data.get("basicAttackId", ""))
	if policy == "basic":
		return basic
	var hp_ratio: float = float(fsm.player_hp) / float(fsm.player_max_hp)
	if policy == "build1":
		if can.call("sk_karma_step") and (k.stacks >= 6 or fsm.enemy_hp <= k.stacks * 40):
			return "sk_karma_step"
		if can.call("sk_karma_sever") and k.stacks >= 7:
			return "sk_karma_sever"
		if can.call("sk_karma_mark") and k.stacks == 0 and k.mark_turns == 0:
			return "sk_karma_mark"
		if can.call("sk_karma_rush") and k.stacks >= 5:
			return "sk_karma_rush"
		if can.call("sk_karma_chain") and k.stance == KarmaCombat.Stance.ASH:
			return "sk_karma_chain"
		if can.call("sk_karma_wave") and ap >= 5:
			return "sk_karma_wave"
		return basic
	# build2
	if can.call("sk_karma_realm"):
		return "sk_karma_realm"
	if can.call("sk_karma_riposte") and k.counter_last:
		return "sk_karma_riposte"
	if can.call("sk_karma_absorb") and k.stacks >= 2 and hp_ratio < 0.6:
		return "sk_karma_absorb"
	if can.call("sk_karma_step") and k.stacks >= 6:
		return "sk_karma_step"
	if can.call("sk_karma_body") and k.body_turns == 0 and k.stance != KarmaCombat.Stance.REALM:
		return "sk_karma_body"
	if can.call("sk_karma_guard") and k.shield == 0 and k.stance == KarmaCombat.Stance.ASH:
		return "sk_karma_guard"
	if can.call("sk_karma_riposte") and ap >= 6:
		return "sk_karma_riposte"
	return basic


## `fx` / `carry` / `st`: an Abyss floor (tools/sim/abyss_sim.gd) brings its own rules, the hero's carried state and a stand-in stage.
func _fight(policy: String, chapter: int, stage: int, sigma: float, dm: Node, node: Dictionary = {}, fx: RunEffects = null, carry: Dictionary = {}, st_in: Dictionary = {}) -> Dictionary:
	var cfg: Array = POLICIES[policy]
	cur_policy = policy
	_count("fights")
	var fsm := BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	if node.is_empty():
		fsm.start_battle(str(cfg[0]), chapter, stage)
	else:
		var st: Dictionary = st_in if not st_in.is_empty() else dm.get_stage(chapter, stage)
		fsm.start_expedition_node(str(cfg[0]), st, node, fx if fx != null else RunEffects.build([], {}, str(st.get("mutator", "NONE"))), carry)
	if not (cfg[1] as Array).is_empty():
		fsm.hero_data["skillIds"] = (cfg[1] as Array).duplicate()
	else:
		fsm.hero_data["skillIds"] = []
	var turns: int = 0   # enemy turns survived (an extra action does not add one)
	var prev_state: int = -1
	var steps: int = 0
	var tapped: int = -1
	var tap_offset: float = 0.0
	var tap_action: String = "PARRY"
	while steps < 40000 * max_turns / 80 and turns < max_turns:
		steps += 1
		var s: int = fsm.current_state
		if s == BattleFSM.State.REVIVE_PROMPT and revive_left > 0:   # a Second Wind (Boss Rush): the ad is watched, the fight goes on
			revive_left -= 1; fsm.resolve_revive(true); _count("revive"); continue
		if s == BattleFSM.State.BATTLE_VICTORY or s == BattleFSM.State.BATTLE_DEFEAT or s == BattleFSM.State.REVIVE_PROMPT:
			break
		if s == BattleFSM.State.PLAYER_DECISION and fsm.mech.can_execute(fsm):   # every bot takes the Execution when it is offered
			fsm.mech.try_execute(fsm)
			_count("exec")
		elif s == BattleFSM.State.PLAYER_DECISION:
			var pick: String = _choose(policy, fsm, dm)
			if fsm.submit_player_action(pick):
				var u: Dictionary = usage.get(policy, {}) as Dictionary
				u[pick] = int(u.get(pick, 0)) + 1
				usage[policy] = u
			else: fsm.submit_player_action(str(fsm.hero_data.get("basicAttackId", "")))   # a refused pick (a sealed skill): the basic attack
		elif s == BattleFSM.State.ENEMY_HIT_RESOLVE:
			var hits: Array = fsm.active_attack.get("hits", []) as Array
			if fsm.hit_index < hits.size():
				var hit: Dictionary = hits[fsm.hit_index]
				if tapped != fsm.hit_index:
					tapped = fsm.hit_index
					tap_offset = _tap_offset(fsm, hit, sigma)
					tap_action = "PARRY" if bool(hit.get("canParry", true)) else "DODGE"
					if not RunRules.defense_allowed(fsm, tap_action): tap_action = "DODGE" if tap_action == "PARRY" and RunRules.defense_allowed(fsm, "DODGE") else ""
					if tap_action.is_empty(): tap_offset = -99999.0   # Parry Only and a hit that cannot be parried: take it
				if float(fsm._state_elapsed_ms) >= float(hit.get("impactTimeMs", 0)) + tap_offset and tapped == fsm.hit_index and tap_offset > -9999.0:
					fsm.submit_defense_tap(tap_action)
					tap_offset = -99999.0
		else:
			tapped = -1
		if s == BattleFSM.State.ENEMY_TELEGRAPH and prev_state != s:
			turns += 1
		prev_state = s
		fsm.step_combat(20)
	var won: bool = fsm.current_state == BattleFSM.State.BATTLE_VICTORY
	var out: Dictionary = {"won": won, "turns": turns, "hp": float(fsm.player_hp) / float(fsm.player_max_hp), "carry": RunCarry.capture(fsm), "maxHp": fsm.player_max_hp}
	fsm.queue_free()
	return out



## When the bot taps, relative to the hit's impact (ms). Here: N(0, sigma); abyss_sim.gd models feints and faster enemies.
func _tap_offset(_fsm: BattleFSM, hit: Dictionary, sigma: float) -> float:
	return float(TimingController.AIM_MS["PARRY" if bool(hit.get("canParry", true)) else "DODGE"]) + _gauss(sigma)


func _count(key: String, n: int = 1) -> void:
	var m: Dictionary = mech.get(cur_policy, {}) as Dictionary
	m[key] = int(m.get(key, 0)) + n
	mech[cur_policy] = m


func _initialize() -> void:
	await process_frame
	await process_frame
	var bus: Node = root.get_node("EventBus")
	bus.connect("defense_resolved", func(r: String, _d: int) -> void: if r.begins_with("PERFECT"): _count("perfect"))
	bus.connect("perfect_chain_changed", func(_c: int, m: int) -> void: if m > 0: _count("chain%d" % m))
	bus.connect("execution_landed", func(k: bool) -> void: if k: _count("execKill"))
	bus.connect("relic_triggered", func(id: String, _t: String, _e: bool) -> void: _count(id.trim_prefix("rl_")))
	bus.connect("enemy_passive", func(k: String, v: int) -> void:
		if k == "bleed" or k == "carapace_hit": _count(k)
		elif k == "rust": _count("rust"); _count("rustDmg", v)
		elif k == "rust_heal": _count("healLost", v))
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var relic_arg: String = ""
	for a: String in args:
		if a.begins_with("relics="): relic_arg = a.trim_prefix("relics=")
	if not relic_arg.is_empty(): args.remove_at(args.find("relics=" + relic_arg))
	var fights: int = int(args[0]) if args.size() > 0 else 10
	var sigma: float = float(args[1]) if args.size() > 1 else 70.0
	var only: PackedStringArray = args[2].split(",") if args.size() > 2 else PackedStringArray()
	var elite: bool = only.has("malvok")
	if args.size() > 3:
		var pv: Variant = {} if args[3] == "none" else JSON.parse_string(args[3])
		(root.get_node("DataManager").get_enemy("enemy_malvok") as Dictionary)["passives"] = pv
		print("passives ", JSON.stringify(pv))
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://sim_save_tmp_mech.dat"
	sm.reset_save()
	if not relic_arg.is_empty() and relic_arg != "none":   # equip the asked Relics: slots open (1-10 cleared, Abyss floor 25)
		sm.data["progression"]["clearedStages"]["1:10"] = true; sm.data["abyss"] = {"bestFloor": 25}
		var owned: Dictionary = {}
		var eq: Array = []
		for part: String in relic_arg.split(","):
			owned[part.get_slice(":", 0)] = int(part.get_slice(":", 1)) if part.contains(":") else 1; eq.append(part.get_slice(":", 0))
		sm.data["relics"] = {"owned": owned, "worn": eq}
		print("relics ", JSON.stringify(sm.data["relics"]))
	seed(7)
	var sum: Dictionary = {}   # policy -> [fights, wins, turns, hp]
	var dm: Node = root.get_node("DataManager")
	print("stage      | ", " | ".join(POLICIES.keys()))
	for st: Dictionary in dm.get_all_stages():
		var key: String = "%d:%d" % [int(st["chapter"]), int(st["stage"])]
		if not only.is_empty() and not only.has(key) and not elite:
			continue
		var node: Dictionary = {}
		for n: Variant in st.get("nodes", []):
			if elite and str((n as Dictionary).get("enemyId", "")) == "enemy_malvok": node = n as Dictionary
		if elite and node.is_empty():
			continue
		var row: Array[String] = []
		for policy: String in POLICIES:
			var wins: int = 0
			var turns: int = 0
			var hp: float = 0.0
			for _i: int in range(fights):
				var r: Dictionary = _fight(policy, int(st["chapter"]), int(st["stage"]), sigma, dm, node)
				await process_frame   # end the frame: the fight's queued free and deferred calls run, as in the game (else memory piles up)
				wins += 1 if bool(r["won"]) else 0
				turns += int(r["turns"])
				hp += float(r["hp"])
			row.append("%3d%% %4.1ft %3d%%hp" % [roundi(100.0 * float(wins) / float(fights)), float(turns) / float(fights), roundi(100.0 * hp / float(fights))])
			var t: Array = sum.get(policy, [0, 0, 0, 0.0]) as Array
			sum[policy] = [int(t[0]) + fights, int(t[1]) + wins, int(t[2]) + turns, float(t[3]) + hp]
		print("%-10s | %s" % [key + (" B" if bool(st.get("isBoss", false)) else ""), " | ".join(row)])
	var all_row: Array[String] = []
	for policy: String in sum:
		var t: Array = sum[policy] as Array
		all_row.append("%5.1f%% %4.2ft %3d%%hp" % [100.0 * float(t[1]) / float(t[0]), float(t[2]) / float(t[0]), roundi(100.0 * float(t[3]) / float(t[0]))])
	print("%-10s | %s" % ["ALL", " | ".join(all_row)])
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://sim_save_tmp_mech.dat"))
	for policy: String in usage:
		print("casts %-7s %s" % [policy, JSON.stringify(usage[policy])])
	for policy: String in mech:
		print("mech  %-7s %s" % [policy, JSON.stringify(mech[policy])])
	print("SIMDONE")
	quit()
