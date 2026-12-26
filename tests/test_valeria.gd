extends SceneTree
## Valeria Veyr (mechanic "crimson"): the rig and its corrupted form, Crimson Marks, the 13 skills, the ultimate, the form (by the skill, by herself at half HP, the lock).
##   godot --headless --path . -s tests/test_valeria.gd      (prints VALERIATEST pass=N fail=M)
const HERO: String = "hero_valeria_veyr"
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM


func chk(n: String, c: bool) -> void:
	if c: ok += 1
	else: bad += 1; print("FAIL ", n)


func sk(n: String) -> Dictionary: return root.get_node("DataManager").call("get_skill", "sk_valeria_" + n)


func num(n: String, key: String, i: int = -1) -> float:
	var v: Variant = (sk(n)["crimson"] as Dictionary)[key]
	return float((v as Array)[i]) if i >= 0 else float(v)


func fresh(marks: int = 0) -> CrimsonCombat:
	if fsm != null: fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.force_crit_override = 0
	fsm.start_expedition_node(HERO, root.get_node("DataManager").call("get_stage", 1, 1), {"enemyId": "enemy_gargoyle", "role": "NORMAL"}, RunEffects.build([], {}, "NONE"))
	fsm.enemy_max_hp = 100000; fsm.enemy_hp = 100000
	fsm.enemy_max_break = 100000; fsm.enemy_break = 0
	var c: CrimsonCombat = fsm.mech.hero as CrimsonCombat
	if marks > 0: c.add_marks(fsm, marks)
	return c


func hit(n: String) -> int:
	var before: int = fsm.enemy_hp
	PlayerActionResolver.resolve(fsm, sk(n), 0)
	return before - fsm.enemy_hp


## [damage, Break] of a skill on a fresh enemy with this many Marks.
func both(n: String, marks: int, parried: bool = false) -> Array:
	var c: CrimsonCombat = fresh(marks)
	c.parried_last = parried
	var b: int = fsm.enemy_break
	return [hit(n), absi(fsm.enemy_break - b)]


func near(a: float, b: float, tol: float = 0.03) -> bool: return absf(a - b) <= tol


