class_name HomePlay
extends Button
## PLAY on Home: the word alone in the letters of the posters, on the hottest face there is.


func _init() -> void:
	name = "PlayBtn"
	focus_mode = Control.FOCUS_NONE


func _ready() -> void:
	HomeChrome.states(self, "play")
	UiLive.breathe(self)
	UiLive.embers(self)
	UiLive.shine(self, 0.0, 20.0)
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(hb)
	var lbl := Label.new()
	lbl.text = "PLAY"
	lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(lbl, "title", Color("ffe08a"))
	lbl.add_theme_font_size_override("font_size", 96)
	lbl.add_theme_color_override("font_outline_color", Color("5a1c05"))
	lbl.add_theme_constant_override("outline_size", 14)
	lbl.add_theme_constant_override("shadow_offset_y", 6)
	hb.add_child(lbl)
