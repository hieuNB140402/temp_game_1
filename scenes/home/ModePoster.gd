class_name ModePoster
extends TextureRect
## The poster behind a tile of the MODES or the ARCHIVE: a still picture, one cell of a sheet painted from the game's own figures
## (art_src/ui_modes/). A shut tile's poster is dark.

const SHEET: String = "res://assets/sprites/ui/mode_posters.png"
const CELL: float = 160.0
const PX: float = 3.0
const ORDER: Array[String] = ["TREASURE", "ABYSS", "TRIAL", "BOUNTY", "BOSS_RUSH", "SURVIVAL"]


func setup(mode: String) -> ModePoster:
	return cut(SHEET, Vector2(CELL, CELL), 3, ORDER.find(mode))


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


func set_open(on: bool) -> void:
	modulate = Color.WHITE if on else Color(0.36, 0.36, 0.42)
