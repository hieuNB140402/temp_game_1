extends SceneTree
## Demo capture (copy only): chapter 1-6 ELITE node with Veyrath, who answers both hero turns with Vũ Dực Hắc Phong.
## Turn 1: the hero casts Bất Diệt Hỏa Thân (a buff), then every hit lands: the gusts blind him (Mù Mờ), the dive tears the buff off.
## Turn 2: the hero skips; Veyrath's cues come late and colourless (blinded), the hero still dodges both gusts and parries the dive by timing.
## One frame per tick, the arena only (0, 470, 1080 x 790), as JPG. godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s <this> -- <out dir> [movie]
## "movie": no frames saved (run with --write-movie instead).

const ATTACK: String = "atk_veyrath_gale"
const PLANS: Array = [["NONE", "NONE", "NONE"], ["DODGE", "DODGE", "PARRY"]]
const ACTIONS: Array = ["sk_karma_body", ""]

var fsm: BattleFSM
var _t0: int = 0
var _save: bool = true


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]
	_save = not args.has("movie")
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://veyrath_s3_tmp.dat"; sm.reset_save()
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
		print("  cue hit ", fsm.hit_index, " at ", fsm._state_elapsed_ms, " ms (impact in ", tti, ") parryable ", cp, " blind ", fsm.mech.blind, " colourless ", fsm.mech.hides_cue_type()))
	bus.connect("enemy_passive", func(kind: String, v: int) -> void: print("  passive ", kind, " ", v, " statuses ", _st()))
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
			print("turn ", turn, " skip ", fsm.skip_turn(), " hp ", fsm.player_hp, " statuses ", _st())
		else:
			fsm.player_ap = fsm.player_max_ap
			var ids: Array = fsm.hero_data.get("skillIds", []) as Array
			if not ids.has(act): ids.append(act)
			print("turn ", turn, " cast ", act, " ", fsm.submit_player_action(act), " hp ", fsm.player_hp)
		var tapped: Dictionary = {}
		var started: bool = false
		var hp: int = fsm.player_hp
		while f < 900:
			await process_frame
			_snap(out, f); f += 1
			var st: int = fsm.current_state
			if st == BattleFSM.State.ENEMY_TELEGRAPH and not started:
				started = true
				print(" enemy turn ", turn, " at f ", f, " buffs ", _buffs(), " blind ", fsm.mech.blind)
			if started and st == BattleFSM.State.PLAYER_DECISION: break
			if fsm.player_hp != hp: print("  hit at f ", f, " dmg ", hp - fsm.player_hp, " hp ", fsm.player_hp, " buffs ", _buffs()); hp = fsm.player_hp
			if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
			var hits: Array = fsm.active_attack.get("hits", [])
			var i: int = fsm.hit_index
			if i >= hits.size() or tapped.has(i): continue
			if fsm._state_elapsed_ms >= int((hits[i] as Dictionary).get("impactTimeMs", 0)) - 20:
				tapped[i] = true
				var want: String = str((PLANS[turn] as Array)[i])
				print("  hit ", i, " ", want, " at f ", f, (" -> " + str(fsm.submit_defense_tap(want).get("result"))) if want != "NONE" else " (lands)")
		print(" turn ", turn, " over at f ", f, " hp ", fsm.player_hp, " statuses ", _st(), " buffs ", _buffs(), " blind ", fsm.mech.blind)
	for k: int in range(24): await process_frame; _snap(out, f); f += 1
	print("frames ", f, " hp ", fsm.player_hp, "/", fsm.player_max_hp, " statuses ", _st(), " blind ", fsm.mech.blind)
	print("DONE")
	quit()


func _st() -> String:
	var out: Array[String] = []
	for s: Variant in fsm._statuses["player"]: out.append("%s(%d)" % [str((s as Dictionary).get("type", "?")), int((s as Dictionary).get("duration", 0))])
	return ",".join(out)


func _buffs() -> String:
	var k: Dictionary = fsm.karma.snapshot() if fsm.karma != null else {}
	return "body %d shield %d realm %d self %d stance %s" % [int(k.get("body_turns", 0)), int(k.get("shield", 0)), int(k.get("realm_turns", 0)), fsm._buffs.size(), str(k.get("stance_name", ""))]


func _snap(out: String, f: int) -> void:
	if not _save: return
	root.get_viewport().get_texture().get_image().get_region(Rect2i(0, 470, 1080, 790)).save_jpg(out + "/f_%03d.jpg" % f, 0.92)
