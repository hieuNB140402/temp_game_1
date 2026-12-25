class_name ArchiveStage
extends Panel
## The window in a sheet of the ARCHIVE where an enemy or a hero stands on the plinth between its candles (ArchiveEntry, ArchiveDrill).

const ACTOR_SCENE: PackedScene = preload("res://scenes/battle/UnitActor.tscn")
const FULL: float = 640.0   # the height of a window at which the figure has its common size

var _hole: Control
var _back: HomeScenery
var _front: HomeScenery
var _anchor: Node2D
var _actor: UnitActor
var _badge: Control
var _who: Label
var _show: float = 1.0


func _init() -> void:
	name = "Stage"
	_hole = ArchivePaper.window(self)
	_back = HomeScenery.new()
	_hole.add_child(_back)
	_anchor = Node2D.new()
	_hole.add_child(_anchor)
	_actor = ACTOR_SCENE.instantiate() as UnitActor
	_anchor.add_child(_actor)
	_front = HomeScenery.new()
	_front.front = true
	_hole.add_child(_front)
	_who = ArchiveArt.text("", 28, UiKit.CREAM)
	_who.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	_who.offset_top = 14.0; _who.offset_bottom = 60.0
	_hole.add_child(_who)
	resized.connect(_place)


func show_unit(section: String, id: String) -> void:
	var unit: Dictionary = ArchiveBook.unit(section, id)
	var rank: String = str(unit.get("rank", "B"))
	var foe: bool = section == "MONSTERS"
	_show = float(ArchiveBook.monster(id).get("show", 1.0)) if foe else 1.0
	_who.text = str(unit.get("title", {"B": "NORMAL ENEMY", "A": "ELITE", "S": "BOSS"}.get(rank, ""))) if foe else str(unit.get("archetype", ""))
	if _badge != null: _badge.queue_free()
	_badge = RankStyle.badge(rank, false, 72.0)
	_badge.position = Vector2(22.0, 22.0)
	add_child(_badge)
	_actor.setup_unit(id, not foe, false)
	_place()


func _place() -> void:
	var k: float = clampf(size.y / FULL, 0.72, 1.2)
	var at := Vector2(_hole.size.x * 0.5, _hole.size.y - 100.0 * k)
	var none: Array[Vector2] = []
	_anchor.position = at - Vector2(0.0, 6.0)
	_anchor.scale = Vector2.ONE * (_show * 1.32 * k)
	_back.place(at, 1.5 * k, none)
	_front.place(at, 1.5 * k, none)
