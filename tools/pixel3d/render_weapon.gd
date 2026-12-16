extends SceneTree
## Renders the katana + FX layer for the 2D/3D hybrid. The plan JSON lists frames with canvas-space hilt positions (512x512 cell,
## y down); the 128x128 output maps x4 onto that canvas. A frame with a "ward" key also renders the back half of the flame ring
## into b%02d.png (to sit behind the 2D body); w%02d.png holds the katana and the front half.
## Run (GPU window): godot --path . -s tools/pixel3d/render_weapon.gd -- <plan.json> <out_dir>

const PPU: float = 40.0
const SIZE: int = 128
const CANVAS_TO_LOGICAL: float = 0.25
const POINT_KEYS: Array[String] = ["hilt", "aura_center", "drip_from", "ring_center", "ward_center", "orbit_center"]
const LEN_KEYS: Array[String] = ["aura_rx", "aura_ry", "ring_rx", "ring_ry", "ward_rx", "ward_ry", "ward_h", "orbit_rx", "orbit_ry"]


func _world_pt(p: Array) -> Vector3:
	return Vector3((float(p[0]) * CANVAS_TO_LOGICAL - float(SIZE) * 0.5) / PPU, (float(SIZE) * 0.5 - float(p[1]) * CANVAS_TO_LOGICAL) / PPU, 0.0)


func _shoot(vp: SubViewport, path: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	vp.get_texture().get_image().save_png(path)


func _initialize() -> void:
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[0])) as Dictionary
	var out_dir: String = args[1]
	DirAccess.make_dir_recursive_absolute(out_dir)
	var vp := SubViewport.new()
	vp.size = Vector2i(SIZE, SIZE)
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_DISABLED
	vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var rig := WeaponRig.new()
	vp.add_child(rig)
	rig.build()
	var ward := WardRig.new()
	vp.add_child(ward)
	ward.build()
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = float(SIZE) / PPU
	cam.near = 0.05
	cam.far = 40.0
	vp.add_child(cam)
	cam.global_position = Vector3(0.0, 0.0, 10.0)
	var frames: Array = plan["frames"]
	for i: int in range(frames.size()):
		var f: Dictionary = (frames[i] as Dictionary).duplicate()
		for key: String in POINT_KEYS:
			if f.has(key):
				f[key] = _world_pt(f[key] as Array)
		for key: String in LEN_KEYS:
			if f.has(key):
				f[key] = float(f[key]) * CANVAS_TO_LOGICAL / PPU
		rig.apply(f)
		if f.has("ward"):
			rig.visible = false
			f["ward_pass"] = "back"
			ward.apply(f)
			await _shoot(vp, "%s/b%02d.png" % [out_dir, i])
			rig.visible = true
		f["ward_pass"] = "front"
		ward.apply(f)
		await _shoot(vp, "%s/w%02d.png" % [out_dir, i])
	print("weapon layers: ", frames.size())
	quit()
