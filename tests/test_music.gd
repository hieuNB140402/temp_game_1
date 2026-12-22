extends SceneTree
## Background music (MusicPlayer, data/audio.json `music`): the loop without a gap or a click, one track in memory, crossfades, no restart, pause, mute, volume.
##   godot --headless --path . -s tests/test_music.gd
const RATE: int = 44100
var ok: int = 0
var bad: int = 0
var am: Node
var bus: Node
func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)
func _wait(sec: float) -> void: await create_timer(sec, true, false, true).timeout
func _playing() -> int: return am.music._decks.filter(func(p: AudioStreamPlayer) -> bool: return p.playing).size()
func _db_of(key: String) -> float: return float(am.music.track(key)["volumeDb"])
func _state(s: int) -> void: bus.emit_signal("battle_state_changed", s)


## The frames a stream really gives from `from`, mixed by the engine's own decoder.
func _mix(stream: AudioStream, from: float, frames: int) -> PackedVector2Array:
	var pb: AudioStreamPlayback = stream.instantiate_playback()
	pb.start(from)
	var out := PackedVector2Array()
	while out.size() < frames:
		var part: PackedVector2Array = pb.mix_audio(1.0, mini(4096, frames - out.size()))
		if part.is_empty(): break
		out.append_array(part)
	pb.stop()
	return out


func _rms_db(a: PackedVector2Array, i0: int, i1: int) -> float:
	var s: float = 0.0
	for i: int in range(i0, i1): s += a[i].length_squared() * 0.5
	return linear_to_db(sqrt(s / float(i1 - i0)) + 0.000001)


func _loop_is_seamless(key: String) -> void:
	var info: Dictionary = am.music.track(key)
	var st: AudioStreamOggVorbis = MusicPlayer._load_track(info) as AudioStreamOggVorbis
	chk("%s: an OGG that loops from its loop start" % key, st != null and st.loop and absf(st.loop_offset - float(info["loopStartSec"])) < 0.0001)
	var length: float = st.get_length()
	chk("%s: long enough not to tire (%.0f s of loop), small enough (%.2f MB)" % [key, length - st.loop_offset, FileAccess.get_file_as_bytes(str(info["file"])).size() / 1048576.0], length - st.loop_offset >= 60.0)
	var a: PackedVector2Array = _mix(st, length - 2.0, RATE * 4)   # 2 s before the joint, 2 s after it
	chk("%s: the sound goes on past the end" % key, a.size() == RATE * 4)
	var joint: int = RATE * 2
	var worst: float = 0.0
	var usual: float = 0.0
	for i: int in range(joint - RATE, joint + RATE):
		var d: float = maxf(absf(a[i].x - a[i - 1].x), absf(a[i].y - a[i - 1].y))
		if absi(i - joint) < 2400: worst = maxf(worst, d)
		else: usual = maxf(usual, d)
	chk("%s: no click at the joint (biggest step %.3f, %.3f elsewhere)" % [key, worst, usual], worst <= usual)
	var low: float = 0.0
	for w: int in range(joint - 4410, joint + 4410, 882): low = minf(low, _rms_db(a, w, w + 882))
	chk("%s: no silence at the joint (quietest 20 ms %.1f dB)" % [key, low], low > -45.0)
	chk("%s: the level holds across the joint" % key, absf(_rms_db(a, joint - RATE, joint) - _rms_db(a, joint, joint + RATE)) < 6.0)
	var head: PackedVector2Array = _mix(st, st.loop_offset, RATE)   # after the joint comes the loop start itself, on time
	var best: float = -1.0
	var at: int = 0
	for lag: int in range(-600, 601, 1):
		var xy: float = 0.0; var xx: float = 0.0; var yy: float = 0.0
		for i: int in range(2000, 22000, 23):
			var u: float = head[i].x; var v: float = a[joint + i + lag].x
			xy += u * v; xx += u * u; yy += v * v
		var c: float = xy / sqrt(xx * yy + 0.000001)
		if c > best: best = c; at = lag
	chk("%s: after the joint comes the loop start, on time (likeness %.3f, off by %d samples)" % [key, best, at], best > 0.99 and absi(at) <= 64)
	print("%s: step %.3f (usual %.3f), quietest %.1f dB, on time within %d samples" % [key, worst, usual, low, at])


