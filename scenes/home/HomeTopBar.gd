class_name HomeTopBar
extends Control
## Home top bar: Gold / Gems / Keys / Hell Ember chips and the settings gear.

signal settings_pressed

var gold_chip: CurrencyChip
var gems_chip: CurrencyChip
var keys_chip: CurrencyChip
var ember_chip: CurrencyChip
var settings_btn: HomeIconButton
var _row: HBoxContainer


func _ready() -> void:
	set_anchors_preset(Control.PRESET_TOP_WIDE)
	offset_bottom = UiKit.TOP_H
	var bg := ColorRect.new()
	bg.color = Color(0.045, 0.04, 0.07, 0.94)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	var line := ColorRect.new()
	line.color = Color(0.78, 0.55, 0.12)
	line.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	line.offset_top = -5.0
	line.offset_bottom = -2.0
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(line)
	var shade := ColorRect.new()
	shade.color = Color(0.0, 0.0, 0.0, 0.55)
	shade.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	shade.offset_top = -2.0
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	_row = HBoxContainer.new()
	_row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_row.add_theme_constant_override("separation", 10)
	add_child(_row)
	gold_chip = CurrencyChip.new().setup(UiKit.icon_rect("coin", 48), Color(1.0, 0.88, 0.45))
	gems_chip = CurrencyChip.new().setup(UiKit.icon_rect("gem", 48), UiKit.CYAN)
	keys_chip = CurrencyChip.new().setup(UiKit.icon_rect("key", 48), UiKit.CREAM)
	ember_chip = CurrencyChip.new().setup(_ember_icon(), UiKit.EMBER)
	for chip: CurrencyChip in [gold_chip, gems_chip, keys_chip, ember_chip]:
		chip.custom_minimum_size = Vector2(0.0, 76.0)
		chip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		_row.add_child(chip)
	settings_btn = HomeIconButton.new()
	settings_btn.icon_name = "gear"
	settings_btn.icon_px = 48
	settings_btn.custom_minimum_size = Vector2(96.0, 96.0)
	settings_btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	settings_btn.pressed.connect(func() -> void: settings_pressed.emit())
	_row.add_child(settings_btn)
	apply_insets(0.0, 0.0, 0.0)


func _ember_icon() -> Control:
	var e := EmberIcon.new()
	e.custom_minimum_size = Vector2(48.0, 48.0)
	return e


func apply_insets(top: float, left: float, right: float) -> void:
	offset_bottom = UiKit.TOP_H + top
	_row.offset_top = 24.0 + top
	_row.offset_bottom = -24.0
	_row.offset_left = 20.0 + left
	_row.offset_right = -20.0 - right


func set_currencies(c: Dictionary) -> void:
	gold_chip.set_value(str(int(c.get("gold", 0))))
	gems_chip.set_value(str(int(c.get("gems", 0))))
	keys_chip.set_value("%d/%d" % [int(c.get("standardKeys", 0)), int(c.get("goldenKeys", 0))])
	ember_chip.set_value(str(int(c.get("hellEmber", 0))))
