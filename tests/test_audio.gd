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
	var hit: AudioStream = load(str((am._custom.get("hs_hit_slash", {}) as Dictionary).get("file"))) as AudioStream
	chk("the samurai's hit sound loaded (%s)" % str(hit), hit != null and absf(hit.get_length() - 0.538) < 0.03)
	# the owner's rule (2026-12-22): one hit sound a hit, as many as the skill's "hits"; the ultimate keeps its own sound
	for sid: String in ["sk_hellfire_basic", "sk_karma_chain", "sk_karma_wave", "sk_karma_rush", "sk_karma_riposte", "sk_karma_step", "sk_karma_sever", "sk_karma_realm"]:
		var n_hits: int = 0
		for l: Variant in SfxBank.layers(real, "hero_hellfire_samurai", sid, "start"):
			if str((l as Dictionary)["key"]) == "hs_hit_slash": n_hits += 1
		chk("%s: a hit sound for each of its hits, none added on the impact" % sid, n_hits == int(dm.get_skill(sid).get("hits", 1)) and SfxBank.sound_key(real, "hero_hellfire_samurai", sid, "impact") == "none" and SfxBank.sound_key(real, "hero_hellfire_samurai", sid, "impactCrit") == "none")
	for sid: String in ["sk_hellfire_basic", "sk_hellfire_execute", "sk_hellfire_counter", "sk_karma_chain", "sk_karma_wave", "sk_karma_rush", "sk_karma_pyre", "sk_karma_guard", "sk_karma_absorb", "sk_karma_riposte", "sk_karma_body", "sk_karma_mark", "sk_karma_step", "sk_karma_sever", "sk_karma_realm"]:
		var n_home: int = 0
		for l: Variant in SfxBank.layers(real, "hero_hellfire_samurai", sid, "impact" if sid == "sk_hellfire_counter" else "start"):
			if str((l as Dictionary)["key"]) == "hs_sheathe": n_home += 1
		chk("%s: the katana goes home with its sound, once" % sid, n_home == 1)
	var ult_keys: Array = SfxBank.layers(real, "hero_hellfire_samurai", "sk_hellfire_execute", "start").map(func(l: Dictionary) -> String: return str(l["key"]))
	chk("Yama's Slash: the fire gathered, the thumb's short draw, the slash, the sheathing", ult_keys == ["callout_samurai", "hs_ultimate_gather", "hs_ultimate_draw", "hs_ultimate_slash", "hs_sheathe"])
	var gather: AudioStream = load("res://assets/audio/sfx/heroes/hero_hellfire_samurai/ultimate_gather.wav") as AudioStream
	chk("the gathering is swallowed as the thumb breaks the scabbard: silence before the slash", absf(0.06 + gather.get_length() - 1.47) < 0.02)
	var light: AudioStream = am._sfx_streams["sfx_hit_light"]
	var heavy: AudioStream = am._sfx_streams["sfx_hit_heavy"]
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	_stop_all(); bus.emit_signal("player_action_started", n_basic, false)
	chk("samurai basic attack: its hit sounds wait for the blade", not _any_playing())
	_stop_all(); bus.emit_signal("player_action_impact", n_basic, 100, false)
	chk("... and no generic hit on the impact", not _any_playing())
	_stop_all(); bus.emit_signal("player_action_impact", n_basic, 200, true)
	chk("... nor on a crit", not _any_playing())
	_stop_all(); bus.emit_signal("player_action_started", n_chain, false)
	chk("a samurai skill with cues plays its first sound at the start (the placeholder wind-up of Hellchain Slash)", _playing(load(str((am._custom["hs_chain_wind"] as Dictionary)["file"])) as AudioStream))
	_stop_all(); bus.emit_signal("player_action_impact", n_chain, 100, false)
	chk("... and no generic hit", not _any_playing())
	_stop_all(); bus.emit_signal("defense_resolved", "PARRY", 0)
	chk("samurai parry still clangs", _any_playing())
	for own: Array in [["hero_althea_cineris", "ac_parry"], ["hero_valeria_veyr", "vv_parry"], ["hero_aldric_veyr", "al_parry"]]:
		sm.data["roster"]["selectedHeroId"] = own[0]
		_stop_all(); bus.emit_signal("defense_resolved", "PARRY", 0)
		chk("%s parries with a sound of their own" % own[0], _playing(load(str((am._custom[own[1]] as Dictionary)["file"])) as AudioStream))
		_stop_all(); bus.emit_signal("defense_resolved", "PERFECT_PARRY", 0)
		chk("%s: the Perfect chime is heard, only not over Althea's ringing parry" % own[0], _playing(am._sfx_streams["sfx_qte_perfect"]) == (own[0] != "hero_althea_cineris"))
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	_stop_all(); bus.emit_signal("enemy_telegraph_cue", true, 500)
	chk("the parry cue", _playing(am._sfx_streams["sfx_cue_parryable"]) and not _playing(am._sfx_streams["sfx_cue_unblockable"]))
	_stop_all(); bus.emit_signal("enemy_telegraph_cue", false, 500)
	chk("the dodge cue is another sound", _playing(am._sfx_streams["sfx_cue_unblockable"]) and not _playing(am._sfx_streams["sfx_cue_parryable"]))
	_stop_all(); bus.emit_signal("defense_resolved", "PERFECT_DODGE", 0)
	chk("dodge whoosh", _playing(am._sfx_streams["sfx_dodge_whoosh"]))
	_stop_all(); bus.emit_signal("counterattack_triggered")
	chk("samurai counter: silent until the blade lands", not _any_playing())
	_stop_all(); bus.emit_signal("player_action_impact", str(dm.get_skill("sk_hellfire_counter")["name"]), 100, true)
	chk("... then his hit sound, once", _playing(load(str((am._custom["hs_hit_slash_now"] as Dictionary)["file"])) as AudioStream) and not _playing(heavy))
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
	(am._custom["hs_hit_slash"] as Dictionary)["delay"] = 0.02
	(am._custom["hs_hit_slash"] as Dictionary)["volume_db"] = -6.0
	_stop_all(); bus.emit_signal("player_action_started", n_basic, false)
	await create_timer(0.08).timeout
	chk("delayMs: not playing yet at 80 ms", not _playing(hit))
	await create_timer(0.25).timeout
	chk("delayMs: playing after 330 ms", _playing(hit))
	var vol_ok: bool = false
	for p: AudioStreamPlayer in am._sfx_pool:
		if p.playing and p.stream == hit: vol_ok = is_equal_approx(p.volume_db, -6.0)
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
	chk("every cue's sound is loaded (65, the owner's ultimate draw and slash, hit and sheathing sounds among them)", wired == 65)
	var fires: Array = SfxBank.layers(real, "hero_hellfire_samurai", "sk_karma_step", "start").map(func(l: Dictionary) -> int: return int(l["minStacks"])).filter(func(n: int) -> bool: return n > 0)
	chk("Netherworld Step: a burst for each Karma Fire up to five, the Oni's from six", fires == [1, 2, 3, 4, 5, 6])
	for sid: String in ["chain", "wave", "rush", "guard", "mark", "step", "absorb", "riposte", "body", "sever", "realm"]:
		var ls: Array = SfxBank.layers(real, "hero_hellfire_samurai", "sk_karma_" + sid, "start")
		chk("%s: every sound it names is loaded" % sid, ls.size() >= 3 and ls.all(func(l: Dictionary) -> bool: return (am._custom.get(str(l["key"]), {}) as Dictionary).has("file")))
	var pyre_layers: Array = SfxBank.layers(real, "hero_hellfire_samurai", "sk_karma_pyre", "start")
	chk("Heavenfire Descent: fire and stone alone, no blade (the owner, 2026-12-25), and the sheathing", pyre_layers.map(func(l: Dictionary) -> String: return str(l["key"])) == ["hs_pyre_torch", "hs_pyre_plant", "hs_pyre_crack", "hs_pyre_burst1", "hs_pyre_burst2", "hs_pyre_burst3", "hs_pyre_burst4", "hs_pyre_sky", "hs_sheathe"])
	var beats: Array = dm.get_skill("sk_karma_pyre")["hitMs"] as Array
	chk("... each fire opens on its hit", range(5).all(func(i: int) -> bool: return absi(int((pyre_layers[3 + i] as Dictionary)["delayMs"]) + (160 if i == 4 else 30) - int(beats[i])) <= 5))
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
	chk("karma: the reflect of Oni Possession", _playing(am._sfx_streams["sfx_qte_perfect"]))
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
	# --- Althea's sounds (PLAN Task 20.36): her blows carry their own hit, and a shard is heard for each Moonwick she has
	var alt: Dictionary = ((real["heroes"] as Dictionary)["hero_althea_cineris"] as Dictionary)["skills"] as Dictionary
	chk("Althea: all 15 actions have layers whose files load, and no generic hit over them", alt.size() == 15 and alt.keys().all(func(id: Variant) -> bool: return SfxBank.layers(real, "hero_althea_cineris", str(id), "impact").is_empty() and not SfxBank.layers(real, "hero_althea_cineris", str(id), "start").is_empty() and SfxBank.layers(real, "hero_althea_cineris", str(id), "start").all(func(l: Dictionary) -> bool: return am._custom.has(str(l["key"])) and load(str((am._custom[str(l["key"])] as Dictionary)["file"])) is AudioStream)))
	# --- the voices that call the ultimates (Task 20.198): one a hero, at once, and Valeria's by her form
	for pair: Array in [["hero_hellfire_samurai", "sk_hellfire_execute", 1], ["hero_aldric_veyr", "sk_aldric_execute", 1], ["hero_althea_cineris", "sk_althea_execute", 1], ["hero_valeria_veyr", "sk_valeria_execute", 2]]:
		var calls: Array = SfxBank.layers(real, str(pair[0]), str(pair[1]), "start").filter(func(l: Dictionary) -> bool: return str(l["key"]).begins_with("callout_"))
		chk("%s calls the ultimate by name as it begins" % str(pair[0]), calls.size() == int(pair[2]) and calls.all(func(l: Dictionary) -> bool: return int(l["delayMs"]) <= 60 and load(str((am._custom[str(l["key"])] as Dictionary)["file"])) is AudioStream))
	var ros: Dictionary = root.get_node("SaveManager").data["roster"] as Dictionary
	var before: String = str(ros.get("selectedHeroId", ""))
	ros["selectedHeroId"] = "hero_valeria_veyr"
	for dark: bool in [false, true]:
		_stop_all(); FxCtx.now = {"dark": dark}
		am.call("play_event", "start", "The Last Heartbeat")
		await create_timer(0.15).timeout
		var own: AudioStream = load(str((am._custom["callout_valeria"] as Dictionary)["file"])) as AudioStream
		var hers: AudioStream = load(str((am._custom["callout_valeria_dark"] as Dictionary)["file"])) as AudioStream
		chk("Valeria speaks with the voice of her form (Corrupted: %s)" % dark, _playing(hers) == dark and _playing(own) != dark)
		am.call("leave_fight")   # what she still had to sound is dropped
	_stop_all(); FxCtx.now = {}; ros["selectedHeroId"] = before
	var jl: Array = SfxBank.layers(real, "hero_althea_cineris", "sk_althea_judgement", "start")
	chk("Althea: Astral Judgment has a shard for 1, 2 and 3 Moonwick", jl.filter(func(l: Dictionary) -> bool: return int(l["minStacks"]) > 0).map(func(l: Dictionary) -> int: return int(l["minStacks"])) == [1, 2, 3])
	var roster: Dictionary = root.get_node("SaveManager").data["roster"] as Dictionary
	var was: String = str(roster.get("selectedHeroId", ""))
	var heard: Array = []
	roster["selectedHeroId"] = "hero_althea_cineris"
	await create_timer(2.0).timeout   # the delayed layers of the checks above are over
	for n: int in [0, 2]:
		_stop_all(); FxCtx.now = {"stacks": n}
		var at: int = am._pool_idx
		am.call("play_event", "start", "Astral Judgment")
		await create_timer(2.2).timeout
		heard.append(posmod(am._pool_idx - at, am._sfx_pool.size()))
	FxCtx.now = {}; roster["selectedHeroId"] = was
	chk("Althea: the shards are silent without Moonwick, two with two (%s)" % [heard], posmod(int(heard[1]) - int(heard[0]), am._sfx_pool.size()) == 2)
	am.held = true   # a critical blow holds the picture: a sound still to come waits with it
	var at_hold: int = am._pool_idx
	am.play_key("lu_shard", 0.05)
	await create_timer(0.4).timeout
	var kept: bool = am._pool_idx == at_hold
	am.held = false
	await create_timer(0.4).timeout
	chk("a sound to come waits while the fight is held", kept and am._pool_idx != at_hold)
	print("AUDIOTEST pass=%d fail=%d" % [ok, bad])
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_save_tmp.dat"))
	quit()
