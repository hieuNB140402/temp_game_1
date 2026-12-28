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
	if bool(rig.meta.get("snap", false)):   # the whole figure on one pixel grid (rig.json "grid"), however its parts are turned (telegraph_glow.gdshader)
		view.set_instance_shader_parameter("cells", float(px) / float(rig.meta.get("grid", 6)))
	add_child(view)
	if rig.meta.has("shroud"): DreadShroud.attach(self)
	return true


## A rig nobody sees (a hidden tab) is not drawn; its clip still runs.
func _notification(what: int) -> void:
	if what == NOTIFICATION_VISIBILITY_CHANGED and _vp != null:
		var seen: bool = is_visible_in_tree()
		_vp.size = Vector2i.ONE * (int(rig.meta.get("size", 256)) if seen else 2)   # nor does its picture take memory (3 MB)
		_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if seen else SubViewport.UPDATE_DISABLED


## A point of the blade (0 = hilt, 1 = tip) in world coordinates.
func blade_world(frac: float) -> Vector2:
	return view.to_global(rig.blade_point(frac) + view.offset)


## A point given in rig px relative to the rig origin (the anchor the clips are authored around; the hero's feet) in world coordinates, scale included.
func rig_world(p: Vector2) -> Vector2:
	return view.to_global(p / float(rig.meta.get("scale", 1)))


## A named rig point (rig.json "fx_points": {name: [joint, [x, y]]}) where it is now, in world coordinates; the unit's feet when unknown.
func point_world(point: String) -> Vector2:
	var p: Array = (rig.meta.get("fx_points", {}) as Dictionary).get(point, []) as Array
	var j: Node2D = rig.joint(str(p[0])) if p.size() == 2 else null
	if j == null: return view.global_position
	return view.to_global(j.to_global(Vector2(float(p[1][0]), float(p[1][1]))) + view.offset)


## When a clip's blow lands (s into the clip): its "hit" (rig.json), else its last rising "impact" fx key, else 0.
func hit_time(clip: String) -> float:
	var a: Dictionary = (rig.meta.get("anims", {}) as Dictionary).get(clip, {}) as Dictionary
	if a.has("hit"): return float(a["hit"])
	var t_hit: float = 0.0
	for k: Variant in ((a.get("fx", {}) as Dictionary).get("impact", []) as Array):
		if float((k as Array)[1]) > 0.0 and t_hit <= 0.0: t_hit = float((k as Array)[0])
	return t_hit


func snapshot() -> Dictionary:
	if DisplayServer.get_name() == "headless":
		return {}   # no frames are drawn without a renderer
	var tex: Texture2D = RigShot.take(_vp.get_texture())
	if tex == null:
		var img: Image = _vp.get_texture().get_image()
		if img == null or img.is_empty():
			return {}   # no frame to copy (the headless dummy renderer)
		tex = ImageTexture.create_from_image(img)
	return {"tex": tex, "centered": false, "offset": view.offset, "pos": view.global_position, "scale": view.scale}
