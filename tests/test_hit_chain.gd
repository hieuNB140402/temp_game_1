extends SceneTree
## Headless tests for HitChain (each blow of a skill lands by itself): for every skill of several hits of the four heroes the blows land at their own times, add up to the card's
## number and to the skill's Break, and the turn waits for the last; then the cases: a critical roll a blow, a Stagger and a broken Guard in the middle, a phase change and
## the lifesteal at the end, an enemy that falls early, one long step, and the numbers on the battle screen.
##   godot --headless --path . -s tests/test_hit_chain.gd        (prints CHAINTEST pass=N fail=M)
const HEROES: Array[String] = ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
var hits: Array = []     # [time, damage, crit, index, count, total]
var heals: Array = []
var bus: Node
var dm: Node


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else:
		bad += 1
		print("FAIL ", name)


func fresh(hero: String, hp: int = 80000) -> void:
	if fsm != null: fsm.free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_expedition_node(hero, dm.call("get_stage", 1, 1), {"enemyId": "enemy_gargoyle", "role": "NORMAL"}, RunEffects.build([], {}, "NONE"))
	fsm.force_crit_override = 0
	fsm.enemy_max_hp = 100000; fsm.enemy_hp = hp; fsm.enemy_max_break = 100000; fsm.enemy_break = 0; fsm.enemy_shield = 0; fsm._enemy_p2_ratio = 0.0
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 800: fsm.step_combat(20); g += 1
	hits.clear(); heals.clear()


func cast(sk: Dictionary, step: int = 5) -> int:
	fsm._active_skill = sk; fsm._flags["impactDone"] = false; fsm.change_state(BattleFSM.State.PLAYER_ACTION)
	hits.clear(); heals.clear()
	var t: int = 0
	while fsm.current_state == BattleFSM.State.PLAYER_ACTION and t < 9000: fsm.step_combat(step); t += step
	return t


func _initialize() -> void:
	await process_frame
	bus = root.get_node("EventBus"); dm = root.get_node("DataManager")
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://test_hit_chain.dat"
	sm.reset_save()
	bus.connect("player_hit_landed", func(d: int, c: bool, i: int, n: int, total: int) -> void: hits.append([fsm._state_elapsed_ms, d, c, i, n, total, fsm.enemy_hp]))
	bus.connect("unit_healed", func(is_p: bool, n: int) -> void: if is_p: heals.append(n))
	_every_skill()
	_cases()
	_promises()
	await _screen()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("CHAINTEST pass=%d fail=%d" % [ok, bad])
	quit(0 if bad == 0 else 1)


