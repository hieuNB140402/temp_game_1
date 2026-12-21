class_name HomeModals
extends RefCounted
## Behaviour shared by the Home hub's dialogs: a dim backdrop that closes on tap, pop-in / pop-out motion,
## the Settings content (music / effects sliders, the 30 / 60 fps choice; the QA offline toggle only in builds with the "qa" feature)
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
		UiTokens.style(modal.get_node("VBox/Title") as Label, "title", UiTokens.GOLD_LIGHT)
		(modal.get_node("VBox/Title") as Label).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		UiLive.plaque(modal.get_node("VBox/Title") as Label)
		UiLive.glints(modal)
		(modal.get_node("VBox/CloseBtn") as Button).text = "CLOSE"
		ButtonKit.assign(modal.get_node("VBox/CloseBtn") as Button, "secondary")
	var vb: VBoxContainer = settings.get_node("VBox") as VBoxContainer
	vb.add_theme_constant_override("separation", 28)
	var am: Node = main.get_tree().root.get_node("AudioManager")
	var music: Control = UiKit.slider_row("Music", "music", float(am.get("music_volume")), func(v: float) -> void: am.call("set_music_volume", v))
	var sfx: Control = UiKit.slider_row("Effects", "sound", float(am.get("sfx_volume")), func(v: float) -> void: am.call("set_sfx_volume", v))
	vb.add_child(music)
	vb.move_child(music, 1)
	vb.add_child(sfx)
	vb.move_child(sfx, 2)
	var sm: Node = main.get_tree().root.get_node("SaveManager")
	var opts: Array[String] = []
	for f: int in FrameRate.CHOICES:
		opts.append("%d FPS" % f)
	var fps: Control = UiKit.choice_row("Frame rate", "bolt", opts, FrameRate.CHOICES.find(FrameRate.saved(sm.get("data") as Dictionary)),
			"60 FPS is smoother but uses more battery.", func(i: int) -> void: FrameRate.choose(sm, FrameRate.CHOICES[i]))
	fps.name = "FrameRateRow"
	vb.add_child(fps)
	vb.move_child(fps, 3)
	var langs: Array[String] = []
	for code: String in Loc.LANGS:
		langs.append(str(Loc.NAMES[code]))
	var lang_row: Control = UiKit.choice_row("Language", "scroll", langs, Loc.LANGS.find(Loc.lang()), "The game restarts to the Home screen in the new language.",
			func(i: int) -> void: _choose_language(main, sm, Loc.LANGS[i]))
	lang_row.name = "LanguageRow"
	vb.add_child(lang_row)
	vb.move_child(lang_row, 4)
	var sep := HSeparator.new()
	vb.add_child(sep)
	vb.move_child(sep, 5)
	(settings.get_node("VBox/OfflineToggle") as Control).visible = OS.has_feature("qa")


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
