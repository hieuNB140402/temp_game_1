class_name StoryBoard
extends GearSheet
## A small board with one question of the tutorial and its answers under each other: the language at the first start, what SKIP skips. `picked(index)`.

signal picked(index: int)

var buttons: Array[SlateButton] = []


## `first`: the language of the phone, the lit button.
func languages(first: String) -> void:
	var names: Array = Loc.LANGS.map(func(c: String) -> String: return str(Loc.NAMES[c]))
	_ask("Language / Ngôn ngữ", names, Loc.LANGS.find(first))
	dim.color.a = 0.0


func skip(all: bool) -> void:
	_ask("SKIP?", ["KEEP WATCHING", "SKIP THIS SCENE"] + (["SKIP THE TUTORIAL"] if all else []), 0)


func _ask(title: String, answers: Array, lit: int) -> void:
	_make_dim()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var card := PanelContainer.new()
	card.name = "Card"
	card.set_anchors_preset(Control.PRESET_CENTER)
	card.offset_left = -360.0; card.offset_right = 360.0; card.offset_top = -1.0; card.offset_bottom = 1.0
	card.grow_vertical = Control.GROW_DIRECTION_BOTH
	card.add_theme_stylebox_override("panel", HomeChrome.make("sheet"))
	add_child(card)
	body = VBoxContainer.new()
	body.add_theme_constant_override("separation", 22)
	card.add_child(body)
	var head := Label.new()
	head.text = title
	head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(head, "title", UiTokens.GOLD_LIGHT)
	head.add_theme_font_size_override("font_size", 46)
	body.add_child(head)
	for i: int in range(answers.size()):
		var b: SlateButton = SlateButton.new().setup(str(answers[i]), "", "play" if i == lit else "slate", 38)
		b.name = "Answer%d" % i
		b.custom_minimum_size = Vector2(0.0, 120.0)
		b.pressed.connect(func() -> void: picked.emit(i))
		body.add_child(b)
		buttons.append(b)
	UiMotion.fade_in(self, 0.15)
