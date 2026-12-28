extends Node
## Pooled Dark Fantasy SFX, driven by EventBus; the background music is its MusicPlayer.

const SFX_NAMES: Array[String] = [
	"sfx_cue_parryable", "sfx_cue_unblockable", "sfx_parry_clang",
	"sfx_dodge_whoosh", "sfx_guard_break", "sfx_hit_light",
	"sfx_hit_heavy", "sfx_counter_slash", "sfx_qte_perfect",
	"sfx_ui_click", "sfx_victory", "sfx_defeat",
]
const PARRY_SFX_DIR: String = "res://assets/audio/sfx/parry/"
const AUDIO_EXTS: Array[String] = [".wav", ".ogg", ".mp3"]
const SFX_POOL_SIZE: int = 12   # a long character sound (up to ~1 s) must not be cut by the next effects

var _sfx_streams: Dictionary = {}
var _parry_streams: Array[AudioStream] = []
var _karma_prev: Dictionary = {}   # the last karma_changed state of this fight ({} at its start)
var _custom: Dictionary = {}   # data/audio.json `sounds`: key -> {file, volume_db, delay (s), pitch (variance)}
var _sfx_pool: Array[AudioStreamPlayer] = []
var music: MusicPlayer
var _music_key: String = ""   # the track that should play, also while muted
var _enemy_sfx: EnemySfx
var _pool_idx: int = 0
var _last_parry_idx: int = -1
var _break_sfx_armed: bool = true
var muted: bool = false
var _fight: int = 0; var held: bool = false   # one more each time a fight is left: a sound still waiting for its moment belongs to the old one; held: a critical blow holds the picture (HitNumbers), what still has to sound waits with it
var fighter: String = ""   # who fights now when he is not the chosen hero (the teaching fight is always Aldric's); "" is the chosen one
var pace := SfxPace.new()   # the fight's sounds at the speed of the fight (TutorialCoach)
var _loaded: bool = false   # the sound effects are in memory (load_sounds)
var music_volume: float = 1.0   # 0..1, SaveManager settings.musicVolume (the theme / background music)
var sfx_volume: float = 1.0     # 0..1, settings.sfxVolume (every sound effect)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS   # the music goes on, and the volume sliders are heard, while the battle is paused
	load_volumes()
	_setup_master()
	_setup_players()
	if not AssetLoad.by_splash(get_tree()): load_sounds()   # else the splash screen reads the files first
	_connect_bus()
	play_music("theme")


func _setup_players() -> void:
	music = MusicPlayer.make(DataManager.get_audio_map().get("music", {}) as Dictionary)
	add_child(music)
	music.set_volume(music_volume)
	for _i: int in range(SFX_POOL_SIZE):
		var p := AudioStreamPlayer.new()
		add_child(p)
		_sfx_pool.append(p)


## A hard limiter on the Master bus (data/audio.json "master"): when several sounds land together the mix stays under the ceiling instead of clipping.
func _setup_master() -> void:
	for i: int in range(AudioServer.get_bus_effect_count(0)):
		if AudioServer.get_bus_effect(0, i) is AudioEffectHardLimiter: return
	var cfg: Dictionary = DataManager.get_audio_map().get("master", {}) as Dictionary
	var lim := AudioEffectHardLimiter.new()
	lim.ceiling_db = float(cfg.get("limiterCeilingDb", -1.0)); lim.release = float(cfg.get("limiterReleaseSec", 0.1))
	AudioServer.add_bus_effect(0, lim)


## Every sound effect at once. The splash screen calls it when their files are read; Home and a fight call it for a game that began without one.
func load_sounds() -> void:
	if _loaded: return
	_loaded = true
	_preload_audio()


