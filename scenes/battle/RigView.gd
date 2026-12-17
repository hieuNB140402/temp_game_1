class_name RigView
extends Node2D
## Renders a CutoutRig into a small SubViewport and shows it through a Sprite2D (nearest filter, scaled up). A UnitActor can then treat the rig like an
## AnimatedSprite2D: one material for flash / rim / outline, and one snapshot texture for afterimages. Lowering `size` in rig.json trades sharpness for memory.

var rig: CutoutRig
var view: Sprite2D
var _vp: SubViewport


## Creates a RigView under `parent` when `json_path` exists and loads; null otherwise (the unit then keeps using its SpriteFrames).
static func attach(parent: Node, json_path: String) -> RigView:
	if not FileAccess.file_exists(json_path):
		return null
	var rv := RigView.new()
	parent.add_child(rv)
	if rv.setup(json_path):
		return rv
	rv.queue_free()
	return null


func setup(json_path: String) -> bool:
	var r := CutoutRig.new()
	if not r.load_rig(json_path):
		r.free()
		return false
	rig = r
	var px: int = int(rig.meta.get("size", 256))
	var scale_up: float = float(rig.meta.get("scale", 2))
	_vp = SubViewport.new()
	_vp.size = Vector2i(px, px)
	_vp.transparent_bg = true
	_vp.disable_3d = true
	_vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_vp)
	_vp.add_child(rig)
	view = Sprite2D.new()
	view.texture = _vp.get_texture()
	view.centered = false
	view.scale = Vector2(scale_up, scale_up)
	var off: Array = rig.meta.get("offset", [-256, -488]) as Array
	view.offset = Vector2(float(off[0]), float(off[1])) / scale_up
	view.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(view)
	return true


## A point of the blade (0 = hilt, 1 = tip) in world coordinates.
func blade_world(frac: float) -> Vector2:
	return view.to_global(rig.blade_point(frac) + view.offset)


## A point given in rig px relative to the rig origin (the anchor the clips are authored around; the hero's feet) in world coordinates, scale included.
func rig_world(p: Vector2) -> Vector2:
	return view.to_global(p / float(rig.meta.get("scale", 1)))


func snapshot() -> Dictionary:
	if DisplayServer.get_name() == "headless":
		return {}   # no frames are drawn without a renderer
	var img: Image = _vp.get_texture().get_image()
	if img == null or img.is_empty():
		return {}   # no frame to copy (the headless dummy renderer)
	var tex: ImageTexture = ImageTexture.create_from_image(img)
	return {"tex": tex, "centered": false, "offset": view.offset, "pos": view.global_position, "scale": view.scale}
