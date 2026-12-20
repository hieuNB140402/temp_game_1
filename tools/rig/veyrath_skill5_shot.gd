extends SceneTree
## Demo capture (copy only): chapter 1-6 ELITE node with Veyrath, Loạn Trảm Oan Hồn forced on each of his turns.
##   turn 1: the hero carries 2 Tử Khí (so Xé Giáp shows), skips; all five hits land, Lá Chắn Hồn Cốt rises from them.
##   then the hero's basic attack strikes the shield (ABSORBED).
##   turn 2: the hero parries hits 1 to 4 and dodges the leap (dodge only): no hit lands, the counter strikes what is left of the old
##   shield, and the new one is 0.
## Frames: the crop (0, 470, 1080, 1260) of every 2nd tick. godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s <this> -- <out dir>
## A movie run: -- <out dir> nosnap (with --write-movie and no --resolution).

const PLANS: Array = [["NONE", "NONE", "NONE", "NONE", "NONE"], ["PARRY", "PARRY", "PARRY", "PARRY", "DODGE"]]
const ATTACK: String = "atk_veyrath_frenzy"

var fsm: BattleFSM
var snap: bool = true
var out: String = ""
var f: int = 0


func _attack() -> Dictionary:
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == ATTACK: return (a as Dictionary).duplicate(true)
	return {}


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	snap = not args.has("nosnap")
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://veyrath_s5_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 6)
	em.set("node_index", 3); em.set("contract_prompted_for_node", 3); em.set("battles_cleared", 2)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var bus: Node = root.get_node("EventBus")
	bus.connect("enemy_passive", func(kind: String, v: int) -> void: print("  passive ", kind, " ", v, " at f ", f))
	for turn: int in range(PLANS.size()):
		await _until(BattleFSM.State.PLAYER_DECISION)
		fsm.active_attack = fsm.moves.shaped(fsm, _attack())
		bus.emit_signal("enemy_intent_updated", str(fsm.active_attack.get("intentIcon", "SLASH")), (fsm.active_attack.get("hits", []) as Array).size())
		if turn == 0:
			(fsm._statuses["player"] as Array).append({"type": "MIASMA", "stacks": 2, "damagePerTurn": 0, "duration": 5})
			bus.emit_signal("enemy_passive", "miasma", 2)
			for i: int in range(16): await _tick()
			print("turn 0 skip ", fsm.skip_turn(), " hp ", fsm.player_hp, " stacks ", EnemyPassives.miasma_stacks(fsm._statuses["player"]))
		else:
			for i: int in range(30): await _tick()   # the shield rises and reads before the hero strikes it
			var basic: String = str(fsm.hero_data.get("basicAttackId", ""))
			var ehp: int = fsm.enemy_hp
			print("hero basic ", fsm.submit_player_action(basic), " shield ", VeyrathFrenzy.shield(fsm))
			while fsm.current_state != BattleFSM.State.ENEMY_TELEGRAPH and f < 2000: await _tick()
			print("  after the hero's hit: enemy hp ", ehp, " -> ", fsm.enemy_hp, " shield ", VeyrathFrenzy.shield(fsm), " turns ", VeyrathFrenzy.shield_turns(fsm))
		await _enemy_turn(turn)
	for k: int in range(50): await _tick()
	print("frames ", f, " hp ", fsm.player_hp, "/", fsm.player_max_hp, " enemy ", fsm.enemy_hp, " shield ", VeyrathFrenzy.shield(fsm))
	print("DONE")
	quit()


func _enemy_turn(turn: int) -> void:
	var tapped: Dictionary = {}
	var started: bool = false
	var hp: int = fsm.player_hp
	var ehp: int = fsm.enemy_hp
	while f < 2000:
		await _tick()
		var st: int = fsm.current_state
		if st == BattleFSM.State.ENEMY_TELEGRAPH and not started:
			started = true
			print("turn ", turn, " telegraph ", fsm.active_attack.get("id"), " at f ", f, " break ", fsm.enemy_break, "/", fsm.enemy_max_break)
			if turn > 0:   # demo only: four perfect parries would stagger him before the leap (128 of his 140 Break), so it starts empty
				fsm.enemy_break = 0
				root.get_node("EventBus").emit_signal("enemy_break_changed", 0, fsm.enemy_max_break)
		if started and st == BattleFSM.State.PLAYER_DECISION: break
		if fsm.player_hp != hp: print("  hero hit at f ", f, " dmg ", hp - fsm.player_hp, " (hit ", fsm.hit_index, ")"); hp = fsm.player_hp
		if fsm.enemy_hp != ehp: print("  enemy hp ", ehp, " -> ", fsm.enemy_hp, " at f ", f, " shield ", VeyrathFrenzy.shield(fsm)); ehp = fsm.enemy_hp
		if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
		var hits: Array = fsm.active_attack.get("hits", [])
		var i: int = fsm.hit_index
		if i >= hits.size() or tapped.has(i): continue
		if fsm._state_elapsed_ms >= int((hits[i] as Dictionary).get("impactTimeMs", 0)) - 20:
			tapped[i] = true
			var want: String = str((PLANS[turn] as Array)[i])
			print("  hit ", i + 1, " ", want, " at f ", f, (" -> " + str(fsm.submit_defense_tap(want).get("result"))) if want != "NONE" else "")
	print("  end of turn ", turn, ": shield ", VeyrathFrenzy.shield(fsm), " turns ", VeyrathFrenzy.shield_turns(fsm), " hero hp ", fsm.player_hp)


func _until(state: int) -> void:
	var g: int = 0
	while fsm.current_state != state and g < 900:
		await _tick()
		g += 1


func _tick() -> void:
	await process_frame
	if snap and f % 2 == 0:   # the GIF takes every 2nd frame
		root.get_viewport().get_texture().get_image().get_region(Rect2i(0, 470, 1080, 790)).save_png(out + "/f_%04d.png" % f)
	f += 1
