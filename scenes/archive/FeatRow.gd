class_name FeatRow
extends Panel
## An achievement as a wide row: its picture, its name, what its tier asks, how far that is, the stones of its tiers and what the tier pays. Gilded while a
## reward waits; a check instead of the pay once every tier is claimed.

const HIGH: float = 196.0
const LEFT: float = 190.0

var _title: Label
var _ask: Label
var _count: Label
var _bar: ProgressBar
var _icon: TextureRect
var _stones: ArchiveKit.Stones
var _pay: HBoxContainer


func setup(id: String) -> FeatRow:
	var f: Dictionary = ArchiveBook.feat(id)
	var goals: Array = f["goals"] as Array
	var i: int = ArchiveFeats.tier(id)
	var goal: Dictionary = goals[i] as Dictionary
	var need: int = int(goal["need"])
	var have: int = ArchiveBook.progress(id, goal)
	name = "Row_%s" % id
	theme_type_variation = "Card"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(0.0, HIGH)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if not ArchiveBook.waiting(ArchiveFeats.SECTION, id).is_empty(): self_modulate = ArchiveKit.LIT
	_icon = ArchiveKit.icon(str(f.get("icon", "star")))
	_title = ArchiveKit.title(str(f["title"]), 38)
	_ask = ArchiveArt.text(Loc.t(str(f["text"])) % need, 27, UiKit.CREAM, false)
	_bar = ArchiveKit.bar(have, need)
	_count = ArchiveArt.text("%s / %s" % [UiKit.fmt_int(have), UiKit.fmt_int(need)], 28, UiKit.GOLD)
	_stones = ArchiveKit.Stones.new().show_tiers(goals.filter(func(g: Variant) -> bool: return ArchiveBook.is_reached(id, g as Dictionary)).size(), goals.size(), 5.0)
	_pay = HBoxContainer.new()
	_pay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pay.alignment = BoxContainer.ALIGNMENT_END
	_pay.add_theme_constant_override("separation", 8)
	if ArchiveBook.is_claimed(id, i): _pay.add_child(UiKit.icon_rect("check", 60))
	else:
		for c: String in ["gold", "gems"]:
			if int(goal.get(c, 0)) > 0: _pay.add_child(CostChip.new().setup(c, int(goal[c]), 26))
	for c: Control in [_icon, _title, _ask, _bar, _count, _stones, _pay]: add_child(c)
	resized.connect(_place)
	return self


func _place() -> void:
	var w: float = size.x
	if w < 400.0: return
	var y: float = (size.y - HIGH) * 0.5   # what is written stays in the middle of a taller row
	var side: float = 140.0 + y * 0.7
	ArchiveKit.put(_icon, 24.0 + (140.0 - side) * 0.5, (size.y - side) * 0.5, side, side)
	UiKit.fit_font(_title, w - LEFT - 200.0, 38, 24)
	ArchiveKit.put(_title, LEFT, y + 14.0, w - LEFT - 200.0, 50.0)
	UiKit.fit_font(_ask, w - LEFT - 200.0, 27, 20)
	ArchiveKit.put(_ask, LEFT, y + 64.0, w - LEFT - 200.0, 40.0)
	ArchiveKit.put(_stones, w - 26.0 - _stones.custom_minimum_size.x, y + 26.0, _stones.custom_minimum_size.x, 55.0)
	var pay: float = _pay.get_combined_minimum_size().x
	ArchiveKit.put(_pay, w - 26.0 - pay, y + 106.0, pay, 60.0)
	ArchiveKit.put(_count, w - 330.0 - 190.0, y + 112.0, 184.0, 48.0)
	ArchiveKit.put(_bar, LEFT + 4.0, y + 126.0, w - 520.0 - LEFT - 16.0, 20.0)
