extends SceneTree
## Per-hero / per-skill sound map (data/audio.json, SfxBank, AudioManager): resolution order, silence, the samurai basic attack sound, mute, delay, volume.
##   godot --headless --path . -s tests/test_audio.gd
var ok: int = 0
var bad: int = 0
func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)
func _playing(stream: AudioStream) -> bool:
	for p: AudioStreamPlayer in root.get_node("AudioManager")._sfx_pool:
		if p.playing and p.stream == stream: return true
	return false
func _any_playing() -> bool:
	for p: AudioStreamPlayer in root.get_node("AudioManager")._sfx_pool:
		if p.playing: return true
	return false
func _stop_all() -> void:
	for p: AudioStreamPlayer in root.get_node("AudioManager")._sfx_pool: p.stop()
func _initialize() -> void:
	await process_frame
	await process_frame
	var dm: Node = root.get_node("DataManager")
	var am: Node = root.get_node("AudioManager")
	var bus: Node = root.get_node("EventBus")
	var sm: Node = root.get_node("SaveManager")
	var n_basic: String = str((dm.call("get_skill", "sk_hellfire_basic") as Dictionary)["name"])   # skill names come from the data, not hard-coded text
	var n_chain: String = str((dm.call("get_skill", "sk_karma_chain") as Dictionary)["name"])
	sm.save_path = "user://test_save_tmp.dat"; sm.reset_save()
	# --- SfxBank resolution
	var map: Dictionary = {"sounds": {"a": {"file": "x"}}, "defaults": {"start": "none", "impact": "sfx_hit_light", "dodge": "sfx_dodge_whoosh"}, "heroes": {"h1": {"dodge": "hero_dodge", "skills": {"s1": {"start": "a", "impact": "none"}, "s2": {"impact": ["b"]}}}}}
	chk("skill entry wins", SfxBank.sound_key(map, "h1", "s1", "start") == "a")
	chk("skill can silence the default hit", SfxBank.sound_key(map, "h1", "s1", "impact") == "none")
	chk("a skill without the event falls to the hero", SfxBank.sound_key(map, "h1", "s2", "dodge") == "hero_dodge")
	chk("a hero without the event falls to the default", SfxBank.sound_key(map, "h1", "s1", "dodge") == "hero_dodge" and SfxBank.sound_key(map, "h2", "", "dodge") == "sfx_dodge_whoosh")
	chk("a list picks one of its entries", SfxBank.sound_key(map, "h1", "s2", "impact") == "b")
	chk("unknown hero / skill use defaults", SfxBank.sound_key(map, "zz", "yy", "impact") == "sfx_hit_light")
	chk("an event nobody defines is silent", SfxBank.is_silent(SfxBank.sound_key(map, "h1", "s1", "nothing")))
	chk("none and empty are silent", SfxBank.is_silent("none") and SfxBank.is_silent("") and not SfxBank.is_silent("sfx_hit_light"))
	chk("entry lookup", (SfxBank.entry(map, "a") as Dictionary).get("file") == "x" and SfxBank.entry(map, "sfx_hit_light").is_empty())
	# --- data
	chk("skill name -> id", dm.get_skill_id_by_name(n_basic) == "sk_hellfire_basic" and dm.get_skill_id_by_name(n_chain) == "sk_karma_chain" and dm.get_skill_id_by_name("nope") == "")
	var real: Dictionary = dm.get_audio_map()
	chk("audio.json loaded", (real.get("heroes", {}) as Dictionary).has("hero_hellfire_samurai") and (real.get("sounds", {}) as Dictionary).has("samurai_basic_attack"))
	# --- AudioManager with the real map
	var snd: AudioStream = (am._custom.get("samurai_basic_attack", {}) as Dictionary).get("stream") as AudioStream
	chk("samurai basic sound loaded (%s)" % str(snd), snd != null and absf(snd.get_length() - 0.883) < 0.03)
	var light: AudioStream = am._sfx_streams["sfx_hit_light"]
	var heavy: AudioStream = am._sfx_streams["sfx_hit_heavy"]
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	_stop_all(); bus.emit_signal("player_action_started", n_basic, false)
	chk("samurai basic attack plays its own sound at the start", _playing(snd))
	_stop_all(); bus.emit_signal("player_action_impact", n_basic, 100, false)
	chk("... and no generic hit on the impact", not _any_playing())
	_stop_all(); bus.emit_signal("player_action_impact", n_basic, 200, true)
	chk("... a crit still adds the heavy hit", _playing(heavy))
	_stop_all(); bus.emit_signal("player_action_started", n_chain, false)
	chk("a samurai skill with cues plays its first sound at the start (the placeholder wind-up of Crimson Chain Slash)", _playing((am._custom["hs_chain_wind"] as Dictionary)["stream"] as AudioStream))
	_stop_all(); bus.emit_signal("player_action_impact", n_chain, 100, false)
	chk("... and keeps the default hit", _playing(light))
	_stop_all(); bus.emit_signal("defense_resolved", "PARRY", 0)
	chk("samurai parry still clangs", _any_playing())
	_stop_all(); bus.emit_signal("defense_resolved", "PERFECT_DODGE", 0)
	chk("dodge whoosh", _playing(am._sfx_streams["sfx_dodge_whoosh"]))
	_stop_all(); bus.emit_signal("counterattack_triggered")
	chk("counter slash", _playing(am._sfx_streams["sfx_counter_slash"]))
	sm.data["roster"]["selectedHeroId"] = "hero_no_sounds"   # a hero with no entry in audio.json
	_stop_all(); bus.emit_signal("player_action_started", n_basic, false)
	chk("a hero with no sounds of its own has no start sound", not _any_playing())
	_stop_all(); bus.emit_signal("player_action_impact", n_basic, 100, false)
	chk("... and plays the default hit", _playing(light))
	# --- mute, delay, volume
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	am.set_muted(true); _stop_all(); bus.emit_signal("player_action_started", n_basic, false)
	chk("muted: nothing plays", not _any_playing())
	am.set_muted(false)
	(am._custom["samurai_basic_attack"] as Dictionary)["delay"] = 0.2
	(am._custom["samurai_basic_attack"] as Dictionary)["volume_db"] = -6.0
	_stop_all(); bus.emit_signal("player_action_started", n_basic, false)
	await create_timer(0.08).timeout
	chk("delayMs: not playing yet at 80 ms", not _playing(snd))
	await create_timer(0.25).timeout
	chk("delayMs: playing after 330 ms", _playing(snd))
	var vol_ok: bool = false
	for p: AudioStreamPlayer in am._sfx_pool:
		if p.playing and p.stream == snd: vol_ok = is_equal_approx(p.volume_db, -6.0)
	chk("volumeDb applied", vol_ok)
	# --- layers: several sounds on one timeline (SfxBank.layers, AudioManager.play_event)
	var lmap: Dictionary = {"defaults": {"impact": "sfx_hit_light"}, "heroes": {"h1": {"skills": {"s1": {"start": {"layers": [{"key": "sfx_hit_light", "delayMs": 0}, {"key": ["sfx_hit_heavy"], "delayMs": 300, "volumeDb": -4.0}, {"key": "none", "delayMs": 50}]}}}}}}
	var ll: Array = SfxBank.layers(lmap, "h1", "s1", "start")
	chk("a layered value gives its sounds in order with delay and volume, 'none' layers dropped", ll.size() == 2 and ll[0]["key"] == "sfx_hit_light" and int(ll[1]["delayMs"]) == 300 and is_equal_approx(float(ll[1]["volumeDb"]), -4.0))
	chk("a plain value is one layer without delay", SfxBank.layers(lmap, "h1", "s1", "impact").size() == 1 and int(SfxBank.layers(lmap, "h1", "s1", "impact")[0]["delayMs"]) == 0)
	chk("sound_key of a layered value is its first key, an undefined event has no layers", SfxBank.sound_key(lmap, "h1", "s1", "start") == "sfx_hit_light" and SfxBank.layers(lmap, "h1", "s1", "nothing").is_empty())
	var wired: int = 0
	for ckey: String in am._custom:
		if ckey.begins_with("hs_"): wired += 1
	chk("every cue's placeholder sound is loaded (48)", wired == 48)
	var pyre_layers: Array = SfxBank.layers(real, "hero_hellfire_samurai", "sk_karma_pyre", "start")
	chk("Heavenfire Pyre: the plant and five pillars on one timeline", pyre_layers.size() == 6 and int((pyre_layers[5] as Dictionary)["delayMs"]) == 860)
	var hero_map: Dictionary = (real["heroes"] as Dictionary)["hero_hellfire_samurai"] as Dictionary
	var skills_map: Dictionary = hero_map["skills"] as Dictionary
	var saved_chain: Variant = skills_map.get("sk_karma_chain")
	skills_map["sk_karma_chain"] = {"start": {"layers": [{"key": "sfx_hit_light", "delayMs": 0}, {"key": "sfx_hit_heavy", "delayMs": 250, "volumeDb": -4.0}]}}
	var hero_events: Dictionary = {"stanceInferno": "sfx_counter_slash", "shieldBlock": "sfx_dodge_whoosh", "shieldBreak": "sfx_guard_break", "karmaBurn": "sfx_cue_parryable", "bodyReflect": "sfx_qte_perfect"}
	var saved_events: Dictionary = {}
	for ev: String in hero_events:
		saved_events[ev] = hero_map.get(ev)
		hero_map[ev] = hero_events[ev]
	_stop_all(); bus.emit_signal("player_action_started", n_chain, false)
	chk("layers: the first sound plays at the start", _playing(light))
	await create_timer(0.1).timeout
	chk("layers: the second is not there yet at 100 ms", not _playing(heavy))
	await create_timer(0.3).timeout
	var layer_db_ok: bool = false
	for p: AudioStreamPlayer in am._sfx_pool:
		if p.playing and p.stream == heavy: layer_db_ok = is_equal_approx(p.volume_db, -4.0)
	chk("layers: the second plays after 250 ms with its own volume", layer_db_ok)
	# karma events: a stance change, the shield eating a hit / going out, a burn, the reflect; a new fight is not a change
	am._karma_prev = {}
	_stop_all(); bus.emit_signal("karma_changed", {"stance_name": "ASH", "shield": 0})
	chk("karma: the first state of a fight only records", not _any_playing())
	bus.emit_signal("karma_changed", {"stance_name": "INFERNO", "shield": 0})
	chk("karma: a stance change plays that stance's sound", _playing(am._sfx_streams["sfx_counter_slash"]))
	_stop_all(); bus.emit_signal("karma_changed", {"stance_name": "INFERNO", "shield": 2})
	chk("karma: gaining a shield is silent", not _any_playing())
	bus.emit_signal("karma_changed", {"stance_name": "INFERNO", "shield": 1})
	chk("karma: the shield eating a hit plays shieldBlock", _playing(am._sfx_streams["sfx_dodge_whoosh"]))
	_stop_all(); bus.emit_signal("karma_changed", {"stance_name": "INFERNO", "shield": 0})
	chk("karma: the last layer going out plays shieldBreak", _playing(am._sfx_streams["sfx_guard_break"]))
	_stop_all(); bus.emit_signal("karma_changed", {"stance_name": "ASH", "shield": 0, "reset": true})
	chk("karma: a new enemy resets the stance without a sound", not _any_playing())
	_stop_all(); bus.emit_signal("karma_burn", 4, 30)
	chk("karma: the burn at the start of the enemy turn", _playing(am._sfx_streams["sfx_cue_parryable"]))
	_stop_all(); bus.emit_signal("karma_reflect", 120)
	chk("karma: the reflect of Undying Flame Body", _playing(am._sfx_streams["sfx_qte_perfect"]))
	skills_map["sk_karma_chain"] = saved_chain
	for ev: String in hero_events:
		hero_map[ev] = saved_events[ev]
	# --- the Master bus limiter (data/audio.json "master")
	var lims: Array = []
	for i: int in range(AudioServer.get_bus_effect_count(0)):
		if AudioServer.get_bus_effect(0, i) is AudioEffectHardLimiter: lims.append(AudioServer.get_bus_effect(0, i))
	var mcfg: Dictionary = real.get("master", {}) as Dictionary
	chk("one hard limiter on the Master bus, set from the data", lims.size() == 1 and is_equal_approx((lims[0] as AudioEffectHardLimiter).ceiling_db, float(mcfg["limiterCeilingDb"])) and is_equal_approx((lims[0] as AudioEffectHardLimiter).release, float(mcfg["limiterReleaseSec"])))
	am.call("_setup_master")
	chk("setting it up again adds no second limiter", AudioServer.get_bus_effect_count(0) == lims.size() and AudioServer.is_bus_effect_enabled(0, 0))
	print("AUDIOTEST pass=%d fail=%d" % [ok, bad])
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_save_tmp.dat"))
	quit()
