class_name PassiveBar
extends Button
## The hero's own nature on the skill screen: PASSIVE, what the hero is and the icons of what the hero works with (heroes.json `passive`).
## A tap opens what each of them does (PassiveDialog).

const H: float = 96.0
const MORE: float = 122.0     # with how the hero fights written under it: where the screen has the room

var _hero: Dictionary = {}
var _how: MarginContainer


static func make(hero: Dictionary) -> PassiveBar:
	var b := PassiveBar.new()
	b.name = "PassiveBar"
	b._hero = hero
	b._build()
	return b


func _build() -> void:
	custom_minimum_size = Vector2(0.0, H)
	focus_mode = Control.FOCUS_NONE
	ButtonKit.card(self, "the hero's passive: a tap explains it")
	for s: String in ["normal", "hover", "pressed", "focus"]: add_theme_stylebox_override(s, StyleBoxEmpty.new() if s == "focus" else StoneFrame.make("card_on" if s == "pressed" else "card"))
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	row.offset_left = 30.0; row.offset_right = -26.0; row.offset_bottom = H
	row.add_theme_constant_override("separation", 14)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(row)
	var cap: Label = ArchiveArt.text("PASSIVE", 27, UiKit.EMBER, false)
	cap.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(cap)
	var who: Label = ArchiveArt.text(str(_hero.get("archetype", "")), 30, UiTokens.GOLD_LIGHT, false)
	who.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	who.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	UiKit.fit_font(who, 400.0, 30, 20)
	row.add_child(who)
	for p: Variant in _hero.get("passive", []) as Array: row.add_child(ArchiveArt.icon(str((p as Dictionary)["kind"]), 52.0))
	var more := TextureRect.new()
	more.texture = UiKit.chevron(1)
	more.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; more.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	more.custom_minimum_size = Vector2(24.0, 32.0)
	more.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	more.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(more)
	_how = MarginContainer.new()
	_how.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_how.offset_left = 30.0; _how.offset_right = -30.0; _how.offset_top = H - 10.0; _how.offset_bottom = -16.0
	_how.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_how.visible = false
	add_child(_how)
	_how.add_child(SkillText.label(PassiveDialog.how(_hero), 26, false))


## Open: the short words of how the hero fights stand under the icons.
func open_up(wide: bool) -> void:
	_how.visible = wide
	custom_minimum_size.y = H + (MORE if wide else 0.0)
