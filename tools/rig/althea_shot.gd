extends SceneTree
## Demo capture (copy only) of Aldric Veyr, round 1: godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s res://tools/rig/aldric_shot.gd -- <out dir> [select] [battle]
##   select  Home, the HERO tab with the hero row (Hellfire Samurai | Aldric Veyr), Aldric viewed, SET ACTIVE, Home with Aldric
##   battle  1-1 with Aldric against the Gargoyle: a basic attack, the thrust taken (hurt), a thrust dodged, the combo parried twice
##           (the counter), then his HP set to 1 and a thrust taken (defeated). Frames in <out>/<scene>/f_###.png, a log of every turn.
##   rend    skill 1 Lưỡi Cắt Rách Giáp (Armor Break 2), then two basic attacks: the first with the +20% (the break still on), the
##           second without (it ran out after two enemy turns); the enemy's HP and the statuses are logged each turn.
##   pierce  skill 2 Mũi Kiếm Xẻ Thịt (Bleed 2), skill 1 (Armor Break), skill 2 again (Bleed 3 on the broken armour, up to the cap of 5),
##           a basic attack; every hit dodged; the Bleed ticks show as the enemy's turns start.
##   ult     skills 2 and 1 (Bleed, Armor Break), skill 3 on a gauge one short of full (Weak, the Break: staggered), then EXECUTE: the
##           ultimate Phán Quyết Thành Lũy (+15% for each of the three debuffs), after it Armor Break 1 and Shield 15%; the Gargoyle at 3000 HP (it stands)
##   heaven  skill 12 Thiên Tru Thiết Trảm plain, skills 2, 3, 1 (Bleed, Weak, Armor Break), skill 12 again with all three on (more defence
##           ignored, +Bleed damage, +20 Break); AP filled to 9, the Gargoyle at 1500 HP
##   triple  skill 11 Phá Thiết Tam Liên plain, skill 7 (Shield + Atk +20%), skill 11 again: Atk Up x1.5 and the Shield spent as damage;
##           AP filled to 9, the Gargoyle at 1200 HP
##   collapse skill 10 Song Trảm Đổ Sập (the dimmed sky, two rings, the collapsing cut), skill 2 + skill 1 (Bleed + Armor Break), skill 10
##           again: +35% on the broken armour and one Bleed stack burst; AP filled to 9, the Gargoyle at 900 HP
##   warcry  skill 9 Khí Thế Chiến Trường with no guard up (Atk +30%, no AP), skill 8 (Counter + Shield), skill 9 again (+2 AP, Weak 1
##           while the Shield holds), a basic attack under Atk +30%; AP filled to 9 before the skills
##   ironwall skill 8 Giáp Sắt Phản Đòn (Counter 2, Shield 15%), the combo: hit 1 taken (eaten by the Shield, Counter slashes back), hit 2
##           parried (Counter again), a basic attack with the thrust taken (Counter), a basic attack after it ran out (no Counter)
##   bulwark a parried thrust (the counter), skill 7 Lập Trận Thành Lũy right after it (Shield 30% + 15% for the parry = 234, Atk +20%
##           1 turn), two basic attacks: the first stronger, the thrusts eaten by the Shield until it runs out after two enemy turns
##   quake   skill 6 Chấn Địa Phá Sơn (48 Break), skill 2 + skill 1 (Bleed + Armor Break), skill 6 again: +25% Break with two debuffs, the
##           gauge breaks (the Stagger) and gives 1 AP back; AP filled to 9 before each action, the Gargoyle at 900 HP
##   combo   skill 5 Liên Kích Cán & Mũi, skill 3 (Weak), skill 5 again (+12 Break, +1 AP on the weakened enemy); AP filled to 9
##           before each action ("AP9:"), every hit dodged; the Break gauge is logged
##   ram     skill 4 Húc Thuẫn Đoạt Nhịp (+1 AP), skill 1 (Armor Break), skill 4 again (+2 AP on the broken armour), a basic attack;
##           every thrust taken (no parry AP), so the AP shows only what the skills give back
##   slam    a basic attack, skill 2 (Bleed), skill 3 Đập Cạnh Khiên Đè Thế (Weak 2, the Bleed renewed, +10 Break), two basic attacks;
##           every thrust taken, so the hero's HP shows Weak's cut (two enemy turns) and the full hit after it.

var sm: Node
var out: String


func _snap(path: String) -> void:
	if out == "-": return   # a movie run (--write-movie): no frames
	root.get_viewport().get_texture().get_image().save_png(path)


