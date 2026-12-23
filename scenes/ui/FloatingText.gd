class_name FloatingText
extends Control
## Animated pop-up combat text for damage numbers, PARRY, DODGE, and GUARD BREAK.

@onready var label: Label = $Label


## An energy icon after the text ("+1" and the swirl: AP won).
func add_energy() -> void:
	var icon: EnergyIcon = EnergyIcon.make()
	label.add_child(icon)
	icon.set_anchors_and_offsets_preset(Control.PRESET_CENTER, Control.PRESET_MODE_MINSIZE)
	icon.position.x += label.get_theme_font("font").get_string_size(label.text, HORIZONTAL_ALIGNMENT_LEFT, -1, label.get_theme_font_size("font_size")).x * 0.5 + icon.size.x * 0.5 + 6.0


func popup(text_value: String, color: Color, font_size: int = 34) -> void:
	label.text = text_value
	label.add_theme_color_override("font_color", color)
	label.add_theme_font_size_override("font_size", font_size)
	scale = Vector2(0.7, 0.7)
	modulate.a = 1.0
	var tw: Tween = create_tween().set_parallel(true)
	tw.tween_property(self, "scale", Vector2(1.12, 1.12), 0.10).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "position:y", position.y - 78.0, 0.65).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "modulate:a", 0.0, 0.35).set_delay(0.32)
	tw.chain().tween_callback(queue_free)
