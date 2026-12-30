class_name SkillTreeDetail
extends Control
## The poster of the skill screen: the big picture of the skill on show, its name, its level in stones, its main number (and what the
## next level brings), its AP price and what it does. A closed skill whose upper skill is closed too names that one beside a padlock.

const H: float = 456.0
const H_MAX: float = 640.0    # on a long phone: a larger picture, the words in a narrower column beside it
const INSET: float = 8.0
const GREEN: Color = Color("7be07a")
const SHORT: Color = Color("ff6a5a")

var tall: float = H
var _box: Control
var _tint: Color = Color("4a4450")


func _init() -> void:
	custom_minimum_size = Vector2(0.0, H)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	SkillTreeArt.rim(get_canvas_item(), Rect2(Vector2.ZERO, size), _tint)
	draw_rect(Rect2(Vector2.ZERO, size).grow(-6.0), Color("17131c"))


## `st`: {skill, sk (its data at its level), name, desc, level (0 = locked), next (its data at the next level, {} at the top), equipped,
## mechanic (the hero's config), blocked (the name of the skill to open first, "" when none), tint}
func show_skill(st: Dictionary) -> void:
	if _box != null: _box.queue_free()
	_tint = st["tint"] as Color if int(st["level"]) > 0 else Color("6a6274")
	queue_redraw()
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, int(INSET))
	hb.add_theme_constant_override("separation", 0)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_box = hb
	add_child(hb)
	hb.add_child(_picture(st))
	var m := MarginContainer.new()
	m.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for e: Array in [["left", 30], ["right", 26], ["top", 20], ["bottom", 16]]: m.add_theme_constant_override("margin_" + str(e[0]), int(e[1]))
	hb.add_child(m)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 14)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	m.add_child(vb)
	var nm: Label = _text(Loc.t(str(st["name"])), 46, UiTokens.GOLD_LIGHT)
	UiTokens.style(nm, "title", UiTokens.GOLD_LIGHT if int(st["level"]) > 0 else Color("b9b0c0"))
	nm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	nm.add_theme_constant_override("line_spacing", -4)
	nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_fit_name(nm)
	vb.add_child(nm)
	if not str(st["blocked"]).is_empty():
		var need := HBoxContainer.new()
		need.add_theme_constant_override("separation", 10)
		need.add_child(UiKit.icon_rect("lock", 40))
		var who: Label = _text(Loc.t(str(st["blocked"])), 27, SHORT)
		UiKit.fit_font(who, 890.0 - tall, 27, 18)
		need.add_child(who)
		vb.add_child(need)
	elif int(st["level"]) > 0:
		vb.add_child(SkillMarks.LevelGems.new().show_level(int(st["level"]), 5.0))
	var nums: BoxContainer = HBoxContainer.new() if tall < 540.0 else VBoxContainer.new()   # the AP price under the number in a narrow column
	nums.add_theme_constant_override("separation", 30 if tall < 540.0 else 10)
	vb.add_child(nums)
	var main: Array = main_number(st["sk"] as Dictionary, st["mechanic"] as Dictionary)
	var after: String = "" if (st["next"] as Dictionary).is_empty() else str(main_number(st["next"] as Dictionary, st["mechanic"] as Dictionary)[1])
	nums.add_child(_number(UiKit.icon_rect(str(main[2]), 56), str(main[1]), UiTokens.TEXT, after if after != str(main[1]) else ""))
	nums.add_child(_number(EnergyIcon.make("energy"), str(int((st["sk"] as Dictionary).get("apCost", 0))), UiTokens.ICE_LIGHT))
	var pics: Control = _effects(st["sk"] as Dictionary)
	if pics != null: vb.add_child(pics)
	vb.add_child(StoneScroll.make(SkillText.label(SkillLevels.text(Loc.t(str(st["desc"])), str(st["skill"]), int(st["level"])), 28)))   # a long text scrolls


