class_name HomeBottomNav
extends Control
## Bottom navigation: Shop | Hero | Home | Modes | Talents, each an icon over a caption on a riveted slate tab; the open
## tab is ember with a gold rim.

signal tab_pressed(tab_name: String)

const TABS: Array[Dictionary] = [
	{"id": "SHOP", "icon": "nav_shop", "text": "SHOP"},
	{"id": "HERO", "icon": "nav_hero", "text": "HERO"},
	{"id": "HOME", "icon": "nav_home", "text": "HOME"},
	{"id": "MODES", "icon": "nav_modes", "text": "MODES"},
	{"id": "TALENTS", "icon": "nav_talents", "text": "TALENTS"},
]

var _buttons: Dictionary = {}
var _row: HBoxContainer


func _ready() -> void:
	set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	offset_top = -UiKit.NAV_H
	var band := HomeChrome.Band.new()
	band.top = false
	band.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(band)
	_row = HBoxContainer.new()
	_row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_row.add_theme_constant_override("separation", 8)
	add_child(_row)
	for tab: Dictionary in TABS:
		var b := HomeIconButton.new()
		b.name = "%sBtn" % str(tab["text"]).capitalize()
		b.icon_name = str(tab["icon"])
		b.caption = str(tab["text"])
		b.icon_px = 114
		b.font_size = 20
		b.frame_name = "slate"
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.size_flags_vertical = Control.SIZE_EXPAND_FILL
		b.pressed.connect(func() -> void: tab_pressed.emit(str(tab["id"])))
		_row.add_child(b)
		_buttons[str(tab["id"])] = b
	apply_insets(0.0, 0.0, 0.0)
	set_active("HOME")


func apply_insets(bottom: float, left: float, right: float) -> void:
	offset_top = -UiKit.NAV_H - bottom
	_row.offset_top = 18.0
	_row.offset_bottom = -12.0 - bottom
	_row.offset_left = 14.0 + left
	_row.offset_right = -14.0 - right


func set_active(tab_id: String) -> void:
	for id: Variant in _buttons.keys():
		(_buttons[id] as HomeIconButton).set_selected(str(id) == tab_id)
