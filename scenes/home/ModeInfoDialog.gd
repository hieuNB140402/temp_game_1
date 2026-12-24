class_name ModeInfoDialog
extends GearSheet
## What a game mode is, opened by the "more" button on its card: its picture, its rules in a few lines and, while it is shut, what opens it.


func open_for(icon: String, title: String, desc: String, lock: String) -> void:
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
	if not lock.is_empty():
		var shut: Label = _label(lock, 32, UiKit.EMBER)
		shut.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		body.add_child(shut)
	var close_btn: SlateButton = _button("CLOSE", "slate", 96)
	close_btn.name = "CloseBtn"
	close_btn.pressed.connect(close)
	body.add_child(close_btn)
