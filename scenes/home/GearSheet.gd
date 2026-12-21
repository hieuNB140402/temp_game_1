class_name GearSheet
extends Control
## The shell the Hero tab's dialogs and screens share (ItemDialog, StatsDialog, UpgradeScreen, MergeScreen): a dim backdrop and a
## gold-rimmed slate panel with a title. A dialog is a card in the middle (a tap outside closes it); a screen fills the safe
## area and has an X in its corner. `body` is the panel's column under the title.

signal closed

var body: VBoxContainer
var title_lbl: Label
var dim: ColorRect


func _build_dialog(title: String, width: float = 840.0) -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_make_dim()
	dim.gui_input.connect(func(ev: InputEvent) -> void:
		if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed:
			close())
	var card := PanelContainer.new()
	card.name = "Card"
	card.set_anchors_preset(Control.PRESET_CENTER)
	card.offset_left = -width * 0.5
	card.offset_right = width * 0.5
	card.offset_top = -1.0
	card.offset_bottom = 1.0
	card.grow_vertical = Control.GROW_DIRECTION_BOTH
	card.add_theme_stylebox_override("panel", HomeChrome.make("sheet"))
	add_child(card)
	body = _column(card, title, false)
	UiMotion.fade_in(self, 0.15)


func _build_screen(title: String) -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_make_dim()
	var frame := SafeFrame.new()   # clear of the notch and the bars, centred, at most 1080 wide
	frame.pad = Vector4(14.0, 14.0, 14.0, 14.0)
	add_child(frame)
	var panel := PanelContainer.new()
	panel.name = "Card"
	panel.add_theme_stylebox_override("panel", HomeChrome.make("sheet"))
	frame.add_child(panel)
	body = _column(panel, title, true)
	UiMotion.fade_in(self, 0.15)


func _make_dim() -> void:
	dim = ColorRect.new()
	dim.name = "Dim"
	dim.color = Color(0.02, 0.02, 0.04, 0.82)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)


func _column(panel: PanelContainer, title: String, with_x: bool) -> VBoxContainer:
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 16)
	panel.add_child(vb)
	var head := HBoxContainer.new()
	vb.add_child(head)
	title_lbl = Label.new()
	title_lbl.text = title
	title_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if with_x else HORIZONTAL_ALIGNMENT_CENTER
	title_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiKit.style_label(title_lbl, 40, UiKit.GOLD, 8)
	head.add_child(title_lbl)
	if with_x:
		var x: SlateButton = SlateButton.new().setup("X", "", "danger", 34)   # the corner X of every screen is Danger
		x.name = "CloseBtn"
		x.custom_minimum_size = Vector2(96.0, 96.0)
		x.pressed.connect(close)
		head.add_child(x)
	return vb


## A button of the sheet: `family` is a HomeChrome family (play, gold, slate, nav_active).
func _button(text_: String, family: String, height: float = 96.0, icon: String = "") -> SlateButton:
	var b: SlateButton = SlateButton.new().setup(text_, icon, family, 30)
	b.custom_minimum_size = Vector2(0.0, height)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return b


func _label(text_: String, size: int, col: Color) -> Label:
	var l := Label.new()
	l.text = text_
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiKit.style_label(l, size, col, 5)
	return l


func close() -> void:
	closed.emit()
	queue_free()
