extends SceneTree
## Headless tests for what the battle screen tells the player (2026-12-23): the damage on the hold card is exactly what the skill does without a critical hit
## (every skill of the 3 heroes, bare and with statuses on both sides) and reading it changes nothing; every buff and debuff comes from StatusBook with an
## icon, a name and a text; every enemy attack has a name; every skill and basic attack has its picture, and its effects their icons.
##   godot --headless --path . -s tests/test_battle_read.gd        (prints READTEST pass=N fail=M)
const HEROES: Array[String] = ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else:
		bad += 1
		print("FAIL ", name)


func fresh(hero: String, enemy: String) -> void:
	if fsm != null: fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_expedition_node(hero, root.get_node("DataManager").call("get_stage", 1, 1), {"enemyId": enemy, "role": "NORMAL"}, RunEffects.build([], {}, "NONE"))
	fsm.force_crit_override = 0
	fsm.hero_data["skillIds"] = (root.get_node("DataManager").call("get_hero", hero).get("skillIds", []) as Array).duplicate()
	fsm.enemy_max_hp = 100000; fsm.enemy_hp = 80000
	to_decision()


func to_decision() -> void:
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 800:
		fsm.step_combat(20); g += 1


## Every kind of modifier the formula knows, on both sides.
func dress() -> void:
	fsm.mech.hit_bonus = 0.25
	(fsm._statuses["player"] as Array).append({"type": "WEAKEN", "dmgMult": 0.8, "duration": 4})
	fsm.enemy_shield = 1
	var k: KarmaCombat = fsm.karma
	if k != null:
		k.stance = KarmaCombat.Stance.INFERNO; k.stacks = 5; k.mark_turns = 2; k.brittle_turns = 2
	var b: BastionCombat = fsm.mech.hero
	if b is CrimsonCombat:
		(b as CrimsonCombat).add_marks(fsm, 4); (b as CrimsonCombat).dark = true; (b as CrimsonCombat).dealt = 0.2
	elif b is WardenCombat:
		(b as WardenCombat).moonwick = 3; b.debuffs = {"MOONMARK": 2, "FRACTURE": 2}; b.atk_up = 0.2; b.atk_turns = 2
	elif b != null:
		b.debuffs = {"ARMOR_BREAK": 2, "WEAK": 2}; b.atk_up = 0.2; b.atk_turns = 2; b.shield = 50; b.shield_turns = 2


func _initialize() -> void:
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://test_battle_read.dat"
	sm.reset_save()
	_estimates()
	_book()
	_names()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("READTEST pass=%d fail=%d" % [ok, bad])
	quit(0 if bad == 0 else 1)


func _estimates() -> void:
	for hero: String in HEROES:
		var data: Dictionary = root.get_node("DataManager").call("get_hero", hero)
		var ids: Array = [data["basicAttackId"]] + (data["skillIds"] as Array)
		if hero == "hero_valeria_veyr": ids = [data["basicAttackId"]] + ((root.get_node("DataManager").call("get_skill_tree", hero) as Dictionary)["nodes"] as Array).map(func(n: Dictionary) -> String: return str(n["skillId"])).filter(func(x: String) -> bool: return x != "sk_valeria_awaken")
		for dressed: bool in [false, true]:
			for sid: String in ids:
				fresh(hero, "enemy_gargoyle")
				if dressed: dress()
				if hero == "hero_valeria_veyr": fsm.hero_data["skillIds"] = ids
				fsm._set_player_ap(fsm.player_max_ap)
				var sk: Dictionary = SkillLevels.of(hero, sid)
				var est: Dictionary = SkillFacts.estimate(fsm, sk)
				chk("%s: reading twice says the same" % sid, est == SkillFacts.estimate(fsm, sk))
				var own: int = fsm.mech.hero.extra_damage(fsm, sk) if fsm.mech.hero != null else 0
				var told: Array[int] = [-1]
				var hear: Callable = func(_n: String, dmg: int, _c: bool) -> void: told[0] = maxi(told[0], dmg)
				var whole: Callable = func(_d: int, _c: bool, _i: int, _n: int, total: int) -> void: told[0] = maxi(told[0], total)
				root.get_node("EventBus").connect("player_action_impact", hear); root.get_node("EventBus").connect("player_hit_landed", whole)
				if not fsm.submit_player_action(sid):
					chk("%s accepted" % sid, false)
				var g: int = 0
				while fsm.current_state == BattleFSM.State.PLAYER_ACTION and g < 500:
					fsm.step_combat(20); g += 1
				root.get_node("EventBus").disconnect("player_action_impact", hear); root.get_node("EventBus").disconnect("player_hit_landed", whole)
				if fsm.mech.hero != null and told[0] >= 0 and own > 0: told[0] += own   # the Bleed set off and the Shield given up strike by themselves
				chk("%s (%s): the card says %d, the hit does %d" % [sid, "dressed" if dressed else "bare", int(est.get("total", 0)), told[0]], int(est.get("total", 0)) == maxi(0, told[0]))
				chk("%s: art and small art" % sid, SkillTreeArt.picture(sid, false) != null and SkillTreeArt.picture(sid, true) != null)
				if sid == "sk_aldric_ram": chk("Shield Ram's AP wears the energy icon", SkillFacts.badges(sk) == (["energy"] as Array[String]))
				for e: Array in SkillFacts.effects(sk): chk("%s: icon %s" % [sid, e[0]], StatusBook.icon(str(e[0])) != null)
				if sid != str(data["basicAttackId"]): chk("%s: at least one effect or a hit count" % sid, not SkillFacts.effects(sk).is_empty() or not est.is_empty())


