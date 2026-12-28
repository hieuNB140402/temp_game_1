extends SceneTree
## Combat balance sim (redesign phase 2, docs/ai_specs/11_combat_balance.md): a bot fights the real BattleFSM (no scene) on every campaign node, wearing the
## reference gear of that stage (data/balance.json `gearLevels`: a full set of R items at that level), and reports against the owner's targets:
##   hero actions to win, the share of fights that stagger the enemy, win rate, HP left; and, from the enemy's attack table, how many undefended attacks
##   kill the hero and how big its hits are (a share of the hero's Max HP).
##   godot --headless --path . -s tools/sim/combat_sim.gd -- <measure|solve> <fights per node> <parry sigma ms> <aldric|samurai|althea|valeria> [stage filter 1:1,3:5] [out json for solve]
## measure: the data as it is. solve: per node, atkScale from the hits-to-kill target (analytic), then hpScale by iterating the sim until the actions match
## the aim; writes {"ch:st": [{node index: {hpScale, atkScale}}]} to the out file (it never edits data/stages.json).
## Env SIMENEMY=<enemy id>: only the nodes that field it, against it alone.
## Env SIMSTATS=<hp,attack,defense,gauge>: that enemy with these base stats instead of the data.
## Env BUILD=starter: the hero has only his free skills (skill_tree.json nodes that cost nothing), plus the ones in PLUS=<skill id,...>; GEAR=<level a stage, comma separated>
## wears those levels instead of the reference gear (tools/sim/newcomer_gear.py gives what a new player really has); BYMOVE=1 prints the casts per fight.
## Env RULES=1: the miasma of chapter 2 and the fog of chapter 3 count too (a whole stage with its HP carried: stage_run_sim.gd).
## Env DODGE=all: a player who dodges everything (a beginner learning the moves).
## Parry model: every enemy hit is answered with a tap offset from its impact by N(0, sigma) ms (Dodge for unblockable hits).

const GEAR_ITEMS: Array[String] = ["eq_sword_r", "eq_plate_r", "eq_ruby_ring_r", "eq_scroll_r"]   # one R item a slot: no passives, so only the level moves the stats
const HEROES: Dictionary = {"aldric": "hero_aldric_veyr", "samurai": "hero_hellfire_samurai", "althea": "hero_althea_cineris", "valeria": "hero_valeria_veyr"}
const SAMURAI_BUILD: Array = ["sk_karma_chain", "sk_karma_wave", "sk_karma_mark", "sk_karma_rush", "sk_karma_step", "sk_karma_sever"]
const ALDRIC_BUILD: Array = ["sk_aldric_rend", "sk_aldric_combo", "sk_aldric_collapse", "sk_aldric_heaven"]
const ALTHEA_BUILD: Array = ["sk_althea_spark", "sk_althea_moonmark", "sk_althea_shackle", "sk_althea_mend", "sk_althea_rift", "sk_althea_judgement"]
const ALTHEA_BURST: Array = ["sk_althea_spark", "sk_althea_moonmark", "sk_althea_lash", "sk_althea_renewal", "sk_althea_crucible", "sk_althea_sovereign"]   # env ALTHEA=burst
const VALERIA_BUILD: Array = ["sk_valeria_nib", "sk_valeria_barrage", "sk_valeria_fang", "sk_valeria_harvest", "sk_valeria_judgment", "sk_valeria_awaken"]
const VALERIA_STORM: Array = ["sk_valeria_nib", "sk_valeria_tendon", "sk_valeria_barrage", "sk_valeria_storm", "sk_valeria_guillotine", "sk_valeria_breaker"]   # env VALERIA=storm: keeps the Marks on

var dm: Node
var im: Node
var sm: Node
var bal: Dictionary = {}
var hero_id: String = ""
var staggers: int = 0
var max_turns: int = 120
var dodge_only: bool = false   # gear_sim.gd: a player who dodges everything
var hp_override: Dictionary = {}


func _gauss(sigma: float) -> float:
	return sqrt(-2.0 * log(maxf(randf(), 0.0001))) * cos(TAU * randf()) * sigma


func _can(fsm: BattleFSM, id: String) -> bool:
	return (fsm.hero_data.get("skillIds", []) as Array).has(id) and fsm.player_ap >= fsm.skill_cost(dm.get_skill(id)) and not RunRules.skill_locked(fsm, dm.get_skill(id))


