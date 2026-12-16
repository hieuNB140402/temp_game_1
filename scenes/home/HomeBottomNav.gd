class_name HomeBottomNav
extends Control
## Bottom navigation: Shop | Hero | Home | Modes | Talents, each an icon over a caption; the Home tab is raised.

signal tab_pressed(tab_name: String)

const TABS: Array[Dictionary] = [
	{"id": "SHOP", "icon": "shop", "text": "SHOP"},
	{"id": "HERO", "icon": "helmet", "text": "HERO"},
	{"id": "HOME", "icon": "torii", "text": "HOME"},
	{"id": "MODES", "icon": "swords", "text": "MODES"},
	{"id": "TALENTS", "icon": "star", "text": "TALENTS"},
]

var _buttons: Dictionary = {}
var _row: HBoxContainer


func _ready() -> void:
	set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	offset_top = -UiKit.NAV_H
	var bg := ColorRect.new()
	bg.color = Color(0.045, 0.04, 0.07, 0.96)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	var line := ColorRect.new()
	line.color = Color(0.78, 0.55, 0.12)
	line.set_anchors_preset(Control.PRESET_TOP_WIDE)
	line.offset_bottom = 4.0
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(line)
	_row = HBoxContainer.new()
	_row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_row.add_theme_constant_override("separation", 8)
	add_child(_row)
	for tab: Dictionary in TABS:
		var b := HomeIconButton.new()
		b.name = "%sBtn" % str(tab["text"]).capitalize()
		b.icon_name = str(tab["icon"])
		b.caption = str(tab["text"])
		b.icon_px = 72
		b.font_size = 21
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.size_flags_vertical = Control.SIZE_EXPAND_FILL
		b.pressed.connect(func() -> void: tab_pressed.emit(str(tab["id"])))
		_row.add_child(b)
		_buttons[str(tab["id"])] = b
	apply_insets(0.0, 0.0, 0.0)
	set_active("HOME")


func apply_insets(bottom: float, left: float, right: float) -> void:
	offset_top = -UiKit.NAV_H - bottom
	_row.offset_top = 14.0
	_row.offset_bottom = -14.0 - bottom
	_row.offset_left = 12.0 + left
	_row.offset_right = -12.0 - right


func set_active(tab_id: String) -> void:
	for id: Variant in _buttons.keys():
		(_buttons[id] as HomeIconButton).set_selected(str(id) == tab_id)
