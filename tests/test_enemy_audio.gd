extends SceneTree
## An enemy's own sounds (data/audio.json "enemies", SfxBank.enemy_layers, EnemySfx): lookup, Malvok's cues loaded, a rig clip's
## timeline (clip time, speed, pause), the repeat guard, the death clip and a new fight dropping waiting layers, passives and the stagger.
##   godot --headless --path . -s tests/test_enemy_audio.gd
const MV: String = "enemy_malvok"
var ok: int = 0
var bad: int = 0
var am: Node
var bus: Node


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func _stream(key: String) -> AudioStream: return load(str((am._custom[key] as Dictionary)["file"])) as AudioStream if am._custom.has(key) else null


func _playing(key: String) -> bool:
	for p: AudioStreamPlayer in am._sfx_pool:
		if p.playing and p.stream == _stream(key): return true
	return false


func _any() -> bool:
	for p: AudioStreamPlayer in am._sfx_pool:
		if p.playing: return true
	return false


func _stop() -> void:
	for p: AudioStreamPlayer in am._sfx_pool: p.stop()


func _wait(sec: float) -> void: await create_timer(sec).timeout


func _clip(clip: String, speed: float = 1.0, enemy: String = MV) -> void:
	_stop(); bus.emit_signal("enemy_clip_started", enemy, clip, speed)


func _initialize() -> void:
	await process_frame
	await process_frame
	am = root.get_node("AudioManager")
	bus = root.get_node("EventBus")
	var map: Dictionary = root.get_node("DataManager").get_audio_map()
	# --- lookup
	var fake: Dictionary = {"enemies": {"e1": {"clips": {"c": {"layers": [{"key": "a", "delayMs": 30}, {"key": ["b"], "delayMs": 0}]}, "d": "none"}, "events": {"bleed": "x"}}}}
	var ls: Array = SfxBank.enemy_layers(fake, "e1", "clips", "c")
	chk("an enemy clip's layers", ls.size() == 2 and str((ls[1] as Dictionary)["key"]) == "b" and int((ls[0] as Dictionary)["delayMs"]) == 30)
	chk("silence, an unknown clip, enemy or group give nothing", SfxBank.enemy_layers(fake, "e1", "clips", "d").is_empty() and SfxBank.enemy_layers(fake, "e1", "clips", "zz").is_empty()
		and SfxBank.enemy_layers(fake, "e2", "clips", "c").is_empty() and SfxBank.enemy_layers(fake, "e1", "events", "c").is_empty())
	chk("an enemy event", SfxBank.enemy_layers(fake, "e1", "events", "bleed").size() == 1)
	chk("no fallback to the hero defaults", SfxBank.enemy_layers(map, MV, "events", "impact").is_empty())
	var cleave: Array = SfxBank.enemy_layers(map, MV, "clips", "atk_cleave")
	var times: Array = cleave.map(func(l: Variant) -> int: return int((l as Dictionary)["delayMs"]))
	chk("Malvok's Cleave: heft, wind, slam, wrench on its clip time (%s)" % str(times), times == [60, 1330, 1650, 2240])
	var keys: Array = []
	for k: String in (map.get("sounds", {}) as Dictionary):
		if k.begins_with("malvok_"): keys.append(k)
	var loaded: int = keys.filter(func(k: Variant) -> bool: return _stream(str(k)) != null).size()
	chk("Malvok's 30 cues are declared and loaded (%d / %d)" % [loaded, keys.size()], keys.size() == 30 and loaded == 30)
	# --- a clip's timeline
	_clip("hurt")
	chk("hurt grunts at once", _playing("malvok_hurt_grunt"))
	_clip("hurt")
	chk("... not again for a combo's next hit", not _any())
	_clip("idle")
	chk("a clip without sounds stays quiet", not _any())
	_clip("hurt", 1.0, "enemy_rotting_knight")
	chk("another enemy's clip stays quiet", not _any())
	_clip("atk_claw")
	chk("Claw: nothing before its first layer", not _any())
	await _wait(0.8)
	chk("... the snarl at 700 ms", _playing("malvok_claw_snarl"))
	await _wait(0.44)
	chk("... the rake at 1060 ms", _playing("malvok_claw_rake"))
	await _wait(0.4)
	_clip("atk_ripper_1", 2.0)
	await _wait(0.8)
	chk("a faster clip brings its sounds forward (rake at 1320 / 2 ms)", _playing("malvok_claw_rake"))
	await _wait(0.3)
	# --- dropped layers
	_clip("atk_cleave")
	_stop(); bus.emit_signal("enemy_clip_started", MV, "defeated", 1.0)
	await _wait(0.05)
	chk("the death groan at once", _playing("malvok_death_groan"))
	await _wait(0.2)
	chk("... and the Cleave cut short drops its heft (60 ms)", not _playing("malvok_cleave_heft"))
	await _wait(0.6)
	chk("... the knee lands at 640 ms", _playing("malvok_death_knee"))
	_clip("atk_claw")
	bus.emit_signal("battle_state_changed", BattleFSM.State.BATTLE_INIT)
	await _wait(1.3)
	chk("a new fight drops what was waiting", not _playing("malvok_claw_rake") and not _playing("malvok_claw_snarl"))
	# --- paused
	await _wait(0.4)
	_clip("atk_claw")
	paused = true
	await _wait(1.3)
	chk("a paused game holds the clip's sounds", not _playing("malvok_claw_rake"))
	paused = false
	await _wait(1.24)
	chk("... and plays them when it goes on", _playing("malvok_claw_rake"))
	# --- events (they use the enemy last heard)
	for e: Array in [["bleed", 1, "malvok_rust_bleed"], ["rust", 40, "malvok_rust_burst"], ["rust_heal", 20, "malvok_rust_heal_choke"], ["carapace", 1, "malvok_carapace_ignite"], ["carapace_hit", 30, "malvok_carapace_glance"]]:
		_stop(); bus.emit_signal("enemy_passive", e[0], e[1])
		chk("passive %s plays %s" % [e[0], e[2]], _playing(str(e[2])))
	_stop(); bus.emit_signal("enemy_passive", "carapace", 0)
	chk("the carapace going off is quiet", not _any())
	_stop(); bus.emit_signal("enemy_staggered", true)
	chk("a stagger has no groan of its own (one Break sound for every enemy)", not _any())
	_stop(); bus.emit_signal("enemy_break_changed", 0, 100); bus.emit_signal("enemy_break_changed", 100, 100)
	chk("the full gauge plays the owner's Break sound", _playing("enemy_break"))
	_stop(); bus.emit_signal("enemy_break_changed", 100, 100)
	chk("... once", not _any())
	chk("the golden mirror stands behind the enemy", FxFlip.available("res://assets/sprites/vfx/enemy_break/mirror") and str((FxLayers.layers("enemy_break")[0] as Dictionary)["behind"]) == "enemy")
	_stop(); bus.emit_signal("enemy_staggered", false)
	chk("getting up is quiet", not _any())
	_stop(); bus.emit_signal("enemy_clip_started", "enemy_rotting_knight", "idle", 1.0); bus.emit_signal("enemy_staggered", true)
	chk("another enemy's stagger has no Malvok groan", not _playing("malvok_stagger_groan"))
	print("ENEMYAUDIOTEST pass=%d fail=%d" % [ok, bad])
	quit()