func _starter_build() -> Array:
	var out: Array = []
	for n: Variant in ((dm.get_skill_tree(hero_id) as Dictionary).get("nodes", []) as Array):
		var c: Dictionary = (n as Dictionary).get("cost", {}) as Dictionary
		if int(c.get("hellEmber", 0)) == 0 and int(c.get("gold", 0)) == 0: out.append(str((n as Dictionary)["skillId"]))
	for id: String in OS.get_environment("PLUS").split(",", false):
		if not out.has(id): out.append(id)
	return out


## A new player's hand: the free skills used sensibly, the basic attack for AP.
func _choose_starter(fsm: BattleFSM, basic: String) -> String:
	if hero_id == HEROES["aldric"]:
		var b: BastionCombat = fsm.mech.hero
		if fsm.player_ap >= 3 and b.atk_turns <= 0 and _can(fsm, "sk_aldric_bulwark"): return "sk_aldric_bulwark"
		if not b.has("ARMOR_BREAK") and _can(fsm, "sk_aldric_rend"): return "sk_aldric_rend"
		if _can(fsm, "sk_aldric_quake"): return "sk_aldric_quake"
		if _can(fsm, "sk_aldric_combo"): return "sk_aldric_combo"
		if _can(fsm, "sk_aldric_pierce") and b.bleed_stacks(fsm) < 3: return "sk_aldric_pierce"
		if b.has("ARMOR_BREAK") and _can(fsm, "sk_aldric_ram"): return "sk_aldric_ram"
		return basic
	if hero_id == HEROES["althea"]:
		var w: WardenCombat = fsm.mech.hero as WardenCombat
		if WardenCombat.hex_stacks(fsm) == 0 and _can(fsm, "sk_althea_spark"): return "sk_althea_spark"
		if _can(fsm, "sk_althea_crucible"): return "sk_althea_crucible"
		if fsm.player_ap >= 4 and _can(fsm, "sk_althea_lash"): return "sk_althea_lash"
		if not w.has("MOONMARK") and _can(fsm, "sk_althea_moonmark"): return "sk_althea_moonmark"
		if w.shield <= 0 and fsm.player_ap >= 3 and _can(fsm, "sk_althea_aegis"): return "sk_althea_aegis"
		return "sk_althea_moonmark" if _can(fsm, "sk_althea_moonmark") else basic
	if hero_id == HEROES["valeria"]:
		var c: CrimsonCombat = fsm.mech.hero as CrimsonCombat
		if c.parried_last and _can(fsm, "sk_valeria_riposte"): return "sk_valeria_riposte"
		if _can(fsm, "sk_valeria_wave"): return "sk_valeria_wave"
		if _can(fsm, "sk_valeria_barrage"): return "sk_valeria_barrage"
		if _can(fsm, "sk_valeria_tendon") and c.marks < 5: return "sk_valeria_tendon"
		return "sk_valeria_nib" if c.marks < 5 and _can(fsm, "sk_valeria_nib") else basic
	var k: KarmaCombat = fsm.karma
	if _can(fsm, "sk_karma_mark") and k.stacks == 0 and k.mark_turns == 0: return "sk_karma_mark"
	if _can(fsm, "sk_karma_pyre"): return "sk_karma_pyre"
	if k.stacks >= 5 and _can(fsm, "sk_karma_rush"): return "sk_karma_rush"
	if k.stacks >= 2 and _can(fsm, "sk_karma_wave"): return "sk_karma_wave"
	return "sk_karma_chain" if _can(fsm, "sk_karma_chain") else basic


func _choose(fsm: BattleFSM) -> String:
	var basic: String = str(fsm.hero_data.get("basicAttackId", ""))
	var ap: int = fsm.player_ap
	if OS.get_environment("BUILD") == "starter": return _choose_starter(fsm, basic)
	if hero_id == HEROES["aldric"]:
		var b: BastionCombat = fsm.mech.hero
		if ap >= 9 and _can(fsm, "sk_aldric_heaven"): return "sk_aldric_heaven"
		if ap >= 6 and _can(fsm, "sk_aldric_collapse"): return "sk_aldric_collapse"
		if ap >= 4 and _can(fsm, "sk_aldric_combo"): return "sk_aldric_combo"
		if b != null and not b.debuffs.has("ARMOR_BREAK") and _can(fsm, "sk_aldric_rend"): return "sk_aldric_rend"
		return basic
	if hero_id == HEROES["althea"]: return _choose_althea(fsm, basic)
	if hero_id == HEROES["valeria"]: return _choose_valeria(fsm, basic)
	var k: KarmaCombat = fsm.karma
	if _can(fsm, "sk_karma_step") and (k.stacks >= 6 or fsm.enemy_hp <= k.stacks * 40): return "sk_karma_step"
	if _can(fsm, "sk_karma_sever") and k.stacks >= 7: return "sk_karma_sever"
	if _can(fsm, "sk_karma_mark") and k.stacks == 0 and k.mark_turns == 0: return "sk_karma_mark"
	if _can(fsm, "sk_karma_rush") and k.stacks >= 5: return "sk_karma_rush"
	if _can(fsm, "sk_karma_chain") and k.stance == KarmaCombat.Stance.ASH: return "sk_karma_chain"
	if _can(fsm, "sk_karma_wave") and ap >= 5: return "sk_karma_wave"
	return basic


