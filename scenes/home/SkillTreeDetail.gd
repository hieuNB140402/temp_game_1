class_name SkillTreeDetail
extends Control
## The lower panel of the skill screen: the big picture of the skill on show, its name and level, what it does, its main number and its
## AP price, and one line that says where it stands: usable in battle, or what opening it takes.

const H: float = 396.0
const GREEN: Color = Color("7be07a")
const SHORT: Color = Color("ff6a5a")

var _box: Control


func _init() -> void:
	custom_minimum_size = Vector2(0.0, H)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var back := Panel.new()
	var fr: StoneFrame = StoneFrame.make("panel")
	fr.crest = true
	back.add_theme_stylebox_override("panel", fr)
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(back)


## `st`: {skill, sk (its data at its level), name, desc, level (0 = locked), next (its data at the next level, {} at the top), equipped, mechanic (the hero's config), can (can_unlock), cost, gold, ember}
func show_skill(st: Dictionary) -> void:
	if _box != null: _box.queue_free()
	_box = Control.new()
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_box)
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 26)
	hb.add_theme_constant_override("separation", 22)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_box.add_child(hb)
	hb.add_child(_picture(st))
	var vb := VBoxContainer.new()
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.add_theme_constant_override("separation", 8)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(vb)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 12)
	vb.add_child(head)
	var nm: Label = _text(Loc.t(str(st["name"])), 36, UiTokens.GOLD_LIGHT)
	nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	nm.clip_text = true
	UiKit.fit_font(nm, 430.0, 38, 22)
	head.add_child(nm)
	head.add_child(_level_tag(int(st["level"])))
	vb.add_child(StoneScroll.make(SkillText.label(SkillLevels.text(Loc.t(str(st["desc"])), str(st["skill"]), int(st["level"])), 26)))   # a long text scrolls
	vb.add_child(_rule())
	var nums := HBoxContainer.new()
	vb.add_child(nums)
	var main: Array = main_number(st["sk"] as Dictionary, st["mechanic"] as Dictionary)
	var after: String = "" if (st["next"] as Dictionary).is_empty() else str(main_number(st["next"] as Dictionary, st["mechanic"] as Dictionary)[1])
	nums.add_child(_number(UiKit.icon_rect(str(main[2]), 60), str(main[0]), str(main[1]), UiTokens.TEXT, after))
	nums.add_child(_number(ApGem.new(), "Energy Cost", str(int((st["sk"] as Dictionary).get("apCost", 0))), UiTokens.ICE_LIGHT))
	vb.add_child(_rule())
	vb.add_child(_status(st))


## [caption, value, icon] of what a skill (at its level: SkillLevels.at) mostly does: damage for a blow, else the heal, the shield or the hero's own mechanic.
static func main_number(sk: Dictionary, mech: Dictionary) -> Array:
	var dmg: float = float(sk.get("damageMultiplier", 0.0)) * float(maxi(1, int(sk.get("hits", 1))))
	var kf: Dictionary = sk.get("karma", {}) as Dictionary
	var w: Dictionary = sk.get("warden", {}) as Dictionary
	if str(sk.get("id", "")) == "sk_aldric_bulwark": return ["Shield", _pct(float((sk["bastion"] as Dictionary)["shieldPct"])), "helmet"]
	if dmg > 0.0 and not bool(sk.get("noDamage", false)): return ["Damage", "%d%%" % roundi(dmg * 100.0), "sword"]
	if w.has("heal"): return ["Heal", _pct(float((w["heal"] as Array)[0])), "drop"]
	if w.has("ward"): return ["Ward", _pct(float((w["ward"] as Array)[0])), "helmet"]
	if kf.has("healPctPerAbsorb"): return ["Heal", _pct(float(kf["healPctPerAbsorb"]) * float(kf.get("absorb", 1))), "drop"]
	if kf.has("blast"): return ["Damage per Karma Fire", _pct(float(mech.get("blastTrueDmgPerStackAtk", 0.0)) * float(kf.get("blastK", 1.0))), "sword"]
	if kf.has("mark"): return ["Marked damage", "+" + _pct((float(mech.get("markDealt", 1.0)) - 1.0) * float(kf.get("markK", 1.0))), "star"]
	if kf.has("shield"): return ["Parry window", "+%d ms" % int((sk.get("selfBuff", {}) as Dictionary).get("parryWindowMs", 0)), "helmet"]
	if kf.has("body"): return ["Counter-blast", _pct(float(mech.get("reflectMult", 0.0)) * float(kf.get("bodyK", 1.0))), "sword"]
	return ["Buff", "-", "star"]


static func _pct(v: float) -> String:
	var p: float = v * 100.0
	return ("%d%%" % roundi(p)) if absf(p - roundf(p)) < 0.05 else ("%.1f%%" % p)


