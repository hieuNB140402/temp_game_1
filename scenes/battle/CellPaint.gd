class_name CellPaint
extends SubViewport
## A shader that works out a colour for every art pixel (smoke, fire, a crawling shadow) drawn once for each of them in a small picture of its own, not once for each of the 25 to 40
## screen pixels an art pixel covers on a phone. `paint` carries the shader; `target` (a Sprite2D or a TextureRect with the nearest filter) shows the picture and holds this node,
## so nothing is drawn while it is hidden. The look is the same: such a shader begins with floor(UV * cells).

const SHOW: String = """shader_type canvas_item;
render_mode unshaded;
void fragment() { COLOR = texture(TEXTURE, UV); }"""   # the tint of what holds it does not reach it, as with a shader that writes COLOR itself
static var _show: ShaderMaterial
static var _own: Dictionary = {}   # shader -> the same, storing its colours as they are (blend_disabled) for the picture to be laid over the arena later

var paint: Control


static func on(target: CanvasItem, shader: Shader, cells: Vector2, source: Texture2D = null) -> CellPaint:
	var c := CellPaint.new()
	c.size = Vector2i(cells.ceil())   # a grid that does not go into the picture evenly (Valeria: 960 px, 7 a cell) keeps its broken last cell
	c.transparent_bg = true
	c.disable_3d = true
	c.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	c.render_target_update_mode = SubViewport.UPDATE_WHEN_PARENT_VISIBLE
	if source == null:
		c.paint = ColorRect.new()
	else:
		var pic := TextureRect.new()
		pic.texture = source
		pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		c.paint = pic
	c.paint.size = cells
	var m := ShaderMaterial.new()
	m.shader = _stored(shader)
	c.paint.material = m
	c.add_child(c.paint)
	target.add_child(c)
	if _show == null:
		_show = ShaderMaterial.new()
		_show.shader = Shader.new()
		_show.shader.code = SHOW
	target.material = _show
	target.set("texture", c.get_texture())
	target.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	return c


func ink() -> ShaderMaterial: return paint.material as ShaderMaterial


static func _stored(shader: Shader) -> Shader:
	if not _own.has(shader):
		var s := Shader.new()
		s.code = shader.code.replace("render_mode unshaded;", "render_mode unshaded, blend_disabled;")
		_own[shader] = s
	return _own[shader] as Shader
