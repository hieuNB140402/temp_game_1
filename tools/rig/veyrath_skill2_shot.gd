extends SceneTree
## Demo capture (copy only): chapter 1-6 ELITE node with Veyrath. The hero skips two turns; Veyrath answers each with Tử Trảo & Vĩ Gai
## (forced): the first time all three hits land (Bleed, Daze, the Bleed burst and Armor Break), the second the hero parries the claw
## and the tail lash and dodges the slam, the third the claw lands again under Armor Break (+15%: the log only, no frames saved).
## Saves the battle band of each frame (y 470..1260) of the first two turns unless "nosnap" (the movie run).
## godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s <this> -- <out dir> [nosnap]

const PLANS: Array = [["NONE", "NONE", "NONE"], ["PARRY", "PARRY", "DODGE"], ["NONE", "PARRY", "DODGE"]]
const ATTACK: String = "atk_veyrath_rend"

var snap: bool = true
var _keep: bool = true   # frames are saved for the first two turns only


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]
	snap = not args.has("nosnap")
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://veyrath_s2_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 6)
	em.set("node_index", 3); em.set("contract_prompted_for_node", 3); em.set("battles_cleared", 2)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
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
		for i: int in range(40): await process_frame; _snap(out, f); f += 1   # the hero's turn: Daze and Armor Break read
		if turn == 2: _keep = false
		fsm.moves.pending = {}
		fsm.active_attack = fsm.moves.shaped(fsm, atk)
		print("turn ", turn, " ap ", fsm.player_ap, " hp ", fsm.player_hp, " ", _st(fsm), " skip ", fsm.skip_turn())
		var tapped: Dictionary = {}
		var started: bool = false
		var hp: int = fsm.player_hp
		var ap: int = fsm.player_ap
		while f < 900:
			await process_frame
			_snap(out, f); f += 1
			var st: int = fsm.current_state
			if st == BattleFSM.State.ENEMY_TELEGRAPH: started = true
			if fsm.player_hp != hp: print("  hp -", hp - fsm.player_hp, " at f ", f, " (", fsm._state_elapsed_ms, " ms) ", _st(fsm)); hp = fsm.player_hp
			if fsm.player_ap != ap: print("  ap ", ap, " -> ", fsm.player_ap, " at f ", f, " ", _st(fsm)); ap = fsm.player_ap
			if started and st == BattleFSM.State.PLAYER_DECISION: break
			if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
			var hits: Array = fsm.active_attack.get("hits", [])
			var i: int = fsm.hit_index
			if i >= hits.size() or tapped.has(i): continue
			if fsm._state_elapsed_ms >= int((hits[i] as Dictionary).get("impactTimeMs", 0)) - 20:
				tapped[i] = true
				var want: String = str((PLANS[turn] as Array)[i])
				print("  hit ", i, " ", want, " at f ", f, (" -> " + str(fsm.submit_defense_tap(want).get("result"))) if want != "NONE" else "")
		print("  turn ", turn, " done: ap ", fsm.player_ap, " hp ", fsm.player_hp, " ", _st(fsm))
		if turn == 0 or turn == 2: _armor_check(fsm, atk)
	for k: int in range(30): await process_frame; _snap(out, f); f += 1
	print("frames ", f, " hp ", fsm.player_hp, "/", fsm.player_max_hp, " ap ", fsm.player_ap, " ", _st(fsm))
	print("DONE")
	quit()


## The hero's statuses, short.
func _st(fsm: BattleFSM) -> String:
	var parts: Array[String] = []
	for s: Variant in fsm._statuses["player"]:
		var d: Dictionary = s as Dictionary
		parts.append("%s%s d%d%s" % [d.get("type", "?"), ("/" + str(d["src"])) if d.has("src") else "", int(d.get("duration", 0)),
				(" dpt%d" % int(d["damagePerTurn"])) if int(d.get("damagePerTurn", 0)) > 0 else ""])
	return "[" + ", ".join(parts) + "]"


## What Armor Break does to each hit of the move right now (the enemy's real attack scale): its damage without and with it.
func _armor_check(fsm: BattleFSM, atk: Dictionary) -> void:
	var scale: float = fsm.enemy_atk_scale * fsm.affixes.atk_mult
	var parts: Array[String] = []
	for h: Variant in atk["hits"]:
		var hit: Dictionary = h as Dictionary
		var plain: int = int(CombatFormula.resolve_enemy_hit(fsm.enemy_data, hit, fsm.player_stats, 1000, scale)["damage"])
		var shaped: Dictionary = fsm.passives.shape_hit(fsm, hit)
		var now: int = int(CombatFormula.resolve_enemy_hit(fsm.enemy_data, shaped, fsm.player_stats, 1000, scale)["damage"])
		parts.append("%s %.2fx %d -> %d" % [str(hit.get("clip", "")), float(shaped.get("damageMultiplier", 1.0)), plain, now])
	print("  armor check (", _st(fsm), ", def ", fsm.player_stats["defense"], "): ", ", ".join(parts))


func _snap(out: String, f: int) -> void:
	if not snap or not _keep: return
	var img: Image = root.get_viewport().get_texture().get_image()
	img.get_region(Rect2i(0, 470, 1080, 790)).save_png(out + "/f_%03d.png" % f)
