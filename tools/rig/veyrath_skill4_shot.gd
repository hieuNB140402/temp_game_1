extends SceneTree
## Demo capture (copy only): chapter 1-6 ELITE node with Veyrath, who uses Nhãn Hồn Phệ Mệnh every turn. The hero opens with a basic
## attack; turn 1: every hit lands (Heal Block, Weaken, the chain binds, the burst, Soul Drain). The hero's basic attack again, weakened. Turn 2: the hero
## perfect-parries beam 1, dodges beam 2 and perfect-dodges the chain: the combo breaks, the burst never comes.
## godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s <this> -- <out dir> [all]   (all: every frame, else every 2nd; cropped to
## the arena, y 470 to 1260; "movie" as the 2nd arg saves nothing, for --write-movie)

const PLANS: Array = [["NONE", "NONE", "NONE", "NONE"], ["PERFECT_PARRY", "DODGE", "PERFECT_DODGE", "NONE"]]
const LEAD: Dictionary = {"PERFECT_PARRY": 20, "PARRY": 90, "PERFECT_DODGE": 20, "DODGE": 150}
var out: String = ""
var every: int = 2
var save: bool = true


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	if args.size() > 1: every = 1 if args[1] == "all" else 2
	save = not (args.size() > 1 and args[1] == "movie")
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://veyrath_s4_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 6)
	em.set("node_index", 3); em.set("contract_prompted_for_node", 3); em.set("battles_cleared", 2)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var attack: Dictionary = {}
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == "atk_veyrath_souleye": attack = a as Dictionary
	root.get_node("EventBus").connect("enemy_passive", func(k: String, v: int) -> void: print("  passive ", k, " ", v, " at f ", _f))
	for turn: int in range(PLANS.size()):
		var g: int = 0
		while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 900:
			await process_frame
			if turn > 0: _snap()
			g += 1
		for i: int in range(10): await process_frame; _snap()
		fsm.active_attack = fsm.moves.shaped(fsm, attack)
		if true:   # the hero strikes first each turn: Veyrath has HP to drain back, and the second strike shows Weaken
			var hp_e: int = fsm.enemy_hp
			print("turn ", turn, " basic attack ", fsm.submit_player_action(str(fsm.hero_data["basicAttackId"])), " hp ", fsm.player_hp, " enemy ", fsm.enemy_hp)
			var w: int = 0
			while (fsm.current_state == BattleFSM.State.PLAYER_ACTION or fsm.current_state == BattleFSM.State.PLAYER_DECISION) and w < 200:
				await process_frame; _snap(); w += 1
			print("  the weakened basic attack dealt ", hp_e - fsm.enemy_hp)
		var tapped: Dictionary = {}
		var started: bool = false
		var hp: int = fsm.player_hp
		var ehp: int = fsm.enemy_hp
		while _f < 2000:
			await process_frame
			_snap()
			var st: int = fsm.current_state
			if st == BattleFSM.State.ENEMY_TELEGRAPH: started = true
			if started and st == BattleFSM.State.PLAYER_DECISION: break
			if fsm.player_hp != hp: print("  hit at f ", _f, " dmg ", hp - fsm.player_hp, " statuses ", fsm._statuses["player"]); hp = fsm.player_hp
			if fsm.enemy_hp != ehp: print("  enemy hp ", ehp, " -> ", fsm.enemy_hp, " at f ", _f); ehp = fsm.enemy_hp
			if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
			var hits: Array = fsm.active_attack.get("hits", [])
			var i: int = fsm.hit_index
			if i >= hits.size() or tapped.has(i): continue
			var want: String = str((PLANS[turn] as Array)[i])
			if fsm._state_elapsed_ms >= int((hits[i] as Dictionary).get("impactTimeMs", 0)) - int(LEAD.get(want, 0)):
				tapped[i] = true
				print("  hit ", i, " ", want, " at f ", _f, (" -> " + str(fsm.submit_defense_tap("PARRY" if want.contains("PARRY") else "DODGE").get("result"))) if want != "NONE" else "")
	for k: int in range(24): await process_frame; _snap()
	print("frames ", _f, " hp ", fsm.player_hp, "/", fsm.player_max_hp, " enemy ", fsm.enemy_hp, "/", fsm.enemy_max_hp, " statuses ", fsm._statuses["player"])
	print("DONE")
	quit()


var _f: int = 0


func _snap() -> void:
	_f += 1
	if not save or _f % every != 0: return
	var img: Image = root.get_viewport().get_texture().get_image()
	if img.get_height() >= 1920: img = img.get_region(Rect2i(0, 470, 1080, 790))
	img.save_png(out + "/f_%04d.png" % _f)
