extends SceneTree
## Demo capture (copy only): chapter 1-6 ELITE node with Veyrath, Đêm Tàn Cánh Rách. The hero gets 3 Tử Khí stacks and Veyrath is put at
## 45% HP and into Phase 2 the way a hero's blow does it (EnemyMoves.on_phase_change: the opener is lined up). The hero skips; turn 1 every
## hit lands (the drains, the finisher eats the 3 stacks, Fear); turn 2 the attack is forced again and the hero dodges the gem, parries
## hits 2 to 5 and dodges the finisher. Saves the battle area (0, 470, 1080 x 790) every 2nd tick.
## godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s <this> -- <out dir> [movie]   ("movie": no frames, for a --write-movie run)

const PLANS: Array = [["NONE", "NONE", "NONE", "NONE", "NONE", "NONE"], ["DODGE", "PARRY", "PARRY", "PARRY", "PARRY", "DODGE"]]
const ATTACK: String = "atk_veyrath_nightfall"

var every: int = 2


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]
	if args.size() > 1 and args[1] == "movie": every = 0
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://veyrath_s7_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 6)
	em.set("node_index", 3); em.set("contract_prompted_for_node", 3); em.set("battles_cleared", 2)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var bus: Node = root.get_node("EventBus")
	bus.connect("enemy_passive", func(k: String, v: int) -> void: print("    passive ", k, " ", v, " | enemy hp ", fsm.enemy_hp, " ap ", fsm.player_ap))
	var f: int = 0
	for turn: int in range(PLANS.size()):
		var g: int = 0
		while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 900:
			await process_frame
			if turn > 0: f = _tick(out, f)
			g += 1
		if turn == 0:
			fsm._set_player_ap(4)   # 3 Tử Khí stacks, then a blow takes him under half: Phase 2, its opener lined up
			fsm.passives._add_miasma(fsm, 3)
			fsm.enemy_hp = int(float(fsm.enemy_max_hp) * 0.45)
			bus.emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)
			fsm.enemy_phase = 2
			fsm.moves.on_phase_change(fsm)
			print("phase 2: lined up ", fsm.active_attack.get("id"), " pending ", fsm.moves.pending.get("id", ""))
		else:   # forced again (no cooldowns yet)
			for a: Variant in fsm.enemy_data.get("attacks", []):
				if str((a as Dictionary).get("id", "")) == ATTACK: fsm.active_attack = fsm.moves.shaped(fsm, (a as Dictionary).duplicate(true))
		for i: int in range(14): await process_frame; f = _tick(out, f)
		print("turn ", turn, " attack ", fsm.active_attack.get("id"), " skip ", fsm.skip_turn(), " hp ", fsm.player_hp, "/", fsm.player_max_hp,
			" enemy ", fsm.enemy_hp, "/", fsm.enemy_max_hp, " stacks ", EnemyPassives.miasma_stacks(fsm._statuses["player"]), " ap ", fsm.player_ap)
		var tapped: Dictionary = {}
		var started: bool = false
		var hp: int = fsm.player_hp
		while f < 1200:
			await process_frame
			f = _tick(out, f)
			var st: int = fsm.current_state
			if st == BattleFSM.State.ENEMY_TELEGRAPH and not started: started = true; print("  telegraph at f ", f)
			if started and st == BattleFSM.State.PLAYER_DECISION: break
			if fsm.player_hp != hp: print("  hit at f ", f, " dmg ", hp - fsm.player_hp, " hero ", fsm.player_hp, " enemy ", fsm.enemy_hp, " stacks ", EnemyPassives.miasma_stacks(fsm._statuses["player"])); hp = fsm.player_hp
			if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
			var hits: Array = fsm.active_attack.get("hits", [])
			var i: int = fsm.hit_index
			if i >= hits.size() or tapped.has(i): continue
			if fsm._state_elapsed_ms >= int((hits[i] as Dictionary).get("impactTimeMs", 0)) - 20:
				tapped[i] = true
				var want: String = str((PLANS[turn] as Array)[i])
				print("  hit ", i + 1, " ", want, " at f ", f, (" -> " + str(fsm.submit_defense_tap(want).get("result"))) if want != "NONE" else "")
		print("  end of turn ", turn, ": hero ", fsm.player_hp, " enemy ", fsm.enemy_hp, " fear ", VeyrathNightfall.fear(fsm), " ap ", fsm.player_ap)
	for k: int in range(40): await process_frame; f = _tick(out, f)
	print("frames ", f, " hp ", fsm.player_hp, "/", fsm.player_max_hp, " fear turns ", VeyrathNightfall.fear_turns(fsm), " ap ", fsm.player_ap)
	print("DONE")
	quit()


func _tick(out: String, f: int) -> int:
	if every > 0 and f % every == 0:
		var img: Image = root.get_viewport().get_texture().get_image()
		if img.get_width() >= 1080: img = img.get_region(Rect2i(0, 470, 1080, 790))
		img.save_png(out + "/f_%04d.png" % f)
	return f + 1
