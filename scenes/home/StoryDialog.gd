class_name StoryDialog
extends GearSheet
## The story of the hero on show (heroes.json `story`: a title and its parts), read in one scroll under his picture.
## A part opens with its milestone of the ARCHIVE (ArchiveBook); a shut one says what opens it.

const WIDTH: float = 940.0
const READ_H: float = 980.0


func open_for(hero: Dictionary) -> void:
	var story: Dictionary = hero.get("story", {}) as Dictionary
	_build_dialog(Loc.up(str(hero.get("name", ""))), WIDTH)
	body.add_child(_who(hero, str(story.get("title", ""))))
	var read := VBoxContainer.new()
	read.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	read.mouse_filter = Control.MOUSE_FILTER_PASS
	read.add_theme_constant_override("separation", 10)
	var id: String = str(hero.get("id", ""))
	var goals: Array = ArchiveBook.goals("HEROES", id)
	var parts: Array = story.get("parts", []) as Array
	for i: int in range(parts.size()):
		var part: Dictionary = parts[i] as Dictionary
		if read.get_child_count() > 0:
			var gap := Control.new()
			gap.custom_minimum_size = Vector2(0.0, 12.0)
			gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
			read.add_child(gap)
		var goal: Dictionary = goals[mini(i, goals.size() - 1)] as Dictionary
		if not ArchiveBook.is_reached(id, goal):
			read.add_child(ArchiveArt.locked(goal))
			continue
		read.add_child(_wrapped(str(part.get("title", "")), 34, UiKit.GOLD))
		read.add_child(_wrapped(str(part.get("text", "")), 30, UiKit.CREAM))
	var scroll: StoneScroll = StoneScroll.make(read)
	scroll.custom_minimum_size = Vector2(0.0, READ_H)
	body.add_child(scroll)
	var close_btn: SlateButton = _button("CLOSE", "slate", 96)
	close_btn.name = "CloseBtn"
	close_btn.pressed.connect(close)
	body.add_child(close_btn)


## His picture and who he is.
func _who(hero: Dictionary, title: String) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 22)
	var path: String = SkillTreeArt.AVATAR % str(hero.get("id", ""))
	if ResourceLoader.exists(path):
		var pic := Panel.new()
		pic.custom_minimum_size = Vector2(148.0, 148.0)
		pic.add_theme_stylebox_override("panel", RankStyle.frame(RankStyle.unit_color(str(hero.get("rank", "")))))
		var art: TextureRect = SkillTreeArt.picture_rect(load(path) as Texture2D)
		art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 6)
		pic.add_child(art)
		row.add_child(pic)
	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.add_child(_wrapped(title, 34, UiKit.CREAM))
	vb.add_child(_wrapped(str(hero.get("archetype", "")), 28, UiKit.CYAN))
	row.add_child(vb)
	return row


func _wrapped(text_: String, size_: int, col: Color) -> Label:
	var l: Label = _label(text_, size_, col)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l
