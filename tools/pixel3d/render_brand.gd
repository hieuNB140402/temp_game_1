extends SceneTree
## Renders the Cinder Brand ignite clip from the 3D samurai: 6 key poses interpolated into 12 frames, 128x128, no anti-aliasing.
## Run (needs a GPU window): godot --path . -s tools/pixel3d/render_brand.gd -- <out_dir>

const PPU: float = 40.0
const SIZE: int = 128
const FEET_COL: float = 50.0
const FEET_ROW: float = 124.0
const YAW_DEG: float = 36.0
const PITCH_DEG: float = 10.0
const FRAMES: int = 12

var _base: Dictionary = {
	"hip_x": -0.02, "drop": 0.22, "lean": 10.0, "twist": 0.0, "head": 4.0,
	"blade": 4.0, "hand": Vector3(0.46, 1.16, 0.14), "wipe_s": 0.0, "wipe_w": 0.0,
	"wipe_free": Vector3(0.26, 1.08, 0.10), "wipe_lift": Vector3.ZERO,
	"foot_f": Vector3(0.40, 0.09, 0.22), "foot_b": Vector3(-0.46, 0.09, -0.22),
	"front": 0.0, "level": 0.0, "flame": 0.0,
}


func _keys() -> Dictionary:
	return {
		0: _k({"drop": 0.10, "lean": 4.0, "twist": -8.0, "head": 0.0, "blade": 48.0, "hand": Vector3(0.46, 0.92, 0.16), "wipe_free": Vector3(0.12, 0.85, -0.34)}),
		2: _k({"wipe_w": 0.55, "wipe_s": 0.0, "wipe_free": Vector3(0.26, 1.10, 0.08), "head": 6.0}),
		4: _k({"wipe_w": 1.0, "wipe_s": 0.20, "front": 0.20, "level": 0.65, "flame": 0.8}),
		6: _k({"wipe_w": 1.0, "wipe_s": 0.42, "wipe_lift": Vector3(0.0, 0.10, 0.0), "front": 0.66, "level": 0.95, "flame": 1.4}),
		8: _k({"wipe_w": 0.3, "wipe_s": 0.30, "wipe_free": Vector3(0.28, 1.22, 0.22), "front": 1.0, "level": 1.0, "flame": 2.0, "lean": 8.0}),
		11: _k({"drop": 0.14, "lean": 2.0, "twist": 8.0, "head": 2.0, "blade": 132.0, "hand": Vector3(0.14, 1.40, 0.12), "wipe_w": 0.0, "wipe_free": Vector3(0.06, 1.34, 0.10), "front": 1.0, "level": 1.0, "flame": 1.2}),
	}


func _k(over: Dictionary) -> Dictionary:
	var d: Dictionary = _base.duplicate()
	for key: Variant in over.keys():
		d[key] = over[key]
	return d


func _sample(keys: Dictionary, f: int) -> Dictionary:
	var frames: Array = keys.keys()
	frames.sort()
	var lo: int = int(frames[0])
	var hi: int = int(frames[frames.size() - 1])
	for fr: Variant in frames:
		if int(fr) <= f:
			lo = int(fr)
	hi = lo
	for fr: Variant in frames:
		if int(fr) > f:
			hi = int(fr)
			break
	var a: Dictionary = keys[lo]
	if hi == lo:
		return a.duplicate()
	var t: float = smoothstep(0.0, 1.0, float(f - lo) / float(hi - lo))
	var b: Dictionary = keys[hi]
	var out: Dictionary = {}
	for key: Variant in a.keys():
		var va: Variant = a[key]
		var vb: Variant = b[key]
		out[key] = (va as Vector3).lerp(vb as Vector3, t) if va is Vector3 else lerpf(float(va), float(vb), t)
	return out


func _initialize() -> void:
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out_dir: String = args[0] if args.size() > 0 else "/tmp/pixel3d_out"
	DirAccess.make_dir_recursive_absolute(out_dir)
	var vp := SubViewport.new()
	vp.size = Vector2i(SIZE, SIZE)
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_DISABLED
	vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var rig := SamuraiRig.new()
	vp.add_child(rig)
	rig.build()
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = float(SIZE) / PPU
	cam.near = 0.05
	cam.far = 40.0
	vp.add_child(cam)
	var basis: Basis = Basis(Vector3.UP, deg_to_rad(YAW_DEG)) * Basis(Vector3.RIGHT, -deg_to_rad(PITCH_DEG))
	var feet_point := Vector3(-0.04, 0.0, 0.0)
	var target: Vector3 = feet_point + basis.y * ((FEET_ROW - float(SIZE) * 0.5) / -PPU * -1.0) - basis.x * ((FEET_COL - float(SIZE) * 0.5) / PPU)
	cam.global_transform = Transform3D(basis, target + basis.z * 10.0)
	var keys: Dictionary = _keys()
	for f: int in range(FRAMES):
		var pose: Dictionary = _sample(keys, f)
		pose["seed"] = 1000 + f
		rig.apply(pose)
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var img: Image = vp.get_texture().get_image()
		img.save_png("%s/f%02d.png" % [out_dir, f])
	print("rendered ", FRAMES, " frames to ", out_dir)
	quit()
