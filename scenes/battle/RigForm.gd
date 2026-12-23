class_name RigForm
extends RefCounted
## A hero with a second form (Valeria Veyr): the same joints and clips, other pictures. RigSwap.apply calls turn() when a clip has a "form" track.
##   rig.json "forms": {name: {"dir": folder beside rig.json, "origins": {part: its picture's corner, where it differs}, "ash": as RigSwap's}}
##   clip "form": [[t, name]]   from t on she is the other one, and stays so in every clip after it


static var _held: Array[Texture2D] = []   # the pictures of this fight's hero's other form: read as the fight loads, so the change does not stop the game


static func hold(json_path: String) -> void:
	_held.clear()
	var data: Dictionary = RigFile.read(json_path)
	for f: Variant in (data.get("forms", {}) as Dictionary).values():
		for p: Variant in data.get("parts", []) as Array: _held.append(load(json_path.get_base_dir() + "/" + str((f as Dictionary)["dir"]) + str((p as Dictionary)["texture"])) as Texture2D)


static func turn(rig: CutoutRig, clip: Dictionary, t: float) -> void:
	for k: Variant in clip.get("form", []) as Array:
		if t + 0.0001 >= float((k as Array)[0]): wear(rig, str((k as Array)[1]))


static func worn(rig: CutoutRig) -> String:
	return str(rig.get_meta("form")) if rig.has_meta("form") else ""


static func wear(rig: CutoutRig, form: String) -> void:
	var f: Dictionary = (rig.meta.get("forms", {}) as Dictionary).get(form, {}) as Dictionary
	if f.is_empty() or worn(rig) == form: return
	rig.set_meta("form", form)
	var moved: Dictionary = f.get("origins", {}) as Dictionary
	for v: Variant in rig.meta.get("parts", []) as Array:
		var p: Dictionary = v as Dictionary
		var spr: Sprite2D = rig.sprite(str(p["name"]))
		spr.texture = load(spr.texture.resource_path.get_base_dir() + "/" + str(f["dir"]) + str(p["texture"])) as Texture2D
		var from: Array = p["origin"] as Array
		var to: Array = moved.get(str(p["name"]), from) as Array
		spr.offset += Vector2(float(to[0]) - float(from[0]), float(to[1]) - float(from[1]))
	if rig.has_meta("ash_mat"): rig.remove_meta("ash_mat")
