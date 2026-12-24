class_name TodayStrip
extends PanelContainer
## Home, between DAILY and QUESTS: what is left to do today. One button for each mode that comes back by itself (the Treasure Hunt's maps, the
## Bounties, the Trial Tower's tries): its picture and how many are left, a check when nothing is, a lock and the stage that opens it
## before that. The numbers are the modes' own (TreasureRun, BountyRun, TrialRun); nothing is stored here.

signal picked(mode: String)

const CELLS: Dictionary = {"TREASURE": ["chest", "TREASURE"], "BOUNTY": ["skull", "BOUNTY"], "TRIAL": ["hourglass", "TOWER"]}   # mode -> icon, caption
const DONE_COL: Color = Color(0.6, 0.62, 0.68)
const TICK_SEC: float = 20.0

var cells: Dictionary = {}   # mode -> its button
var _head: Label
var _counts: Dictionary = {}
var _marks: Dictionary = {}


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_theme_stylebox_override("panel", HomeChrome.make("plate"))
	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 4)
	add_child(vb)
	_head = _label("", 22, UiKit.GOLD)
	vb.add_child(_head)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	vb.add_child(row)
	for mode: String in CELLS: row.add_child(_cell(mode))
	for c: Control in [vb, row]: c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tick := Timer.new()
	tick.wait_time = TICK_SEC
	tick.autostart = true
	tick.timeout.connect(func() -> void: if is_visible_in_tree(): refresh())
	add_child(tick)
	refresh()


func _cell(mode: String) -> Button:
	var b := Button.new()
	b.name = "Today_%s" % mode
	b.focus_mode = Control.FOCUS_NONE
	HomeChrome.states(b, "slate")
	b.custom_minimum_size = Vector2(0.0, 104.0)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.pressed.connect(func() -> void: picked.emit(mode))
	var vb := VBoxContainer.new()
	vb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vb.offset_top = 10.0; vb.offset_bottom = -12.0
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", -2)
	b.add_child(vb)
	var hb := HBoxContainer.new()
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_theme_constant_override("separation", 8)
	vb.add_child(hb)
	hb.add_child(UiKit.icon_rect(str((CELLS[mode] as Array)[0]), 50))
	_counts[mode] = _label("", 30, UiKit.CREAM)
	hb.add_child(_counts[mode] as Label)
	_marks[mode] = UiKit.icon_rect("check", 34)
	hb.add_child(_marks[mode] as Control)
	vb.add_child(_label(str((CELLS[mode] as Array)[1]), 18, UiKit.CREAM))
	for c: Control in [vb, hb]: c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cells[mode] = b
	return b


func _label(text: String, px: int, col: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(l, px, col, 5)
	return l


## How many of `mode` are left: -1 while it is locked.
static func left(mode: String) -> int:
	if not ModeCatalog.is_open(mode): return -1
	match mode:
		"TREASURE": return TreasureRun.maps_left() + (1 if TreasureRun.in_progress() else 0)
		"BOUNTY": return BountyRun.count() - BountyRun.claimed_count()
		"TRIAL": return 0 if TrialRun.next_floor() > TrialRun.floors() else maxi(0, TrialRun.tries_left())
	return 0


func refresh() -> void:
	_head.text = Loc.t("TODAY  •  NEW IN %s") % TreasureRun.new_day_text()
	for mode: String in CELLS:
		var n: int = left(mode)
		var l: Label = _counts[mode] as Label
		var mark: TextureRect = _marks[mode] as TextureRect
		l.text = "×%d" % n if n > 0 else (stage_of(mode) if n < 0 else "")
		l.add_theme_font_size_override("font_size", 30 if n > 0 else 24)
		mark.visible = n <= 0
		mark.texture = UiKit.icon("lock" if n < 0 else "check")
		(cells[mode] as Button).get_child(0).set("modulate", Color.WHITE if n > 0 else DONE_COL)


## The stage that opens a mode, "1-5".
static func stage_of(mode: String) -> String:
	return str(((ModeCatalog.cfg().get("unlocks", {}) as Dictionary).get(mode, {}) as Dictionary).get("stage", "")).replace(":", "-")