func _initialize() -> void:
	await process_frame
	await process_frame
	var rig := CutoutRig.new()
	chk("the rig loads", rig.load_rig("res://assets/sprites/units/%s/rig/rig.json" % HERO))
	var hero: Dictionary = root.get_node("DataManager").call("get_hero", HERO)
	for clip: String in ["idle", "hurt", "parry_dodge", "parry", "defeated", "counter"]: chk("clip " + clip, rig.has_anim(clip))
	var tree: Array = ((root.get_node("DataManager").call("get_skill_tree", HERO) as Dictionary)["nodes"] as Array)
	chk("13 skills on the tree, 3 of them free", tree.size() == 13 and tree.filter(func(x: Dictionary) -> bool: return int(x["cost"]["hellEmber"]) == 0 and int(x["cost"]["gold"]) == 0).size() == 3)
	var all: Array = tree.map(func(x: Dictionary) -> String: return str(x["skillId"])) + [hero["basicAttackId"], hero["executionId"]]
	for sid: String in all:
		var s: Dictionary = root.get_node("DataManager").call("get_skill", sid)
		chk("%s has its clip" % sid, rig.has_anim(str(s.get("anim", ""))))
		chk("%s has layers" % sid, FxLayers.layers(str(s["vfxId"])).size() > 0)
	for vid: String in all.map(func(x: String) -> String: return x.replace("sk_", "vfx_")) + ["counter_" + HERO, "state_%s_hurt" % HERO, "state_%s_parry" % HERO, "state_%s_parry_dodge" % HERO, "state_%s_defeated" % HERO]:
		for l: Variant in FxLayers.layers(vid):
			if (l as Dictionary).has("fx"): chk("%s has %s" % [vid, str((l as Dictionary)["fx"]).get_file()], FxFlip.available(str((l as Dictionary)["fx"])))
	rig.seek("ashen_awakening", 2.0)
	chk("the awakening puts the corrupted form on", RigForm.worn(rig) == "dark")
	var rv: RigView = RigView.attach(root, "res://assets/sprites/units/%s/rig/rig.json" % HERO)
	rv.rig.seek("ashen_awakening", 0.9)
	chk("the fire has turned her feet, not yet all of her", (rv.rig.get_meta("form_parts", {}) as Dictionary).has("foot_n") and RigForm.worn(rv.rig) == "" and not rv.view.has_node("AbyssAura"))
	rv.rig.seek("ashen_awakening", 2.0)
	chk("the dark rises off her in the corrupted form", rv.view.has_node("AbyssAura"))
	rv.queue_free()
	rig.seek("idle", 0.0)
	chk("and it stays on", RigForm.worn(rig) == "dark")
	rig.free()

	var c: CrimsonCombat = fresh()
	chk("the mechanic is hers", c != null)
	hit("nib")
	chk("Heartseeker: 1 Mark", CrimsonCombat.mark_count(fsm) == 1 and c.marks == 1)
	for i: int in range(6): hit("nib")
	chk("5 Marks at most", CrimsonCombat.mark_count(fsm) == 5)
	var hp: int = fsm.enemy_hp
	fsm.is_player_turn = false
	for i: int in range(6): fsm._tick_active_statuses()
	chk("each bleeds the enemy every turn", hp - fsm.enemy_hp == 6 * 5 * maxi(1, roundi(float(fsm.player_stats["attack"]) * float(c.cfg["markPctAtk"]))))
	chk("and never fades", CrimsonCombat.mark_count(fsm) == 5)
	c = fresh()
	var b0: int = fsm.enemy_break
	c.on_defense(fsm, "PARRY")
	chk("a parry: 1 Mark and Break", CrimsonCombat.mark_count(fsm) == 1 and fsm.enemy_break != b0)
	c.on_defense(fsm, "PERFECT_DODGE")
	chk("a dodge gives none", CrimsonCombat.mark_count(fsm) == 1)

	var a: Array = both("riposte", 0)
	var p: Array = both("riposte", 0, true)
	chk("Parting Cut after a parry: double Break, 1 Mark", near(float(p[1]) / float(a[1]), 2.0, 0.1) and p[0] == a[0] and CrimsonCombat.mark_count(fsm) == 1)
	a = both("wave", 1); p = both("wave", 2)
	chk("Ashveil Cleave: more Break from 2 Marks", near(float(p[1]) / float(a[1]), 1.0 + num("wave", "breakPctIfMarks", 1), 0.06))
	c = fresh(); hit("tendon")
	chk("Tendon Slice: 1 Mark, Weak", CrimsonCombat.mark_count(fsm) == 1 and c.has("WEAK"))
	chk("Weak cuts the enemy's hit", int(c.incoming({"damage": 100, "hp": 300}, 400)["damage"]) == roundi(100.0 * (1.0 - float(c.cfg["weakDealt"]))))
	c = fresh(); fsm._set_player_ap(3); hit("fang")
	chk("Twin Fang: nothing back from a clean enemy", fsm.player_ap == 3)
	c = fresh(1); fsm._set_player_ap(3); hit("fang")
	chk("Twin Fang: 1 AP back from a marked one, once", fsm.player_ap == 4)
	fresh(); hit("barrage")
	chk("Threefold Sever: its Marks", CrimsonCombat.mark_count(fsm) == int(num("barrage", "mark")))
	a = both("lance", 0); p = both("lance", 2)
	chk("Gathered Edges spends 1 Mark: through the armor, more Break", p[0] > a[0] and p[1] > a[1] and CrimsonCombat.mark_count(fsm) == 1)
	a = both("harvest", 0)
	fresh(5); fsm.player_hp = 100
	var d: int = hit("harvest")
	chk("Blood Harvest spends 3 of 5", CrimsonCombat.mark_count(fsm) == 2)
	chk("for damage and HP", near(float(d) / float(a[0]), 1.0 + 3.0 * num("harvest", "spendMarks", 1)) and fsm.player_hp == 100 + roundi(float(fsm.player_max_hp) * 3.0 * num("harvest", "spendMarks", 2)))
	a = both("guillotine", 2); p = both("guillotine", 3)
	chk("Measured Stroke: more Break from 3 Marks, none spent", p[1] > a[1] and p[0] == a[0] and CrimsonCombat.mark_count(fsm) == 3)
	a = both("storm", 0); p = both("storm", 5)
	chk("Scarlet Storm grows with the Marks and spends none", near(float(p[0]) / float(a[0]), 1.0 + 5.0 * num("storm", "dmgPerMark")) and CrimsonCombat.mark_count(fsm) == 5)
	a = both("judgment", 0); p = both("judgment", 5)
	chk("Five-Point Gale spends them all", near(float(p[0]) / float(a[0]), 1.0 + 5.0 * num("judgment", "spendAll", 0)) and p[1] > a[1] and CrimsonCombat.mark_count(fsm) == 0)
	a = both("execute", 0); p = both("execute", 5)
	chk("so does the ultimate", p[0] > a[0] and CrimsonCombat.mark_count(fsm) == 0)

	# the corrupted form
	var plain: int = both("nib", 0)[0]
	c = fresh(); fsm.player_hp = 100
	chk("Ashen Awakening is open", not RunRules.skill_locked(fsm, sk("awaken")))
	chk("it does no damage", hit("awaken") == 0 and c.dark)
	d = hit("nib")
	chk("she hits harder", near(float(d) / float(plain), 1.0 + c.form("dealt")))
	chk("and each attack heals her", fsm.player_hp == 100 + roundi(float(fsm.player_max_hp) * c.form("steal")))
	chk("but takes more", int(c.incoming({"damage": 100, "hp": 300}, 400)["damage"]) == roundi(100.0 * (1.0 + c.form("taken"))))
	var half: int = int(float(fsm.player_max_hp) * c.form("atHp"))
	fsm.player_hp = half - 2; fsm._heal_player(500)
	chk("no heal lifts her over half HP", fsm.player_hp == half and c.heal_room(fsm) == 0)
	chk("a big heal over it takes her damage to the most it can be", near(c.dealt, c.form("dealtMax"), 0.001))
	c = fresh(); fsm.player_hp = fsm.player_max_hp; hit("awaken")
	var was: float = c.dealt
	hit("nib")
	chk("nor her own attacks: that healing becomes damage", fsm.player_hp == half and near(c.dealt, was + c.form("overheal") * c.form("steal"), 0.002))
	c = fresh(); fsm.player_hp = 50; hit("awaken"); hit("nib")
	chk("healing she can use adds none", near(c.dealt, c.form("dealt"), 0.0001))
	c = fresh(); fsm.player_hp = fsm.player_max_hp; hit("awaken")
	chk("the awakening takes her HP down to half", c.dark and fsm.player_hp == half and not c.pays_hp())
	c = fresh(); fsm.player_hp = half - 30; hit("awaken")
	chk("but gives none back below it", c.dark and fsm.player_hp == half - 30)
	c = fresh(); fsm.player_hp = half + 50; fsm._heal_player(10)
	chk("before the change she heals as usual", fsm.player_hp == half + 60)
	fsm.player_hp = half - 5; fsm._heal_player(100)
	chk("at the edge she cannot heal her way out of it", fsm.player_hp == half)
	var red: ShaderMaterial = FxFlip.ink("res://assets/sprites/vfx/hero_valeria/strike_cut")
	if red == null: FxFlip.frames("res://assets/sprites/vfx/hero_valeria/strike_cut"); red = FxFlip.ink("res://assets/sprites/vfx/hero_valeria/strike_cut")
	chk("her effects have other colours in the form", red != null and FxFlip.ink("res://assets/sprites/vfx/hero_valeria/strike_cut", "hero_valeria_veyr:dark") != red and FxLayers.tone("hero_valeria_veyr:dark").size() > 10)
	c = fresh(); fsm.player_hp = 100; hit("awaken")
	chk("the skill is locked now", RunRules.skill_locked(fsm, sk("awaken")) and not RunRules.skill_locked(fsm, sk("nib")))
	c.reset_for_enemy()
	chk("the form lasts to the next enemy of the fight", c.dark and c.marks == 0)
	c = fresh()
	chk("a new fight starts without it", not c.dark)
	fsm.player_hp = ceili(float(fsm.player_max_hp) * 0.5) + 1
	chk("above half HP nothing happens", not c.turn_scene(fsm))
	fsm.player_hp = int(float(fsm.player_max_hp) * 0.5)
	var ap: int = fsm.player_ap
	fsm.is_player_turn = true
	fsm._enter_turn_start()
	var seen: Array[int] = []
	for i: int in range(400):
		if seen.is_empty() or seen[-1] != fsm.current_state: seen.append(fsm.current_state)
		if fsm.current_state == BattleFSM.State.PLAYER_DECISION and c.dark: break
		fsm.step_combat(20)
	chk("at half HP she changes by herself", c.dark)
	chk("then it is still her turn (states %s)" % str(seen), fsm.current_state == BattleFSM.State.PLAYER_DECISION and fsm.is_player_turn and not BattleFSM.State.ENEMY_TELEGRAPH in seen)
	chk("for free", fsm.player_ap >= ap)
	chk("and only once", not c.turn_scene(fsm) and not c.consume_extra_action())
	chk("the status row shows it", StatusBook.hero(fsm).any(func(x: Dictionary) -> bool: return str(x["kind"]) == "corrupted"))
	for v: Array in [[0.35, "+35%", false], [0.41, "+41%", false], [0.5, "+50%", true]]:
		c.dealt = float(v[0])
		var r: Dictionary = StatusBook.hero(fsm).filter(func(x: Dictionary) -> bool: return str(x["kind"]) == "corrupted")[0]
		chk("its icon says how much more she deals: %s" % v[1], str(r["show"]) == str(v[1]) and int(r["n"]) == roundi(c.dealt * 100.0) and bool(r["full"]) == bool(v[2]))
		chk("and so does its explanation, with the most it can be", str(r["desc"]).contains(str(v[1]).trim_prefix("+")) and str(r["desc"]).contains("50%") and not str(r["desc"]).contains("{"))
	c.add_marks(fsm, 3)
	chk("and the Marks on the enemy", StatusBook.enemy(fsm).any(func(x: Dictionary) -> bool: return str(x["kind"]) == "crimson_mark") and not StatusBook.enemy(fsm).any(func(x: Dictionary) -> bool: return str(x["kind"]) == "bleed"))
	fsm.player_hp = 100; c.dealt = 0.41
	var bag: Dictionary = RunCarry.capture(fsm)
	c = fresh(); bag["hp"] = fsm.player_max_hp; fsm.player_hp = fsm.player_max_hp
	RunCarry.restore(fsm, bag)
	chk("the form goes on in the next fight of the run", c.dark and c.dealt >= 0.41 and RunRules.skill_locked(fsm, sk("awaken")))
	chk("with her HP still held at half, what she was healed on the way made damage", fsm.player_hp == c.edge(fsm) and is_equal_approx(c.dealt, 0.5))
	c = fresh(); RunCarry.restore(fsm, {"hp": 100})
	chk("a run in which she has not changed starts without it", not c.dark)
	await _next_fight()
	fsm.queue_free()
	print("VALERIATEST pass=%d fail=%d" % [ok, bad])
	quit(0 if bad == 0 else 1)


