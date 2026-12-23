class_name GearInk
extends Control
## The words of every cell of a bag (rank letters, level) drawn by one node over the grid: all the shadows, then all the outlines, then
## all the letters. As labels in their cells each pair costs six draw calls; together they cost a handful for the whole bag.

const OUTLINE: int = 5
var grid: GridContainer


func _init(new_grid: GridContainer) -> void:
	grid = new_grid
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	grid.sort_children.connect(queue_redraw)


func _draw() -> void:
	var font: Font = UiTokens.bold_font()
	var cells: Array[GearCell] = []
	for c: Node in grid.get_children():
		if (c as GearCell).visible: cells.append(c as GearCell)
	for step: int in 3:
		for size_px: int in [20, 24]:   # the rank above, the level below
			for cell: GearCell in cells:
				var words: String = cell.rank if size_px == 20 else cell.level_text()
				var wide: float = font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1.0, size_px).x
				var box: Vector2 = Vector2(14.0, 42.0) if size_px == 20 else Vector2(cell.size.y - 46.0, cell.size.y - 12.0)
				var y: float = floorf((box.x + box.y - font.get_height(size_px)) * 0.5) + font.get_ascent(size_px)
				var at: Vector2 = (grid.position - position + cell.position + Vector2(cell.size.x - 18.0 - ceilf(wide), y)).round()
				match step:
					0: draw_string(font, at + Vector2(1.0, 3.0), words, HORIZONTAL_ALIGNMENT_LEFT, -1.0, size_px, Color(0.0, 0.0, 0.0, 0.5))
					1: draw_string_outline(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1.0, size_px, OUTLINE, UiTokens.INK)
					2: draw_string(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1.0, size_px, cell.rank_ink() if size_px == 20 else UiKit.CREAM)
