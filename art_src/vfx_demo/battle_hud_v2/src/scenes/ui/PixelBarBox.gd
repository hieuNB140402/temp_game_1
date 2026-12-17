@tool
class_name PixelBarBox
extends StyleBox
## Pixel bar pieces drawn on the art-pixel grid at any width (a fill never vanishes when it gets thin):
## "back" is a sunk ink-rimmed trough with a dark floor; "fill" is a bevelled bar (light top rows, dark bottom row);
## "gem" is a faceted diamond (an AP crystal) lit or empty.

@export var kind: String = "fill"
@export var top: Color = UiTokens.EMBER_LIGHT
@export var bottom: Color = UiTokens.EMBER
@export var px: float = UiTokens.PX


func _draw(ci: RID, rect: Rect2) -> void:
	var p: float = px
	var r := Rect2(rect.position.snappedf(1.0), rect.size.snappedf(1.0))
	var rs := RenderingServer
	match kind:
		"back":
			rs.canvas_item_add_rect(ci, Rect2(r.position + Vector2(p, 0), Vector2(r.size.x - p * 2.0, r.size.y)), UiTokens.INK)
			rs.canvas_item_add_rect(ci, Rect2(r.position + Vector2(0, p), Vector2(r.size.x, r.size.y - p * 2.0)), UiTokens.INK)
			var f := r.grow(-p)
			rs.canvas_item_add_rect(ci, f, UiTokens.STONE_950)
			rs.canvas_item_add_rect(ci, Rect2(f.position, Vector2(f.size.x, p)), Color(0, 0, 0, 0.6))
			rs.canvas_item_add_rect(ci, Rect2(Vector2(f.position.x, f.end.y - p), Vector2(f.size.x, p)), Color(1, 1, 1, 0.06))
		"fill":
			if r.size.x < 1.0 or r.size.y < p * 2.0:
				return
			var f := r.grow_individual(0, -p, 0, -p) if r.size.y > p * 4.0 else r
			var rows: int = maxi(1, int(f.size.y / p))
			for j: int in range(rows):
				var c: Color = top.lerp(bottom, float(j) / float(maxi(1, rows - 1)))
				if j == 0:
					c = top.lightened(0.35)
				elif j == rows - 1:
					c = bottom.darkened(0.35)
				rs.canvas_item_add_rect(ci, Rect2(Vector2(f.position.x, f.position.y + float(j) * p), Vector2(f.size.x, p)), c)
			if f.size.x > p * 3.0:   # a bright leading edge
				rs.canvas_item_add_rect(ci, Rect2(Vector2(f.end.x - p, f.position.y), Vector2(p, f.size.y)), Color(top.lightened(0.5), 0.8))
		"gem":
			var w: int = int(r.size.x / p)
			var h: int = int(r.size.y / p)
			var cx: float = float(w - 1) * 0.5
			var cy: float = float(h - 1) * 0.5
			for y: int in range(h):
				for x: int in range(w):
					var d: float = absf(float(x) - cx) / maxf(1.0, cx + 0.5) + absf(float(y) - cy) / maxf(1.0, cy + 0.5)
					if d > 1.0:
						continue
					var col: Color = UiTokens.INK
					if d < 0.72:
						col = top.lerp(bottom, float(y) / float(maxi(1, h - 1)))
						if float(x) < cx and float(y) < cy:
							col = col.lightened(0.22)   # the lit facet
						if d < 0.25 and float(y) < cy:
							col = Color(1, 1, 1, 0.95) if top.v > 0.5 else col.lightened(0.15)
					rs.canvas_item_add_rect(ci, Rect2(r.position + Vector2(float(x), float(y)) * p, Vector2(p, p)), col)


static func make(kind_v: String, top_v: Color = UiTokens.EMBER_LIGHT, bottom_v: Color = UiTokens.EMBER) -> PixelBarBox:
	var b := PixelBarBox.new()
	b.kind = kind_v
	b.top = top_v
	b.bottom = bottom_v
	return b