## Her bot: heals when low, sets a Moonmark and a flame, then spends her AP on the biggest skill of the build she can pay.
func _choose_althea(fsm: BattleFSM, basic: String) -> String:
	var w: WardenCombat = fsm.mech.hero as WardenCombat
	var hp: float = float(fsm.player_hp) / float(fsm.player_max_hp)
	if hp < 0.55 and _can(fsm, "sk_althea_mend"): return "sk_althea_mend"
	if w.has("MOONMARK") and _can(fsm, "sk_althea_rift"): return "sk_althea_rift"
	if _can(fsm, "sk_althea_sovereign"): return "sk_althea_sovereign"
	if _can(fsm, "sk_althea_judgement") and w.moonwick >= 2: return "sk_althea_judgement"
	if w.atk_turns <= 0 and hp < 0.85 and _can(fsm, "sk_althea_renewal"): return "sk_althea_renewal"
	if WardenCombat.hex_stacks(fsm) == 0 and _can(fsm, "sk_althea_spark"): return "sk_althea_spark"
	if not w.has("MOONMARK") and _can(fsm, "sk_althea_moonmark"): return "sk_althea_moonmark"
	if not w.has("FRACTURE") and _can(fsm, "sk_althea_shackle"): return "sk_althea_shackle"
	if _can(fsm, "sk_althea_judgement"): return "sk_althea_judgement"
	if fsm.player_ap >= 8 and _can(fsm, "sk_althea_crucible"): return "sk_althea_crucible"
	return basic


## Her bot: puts Marks on, then spends them (or, with the storm build, keeps five on and hits with what grows with them).
func _choose_valeria(fsm: BattleFSM, basic: String) -> String:
	var c: CrimsonCombat = fsm.mech.hero as CrimsonCombat
	var hp: float = float(fsm.player_hp) / float(fsm.player_max_hp)
	if OS.get_environment("AWAKEN") != "0" and hp > 0.6 and fsm.enemy_hp > fsm.enemy_max_hp / 2 and str(fsm.enemy_data.get("rank", "B")) != "B" and _can(fsm, "sk_valeria_awaken"): return "sk_valeria_awaken"
	if c.marks >= 4 and _can(fsm, "sk_valeria_judgment"): return "sk_valeria_judgment"
	if c.marks >= 3 and _can(fsm, "sk_valeria_storm"): return "sk_valeria_storm"
	if c.marks >= 3 and _can(fsm, "sk_valeria_guillotine"): return "sk_valeria_guillotine"
	if c.marks >= 3 and hp < 0.75 and _can(fsm, "sk_valeria_harvest"): return "sk_valeria_harvest"
	if c.marks <= 3 and _can(fsm, "sk_valeria_barrage"): return "sk_valeria_barrage"
	if c.marks == 0 and _can(fsm, "sk_valeria_nib"): return "sk_valeria_nib"
	if c.marks >= 1 and c.marks < 4 and _can(fsm, "sk_valeria_fang"): return "sk_valeria_fang"
	return basic


