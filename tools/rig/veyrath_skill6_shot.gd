extends SceneTree
## Demo capture (copy only): chapter 1-6 ELITE node with Veyrath, who answers both hero turns with Mưa Khí Mộ Địa.
## Turn 1: the hero casts Bất Diệt Hỏa Thân (a 2-turn buff), then every hit lands: the mist and the spikes stack Tử Khí, the second
## burst of spikes takes a turn off the buff, the phantom scythe adds the third stack. Turn 2: the hero skips; he dodges the mist and both
## bursts of spikes and parries the phantom scythe. One frame per tick, the arena only (0, 470, 1080 x 790), as JPG.
## godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s <this> -- <out dir> [movie]   ("movie": no frames, run with --write-movie)

const ATTACK: String = "atk_veyrath_grave"
const PLANS: Array = [["NONE", "NONE", "NONE", "NONE"], ["DODGE", "DODGE", "DODGE", "PARRY"]]
const ACTIONS: Array = ["sk_karma_body", ""]

var fsm: BattleFSM
var _save: bool = true


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]
	_save = not args.has("movie")
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://veyrath_s6_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 6)
	em.set("node_index", 3); em.set("contract_prompted_for_node", 3); em.set("battles_cleared", 2)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var bus: Node = root.get_node("EventBus")
	bus.connect("enemy_telegraph_cue", func(cp: bool, tti: int) -> void:
		print("  cue hit ", fsm.hit_index, " at ", fsm._state_elapsed_ms, " ms (impact in ", tti, ") parryable ", cp))
	bus.connect("enemy_passive", func(kind: String, v: int) -> void: print("  passive ", kind, " ", v, " ", _st()))
	bus.connect("defense_resolved", func(r: String, d: int) -> void: print("  defense ", r, " dmg ", d, " hit ", fsm.hit_index, " at ", fsm._state_elapsed_ms))
	var atk: Dictionary = {}
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == ATTACK: atk = a as Dictionary
	var f: int = 0
	for turn: int in range(PLANS.size()):
		var g: int = 0
		while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 900:
			await process_frame
			if turn > 0: _snap(out, f); f += 1
			g += 1
		fsm.active_attack = fsm.moves.shaped(fsm, atk.duplicate(true))
		for i: int in range(12): await process_frame; _snap(out, f); f += 1
		var act: String = str(ACTIONS[turn])
		if act.is_empty():
			print("turn ", turn, " skip ", fsm.skip_turn(), " hp ", fsm.player_hp, " ", _st())
		else:
			fsm.player_ap = fsm.player_max_ap
			var ids: Array = fsm.hero_data.get("skillIds", []) as Array
			if not ids.has(act): ids.append(act)
			print("turn ", turn, " cast ", act, " ", fsm.submit_player_action(act), " hp ", fsm.player_hp, " ", _st())
		var tapped: Dictionary = {}
		var started: bool = false
		var hp: int = fsm.player_hp
		var t0: int = -1
		while f < 900:
			await process_frame
			_snap(out, f); f += 1
			var st: int = fsm.current_state
			if st == BattleFSM.State.ENEMY_TELEGRAPH and not started: started = true; t0 = f; print("  telegraph at f ", f)
			if started and st == BattleFSM.State.PLAYER_DECISION: break
			if fsm.player_hp != hp: print("  hp at f ", f, " dmg ", hp - fsm.player_hp, " ", _st()); hp = fsm.player_hp
			if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
			var hits: Array = fsm.active_attack.get("hits", [])
			var i: int = fsm.hit_index
			if i >= hits.size() or tapped.has(i): continue
			if fsm._state_elapsed_ms >= int((hits[i] as Dictionary).get("impactTimeMs", 0)) - 20:
				tapped[i] = true
				var want: String = str((PLANS[turn] as Array)[i])
				print("  hit ", i, " ", want, " at f ", f, " (", f - t0, " since telegraph)", (" -> " + str(fsm.submit_defense_tap(want).get("result"))) if want != "NONE" else "")
	for k: int in range(24): await process_frame; _snap(out, f); f += 1
	print("frames ", f, " hp ", fsm.player_hp, "/", fsm.player_max_hp, " ", _st())
	print("DONE")
	quit()


func _st() -> String:
	var k: KarmaCombat = fsm.karma
	return "miasma %d body %d realm %d shield %d buffs %d" % [EnemyPassives.miasma_stacks(fsm._statuses["player"]), k.body_turns if k else -1,
			k.realm_turns if k else -1, k.shield if k else -1, fsm._buffs.size()]


func _snap(out: String, f: int) -> void:
	if not _save: return
	var img: Image = root.get_viewport().get_texture().get_image().get_region(Rect2i(0, 470, 1080, 790))
	img.save_jpg(out + "/f_%03d.jpg" % f, 0.92)   # full size, for the key frames
	img.resize(540, 395, Image.INTERPOLATE_BILINEAR)
	img.save_png(out + "/h_%03d.png" % f)   # clean half size, for the GIF
