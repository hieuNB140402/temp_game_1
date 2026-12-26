class_name UnitEntrance
extends Node
## A fighter comes into the fight instead of standing there already: the rig clip "enter", once when the battle opens (not at the later nodes of a run).
## A unit whose rig has no such clip stands ready as before. "YOUR TURN" waits for it (TurnPlate), so no turn and no number of the fight changes;
## a tap on the panel below ends it at once.
## rig.json "enter": {"path": [[s, dx, dy], ...] (screen px from his place, straight lines between, the last one is held), "hidden": s (nothing of him is seen before)};
## "pit": y: he climbs out of a hole in the floor (the path begins below it): nothing of him is drawn under y px from his ground line while he is down there.
## "rise": [s, secs]: he comes up out of the ground at that moment (StepFx);
## "walks": true: dy is how deep in the field he is, not a height, so his shadow goes with him; "shakes": [[s, px, secs], ...] and "dim": [alpha, in, hold, out], the field dark from the start (never as layers: those would go on after a tap); all may be left out. Its sheets are the layers "state_<unit id>_enter" (anchors count from his place), its sounds data/audio.json heroes.<id>.enter {"layers": [{"key", "delayMs", "volumeDb"}]}.

## An enemy comes in at every fight (foe): once the hero is nearly in place, or at once when he stands there already. His layers are "state_<enemy id>_enter" too (anchor "enemy_ground"),
## his sheets lie in his own effects folder, his sounds are enemies.<id>.clips.enter. "still": [sheet, dx, dy, px]: a picture that stands in his place from the first frame until he begins (the Gargoyle's statue; px: a cell of it, the hero's pixel if left out).

const CLIP: String = "enter"
const OVERLAP: float = 0.5   # the enemy begins this long before the hero is ready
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
var _dark: Array = []
var _rise: Array = []
var _pit: float = INF   # "pit": he climbs out of the floor; where its edge cuts him, px from his ground line
var _stands: Array = []
var _still: AnimatedSprite2D   # what stands in an enemy's place until he begins
var _lead: UnitEntrance   # the hero an enemy waits for


static func of(actor: UnitActor) -> UnitEntrance:
	var e: UnitEntrance = actor.get_node_or_null("Entrance") as UnitEntrance
	return e if e != null and not e.is_queued_for_deletion() else null


## True once for each battle scene, and only when the hero moves first (a trap gauntlet does not wait for him).
static func play(actor: UnitActor, fsm: BattleFSM) -> bool:
	var old: UnitEntrance = of(actor)
	if old != null: old.finish()
	if off or not fsm.is_player_turn: return false
	if actor.is_player:
		if actor.has_meta(&"entered"): return false
		actor.set_meta(&"entered", true)
	return come(actor)


## The entrance itself, wherever the unit stands (EntranceStage: outside a fight); false when his rig has no such clip.
static func come(actor: UnitActor) -> bool:
	if actor.rig_view() == null or not actor.rig_view().rig.has_anim(CLIP): return false
	var e := UnitEntrance.new()
	e.name = "Entrance"
	e._actor = actor
	var d: Dictionary = actor.rig_view().rig.meta.get("enter", {}) as Dictionary
	e._path = d.get("path", []) as Array
	e._hidden = float(d.get("hidden", 0.0))
	e._shakes = (d.get("shakes", []) as Array).duplicate()
	e._dark = d.get("dim", []) as Array
	e._rise = (d.get("rise", []) as Array).duplicate()
	e._pit = float(d.get("pit", INF))
	e._secs = actor.rig_view().rig.duration(CLIP)
	e._shadow = null if bool(d.get("walks", false)) else actor.get_node_or_null("VisualRoot/Shadow") as Node2D
	if e._shadow != null: e._rest = [e._shadow.position, e._shadow.scale]
	actor.visual_root.modulate.a = 0.0
	actor.add_child(e)
	return true


## The enemy of this fight, after play() for the hero.
static func foe(actor: UnitActor, hero: UnitActor, fsm: BattleFSM) -> void:
	if not play(actor, fsm): return
	var e: UnitEntrance = of(actor)
	e._lead = of(hero)
	e._stands = (actor.rig_view().rig.meta.get("enter", {}) as Dictionary).get("still", []) as Array


