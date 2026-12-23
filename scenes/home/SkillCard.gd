class_name SkillCard
extends Button
## One skill of the tree: its picture, the level, a padlock while closed, an EQUIPPED ribbon and the name. The whole card is the tap.

var skill_id: String = ""


## `state`: {name, level (0 = locked), equipped, ready (can be unlocked now), picked, call (it can go into the tapped slot), tint, skill}
static func make(state: Dictionary, sz: Vector2) -> SkillCard:
	var c := SkillCard.new()
	c.size = sz
	c._build(state)
	return c


func _build(st: Dictionary) -> void:
	skill_id = str(st["skill"])
	focus_mode = Control.FOCUS_NONE
	mouse_filter = Control.MOUSE_FILTER_PASS   # a drag that starts on a card still scrolls the tree
	ButtonKit.card(self, "a skill of the tree: its picture, level and name; gold when picked")
	var level: int = int(st["level"])
	var kind: String = "card_pick" if st["picked"] else ("card_call" if st["call"] else ("card_on" if st["equipped"] else "card"))
	for s: String in ["normal", "hover", "pressed", "disabled", "focus"]:
		add_theme_stylebox_override(s, StyleBoxEmpty.new())
	var name_h: float = 92.0   # two lines of a name under the ribbon, clear of the frame
	var waist: float = 8.0   # the picture stands in a narrower frame on the wider name plate
	var top := Rect2(waist, 0.0, size.x - waist * 2.0, size.y - name_h + 6.0)
	var art: Rect2 = top.grow(-10.0)
	var tint: Color = st["tint"] as Color
	var back := ColorRect.new()
	back.color = tint.darkened(0.25); back.position = art.position - Vector2(3.0, 3.0); back.size = art.size + Vector2(6.0, 6.0)
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(back)
	var tex: Texture2D = SkillTreeArt.picture(skill_id, true)
	if tex != null:
		var pic: TextureRect = SkillTreeArt.picture_rect(tex)
		pic.position = art.position; pic.size = art.size
		if level == 0: pic.modulate = Color(0.72, 0.68, 0.76) if st["ready"] else Color(0.5, 0.48, 0.55)
		add_child(pic)
	for f: Array in [[top, "_open"], [Rect2(0.0, size.y - name_h, size.x, name_h), ""]]:
		var fr := Panel.new()
		fr.add_theme_stylebox_override("panel", StoneFrame.make(kind + "_open" if f[1] == "_open" else "card"))
		fr.position = (f[0] as Rect2).position; fr.size = (f[0] as Rect2).size
		fr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(fr)
	if level > 0:
		var lv: Label = _label(Loc.t("Lv.%d") % level, 24, UiTokens.TEXT, Rect2(art.end.x - 92.0, art.position.y + 6.0, 80.0, 34.0), 6)
		lv.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	else:
		var lock: TextureRect = UiKit.icon_rect("lock", 40)
		lock.position = art.end - Vector2(38.0, 42.0); lock.size = Vector2(40.0, 40.0)
		add_child(lock)
	if st["equipped"]:
		var rib := Panel.new()
		rib.add_theme_stylebox_override("panel", _ribbon())
		rib.position = Vector2(4.0, size.y - name_h - 17.0); rib.size = Vector2(size.x - 8.0, 28.0)
		rib.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(rib)
		var r: Label = _label("EQUIPPED", 18, Color("2a1604"), Rect2(rib.position, rib.size), 0)
		r.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0)); r.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0))
		UiKit.fit_font(r, rib.size.x - 10.0, 18, 13)
	var nm: Label = _label(Loc.t(str(st["name"])), 24, SkillTreeArt.GOLD[0] if st["picked"] else (UiTokens.TEXT if level > 0 else UiTokens.TEXT_MUTED), Rect2(14.0, size.y - name_h + (15.0 if st["equipped"] else 8.0), size.x - 28.0, name_h - (24.0 if st["equipped"] else 16.0)), 4)
	nm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	nm.add_theme_constant_override("line_spacing", -6)
	_fit_two_lines(nm)


func _label(txt: String, fs: int, col: Color, r: Rect2, outline: int) -> Label:
	var l := Label.new()
	l.text = txt
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(l, fs, col, outline)
	l.position = r.position; l.size = r.size
	add_child(l)
	return l


## The biggest size (24 down to 16) at which the name takes two lines and no word is wider than the card.
func _fit_two_lines(l: Label) -> void:
	var f: Font = l.get_theme_font("font")
	for fs: int in range(24, 15, -1):
		l.add_theme_font_size_override("font_size", fs)
		var words_fit: bool = true
		for w: String in l.text.split(" "): words_fit = words_fit and f.get_string_size(w, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x <= l.size.x - 4.0
		var h: float = f.get_multiline_string_size(l.text, HORIZONTAL_ALIGNMENT_CENTER, l.size.x, fs).y
		if words_fit and h <= f.get_height(fs) * 2.0 + 1.0 and h - 6.0 <= l.size.y: return


static func _ribbon() -> ChamferBox:
	var b := ChamferBox.new()
	b.cut = 8.0; b.rim_w = 2.0; b.fill_top = Color("ffd873"); b.fill_bottom = Color("d9952c")
	b.rim = Color("8a4a14"); b.rim_light = Color("fff2c0"); b.rim_dark = Color("5c3009"); b.inner = Color(0, 0, 0, 0)
	return b
