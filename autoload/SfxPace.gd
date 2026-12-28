class_name SfxPace
extends RefCounted
## The fight stands still (0) or runs slower for the player who learns (TutorialCoach, PLAN Task 20.220): what is being heard, and what still waits for its moment
## (AudioManager.play_key), goes at that speed too, so a blow halts with its sound and is heard as it lands. What starts while all stands still (a tap, the parry)
## sounds as always. 1 lets everything go on from where it was.

var speed: float = 1.0
var _own: Dictionary = {}   # player -> its own pitch


func run(pool: Array[AudioStreamPlayer], to: float) -> void:
	if is_equal_approx(to, speed): return
	speed = to
	if to < 1.0:
		for p: AudioStreamPlayer in pool:
			if p.playing and not _own.has(p): _own[p] = p.pitch_scale
	for p: AudioStreamPlayer in _own:
		p.stream_paused = to <= 0.0
		if to > 0.0: p.pitch_scale = float(_own[p]) * to
	if to >= 1.0: _own.clear()


## The next player for a new sound: `at`, the oldest; while sounds stand still or run slower, one that is silent, so that none of them is lost.
func free_from(pool: Array[AudioStreamPlayer], at: int) -> int:
	if _own.is_empty(): return at
	for i: int in range(pool.size()):
		var k: int = (at + i) % pool.size()
		if not _own.has(pool[k]) and not pool[k].playing: return k
	return at


## `p`, with its pitch set, is about to play a new sound.
func begins(p: AudioStreamPlayer) -> void:
	_own.erase(p); p.stream_paused = false
	if speed > 0.0 and speed < 1.0:
		_own[p] = p.pitch_scale
		p.pitch_scale *= speed
