class_name StoneFrame
extends StyleBox
## The ornate stone frames of the skill screen (the owner's mock-up, 2026-12-22): nine patches cut from one pixel sheet that
## art_src/ui_skill_tree/make_frames.py draws ("_open": hollow, to lie over a picture). The edges and the face tile, so the pixels never stretch; crystals, clamps and glows reach
## outside the box. `crest`: a red gem in the middle of the top edge; `clasps`: one in the middle of each side.

const SHEET: String = "res://assets/sprites/ui/skill_frames.png"
const PAD: float = 24.0                       # what each patch has around its box
## [its place in the sheet, the size of its corners]
const PATCH: Dictionary = {
	"panel": [Rect2(0, 0, 320, 320), 112.0],
	"band": [Rect2(322, 0, 248, 248), 64.0],
	"card": [Rect2(572, 0, 208, 208), 48.0],
	"card_open": [Rect2(0, 322, 208, 208), 48.0],
	"card_on": [Rect2(210, 322, 208, 208), 48.0],
	"card_on_open": [Rect2(420, 322, 208, 208), 48.0],
	"card_pick": [Rect2(630, 322, 208, 208), 48.0],
	"card_pick_open": [Rect2(0, 532, 208, 208), 48.0],
	"card_call": [Rect2(210, 532, 208, 208), 48.0],
	"card_call_open": [Rect2(420, 532, 208, 208), 48.0],
	"slot": [Rect2(630, 532, 208, 208), 48.0],
	"plate": [Rect2(0, 742, 448, 180), 122.0],
	"clasp": [Rect2(450, 742, 100, 168), 24.0],
	"plaque": [Rect2(0, 924, 448, 158), 114.0],
	"crest": [Rect2(450, 924, 192, 100), 24.0],
}

static var _tex: Texture2D = null            # held here: the drawing server only keeps its number

@export var kind: String = "card"
@export var crest: bool = false
@export var clasps: bool = false


static func make(new_kind: String) -> StoneFrame:
	var s := StoneFrame.new()
	s.kind = new_kind
	return s


func pad(x: float, top: float, bottom: float) -> StoneFrame:
	content_margin_left = x; content_margin_right = x; content_margin_top = top; content_margin_bottom = bottom
	return self


func _draw(ci: RID, rect: Rect2) -> void:
	if rect.size.x < 24.0 or rect.size.y < 24.0:
		return
	if _tex == null: _tex = load(SHEET) as Texture2D
	var r := Rect2(rect.position.round(), rect.size.round())
	var p: Array = PATCH[kind]
	var out: Rect2 = r.grow(PAD)
	var m := Vector2(minf(float(p[1]), out.size.x * 0.5), minf(float(p[1]), out.size.y * 0.5))
	RenderingServer.canvas_item_add_nine_patch(ci, out, p[0] as Rect2, _tex.get_rid(), m, m, RenderingServer.NINE_PATCH_TILE, RenderingServer.NINE_PATCH_TILE)
	var mid: Vector2 = r.get_center().round()
	if crest: _stamp(ci, "crest", Vector2(mid.x, r.position.y + 3.0))
	if clasps:
		_stamp(ci, "clasp", Vector2(r.position.x + 7.0, mid.y))
		_stamp(ci, "clasp", Vector2(r.end.x - 7.0, mid.y))


func _stamp(ci: RID, what: String, at: Vector2) -> void:
	var src: Rect2 = (PATCH[what] as Array)[0]
	_tex.draw_rect_region(ci, Rect2((at - src.size * 0.5).round(), src.size), src)
