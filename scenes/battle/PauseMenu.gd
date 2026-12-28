class_name PauseMenu
extends Control
## The pause button (top centre of the battle HUD) and its dialog: resume, music and effects volume (VolumeRow), leave (after a confirmation).
## Pausing stops the whole battle (the tree is paused); the music goes on so the sliders can be heard. Android's back button and Esc open and close it; leaving the
## app (home button, another app, the screen off) opens it, so the fight waits for the player.

signal exit_confirmed

var button: Button
var available: bool = true
var ask_first: bool = true   # leaving is a defeat: ask (not in practice)
var _overlay: ColorRect
var _card: PanelContainer
var _main: VBoxContainer
var _confirm: VBoxContainer
var _music: VolumeRow
var _sfx: VolumeRow


static func attach(hud: CanvasLayer) -> PauseMenu:
	var menu: PauseMenu = PauseMenu.new()
	menu.name = "PauseMenu"
	hud.add_child(menu)
	return menu


func _ready() -> void:
	get_tree().set_deferred("quit_on_go_back", false)   # Back pauses the fight, it does not leave the game
	process_mode = Node.PROCESS_MODE_ALWAYS
	mouse_filter = Control.MOUSE_FILTER_IGNORE   # sized to the viewport by place()
	button = Button.new()
	button.name = "PauseBtn"
	button.focus_mode = Control.FOCUS_NONE
	button.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	HudChrome.states(button, "btn")   # a secondary ButtonKit button (HudLayout skips its own pass when the meta is set)
	button.set_meta(&"chamfer", true)
	var icon: TextureRect = TextureRect.new()
	icon.texture = load(UiKit.PAUSE_PATH) as Texture2D
	icon.texture_filter = UiKit.ICON_FILTER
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
	_card.custom_minimum_size = Vector2(minf(vp.x * 0.84, 860.0), 0.0)


## The button is only there while the battle can be paused (not on the revive / victory / defeat dialogs).
func set_available(on: bool) -> void:
	available = on
	if button != null:
		button.visible = on


func open() -> void:
	if not available or _overlay.visible:
		return
	_show_main()
	_overlay.visible = true; UiTap.view(_overlay)
	get_tree().paused = true


func close() -> void:
	if not _overlay.visible:
		return
	_audio().call("save_volumes")
	_overlay.visible = false
	get_tree().paused = false


## Back or Esc: a sheet being read closes first, then the pause menu opens or closes.
func _back() -> void:
	var sheet: RunSheet = get_parent().get_node_or_null("RunSheet") as RunSheet
	var taunt: ContractTaunt = get_parent().get_node_or_null("ContractTaunt") as ContractTaunt
	if sheet != null: sheet.close()
	elif taunt != null and not _overlay.visible: taunt.close()
	elif _overlay.visible: close()
	else: open()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		_back()
		get_viewport().set_input_as_handled()


func _exit_tree() -> void: get_tree().quit_on_go_back = true


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		_back()
	elif what == NOTIFICATION_APPLICATION_PAUSED and _overlay != null and not get_tree().paused:   # a sheet being read has already stopped the fight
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
	UiLive.glints(_card)
	center.add_child(_card)
	var margin: MarginContainer = MarginContainer.new()
	for side: String in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 36)
	_card.add_child(margin)
	var holder: VBoxContainer = VBoxContainer.new()
	margin.add_child(holder)
	_main = VBoxContainer.new()
	_main.add_theme_constant_override("separation", 28)
	holder.add_child(_main)
	_main.add_child(_title("PAUSED"))
	_music = VolumeRow.make("music", float(_audio().get("music_volume")), func(v: float) -> void: _audio().call("set_music_volume", v))
	_main.add_child(_music)
	_sfx = VolumeRow.make("sound", float(_audio().get("sfx_volume")), func(v: float) -> void: _audio().call("set_sfx_volume", v))
	_sfx.slider.drag_ended.connect(func(_changed: bool) -> void: _audio().call("play_sfx", "sfx_ui_click"))
	_main.add_child(_sfx)
	_main.add_child(_button("RESUME", "swords", "primary", 148.0, 44, close))
	_main.add_child(_button("LEAVE THE FIGHT", "", "secondary", 96.0, 30, func() -> void:   # it only opens the confirmation
		if ask_first: _show_confirm(); return
		close()
		exit_confirmed.emit()))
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
	_confirm.add_child(_button("LEAVE", "", "danger", 96.0, 32, func() -> void:   # the give-up
		close()
		exit_confirmed.emit()))
	_confirm.add_child(_button("KEEP FIGHTING", "swords", "primary", 148.0, 40, _show_main))


func _button(text_: String, icon: String, role: String, height: float, font_size: int, on_press: Callable) -> SlateButton:
	var b: SlateButton = SlateButton.new().setup(text_, icon, role, font_size)
	b.custom_minimum_size = Vector2(0.0, height)
	if role == "primary":
		UiTokens.style(b.label, "title", UiKit.CREAM)
		b.label.add_theme_font_size_override("font_size", font_size)
	b.pressed.connect(on_press)
	return b


## The autoload is fetched by name (like the rest of the battle code) so this script also compiles in the headless tests.
func _audio() -> Node:
	return get_tree().root.get_node("AudioManager")


func _show_main() -> void:
	_main.visible = true; UiTap.turn()
	_confirm.visible = false
	_music.show_volume(float(_audio().get("music_volume")))
	_sfx.show_volume(float(_audio().get("sfx_volume")))


func _show_confirm() -> void:
	_main.visible = false; UiTap.turn()
	_confirm.visible = true
	var em: Node = get_tree().root.get_node_or_null("ExpeditionManager")
	if em != null and bool(em.get("active_run")) and str(em.get("mode")) == "ABYSS": (_confirm.get_child(1) as Label).text = "This counts as giving up: everything won in the Abyss is lost, also what the milestones banked."


## Other words where leaving is no defeat (the tutorial): the question, what it means, the two answers.
func say_leave(title: String, note: String, leave: String, stay: String) -> void:
	(_confirm.get_child(0) as Label).text = title
	(_confirm.get_child(1) as Label).text = note
	(_confirm.get_child(2) as SlateButton).label.text = leave
	(_confirm.get_child(3) as SlateButton).label.text = stay
	(_main.get_child(4) as SlateButton).label.text = title.trim_suffix("?")


static func _title(txt: String) -> Label:
	var lbl: Label = Label.new()
	lbl.text = txt
	lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(lbl, "title", UiTokens.GOLD_LIGHT)
	UiLive.plaque(lbl)
	return lbl
