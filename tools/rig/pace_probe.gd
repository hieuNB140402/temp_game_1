extends "res://tools/rig/battle_read_shot.gd"
## The seconds of one round, part by part: the hero's skill, the red plate, the wind-up, the gaps between blows, the way home, the gold plate.
##   HERO=<id> FOE=<id> SKILL=<n: which skill, 0 the basic attack> [HALF=1: under half life]  -- <out dir> <group>
const NAMES: Array[String] = ["INIT", "TURN_START", "DECISION", "HERO", "WINDUP", "BLOWS", "COUNTER", "POST", "REVIVE", "WIN", "LOSE"]
var t: float = 0.0
var log_: Array = []

func _groups() -> Array[String]: return ["pace"]

func g_pace() -> void:
	var hud: BattleHUD = await _fight(OS.get_environment("HERO") if OS.has_environment("HERO") else "hero_aldric_veyr", OS.get_environment("FOE"))
	var f: BattleFSM = hud.fsm
	f.player_max_hp = 99999; f.player_hp = 99999; f.enemy_max_hp = 99999; f.enemy_hp = 99999
	var bus: Node = root.get_node("EventBus")
	bus.connect("battle_state_changed", func(s: int) -> void: log_.append([t, NAMES[s]]))
	bus.connect("defense_resolved", func(r: String, _d: int) -> void: log_.append([t, "blow " + r]))
	if OS.has_environment("HALF"): f.enemy_phase = 2; f.active_attack = f.moves.next(f)
	for a: Dictionary in f.enemy_data["attacks"]:
		if a.has("opener") or a.has("reactTo") or int(a.get("phase", f.enemy_phase)) > f.enemy_phase or int(a.get("maxPhase", 9)) < f.enemy_phase: continue
		await _ready_for(hud)
		f.moves.pending = {}
		f.active_attack = f.moves.shaped(f, a.duplicate(true))
		f.player_ap = 9; f.enemy_break = 0
		var ids: Array = hud._skill_btn_map.keys()
		log_.clear(); var t0: float = t
		f.submit_player_action(str(ids[int(OS.get_environment("SKILL")) % ids.size()]))
		var home: float = -1.0; var struck: bool = false
		var prev: float = t
		await _tick()
		while t - t0 < 25.0 and not (struck and f.current_state == BattleFSM.State.PLAYER_DECISION and not _plate(hud)):
			if f.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: struck = true; home = -1.0
			elif struck and home < 0.0 and hud.enemy_actor.position.distance_to(hud.enemy_actor._home_pos) < 3.0: home = t
			await _tick()
		var s: String = ""
		for e: Array in log_: s += "%s %.2f | " % [e[1], float(e[0]) - t0]
		print("PACE %s %s: %shome %.2f | round %.2f" % [OS.get_environment("FOE"), str(a["id"]).trim_prefix("atk_"), s, home - t0, t - t0])

func _plate(hud: BattleHUD) -> bool:
	for n: Node in hud.find_children("*", "Control", true, false):
		if n is TurnPlate: return bool(n.get("_on"))
	return false

func _ready_for(hud: BattleHUD) -> void:
	while hud.fsm.current_state != BattleFSM.State.PLAYER_DECISION or _plate(hud): await _tick()
	for i: int in 20: await _tick()

func _tick() -> void:
	await process_frame
	t += 1.0 / 60.0
