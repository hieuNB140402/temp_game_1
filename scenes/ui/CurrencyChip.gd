class_name CurrencyChip
extends PanelContainer
## Top-bar currency chip: a pixel icon (or any Control), a value label and, when `plus`, the green "+" badge
## at its end (HomeTopBar lays the touch target over the whole chip). The number is never cut: the chip asks for the room it needs, and four chips
## with the widest numbers (88.8M, a running Torch clock) fit side by side in 1080 (test_amounts holds them to it).

const NUMBER_PX: int = 36
const SIDE: float = 16.0   # from the chip's edge to its picture and its "+"

var value_label: Label
var plus_badge: Control


func setup(icon_control: Control, value_color: Color, plus: bool = false) -> CurrencyChip:
	var box: ChamferBox = HomeChrome.make("chip")
	box.content_margin_left = SIDE; box.content_margin_right = SIDE
	add_theme_stylebox_override("panel", box)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 6)
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	add_child(hb)
	hb.add_child(icon_control)
	value_label = Label.new()
	value_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	value_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiTokens.style(value_label, "number", value_color)
	value_label.add_theme_font_size_override("font_size", NUMBER_PX)
	hb.add_child(value_label)
	if plus:
		plus_badge = HomeChrome.Plus.new()
		hb.add_child(plus_badge)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return self


func set_value(txt: String) -> void:
	value_label.text = txt


func show_amount(n: int) -> void: set_value(UiKit.fmt_short(n))
