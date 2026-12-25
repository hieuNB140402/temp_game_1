class_name ModePoster
extends TextureRect
## The poster behind a tile of the MODES or the ARCHIVE: a still picture, one cell of a sheet painted from the game's own figures
## (art_src/ui_modes/).

const SHEET: String = "res://assets/sprites/ui/mode_posters.png"
const ARCHIVE_SHEET: String = "res://assets/sprites/ui/archive_posters.png"
const PX: float = 3.0
const CELLS: Dictionary = {   # where a mode's poster lies on the sheet: CELLS of posters.py
	"TREASURE": Rect2(0, 0, 124, 141), "BOUNTY": Rect2(124, 0, 124, 141), "BOSS_RUSH": Rect2(0, 141, 124, 141), "SURVIVAL": Rect2(124, 141, 124, 141),
	"TRIAL": Rect2(0, 282, 254, 121), "ABYSS": Rect2(0, 403, 254, 121),
}
const ARCHIVE_CELLS: Dictionary = {   # a section of the ARCHIVE: CELLS of archive_posters.py
	"MONSTERS": Rect2(0, 0, 254, 100), "HEROES": Rect2(0, 100, 254, 100), "CHRONICLE": Rect2(0, 200, 124, 100), "RELICS": Rect2(124, 200, 124, 100),
	"FEATS": Rect2(0, 300, 124, 100), "RECORDS": Rect2(124, 300, 124, 100), "PRACTICE": Rect2(0, 400, 124, 100), "LEXICON": Rect2(124, 400, 124, 100),
}


static func cell_of(id: String) -> Rect2: return CELLS[id] if CELLS.has(id) else ARCHIVE_CELLS[id]


func setup(id: String) -> ModePoster:
	cut(SHEET if CELLS.has(id) else ARCHIVE_SHEET, Vector2.ONE, 1, 0)
	(texture as AtlasTexture).region = cell_of(id)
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