func _picture(st: Dictionary) -> Control:
	var p := Panel.new()
	p.custom_minimum_size = Vector2(H - 52.0, 0.0)
	p.add_theme_stylebox_override("panel", StoneFrame.make("card"))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tex: Texture2D = SkillTreeArt.picture(str(st["skill"]), false)
	if tex != null:
		var t: TextureRect = SkillTreeArt.picture_rect(tex)
		t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 8)
		if int(st["level"]) == 0: t.modulate = Color(0.55, 0.52, 0.6)
		p.add_child(t)
		p.add_child(SkillTreeArt.over("card"))
	return p


func _level_tag(level: int) -> Control:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", StoneFrame.make("card_on" if level > 0 else "card").pad(20.0, 6.0, 7.0))
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if level > 0: p.add_child(_text(Loc.t("Lv.%d") % level, 26, UiTokens.GOLD_LIGHT))
	else: p.add_child(UiKit.icon_rect("lock", 34))
	return p


func _number(icon: Control, caption: String, value: String, col: Color, after: String = "") -> Control:
	var hb := HBoxContainer.new()
	hb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hb.size_flags_stretch_ratio = 1.0
	hb.add_theme_constant_override("separation", 14)
	icon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(icon)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", -6)
	hb.add_child(vb)
	var cap: Label = _text(Loc.t(caption), 22, col)
	UiKit.fit_font(cap, 200.0, 22, 16)
	vb.add_child(cap)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	vb.add_child(row)
	row.add_child(_text(value, 36, SkillTreeArt.GOLD[0]))
	if not after.is_empty():   # what the next level brings
		var up := TextureRect.new()
		up.texture = UiKit.chevron(1); up.modulate = GREEN; up.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; up.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		up.custom_minimum_size = Vector2(20.0, 26.0); up.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(up)
		row.add_child(_text(after, 28, GREEN))
	return hb


func _status(st: Dictionary) -> Control:
	var hb := HBoxContainer.new()
	hb.custom_minimum_size = Vector2(0.0, 48.0)
	hb.add_theme_constant_override("separation", 10)
	if int(st["level"]) > 0:
		hb.add_child(Tick.new())
		hb.add_child(_text(Loc.t("Can be used in battle") if bool(st["equipped"]) else Loc.t("Unlocked: equip it to use it in battle"), 23, GREEN))
		return hb
	if bool(st["blocked"]):   # the skill above it first
		hb.add_child(UiKit.icon_rect("lock", 38))
		hb.add_child(_text(str((st["can"] as Dictionary)["reason"]), 23, SHORT))
		return hb
	var cost: Dictionary = st["cost"] as Dictionary
	for c: Array in [["hellEmber", int(st["ember"])], ["gold", int(st["gold"])]]:
		var need: int = int(cost.get(c[0], 0))
		hb.add_child(UiKit.currency_icon(str(c[0]), 38))
		hb.add_child(_text("%s / %s" % [UiKit.fmt_int(int(c[1])), UiKit.fmt_int(need)], 25, GREEN if int(c[1]) >= need else SHORT))
		var gap := Control.new()
		gap.custom_minimum_size = Vector2(14.0, 0.0)
		hb.add_child(gap)
	return hb


func _text(txt: String, fs: int, col: Color) -> Label:
	var l := Label.new()
	l.text = txt
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(l, fs, col, 4)
	return l


func _rule() -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(0.0, 9.0)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(func() -> void:
		c.draw_rect(Rect2(0.0, 3.0, c.size.x, 3.0), SkillTreeArt.STONE[1])
		for x: float in [0.0, c.size.x - 9.0]: c.draw_rect(Rect2(x, 0.0, 9.0, 9.0), SkillTreeArt.STONE[2]))
	return c


## The blue energy crystal (the AP of the battle screen).
class ApGem extends Control:
	func _init() -> void:
		custom_minimum_size = Vector2(56.0, 60.0)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var tb := TriBatch.new()
		SkillTreeArt.gem(tb, size * 0.5, 19.0, 24.0, [Color("d8f2ff"), Color("3f8ff0"), Color("173a78")] as Array[Color])
		tb.flush(get_canvas_item())


## A green ring with a tick in it.
class Tick extends Control:
	func _init() -> void:
		custom_minimum_size = Vector2(44.0, 44.0)
		size_flags_vertical = Control.SIZE_SHRINK_CENTER
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var c: Vector2 = size * 0.5
		draw_arc(c, 18.0, 0.0, TAU, 24, SkillTreeDetail.GREEN, 4.0)
		draw_polyline(PackedVector2Array([c + Vector2(-9, 0), c + Vector2(-2, 8), c + Vector2(10, -8)]), SkillTreeDetail.GREEN, 5.0)