func _frames(dir: String, n: int, start: int) -> int:
	if OS.has_environment("SHOT60"): n *= 2
	for k: int in range(n):
		await process_frame
		_snap("%s/f_%03d.png" % [dir, start + k])
	return start + n


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	var only: PackedStringArray = args.slice(1)
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager")
	sm.save_path = "user://althea_shot_%s.dat" % args[1]
	for s: String in ["aircantor", "airarrow", "airgate", "idle", "hurt", "xult", "xkill", "s10", "s11", "s12", "s12b", "s06", "s07", "s08", "s09", "s01", "s02", "s03", "s04", "s05", "attack", "guard", "die", "select", "battle", "rend", "pierce", "slam", "ram", "combo", "quake", "bulwark", "ironwall", "warcry", "collapse", "triple", "heaven", "ult"]:
		if not only.is_empty() and not only.has(s): continue
		var dir: String = out + "/" + s
		if out != "-": DirAccess.make_dir_recursive_absolute(dir)
		print("SCENE ", s)
		await call("_sc_" + s, dir)
		if current_scene != null: current_scene.queue_free(); current_scene = null
		for i: int in range(5): await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("ALL DONE")
	quit()


func _sc_select(dir: String) -> void:
	sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	SaveMigration.sync_roster(sm.data, root.get_node("DataManager"))
	print("unlocked ", sm.data["roster"]["unlockedHeroes"])
	var home: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	root.add_child(home); current_scene = home
	for i: int in range(30): await process_frame
	var f: int = await _frames(dir, 20, 0)
	home.call("switch_tab", "HERO")
	f = await _frames(dir, 30, f)
	_snap(dir + "/hero_tab_samurai.png")
	var btn: Node = null
	for b: Node in home.find_children("*", "HomeIconButton", true, false):
		if str(b.get("caption")) == "Aldric Veyr": btn = b
	print("aldric tab button ", btn != null)
	if btn != null: btn.emit_signal("pressed")
	f = await _frames(dir, 40, f)
	_snap(dir + "/hero_tab_aldric.png")
	var set_btn: Button = null
	for b: Node in home.find_children("*", "Button", true, false):
		if (b as Button).text == "SET ACTIVE" and (b as Button).is_visible_in_tree(): set_btn = b as Button
	print("set active button ", set_btn != null)
	if set_btn != null: set_btn.emit_signal("pressed")
	f = await _frames(dir, 30, f)
	_snap(dir + "/hero_tab_active.png")
	print("selected ", sm.data["roster"]["selectedHeroId"])
	home.call("switch_tab", "HOME")
	f = await _frames(dir, 50, f)
	_snap(dir + "/home_aldric.png")


func _sc_idle(dir: String) -> void:
	await _fight(dir, [])
	await _frames(dir, 80, 100)


func _sc_hurt(dir: String) -> void:
	await _fight(dir, [["SKIP", "atk_gargoyle_thrust", ["NONE"]]])


func _sc_attack(dir: String) -> void:
	await _fight(dir, [["BASIC", "atk_gargoyle_thrust", ["NONE"]]])


func _sc_guard(dir: String) -> void:
	await _fight(dir, [["SKIP", "atk_gargoyle_thrust", ["DODGE"]], ["SKIP", "atk_gargoyle_thrust", ["PARRY"]]])


func _sc_die(dir: String) -> void:
	await _fight(dir, [["DIE", "atk_gargoyle_thrust", ["NONE"]]])


