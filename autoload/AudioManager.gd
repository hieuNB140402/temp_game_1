extends Node
## Pooled Dark Fantasy SFX & seamless looping BGM manager driven by EventBus.

const SFX_NAMES: Array[String] = [
	"sfx_cue_parryable", "sfx_cue_unblockable", "sfx_parry_clang",
	"sfx_dodge_whoosh", "sfx_guard_break", "sfx_hit_light",
	"sfx_hit_heavy", "sfx_counter_slash", "sfx_qte_perfect",
	"sfx_ui_click", "sfx_victory", "sfx_defeat",
]
const BGM_NAMES: Array[String] = ["bgm_home", "bgm_battle", "bgm_boss"]
const PARRY_SFX_DIR: String = "res://assets/audio/sfx/parry/"
const AUDIO_EXTS: Array[String] = [".wav", ".ogg", ".mp3"]
const SFX_POOL_SIZE: int = 6

var _sfx_streams: Dictionary = {}
var _parry_streams: Array[AudioStream] = []
var _bgm_streams: Dictionary = {}
var _sfx_pool: Array[AudioStreamPlayer] = []
var _bgm_player: AudioStreamPlayer
var _pool_idx: int = 0
var _last_parry_idx: int = -1
var _current_bgm: String = ""
var _break_sfx_armed: bool = true
var muted: bool = false


func _ready() -> void:
	_setup_players()
	_preload_audio()
	_connect_bus()
	play_bgm("bgm_home")


func _setup_players() -> void:
	_bgm_player = AudioStreamPlayer.new()
	_bgm_player.volume_db = -6.0
	_bgm_player.finished.connect(_on_bgm_finished)
	add_child(_bgm_player)
	for _i: int in range(SFX_POOL_SIZE):
		var p := AudioStreamPlayer.new()
		add_child(p)
		_sfx_pool.append(p)


func _preload_audio() -> void:
	for sname: String in SFX_NAMES:
		var path: String = "res://assets/audio/sfx/%s.wav" % sname
		if ResourceLoader.exists(path):
			_sfx_streams[sname] = load(path)
	_preload_parry_sfx()
	for bname: String in BGM_NAMES:
		var path: String = "res://assets/audio/bgm/%s.wav" % bname
		if ResourceLoader.exists(path):
			var stream: AudioStream = load(path)
			if stream is AudioStreamWAV:
				var wav: AudioStreamWAV = stream as AudioStreamWAV
				wav.loop_mode = AudioStreamWAV.LOOP_FORWARD
			_bgm_streams[bname] = stream


func _preload_parry_sfx() -> void:
	_parry_streams.clear()
	var dir: DirAccess = DirAccess.open(PARRY_SFX_DIR)
	if dir == null:
		return
	var seen: Dictionary = {}
	var files: PackedStringArray = dir.get_files()
	files.sort()
	for raw_name: String in files:
		var clean_name: String = raw_name.trim_suffix(".remap").trim_suffix(".import")
		var ext: String = "." + clean_name.get_extension().to_lower()
		if not AUDIO_EXTS.has(ext) or seen.has(clean_name):
			continue
		seen[clean_name] = true
		var full_path: String = PARRY_SFX_DIR + clean_name
		if ResourceLoader.exists(full_path):
			var stream: AudioStream = load(full_path) as AudioStream
			if stream != null:
				_parry_streams.append(stream)


func _connect_bus() -> void:
	var bus: Node = get_tree().root.get_node_or_null("EventBus")
	if bus == null:
		return
	bus.connect("enemy_telegraph_cue", _on_telegraph_cue)
	bus.connect("enemy_feint_cue", func(_ms: int) -> void: play_sfx("sfx_dodge_whoosh"))
	bus.connect("defense_resolved", _on_defense_resolved)
	bus.connect("enemy_break_changed", _on_enemy_break_changed)
	bus.connect("counterattack_triggered", func() -> void: play_sfx("sfx_counter_slash"))
	bus.connect("player_action_impact", _on_player_action_impact)
	bus.connect("battle_state_changed", _on_battle_state_changed)


func play_sfx(sfx_name: String) -> void:
	if sfx_name == "sfx_parry_clang" and not _parry_streams.is_empty():
		play_random_parry_sfx()
		return
	if muted or not _sfx_streams.has(sfx_name) or _sfx_pool.is_empty():
		return
	_play_stream(_sfx_streams[sfx_name] as AudioStream)


func play_random_parry_sfx() -> void:
	if muted or _sfx_pool.is_empty():
		return
	if _parry_streams.is_empty():
		if _sfx_streams.has("sfx_parry_clang"):
			_play_stream(_sfx_streams["sfx_parry_clang"] as AudioStream)
		return
	var count: int = _parry_streams.size()
	var idx: int = randi() % count
	if count > 1 and idx == _last_parry_idx:
		idx = (idx + 1 + randi() % (count - 1)) % count
	_last_parry_idx = idx
	_play_stream(_parry_streams[idx])


func _play_stream(stream: AudioStream) -> void:
	if stream == null:
		return
	var player: AudioStreamPlayer = _sfx_pool[_pool_idx]
	_pool_idx = (_pool_idx + 1) % _sfx_pool.size()
	player.stream = stream
	player.play()


func play_bgm(bgm_name: String) -> void:
	if _current_bgm == bgm_name and _bgm_player.playing:
		return
	_current_bgm = bgm_name
	if muted or not _bgm_streams.has(bgm_name):
		return
	_bgm_player.stream = _bgm_streams[bgm_name]
	_bgm_player.play()


func set_muted(value: bool) -> void:
	muted = value
	if muted:
		_bgm_player.stop()
	elif not _current_bgm.is_empty():
		play_bgm(_current_bgm)


func _on_bgm_finished() -> void:
	if not muted and not _current_bgm.is_empty():
		_bgm_player.play()


func _on_telegraph_cue(can_parry: bool, _time_to_impact_ms: int) -> void:
	play_sfx("sfx_cue_parryable" if can_parry else "sfx_cue_unblockable")


func _on_defense_resolved(result: String, _damage_taken: int) -> void:
	if result == "PARRY" or result == "PERFECT_PARRY":
		play_random_parry_sfx()
		if result == "PERFECT_PARRY":
			play_sfx("sfx_qte_perfect")
	elif result == "DODGE" or result == "PERFECT_DODGE":
		play_sfx("sfx_dodge_whoosh")
	elif result == "HIT":
		play_sfx("sfx_hit_light")


func _on_enemy_break_changed(current_break: int, max_break: int) -> void:
	if max_break > 0 and current_break >= max_break and _break_sfx_armed:
		_break_sfx_armed = false
		play_sfx("sfx_guard_break")
	elif current_break < max_break:
		_break_sfx_armed = true


func _on_player_action_impact(_skill_name: String, _damage_dealt: int, is_crit: bool) -> void:
	play_sfx("sfx_hit_heavy" if is_crit else "sfx_hit_light")


func _on_battle_state_changed(new_state: int) -> void:
	if new_state == BattleFSM.State.BATTLE_INIT:
		var prog: Dictionary = SaveManager.data.get("progression", {})
		var st: int = int(prog.get("selectedStage", 1))
		var stage_info: Dictionary = DataManager.get_stage(int(prog.get("selectedChapter", 1)), st)
		play_bgm("bgm_boss" if bool(stage_info.get("isBoss", false)) else "bgm_battle")
	elif new_state == BattleFSM.State.BATTLE_VICTORY:
		play_sfx("sfx_victory")
	elif new_state == BattleFSM.State.BATTLE_DEFEAT:
		play_sfx("sfx_defeat")
