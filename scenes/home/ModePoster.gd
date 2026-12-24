class_name ModePoster
extends TextureRect
## The poster behind a mode's tile: a still picture, one cell of a sheet painted from the game's own figures (art_src/ui_modes/posters.py).
## A shut mode's poster is dark.

const SHEET: String = "res://assets/sprites/ui/mode_posters.png"
const CELL: float = 160.0
const PX: float = 3.0
const ORDER: Array[String] = ["TREASURE", "ABYSS", "TRIAL", "BOUNTY", "BOSS_RUSH", "SURVIVAL"]


func setup(mode: String) -> ModePoster:
	var at: int = ORDER.find(mode)
	var cell := AtlasTexture.new()
	cell.atlas = load(SHEET) as Texture2D
	cell.region = Rect2(CELL * float(at % 3), CELL * float(at / 3), CELL, CELL)
	texture = cell
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	size = Vector2(CELL, CELL) * PX
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	return self


func set_open(on: bool) -> void:
	modulate = Color.WHITE if on else Color(0.36, 0.36, 0.42)