## One fight on `node`; the hero wears `level` of the reference gear (set by the caller). Returns {won, actions, turns, hp, staggers}.
func _fight(stage: Dictionary, node: Dictionary, sigma: float) -> Dictionary:
	var fsm := BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_expedition_node(hero_id, stage, node, RunEffects.build([], {}, str(stage.get("mutator", "NONE")) if OS.get_environment("RULES") == "1" or not ((dm.get_mutator(str(stage.get("mutator", "NONE"))) as Dictionary).get("sky", {}) as Dictionary).is_empty() else "NONE"), {})   # the skies of chapters 4 and 5 count; miasma and fog never did
	fsm.hero_data["skillIds"] = ({"aldric": ALDRIC_BUILD, "samurai": SAMURAI_BUILD, "althea": ALTHEA_BURST if OS.get_environment("ALTHEA") == "burst" else ALTHEA_BUILD, "valeria": VALERIA_STORM if OS.get_environment("VALERIA") == "storm" else VALERIA_BUILD}[HEROES.find_key(hero_id)] as Array).duplicate()
	if OS.get_environment("BUILD") == "starter": fsm.hero_data["skillIds"] = _starter_build()
	staggers = 0
	var actions: int = 0
	var turns: int = 0
	var prev: int = -1
	var steps: int = 0
	var tapped: int = -1
	var offset: float = 0.0
	var act: String = "PARRY"
	while steps < 60000 and turns < max_turns:
		steps += 1
		var s: int = fsm.current_state
		if s == BattleFSM.State.BATTLE_VICTORY or s == BattleFSM.State.BATTLE_DEFEAT or s == BattleFSM.State.REVIVE_PROMPT:
			break
		if s == BattleFSM.State.PLAYER_DECISION and fsm.mech.can_execute(fsm):
			fsm.mech.try_execute(fsm)
			actions += 1
		elif s == BattleFSM.State.PLAYER_DECISION:
			if not fsm.submit_player_action(_choose(fsm)): fsm.submit_player_action(str(fsm.hero_data.get("basicAttackId", "")))
			actions += 1
		elif s == BattleFSM.State.ENEMY_HIT_RESOLVE:
			var hits: Array = fsm.active_attack.get("hits", []) as Array
			if fsm.hit_index < hits.size():
				var hit: Dictionary = hits[fsm.hit_index]
				if tapped != fsm.hit_index:
					tapped = fsm.hit_index
					offset = _gauss(sigma)
					act = "PARRY" if bool(hit.get("canParry", true)) and not dodge_only else "DODGE"
				if float(fsm._state_elapsed_ms) >= float(hit.get("impactTimeMs", 0)) + float(TimingController.AIM_MS[act]) + offset and offset > -9999.0:
					fsm.submit_defense_tap(act)
					offset = -99999.0
		else:
			tapped = -1
		if s == BattleFSM.State.ENEMY_TELEGRAPH and prev != s: turns += 1
		prev = s
		fsm.step_combat(20)
	var out: Dictionary = {"won": fsm.current_state == BattleFSM.State.BATTLE_VICTORY, "actions": actions, "turns": turns, "hp": float(fsm.player_hp) / float(fsm.player_max_hp), "staggers": staggers}
	fsm.queue_free()
	return out


func _set_gear(level: int) -> void:
	sm.data["inventory"] = []
	sm.data["roster"]["worn"] = {}
	var pts: Dictionary = {}   # env POINTS=attack:10,maxHp:5: the hero's level points (HeroLevels)
	for part: String in OS.get_environment("POINTS").split(",", false): pts[part.get_slice(":", 0)] = int(part.get_slice(":", 1))
	sm.data["roster"]["levels"] = {hero_id: {"xp": HeroLevels.xp_at(30), "spent": pts, "resets": 0, "gifts": []}} if not pts.is_empty() else {}
	if OS.get_environment("WEAR") != "":   # only these items, at level 1 (the sword of the tutorial)
		for tid: String in OS.get_environment("WEAR").split(","): im.call("equip_item", str((im.call("add_equipment_instance", tid, 1, false) as Dictionary)["instanceId"]))
		return
	if level > 0:
		for tid: String in GEAR_ITEMS:
			im.call("equip_item", str((im.call("add_equipment_instance", tid, level, false) as Dictionary)["instanceId"]))


## The hero's stats now (gear worn), as the fight will see them.
func _hero_stats() -> Dictionary:
	return (CombatFormula.load_hero_combat_stats(dm, im, hero_id) as Dictionary)["stats"] as Dictionary