## Two fights of a run in the real battle scene: she changes in the first (or comes into the second at half HP) and must look and count as changed in the second.
func _next_fight() -> void:
	var em: Node = root.get_node("ExpeditionManager")
	(root.get_node("SaveManager").data["roster"]["unlockedHeroes"] as Array).append(HERO)
	root.get_node("SaveManager").data["roster"]["selectedHeroId"] = HERO
	for changed: bool in [true, false]:
		em.call("start_stage_expedition", 1, 1)
		var sc: Node = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate()
		root.add_child(sc)
		for i: int in range(5): await process_frame
		var f: BattleFSM = sc.get_node("BattleFSM") as BattleFSM
		var actor: UnitActor = sc.get_node("HeroActor") as UnitActor
		if changed: (f.mech.hero as CrimsonCombat).dark = true
		f.player_hp = int(float(f.player_max_hp) * 0.4)
		em.call("record_battle_clear", f.player_hp, f.player_ap, RunCarry.capture(f), 0)
		(sc.get_node("HUD").get("_exp_overlay") as Node).call("_launch_battle_node", (em.get("nodes") as Array)[0])
		if changed:
			await process_frame
			chk("in the next fight she still looks it, and acts at once", RigForm.worn(actor.rig_view().rig) == "dark" and actor.rig_view().view.has_node("AbyssAura") and f.current_state == BattleFSM.State.PLAYER_DECISION)
		else:
			await process_frame
			await process_frame
			chk("coming in at half HP the change is played on her", actor.rig_view().rig.current == "ashen_awakening" and f.current_state == BattleFSM.State.PLAYER_ACTION)
		sc.queue_free()
		await process_frame
	em.set("active_run", false)
