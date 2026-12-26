extends SceneTree
## No joint of a fighter spins round while one clip blends into the next: the angle seen on the real rig is followed step by step through every hand-over (the parts of an attack,
## the last part to idle, the stagger family, a clip and its "next") and through attacks cut short. `RIG=<unit id,...>` checks only those.
##   $G --headless --path . -s tests/test_arm_turns.gd

const STEP: float = 1.0 / 240.0
const CUTS: Array[float] = [0.15, 0.3, 0.45, 0.6, 0.75, 0.9]   # shares of a clip at which it is cut short
const FAMILY: Array = [["stagger", "stunned"], ["stunned", "hurt_stunned"], ["stunned", "recover"], ["hurt_stunned", "recover"], ["stunned", "defeated"]]

var _ok: int = 0
var _bad: int = 0


func _initialize() -> void:
	await process_frame   # the effects of a rig look for the tree
	var foes: Dictionary = {}
	var data: Variant = (JSON.parse_string(FileAccess.get_file_as_string("res://data/enemies.json")) as Dictionary)["enemies"]
	for e: Variant in (data as Dictionary).values() if data is Dictionary else data as Array: foes[str((e as Dictionary)["id"])] = e
	var only: PackedStringArray = OS.get_environment("RIG").split(",", false)
	for id: String in DirAccess.get_directories_at("res://assets/sprites/units"):
		var path: String = "res://assets/sprites/units/%s/rig/rig.json" % id
		if FileAccess.file_exists(path) and (only.is_empty() or id in only): _rig(id, path, foes.get(id, {}) as Dictionary)
	print("arm turns: %d passed, %d failed" % [_ok, _bad])
	quit(1 if _bad > 0 or _ok == 0 else 0)


func _rig(id: String, path: String, foe: Dictionary) -> void:
	var rig := CutoutRig.new()
	root.add_child(rig)
	rig.set_process(false)
	if not rig.load_rig(path):
		_bad += 1; print("FAIL %s: rig not read" % id); return
	var anims: Dictionary = rig.meta["anims"] as Dictionary
	var joins: Dictionary = {}
	for a: Variant in foe.get("attacks", []) as Array:
		var clips: Array = ((a as Dictionary)["hits"] as Array).map(func(h: Variant) -> String: return str((h as Dictionary).get("clip", "")))
		for i: int in range(clips.size()): joins[[clips[i], clips[i + 1] if i + 1 < clips.size() else "idle"]] = 0.1 if i + 1 < clips.size() else 0.25
	for a: String in anims:
		var clip: Dictionary = anims[a] as Dictionary
		if clip.has("next"): joins[[a, str(clip["next"])]] = 0.15
		elif not bool(clip.get("loop", false)) and a != "defeated": joins[[a, "idle"]] = 0.25
	for f: Array in FAMILY: joins[f] = 0.1
	for j: Array in joins: _join(rig, id, str(j[0]), str(j[1]), rig.duration(str(j[0])), float(joins[j]))
	for a: String in anims:
		if not a.begins_with("atk") and not a.begins_with("skill"): continue
		for to: String in ["idle", "hurt", "stagger", "defeated"]:
			for share: float in CUTS: _join(rig, id, a, to, rig.duration(a) * share, 0.1)
	rig.free()


## Plays `a` up to `t`, then `b`: no joint may turn further than half a round and what the clip itself turns it meanwhile.
func _join(rig: CutoutRig, id: String, a: String, b: String, t: float, blend: float) -> void:
	if not rig.has_anim(a) or not rig.has_anim(b): return
	blend = float((rig.meta["anims"][b] as Dictionary).get("blend", blend))
	rig.seek(b, 0.0)
	var own: Dictionary = _follow(rig, b, blend)
	rig.seek(a, t)
	rig.play(b, blend)
	rig.set("_queued", "")
	var seen: Dictionary = _follow(rig, "", blend)
	var worst: String = ""
	for part: String in seen:
		if absf(float((seen[part] as Array)[0])) > 185.0 + float((own[part] as Array)[1]): worst += " %s %.0f" % [part, float((seen[part] as Array)[0])]
	if worst == "": _ok += 1; return
	_bad += 1
	print("FAIL %s: %s (at %.2f) -> %s turns%s" % [id, a, t, b, worst])


## How far each joint is seen to turn in `dur` seconds: [net, all of it]. `clip` given: that clip alone, without a blend.
func _follow(rig: CutoutRig, clip: String, dur: float) -> Dictionary:
	var out: Dictionary = {}
	var last: Dictionary = {}
	for p: Variant in rig.meta["parts"] as Array:
		var part: String = str((p as Dictionary)["name"])
		out[part] = [0.0, 0.0]
		last[part] = rig.joint(part).transform.x.angle()
	for i: int in range(1, int(ceil(dur / STEP)) + 1):
		if clip != "": rig.seek(clip, minf(float(i) * STEP, rig.duration(clip)))
		else: rig._process(STEP)
		for part: String in out:
			var j: Node2D = rig.joint(part)
			if j.scale.x < 0.01: continue   # not drawn
			var now: float = j.transform.x.angle()
			var d: float = rad_to_deg(angle_difference(float(last[part]), now))
			last[part] = now
			out[part] = [float((out[part] as Array)[0]) + d, float((out[part] as Array)[1]) + absf(d)]
	return out
