class_name EmberIcon
extends TextureRect
## Animated Hell Ember currency icon: 4-frame flicker cut from the pixel-art-mcp sheet (frames 32x32, 2 px padding, 34 px step).

const SHEET_PATH: String = "res://assets/sprites/items/icon_hell_ember_idle.png"
const FRAME_COUNT: int = 4
const FRAME_ORIGIN: int = 2
const FRAME_STEP: int = 34
const FRAME_SIZE: int = 32
const FRAME_SEC: float = 0.11

var _frames: Array[AtlasTexture] = []
var _clock: float = 0.0


func _init() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	custom_minimum_size = Vector2(64.0, 64.0)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sheet: Texture2D = load(SHEET_PATH) as Texture2D
	if sheet == null:
		return
	for i: int in range(FRAME_COUNT):
		var atlas := AtlasTexture.new()
		atlas.atlas = sheet
		atlas.region = Rect2(float(FRAME_ORIGIN + i * FRAME_STEP), float(FRAME_ORIGIN), float(FRAME_SIZE), float(FRAME_SIZE))
		_frames.append(atlas)
	texture = _frames[0]


func _process(delta: float) -> void:
	if _frames.is_empty():
		return
	_clock += delta
	texture = _frames[int(_clock / FRAME_SEC) % FRAME_COUNT]
