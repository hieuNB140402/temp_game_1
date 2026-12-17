extends SceneTree
## Balance simulation: bots fight the real BattleFSM (no scene, no art) on every stage and report win rate / turns / HP left per policy.
##   godot --headless --path . -s tools/sim/karma_sim.gd -- <fights per cell> <parry sigma ms> [stage filter like 1:5,2:1]
## Policies: basic (samurai basic only), build1 (Đảo Thế Kích Nổ), build2 (Kiếm Thánh Phản Kích), ronin (the free hero, basic + his two skills) as a reference.
## Parry model: every enemy hit is answered with a tap offset from its impact by N(0, sigma) ms (Dodge for unblockable hits); the FSM's timing controller decides the outcome.

var usage: Dictionary = {}   # policy -> {skill id: casts}

const POLICIES: Dictionary = {
	"basic": ["hero_hellfire_samurai", []],
	"build1": ["hero_hellfire_samurai", ["sk_karma_chain", "sk_karma_wave", "sk_karma_mark", "sk_karma_rush", "sk_karma_step", "sk_karma_sever"]],
	"build2": ["hero_hellfire_samurai", ["sk_karma_guard", "sk_karma_riposte", "sk_karma_body", "sk_karma_absorb", "sk_karma_step", "sk_karma_realm"]],
	"ronin": ["hero_ronin", ["sk_ronin_iaido", "sk_ronin_cinder_cleave"]],
}


func _gauss(sigma: float) -> float:
	return sqrt(-2.0 * log(maxf(randf(), 0.0001))) * cos(TAU * randf()) * sigma


func _choose(policy: String, fsm: BattleFSM, dm: Node) -> String:
	var ap: int = fsm.player_ap
	var k: KarmaCombat = fsm.karma
	var loadout: Array = fsm.hero_data.get("skillIds", []) as Array
	var can := func(id: String) -> bool: return loadout.has(id) and ap >= fsm.skill_cost(dm.get_skill(id))
	var basic: String = str(fsm.hero_data.get("basicAttackId", ""))
	if policy == "basic":
		return basic
	if policy == "ronin":
		var best: String = basic
		var best_mult: float = 0.0
		for id: Variant in loadout:
			var sk: Dictionary = dm.get_skill(str(id))
			if ap >= int(sk.get("apCost", 0)) and float(sk.get("damageMultiplier", 0.0)) * maxf(1.0, float(sk.get("hits", 1))) > best_mult:
				best = str(id)
				best_mult = float(sk.get("damageMultiplier", 0.0)) * maxf(1.0, float(sk.get("hits", 1)))
		return best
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


func _fight(policy: String, chapter: int, stage: int, sigma: float, dm: Node) -> Dictionary:
	var cfg: Array = POLICIES[policy]
	var fsm := BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_battle(str(cfg[0]), chapter, stage)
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
	while steps < 40000 and turns < 80:
		steps += 1
		var s: int = fsm.current_state
		if s == BattleFSM.State.BATTLE_VICTORY or s == BattleFSM.State.BATTLE_DEFEAT or s == BattleFSM.State.REVIVE_PROMPT:
			break
		if s == BattleFSM.State.PLAYER_DECISION:
			var pick: String = _choose(policy, fsm, dm)
			if fsm.submit_player_action(pick):
				var u: Dictionary = usage.get(policy, {}) as Dictionary
				u[pick] = int(u.get(pick, 0)) + 1
				usage[policy] = u
		elif s == BattleFSM.State.ENEMY_HIT_RESOLVE:
			var hits: Array = fsm.active_attack.get("hits", []) as Array
			if fsm.hit_index < hits.size():
				var hit: Dictionary = hits[fsm.hit_index]
				if tapped != fsm.hit_index:
					tapped = fsm.hit_index
					tap_offset = _gauss(sigma)
					tap_action = "PARRY" if bool(hit.get("canParry", true)) else "DODGE"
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
	var out: Dictionary = {"won": won, "turns": turns, "hp": float(fsm.player_hp) / float(fsm.player_max_hp)}
	fsm.queue_free()
	return out


func _initialize() -> void:
	await process_frame
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var fights: int = int(args[0]) if args.size() > 0 else 10
	var sigma: float = float(args[1]) if args.size() > 1 else 70.0
	var only: PackedStringArray = args[2].split(",") if args.size() > 2 else PackedStringArray()
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://sim_save_tmp.dat"
	sm.reset_save()
	seed(7)
	var dm: Node = root.get_node("DataManager")
	print("stage      | ", " | ".join(POLICIES.keys()))
	for st: Dictionary in dm.get_all_stages():
		var key: String = "%d:%d" % [int(st["chapter"]), int(st["stage"])]
		if not only.is_empty() and not only.has(key):
			continue
		var row: Array[String] = []
		for policy: String in POLICIES:
			var wins: int = 0
			var turns: int = 0
			var hp: float = 0.0
			for _i: int in range(fights):
				var r: Dictionary = _fight(policy, int(st["chapter"]), int(st["stage"]), sigma, dm)
				wins += 1 if bool(r["won"]) else 0
				turns += int(r["turns"])
				hp += float(r["hp"])
			row.append("%3d%% %4.1ft %3d%%hp" % [roundi(100.0 * float(wins) / float(fights)), float(turns) / float(fights), roundi(100.0 * hp / float(fights))])
		print("%-10s | %s" % [key + (" B" if bool(st.get("isBoss", false)) else ""), " | ".join(row)])
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://sim_save_tmp.dat"))
	for policy: String in usage:
		print("casts %-7s %s" % [policy, JSON.stringify(usage[policy])])
	print("SIMDONE")
	quit()
