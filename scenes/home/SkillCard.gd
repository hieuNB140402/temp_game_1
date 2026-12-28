class_name SkillCard
extends Button
## One skill as a picture in the tree: a rim in its branch's colour, burning stones for its level and a war pennant when it is in the
## loadout; a closed one is dark with a padlock, or an ember once it can be opened. No words: the name is on the poster above.

var skill_id: String = ""
var _st: Dictionary = {}


## `state`: {name, level (0 = locked), equipped, ready (can be unlocked now), picked, waits (a red dot), call (it can go into the tapped slot), tint, skill}
static func make(state: Dictionary, sz: Vector2) -> SkillCard:
	var c := SkillCard.new()
	c.size = sz
	c._st = state
	c._build()
	return c


func _build() -> void:
	skill_id = str(_st["skill"])
	focus_mode = Control.FOCUS_NONE
	mouse_filter = Control.MOUSE_FILTER_PASS   # a drag that starts on a card still scrolls the tree
	ButtonKit.card(self, "a skill as a picture: its branch's rim, its level in stones; gold when picked")
	for s: String in ["normal", "hover", "pressed", "disabled", "focus"]: add_theme_stylebox_override(s, StyleBoxEmpty.new())
	var level: int = int(_st["level"])
	var tex: Texture2D = SkillTreeArt.picture(skill_id, false)
	if tex != null:
		var pic: TextureRect = SkillTreeArt.picture_rect(tex)
		pic.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 7)
		if level == 0: pic.modulate = Color(0.62, 0.58, 0.66) if _st["ready"] else Color(0.36, 0.34, 0.4)
		add_child(pic)
	if level == 0:
		_mark(UiKit.currency_icon("hellEmber", 60) if _st["ready"] else UiKit.icon_rect("lock", 60), Control.PRESET_CENTER, 60.0)
		RedDot.on(self, bool(_st["waits"]))
		return
	var foot := ColorRect.new()   # a dark foot under the stones, so they burn on a bright picture too
	foot.color = Color(SkillTreeArt.STONE[0], 0.72)
	foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	foot.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	foot.offset_left = 6.0; foot.offset_right = -6.0; foot.offset_top = -46.0; foot.offset_bottom = -6.0
	add_child(foot)
	var gems := SkillMarks.LevelGems.new().show_level(level, 3.0)
	gems.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	gems.offset_left = -gems.custom_minimum_size.x * 0.5; gems.offset_right = -gems.offset_left; gems.offset_top = -43.0; gems.offset_bottom = -10.0
	add_child(gems)
	if _st["equipped"]:
		var flag := SkillMarks.Pennant.new().hang(3.0)
		flag.position = Vector2(size.x - flag.size.x - 14.0, 2.0)
		add_child(flag)


func _mark(ic: Control, corner: Control.LayoutPreset, px: float) -> void:
	ic.set_anchors_preset(corner)
	var at: Vector2 = Vector2(-px, -px) * 0.5 if corner == Control.PRESET_CENTER else Vector2(-px - 6.0, 6.0)
	ic.offset_left = at.x; ic.offset_top = at.y; ic.offset_right = at.x + px; ic.offset_bottom = at.y + px
	ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(ic)


func _draw() -> void:
	SkillTreeArt.rim(get_canvas_item(), Rect2(Vector2.ZERO, size), _st["tint"] as Color if int(_st["level"]) > 0 else Color("4a4450"),
		SkillTreeArt.GOLD[0] if _st["picked"] else (UiTokens.ICE_LIGHT if _st["call"] else Color.TRANSPARENT))
