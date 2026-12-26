class_name HarvestSound
extends Node
## What a Harvest sounds like (data/audio.json "harvest"): the heap thrown up, each icon as it goes into its chip, the chains of a chip that hangs down.
## A handful of icons lands within a third of a second: one kind sounds at most every GAP seconds, its takes take turns, and the last of a kind is always heard,
## a little stronger. The players are its own, so that nothing here cuts another sound, and it goes silent with the Harvest that holds it.

const VOICES: int = 5
const GAP: float = 0.075         # between two landings of a kind
const HEAVY: Dictionary = {"gear": 0.16, "relic": 0.3}   # their sounds are longer
const APART: float = 0.03        # between any two landings
const LAST_DB: float = 2.0
const CHAIN_GAP: float = 0.2     # several chips come down together: one rattle

var played: Array[String] = []   # the keys so far (tests)

var _am: Node
var _map: Dictionary = {}
var _voices: Array[AudioStreamPlayer] = []
var _next: int = 0
var _t: float = 0.0
var _last: Dictionary = {}       # kind -> when it sounded
var _take: Dictionary = {}       # kind -> the take it used


func _ready() -> void:
	_am = get_tree().root.get_node("AudioManager")
	_map = (get_tree().root.get_node("DataManager").call("get_audio_map") as Dictionary).get("harvest", {}) as Dictionary
	for i: int in range(VOICES):
		var p := AudioStreamPlayer.new()
		add_child(p)
		_voices.append(p)


func _process(delta: float) -> void: _t += delta


func leave() -> void: if _free("leave", CHAIN_GAP): _play(_map.get("leave", "none"), "leave")


func chain(down: bool) -> void:
	var what: String = "chainDown" if down else "chainUp"
	if _free(what, CHAIN_GAP): _play(_map.get(what, "none"), what)


## One of `cur` is in its chip; `last`: nothing more of it is on its way.
func land(cur: String, last: bool) -> void:
	if not last and not (_free(cur, float(HEAVY.get(cur, GAP))) and _free("land", APART)): return
	_last["land"] = _t
	_play((_map.get("land", {}) as Dictionary).get(cur, "none"), cur, LAST_DB if last else 0.0)


func _free(kind: String, gap: float) -> bool: return _t - float(_last.get(kind, -9.0)) >= gap


func _play(keys: Variant, kind: String, more_db: float = 0.0) -> void:
	_last[kind] = _t
	var all: Array = keys as Array if keys is Array else [keys]
	var i: int = (int(_take.get(kind, randi() % all.size())) + 1) % all.size()
	_take[kind] = i
	var volume: float = float(_am.get("sfx_volume"))
	var s: Dictionary = _am.call("sound", str(all[i])) as Dictionary
	if s.is_empty() or bool(_am.get("muted")) or volume <= 0.001: return
	played.append(str(all[i]))
	var p: AudioStreamPlayer = _voices[_next]
	_next = (_next + 1) % VOICES
	p.stream = load(str(s["file"])) as AudioStream
	p.volume_db = float(s["volume_db"]) + more_db + linear_to_db(volume)
	p.pitch_scale = 1.0 + randf_range(-1.0, 1.0) * float(s["pitch"])
	p.play()