## The files load_sounds() opens. A fighter's own are read with his run (AssetLoad.sounds), or as they are first played.
func sound_files() -> Array[String]:
	var out: Array[String] = []
	for sname: String in SFX_NAMES: out.append("res://assets/audio/sfx/%s.wav" % sname)
	for f: String in ResourceLoader.list_directory(PARRY_SFX_DIR): out.append(PARRY_SFX_DIR + f)
	for v: Variant in (DataManager.get_audio_map().get("sounds", {}) as Dictionary).values():
		var f: String = str((v as Dictionary).get("file", ""))
		if not f.contains("/sfx/heroes/") and not f.contains("/sfx/enemies/"): out.append(f)
	return out


func _preload_audio() -> void:
	for sname: String in SFX_NAMES:
		var path: String = "res://assets/audio/sfx/%s.wav" % sname
		if ResourceLoader.exists(path):
			_sfx_streams[sname] = load(path)
	_preload_parry_sfx()
	_preload_custom()


## Character / skill sounds declared in data/audio.json (see SfxBank), played by key through play_key().
func _preload_custom() -> void:
	_custom.clear()
	var sounds: Dictionary = DataManager.get_audio_map().get("sounds", {}) as Dictionary
	for key: String in sounds:
		var sound: Dictionary = sounds[key] as Dictionary
		var path: String = str(sound.get("file", ""))
		if not ResourceLoader.exists(path): push_warning("AudioManager: sound '%s' has no loadable file '%s'" % [key, path]); continue
		_custom[key] = {"file": path, "volume_db": float(sound.get("volumeDb", 0.0)), "delay": float(sound.get("delayMs", 0)) / 1000.0, "pitch": float(sound.get("pitchVariance", 0.0))}


func _preload_parry_sfx() -> void:
	_parry_streams.clear()
	var dir: DirAccess = DirAccess.open(PARRY_SFX_DIR)
	if dir == null: return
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
	if bus == null: return
	bus.connect("enemy_telegraph_cue", _on_telegraph_cue)
	bus.connect("enemy_feint_cue", func(_ms: int) -> void: play_sfx("sfx_dodge_whoosh"))
	bus.connect("defense_resolved", _on_defense_resolved)
	bus.connect("enemy_break_changed", _on_enemy_break_changed)
	bus.connect("counterattack_triggered", func() -> void: play_event("counter"))
	bus.connect("karma_changed", _on_karma_changed)
	bus.connect("karma_burn", func(_stacks: int, _damage: int) -> void: play_event("karmaBurn"))
	bus.connect("karma_reflect", func(_damage: int) -> void: play_event("bodyReflect"))
	bus.connect("player_action_started", func(skill_name: String, _is_counter: bool) -> void: play_event("start", skill_name))
	bus.connect("player_action_impact", func(skill_name: String, _damage: int, is_crit: bool) -> void: play_event("impactCrit" if is_crit else "impact", skill_name))
	bus.connect("battle_state_changed", _on_battle_state_changed)
	bus.connect("home_entered", func() -> void: load_sounds(); play_music("theme"))
	_enemy_sfx = EnemySfx.make(play_key)
	add_child(_enemy_sfx)   # the enemy's own sounds: its rig clips, passives and stagger (data/audio.json "enemies")


func play_sfx(sfx_name: String, volume_db: float = 0.0) -> void:
	if sfx_name == "sfx_parry_clang" and not _parry_streams.is_empty(): play_random_parry_sfx(); return
	if muted or not _sfx_streams.has(sfx_name) or _sfx_pool.is_empty(): return
	_play_stream(_sfx_streams[sfx_name] as AudioStream, volume_db)


