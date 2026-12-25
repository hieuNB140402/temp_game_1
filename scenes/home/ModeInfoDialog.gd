class_name ModeInfoDialog
extends GearSheet
## What a game mode is, opened by the "more" button on its poster, or by the poster itself while there is nothing to start: its picture, its rules in a
## few lines, what opens it or when it comes back (`note`), and one more try for an ad (`offer`).


func open_for(icon: String, title: String, desc: String, note: String, offer: String = "", on_offer: Callable = Callable()) -> void:
	name = "ModeInfoDialog"
	_build_dialog(title, 900.0)
	var pic: TextureRect = UiKit.icon_rect(icon, 144)
	pic.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	body.add_child(pic)
	var text: Label = _label(desc, 32, UiKit.CREAM)
	text.name = "ModeDesc"
	text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	body.add_child(text)
	if not note.is_empty():
		var shut: Label = _label(note, 32, UiKit.EMBER)
		shut.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		body.add_child(shut)
	if not offer.is_empty():
		var more: SlateButton = _button(offer, "reward", 108, "ad")
		more.name = "OfferBtn"
		more.pressed.connect(func() -> void:
			on_offer.call()
			close())
		body.add_child(more)
	var close_btn: SlateButton = _button("CLOSE", "slate", 96)
	close_btn.name = "CloseBtn"
	close_btn.pressed.connect(close)
	body.add_child(close_btn)