## What one enemy attack takes off an undefended hero, as a share of his Max HP: the mean over the attack pool (both phases for a two-phase enemy), the
## largest single hit and the mean hit. `atk_scale` multiplies the enemy's attack.
func _incoming(enemy: Dictionary, atk_scale: float, hero: Dictionary) -> Dictionary:
	var phases: Array = [1, 2] if float(enemy.get("phase2ThresholdHpRatio", 0.0)) > 0.0 else [1]
	var per_attack: float = 0.0
	var worst: float = 0.0
	var hit_sum: float = 0.0
	var hit_n: int = 0
	for ph: Variant in phases:
		var pool: Array[Dictionary] = []
		var wt: float = 0.0
		for a: Variant in enemy.get("attacks", []) as Array:
			var ad: Dictionary = a as Dictionary
			if int(ad.get("phase", 1)) <= int(ph) and int(ad.get("maxPhase", 99)) >= int(ph) and not ad.has("opener") and not ad.has("reactTo"):
				pool.append(ad); wt += maxf(1.0, float(ad.get("weight", 1)))
		var mean: float = 0.0
		for ad: Dictionary in pool:
			var total: float = 0.0
			for h: Variant in ad.get("hits", []) as Array:
				var d: int = CombatFormula.calculate_damage(float((enemy["baseStats"] as Dictionary)["attack"]) * atk_scale, float((h as Dictionary).get("damageMultiplier", 1.0)), float(hero["defense"]), float((h as Dictionary).get("ignoreDefRatio", 0.0)))
				var share: float = float(d) / float(hero["maxHp"])
				total += share; worst = maxf(worst, share); hit_sum += share; hit_n += 1
			mean += total * maxf(1.0, float(ad.get("weight", 1))) / wt
		per_attack += mean / float(phases.size())
	return {"attack": per_attack, "worst": worst, "hit": hit_sum / maxf(1.0, float(hit_n))}


## atkScale at which an undefended hero falls to `hits` attacks (the damage is linear in the scale, apart from rounding).
func _solve_atk(enemy: Dictionary, hero: Dictionary, hits: float) -> float:
	var one: Dictionary = _incoming(enemy, 1.0, hero)
	return snappedf((1.0 / hits) / maxf(0.0001, float(one["attack"])), 0.01)


func _role_key(node: Dictionary, is_last: bool, pool_enemy: Dictionary) -> String:
	if str(pool_enemy.get("rank", "")) in ["S", "SS"]: return "BOSS"
	if str(node.get("role", "")) == "NORMAL": return "NORMAL"
	return "FINAL" if is_last else "ELITE"


func _set_gauge(by_rank: Dictionary) -> void:
	((CombatMech.cfg()["stagger"] as Dictionary))["gaugeMultByRank"] = by_rank.duplicate()


## The battle nodes of a stage grouped by role key: {"NORMAL": [node index...], "ELITE": [...], "FINAL": [...], "BOSS": [...]}.
func _groups(battles: Array) -> Dictionary:
	var g: Dictionary = {}
	for bi: int in range(battles.size()):
		var node: Dictionary = battles[bi] as Dictionary
		var pool: Array = [node["enemyId"]]
		var rk: String = _role_key(node, bi == battles.size() - 1, dm.get_enemy(str(pool[0])))
		if not g.has(rk): g[rk] = []
		(g[rk] as Array).append(bi)
	return g