static func busy(hud: BattleHUD) -> bool: return of(hud.hero_actor) != null or of(hud.enemy_actor) != null


## A tap: both are ready at once.
static func hurry(hud: BattleHUD) -> void:
	for a: UnitActor in [hud.hero_actor, hud.enemy_actor]: if of(a) != null: of(a).finish()


func _process(delta: float) -> void:
	if _stands.size() >= 3 and _wait > 0:   # not in foe(): the arena is still taking its children in then
		if _still == null: _still = FxFlip.play(_actor.get_parent(), str(_stands[0]), _actor.global_position, {"px": float(_stands[3]) if _stands.size() > 3 else 4.963, "z": 0, "loop": true})
		if _still != null: _still.position = _actor._home_pos + Vector2(float(_stands[1]), float(_stands[2])) + StandLine.drop(_actor.unit_id)   # the first frames still lay the arena out
	if is_instance_valid(_lead) and _lead._secs - _lead._t > OVERLAP and not _lead.is_queued_for_deletion(): return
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
	if is_instance_valid(_still): _still.queue_free()
	var there: Array[Node] = _sheets()
	_actor.set_pose(CLIP)
	if not _actor.is_player:
		var at: Vector2 = _actor.global_position
		FxLayers.play(_actor.get_parent().get_node_or_null("BattleJuiceController"), "state_%s_enter" % _actor.unit_id, {"hero": at, "enemy": at, "hero_node": _actor, "enemy_node": _actor})
	for n: Node in _sheets(): if not there.has(n): _mine.append(n)
	if _dark.size() == 4: _mine.append(FxLayers._dim(_actor.get_parent(), _dark))
	var dm: Node = get_tree().root.get_node_or_null("DataManager")
	if dm != null and _actor.is_player: _cues = SfxBank.layers(dm.call("get_audio_map") as Dictionary, _actor.unit_id, "", CLIP)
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
	if _rise.size() == 2 and _t >= float(_rise[0]):
		StepFx.dissolve(_actor, false, float(_rise[1]), StepFx.cfg("shadowStep"))
		_rise = []
	var off_px: Vector2 = _along(_path, _t)
	_actor.position = _actor._home_pos + off_px
	if _pit < INF: _cut(off_px.y)
	if _shadow != null:   # it stays on the floor, smaller the higher he is
		var up: float = maxf(0.0, -off_px.y)
		_shadow.position = (_rest[0] as Vector2) + Vector2(0.0, up / maxf(0.01, _actor.visual_root.scale.y))
		_shadow.scale = (_rest[1] as Vector2) * (1.0 - 0.45 * clampf(up / 375.0, 0.0, 1.0))


## He is below the stones by `down` px: only what stands over the edge of the pit is drawn.
func _cut(down: float) -> void:
	var v: Sprite2D = _actor.rig_view().view
	var full: Vector2 = v.texture.get_size()
	v.region_enabled = down > 0.0
	if _shadow != null: _shadow.visible = down <= 0.0
	if v.region_enabled: v.region_rect = Rect2(0.0, 0.0, full.x, clampf(-v.offset.y + (_pit - down) / maxf(0.01, _actor.visual_root.scale.y), 1.0, full.y))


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
		var am: Node = get_tree().root.get_node_or_null("AudioManager")
		if am != null and not _actor.is_player: (am.get("_enemy_sfx") as Node).call("drop")   # not by its class: that would be read before the autoloads are there
	var mine: bool = _actor.current_pose == CLIP
	_end()
	_actor.position = _actor._home_pos
	if mine: _actor.set_pose("idle")


func _end() -> void:
	_actor.visual_root.modulate.a = 1.0
	if _pit < INF: _cut(0.0)
	if _shadow != null: _shadow.position = _rest[0]; _shadow.scale = _rest[1]
	if is_instance_valid(_still): _still.queue_free()
	FxWarm.came_in(_actor.unit_id, not _actor.is_player)
	set_process(false)
	name = "EntranceDone"
	queue_free()
