class_name EmberIcon
extends TextureRect
## Animated Hell Ember currency icon: 4 flame frames (64x64, 2 px padding, 68 px step) played back and forth.

const SHEET_PATH: String = "res://assets/sprites/items/icon_hell_ember_idle.png"
const FRAME_COUNT: int = 4
const FRAME_ORIGIN: int = 2
const FRAME_STEP: int = 68
const FRAME_SIZE: int = 64
## Ping-pong order, so the flame grows and settles instead of snapping back.
const ORDER: Array[int] = [0, 1, 2, 3, 2, 1]
const FRAME_SEC: float = 0.11

var _frames: Array[AtlasTexture] = []
var _clock: float = 0.0


func _init() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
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
	texture = _frames[ORDER[int(_clock / FRAME_SEC) % ORDER.size()]]
