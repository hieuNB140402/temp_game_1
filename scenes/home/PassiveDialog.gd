class_name PassiveDialog
extends GearSheet
## The hero's passive in full: how the hero fights, then every status and stance they work with, each with its icon and its numbers
## (heroes.json `passive`; tests/test_skill_screen.gd holds the numbers to `mechanicConfig`).

const WIDTH: float = 960.0
const READ_H: float = 1080.0


func open_for(hero: Dictionary) -> void:
	name = "PassiveDialog"
	_build_dialog(Loc.up(str(hero.get("archetype", ""))), WIDTH)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.mouse_filter = Control.MOUSE_FILTER_PASS
	list.add_theme_constant_override("separation", 26)
	list.add_child(SkillText.label(how(hero), 29))
	for p: Variant in hero.get("passive", []) as Array: list.add_child(_row(p as Dictionary))
	var scroll: StoneScroll = StoneScroll.make(list)
	scroll.custom_minimum_size = Vector2(0.0, READ_H)
	body.add_child(scroll)
	var close_btn: SlateButton = _button("CLOSE", "slate", 96)
	close_btn.name = "CloseBtn"
	close_btn.pressed.connect(close)
	body.add_child(close_btn)
	await get_tree().process_frame
	if is_instance_valid(scroll): scroll.custom_minimum_size.y = minf(READ_H, list.get_combined_minimum_size().y + 4.0)   # as tall as its text


## How the hero fights, without the title it starts with.
static func how(hero: Dictionary) -> String:
	var txt: String = Loc.t(str(hero.get("gimmick", "")))
	txt = txt.substr(txt.find(": ") + 2)
	return txt.left(1).to_upper() + txt.substr(1)


func _row(p: Dictionary) -> HBoxContainer:
	var hb := HBoxContainer.new()
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_theme_constant_override("separation", 22)
	var pic: TextureRect = ArchiveArt.icon(str(p["kind"]), 84.0)
	pic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(pic)
	var vb := VBoxContainer.new()
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_theme_constant_override("separation", 2)
	hb.add_child(vb)
	vb.add_child(ArchiveArt.text(str(p["name"]), 32, UiKit.GOLD, false, true))
	vb.add_child(SkillText.label(Loc.t(str(p["text"])), 29))
	return hb
