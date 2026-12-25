class_name RelicCell
extends Button
## One Relic as a square cell of the Relic screen: its picture in a frame of its rarity (COMMON white, RARE blue, EPIC violet), its level, and the
## number of the slot it is worn in. A Relic not found yet is a dark shape; a slot may also be empty, or closed with what opens it.

const TONES: Dictionary = {"COMMON": "R", "RARE": "SR", "EPIC": "EPIC"}
const NOT_FOUND: Color = Color(0.13, 0.13, 0.16)

var relic_id: String = ""

var _tone: String = "EMPTY"
var _selected: bool = false
var _icon: TextureRect
var _level: Label
var _foot: Label
var _badge: PanelContainer
var _mark: Label


func _init() -> void:
	focus_mode = Control.FOCUS_NONE
	ButtonKit.card(self, "a Relic tile: its rim is the rarity")
	_icon = UiKit.icon_rect("star", 120)
	_icon.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_icon.anchor_left = 0.18; _icon.anchor_right = 0.82; _icon.anchor_top = 0.15; _icon.anchor_bottom = 0.79
	_icon.custom_minimum_size = Vector2.ZERO
	add_child(_icon)
	_level = ArchiveArt.text("", 24, UiKit.CREAM, false)
	_level.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_level.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_level.offset_right = -20.0; _level.offset_top = -46.0; _level.offset_bottom = -12.0
	add_child(_level)
	_foot = ArchiveArt.text("", 18, UiTokens.TEXT_MUTED, true, true)
	_foot.name = "Foot"
	_foot.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_foot.offset_left = 20.0; _foot.offset_right = -20.0; _foot.offset_top = -80.0; _foot.offset_bottom = -26.0
	_foot.add_theme_constant_override("line_spacing", -5)
	add_child(_foot)
	_badge = PanelContainer.new()
	_badge.position = Vector2(8.0, 8.0)
	_badge.custom_minimum_size = Vector2(34.0, 32.0)
	_badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_badge.add_theme_stylebox_override("panel", HomeChrome.make("badge"))
	_mark = ArchiveArt.text("", 22, Color("fff3d0"))
	_badge.add_child(_mark)
	add_child(_badge)
	set_free(true)


## `worn_in` is the slot it is worn in, or -1.
func set_relic(id: String, worn_in: int) -> void:
	var d: Dictionary = RelicVault.def(id)
	var lvl: int = RelicVault.level(id)
	relic_id = id
	_show(str(d.get("icon", "star")), Color.WHITE if lvl > 0 else NOT_FOUND, "Lv.%d" % lvl if lvl > 0 else "", "", str(worn_in + 1) if worn_in >= 0 else "")
	_tone = str(TONES.get(str(d.get("rarity", "COMMON")), "R")) if lvl > 0 else "EMPTY"
	_apply()


## A slot with nothing in it: open, or closed with what opens it.
func set_free(open: bool, how: String = "") -> void:
	relic_id = ""
	_show("star" if open else "lock", Color(1.0, 1.0, 1.0, 0.25 if open else 0.6), "", "" if open else how, "")
	_tone = "EMPTY"
	_apply()


func _show(icon_name: String, tint: Color, level: String, foot: String, mark: String) -> void:
	_icon.texture = UiKit.big_icon(icon_name)
	_icon.modulate = tint
	_icon.anchor_bottom = 0.79 if foot.is_empty() else 0.56
	_level.text = level
	_foot.text = foot
	_mark.text = mark
	_badge.visible = not mark.is_empty()


func set_selected(on: bool) -> void:
	if on == _selected: return
	_selected = on
	_apply()


func _apply() -> void:
	HomeChrome.cell_states(self, _tone, _selected)
