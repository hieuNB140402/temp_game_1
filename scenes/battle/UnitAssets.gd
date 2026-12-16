class_name UnitAssets
extends RefCounted
## Asset lookups for UnitActor (kept out of the actor to stay under the script size limit).


static func sprite_frames_path(base_dir: String, uid: String) -> String:
	for fname: String in ["%s.tres" % uid, "%s_frames.tres" % uid]:
		if ResourceLoader.exists(base_dir + fname):
			return base_dir + fname
	return ""


static func sprite_frames_offset(base_dir: String) -> Vector2:
	var meta_path: String = base_dir + "engine-export.json"
	if FileAccess.file_exists(meta_path):
		var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string(meta_path))
		if typeof(raw) == TYPE_DICTIONARY:
			var off: Array = (raw as Dictionary).get("mapping", {}).get("godot_animated_sprite_2d_uncentered", {}).get("offset", [])
			if off.size() == 2:
				return Vector2(float(off[0]), float(off[1]))
	return Vector2(-260.0, -360.0)