func _sc_s01(dir: String) -> void:
	await _fight(dir, [["AP9:sk_althea_spark", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_althea_spark", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 3000)


func _sc_s02(dir: String) -> void:
	await _fight(dir, [["AP9:sk_althea_aegis", "atk_gargoyle_thrust", ["NONE"]]], "enemy_gargoyle", 3000)


func _sc_s03(dir: String) -> void:
	await _fight(dir, [["AP9:sk_althea_moonmark", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 3000)


func _sc_s04(dir: String) -> void:
	await _fight(dir, [["AP9:sk_althea_spark", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_althea_lash", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 3000)


func _sc_s05(dir: String) -> void:
	await _fight(dir, [["AP9:sk_althea_shackle", "atk_gargoyle_thrust", ["NONE"]]], "enemy_gargoyle", 3000)


func _sc_s06(dir: String) -> void:
	await _fight(dir, [["AP9:sk_althea_spark", "atk_gargoyle_thrust", ["NONE"]], ["AP9:sk_althea_mend", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 3000)


func _sc_s07(dir: String) -> void:
	await _fight(dir, [["AP9:sk_althea_mirror", "atk_gargoyle_thrust", ["PARRY"]], ["SKIP", "atk_gargoyle_thrust", ["NONE"]]], "enemy_gargoyle", 3000)


func _sc_s08(dir: String) -> void:
	await _fight(dir, [["AP9:sk_althea_moonmark", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_althea_rift", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 3000)


func _sc_s09(dir: String) -> void:
	await _fight(dir, [["AP9:sk_althea_spark", "atk_gargoyle_thrust", ["NONE"]], ["AP9:sk_althea_renewal", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 3000)


func _sc_s10(dir: String) -> void:
	await _fight(dir, [["AP9:sk_althea_spark", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_althea_spark", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_althea_spark", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_althea_judgement", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 6000)


func _sc_s11(dir: String) -> void:
	await _fight(dir, [["AP9:sk_althea_shackle", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_althea_crucible", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 6000)


func _sc_s12(dir: String) -> void:
	await _fight(dir, [["AP9:sk_althea_moonmark", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_althea_spark", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_althea_sovereign", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 6000)


func _sc_xult(dir: String) -> void:
	await _fight(dir, [["AP9:sk_althea_spark", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_althea_spark", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:BREAK:sk_althea_spark", "atk_gargoyle_thrust", ["DODGE"]], ["EXEC", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 6000)


func _sc_xkill(dir: String) -> void:
	await _fight(dir, [["AP9:BREAK:sk_althea_spark", "atk_gargoyle_thrust", ["DODGE"]], ["EXEC", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 300)


func _sc_s12b(dir: String) -> void:
	await _fight(dir, [["AP9:sk_althea_sovereign", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 6000)


func _sc_rend(dir: String) -> void:
	await _fight(dir, [["sk_aldric_rend", "atk_gargoyle_thrust", ["DODGE"]], ["BASIC", "atk_gargoyle_thrust", ["DODGE"]],
		["BASIC", "atk_gargoyle_thrust", ["DODGE"]]])


func _sc_pierce(dir: String) -> void:
	await _fight(dir, [["sk_aldric_pierce", "atk_gargoyle_thrust", ["DODGE"]], ["sk_aldric_rend", "atk_gargoyle_thrust", ["DODGE"]],
		["sk_aldric_pierce", "atk_gargoyle_thrust", ["DODGE"]], ["BASIC", "atk_gargoyle_thrust", ["DODGE"]]])


func _sc_slam(dir: String) -> void:
	await _fight(dir, [["BASIC", "atk_gargoyle_thrust", ["NONE"]], ["sk_aldric_pierce", "atk_gargoyle_thrust", ["NONE"]],
		["sk_aldric_shieldslam", "atk_gargoyle_thrust", ["NONE"]], ["BASIC", "atk_gargoyle_thrust", ["NONE"]], ["BASIC", "atk_gargoyle_thrust", ["NONE"]]])


func _sc_ram(dir: String) -> void:
	await _fight(dir, [["sk_aldric_ram", "atk_gargoyle_thrust", ["NONE"]], ["sk_aldric_rend", "atk_gargoyle_thrust", ["NONE"]],
		["sk_aldric_ram", "atk_gargoyle_thrust", ["NONE"]], ["BASIC", "atk_gargoyle_thrust", ["NONE"]]])


func _sc_combo(dir: String) -> void:
	await _fight(dir, [["AP9:sk_aldric_combo", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_aldric_shieldslam", "atk_gargoyle_thrust", ["DODGE"]],
		["AP9:sk_aldric_combo", "atk_gargoyle_thrust", ["DODGE"]]])


func _sc_quake(dir: String) -> void:
	await _fight(dir, [["AP9:sk_aldric_quake", "", ["DODGE"]], ["AP9:sk_aldric_pierce", "", ["DODGE"]],
		["AP9:sk_aldric_rend", "", ["DODGE"]], ["AP9:sk_aldric_quake", "", ["DODGE"]], ["SKIP", "", ["DODGE"]]], "enemy_gargoyle", 900)


func _sc_ult(dir: String) -> void:
	await _fight(dir, [["AP9:sk_aldric_pierce", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_aldric_rend", "atk_gargoyle_thrust", ["DODGE"]],
		["AP9:BREAK:sk_aldric_shieldslam", "atk_gargoyle_thrust", ["DODGE"]], ["EXEC", "atk_gargoyle_thrust", ["DODGE"]],
		["SKIP", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 3000)


func _sc_heaven(dir: String) -> void:
	await _fight(dir, [["AP9:sk_aldric_heaven", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_aldric_pierce", "atk_gargoyle_thrust", ["DODGE"]],
		["AP9:sk_aldric_shieldslam", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_aldric_rend", "atk_gargoyle_thrust", ["DODGE"]],
		["AP9:sk_aldric_heaven", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 1500)


func _sc_triple(dir: String) -> void:
	await _fight(dir, [["AP9:sk_aldric_triple", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_aldric_bulwark", "atk_gargoyle_thrust", ["DODGE"]],
		["AP9:sk_aldric_triple", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 1200)


func _sc_collapse(dir: String) -> void:
	await _fight(dir, [["AP9:sk_aldric_collapse", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_aldric_pierce", "atk_gargoyle_thrust", ["DODGE"]],
		["AP9:sk_aldric_rend", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_aldric_collapse", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 900)


func _sc_warcry(dir: String) -> void:
	await _fight(dir, [["AP9:sk_aldric_warcry", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_aldric_ironwall", "atk_gargoyle_thrust", ["DODGE"]],
		["AP9:sk_aldric_warcry", "atk_gargoyle_thrust", ["DODGE"]], ["BASIC", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 900)


func _sc_ironwall(dir: String) -> void:
	await _fight(dir, [["AP9:sk_aldric_ironwall", "atk_gargoyle_combo", ["NONE", "PARRY"]], ["BASIC", "atk_gargoyle_thrust", ["NONE"]],
		["BASIC", "atk_gargoyle_thrust", ["NONE"]]], "enemy_gargoyle", 900)


func _sc_bulwark(dir: String) -> void:
	await _fight(dir, [["SKIP", "atk_gargoyle_thrust", ["PARRY"]], ["AP9:sk_aldric_bulwark", "atk_gargoyle_thrust", ["NONE"]],
		["BASIC", "atk_gargoyle_thrust", ["NONE"]], ["BASIC", "atk_gargoyle_thrust", ["NONE"]]], "enemy_gargoyle", 900)


func _sc_aircantor(dir: String) -> void:
	await _fight(dir, [["SKIP", "atk_cantor_eclipse", ["PARRY", "PARRY", "DODGE"]]], "enemy_eclipse_cantor", 9000)


func _sc_airarrow(dir: String) -> void:
	await _fight(dir, [["SKIP", "atk_sunpiercer_homing", ["PARRY", "DODGE"]]], "enemy_sunpiercer", 9000)


func _sc_airgate(dir: String) -> void:
	await _fight(dir, [["SKIP", "atk_warlock_gate", ["PARRY", "PARRY", "DODGE"]]], "enemy_lantern_warlock", 9000)


func _sc_flatcombo(dir: String) -> void:
	await _fight(dir, [["SKIP", "atk_malvok_ripper", ["PARRY", "PARRY", "DODGE"]]], "enemy_malvok", 9000)


func _fight(dir: String, plan: Array, enemy: String = "enemy_gargoyle", enemy_hp: int = 0) -> void:
	sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_althea_cineris"
	(sm.data["roster"]["unlockedHeroes"] as Array).append("hero_althea_cineris")
	SaveMigration.sync_roster(sm.data, root.get_node("DataManager"))
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	(em.get("nodes") as Array)[0]["enemyId"] = enemy
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var every: Array = []   # every skill of her tree is at hand here (in the game only the first one is free)
	for nd: Variant in (((JSON.parse_string(FileAccess.get_file_as_string("res://data/skill_tree.json")) as Dictionary)["trees"] as Dictionary)["hero_althea_cineris"] as Dictionary)["nodes"]: every.append(str((nd as Dictionary)["skillId"]))
	fsm.hero_data["skillIds"] = every
	if enemy_hp > 0:   # a demo: a tougher enemy, so the sequence plays out before it falls
		fsm.enemy_max_hp = enemy_hp; fsm.enemy_hp = enemy_hp
		root.get_node("EventBus").emit_signal("unit_hp_changed", false, enemy_hp, enemy_hp)
	print("hero ", fsm.hero_data.get("id"), " hp ", fsm.player_hp, " ap ", fsm.player_ap, " enemy ", fsm.enemy_data.get("id"), " ", fsm.enemy_hp)
	var f: int = 0
	for turn: int in range(plan.size()):
		var step: Array = plan[turn]
		var g: int = 0
		while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 900:
			await process_frame; _snap("%s/f_%03d.png" % [dir, f]); f += 1; g += 1
		f = await _frames(dir, 10, f)
		var atk: Dictionary = {}
		for a: Variant in fsm.enemy_data.get("attacks", []):
			if str((a as Dictionary).get("id", "")) == str(step[1]): atk = a as Dictionary
		if atk.is_empty(): atk = (fsm.enemy_data.get("attacks", []) as Array)[0] as Dictionary   # no id: the enemy's first attack
		fsm.moves.pending = {}
		fsm.active_attack = fsm.moves.shaped(fsm, atk)
		if str(step[0]) == "DIE": fsm.player_hp = 1; fsm.revive_used = true
		var act: String = str(step[0])
		if act.begins_with("AP9:"):   # a demo: full AP before the action, so any skill can follow any other
			act = act.substr(4); fsm._set_player_ap(fsm.player_max_ap)
		if act.begins_with("BREAK:"):   # a demo: the gauge one short of full, so this skill breaks it
			act = act.substr(6); fsm.enemy_break = fsm.enemy_max_break - 1
		var e0: int = fsm.enemy_hp
		var acted: bool = false
		if act == "EXEC":
			acted = fsm.mech.try_execute(fsm)   # the EXECUTE button: the hero's executionId (Phán Quyết Thành Lũy)
			if OS.get_environment("ALDRIC_TREE") != "": _tree_later(sc)
		elif act in ["SKIP", "DIE"]: acted = fsm.skip_turn()
		else: acted = fsm.submit_player_action("sk_althea_basic" if act == "BASIC" else act)
		var b: BastionCombat = fsm.mech.hero
		print("turn ", turn, " ", act, " ", acted, " hp ", fsm.player_hp, " ap ", fsm.player_ap, " enemy ", e0, " at f ", f, " statuses ", JSON.stringify(b.debuffs) if b != null else "-", " bleed ", b.bleed_stacks(fsm) if b != null else 0, " break ", fsm.enemy_break, "/", fsm.enemy_max_break, " shield ", b.shield if b != null else 0)
		var tapped: Dictionary = {}
		var started: bool = false
		var hp: int = fsm.player_hp
		var dead_at: int = -1
		while f < 1500:
			await process_frame; _snap("%s/f_%03d.png" % [dir, f]); f += 1
			var st: int = fsm.current_state
			if st == BattleFSM.State.ENEMY_TELEGRAPH or (st != BattleFSM.State.PLAYER_DECISION and fsm._stunned["enemy"]): started = true   # a staggered enemy skips its turn
			if started and st == BattleFSM.State.PLAYER_DECISION: break
			if fsm.enemy_hp != e0 and st != BattleFSM.State.ENEMY_HIT_RESOLVE: print("  f ", f, " enemy hp ", e0, " -> ", fsm.enemy_hp, " (", e0 - fsm.enemy_hp, ")"); e0 = fsm.enemy_hp
			if fsm.player_hp != hp: print("  f ", f, " hero hp ", hp, " -> ", fsm.player_hp); hp = fsm.player_hp
			if fsm.player_hp <= 0 and dead_at < 0: dead_at = f
			if dead_at >= 0 and f - dead_at > 90: break
			if fsm.enemy_hp <= 0 and dead_at < 0: dead_at = f   # the enemy fell: a little more, then stop
			if st == BattleFSM.State.PLAYER_COUNTERATTACK and not tapped.has("c"): tapped["c"] = true; print("  counter at f ", f)
			if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
			var hits: Array = fsm.active_attack.get("hits", [])
			var i: int = fsm.hit_index
			if i >= hits.size() or tapped.has(i): continue
			if fsm._state_elapsed_ms >= int((hits[i] as Dictionary).get("impactTimeMs", 0)) - 20:
				tapped[i] = true
				var want: String = str((step[2] as Array)[mini(i, (step[2] as Array).size() - 1)])
				print("  hit ", i, " ", want, " at f ", f, (" -> " + str(fsm.submit_defense_tap(want).get("result"))) if want != "NONE" else "")
		if fsm.player_hp <= 0 or fsm.enemy_hp <= 0: break
	f = await _frames(dir, 20, f)
	print("frames ", f, " hero ", fsm.player_hp, "/", fsm.player_max_hp, " ap ", fsm.player_ap, " enemy ", fsm.enemy_hp)


func _tree_later(sc: Node) -> void:   # debug: the giant sword's state through the ultimate's end
	var arena: Node = (sc.find_children("HeroActor", "", true, false)[0] as Node).get_parent()
	for i: int in range(90):
		await process_frame
		for c: Node in arena.get_children():
			if c is AnimatedSprite2D and (c as AnimatedSprite2D).sprite_frames.get_frame_texture("default", 0).get_width() == 44:
				var s2: AnimatedSprite2D = c as AnimatedSprite2D
				print("gs ", i, " vis ", s2.visible, " fr ", s2.frame, " play ", s2.is_playing(), " pos ", s2.global_position, " ts ", Engine.time_scale)