func _kinds(rows: Array[Dictionary]) -> Array: return rows.map(func(r: Dictionary) -> String: return str(r["kind"]))


func _book() -> void:
	for kind: String in StatusBook.TEXTS: chk("icon of %s" % kind, StatusBook.icon(kind) != null)
	fresh("hero_aldric_veyr", "enemy_malvok")
	chk("a fresh fight: no status on Aldric or on the enemy (%s %s)" % [_kinds(StatusBook.hero(fsm)), _kinds(StatusBook.enemy(fsm))], StatusBook.hero(fsm).is_empty() and StatusBook.enemy(fsm).is_empty())
	dress()
	(fsm._statuses["player"] as Array).append_array([{"type": "BLEED", "src": EnemyPassives.SRC, "damagePerTurn": 4, "duration": 3}, {"type": "BLEED", "src": EnemyPassives.SRC, "damagePerTurn": 4, "duration": 3}, {"type": "MIASMA", "stacks": 3, "damagePerTurn": 0, "duration": 4}])
	var h: Array = _kinds(StatusBook.hero(fsm))
	for kind: String in ["shield", "atk_up", "bleed", "miasma", "weaken"]: chk("Aldric carries %s" % kind, h.count(kind) == 1)
	for r: Dictionary in StatusBook.hero(fsm):
		if r["kind"] == "bleed": chk("two Bleeds are one icon with a 2", int(r["n"]) == 2 and not bool(r["good"]))
		chk("%s has a name and a full text" % r["kind"], not str(r["name"]).is_empty() and not str(r["desc"]).contains("%s"))
	var en: Array = _kinds(StatusBook.enemy(fsm))
	for kind: String in ["layers", "armor_break", "weaken"]: chk("the enemy carries %s" % kind, en.count(kind) == 1)
	fresh("hero_hellfire_samurai", "enemy_malvok")
	chk("the Samurai always shows his stance", _kinds(StatusBook.hero(fsm)) == ["ash"])
	dress()
	chk("his marks sit on the enemy", ["karma_fire", "mark", "armor_break"].all(func(x: String) -> bool: return _kinds(StatusBook.enemy(fsm)).has(x)))
	fresh("hero_althea_cineris", "enemy_malvok")
	dress()
	chk("Althea: Moonwick and Astral Might on her", ["moonwick", "astral_might"].all(func(x: String) -> bool: return _kinds(StatusBook.hero(fsm)).has(x)))
	chk("Althea: Moonmark and Fracture on the enemy", ["moonmark", "fracture"].all(func(x: String) -> bool: return _kinds(StatusBook.enemy(fsm)).has(x)))


func _names() -> void:
	var f: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/enemies.json")) as Dictionary
	var n: int = 0
	for e: Dictionary in f["enemies"]:
		for a: Dictionary in _attacks(e):
			n += 1
			chk("%s has a name" % a["id"], not str(a.get("name", "")).is_empty())
	chk("the attacks were found (%d)" % n, n >= 20)


func _attacks(v: Variant) -> Array:
	var out: Array = []
	if v is Dictionary:
		if (v as Dictionary).has("hits") and str((v as Dictionary).get("id", "")).begins_with("atk_"): out.append(v)
		for k: Variant in v: out.append_array(_attacks(v[k]))
	elif v is Array:
		for x: Variant in v: out.append_array(_attacks(x))
	return out
