class_name MoreButton
extends Control
## The "more" button of a card (what the card has no room to say, in a dialog): a small tile with three dots in the corner of a touch area
## of the full size, which reaches over the card's top margin. `lit`: larger (`side`), with a gold rim, where nothing else says that it is there. Used by the Shop's chests (their odds) and the Modes (their rules).

const TILE_H: float = 60.0
const LIT_SIDE: float = 68.0


static func make(node_name: String, on_press: Callable, lit: bool = false, side: float = LIT_SIDE) -> MoreButton:
	var holder := MoreButton.new()
	holder.custom_minimum_size = Vector2(UiTokens.TOUCH, TILE_H)
	var b := Button.new()
	b.name = node_name
	b.focus_mode = Control.FOCUS_NONE
	b.size = Vector2(UiTokens.TOUCH, UiTokens.TOUCH)
	b.position.y = TILE_H + 4.0 - UiTokens.TOUCH
	ShopStyle.states(b, "slate")
	for state: String in ["normal", "hover", "pressed", "hover_pressed"]:
		var tile := Tile.new()
		tile.face = b.get_theme_stylebox(state)
		tile.lit = lit
		tile.lit_side = side
		b.add_theme_stylebox_override(state, tile)
	b.pressed.connect(on_press)
	holder.add_child(b)
	return holder


class Tile extends StyleBox:
	const SIDE: float = 48.0
	var face: StyleBox
	var lit: bool = false
	var lit_side: float = LIT_SIDE

	func _draw(ci: RID, rect: Rect2) -> void:
		var side: float = lit_side if lit else SIDE
		var at := Rect2(rect.end.x - side, rect.end.y - side - (4.0 if lit else 10.0), side, side)
		face.draw(ci, at)
		var u: float = (10.0 if side > 80.0 else 8.0) if lit else 6.0
		if lit:   # a rim of gold on the stone, its corners cut
			for r: Rect2 in [Rect2(at.position + Vector2(4.0, 0.0), Vector2(side - 8.0, 4.0)), Rect2(at.position + Vector2(4.0, side - 4.0), Vector2(side - 8.0, 4.0)),
					Rect2(at.position + Vector2(0.0, 4.0), Vector2(4.0, side - 8.0)), Rect2(at.position + Vector2(side - 4.0, 4.0), Vector2(4.0, side - 8.0))]:
				RenderingServer.canvas_item_add_rect(ci, r, UiKit.GOLD)
		for i: int in [-1, 0, 1]:
			var dot := Rect2(at.get_center() + Vector2(1.6 * u * i - u * 0.5, -u * 0.5), Vector2(u, u))
			RenderingServer.canvas_item_add_rect(ci, dot.grow(1.0), UiTokens.INK)
			RenderingServer.canvas_item_add_rect(ci, dot, UiKit.GOLD if lit else UiKit.CREAM)