## Plays a key resolved from data/audio.json: a custom sound (with its volume, delay and pitch variance) or a built-in SFX name; "none" is silence.
## `extra_delay` (s) and `extra_db` come from a layer of the event (SfxBank.layers); the delay runs in real time, so hit-stop does not stretch it.
func play_key(key: String, extra_delay: float = 0.0, extra_db: float = 0.0) -> void:
	if muted or SfxBank.is_silent(key): return
	if key.begins_with("hush:"): music.hush(float(key.get_slice(":", 1)) / 1000.0); return   # "hush:<ms>": the music falls silent for that long
	var sound: Dictionary = _custom.get(key, {}) as Dictionary
	var delay: float = extra_delay + (float(sound["delay"]) if not sound.is_empty() else 0.0)
	if delay > 0.0:
		var of: int = _fight
		while delay > 0.0:   # real time, but it stands still while the fight is held
			await get_tree().process_frame
			if not held: delay -= get_process_delta_time() / maxf(0.01, Engine.time_scale) * pace.speed
		if muted or of != _fight: return
	if sound.is_empty(): play_sfx(key, extra_db); return
	var jitter: float = float(sound["pitch"])
	_play_stream(load(str(sound["file"])) as AudioStream, float(sound["volume_db"]) + extra_db, 1.0 + randf_range(-jitter, jitter))


func sound(key: String) -> Dictionary: return _custom.get(key, {}) as Dictionary   # for a player of its own (HarvestSound)


## Plays everything the selected hero's map gives an event (hero event, or skill event of `skill_name`): one sound or a timeline of layers.
func play_event(event: String, skill_name: String = "") -> void:
	var hero_id: String = fighter if not fighter.is_empty() else str((SaveManager.data.get("roster", {}) as Dictionary).get("selectedHeroId", ""))
	for layer: Variant in SfxBank.layers(DataManager.get_audio_map(), hero_id, DataManager.get_skill_id_by_name(skill_name), event):
		if int((layer as Dictionary)["minStacks"]) > int(FxCtx.now.get("stacks", _karma_prev.get("stacks", 0))): continue   # as FxLayers: a shard for each Moonwick she has, a burst for each Karma Fire on the enemy
		if not str((layer as Dictionary)["form"]).is_empty() and (str((layer as Dictionary)["form"]) == "dark") != bool(FxCtx.now.get("dark", false)): continue   # Valeria has a voice for each of her forms
		play_key(str((layer as Dictionary)["key"]), float((layer as Dictionary)["delayMs"]) / 1000.0, float((layer as Dictionary)["volumeDb"]))


func play_random_parry_sfx() -> void:
	if muted or _sfx_pool.is_empty(): return
	if _parry_streams.is_empty():
		if _sfx_streams.has("sfx_parry_clang"): _play_stream(_sfx_streams["sfx_parry_clang"] as AudioStream)
		return
	var count: int = _parry_streams.size()
	var idx: int = randi() % count
	if count > 1 and idx == _last_parry_idx:
		idx = (idx + 1 + randi() % (count - 1)) % count
	_last_parry_idx = idx
	_play_stream(_parry_streams[idx])


func _play_stream(stream: AudioStream, volume_db: float = 0.0, pitch: float = 1.0) -> void:
	if stream == null: return
	_pool_idx = pace.free_from(_sfx_pool, _pool_idx)
	var player: AudioStreamPlayer = _sfx_pool[_pool_idx]
	_pool_idx = (_pool_idx + 1) % _sfx_pool.size()
	player.stream = stream
	player.volume_db = volume_db + _db(sfx_volume)
	player.pitch_scale = pitch
	pace.begins(player)
	player.play()


## The fight's scene goes (BattleHUD): the sounds it still had to play are dropped and those being heard die away at once; only the tap on the button rings out.
func leave_fight() -> void:
	_fight += 1; held = false; fighter = ""; pace.run(_sfx_pool, 1.0); _enemy_sfx.drop()
	for i: int in range(_sfx_pool.size()):
		var old: AudioStreamPlayer = _sfx_pool[i]
		if not old.playing or old.stream == _sfx_streams.get("sfx_ui_click"): continue
		_sfx_pool[i] = AudioStreamPlayer.new(); add_child(_sfx_pool[i])
		var tw: Tween = create_tween().set_ignore_time_scale(true)
		tw.tween_property(old, "volume_db", -60.0, 0.15); tw.tween_callback(old.queue_free)