func _initialize() -> void:
	await process_frame
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var mode: String = args[0] if args.size() > 0 else "measure"
	var fights: int = int(args[1]) if args.size() > 1 else 12
	var sigma: float = float(args[2]) if args.size() > 2 else 70.0
	dodge_only = OS.get_environment("DODGE") == "all"
	hero_id = str(HEROES.get(args[3] if args.size() > 3 else "aldric", HEROES["aldric"]))
	var only: PackedStringArray = args[4].split(",") if args.size() > 4 and args[4] != "all" else PackedStringArray()
	var out_path: String = args[5] if args.size() > 5 else ""
	var gauge_arg: String = args[6] if args.size() > 6 else ""   # measure with these gauge multipliers, e.g. "B=3.4,A=5,S=6"
	if args.size() > 7:
		for part: String in args[7].split(",", false): hp_override[part.get_slice("=", 0)] = float(part.get_slice("=", 1))
	dm = root.get_node("DataManager"); im = root.get_node("InventoryManager"); sm = root.get_node("SaveManager")
	bal = JSON.parse_string(FileAccess.get_file_as_string("res://data/balance.json")) as Dictionary
	if OS.get_environment("GEAR") != "": bal["gearLevels"] = Array(OS.get_environment("GEAR").split(",")).map(func(x: String) -> int: return int(x))
	root.get_node("EventBus").connect("enemy_staggered", func(on: bool) -> void: if on: staggers += 1)
	sm.save_path = "user://sim_combat_tmp.dat"
	sm.reset_save()
	seed(int(OS.get_environment("SIMSEED")) if OS.get_environment("SIMSEED") != "" else 11)
	var gauge: Dictionary = (CombatMech.cfg()["stagger"] as Dictionary).get("gaugeMultByRank", {}).duplicate() if (CombatMech.cfg()["stagger"] as Dictionary).has("gaugeMultByRank") else {"B": CombatMech.gauge_mult(), "A": CombatMech.gauge_mult(), "S": CombatMech.gauge_mult()}
	for part: String in gauge_arg.split(",", false): gauge[part.get_slice("=", 0)] = float(part.get_slice("=", 1))
	_set_gauge(gauge)
	if OS.get_environment("SIMSTATS") != "":   # try base stats on SIMENEMY: "hp,attack,defense,gauge"
		var v: PackedStringArray = OS.get_environment("SIMSTATS").split(",")
		(dm.get_enemy(OS.get_environment("SIMENEMY")) as Dictionary)["baseStats"] = {"maxHp": int(v[0]), "attack": int(v[1]), "defense": int(v[2]), "maxBreakGauge": int(v[3])}
	SkillLevels.sim_level = int(OS.get_environment("SKLV"))   # every skill at this level; SKPCT: the growth a level
	if OS.get_environment("SKPCT") != "": (dm.get_skill_levels() as Dictionary)["effectPerLevel"] = float(OS.get_environment("SKPCT"))
	if OS.get_environment("SKY") != "":   # SKY=foe,hero,burn: other strengths for the skies of chapters 4 and 5, e.g. 0.25,0.25,0.01
		var sky: PackedStringArray = OS.get_environment("SKY").split(",")
		var moon: Dictionary = (dm.get_mutator("HOLLOW_MOON") as Dictionary)["sky"] as Dictionary
		moon["foeDmgPct"] = float(sky[0]); moon["heroDmgPct"] = float(sky[1])
		((dm.get_mutator("BLACK_FLAME") as Dictionary)["sky"] as Dictionary)["burnPct"] = float(sky[2])
	print("hero %s  fights %d  sigma %.0f ms  mode %s  gauge %s" % [hero_id, fights, sigma, mode, JSON.stringify(gauge)])
	var result: Dictionary = {}
	if mode == "solve":
		result = await _solve(fights, sigma, only, gauge)
	elif mode == "refine":   # the data as it is, HP scales corrected stage by stage (no calibration, the gauge stays)
		result = await _pass(fights, sigma, only, "refine", {}, true)
	else:
		result = await _pass(fights, sigma, only, "measure", {}, true)
	if not out_path.is_empty():
		var f: FileAccess = FileAccess.open(out_path, FileAccess.WRITE)
		f.store_string(JSON.stringify(result, "  "))
		f.close()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://sim_combat_tmp.dat"))
	print("SIMDONE")
	quit()


## The solve. A calibration on a few stages moves two things until the targets hold: the HP scales (actions per fight) and, per rank, the Break gauge
## multiplier, found by bisection so that staggers per fight match the target (the gauge needed barely depends on the stage: Break comes from parries,
## counters and skills, whose amounts stay). Then the gauge is fixed and the HP scale of every stage and role is found.
func _solve(fights: int, sigma: float, only: PackedStringArray, gauge: Dictionary) -> Dictionary:
	var want: Dictionary = (bal["targets"] as Dictionary)["staggerPerFight"] as Dictionary
	var hp_scale: Dictionary = {}
	var cal: PackedStringArray = PackedStringArray(bal["calibration"] as Array)
	for outer: int in range(3):
		_set_gauge(gauge)
		await _pass(fights, sigma, cal, "solve", hp_scale, false)
		for rk: String in ["B", "A", "S", "SS"]:
			var lo: float = 0.6
			var hi: float = 40.0
			for _step: int in range(9):
				gauge[rk] = sqrt(lo * hi)
				_set_gauge(gauge)
				seed(5)   # the same dice for every try: the count then falls smoothly with the gauge
				var r: Dictionary = await _pass(fights, sigma, cal, "fixed", hp_scale, false, rk)
				if float((r["_stagger"] as Dictionary)[rk]) > float(want[rk]): lo = float(gauge[rk])
				else: hi = float(gauge[rk])
			gauge[rk] = snappedf(sqrt(lo * hi), 0.1)
		_set_gauge(gauge)
		print("calibration %d  gauge %s" % [outer, JSON.stringify(gauge)])
	seed(11)
	var res: Dictionary = await _pass(fights, sigma, only, "solve", hp_scale, true)
	res["_gauge"] = gauge
	return res


