class_name UnitEntrance
extends Node
## A fighter comes into the fight instead of standing there already: the rig clip "enter", once when the battle opens (not at the later nodes of a run).
## A unit whose rig has no such clip stands ready as before. "YOUR TURN" waits for it (TurnPlate), so no turn and no number of the fight changes;
## a tap on the panel below ends it at once.
## rig.json "enter": {"path": [[s, dx, dy], ...] (screen px from his place, straight lines between, the last one is held), "hidden": s (nothing of him is seen before)};
## "walks": true: dy is how deep in the field he is, not a height, so his shadow goes with him; "shakes": [[s, px, secs], ...] (never as layers: those would still shake after a tap); all may be left out. Its sheets are the layers "state_<unit id>_enter" (anchors count from his place), its sounds data/audio.json heroes.<id>.enter {"layers": [{"key", "delayMs", "volumeDb"}]}.

const CLIP: String = "enter"
static var off: bool = false   # for sims and tests that only want the fight

var _actor: UnitActor
var _t: float = 0.0
var _wait: int = 2             # a scene that has just loaded has one very long frame: it would swallow the start
var _path: Array = []
var _hidden: float = 0.0
var _secs: float = 0.0
var _shadow: Node2D
var _rest: Array = []
var _cues: Array = []
var _mine: Array = []
var _shakes: Array = []


static func of(actor: UnitActor) -> UnitEntrance:
	var e: UnitEntrance = actor.get_node_or_null("Entrance") as UnitEntrance
	return e if e != null and not e.is_queued_for_deletion() else null


## True once for each battle scene, and only when the hero moves first (a trap gauntlet does not wait for him).
static func play(actor: UnitActor, fsm: BattleFSM) -> bool:
	var old: UnitEntrance = of(actor)
	if old != null: old.finish()
	if off or actor.has_meta(&"entered") or not fsm.is_player_turn: return false
	actor.set_meta(&"entered", true)
	if actor.rig_view() == null or not actor.rig_view().rig.has_anim(CLIP): return false
	var e := UnitEntrance.new()
	e.name = "Entrance"
	e._actor = actor
	var d: Dictionary = actor.rig_view().rig.meta.get("enter", {}) as Dictionary
	e._path = d.get("path", []) as Array
	e._hidden = float(d.get("hidden", 0.0))
	e._shakes = (d.get("shakes", []) as Array).duplicate()
	e._secs = actor.rig_view().rig.duration(CLIP)
	e._shadow = null if bool(d.get("walks", false)) else actor.get_node_or_null("VisualRoot/Shadow") as Node2D
	if e._shadow != null: e._rest = [e._shadow.position, e._shadow.scale]
	actor.visual_root.modulate.a = 0.0
	actor.add_child(e)
	return true


func _process(delta: float) -> void:
	if _wait > 0:
		_wait -= 1
		if _wait == 0: _begin()
		return
	if _actor.current_pose != CLIP:   # something else took him over
		_end()
		return
	_t += delta
	if _t >= _secs: finish()
	else:
		_place()
		_sound()


func _begin() -> void:
	_actor.position = _actor._home_pos   # the sheets count from here
	var there: Array[Node] = _sheets()
	_actor.set_pose(CLIP)
	for n: Node in _sheets(): if not there.has(n): _mine.append(n)
	var dm: Node = get_tree().root.get_node_or_null("DataManager")
	if dm != null: _cues = SfxBank.layers(dm.call("get_audio_map") as Dictionary, _actor.unit_id, "", CLIP)
	_sound()
	_place()


## Shakes and sounds, each on the clip's own clock, so a pause holds them and a tap leaves out those still to come.
func _sound() -> void:
	while not _shakes.is_empty() and _t >= float((_shakes[0] as Array)[0]):
		var q: Array = _shakes.pop_front() as Array
		VfxKit.shake(_actor, float(q[1]), float(q[2]))
	var am: Node = get_tree().root.get_node_or_null("AudioManager")
	for c: Variant in _cues.duplicate():
		if _t * 1000.0 < float((c as Dictionary)["delayMs"]): continue
		_cues.erase(c)
		if am != null: am.call("play_key", str((c as Dictionary)["key"]), 0.0, float((c as Dictionary)["volumeDb"]))


func _place() -> void:
	_actor.visual_root.modulate.a = 0.0 if _t < _hidden else 1.0
	var off_px: Vector2 = _along(_path, _t)
	_actor.position = _actor._home_pos + off_px
	if _shadow != null:   # it stays on the floor, smaller the higher he is
		var up: float = maxf(0.0, -off_px.y)
		_shadow.position = (_rest[0] as Vector2) + Vector2(0.0, up / maxf(0.01, _actor.visual_root.scale.y))
		_shadow.scale = (_rest[1] as Vector2) * (1.0 - 0.45 * clampf(up / 375.0, 0.0, 1.0))


static func _along(road: Array, t: float) -> Vector2:
	if road.is_empty(): return Vector2.ZERO
	for i: int in range(road.size()):
		var b: Array = road[i] as Array
		if t >= float(b[0]): continue
		if i == 0: return Vector2(float(b[1]), float(b[2]))
		var a: Array = road[i - 1] as Array
		return Vector2(float(a[1]), float(a[2])).lerp(Vector2(float(b[1]), float(b[2])), (t - float(a[0])) / maxf(0.001, float(b[0]) - float(a[0])))
	return Vector2(float((road[-1] as Array)[1]), float((road[-1] as Array)[2]))


## The effect sheets now in the arena and over it: those the clip brings are its own, and go with it when a tap ends it early.
func _sheets() -> Array[Node]:
	var out: Array[Node] = []
	for host: Node in [_actor.get_parent(), _actor.get_parent().get_node_or_null("BattleJuiceController")]:
		if host != null: out.append_array(host.get_children().filter(func(n: Node) -> bool: return n is AnimatedSprite2D))
	return out


## He stands in his place, ready (the end of the clip, or a tap).
func finish() -> void:
	if _t < _secs:
		for n: Variant in _mine: if is_instance_valid(n): (n as Node).queue_free()
	var mine: bool = _actor.current_pose == CLIP
	_end()
	_actor.position = _actor._home_pos
	if mine: _actor.set_pose("idle")


func _end() -> void:
	_actor.visual_root.modulate.a = 1.0
	if _shadow != null: _shadow.position = _rest[0]; _shadow.scale = _rest[1]
	set_process(false)
	name = "EntranceDone"
	queue_free()
