class_name EnemyRigLoops
extends Node2D
## Pixel sheets drawn on an enemy rig from a clip's fx param (rig.json meta "loops": [{"param", "sheet", "at", "loop"}]): with "loop"
## (the default) the sheet loops while the param is up (Vaelor's soul wisps, the Gargoyle's stun stars); with "loop": false it plays once
## each time the param rises and hides when done (the Gargoyle's hit spark and death dust). `sheet` is an FxFlip effect (a full res:// folder), `at` a point of "fx_points"
## (the sprite follows that joint). Inside the rig's SubViewport, so a sheet pixel is one art pixel (rig.json "grid" rig px), the same
## pixel as the body; a sheet drawn for another pixel names its own ("cell": rig px; Syzareth's were drawn before his figure moved to grid 4). With "form" only while the rig wears that form ("": its first one; Syzareth). With "level": true it stays upright however its joint is turned (the Spearman's stun ring). A child of EnemyRigFx; drawn over the parts.
## With "free": true it is drawn on the rig's picture instead of in it, over all of him, so that the edge of the picture cannot cut it (his end).

const FIRST: String = "total"   # the name his first form has when it is put on again

var _loops: Array = []   # [param, AnimatedSprite2D, loops, was up]
var _level: Array[AnimatedSprite2D] = []
var _free: Array = []   # [sprite, its joint, the point]: not in his picture but on it
var _rig: CutoutRig = null
var _shed: bool = false   # the sheets of the form he has left are out of memory


func setup(rig: CutoutRig) -> void:
	_rig = rig
	var pts: Dictionary = rig.meta.get("fx_points", {}) as Dictionary
	for v: Variant in rig.meta.get("loops", []):
		var d: Dictionary = v as Dictionary
		var id: String = str(d.get("sheet", ""))
		var cell: float = float(d.get("cell", rig.meta.get("grid", 4)))
		var sf: SpriteFrames = FxFlip.frames(id)
		var p: Array = pts.get(str(d.get("at", "")), []) as Array
		if sf == null or p.size() != 2: continue
		var joint: Node2D = rig.joint(str(p[0]))
		if joint == null: continue
		var spr := AnimatedSprite2D.new()
		spr.sprite_frames = sf
		spr.material = FxFlip.ink(id)
		spr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		spr.scale = Vector2(cell, cell)
		var tex: Texture2D = sf.get_frame_texture("default", 0)
		spr.offset = Vector2(tex.get_width() * 0.5, tex.get_height() * 0.5) - (FxFlip._pivot[id] as Vector2)
		spr.position = Vector2(float(p[1][0]), float(p[1][1]))
		spr.z_index = int(d.get("z", 40))   # "z": a place among the parts (the fire of the Eclipsed Knight's sun burns behind him)
		spr.visible = false
		var looping: bool = bool(d.get("loop", true))
		sf.set_animation_loop("default", looping)
		if not looping: spr.animation_finished.connect(spr.hide)
		joint.add_child(spr)
		if bool(d.get("free", false)): _free.append([spr, joint, spr.position, cell])
		if bool(d.get("level", false)): _level.append(spr)
		_loops.append([str(d.get("param", "")), spr, looping, false, str(d["form"]) if d.has("form") else "*", id])


func apply(p: Dictionary) -> void:
	for f: Array in _free: _on_picture(f)
	for spr: AnimatedSprite2D in _level:
		if spr.visible: spr.global_rotation = 0.0
	var form: String = RigForm.worn(_rig)
	if form == FIRST: form = ""   # practice has put him back into it
	if not _shed and not form.is_empty(): _shed = _let_go()
	for l: Array in _loops:
		var spr: AnimatedSprite2D = l[1] as AnimatedSprite2D
		var on: bool = float(p.get(str(l[0]), 0.0)) > 0.5 and (str(l[4]) == "*" or form == str(l[4]))
		if not bool(l[2]):   # once on each rise
			if on and not bool(l[3]):
				spr.visible = true
				spr.frame = 0
				spr.play("default")
			l[3] = on
			continue
		if on == spr.visible: continue
		spr.visible = on
		if on: spr.play("default")
		else: spr.stop()


## Such a sheet hangs on the picture the rig is shown in (RigView) and goes where its joint is there. A rig without one keeps it inside.
func _on_picture(f: Array) -> void:
	var spr: AnimatedSprite2D = f[0] as AnimatedSprite2D
	var rv: RigView = _rig.get_parent().get_parent() as RigView if _rig.get_parent() is SubViewport else null
	if rv == null or rv.view == null: return
	if spr.get_parent() != rv.view:
		spr.reparent(rv.view, false)
		spr.z_index = 0
		_level.erase(spr)
	var j: Node2D = f[1] as Node2D
	spr.position = j.to_global(f[2] as Vector2) + rv.view.offset
	spr.scale = j.global_scale.abs() * float(f[3])


## He wears his second form and in a fight never goes back (in practice he does): the sheets of the first one leave the memory, once the last of them has played.
func _let_go() -> bool:
	var em: Node = get_tree().root.get_node_or_null("ExpeditionManager") if is_inside_tree() else null
	if em == null or str(em.get("mode")) == "PRACTICE": return true
	var old: Array = _loops.filter(func(l: Array) -> bool: return str(l[4]).is_empty())
	if old.any(func(l: Array) -> bool: return (l[1] as AnimatedSprite2D).visible): return false
	var ids: Array[String] = []
	for l: Array in old:
		ids.append(str(l[5])); _level.erase(l[1]); _free = _free.filter(func(f: Array) -> bool: return f[0] != l[1]); (l[1] as AnimatedSprite2D).queue_free()
	_loops = _loops.filter(func(l: Array) -> bool: return not str(l[4]).is_empty())
	FxFlip.forget(ids)
	return true
