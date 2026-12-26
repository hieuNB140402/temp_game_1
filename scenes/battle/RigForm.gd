class_name RigForm
extends RefCounted
## A unit with a second form (Valeria Veyr, the boss Syzareth): the same joints and clips, other pictures. RigSwap.apply calls turn() when a clip has a "form" track.
##   rig.json "forms": {name: {"dir": folder beside rig.json, "origins": {part: its picture's corner, where it differs}, "ash": as RigSwap's}}
##               [[t, name, [part, ...]], ...]   only these parts change at t: the new form spreads over the body (Syzareth tears himself open)
##   clip "creep": [[t, rig y], ...] before its "form": the other form's pictures come up her part by part, each as the line passes its middle (the fire that turns her)
##   clip "form": [[t, name]]   from t on she is the other one, and stays so in every clip after it


static var _held: Dictionary = {}   # hero / enemy -> the pictures of its other form in this fight: read as the fight loads, so the change does not stop the game


static func hold(json_path: String, foe: bool = false) -> void:
	var pics: Array[Texture2D] = []
	_held[foe] = pics
	var data: Dictionary = RigFile.read(json_path)
	for f: Variant in (data.get("forms", {}) as Dictionary).values():
		for p: Variant in data.get("parts", []) as Array: pics.append(load(json_path.get_base_dir() + "/" + str((f as Dictionary)["dir"]) + str((p as Dictionary)["texture"])) as Texture2D)


static func release() -> void: _held.clear()


static func turn(rig: CutoutRig, clip: Dictionary, t: float) -> void:
	if clip.has("creep") and worn(rig).is_empty(): _creep(rig, clip, t)
	for k: Variant in clip.get("form", []) as Array:
		if t + 0.0001 >= float((k as Array)[0]): wear(rig, str((k as Array)[1]), (k as Array)[2] as Array if (k as Array).size() > 2 else [])


## The sheet of an attack's effect: one with "forms": true has a second set, <id>_<form>, for when that form is worn.
static func sheet(rv: RigView, d: Dictionary) -> String:
	var f: String = worn(rv.rig) if rv != null and bool(d.get("forms", false)) else ""
	return str(d["id"]) + ("" if f.is_empty() else "_" + f)


## An attack's effect; one with "tie": true hangs on its point and moves with him (his great wings on his shoulders). Of those on one point, or with the same "slot",
## only the latest blow's ("turn") is kept.
static func throw(unit: UnitActor, d: Dictionary, pos: Vector2, opts: Dictionary) -> AnimatedSprite2D:
	var spr: AnimatedSprite2D = FxFlip.play(unit.get_parent(), sheet(unit.rig_view(), d), pos, opts)
	var dark: DreadShroud = unit.rig_view().get_node_or_null("DreadShroud") as DreadShroud
	if spr == null or dark == null or not (d.has("tie") or d.has("slot")): return spr
	var slot: String = str(d.get("slot", d["at"]))
	for t: Array in dark.ties:
		if str(t[3]) != slot or not is_instance_valid(t[0]): continue
		if int(t[2]) > int(d.get("turn", 0)):
			spr.queue_free()
			return null
		(t[0] as Node).queue_free()
	dark.ties.append([spr, str(d["at"]) if d.has("tie") else "", int(d.get("turn", 0)), slot])
	return spr


static func worn(rig: CutoutRig) -> String:
	return str(rig.get_meta("form")) if rig.has_meta("form") else ""


## The form a clip leaves the unit in.
static func second(rig: CutoutRig, clip: String) -> String:
	var rows: Array = ((rig.meta.get("anims", {}) as Dictionary).get(clip, {}) as Dictionary).get("form", []) as Array
	return "" if rows.is_empty() else str((rows[-1] as Array)[1])


## `only`: the parts that change now; none named = all that are left, and from then on it is the form worn.
static func wear(rig: CutoutRig, form: String, only: Array = []) -> void:
	var f: Dictionary = (rig.meta.get("forms", {}) as Dictionary).get(form, {}) as Dictionary
	if f.is_empty() or worn(rig) == form: return
	var done: Dictionary = rig.get_meta("form_parts", {}) as Dictionary
	for v: Variant in rig.meta.get("parts", []) as Array:
		var id: String = str((v as Dictionary)["name"])
		if not only.is_empty() and id in only and not done.has(id):
			_dress(rig, f, v as Dictionary)
			done[id] = true
	if not only.is_empty():
		rig.set_meta("form_parts", done)
		return
	rig.set_meta("form", form)
	for v: Variant in rig.meta.get("parts", []) as Array:
		if not done.has(str((v as Dictionary)["name"])): _dress(rig, f, v as Dictionary)
	if rig.has_meta("form_parts"): rig.remove_meta("form_parts")   # all of him is it now: he may turn back (practice)
	if rig.has_meta("ash_mat"): rig.remove_meta("ash_mat")
	if f.has("aura"): AbyssAura.light(rig, f["aura"] as Array)


static func _dress(rig: CutoutRig, f: Dictionary, p: Dictionary) -> void:
	var spr: Sprite2D = rig.sprite(str(p["name"]))
	spr.texture = load(str(rig.get_meta("dir")) + str(f["dir"]) + str(p["texture"])) as Texture2D
	var at: Array = (f.get("origins", {}) as Dictionary).get(str(p["name"]), p["origin"]) as Array
	var pivot: Array = p["pivot"] as Array
	spr.offset = Vector2(float(at[0]) - float(pivot[0]), float(at[1]) - float(pivot[1]))


static func _creep(rig: CutoutRig, clip: Dictionary, t: float) -> void:
	var keys: Array = clip["creep"] as Array
	if t < float((keys[0] as Array)[0]): return
	var line: float = RigPose.value(keys, t, 0.0, false)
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
