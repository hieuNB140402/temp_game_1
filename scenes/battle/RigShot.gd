class_name RigShot
extends RefCounted
## A copy of a rig's picture as it is now, for the afterimages: made on the graphics chip. Reading the picture back and sending it up again made the phone wait
## for everything drawn so far, 15 to 40 ms for each ghost of a dash. A copy nothing shows any more is used again.

static var _held: Array = []   # [Texture2DRD, size]


## null when the renderer has no such device (headless, the compatibility renderer): the caller reads the picture back then.
static func take(from: Texture2D) -> Texture2D:
	var rd: RenderingDevice = RenderingServer.get_rendering_device()
	if rd == null: return null
	var src: RID = RenderingServer.texture_get_rd_texture(from.get_rid())
	if not src.is_valid() or not rd.texture_is_valid(src): return null
	var f: RDTextureFormat = rd.texture_get_format(src)
	var size := Vector2i(f.width, f.height)
	if (f.usage_bits & RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT) == 0: return null
	var tex: Texture2DRD = _free(size)
	if tex == null: tex = _new(rd, size, f.format)
	if tex == null or rd.texture_copy(src, tex.texture_rd_rid, Vector3.ZERO, Vector3.ZERO, Vector3(size.x, size.y, 1.0), 0, 0, 0, 0) != OK: return null
	return tex


static func _free(size: Vector2i) -> Texture2DRD:
	for h: Array in _held:
		if h[1] == size and (h[0] as Texture2DRD).get_reference_count() <= 2: return h[0] as Texture2DRD   # the list's own hold and the one of this very line
	return null


static func _new(rd: RenderingDevice, size: Vector2i, format: RenderingDevice.DataFormat) -> Texture2DRD:
	var g := RDTextureFormat.new()
	g.width = size.x; g.height = size.y; g.format = format
	g.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	var rid: RID = rd.texture_create(g, RDTextureView.new())
	if not rid.is_valid(): return null
	var tex := Texture2DRD.new()
	tex.texture_rd_rid = rid
	_held.append([tex, size])
	return tex


## The fights are over (FxFlip.release): the copies nothing shows go.
static func release() -> void:
	var rd: RenderingDevice = RenderingServer.get_rendering_device()
	if rd == null: return
	for i: int in range(_held.size() - 1, -1, -1):
		var tex: Texture2DRD = _held[i][0]
		if tex.get_reference_count() > 2: continue
		var rid: RID = tex.texture_rd_rid
		tex.texture_rd_rid = RID()
		rd.free_rid(rid)
		_held.remove_at(i)
