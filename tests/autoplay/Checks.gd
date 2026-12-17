extends RefCounted
## Invariants and progress checks for the autoplay bot: HP / AP / stacks in range, the HUD showing the FSM's values,
## no fight or dialog stuck without progress, and node counts not growing run after run.

var bot: RefCounted
var violations: Dictionary = {}   # key -> {"count", "first_t", "info"}
var _sig: String = ""
var _since: float = 0.0
var _hud_lag: float = 0.0
var _cam_lag: float = 0.0
var node_marks: Array[int] = []


func _init(p_bot: RefCounted) -> void:
	bot = p_bot


func bad(key: String, info: String) -> void:
	if violations.has(key):
		violations[key]["count"] = int(violations[key]["count"]) + 1
	else:
		violations[key] = {"count": 1, "first_t": float(bot.get("t")), "info": info}


func tick(sc: Node, fsm: BattleFSM, hud: Node, blocker: Control, dt: float) -> void:
	var sig: String = str(sc.name)
	if sc.name == &"BattleScene" and fsm != null:
		_battle(fsm, hud, dt)
		sig += "|%d|%d|%d|%d|%d|%d" % [fsm.current_state, fsm.wave_index, fsm.hit_index, fsm.player_hp, fsm.enemy_hp, fsm.player_ap]
	if blocker != null and blocker.is_inside_tree():
		sig += "|modal:" + str(blocker.get_path())
	if sc.name == &"MainHome" and not is_equal_approx(Engine.time_scale, 1.0):
		bad("time_scale_on_home", "Engine.time_scale %.3f on the Home screen" % Engine.time_scale)
	if sig != _sig:
		_sig = sig
		_since = 0.0
	else:
		_since += dt
		if _since > 25.0 and sc.name == &"BattleScene":
			var mb: Array = bot.call("_buttons", sc, blocker)
			bad("stuck:" + sig.get_slice("|", 0) + ":" + (str(BattleFSM.State.keys()[fsm.current_state]) if fsm != null else "?") + (":modal" if blocker != null else ""),
				"no progress for 25 s; sig=%s; buttons=%s" % [sig, str(mb.map(func(b: Button) -> String: return str(bot.call("label_of", b))))])
			_since = 0.0
			sc.get_tree().change_scene_to_file("res://scenes/home/MainHome.tscn")   # recover and go on


func _battle(fsm: BattleFSM, hud: Node, dt: float) -> void:
	if fsm.current_state == BattleFSM.State.BATTLE_INIT:
		return
	if fsm.player_hp < 0 or fsm.player_hp > fsm.player_max_hp:
		bad("hp_range", "player_hp %d / %d in %s" % [fsm.player_hp, fsm.player_max_hp, BattleFSM.State.keys()[fsm.current_state]])
	if fsm.player_ap < 0 or fsm.player_ap > fsm.player_max_ap:
		bad("ap_range", "player_ap %d / %d" % [fsm.player_ap, fsm.player_max_ap])
	if fsm.enemy_hp < 0 or fsm.enemy_hp > fsm.enemy_max_hp:
		bad("enemy_hp_range", "enemy_hp %d / %d" % [fsm.enemy_hp, fsm.enemy_max_hp])
	if fsm.karma != null and (fsm.karma.stacks < 0 or fsm.karma.stacks > 9):
		bad("karma_stacks", "stacks %d" % fsm.karma.stacks)
	if fsm.player_hp <= 0 and fsm.current_state in [BattleFSM.State.PLAYER_DECISION, BattleFSM.State.PLAYER_ACTION]:
		bad("dead_player_acting", "player_hp %d in %s" % [fsm.player_hp, BattleFSM.State.keys()[fsm.current_state]])
	if fsm.enemy_hp <= 0 and fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]:
		bad("dead_enemy_attacking", "enemy_hp %d in %s" % [fsm.enemy_hp, BattleFSM.State.keys()[fsm.current_state]])
	var cam: Camera2D = fsm.get_parent().get_node_or_null("Camera2D") as Camera2D
	if cam != null and cam.has_meta(&"home"):
		var off: bool = cam.position.distance_to(cam.get_meta(&"home") as Vector2) > 1.0 or not cam.zoom.is_equal_approx(Vector2.ONE)
		_cam_lag = _cam_lag + dt if (off and is_equal_approx(Engine.time_scale, 1.0)) else 0.0
		if _cam_lag > 2.5:
			bad("camera_not_home", "camera at %s zoom %s, layout home %s" % [str(cam.position), str(cam.zoom), str(cam.get_meta(&"home"))])
			_cam_lag = 0.0
	if hud == null:
		return
	var bar: ProgressBar = hud.get("hero_hp_bar") as ProgressBar
	var ap_lbl: Label = hud.get("ap_lbl") as Label
	var mismatch: bool = bar != null and (absf(bar.max_value - float(fsm.player_max_hp)) > 0.5 or absf(bar.value - float(fsm.player_hp)) > 0.5)
	if ap_lbl != null and not ap_lbl.text.contains(str(fsm.player_ap)):
		mismatch = true
	var fx0: Variant = hud.get("_hero_fx")
	var animating: bool = (fx0 != null and bool(fx0.get("gaining"))) or not is_equal_approx(Engine.time_scale, 1.0)
	# a heal tween still climbing (slowed further by a hit-stop, whose tail runs on real time and so lasts many frames
	# at --fixed-fps) is not a mismatch; a bar that is settled and still wrong is
	_hud_lag = _hud_lag + dt if (mismatch and not animating) else 0.0
	if _hud_lag > 2.0:
		var fx: Variant = hud.get("_hero_fx")
		bad("hud_mismatch", "bar %.0f/%.0f, ap '%s' vs fsm hp %d/%d ap %d; state %s; gaining %s; time_scale %.2f; last hp signals %s" % [bar.value, bar.max_value, ap_lbl.text, fsm.player_hp, fsm.player_max_hp, fsm.player_ap, BattleFSM.State.keys()[fsm.current_state], str(fx.get("gaining")) if fx != null else "?", Engine.time_scale, str(bot.get("hp_log"))])
		_hud_lag = 0.0


func mark_nodes() -> void:
	node_marks.append(int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)))