func _initialize() -> void:
	await process_frame
	await process_frame
	am = root.get_node("AudioManager"); bus = root.get_node("EventBus")
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://test_save_music.dat"; sm.reset_save(); am.load_volumes()
	_loop_is_seamless("theme")
	_loop_is_seamless("battle")
	# --- the theme on Home, the battle track in a fight
	chk("the game opens with the theme", am.music.current == "theme" and _playing() == 1)
	await _wait(0.8)
	chk("the theme reaches its level", absf(am.music.deck().volume_db - _db_of("theme")) < 0.01)
	var t0: float = am.music.deck().get_playback_position()
	bus.emit_signal("home_entered")
	await _wait(0.2)
	chk("Home opening again does not restart it", am.music.current == "theme" and _playing() == 1 and am.music.deck().get_playback_position() >= t0)
	_state(BattleFSM.State.BATTLE_INIT)
	await _wait(0.2)
	chk("a fight crossfades: both are heard for a moment", am.music.current == "battle" and _playing() == 2)
	await _wait(1.2)
	chk("... then only the battle track is left, and in memory", _playing() == 1 and absf(am.music.deck().volume_db - _db_of("battle")) < 0.01 and am.music._decks.filter(func(p: AudioStreamPlayer) -> bool: return p.stream != null).size() == 1)
	t0 = am.music.deck().get_playback_position()
	_state(BattleFSM.State.BATTLE_VICTORY)
	await _wait(0.7)
	chk("the result lowers the music", absf(am.music.deck().volume_db - _db_of("battle") + 8.0) < 0.01)
	_state(BattleFSM.State.BATTLE_INIT)
	await _wait(0.7)
	chk("the next node goes on with the same music at its full level", _playing() == 1 and am.music.deck().get_playback_position() > t0 + 1.0 and absf(am.music.deck().volume_db - _db_of("battle")) < 0.01)
	_state(BattleFSM.State.BATTLE_DEFEAT)
	await _wait(0.7)
	var old: AudioStreamPlayer = am.music.deck()
	var loudest: float = -80.0
	bus.emit_signal("home_entered")
	for _i: int in range(8):
		await _wait(0.1)
		loudest = maxf(loudest, old.volume_db)
	chk("leaving a lowered track: it does not swell while it fades out", loudest <= _db_of("battle") - 7.99)
	chk("... and the theme comes in at its own level", absf(am.music.deck().volume_db - _db_of("theme")) < 0.01)
	_state(BattleFSM.State.BATTLE_INIT)
	await _wait(1.3)
	# --- pause, volume, mute
	paused = true
	t0 = am.music.deck().get_playback_position()
	am.set_music_volume(0.5)
	await _wait(0.4)
	chk("a paused battle: the music goes on and the slider is heard", am.music.deck().get_playback_position() > t0 and absf(am.music.deck().volume_db - _db_of("battle") - linear_to_db(0.5)) < 0.01)
	paused = false
	am.set_music_volume(0.0)
	chk("volume 0 is silent", am.music.deck().volume_db <= -80.0)
	am.set_music_volume(1.0)
	am.set_muted(true)
	chk("muted: nothing plays", _playing() == 0)
	bus.emit_signal("home_entered")
	chk("... also when the screen changes", _playing() == 0)
	am.set_muted(false)
	await _wait(0.2)
	chk("unmuted: the track of the screen", am.music.current == "theme" and _playing() == 1)
	chk("the theme goes on from where it was left", am.music.deck().get_playback_position() > 0.8)
	# --- quick changes: Home > fight > Home > fight within one fade
	for i: int in range(4):
		if i % 2 == 0: _state(BattleFSM.State.BATTLE_INIT)
		else: bus.emit_signal("home_entered")
		await _wait(0.05)
	chk("quick changes: the last one wins, never more than two tracks", am.music.current == "theme" and _playing() <= 2)
	await _wait(1.3)
	chk("... and settle on one at its level", _playing() == 1 and absf(am.music.deck().volume_db - _db_of("theme")) < 0.01)
	var home: Node = (load("res://scenes/home/MainHome.tscn") as PackedScene).instantiate()
	_state(BattleFSM.State.BATTLE_INIT)
	root.add_child(home)
	chk("the Home scene brings the theme back", am.music.current == "theme")
	home.queue_free()
	await process_frame
	print("pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)
