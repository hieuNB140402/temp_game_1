class_name DefenseFace
extends RefCounted
## What stands on DODGE and PARRY: a big picture over the word in gothic letters, and under PARRY the point of energy it pays. The button's own text
## goes; its colours, cues and locks stay as they are (BattleThemeHelper.style_thumb_button, HudCues, DefenseGuard).

const PIC: float = 256.0       # a 64 pixel icon four times
const WORD: int = 64


static func dress(btn: Button, word: String, icon: String, col: Color) -> void:
	if btn.get_node_or_null("Face") != null: return
	btn.text = ""
	var hint: Control = btn.get_node_or_null("SubHint") as Control
	if hint != null: hint.visible = false
	var box := VBoxContainer.new()
	box.name = "Face"
	box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 24)
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_theme_constant_override("separation", 10)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	btn.add_child(box)
	var pic: TextureRect = UiKit.icon_rect(icon, int(PIC))
	UiKit.crisp(pic)
	pic.custom_minimum_size = Vector2.ZERO
	pic.name = "Pic"
	box.add_child(pic)
	var l := Label.new()
	l.name = "Word"
	l.text = word
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(l, "title", col)
	l.add_theme_font_size_override("font_size", WORD)
	box.add_child(l)
	var pay := HBoxContainer.new()   # the same height under both words
	pay.alignment = BoxContainer.ALIGNMENT_CENTER
	pay.custom_minimum_size.y = 44.0
	pay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(pay)
	if word == "PARRY":
		var one := Label.new()
		one.text = "+1"
		one.mouse_filter = Control.MOUSE_FILTER_IGNORE
		UiTokens.style(one, "number", UiTokens.TEXT)
		one.add_theme_font_size_override("font_size", 44)
		pay.add_child(one)
		pay.add_child(EnergyIcon.make())
	var fit: Callable = func() -> void:   # a low screen gets a smaller picture, never a cut word
		var room: float = btn.size.y - 48.0 - l.get_combined_minimum_size().y - 44.0 - 20.0
		var px: float = clampf(room, 64.0, minf(PIC, btn.size.x * 0.7))
		pic.custom_minimum_size = Vector2(0.0, floorf(px))
	btn.resized.connect(fit)
	fit.call()
