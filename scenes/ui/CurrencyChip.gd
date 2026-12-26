class_name CurrencyChip
extends PanelContainer
## Top-bar currency chip: a pixel icon (or any Control), a value label and, when `plus`, the green "+" badge
## at its end (HomeTopBar lays the touch target over the whole chip).

var value_label: Label
var plus_badge: Control
var short: bool = false   # 1.2M instead of 1,234,567 (the top bar)


func setup(icon_control: Control, value_color: Color, plus: bool = false) -> CurrencyChip:
	add_theme_stylebox_override("panel", HomeChrome.make("chip"))
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 6)
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	add_child(hb)
	hb.add_child(icon_control)
	value_label = Label.new()
	value_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	value_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	value_label.clip_text = true
	UiTokens.style(value_label, "number", value_color)
	hb.add_child(value_label)
	if plus:
		plus_badge = HomeChrome.Plus.new()
		hb.add_child(plus_badge)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return self


func set_value(txt: String) -> void:
	value_label.text = txt


func show_amount(n: int) -> void: set_value(UiKit.fmt_short(n) if short else UiKit.fmt_int(n))