## One walk over the stages. "solve" updates `hp_scale` ("stage|role" -> hpScale) from the actions; returns {"ch:st": {node index: {...}}, "_stagger": {rank: per fight}}.
func _pass(fights: int, sigma: float, only: PackedStringArray, mode: String, hp_scale: Dictionary, show: bool, rank_filter: String = "") -> Dictionary:
	var levels: Array = bal["gearLevels"] as Array
	var aims: Dictionary = bal["aims"] as Dictionary
	var result: Dictionary = {}
	var stag: Dictionary = {"B": [0.0, 0], "A": [0.0, 0], "S": [0.0, 0], "SS": [0.0, 0]}
	if show: print("stage  gear | node  enemy          hpScale atkScale | hero HP/ATK/DEF | actions (aim) | stagger/fight | win  hpLeft | hits to kill  worst%  hit%")
	var idx: int = -1
	for st: Dictionary in dm.get_all_stages():
		idx += 1
		var key: String = "%d:%d" % [int(st["chapter"]), int(st["stage"])]
		if not only.is_empty() and not only.has(key): continue
		_set_gear(int(levels[idx]))
		var hero: Dictionary = _hero_stats()
		var battles: Array = []
		for n: Variant in st["nodes"] as Array:
			if str((n as Dictionary).get("type", "")) == "BATTLE": battles.append(n)
		result[key] = {}
		var groups: Dictionary = _groups(battles)
		for rk: String in groups:
			var members: Array = groups[rk] as Array
			var node: Dictionary = (battles[int(members[0])] as Dictionary).duplicate(true)
			var pool: Array = [node["enemyId"]]
			var alone: String = OS.get_environment("SIMENEMY")   # only the nodes that field this enemy, against it alone (to look at one enemy)
			if alone != "":
				if not pool.has(alone): continue
				pool = [alone]
				node["enemyId"] = alone
			var aim: Dictionary = (aims[rk] as Dictionary).duplicate()
			if OS.get_environment("AIMS") != "":   # actions a stage: "normal,elite,final,boss;..." one group for each stage of the campaign, the last one repeats
				var per_stage: PackedStringArray = OS.get_environment("AIMS").split(";")
				aim["actions"] = float(per_stage[mini(idx, per_stage.size() - 1)].split(",")[["NORMAL", "ELITE", "FINAL", "BOSS"].find(rk)])
			if not rank_filter.is_empty() and str(dm.get_enemy(str(pool[0])).get("rank", "")) != rank_filter: continue
			var hk: String = "%s|%s" % [key, rk]
			var hs: float = float(hp_scale.get(hk, node.get("hpScale", node.get("statScale", 1.0))))
			if hp_override.has(rk): hs = float(hp_override[rk])   # experiments: "NORMAL=6.6,ELITE=3.8" as the 8th argument
			var atk_scale: float = float(node.get("atkScale", node.get("statScale", 1.0)))
			var solving: bool = mode == "solve" or mode == "refine"
			if mode == "solve" or mode == "fixed" or OS.get_environment("SOLVEATK") == "1":   # SOLVEATK=1: refine also fits atkScale to GEAR
				var sc: Array[float] = []
				for pid: Variant in pool: sc.append(_solve_atk(dm.get_enemy(str(pid)), hero, float(aim["hits"])))
				atk_scale = snappedf(sc.reduce(func(a: float, b: float) -> float: return a + b, 0.0) / float(sc.size()), 0.01)
			var rounds: int = maxi(3, int(OS.get_environment("ROUNDS"))) if mode == "refine" else ((2 if hp_scale.has(hk) else 6) if mode == "solve" else 1)
			if mode == "fixed": hs = float(hp_scale.get(hk, hs))
			var m: Dictionary = {}
			var prev_hp: float = 0.0
			var prev_a: float = 0.0
			for r: int in range(rounds):
				node["hpScale"] = hs; node["atkScale"] = atk_scale
				m = await _measure(st, node, pool, fights, sigma)
				if solving and r < rounds - 1:   # secant in the logs: actions ~ hp^k (k near 0.35 for an elite behind its shields, near 1 for the rest)
					var a: float = maxf(1.0, float(m["actions"]))
					var k: float = {"NORMAL": 0.9, "ELITE": 0.5, "FINAL": 0.5, "BOSS": 0.9}.get(rk, 0.7) as float   # a shielded A enemy answers HP slowly
					if prev_hp > 0.0 and absf(log(hs / prev_hp)) > 0.2: k = clampf(log(a / prev_a) / log(hs / prev_hp), 0.3, 1.2)   # a step too small to read the slope from: keep the default
					prev_hp = hs; prev_a = a
					hs = snappedf(hs * clampf(pow(float(aim["actions"]) / a, 1.0 / k), 0.4, 2.5), 0.01)
			if solving: hp_scale[hk] = hs
			var rank: String = str(dm.get_enemy(str(pool[0])).get("rank", "B"))
			var t: Array = stag[rank] as Array
			stag[rank] = [float(t[0]) + float(m["stagger"]), int(t[1]) + 1]
			var inc: Dictionary = {"attack": 0.0, "worst": 0.0, "hit": 0.0}
			for pid: Variant in pool:
				var one: Dictionary = _incoming(dm.get_enemy(str(pid)), atk_scale, hero)
				inc["attack"] = float(inc["attack"]) + float(one["attack"]) / float(pool.size()); inc["worst"] = maxf(float(inc["worst"]), float(one["worst"])); inc["hit"] = float(inc["hit"]) + float(one["hit"]) / float(pool.size())
			for bi: Variant in members:
				result[key][str(bi)] = {"role": rk, "hpScale": hs, "atkScale": atk_scale, "actions": snappedf(float(m["actions"]), 0.1), "stagger": snappedf(float(m["stagger"]), 0.01), "win": snappedf(float(m["win"]), 0.01), "hpLeft": snappedf(float(m["hp"]), 0.01), "hits": snappedf(1.0 / maxf(0.0001, float(inc["attack"])), 0.1), "worst": snappedf(float(inc["worst"]), 0.001), "hit": snappedf(float(inc["hit"]), 0.001)}
			if show: print("%-5s L%-2d | %d %-6s %-13s x%-5.2f x%-5.2f | %4d/%3d/%3d | %5.1f (%4.1f) | %5.2f | %3d%% %3d%% | %4.1f %5.1f%% %4.1f%%" % [key, int(levels[idx]), int(members[0]), rk, str(node["enemyId"]).replace("enemy_", ""), hs, atk_scale, int(hero["maxHp"]), int(hero["attack"]), int(hero["defense"]), float(m["actions"]), float(aim["actions"]), float(m["stagger"]), roundi(100.0 * float(m["win"])), roundi(100.0 * float(m["hp"])), 1.0 / maxf(0.0001, float(inc["attack"])), 100.0 * float(inc["worst"]), 100.0 * float(inc["hit"])])
	var per: Dictionary = {}
	for rank: String in stag:
		var t2: Array = stag[rank] as Array
		per[rank] = snappedf(float(t2[0]) / maxf(1.0, float(t2[1])), 0.01)
	result["_stagger"] = per
	if show: print("staggers per fight by rank: %s" % JSON.stringify(per))
	return result


