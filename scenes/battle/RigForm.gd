class_name RigForm
extends RefCounted
## A hero with a second form (Valeria Veyr): the same joints and clips, other pictures. RigSwap.apply calls turn() when a clip has a "form" track.
##   rig.json "forms": {name: {"dir": folder beside rig.json, "origins": {part: its picture's corner, where it differs}, "ash": as RigSwap's}}
##   clip "creep": [[t, rig y], ...] before its "form": the other form's pictures come up her part by part, each as the line passes its middle (the fire that turns her)
##   clip "form": [[t, name]]   from t on she is the other one, and stays so in every clip after it


static var _held: Array[Texture2D] = []   # the pictures of this fight's hero's other form: read as the fight loads, so the change does not stop the game


static func hold(json_path: String) -> void:
	_held.clear()
	var data: Dictionary = RigFile.read(json_path)
	for f: Variant in (data.get("forms", {}) as Dictionary).values():
		for p: Variant in data.get("parts", []) as Array: _held.append(load(json_path.get_base_dir() + "/" + str((f as Dictionary)["dir"]) + str((p as Dictionary)["texture"])) as Texture2D)


static func turn(rig: CutoutRig, clip: Dictionary, t: float) -> void:
	if clip.has("creep") and worn(rig).is_empty(): _creep(rig, clip, t)
	for k: Variant in clip.get("form", []) as Array:
		if t + 0.0001 >= float((k as Array)[0]): wear(rig, str((k as Array)[1]))


static func worn(rig: CutoutRig) -> String:
	return str(rig.get_meta("form")) if rig.has_meta("form") else ""


static func wear(rig: CutoutRig, form: String) -> void:
	var f: Dictionary = (rig.meta.get("forms", {}) as Dictionary).get(form, {}) as Dictionary
	if f.is_empty() or worn(rig) == form: return
	rig.set_meta("form", form)
	var done: Dictionary = rig.get_meta("form_parts", {}) as Dictionary
	for v: Variant in rig.meta.get("parts", []) as Array:
		if not done.has(str((v as Dictionary)["name"])): _dress(rig, f, v as Dictionary)
	if rig.has_meta("ash_mat"): rig.remove_meta("ash_mat")
	if f.has("aura"): AbyssAura.light(rig, f["aura"] as Array)


static func _dress(rig: CutoutRig, f: Dictionary, p: Dictionary) -> void:
	var spr: Sprite2D = rig.sprite(str(p["name"]))
	spr.texture = load(spr.texture.resource_path.get_base_dir() + "/" + str(f["dir"]) + str(p["texture"])) as Texture2D
	var from: Array = p["origin"] as Array
	var to: Array = (f.get("origins", {}) as Dictionary).get(str(p["name"]), from) as Array
	spr.offset += Vector2(float(to[0]) - float(from[0]), float(to[1]) - float(from[1]))


static func _creep(rig: CutoutRig, clip: Dictionary, t: float) -> void:
	var keys: Array = clip["creep"] as Array
	if t < float((keys[0] as Array)[0]): return
	var line: float = float(rig._sample(keys, t, 0.0, false, [])[0])
	var f: Dictionary = (rig.meta.get("forms", {}) as Dictionary).get(str(((clip["form"] as Array)[0] as Array)[1]), {}) as Dictionary
	var done: Dictionary = rig.get_meta("form_parts", {}) as Dictionary
	for v: Variant in rig.meta.get("parts", []) as Array:
		var p: Dictionary = v as Dictionary
		if done.has(str(p["name"])): continue
		var spr: Sprite2D = rig.sprite(str(p["name"]))
		if rig.to_local(spr.to_global(spr.get_rect().get_center())).y < line: continue
		_dress(rig, f, p)
		done[str(p["name"])] = true
	rig.set_meta("form_parts", done)
