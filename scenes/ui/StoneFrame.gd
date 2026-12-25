class_name StoneFrame
extends StyleBox
## The frames of the skill screen and of a skill's card in battle, drawn with the stone kit (StoneSkin): "card" and "band" the thin
## stone frame, "slot" a dark one, "card_on" (equipped), "card_pick" (picked: a glow too) and "card_call" (it can go into the tapped
## slot) with a coloured line inside, "plaque" the title ribbon; "_open": hollow, to lie over a picture.

const RING: Dictionary = {"card_on": Color("b8863a"), "card_pick": Color("ffd97a"), "card_call": Color("8fe0ff")}

@export var kind: String = "card"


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
	var r := Rect2(rect.position.round(), rect.size.round())
	var patch: String = {"plaque": "ribbon_s"}.get(kind.trim_suffix("_open"), "card") as String
	if patch == "ribbon_s":
		StoneSkin.draw(ci, patch, r)
		return
	var hollow: bool = kind.ends_with("_open")
	var tone: String = kind.trim_suffix("_open")
	if tone == "card_pick":
		var tb := TriBatch.new()
		for i: int in 5:   # a glow around the frame only: the picture lies under this box
			var o: Rect2 = r.grow(12.0 - float(i) * 2.4)
			for e: Rect2 in [Rect2(o.position, Vector2(o.size.x, r.position.y - o.position.y)), Rect2(o.position.x, r.end.y, o.size.x, o.end.y - r.end.y),
					Rect2(o.position.x, r.position.y, r.position.x - o.position.x, r.size.y), Rect2(r.end.x, r.position.y, o.end.x - r.end.x, r.size.y)]:
				tb.rect(e, Color(1.0, 0.75, 0.25, 0.16))
		tb.flush(ci)
	StoneSkin.draw(ci, "frame" if hollow else "card", r, Color(0, 0, 0, 0) if tone != "slot" else Color("17191c"), Color("111315"), 1.25 if tone != "card" and tone != "band" else 1.0,
		StoneSkin.PX, RING.get(tone, Color(0, 0, 0, 0)) as Color)