## A track of data/audio.json `music`: crossfaded in; the one already playing goes on without a restart.
func play_music(key: String) -> void:
	_music_key = key
	if not muted: music.play(key)


static func _db(linear: float) -> float: return -80.0 if linear <= 0.001 else linear_to_db(linear)


## Volumes (0..1) of the pause dialog; they are stored in the save (settings.musicVolume / sfxVolume).
func load_volumes() -> void:
	var settings: Dictionary = SaveManager.data.get("settings", {}) as Dictionary
	music_volume = clampf(float(settings.get("musicVolume", 1.0)), 0.0, 1.0)
	sfx_volume = clampf(float(settings.get("sfxVolume", 1.0)), 0.0, 1.0)
	if music != null: music.set_volume(music_volume)


func set_music_volume(value: float) -> void:
	music_volume = clampf(value, 0.0, 1.0)
	if music != null: music.set_volume(music_volume)


func set_sfx_volume(value: float) -> void: sfx_volume = clampf(value, 0.0, 1.0)


func save_volumes() -> void:
	var st: Dictionary = SaveManager.data.get("settings", {}) as Dictionary if SaveManager.data.get("settings", {}) is Dictionary else {}
	st["musicVolume"] = snappedf(music_volume, 0.01)   # merged: the other settings (fps) stay
	st["sfxVolume"] = snappedf(sfx_volume, 0.01)
	SaveManager.data["settings"] = st
	SaveManager.save_game()


func set_muted(value: bool) -> void:
	muted = value
	if muted: music.stop()
	elif not _music_key.is_empty(): play_music(_music_key)


func _on_telegraph_cue(can_parry: bool, _time_to_impact_ms: int) -> void:
	play_sfx("sfx_cue_parryable" if can_parry else "sfx_cue_unblockable")


func _on_defense_resolved(result: String, _damage_taken: int) -> void:
	if result == "PARRY" or result == "PERFECT_PARRY":
		play_event("parry")
		if result == "PERFECT_PARRY": play_event("perfectParry")
	elif result == "DODGE" or result == "PERFECT_DODGE":
		play_event("dodge")
	elif result == "HIT" and not _enemy_sfx.silences("hurt"):   # the last boss brings the whole sound of his blows himself
		play_event("hurt")


func _on_enemy_break_changed(current_break: int, max_break: int) -> void:
	if max_break > 0 and current_break >= max_break and _break_sfx_armed:
		_break_sfx_armed = false
		play_key("enemy_break")   # the owner's sound (data/audio.json)
	elif current_break < max_break:
		_break_sfx_armed = true


## Vô Vỏ Chi Kiếm: a stance change (stanceAsh / stanceInferno / stancePurgatory / stanceRealm) and the fire shield eating a hit (shieldBlock) or going out (shieldBreak).
## The first state of a fight only records the stance, so a new fight does not sound like a switch.
func _on_karma_changed(state: Dictionary) -> void:
	var prev: Dictionary = _karma_prev
	_karma_prev = state.duplicate()
	if prev.is_empty() or bool(state.get("reset", false)): return
	if str(state.get("stance_name", "")) != str(prev.get("stance_name", "")):
		play_event("stance" + str(state.get("stance_name", "")).capitalize())
	var shield_now: int = int(state.get("shield", 0))
	var shield_was: int = int(prev.get("shield", 0))
	if shield_now < shield_was:
		play_event("shieldBreak" if shield_now == 0 else "shieldBlock")


func _on_battle_state_changed(new_state: int) -> void:
	if new_state == FightState.BATTLE_INIT:
		_karma_prev = {}
		load_sounds()
		play_music("battle")
	elif new_state == FightState.BATTLE_VICTORY:
		play_sfx("sfx_victory"); music.duck(true)
	elif new_state == FightState.BATTLE_DEFEAT:
		play_sfx("sfx_defeat"); music.duck(true)
