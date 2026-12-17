class_name PauseMenu
extends Control
## The pause button (top centre of the battle HUD) and its dialog: resume, music and effects volume, exit to home (after a confirmation).
## Pausing stops the whole battle (the tree is paused); the music goes on so the sliders can be heard. Android's back button and Esc open and close it.

signal exit_confirmed

const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")

var button: Button
var available: bool = true
var _overlay: ColorRect
var _card: PanelContainer
var _main: VBoxContainer
var _confirm: VBoxContainer
var _music: HSlider
var _sfx: HSlider


static func attach(hud: CanvasLayer) -> PauseMenu:
	var menu: PauseMenu = PauseMenu.new()
	menu.name = "PauseMenu"
	hud.add_child(menu)
	return menu


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	mouse_filter = Control.MOUSE_FILTER_IGNORE   # sized to the viewport by place()
	button = Button.new()
	button.name = "PauseBtn"
	button.focus_mode = Control.FOCUS_NONE
	button.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	for state: String in ["normal", "hover", "pressed", "disabled"]:
		button.add_theme_stylebox_override(state, UiKit.frame_box("btn_press" if state in ["pressed", "disabled"] else "btn"))
	var icon: TextureRect = TextureRect.new()
	icon.texture = _pause_texture()
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	icon.offset_left = 22.0
	icon.offset_right = -22.0
	icon.offset_top = 18.0
	icon.offset_bottom = -22.0
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.add_child(icon)
	button.pressed.connect(open)
	add_child(button)
	_build_dialog()


## Called by HudLayout: covers the viewport (a Control under a CanvasLayer is not sized by anchors), positions the button and sizes the dialog.
func place(vp: Vector2, pos: Vector2, size_px: float) -> void:
	if button == null:
		return
	position = Vector2.ZERO
	size = vp
	button.anchor_left = 0.0
	button.anchor_right = 0.0
	button.anchor_top = 0.0
	button.anchor_bottom = 0.0
	button.offset_left = pos.x
	button.offset_top = pos.y
	button.offset_right = pos.x + size_px
	button.offset_bottom = pos.y + size_px
	_card.custom_minimum_size = Vector2(minf(vp.x * 0.84, 780.0), 0.0)


## The button is only there while the battle can be paused (not on the revive / victory / defeat dialogs).
func set_available(on: bool) -> void:
	available = on
	if button != null:
		button.visible = on


func open() -> void:
	if not available or _overlay.visible:
		return
	_show_main()
	_overlay.visible = true
	get_tree().paused = true


func close() -> void:
	if not _overlay.visible:
		return
	_audio().call("save_volumes")
	_overlay.visible = false
	get_tree().paused = false


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		if _overlay.visible:
			close()
		else:
			open()
		get_viewport().set_input_as_handled()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		if _overlay.visible:
			close()
		else:
			open()


func _build_dialog() -> void:
	_overlay = ColorRect.new()
	_overlay.name = "Overlay"
	_overlay.color = Color(0.0, 0.0, 0.0, 0.68)
	_overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	_overlay.visible = false
	add_child(_overlay)
	var center: CenterContainer = CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	_overlay.add_child(center)
	_card = PanelContainer.new()
	_card.add_theme_stylebox_override("panel", UiKit.frame_box("panel"))
	center.add_child(_card)
	var margin: MarginContainer = MarginContainer.new()
	for side: String in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 36)
	_card.add_child(margin)
	var holder: VBoxContainer = VBoxContainer.new()
	margin.add_child(holder)
	_main = VBoxContainer.new()
	_main.add_theme_constant_override("separation", 26)
	holder.add_child(_main)
	_main.add_child(_title("PAUSED"))
	_music = _slider_row(_main, "MUSIC", float(_audio().get("music_volume")), func(v: float) -> void: _audio().call("set_music_volume", v))
	_sfx = _slider_row(_main, "EFFECTS", float(_audio().get("sfx_volume")), func(v: float) -> void: _audio().call("set_sfx_volume", v))
	_sfx.drag_ended.connect(func(_changed: bool) -> void: _audio().call("play_sfx", "sfx_ui_click"))
	var resume: Button = ThemeHelper.make_modal_button("RESUME", Color(1.0, 0.84, 0.36), 92, 32)
	resume.pressed.connect(close)
	_main.add_child(resume)
	var leave: Button = ThemeHelper.make_modal_button("EXIT TO HOME", Color(0.95, 0.36, 0.38), 92, 30)
	leave.pressed.connect(_show_confirm)
	_main.add_child(leave)
	_confirm = VBoxContainer.new()
	_confirm.add_theme_constant_override("separation", 26)
	holder.add_child(_confirm)
	_confirm.add_child(_title("LEAVE THE BATTLE?"))
	var note: Label = Label.new()
	note.text = "This counts as giving up: the run ends and this battle's rewards are lost."
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiKit.style_label(note, 28, UiKit.CREAM, 4)
	_confirm.add_child(note)
	var yes: Button = ThemeHelper.make_modal_button("LEAVE", Color(0.95, 0.36, 0.38), 92, 32)
	yes.pressed.connect(func() -> void:
		close()
		exit_confirmed.emit())
	_confirm.add_child(yes)
	var no: Button = ThemeHelper.make_modal_button("KEEP FIGHTING", Color(1.0, 0.84, 0.36), 92, 30)
	no.pressed.connect(_show_main)
	_confirm.add_child(no)


