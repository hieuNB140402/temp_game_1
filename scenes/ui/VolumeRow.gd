class_name VolumeRow
extends HBoxContainer
## One sound volume without words (the settings on Home, the pause of a fight): its icon on a small stone tile and the slider beside it. A tap on the icon turns
## it off, a second tap brings back what it was; while it is off the icon is dark and crossed out.

const TILE: float = 108.0

var slider: HSlider
var tile: Button

var _icon: TextureRect
var _cross: Control
var _before: float = 1.0   # what a second tap brings back
var _apply: Callable


static func make(icon_name: String, start: float, apply: Callable) -> VolumeRow:
	var row := VolumeRow.new()
	row._apply = apply
	row.add_theme_constant_override("separation", 26)
	row.tile = Button.new()
	row.tile.name = "MuteBtn"
	row.tile.focus_mode = Control.FOCUS_NONE
	row.tile.custom_minimum_size = Vector2(TILE, TILE)
	ButtonKit.card(row.tile, "an icon on a stone tile: it turns the sound off and on")
	for state: String in ["normal", "hover", "pressed", "hover_pressed"]: row.tile.add_theme_stylebox_override(state, StoneFrame.make("slot"))
	row.tile.button_down.connect(func() -> void: row.tile.modulate = Color(0.72, 0.72, 0.78))
	row.tile.button_up.connect(func() -> void: row.tile.modulate = Color.WHITE)
	row.tile.pressed.connect(row.toggle)
	row.add_child(row.tile)
	row._icon = UiKit.icon_rect(icon_name, 72)
	row._icon.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 18)
	row.tile.add_child(row._icon)
	row._cross = Cross.new()
	row._cross.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	row._cross.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.tile.add_child(row._cross)
	row.slider = HSlider.new()
	row.slider.max_value = 100.0
	row.slider.step = 1.0
	row.slider.custom_minimum_size = Vector2(0.0, 64.0)
	row.slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(row.slider)
	row.show_volume(start)
	row.slider.value_changed.connect(func(v: float) -> void:
		row._look()
		row._apply.call(v / 100.0))
	return row


## Shows a volume (0..1) without applying it.
func show_volume(v: float) -> void:
	slider.set_value_no_signal(v * 100.0)
	_look()


func toggle() -> void:
	if slider.value > 0.0:
		_before = slider.value / 100.0
		slider.value = 0.0
	else: slider.value = _before * 100.0


func _look() -> void:
	var on: bool = slider.value > 0.0
	_icon.modulate = Color.WHITE if on else Color(0.42, 0.42, 0.48)
	_cross.visible = not on


## A slanted red stroke over the icon, in the pixels of the interface.
class Cross extends Control:
	func _draw() -> void:
		var n: int = 13
		var at: Vector2 = size * 0.5 - Vector2.ONE * 2.0 * float(n)
		for i: int in range(n):
			draw_rect(Rect2(at + Vector2(4.0 * i - 4.0, 4.0 * i - 2.0), Vector2(12.0, 8.0)), Color("1a0706"))
		for i: int in range(n):
			draw_rect(Rect2(at + Vector2(4.0 * i - 2.0, 4.0 * i), Vector2(8.0, 4.0)), Color("d8402c"))
