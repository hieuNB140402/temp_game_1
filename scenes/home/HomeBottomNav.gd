class_name HomeBottomNav
extends Control
## Bottom navigation: Shop | Hero | Home | Modes | Archive, each an icon over a caption on a riveted slate tab; the open
## tab is ember with a gold rim. HOME is the main one: wider, taller than the band, a larger picture with a light behind it.

signal tab_pressed(tab_name: String)

const TABS: Array[Dictionary] = [
	{"id": "SHOP", "icon": "nav_shop", "text": "SHOP"},
	{"id": "HERO", "icon": "nav_hero", "text": "HERO"},
	{"id": "HOME", "icon": "nav_home", "text": "HOME"},
	{"id": "MODES", "icon": "nav_modes", "text": "MODES"},
	{"id": "ARCHIVE", "icon": "nav_talents", "text": "ARCHIVE"},
]

const HEAD: float = 26.0        # how far HOME stands above the band
const QUIET := Color(0.8, 0.8, 0.86)   # the pictures of the other tabs while they are closed

var _buttons: Dictionary = {}
var _row: HBoxContainer


func _ready() -> void:
	set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	offset_top = -UiKit.NAV_H
	var band := HomeChrome.Band.new()
	band.top = false
	band.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	band.offset_top = HEAD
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
		var main: bool = str(tab["id"]) == "HOME"
		b.lit = main
		b.icon_px = 158 if main else 114
		b.font_size = 20 if main else 17
		b.size_flags_stretch_ratio = 1.3 if main else 1.0
		if not main: b.custom_minimum_size.y = UiKit.NAV_H - HEAD - 30.0
		b.frame_name = "slate"
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.size_flags_vertical = Control.SIZE_EXPAND_FILL if main else Control.SIZE_SHRINK_END
		b.pressed.connect(func() -> void: tab_pressed.emit(str(tab["id"])))
		_row.add_child(b)
		_buttons[str(tab["id"])] = b
	apply_insets(0.0, 0.0, 0.0)
	set_active("HOME")


func apply_insets(bottom: float, left: float, right: float) -> void:
	offset_top = -UiKit.NAV_H - bottom
	_row.offset_top = 2.0
	_row.offset_bottom = -12.0 - bottom
	_row.offset_left = 14.0 + left
	_row.offset_right = -14.0 - right


func set_active(tab_id: String) -> void:
	for id: Variant in _buttons.keys():
		var b: HomeIconButton = _buttons[id] as HomeIconButton
		b.set_selected(str(id) == tab_id)
		b.icon_view.modulate = Color.WHITE if b.lit or str(id) == tab_id else QUIET


## A reward waits in that tab.
func set_dot(tab_id: String, on: bool) -> void:
	(_buttons[tab_id] as HomeIconButton).dot.visible = on
