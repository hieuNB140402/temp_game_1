class_name ModePoster
extends TextureRect
## The poster behind a tile of the MODES or the ARCHIVE: a still picture, one cell of a sheet painted from the game's own figures
## (art_src/ui_modes/).

const SHEET: String = "res://assets/sprites/ui/mode_posters.png"
const PX: float = 3.0
const CELLS: Dictionary = {   # where a mode's poster lies on the sheet: CELLS of posters.py
	"TREASURE": Rect2(0, 0, 124, 141), "BOUNTY": Rect2(124, 0, 124, 141), "BOSS_RUSH": Rect2(0, 141, 124, 141), "SURVIVAL": Rect2(124, 141, 124, 141),
	"TRIAL": Rect2(0, 282, 254, 121), "ABYSS": Rect2(0, 403, 254, 121),
}


func setup(mode: String) -> ModePoster:
	cut(SHEET, Vector2.ONE, 1, 0)
	(texture as AtlasTexture).region = CELLS[mode]
	return self


## Cell `at` of a sheet with `columns` cells in a row; `tall` art pixels of it are shown (0: all).
func cut(sheet: String, cell: Vector2, columns: int, at: int, tall: float = 0.0) -> ModePoster:
	var part := AtlasTexture.new()
	part.atlas = load(sheet) as Texture2D
	part.region = Rect2(cell.x * float(at % columns), cell.y * floorf(float(at) / float(columns)), cell.x, tall if tall > 0.0 else cell.y)
	texture = part
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	size = part.region.size * PX
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	return self


## A shut tile's poster is dark.
func set_open(on: bool) -> void:
	modulate = Color.WHITE if on else Color(0.36, 0.36, 0.42)
