extends SceneTree
## Demo capture (copy only) of the Hellfire Samurai against the Gargoyle: one scene per state or skill, frames in <out>/<scene>/f_###.png, a log of every turn.
##   godot --path <copy> --resolution 540x960 --fixed-fps 60 -s res://tools/rig/samurai_shot.gd -- <out dir> <scenes...>   (SHOT60=1 for 60 fps waits)

var sm: Node
var out: String
var HERO: String = OS.get_environment("HERO") if OS.has_environment("HERO") else "hero_hellfire_samurai"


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
	sm.save_path = "user://samurai_shot_%s.dat" % args[1]
	for s: String in ["idle", "basic", "hurt", "dodge", "counter", "defeat", "ult", "chain", "wave", "rush", "pyre", "guard", "absorb", "riposte", "body", "mark", "step", "stepkf", "sever", "realm", "oni", "onib", "onic", "onid", "aircantor", "airarrow", "airgate", "flatcombo"]:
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


func _sc_basic(dir: String) -> void:
	await _fight(dir, [["BASIC", "atk_gargoyle_thrust", ["DODGE"]]])


func _sc_dodge(dir: String) -> void:
	await _fight(dir, [["SKIP", "atk_gargoyle_thrust", ["DODGE"]]])


func _sc_counter(dir: String) -> void:
	await _fight(dir, [["SKIP", "atk_gargoyle_combo", ["PARRY", "PARRY"]]])


func _sc_aircantor(dir: String) -> void:
	await _fight(dir, [["SKIP", "atk_cantor_eclipse", ["PARRY", "PARRY", "DODGE"]]], "enemy_eclipse_cantor", 9000)


func _sc_airarrow(dir: String) -> void:
	await _fight(dir, [["SKIP", "atk_sunpiercer_homing", ["PARRY", "DODGE"]]], "enemy_sunpiercer", 9000)


func _sc_airgate(dir: String) -> void:
	await _fight(dir, [["SKIP", "atk_warlock_gate", ["PARRY", "PARRY", "DODGE"]]], "enemy_lantern_warlock", 9000)


func _sc_flatcombo(dir: String) -> void:
	await _fight(dir, [["SKIP", "atk_malvok_ripper", ["PARRY", "PARRY", "DODGE"]]], "enemy_malvok", 9000)


func _sc_defeat(dir: String) -> void:
	await _fight(dir, [["DIE", "atk_gargoyle_thrust", ["NONE"]]])


func _sc_idle(dir: String) -> void:
	await _fight(dir, [])
	await _frames(dir, 80, 100)


func _sc_hurt(dir: String) -> void:
	await _fight(dir, [["SKIP", "atk_gargoyle_thrust", ["NONE"]]])


