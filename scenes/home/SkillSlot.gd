class_name SkillSlot
extends Button
## One place of the loadout: a square stone frame. A skill fills it, with a line in its branch's colour and its AP price on the plate
## below; an empty one is dark with the shadow of two swords.

const RIM: float = 11.0       # the stone around the picture
const SILL: float = 42.0      # the plate of the AP price

var _tint: Color = Color("5d525c")
var _lit: Color = Color.TRANSPARENT
var _front: Control


## `st`: SkillCard's state and "ap", or {} for an empty place; `calling`: the empty places wait for a skill.
static func make(st: Dictionary, calling: bool, sz: Vector2) -> SkillSlot:
	var b := SkillSlot.new()
	b.custom_minimum_size = sz
	b._build(st, calling)
	return b


func _build(st: Dictionary, calling: bool) -> void:
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	focus_mode = Control.FOCUS_NONE
	ButtonKit.card(self, "a place of the loadout: shows its skill; an empty one lights the skills that fit")
	for s: String in ["normal", "hover", "pressed", "disabled", "focus"]: add_theme_stylebox_override(s, StyleBoxEmpty.new())
	var hollow := ColorRect.new()
	hollow.color = Color("0a080d")
	_inside(hollow)
	if st.is_empty():
		_lit = UiTokens.ICE_LIGHT if calling else Color.TRANSPARENT
		var ghost: TextureRect = UiKit.icon_rect("swords", 84)
		ghost.modulate = Color(0.45, 0.85, 1.0, 0.75) if calling else Color(0.5, 0.46, 0.55, 0.4)
		ghost.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		ghost.offset_left = -42.0; ghost.offset_right = 42.0; ghost.offset_top = -63.0; ghost.offset_bottom = 21.0
		add_child(ghost)
	else:
		_tint = st["tint"] as Color
		_lit = SkillTreeArt.GOLD[0] if st["picked"] else Color.TRANSPARENT
		var pic: TextureRect = SkillTreeArt.picture_rect(SkillTreeArt.picture(str(st["skill"]), false))
		_inside(pic)
	_front = Control.new()
	_front.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_front.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_front.draw.connect(_frame)
	add_child(_front)
	if st.is_empty(): return
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	row.offset_top = -SILL - RIM + 2.0; row.offset_bottom = -RIM
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 6)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(row)
	row.add_child(EnergyIcon.make("small"))
	var ap := Label.new()
	ap.text = str(int(st["ap"]))
	ap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(ap, 28, UiTokens.ICE_LIGHT, 4)
	row.add_child(ap)


func _inside(c: Control) -> void:
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.offset_left = RIM; c.offset_right = -RIM; c.offset_top = RIM; c.offset_bottom = -SILL - RIM
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)


## The frame over the picture's edges, the coloured line inside it and the plate.
func _frame() -> void:
	var ci: RID = _front.get_canvas_item()
	var tb := TriBatch.new()
	var w: float = _front.size.x
	var foot: float = _front.size.y - SILL - RIM
	var line: Color = _lit if _lit.a > 0.0 else _tint
	var hole := Rect2(RIM, RIM, w - RIM * 2.0, foot - RIM)
	for e: Rect2 in [Rect2(hole.position, Vector2(hole.size.x, 4.0)), Rect2(hole.position.x, hole.end.y - 4.0, hole.size.x, 4.0), Rect2(hole.position, Vector2(4.0, hole.size.y)), Rect2(hole.end.x - 4.0, hole.position.y, 4.0, hole.size.y)]:
		tb.rect(e, line)
	tb.rect(Rect2(RIM, foot, w - RIM * 2.0, SILL), Color("1b1820"))
	tb.rect(Rect2(RIM, foot, w - RIM * 2.0, 3.0), Color("0b090e"))
	tb.flush(ci)
	StoneFrame.make("card_pick_open" if _lit == SkillTreeArt.GOLD[0] else ("card_call_open" if _lit.a > 0.0 else "card_open")).draw(ci, Rect2(Vector2.ZERO, _front.size))
