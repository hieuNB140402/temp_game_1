class_name DefenseFace
extends RefCounted
## What stands on DODGE and PARRY: a big picture over the word in the fight's own letters (art_src/ui_numbers/make_words.py), and under PARRY the point of energy it pays. The button's own text
## goes; its colours, cues and locks stay as they are (BattleThemeHelper.style_thumb_button, HudCues, DefenseGuard).

const PIC: float = 256.0       # a 64 pixel icon four times
const WORD: float = 4.0        # points a pixel of the word, as the picture's

const PAY: float = 64.0        # the row of the energy it pays


static func dress(btn: Button, word: String, icon: String) -> void:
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
	var l := TextureRect.new()
	l.name = "Word"
	l.texture = load("res://assets/sprites/ui/words/%s.png" % word.to_lower()) as Texture2D
	l.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	l.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	l.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	l.custom_minimum_size = l.texture.get_size() * WORD
	l.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(l)
	var pay := HBoxContainer.new()   # the same height under both words
	pay.alignment = BoxContainer.ALIGNMENT_CENTER
	pay.custom_minimum_size.y = PAY
	pay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(pay)
	if word == "PARRY":
		pay.add_child(EnergyGain.make(1))
	var fit: Callable = func() -> void:   # a low screen gets a smaller picture, never a cut word
		var room: float = btn.size.y - 48.0 - l.get_combined_minimum_size().y - PAY - 20.0
		var px: float = clampf(room, 64.0, minf(PIC, btn.size.x * 0.7))
		pic.custom_minimum_size = Vector2(0.0, floorf(px))
	btn.resized.connect(fit)
	fit.call()
