class_name StageRoad
extends RunRail
## The road of the campaign on Home, over PLAY: five stages of a chapter as the plates of a run's bar (won ones checked, the finale a skull), each with its
## number. The one PLAY starts stands out; a tap on another open stage chooses it.

signal picked(ch: int, st: int)

const SHOWN: int = 5
const TALL: float = 122.0

var _stages: Array[Dictionary] = []   # {ch, st, won, open}
var _names: Array[Label] = []
var _held: int = -1   # the plate under the finger


func _init() -> void:
	super()
	name = "StageRoad"
	mouse_filter = Control.MOUSE_FILTER_STOP
	side = 74.0
	for i: int in range(SHOWN):
		var l := Label.new()
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(l)
		_names.append(l)
	resized.connect(_place)
	UiPress.paint(self, func(k: float) -> void:
		_dark = {_held: UiPress.shade(k)}; queue_redraw()
		for i: int in range(SHOWN): _names[i].modulate = _tint(i))


## The five stages round `ch`-`st`; `prog` is the save's progression, `all` every stage of the campaign in order.
func show_stage(ch: int, st: int, prog: Dictionary, all: Array) -> void:
	var of_chapter: Array = all.filter(func(s: Dictionary) -> bool: return int(s["chapter"]) == ch)
	var from: int = floori(float(st - 1) / float(SHOWN)) * SHOWN
	var cleared: Dictionary = prog.get("clearedStages", {}) as Dictionary
	var high := Vector2i(int(prog.get("highestChapter", 1)), int(prog.get("highestStage", 1)))
	_stages.clear(); kinds.clear()
	at = 0; _head = 0.0
	for s: Dictionary in of_chapter.slice(from, from + SHOWN):
		var n: int = int(s["stage"])
		var won_it: bool = cleared.has("%d:%d" % [ch, n])
		var open: bool = ch < high.x or (ch == high.x and n <= high.y)
		if n == st: at = _stages.size()
		if open: _head = float(_stages.size())
		kinds.append("WON" if won_it else ("BOSS" if bool(s.get("isBoss", false)) else "NORMAL"))
		_stages.append({"ch": ch, "st": n, "won": won_it, "open": open})
	for i: int in range(SHOWN):
		_names[i].visible = i < _stages.size()
		if not _names[i].visible: continue
		_names[i].text = "%d-%d" % [ch, int(_stages[i]["st"])]
		UiKit.style_label(_names[i], 26, UiKit.GOLD if i == at else (UiKit.CREAM if bool(_stages[i]["open"]) else Color("8d8d98")), 5)
	_place()


## The open stages in order ("list": [{"ch", "st"}]) and where the selected one stands ("idx").
static func places(prog: Dictionary, all: Array) -> Dictionary:
	var high := Vector2i(int(prog.get("highestChapter", 1)), int(prog.get("highestStage", 1)))
	var list: Array[Dictionary] = []
	var idx: int = 0
	for s: Dictionary in all:
		var ch: int = int(s.get("chapter", 1)); var st: int = int(s.get("stage", 1))
		if ch > high.x or (ch == high.x and st > high.y): continue
		if ch == int(prog.get("selectedChapter", 1)) and st == int(prog.get("selectedStage", 1)): idx = list.size()
		list.append({"ch": ch, "st": st})
	return {"list": list, "idx": idx}


func _place() -> void:
	for i: int in range(_stages.size()):
		_names[i].size = Vector2(120.0, 34.0)
		_names[i].position = Vector2(spot(float(i)).x - 60.0, TALL - 34.0)
	queue_redraw()


func spot(i: float) -> Vector2: return Vector2(super(i).x, side * 0.62)
func _is_done(i: int) -> bool: return bool(_stages[i]["won"]) and i != at
func _is_here(i: int) -> bool: return i == at


func _gui_input(e: InputEvent) -> void:
	var tap: InputEventMouseButton = e as InputEventMouseButton
	if tap == null or tap.button_index != MOUSE_BUTTON_LEFT: return
	if tap.pressed:
		UiTap.hold(self); _held = _under(tap.position)
		if _held >= 0: UiPress.down(self)
		return
	UiTap.let_go(self); UiPress.up(self)
	if tap.canceled or not Rect2(Vector2.ZERO, size).has_point(tap.position): return
	var i: int = _under(tap.position)
	if i >= 0: picked.emit(int(_stages[i]["ch"]), int(_stages[i]["st"]))


## The plate at `p` that a tap would choose, or -1.
func _under(p: Vector2) -> int:
	for i: int in range(_stages.size()):
		if absf(p.x - spot(float(i)).x) < side * 0.8 and bool(_stages[i]["open"]) and i != at: return i
	return -1