## The autoload is fetched by name (like the rest of the battle code) so this script also compiles in the headless tests.
func _audio() -> Node:
	return get_tree().root.get_node("AudioManager")


func _show_main() -> void:
	_main.visible = true
	_confirm.visible = false
	_music.set_value_no_signal(float(_audio().get("music_volume")) * 100.0)
	_sfx.set_value_no_signal(float(_audio().get("sfx_volume")) * 100.0)


func _show_confirm() -> void:
	_main.visible = false
	_confirm.visible = true


static func _title(txt: String) -> Label:
	var lbl: Label = Label.new()
	lbl.text = txt
	lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiKit.style_label(lbl, 46, UiKit.GOLD, 8)
	return lbl


## "MUSIC  [=====o----]  80%": a chunky slider whose changes are applied live.
func _slider_row(parent: Control, caption: String, start: float, apply: Callable) -> HSlider:
	var row: VBoxContainer = VBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	var head: HBoxContainer = HBoxContainer.new()
	var name_lbl: Label = Label.new()
	name_lbl.text = caption
	name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiKit.style_label(name_lbl, 30, UiKit.CREAM, 5)
	head.add_child(name_lbl)
	var pct: Label = Label.new()
	pct.text = "%d%%" % roundi(start * 100.0)
	UiKit.style_label(pct, 30, UiKit.GOLD, 5)
	head.add_child(pct)
	row.add_child(head)
	var slider: HSlider = HSlider.new()
	slider.min_value = 0.0
	slider.max_value = 100.0
	slider.step = 1.0
	slider.value = start * 100.0
	slider.custom_minimum_size = Vector2(0.0, 52.0)
	slider.add_theme_stylebox_override("slider", ThemeHelper.make_box(Color(0.08, 0.08, 0.11), Color(0.42, 0.37, 0.30), 3, 2))
	slider.add_theme_stylebox_override("grabber_area", ThemeHelper.make_box(Color(0.95, 0.72, 0.28), Color(1.0, 0.90, 0.60), 2, 2))
	slider.add_theme_stylebox_override("grabber_area_highlight", ThemeHelper.make_box(Color(1.0, 0.80, 0.36), Color(1.0, 0.94, 0.70), 2, 2))
	slider.add_theme_icon_override("grabber", _grabber_texture())
	slider.add_theme_icon_override("grabber_highlight", _grabber_texture())
	slider.add_theme_icon_override("grabber_disabled", _grabber_texture())
	slider.value_changed.connect(func(v: float) -> void:
		pct.text = "%d%%" % roundi(v)
		apply.call(v / 100.0))
	row.add_child(slider)
	parent.add_child(row)
	return slider


static func _grabber_texture() -> ImageTexture:
	var img: Image = Image.create(14, 18, false, Image.FORMAT_RGBA8)
	for y: int in range(18):
		for x: int in range(14):
			var edge: bool = x == 0 or y == 0 or x == 13 or y == 17
			img.set_pixel(x, y, UiKit.INK if edge else UiKit.CREAM)
	img.resize(42, 54, Image.INTERPOLATE_NEAREST)
	return ImageTexture.create_from_image(img)


static func _pause_texture() -> ImageTexture:
	var img: Image = Image.create(12, 14, false, Image.FORMAT_RGBA8)
	for y: int in range(14):
		for x: int in range(12):
			var bar: bool = (x >= 1 and x <= 4) or (x >= 7 and x <= 10)
			if bar:
				var edge: bool = x in [1, 4, 7, 10] or y in [0, 13]
				img.set_pixel(x, y, UiKit.INK if edge else UiKit.CREAM)
	return ImageTexture.create_from_image(img)