func _skills_of(hero: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var tag: String = {"hero_aldric_veyr": "sk_aldric", "hero_hellfire_samurai": "sk_", "hero_althea_cineris": "sk_althea", "hero_valeria_veyr": "sk_valeria"}[hero]
	for id: String in dm.get("_skills"):
		if id.begins_with(tag) and (tag != "sk_" or id.begins_with("sk_hellfire") or id.begins_with("sk_karma")) and int(dm.call("get_skill", id).get("hits", 1)) > 1: out.append(dm.call("get_skill", id))
	return out


func _every_skill() -> void:
	var seen: int = 0
	for hero: String in HEROES:
		for sk: Dictionary in _skills_of(hero):
			seen += 1
			var id: String = str(sk["id"])
			fresh(hero)
			var est: int = int(SkillFacts.estimate(fsm, sk)["total"])
			var hp: int = fsm.enemy_hp
			var t: int = cast(sk)
			var at: Array = sk["hitMs"]
			chk("%s: one landing a blow" % id, hits.size() == int(sk["hits"]))
			if hits.size() != at.size(): continue
			var sum: int = 0
			for i: int in range(at.size()):
				sum += int(hits[i][1])
				chk("%s: blow %d lands at %d (it did at %d)" % [id, i + 1, at[i], hits[i][0]], absi(int(hits[i][0]) - int(at[i])) <= 5 and int(hits[i][3]) == i and int(hits[i][5]) == sum)
			chk("%s: the blows add up to the card (%d, %d)" % [id, sum, est], sum == est)
			chk("%s: and to the HP lost (%d)" % [id, hp - int(hits.back()[6])], hp - int(hits.back()[6]) == sum)   # as the last blow lands: a Bleed ticks later
			chk("%s: the turn waits for the last blow (%d)" % [id, t], t >= int(at.back()) + HitChain.TAIL_MS)
			if float(sk.get("breakDamage", 0)) > 0.0: chk("%s: Break at least its own (%d)" % [id, fsm.enemy_break], fsm.enemy_break >= roundi(float(sk["breakDamage"]) * float(fsm.player_stats["breakDamageMult"])) - int(sk["hits"]))
			fresh(hero)
			cast(sk, 4000)
			chk("%s: one long step lands them all" % id, hits.size() == int(sk["hits"]) and hp - int(hits.back()[6]) == sum)
	var uneven: Dictionary = {"hits": 2, "hitShare": [40, 100]}
	chk("a blow's weight: hitShare, else even shares", is_equal_approx(SkillEffects.part(uneven, 0), 40.0 / 140.0) and is_equal_approx(SkillEffects.part(uneven, 1), 100.0 / 140.0) and is_equal_approx(SkillEffects.part({"hits": 4}, 2), 0.25))
	chk("29 skills of several blows (%d)" % seen, seen == 29)


func _cases() -> void:
	var combo: Dictionary = dm.call("get_skill", "sk_aldric_combo")
	# a critical roll for each blow
	fresh(HEROES[0]); fsm.force_crit_override = -1; fsm.player_stats["critRate"] = 0.5
	var mixed: int = 0; var crits: int = 0
	for i: int in range(200):
		fsm.enemy_hp = 80000; hits.clear()
		PlayerActionResolver.resolve(fsm, combo, 0)
		var n: int = hits.filter(func(h: Array) -> bool: return h[2]).size()
		crits += n
		if n > 0 and n < 3: mixed += 1
	chk("a critical roll a blow: some of the three (%d of 200), half in all (%d of 600)" % [mixed, crits], mixed > 110 and crits > 240 and crits < 360)
	# a Stagger in the middle: the blows after it are heavier and meet no shield
	fresh(HEROES[0]); cast(combo); var plain: int = int(hits[0][1])
	fresh(HEROES[0]); fsm.enemy_shield = 2; fsm.enemy_max_break = 12; cast(combo)
	chk("a Stagger under blow 2 opens the enemy for blow 3 (%s, plain %d)" % [hits, plain], int(hits[0][1]) < plain and int(hits[2][1]) > plain and fsm.enemy_shield == 0)
	# Survival's Guard broken in the middle
	fresh(HEROES[0]); fsm.affixes = EnemyAffixes.new([{"id": "GUARD", "cut": 0.6}]); fsm.enemy_max_break = 12; cast(combo)
	chk("a Guard that breaks under a blow does not cut the next (%s)" % [hits], int(hits[0][1]) < plain and int(hits[2][1]) > plain)
	# a phase change waits for the last blow, and its new shield does not eat the rest of the skill
	fresh(HEROES[0]); fsm.enemy_phase = 1; fsm._enemy_p2_ratio = 0.5; fsm.enemy_hp = 50001; fsm.enemy_max_shield = 3; cast(combo)
	chk("a phase change waits for the last blow (%s)" % [hits], int(hits[1][1]) == plain and int(hits[2][1]) == plain and fsm.enemy_phase == 2 and fsm.enemy_shield == 3)
	# the enemy falls under the first blow
	fresh(HEROES[0], plain - 1); var t: int = cast(combo)
	chk("an enemy that falls early: every blow shows, the fight ends after the clip (%d ms, state %d)" % [t, fsm.current_state], hits.size() == 3 and int(hits[2][1]) == plain and t >= 1300 and fsm.enemy_hp == 0 and fsm.current_state == BattleFSM.State.BATTLE_VICTORY)
	# in practice he never falls
	fresh(HEROES[0], 1000); fsm.enemy_hp_floor = 1; fsm.enemy_hp = 5; cast(combo)
	chk("in practice he keeps 1 HP", fsm.enemy_hp >= 1 and fsm.current_state != BattleFSM.State.BATTLE_VICTORY)
	# lifesteal: one heal for the whole skill
	fresh(HEROES[0]); fsm.player_stats["lifestealBonus"] = 0.5; fsm.player_hp = 1; cast(combo)
	chk("the lifesteal is one heal at the end (%s)" % [heals], heals.size() == 1 and absi(int(heals[0]) - roundi(plain * 1.5)) <= 1)
	# EXECUTE takes the rest at its last blow
	fresh(HEROES[0], 80000); fsm.enemy_max_hp = 10000; fsm.enemy_hp = 1200; fsm._stunned["enemy"] = true
	var ult: Dictionary = dm.call("get_skill", "sk_aldric_execute")
	cast(ult)
	chk("EXECUTE: four blows and he is down", hits.size() == 4 and fsm.enemy_hp == 0)
	# the enemy's own blows are single ones, each with its number
	chk("a skill of one hit sends no string", int(dm.call("get_skill", "sk_aldric_basic").get("hits", 1)) == 1)
	fresh(HEROES[0]); cast(dm.call("get_skill", "sk_aldric_basic")); chk("... none", hits.is_empty())


## "The next hit" (a Perfect milestone, the Karma Brand) is one blow, "the next skill" is every blow of it.
func _promises() -> void:
	var plain: Array[int] = _blows(HEROES[0], "sk_aldric_combo", func() -> void: pass)
	var hit: Array[int] = _blows(HEROES[0], "sk_aldric_combo", func() -> void: fsm.mech.hit_bonus = 0.2)
	chk("next hit +20%%: the first blow only %s %s" % [plain, hit], absf(float(hit[0]) / float(plain[0]) - 1.2) < 0.03 and hit[1] == plain[1] and hit[2] == plain[2] and fsm.mech.hit_bonus == 0.0)
	var one: Array[int] = _blows(HEROES[0], "sk_aldric_rend", func() -> void: pass)
	var one_up: Array[int] = _blows(HEROES[0], "sk_aldric_rend", func() -> void: fsm.mech.hit_bonus = 0.2)
	chk("next hit +20%: the whole of a skill with one blow", absf(float(one_up[0]) / float(one[0]) - 1.2) < 0.03)
	var sk: Array[int] = _blows(HEROES[0], "sk_aldric_combo", func() -> void: fsm.relics._next_skill_pct = 0.2)
	chk("next skill +20%: every blow", absf(float(sk[0]) / float(plain[0]) - 1.2) < 0.03 and sk[1] == sk[0] and sk[2] == sk[0])
	var k0: Array[int] = _blows("hero_hellfire_samurai", "sk_karma_chain", func() -> void: pass)
	var k1: Array[int] = _blows("hero_hellfire_samurai", "sk_karma_chain", func() -> void: fsm.karma.mark_turns = 2; fsm.karma.mark_k = 1.0)
	chk("the Mark: the first blow only %s %s" % [k0, k1], absf(float(k1[0]) / float(k0[0]) - 1.5) < 0.03 and k1[1] == k0[1] and k1[2] == k0[2] and fsm.karma.mark_turns == 0)


## The damage of each blow of a skill, after `dress` has set the fight up.
func _blows(hero: String, id: String, dress: Callable) -> Array[int]:
	fresh(hero)
	dress.call()
	hits.clear()
	var before: int = fsm.enemy_hp
	cast(dm.call("get_skill", id) as Dictionary)
	var out: Array[int] = []
	for h: Variant in hits: out.append(int((h as Array)[1]))
	if out.is_empty(): out.append(before - fsm.enemy_hp)
	return out


func _screen() -> void:
	fsm.free(); fsm = null
	root.get_node("SaveManager").data["roster"]["selectedHeroId"] = HEROES[0]
	SaveMigration.sync_roster(root.get_node("SaveManager").data, dm)
	var scene: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(scene); current_scene = scene
	var hud: BattleHUD = scene.get_node("HUD") as BattleHUD
	fsm = hud.fsm
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 600: await process_frame; g += 1
	fsm.enemy_max_hp = 100000; fsm.enemy_hp = 90000; hud._prev_enemy_hp = 90000; fsm.force_crit_override = 0
	var n: HitNumbers = hud._hits
	var pops: Array[int] = []
	hud.floating_layer.child_entered_tree.connect(func(c: Node) -> void: if c is DamageNumber: _read.call_deferred(c, pops))
	fsm._active_skill = dm.call("get_skill", "sk_aldric_combo"); fsm._flags["impactDone"] = false; hits.clear()
	fsm.change_state(BattleFSM.State.PLAYER_ACTION)
	g = 0
	while fsm.current_state == BattleFSM.State.PLAYER_ACTION and g < 400: await process_frame; g += 1
	chk("screen: a number a blow and no other (%s)" % [pops], Array(pops) == hits.map(func(h: Array) -> int: return int(h[1])) and pops.size() == 3)
	for i: int in range(90): await process_frame
	chk("screen: they go by themselves", _standing(hud) == 0)
	for id: String in dm.get("_enemies").keys() + HEROES: chk("HEAD has %s" % id, HitNumbers.HEAD.has(id))
	n.lost(true, 10); n.lost(true, 5)
	chk("screen: two losses in one frame are one number", _standing(hud) == 1 and (n._now[1] as DamageNumber).value == 15)
	await process_frame
	var stood: Vector2 = (n._now[1] as DamageNumber).position
	n.lost(true, 7); n.lost(false, 8)
	chk("screen: the next one stands a few pixels off, no more", (n._now[1] as DamageNumber).position != stood and (n._now[1] as DamageNumber).position.distance_to(stood) <= 45.0)
	chk("screen: the next blow comes out over the last number", _standing(hud) == 3 and (n._now[1] as DamageNumber).value == 7 and not (n._now[1] as DamageNumber).covered and hud.floating_layer.get_children().filter(func(c: Node) -> bool: return c is DamageNumber and (c as DamageNumber).covered).size() == 1)
	var field: Node = hud.fsm.get_parent()
	chk("hold: a common blow or one taken holds nothing", field.can_process())
	n.lost(true, 3, true); chk("hold: never for the enemy", field.can_process())
	n.lost(false, 9, true)
	var t0: int = Time.get_ticks_msec()   # the hold runs in real seconds, whatever the machine makes of a frame
	while field.can_process() and Time.get_ticks_msec() - t0 < 1000: await process_frame
	chk("hold: the hero's critical blow holds the fight, not its number", not field.can_process() and (n._now[0] as DamageNumber).can_process() and n.can_process())
	t0 = Time.get_ticks_msec()
	while not field.can_process() and Time.get_ticks_msec() - t0 < 1000: await process_frame
	chk("hold: and lets go", field.can_process())
	n.healed(true, 4)
	chk("screen: a heal and a loss stand one over the other", absf((n._now[1] as DamageNumber).off.y) > 80.0)
	scene.queue_free(); await process_frame


func _read(c: DamageNumber, into: Array[int]) -> void: into.append(c.value)
func _standing(hud: BattleHUD) -> int: return hud.floating_layer.get_children().filter(func(c: Node) -> bool: return c is DamageNumber).size()