func _sc_chain(dir: String) -> void:
	await _fight(dir, [["AP9:sk_karma_chain", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_karma_chain", "atk_gargoyle_combo", ["PARRY", "NONE"]]], "enemy_gargoyle", 3000)


func _sc_wave(dir: String) -> void:
	await _fight(dir, [["AP9:sk_karma_wave", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_karma_wave", "atk_gargoyle_combo", ["PARRY", "NONE"]]], "enemy_gargoyle", 3000)


func _sc_rush(dir: String) -> void:
	await _fight(dir, [["AP9:sk_karma_rush", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_karma_rush", "atk_gargoyle_combo", ["PARRY", "NONE"]]], "enemy_gargoyle", 3000)


func _sc_pyre(dir: String) -> void:
	await _fight(dir, [["AP9:sk_karma_pyre", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_karma_pyre", "atk_gargoyle_combo", ["PARRY", "NONE"]]], "enemy_gargoyle", 3000)


func _sc_guard(dir: String) -> void:
	await _fight(dir, [["AP9:sk_karma_guard", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_karma_guard", "atk_gargoyle_combo", ["PARRY", "NONE"]]], "enemy_gargoyle", 3000)


func _sc_absorb(dir: String) -> void:
	await _fight(dir, [["AP9:KF:sk_karma_absorb", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:KF:sk_karma_absorb", "atk_gargoyle_combo", ["PARRY", "NONE"]]], "enemy_gargoyle", 3000)


func _sc_riposte(dir: String) -> void:
	await _fight(dir, [["AP9:sk_karma_riposte", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_karma_riposte", "atk_gargoyle_combo", ["PARRY", "NONE"]]], "enemy_gargoyle", 3000)


func _sc_body(dir: String) -> void:
	await _fight(dir, [["AP9:sk_karma_body", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_karma_body", "atk_gargoyle_combo", ["PARRY", "NONE"]]], "enemy_gargoyle", 3000)


func _sc_oni(dir: String) -> void:
	await _fight(dir, [["AP9:sk_karma_body", "atk_gargoyle_combo", ["PARRY", "NONE"]], ["AP9:sk_karma_chain", "atk_gargoyle_thrust", ["DODGE"]], ["SKIP", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 3000)


func _sc_onib(dir: String) -> void:
	await _fight(dir, [["AP9:FORM:sk_karma_rush", "atk_gargoyle_thrust", ["NONE"]], ["AP9:FORM:sk_karma_realm", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 3000)


func _sc_onic(dir: String) -> void:
	await _fight(dir, [["AP9:FORM:sk_karma_sever", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:FORM:sk_karma_step", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 3000)


func _sc_onid(dir: String) -> void:
	await _fight(dir, [["AP9:FORM:BREAK:sk_karma_pyre", "atk_gargoyle_thrust", ["DODGE"]], ["FORM:EXEC", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 3000)


func _sc_mark(dir: String) -> void:
	await _fight(dir, [["AP9:sk_karma_mark", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_karma_mark", "atk_gargoyle_combo", ["PARRY", "NONE"]]], "enemy_gargoyle", 3000)


func _sc_stepkf(dir: String) -> void:
	await _fight(dir, [["AP9:KF:sk_karma_step", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 3000)


func _sc_step(dir: String) -> void:
	await _fight(dir, [["AP9:sk_karma_step", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_karma_step", "atk_gargoyle_combo", ["PARRY", "NONE"]]], "enemy_gargoyle", 3000)


func _sc_sever(dir: String) -> void:
	await _fight(dir, [["AP9:sk_karma_sever", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_karma_sever", "atk_gargoyle_combo", ["PARRY", "NONE"]]], "enemy_gargoyle", 3000)


func _sc_realm(dir: String) -> void:
	await _fight(dir, [["AP9:sk_karma_realm", "atk_gargoyle_thrust", ["DODGE"]], ["AP9:sk_karma_realm", "atk_gargoyle_combo", ["PARRY", "NONE"]]], "enemy_gargoyle", 3000)


func _sc_ult(dir: String) -> void:
	await _fight(dir, [["AP9:BREAK:sk_karma_chain", "atk_gargoyle_thrust", ["DODGE"]], ["EXEC", "atk_gargoyle_thrust", ["DODGE"]]], "enemy_gargoyle", 3000)


func _fight(dir: String, plan: Array, enemy: String = "enemy_gargoyle", enemy_hp: int = 0) -> void:
	sm.reset_save()
	(sm.data["roster"]["unlockedHeroes"] as Array).append(HERO)
	sm.data["roster"]["selectedHeroId"] = HERO
	SaveMigration.sync_roster(sm.data, root.get_node("DataManager"))
	var em: Node = root.get_node("ExpeditionManager")
	if OS.has_environment("ABYSS"): em.call("start_abyss", 3)
	else: em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	(em.get("nodes") as Array)[0]["enemyId"] = enemy
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var every: Array = []
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/skills.json"))
	var rows: Variant = (raw as Dictionary).get("skills", raw) if raw is Dictionary else raw
	for n: Variant in ((rows as Dictionary).values() if rows is Dictionary else rows as Array):
		if n is Dictionary and str((n as Dictionary).get("id", "")).begins_with("sk_karma_"): every.append((n as Dictionary)["id"])
	fsm.hero_data["skillIds"] = every
	if enemy_hp > 0:   # a demo: a tougher enemy, so the sequence plays out before it falls
		fsm.enemy_max_hp = enemy_hp; fsm.enemy_hp = enemy_hp
		root.get_node("EventBus").emit_signal("unit_hp_changed", false, enemy_hp, enemy_hp)
	print("homes ", sc.find_children("HeroActor", "", true, false)[0].position, " ", sc.find_children("EnemyActor", "", true, false)[0].position); print("hero ", fsm.hero_data.get("id"), " hp ", fsm.player_hp, " ap ", fsm.player_ap, " enemy ", fsm.enemy_data.get("id"), " ", fsm.enemy_hp)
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
		if act.begins_with("KF:"):   # a demo: three Karma Fires on the enemy and half his health gone, for the skills that feed on them
			act = act.substr(3); fsm.karma.engrave(3); fsm._autoload("EventBus").emit_signal("karma_changed", fsm.karma.snapshot()); fsm.player_hp = int(fsm.player_max_hp * 0.5); fsm._autoload("EventBus").emit_signal("unit_hp_changed", true, fsm.player_hp, fsm.player_max_hp); f = await _frames(dir, 90, f)
		if act.begins_with("FORM:"):   # a demo: Undying Flame Body already on
			act = act.substr(5); fsm.karma.body_turns = 3; fsm._autoload("EventBus").emit_signal("karma_changed", fsm.karma.snapshot()); f = await _frames(dir, 40, f)
		if act.begins_with("BREAK:"):   # a demo: the gauge one short of full, so this skill breaks it
			act = act.substr(6); fsm.enemy_break = fsm.enemy_max_break - 1
		var e0: int = fsm.enemy_hp
		var acted: bool = false
		if act == "EXEC":
			acted = fsm.mech.try_execute(fsm)   # the EXECUTE button: the hero's executionId (Phán Quyết Thành Lũy)
			if OS.get_environment("ALDRIC_TREE") != "": _tree_later(sc)
		elif act in ["SKIP", "DIE"]: acted = fsm.skip_turn()
		else: acted = fsm.submit_player_action("sk_hellfire_basic" if act == "BASIC" else act)
		var b: BastionCombat = fsm.mech.hero as BastionCombat
		print("turn ", turn, " ", act, " ", acted, " hp ", fsm.player_hp, " ap ", fsm.player_ap, " enemy ", e0, " at f ", f, " statuses ", JSON.stringify(b.debuffs) if b != null else "-", " bleed ", b.bleed_stacks(fsm) if b != null else 0, " break ", fsm.enemy_break, "/", fsm.enemy_max_break, " shield ", b.shield if b != null else 0)
		var tapped: Dictionary = {}
		var started: bool = false
		var hp: int = fsm.player_hp
		var dead_at: int = -1
		while f < 700:
			await process_frame; _snap("%s/f_%03d.png" % [dir, f]); f += 1
			var st: int = fsm.current_state
			if OS.has_environment("NOCARD"): (sc.find_child("ModalOverlay", true, false) as Control).position.x = 5000.0
			if st == BattleFSM.State.PLAYER_COUNTERATTACK and f % 3 == 0: print("  ctr f ", f, " ms ", fsm._state_elapsed_ms, " hero x ", snappedf((sc.find_children("HeroActor", "", true, false)[0] as Node2D).position.x, 0.1), " enemy x ", snappedf((sc.find_children("EnemyActor", "", true, false)[0] as Node2D).position.x, 0.1))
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
