class_name HomeModals
extends RefCounted
## Behaviour shared by the Home hub's dialogs: a dim backdrop that closes on tap, pop-in / pop-out motion,
## the Settings content (two VolumeRow, the 30 / 60 fps as PickTiles, the language as a DropPick, the tutorial again; the QA offline toggle only in builds with the "qa" feature)
## and styling of the Settings dialog.


## Builds the dim backdrop and the Settings content once.
static func setup(main: Control, settings: PanelContainer) -> void:
	for modal: PanelContainer in [settings]:
		var dim := ColorRect.new()
		dim.name = modal.name + "Dim"
		dim.color = UiTokens.DIM
		dim.set_anchors_preset(Control.PRESET_FULL_RECT)
		dim.visible = false
		dim.gui_input.connect(func(ev: InputEvent) -> void:
			if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed:
				close(modal))
		main.add_child(dim)
		main.move_child(dim, modal.get_index())
		UiLive.glints(modal)
	_head(settings)
	var vb: VBoxContainer = settings.get_node("VBox") as VBoxContainer
	vb.add_theme_constant_override("separation", 26)
	var am: Node = main.get_tree().root.get_node("AudioManager")
	var sm: Node = main.get_tree().root.get_node("SaveManager")
	var rates: Array = []
	for f: int in FrameRate.CHOICES: rates.append(["st_karma_fire" if f > 30 else "st_ash", "%d FPS" % f])   # a full fire, or embers that spare the battery
	var langs: Array[String] = []
	for code: String in Loc.LANGS: langs.append(str(Loc.NAMES[code]))
	var rows: Dictionary = {
		"MusicRow": VolumeRow.make("music", float(am.get("music_volume")), func(v: float) -> void: am.call("set_music_volume", v)),
		"EffectsRow": VolumeRow.make("sound", float(am.get("sfx_volume")), func(v: float) -> void: am.call("set_sfx_volume", v)),
		"FrameRateRow": PickTiles.make(rates, FrameRate.CHOICES.find(FrameRate.saved(sm.get("data") as Dictionary)), func(i: int) -> void: FrameRate.choose(sm, FrameRate.CHOICES[i])),
		"LanguageRow": DropPick.make("scroll", langs, Loc.LANGS.find(Loc.lang()), func(i: int) -> void: _choose_language(main, sm, Loc.LANGS[i])),
	}
	for row_name: String in rows:
		var row: Control = rows[row_name] as Control
		row.name = row_name
		vb.add_child(row)
	if TutorialFlow.step() == "DONE":
		var again: SlateButton = SlateButton.new().setup("REPLAY THE TUTORIAL", "scroll", "slate", 34)
		again.name = "TutorialBtn"
		again.custom_minimum_size = Vector2(0.0, 112.0)
		again.pressed.connect(TutorialFlow.replay)
		vb.add_child(again)
	var offline: Control = settings.get_node("VBox/OfflineToggle") as Control
	vb.move_child(offline, -1)
	offline.visible = OS.has_feature("qa")
	var foot := Control.new()   # the glow of the last tile keeps clear of the frame
	foot.custom_minimum_size = Vector2(0.0, 2.0)
	vb.add_child(foot)


## The title on its ribbon, and the X in the corner (the scene's own two nodes, set on one line).
static func _head(modal: PanelContainer) -> void:
	var title: Label = modal.get_node("VBox/Title") as Label
	var x: Button = modal.get_node("VBox/CloseBtn") as Button
	var head := Control.new()
	head.name = "Head"
	head.custom_minimum_size = Vector2(0.0, 112.0)
	modal.get_node("VBox").add_child(head)
	modal.get_node("VBox").move_child(head, 0)
	title.reparent(head, false)
	x.reparent(head, false)
	UiTokens.style(title, "title", UiTokens.GOLD_LIGHT)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiLive.plaque(title)
	title.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	title.grow_horizontal = Control.GROW_DIRECTION_BOTH; title.grow_vertical = Control.GROW_DIRECTION_BOTH
	x.text = "X"
	x.custom_minimum_size = Vector2.ZERO
	x.add_theme_font_size_override("font_size", 34)
	ButtonKit.assign(x, "danger")
	x.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	x.offset_left = -UiTokens.TOUCH + 26.0; x.offset_right = 26.0; x.offset_top = -26.0; x.offset_bottom = UiTokens.TOUCH - 26.0   # out over the panel's margin
	x.pressed.connect(close.bind(modal))


## The language choice: save it, apply it, and build Home again so every label is made in the new language (the choice only exists on Home, never mid-fight).
static func _choose_language(main: Control, sm: Node, code: String) -> void:
	Loc.choose(sm, code)
	main.get_tree().root.get_node("UiRouter").call_deferred("go", main.scene_file_path)


static func open(modal: Control) -> void:
	var dim: Control = modal.get_parent().get_node_or_null(NodePath(str(modal.name) + "Dim")) as Control
	if dim != null:
		dim.visible = true
		UiMotion.fade_in(dim)
	modal.visible = true
	UiMotion.pop_in(modal)


static func close(modal: Control) -> void:
	if not modal.visible:
		return
	var dim: Control = modal.get_parent().get_node_or_null(NodePath(str(modal.name) + "Dim")) as Control
	var am: Node = modal.get_tree().root.get_node_or_null("AudioManager")
	if am != null and modal.name == &"SettingsModal":
		am.call("save_volumes")
	UiMotion.pop_out(modal, func() -> void:
		if dim != null:
			dim.visible = false)


## A popup scene with a "Dim" backdrop and a "Card": animate it in, and let a tap on the backdrop close it.
static func animate_popup(pop: Control) -> void:
	var dim: Control = pop.get_node_or_null("Dim") as Control
	var card: Control = pop.get_node_or_null("Card") as Control
	if dim != null:
		UiMotion.fade_in(dim)
		if not dim.has_meta("tap_close"):
			dim.set_meta("tap_close", true)
			dim.mouse_filter = Control.MOUSE_FILTER_STOP
			dim.gui_input.connect(func(ev: InputEvent) -> void:
				if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed and card != null:
					UiMotion.pop_out(card, func() -> void: pop.visible = false; card.visible = true))
	if card != null:
		UiMotion.pop_in(card)