## [caption, value, icon] of what a skill (at its level: SkillLevels.at) mostly does: damage for a blow, else the heal, the shield or the hero's own mechanic.
static func main_number(sk: Dictionary, mech: Dictionary) -> Array:
	var dmg: float = float(sk.get("damageMultiplier", 0.0)) * float(maxi(1, int(sk.get("hits", 1))))
	var kf: Dictionary = sk.get("karma", {}) as Dictionary
	var w: Dictionary = sk.get("warden", {}) as Dictionary
	if str(sk.get("id", "")) == "sk_aldric_bulwark": return ["Shield", _pct(float((sk["bastion"] as Dictionary)["shieldPct"])), "helmet"]
	if dmg > 0.0 and not bool(sk.get("noDamage", false)): return ["Damage", "%d%%" % roundi(dmg * 100.0), "sword"]
	if (sk.get("crimson", {}) as Dictionary).has("awaken"): return ["Corrupted damage", "+" + _pct(float((mech.get("dark", {}) as Dictionary).get("dealt", 0.0)) * float((sk["crimson"] as Dictionary).get("awakenK", 1.0))), "sword"]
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


## The icons of what the skill brings, then smaller those of what makes it stronger or what it spends, as on its button in the fight.
func _effects(sk: Dictionary) -> Control:
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 8)
	for with: bool in [false, true]:
		var kinds: Array[String] = []
		kinds.assign(sk.get("iconsWith" if with else "icons", []) as Array)
		if with and row.get_child_count() > 0 and not kinds.is_empty():
			var gap := Control.new()
			gap.custom_minimum_size.x = 8.0
			row.add_child(gap)
		for kind: String in kinds: row.add_child(_effect(kind, 36.0 if with else 48.0))
	if row.get_child_count() > 0: return row
	row.queue_free()
	return null


static func _effect(kind: String, px: float) -> TextureRect:
	var t: TextureRect = UiKit.icon_rect("star" if kind == "energy" else "st_" + kind, int(px))
	if kind == "energy": t.texture = load(EnergyIcon.DIR + "badge.png") as Texture2D
	return t


func _picture(st: Dictionary) -> Control:
	var p := Control.new()
	p.custom_minimum_size = Vector2(tall - INSET * 2.0, 0.0)
	p.clip_contents = true
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tex: Texture2D = SkillTreeArt.picture(str(st["skill"]), false)
	if tex != null:
		var t: TextureRect = SkillTreeArt.picture_rect(tex)
		t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		if int(st["level"]) == 0: t.modulate = Color(0.55, 0.52, 0.6)
		p.add_child(t)
	if bool(st["equipped"]):
		var flag := SkillMarks.Pennant.new().hang(5.0)
		flag.position = Vector2(22.0, 0.0)
		p.add_child(flag)
	return p


func _number(icon: Control, value: String, col: Color, after: String = "") -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	icon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(icon)
	row.add_child(_text(value, 38, col))
	if not after.is_empty():   # what the next level brings
		var up := TextureRect.new()
		up.texture = UiKit.chevron(1); up.modulate = GREEN; up.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; up.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		up.custom_minimum_size = Vector2(18.0, 24.0); up.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(up)
		row.add_child(_text(after, 30, GREEN))
	return row


## The biggest size (46 down to 28) at which the name takes two lines and no word is wider than the column.
func _fit_name(l: Label) -> void:
	var room: float = 1080.0 - 36.0 - tall - 56.0
	var f: Font = l.get_theme_font("font")
	var most: int = 46
	for w: String in l.text.split(" "): most = mini(most, UiKit.near_px(f, w, room - 8.0, 46, 28))
	for fs: int in range(most, 27, -1):
		l.add_theme_font_size_override("font_size", fs)
		var words_fit: bool = true
		for w: String in l.text.split(" "): words_fit = words_fit and f.get_string_size(w, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x <= room - 8.0
		if words_fit and f.get_multiline_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, room - 8.0, fs).y <= f.get_height(fs) * 2.0 + 1.0: return


func _text(txt: String, fs: int, col: Color) -> Label:
	var l := Label.new()
	l.text = txt
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(l, fs, col, 4)
	return l
