class_name MusicPlayer
extends Node
## Background music (data/audio.json `music`): one looping track at a time, crossfaded into the next. AudioManager owns it.
## Every track is an OGG with an intro, then a body that repeats from `loopStartSec` (made by tools/audio/make_music.py), and only the tracks
## being heard are in memory: a track is loaded when it starts and let go when it has faded out.

const SILENT_DB: float = -80.0

var volume: float = 1.0   # 0..1, the player's Music slider
var current: String = ""   # the key of the track that plays (or would, when stopped)
var _cfg: Dictionary = {}
var _decks: Array[AudioStreamPlayer] = []   # two, so one track can fade out under the other
var _fade: Array[float] = [0.0, 0.0]   # 0..1, each deck's place in its fade
var _track_db: Array[float] = [0.0, 0.0]
var _tweens: Array[Tween] = [null, null]
var _live: int = 0
var _duck_db: Array[float] = [0.0, 0.0]   # per deck: a track left while lowered does not swell as it fades out
var _duck_tween: Tween
var _hush: float = 1.0   # the last boss swallows the music before his greatest blows
var _hush_tween: Tween
var _left_at: Dictionary = {}   # key -> seconds: a track with `resume` goes on from where it was left


static func make(cfg: Dictionary) -> MusicPlayer:
	var m := MusicPlayer.new()
	m._cfg = cfg
	return m


func _ready() -> void:
	for _i: int in range(2):
		var p := AudioStreamPlayer.new()
		p.volume_db = SILENT_DB
		add_child(p)
		_decks.append(p)


func track(key: String) -> Dictionary: return (_cfg.get("tracks", {}) as Dictionary).get(key, {}) as Dictionary


func is_playing() -> bool: return _decks[_live].playing and not current.is_empty()


## The deck being heard (or fading in).
func deck() -> AudioStreamPlayer: return _decks[_live]


## Starts a track, fading out the one before it. The track already playing just goes on (only a duck ends).
func play(key: String) -> void:
	if key == current and is_playing():
		duck(false)
		return
	var info: Dictionary = track(key)
	var stream: AudioStream = _load_track(info)
	if stream == null:
		return
	var from: float = 0.0
	if is_playing():
		_leave()
		_live = 1 - _live
	if bool(info.get("resume", false)):
		from = float(_left_at.get(key, 0.0))
	current = key
	_track_db[_live] = float(info.get("volumeDb", 0.0))
	if _duck_tween != null: _duck_tween.kill()
	_duck_db[_live] = 0.0
	_kill_tween(_live)
	_set_fade(0.0, _live)
	_decks[_live].stream = stream
	_decks[_live].play(from)
	_fade_deck(_live, 1.0, float(_cfg.get("fadeInSec", 0.4)))


## Silence at once (mute); play() starts the track again.
func stop() -> void:
	_remember()
	for i: int in range(2):
		_kill_tween(i)
		_release(i)


## Lower the music under the victory / defeat jingle and the result dialog, until the next play().
func duck(on: bool) -> void:
	var to: float = float(_cfg.get("resultDuckDb", 0.0)) if on else 0.0
	if _duck_tween != null: _duck_tween.kill()
	if is_equal_approx(to, _duck_db[_live]):
		return
	_duck_tween = _tween()
	_duck_tween.tween_method(_set_duck.bind(_live), _duck_db[_live], to, maxf(float(_cfg.get("duckSec", 0.4)), 0.01))


func _set_duck(value: float, i: int) -> void:
	_duck_db[i] = value
	_apply()


## The music is drawn away for `sec` seconds and comes back slowly.
func hush(sec: float) -> void:
	if _hush_tween != null: _hush_tween.kill()
	_hush_tween = _tween()
	_hush_tween.tween_method(_set_hush, _hush, 0.0, 0.18)
	_hush_tween.tween_interval(maxf(sec - 0.18, 0.0))
	_hush_tween.tween_method(_set_hush, 0.0, 1.0, 0.9)


func _set_hush(value: float) -> void:
	_hush = value
	_apply()


func set_volume(value: float) -> void:
	volume = value
	_apply()


static func _load_track(info: Dictionary) -> AudioStream:
	var path: String = str(info.get("file", ""))
	var stream: AudioStream = load(path) as AudioStream if ResourceLoader.exists(path) else null
	if stream == null:
		push_warning("MusicPlayer: no loadable track '%s'" % path)
	elif stream is AudioStreamOggVorbis:
		(stream as AudioStreamOggVorbis).loop = true
		(stream as AudioStreamOggVorbis).loop_offset = float(info.get("loopStartSec", 0.0))
	return stream


func _leave() -> void:
	_remember()
	_kill_tween(1 - _live)
	_release(1 - _live)   # a third track inside one crossfade: the oldest goes at once
	_fade_deck(_live, 0.0, float(_cfg.get("fadeOutSec", 1.0)))


func _remember() -> void:
	if is_playing(): _left_at[current] = _decks[_live].get_playback_position()


func _fade_deck(i: int, to: float, sec: float) -> void:
	_kill_tween(i)
	_tweens[i] = _tween()
	_tweens[i].tween_method(_set_fade.bind(i), _fade[i], to, maxf(sec, 0.01))
	if to <= 0.0: _tweens[i].tween_callback(_release.bind(i))


## Real time: a hit-stop does not stretch a fade.
func _tween() -> Tween: return create_tween().set_ignore_time_scale(true)


func _kill_tween(i: int) -> void:
	if _tweens[i] != null: _tweens[i].kill()
	_tweens[i] = null


func _release(i: int) -> void:
	_decks[i].stop()
	_decks[i].stream = null
	_set_fade(0.0, i)


func _set_fade(value: float, i: int) -> void:
	_fade[i] = value
	_apply()


func _apply() -> void:
	for i: int in range(_decks.size()):
		var level: float = sin(_fade[i] * PI * 0.5) * volume * _hush   # equal power: the two tracks together never dip
		_decks[i].volume_db = SILENT_DB if level <= 0.001 else _track_db[i] + _duck_db[i] + linear_to_db(level)
