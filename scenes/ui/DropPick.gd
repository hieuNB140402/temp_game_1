class_name DropPick
extends Button
## A choice from a list that drops down (the language in the settings): the closed row shows what is picked; a tap drops the list over the screen under it, and
## the list scrolls when it is longer than the room below. A tap beside it closes it. `apply(index)` runs when another one is picked.

const HEIGHT: float = 112.0
const ROW: float = 100.0
const PAD: float = 24.0   # clear of the frame and its golden line

var options: Array[String] = []
var picked: int = 0
var list: Control   # the open list, null while it is shut

var _label: Label
var _arrow: TextureRect
var _apply: Callable


static func make(icon_name: String, new_options: Array[String], start: int, apply: Callable) -> DropPick:
	var d := DropPick.new()
	d.options = new_options
	d._apply = apply
	d.focus_mode = Control.FOCUS_NONE
	d.custom_minimum_size = Vector2(0.0, HEIGHT)
	ButtonKit.card(d, "the closed row of a list that drops down")
	for state: String in ["normal", "hover", "pressed", "hover_pressed"]: d.add_theme_stylebox_override(state, StoneFrame.make("slot"))
	d.button_down.connect(func() -> void: d.modulate = Color(0.72, 0.72, 0.78))
	d.button_up.connect(func() -> void: d.modulate = Color.WHITE)
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 26.0; hb.offset_right = -30.0
	hb.add_theme_constant_override("separation", 22)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	d.add_child(hb)
	hb.add_child(UiKit.icon_rect(icon_name, 72))
	d._label = _words("", UiTokens.GOLD_LIGHT)
	hb.add_child(d._label)
	d._arrow = TextureRect.new()
	d._arrow.texture = UiKit.chevron(1)
	d._arrow.texture_filter = UiKit.ICON_FILTER
	d._arrow.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	d._arrow.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	d._arrow.size = Vector2(44.0, 44.0)
	d._arrow.pivot_offset = Vector2(22.0, 22.0)
	d._arrow.rotation = PI * 0.5
	d._arrow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var holder := Control.new()   # a container would set the arrow's rotation back to 0
	holder.custom_minimum_size = Vector2(44.0, 44.0)
	holder.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.add_child(d._arrow)
	hb.add_child(holder)
	d._show(start)
	d.pressed.connect(d.toggle)
	d.visibility_changed.connect(func() -> void:   # the dialog was closed under the open list
		if not d.is_visible_in_tree(): d.shut())
	return d


static func _words(text_: String, col: Color) -> Label:
	var l: Label = ArchiveArt.text(text_, 44, col, false)
	UiTokens.style(l, "title", col)
	l.add_theme_font_size_override("font_size", 44)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


func _show(i: int) -> void:
	picked = i
	_label.text = options[i] if i >= 0 and i < options.size() else ""


func toggle() -> void:
	if list != null: shut()
	else: _open()


func shut() -> void:
	if list != null: list.queue_free()
	list = null
	_arrow.rotation = PI * 0.5


func _exit_tree() -> void: shut()


## The list lies over the whole screen, so that a tap beside it only closes it.
func _open() -> void:
	var host: Control = self
	while host.get_parent() is Control: host = host.get_parent() as Control
	list = Control.new()
	list.name = "DropList"
	list.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	list.gui_input.connect(func(ev: InputEvent) -> void:
		if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed: shut())
	host.add_child(list)
	_arrow.rotation = -PI * 0.5
	var at: Rect2 = Rect2(host.get_global_transform().affine_inverse() * global_position, size)
	var panel := PanelContainer.new()
	panel.name = "Card"
	panel.add_theme_stylebox_override("panel", StoneFrame.make("card_on").pad(PAD, PAD, PAD))
	var room: float = host.size.y - at.end.y - 28.0
	var need: float = ROW * float(options.size()) + PAD * 2.0
	panel.position = Vector2(at.position.x, at.end.y + 6.0)
	panel.size = Vector2(at.size.x, minf(need, maxf(room, ROW * 2.0 + PAD * 2.0)))
	list.add_child(panel)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 0)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for i: int in options.size(): col.add_child(_row(i))
	panel.add_child(StoneScroll.make(col) if need > panel.size.y else col)
	UiMotion.fade_in(list, 0.12)


func _row(i: int) -> Button:
	var on: bool = i == picked
	var b := Button.new()
	b.name = "Option%d" % i
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0.0, ROW)
	b.set_meta(&"btn_selected", on)
	ButtonKit.card(b, "a row of a list that drops down")
	for state: String in ["normal", "hover", "pressed", "hover_pressed"]:
		var face := StyleBoxFlat.new()
		face.bg_color = Color("3a2a14") if on else (Color("2c2830") if state.contains("pressed") else Color(0.0, 0.0, 0.0, 0.0))
		b.add_theme_stylebox_override(state, face)
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 16.0; hb.offset_right = -14.0
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(hb)
	hb.add_child(_words(options[i], UiTokens.GOLD_LIGHT if on else UiKit.CREAM))
	if on: hb.add_child(UiKit.icon_rect("check", 52))
	b.pressed.connect(func() -> void:
		shut()
		if i == picked: return
		_show(i)
		_apply.call(i))
	return b
