class_name HomeIconButton
extends Button
## Framed button: an icon in the middle, a small caption along the bottom edge (over the foot of the icon), an optional sub label and a red notification dot. `frame_name` is a
## ButtonKit family or role ("slate" is the Home hub's riveted frame): selected it is the ember nav tab, `set_ready` turns it gold;
## disabled, it shows the locked face and its icon and caption dim.

@export var icon_name: String = "gift"
@export var caption: String = ""
@export var icon_px: int = 72
@export var font_size: int = 22
@export var frame_name: String = "btn"
@export var caption_foot: float = 16.0   # the caption ends this far above the button's foot (the stone rim)

var icon_view: TextureRect
var sub_label: Label
var dot: TextureRect
var _selected: bool = false
var _ready_on: bool = false
var _sparks: Node


func _ready() -> void:
	text = ""
	focus_mode = Control.FOCUS_NONE
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_apply_frames()
	icon_view = UiKit.icon_rect(icon_name, icon_px)
	var ir: TextureRect = icon_view
	ir.set_anchors_preset(Control.PRESET_CENTER)
	var up: float = 0.0 if caption.is_empty() else float(font_size) * 0.55   # as near the middle as the caption lets it
	ir.offset_left = -icon_px * 0.5; ir.offset_right = icon_px * 0.5
	ir.offset_top = -icon_px * 0.5 - up; ir.offset_bottom = icon_px * 0.5 - up
	add_child(ir)
	var words := VBoxContainer.new()
	words.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	words.offset_left = 4.0; words.offset_right = -4.0; words.offset_bottom = -caption_foot
	words.alignment = BoxContainer.ALIGNMENT_END
	words.add_theme_constant_override("separation", -4)
	words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(words)
	if not caption.is_empty():
		var lbl := Label.new()
		lbl.text = caption
		lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		UiKit.style_label(lbl, font_size, UiKit.CREAM, 7)
		words.add_child(lbl)
	sub_label = Label.new()
	sub_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sub_label.visible = false
	UiKit.style_label(sub_label, maxi(16, font_size - 4), UiKit.GOLD, 4)
	words.add_child(sub_label)
	dot = RedDot.on(self, false)


func set_selected(on: bool) -> void:
	_selected = on
	_apply_frames()


## A reward waits behind this button: a gold frame with twinkles (slate frames only).
func set_ready(on: bool) -> void:
	if on == _ready_on:
		return
	_ready_on = on
	_apply_frames()
	if on:
		_sparks = UiLive.Twinkle.new()
		add_child(_sparks)
	elif _sparks != null:
		_sparks.queue_free()
		_sparks = null
		queue_redraw()


func set_sub_text(txt: String) -> void:
	sub_label.text = txt
	sub_label.visible = not txt.is_empty()


func _apply_frames() -> void:
	ButtonKit.set_faces(self, "nav_active" if _selected else ("gold" if _ready_on else frame_name))
