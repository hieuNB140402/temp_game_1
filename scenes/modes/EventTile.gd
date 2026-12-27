class_name EventTile
extends RefCounted
## What EventBoard is made of: a tile (a picture, how much, what of, a price) and the plate under it (what a choice costs or does).

const HARM: Color = Color("ff8a78")
const LINE_GAP: float = 3.0


## One tile: the picture, how much, what of, and a price. In a board to pick from it is a button, the picked one lit.
static func tile(panel: Control, t: Dictionary, r: Rect2, pick: bool, lit_up: bool, on_tap: Callable) -> void:
	var off: bool = bool(t.get("off", false))
	var host: Control = ScenePage.tap("EventTile_%s" % str(t["id"]), "an event tile: a frame of its own, lit when picked", on_tap) if pick else Control.new()
	if not pick: host.name = "EventTile_%s" % str(t["id"]); host.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ScenePage.put(panel, host, r)
	var col: Color = t.get("col", UiTokens.GOLD_LIGHT) as Color
	var face := Panel.new()
	face.add_theme_stylebox_override("panel", HomeChrome.make("chip"))
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ScenePage.put(host, face, Rect2(Vector2.ZERO, r.size))
	if pick and lit_up:
		var lit := Panel.new()
		var box := StyleBoxFlat.new()
		box.bg_color = Color(col, 0.17); box.border_color = col; box.set_border_width_all(4)
		lit.add_theme_stylebox_override("panel", box)
		lit.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ScenePage.put(host, lit, Rect2(Vector2(9, 9), r.size - Vector2(18, 18)))
	var price: float = 62.0 if t.has("gold") else 0.0
	var words: float = 62.0 + 38.0 + price
	var side: float = clampf(r.size.y - words - 44.0, 72.0, minf(176.0, r.size.x - 60.0))
	var y: float = maxf(16.0, (r.size.y - words - side - 6.0) * 0.5)
	var ic: TextureRect = UiKit.icon_rect(str(t["icon"]), roundi(side))
	UiKit.crisp(ic)
	ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ScenePage.put(host, ic, Rect2(Vector2((r.size.x - side) * 0.5, y), Vector2(side, side)))
	y += side + 4.0
	var big: Label = ScenePage.line(host, str(t["big"]), 50, UiKit.CREAM, Rect2(20, y, r.size.x - 40, 62), true, 26)
	big.add_theme_font_override("font", UiTokens.title_font())
	UiKit.fit_font(big, r.size.x - 40.0, 50, 26)
	y += 62.0
	ScenePage.line(host, str(t["sub"]), 28, col, Rect2(20, y, r.size.x - 40, 38))
	y += 40.0
	if t.has("gold"):
		var chip: CostChip = CostChip.new().setup("gold", int(t["gold"]), 28, bool(t.get("short", false))).as_price()
		if bool(t.get("sold", false)): chip.value_label.text = Loc.t("SOLD")
		host.add_child(chip)
		chip.reset_size()
		chip.position = Vector2((r.size.x - chip.size.x) * 0.5, y)
	if off: host.modulate = Color(0.5, 0.5, 0.54)


## The plate: what a choice costs or does, its picture at the left.
static func note(panel: Control, n: Dictionary, r: Rect2) -> void:
	if n.is_empty(): return
	var box := Control.new()
	box.name = "Note"
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ScenePage.put(panel, box, r)
	var col: Color = HARM if bool(n.get("harm", false)) else UiKit.CREAM
	var narrow: bool = r.size.x < 700.0
	var side: float = 64.0 if narrow else 84.0
	var head: String = str(n.get("name", ""))
	var body: String = str(n.get("text", ""))
	var tw: float = r.size.x - side - 44.0
	var font: Font = UiTokens.bold_font()
	var head_h: float = 50.0 if not head.is_empty() else 0.0
	var px: int = 32
	var lines: PackedStringArray = _broken(body, font, px, tw)
	while px > 21 and float(lines.size()) * (font.get_height(px) + LINE_GAP) > r.size.y - head_h:
		px -= 1
		lines = _broken(body, font, px, tw)
	var ts := Vector2(0.0, float(lines.size()) * (font.get_height(px) + LINE_GAP))
	for ln: String in lines: ts.x = maxf(ts.x, font.get_string_size(ln, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x)
	var title: Font = UiTokens.title_font()
	var hs: float = title.get_string_size(head, HORIZONTAL_ALIGNMENT_LEFT, -1, 38).x if not head.is_empty() else 0.0
	var wide: float = minf(tw, maxf(ts.x, hs) + 6.0)
	var x: float = (r.size.x - side - 18.0 - wide) * 0.5
	var ic: TextureRect = UiKit.icon_rect(str(n["icon"]), roundi(side))
	UiKit.crisp(ic)
	ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ScenePage.put(box, ic, Rect2(Vector2(x, (r.size.y - side) * 0.5), Vector2(side, side)))
	x += side + 18.0
	var y: float = maxf(0.0, (r.size.y - head_h - ts.y) * 0.5)
	if head_h > 0.0:
		var h: Label = ScenePage.line(box, head, 38, col, Rect2(x, y, wide, head_h), false, 26)
		h.add_theme_font_override("font", title)
		UiKit.fit_font(h, wide, 38, 26)
	var l: Label = ArchiveArt.text("\n".join(lines), px, UiKit.CREAM if head_h > 0.0 else col, false)
	ScenePage.put(box, l, Rect2(x, y + head_h, wide, ts.y))


## Broken into lines here, not by the Label: the plate must know its height before it is drawn.
static func _broken(words: String, font: Font, px: int, room: float) -> PackedStringArray:
	var out: PackedStringArray = []
	var now: String = ""
	for w: String in words.split(" ", false):
		var next: String = w if now.is_empty() else now + " " + w
		if not now.is_empty() and font.get_string_size(next, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > room:
			out.append(now)
			next = w
		now = next
	out.append(now)
	return out