## `fights` fights on the node, the enemy taken in turn from its pool; means of actions, win, HP left and the staggers per fight.
func _measure(st: Dictionary, node: Dictionary, pool: Array, fights: int, sigma: float) -> Dictionary:
	var acts: float = 0.0; var won: float = 0.0; var hp: float = 0.0; var stag: float = 0.0
	var counted: int = 0
	for i: int in range(fights):
		var nd: Dictionary = node.duplicate(true)
		nd["enemyId"] = str(pool[i % pool.size()])
		if OS.get_environment("KING") != "" and nd.has("becomes"):   # KING=hpScale,atkScale,shieldLayers,heal: other numbers for the one who comes out of the last boss
			var kg: PackedStringArray = OS.get_environment("KING").split(",")
			(nd["becomes"] as Dictionary).merge({"hpScale": float(kg[0]), "atkScale": float(kg[1]), "shieldLayers": int(kg[2]), "heal": float(kg[3])}, true)
		var r: Dictionary = _fight(st, nd, sigma)
		await process_frame   # the fight's queued free runs, as in the game (else memory piles up)
		won += 1.0 if bool(r["won"]) else 0.0
		hp += float(r["hp"]); stag += float(r["staggers"])
		if bool(r["won"]):
			acts += float(r["actions"]); counted += 1
	return {"actions": acts / maxf(1.0, float(counted)), "win": won / float(fights), "hp": hp / float(fights), "stagger": stag / float(fights)}
