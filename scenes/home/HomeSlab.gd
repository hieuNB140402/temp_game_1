class_name HomeSlab
extends Button
## A wide stone button: its picture at the left, what it is and under that what waits there. AFK chest and SKILLS on Home, STATS and SKILLS on HERO.

const PICTURE: float = 92.0
const EDGE: float = 24.0

var sub_label: Label
var dot: TextureRect


func _init(node_name: String, icon: String, title: String) -> void:
	name = node_name
	focus_mode = Control.FOCUS_NONE
	ButtonKit.set_faces(self, "slate")
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	row.offset_left = EDGE; row.offset_right = -EDGE
	row.add_theme_constant_override("separation", 10)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(row)
	var pic: TextureRect = UiKit.icon_rect(icon, int(PICTURE))
	pic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(pic)
	var words := VBoxContainer.new()
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.alignment = BoxContainer.ALIGNMENT_CENTER
	words.add_theme_constant_override("separation", -2)
	words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(words)
	words.add_child(ArchiveArt.text(title, 24, UiKit.CREAM, false))
	sub_label = ArchiveArt.text("", 28, UiKit.GOLD, false)
	words.add_child(sub_label)
	dot = ArchiveArt.dot(self, false)


## The gold face: something waits.
func set_ready(on: bool) -> void: ButtonKit.set_faces(self, "gold" if on else "slate")
