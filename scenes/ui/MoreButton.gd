class_name MoreButton
extends Control
## The "more" button of a card (what the card has no room to say, in a dialog): a small tile with three dots in the corner of a touch area
## of the full size, which reaches over the card's top margin. Used by the Shop's chests (their odds) and the Modes (their rules).

const TILE_H: float = 60.0


static func make(node_name: String, on_press: Callable) -> MoreButton:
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
		b.add_theme_stylebox_override(state, tile)
	b.pressed.connect(on_press)
	holder.add_child(b)
	return holder


class Tile extends StyleBox:
	const SIDE: float = 48.0
	var face: StyleBox

	func _draw(ci: RID, rect: Rect2) -> void:
		var at := Rect2(rect.end.x - SIDE, rect.end.y - SIDE - 10.0, SIDE, SIDE)
		face.draw(ci, at)
		for i: int in [-1, 0, 1]:
			var dot := Rect2(at.get_center() + Vector2(9.0 * i - 3.0, -3.0), Vector2(6.0, 6.0))
			RenderingServer.canvas_item_add_rect(ci, dot.grow(1.0), UiTokens.INK)
			RenderingServer.canvas_item_add_rect(ci, dot, UiKit.CREAM)
