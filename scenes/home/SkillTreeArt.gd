class_name SkillTreeArt
extends RefCounted
## The skill screen's drawn parts: the rim of a picture, the links between skills, and where the skill pictures live.

const DIR: String = "res://assets/sprites/ui/skills/"
const AVATAR: String = "res://assets/sprites/ui/avatars/%s.png"
const STONE: Array[Color] = [Color("0b090e"), Color("4a3a42"), Color("8b6f70"), Color("211820")]   # ink, body, lit edge, shade
const GOLD: Array[Color] = [Color("ffe9a0"), Color("f0a93c"), Color("8a4a14")]


## The skill's picture: the wide one of a card (`small`) or the big one of the detail panel; null until it exists.
static func picture(skill_id: String, small: bool) -> Texture2D:
	var path: String = DIR + skill_id + ("_s" if small else "") + ".png"
	return load(path) as Texture2D if ResourceLoader.exists(path) else null


static func picture_rect(tex: Texture2D) -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex
	UiKit.crisp(t)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


## A picture's rim: a flat edge in its colour between two dark lines; `lit` (not transparent) makes it glow: picked, or it fits the slot.
static func rim(ci: RID, r: Rect2, col: Color, lit: Color = Color.TRANSPARENT) -> void:
	var tb := TriBatch.new()
	if lit.a > 0.0:
		for i: int in 3: tb.rect(r.grow(10.0 - 3.0 * i), Color(lit, 0.16 + 0.16 * i))
		tb.rect(r.grow(3.0), lit)
	tb.rect(r, STONE[0])
	tb.rect(r.grow(-2.0), lit if lit.a > 0.0 else col.darkened(0.2))
	tb.rect(r.grow(-6.0), STONE[0])
	tb.flush(ci)


## The link from a skill down to the one it opens: in the branch's colour once the upper skill is open, cold stone before.
static func link(tb: TriBatch, a: Vector2, b: Vector2, col: Color) -> void:
	tb.rect(Rect2(a.x - 6.0, a.y, 12.0, b.y - a.y), STONE[0])
	tb.rect(Rect2(a.x - 3.0, a.y, 6.0, b.y - a.y), col)


## A picture's frame, laid over its edges.
static func over(kind: String) -> Panel:
	var p := Panel.new()
	p.add_theme_stylebox_override("panel", StoneFrame.make(kind + "_open"))
	p.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p


static func branch_color(tree: Dictionary, branch_id: String) -> Color:
	for b: Dictionary in tree.get("branches", []):
		if str(b.get("id", "")) == branch_id: return Color.html(str(b.get("color", "#CCCCCC")))
	return Color(0.8, 0.8, 0.8)
