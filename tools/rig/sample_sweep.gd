extends SceneTree
## Bakes the path a clip's katana sweeps into rig.json (anims.<clip>.sweep), so ClashFx can draw the smear exactly along the blade without touching the live rig.
## Points are in canvas px relative to the rig origin: tip (blade fraction 1.0), mid (0.62) and near (0.88).
## godot --headless --path . -s tools/rig/sample_sweep.gd -- <res://.../rig.json> <clip> <t0> <t1> <dt>
## Run it after `build_rig.py build` (which rewrites rig.json) whenever the clip changes.

func _initialize() -> void:
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var rv := RigView.new()
	root.add_child(rv)
	if not rv.setup(args[0]):
		print("RIG LOAD FAILED")
		quit()
		return
	var k: float = float(rv.rig.meta.get("scale", 1))
	var t0: float = float(args[2])
	var t1: float = float(args[3])
	var dt: float = float(args[4])
	var tips: Array = []
	var mids: Array = []
	var nears: Array = []
	var t: float = t0
	while t <= t1 + 0.0001:
		rv.rig.seek(args[1], t)
		await process_frame
		for pair: Array in [[1.0, tips], [0.62, mids], [0.88, nears]]:
			var w: Vector2 = rv.blade_world(float(pair[0]))   # rv sits at the origin: world == px relative to the rig origin, times the view scale
			(pair[1] as Array).append([snappedf(w.x, 0.1), snappedf(w.y, 0.1)])
		t += dt
	var path: String = ProjectSettings.globalize_path(args[0])
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path)) as Dictionary
	(data["anims"] as Dictionary)[args[1]]["sweep"] = {"t0": t0, "dt": dt, "tip": tips, "mid": mids, "near": nears}
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify(data, " "))
	f.close()
	print("SWEEPDONE ", tips.size(), " samples, view scale ", k)
	quit()
