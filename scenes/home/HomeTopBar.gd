class_name HomeTopBar
extends Control
## Home top bar: Gold / Gems / Hell Ember chips and the settings gear (on every other screen it goes and BACK stands at the left end) on a riveted band (keys are not shown here: the owner took
## that chip off, 2026-12-21). Gold and Gems carry a green "+": the whole chip is its touch target (`plus_pressed`, the
## watch-an-ad dialog of that currency).

signal settings_pressed
signal home_pressed
signal plus_pressed(currency: String)

const PLUS_H: float = 100.0

var gold_chip: CurrencyChip
var gems_chip: CurrencyChip
var ember_chip: CurrencyChip
var settings_btn: HomeIconButton
var back_btn: Button
var _row: HBoxContainer
var _taps: Dictionary = {}   # currency -> the chip's touch target


func _ready() -> void:
	set_anchors_preset(Control.PRESET_TOP_WIDE)
	offset_bottom = UiKit.TOP_H
	var band := HomeChrome.Band.new()
	band.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(band)
	_row = HBoxContainer.new()
	_row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_row.add_theme_constant_override("separation", 10)
	add_child(_row)
	gold_chip = CurrencyChip.new().setup(UiKit.icon_rect("coin", 48), Color(1.0, 0.88, 0.45), true)
	gems_chip = CurrencyChip.new().setup(UiKit.icon_rect("gem", 48), UiKit.CYAN, true)
	ember_chip = CurrencyChip.new().setup(UiKit.currency_icon("hellEmber", 48), UiKit.EMBER)
	for pair: Array in [[gold_chip, 1.4], [gems_chip, 1.2], [ember_chip, 0.9]]:
		var chip: CurrencyChip = pair[0] as CurrencyChip
		chip.custom_minimum_size = Vector2(0.0, 76.0)
		chip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		chip.size_flags_stretch_ratio = float(pair[1])
		_row.add_child(chip)
	settings_btn = _corner("SettingsBtn", "gear", 56, settings_pressed)
	back_btn = HomeChrome.arrow(-1, "BackBtn")
	back_btn.custom_minimum_size = Vector2(96.0, 96.0)
	back_btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	back_btn.pressed.connect(func() -> void: home_pressed.emit())
	_row.add_child(back_btn)
	_row.move_child(back_btn, 0)
	set_away(false)
	_plus_target(gold_chip, "gold", "GoldPlusBtn")
	_plus_target(gems_chip, "gems", "GemsPlusBtn")
	apply_insets(0.0, 0.0, 0.0)


func _corner(node_name: String, icon: String, px: int, sig: Signal) -> HomeIconButton:
	var b := HomeIconButton.new()
	b.name = node_name
	b.icon_name = icon
	b.icon_px = px
	b.frame_name = "slate"
	b.custom_minimum_size = Vector2(96.0, 96.0)
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.pressed.connect(func() -> void: sig.emit())
	_row.add_child(b)
	return b


## On a screen other than Home: BACK at the left end instead of the settings at the right.
func set_away(away: bool) -> void:
	settings_btn.visible = not away
	back_btn.visible = away


## An unseen button over the whole chip (a "+" alone would be too small to hit); it dims the chip while held.
func _plus_target(chip: CurrencyChip, currency: String, node_name: String) -> void:
	var b := Button.new()
	b.name = node_name
	b.focus_mode = Control.FOCUS_NONE
	b.set_meta(&"btn_accent", Color("4fc143"))   # the green "+" is the owner's mock-up: a deliberate accent, not a role
	for st: String in ["normal", "hover", "pressed", "disabled", "focus"]:
		b.add_theme_stylebox_override(st, StyleBoxEmpty.new())
	b.button_down.connect(func() -> void: chip.modulate = Color(0.75, 0.75, 0.8))
	b.button_up.connect(func() -> void: chip.modulate = Color.WHITE)
	b.pressed.connect(func() -> void:
		UiMotion.pulse(chip.plus_badge, 0.2)
		plus_pressed.emit(currency))
	add_child(b)
	_taps[currency] = b
	chip.item_rect_changed.connect(_place_taps)


func _place_taps() -> void:
	for pair: Array in [[gold_chip, "gold"], [gems_chip, "gems"]]:
		var chip: CurrencyChip = pair[0] as CurrencyChip
		var b: Button = _taps.get(pair[1]) as Button
		if b == null:
			continue
		var r: Rect2 = Rect2(chip.global_position - global_position, chip.size)
		b.position = Vector2(r.position.x, r.get_center().y - PLUS_H * 0.5).round()
		b.size = Vector2(r.size.x, PLUS_H)


func apply_insets(top: float, left: float, right: float) -> void:
	offset_bottom = UiKit.TOP_H + top
	_row.offset_top = 22.0 + top
	_row.offset_bottom = -26.0
	_row.offset_left = 22.0 + left
	_row.offset_right = -22.0 - right
	_place_taps.call_deferred()


func set_currencies(c: Dictionary) -> void:
	gold_chip.set_value(UiKit.fmt_int(int(c.get("gold", 0))))
	gems_chip.set_value(UiKit.fmt_int(int(c.get("gems", 0))))
	ember_chip.set_value(UiKit.fmt_int(int(c.get("hellEmber", 0))))
