class_name RigSwap
extends RefCounted
## Picture swaps and the ash death of a CutoutRig that has them (RigZ.apply calls this every frame; other rigs have neither).
##   rig.json "swaps": {slot part: [every picture part of that slot]}, clip "swap": {slot part: [[t, picture part], ...]}
##       one picture of a slot shows at a time, changed on the frame (a face, a flame); a clip that does not name a slot shows its first.
##   rig.json "ash": {"edge": [3 colours, the front first], "top", "bottom": rig y}, clip "fade" [[t, 0..1]]
##       the figure comes apart from the feet up in an ordered dither with a glowing edge (Althea Cineris, the kit's dissolve_effect).

const ASH: Shader = preload("res://assets/shaders/rig_ash.gdshader")


static func apply(rig: CutoutRig, clip: Dictionary, t: float) -> void:
	if clip.has("form"): RigForm.turn(rig, clip, t)
	var swaps: Dictionary = rig.meta.get("swaps", {}) as Dictionary
	var want: Dictionary = clip.get("swap", {}) as Dictionary
	for slot: String in swaps:
		var shown: String = slot
		for k: Variant in want.get(slot, []) as Array:
			if t + 0.0001 < float((k as Array)[0]): break
			shown = str((k as Array)[1])
		for part: Variant in swaps[slot] as Array:
			var spr: Sprite2D = rig.sprite(str(part))
			var a: float = 1.0 if str(part) == shown else 0.0
			if spr.self_modulate.a != a: spr.self_modulate.a = a   # not "visible": an effect may ride on the slot's own picture
	if rig.meta.has("ash"): _ash(rig, clip, t)


static func _ash(rig: CutoutRig, clip: Dictionary, t: float) -> void:
	var keys: Array = (clip.get("fx", {}) as Dictionary).get("fade", []) as Array
	var mat: ShaderMaterial = rig.get_meta("ash_mat") as ShaderMaterial if rig.has_meta("ash_mat") else null
	if keys.is_empty() and mat == null: return
	if mat == null:
		var a: Dictionary = (((rig.meta.get("forms", {}) as Dictionary).get(RigForm.worn(rig), {}) as Dictionary).get("ash", rig.meta["ash"])) as Dictionary
		mat = ShaderMaterial.new()
		mat.shader = ASH
		mat.set_shader_parameter("grid", float(rig.meta.get("grid", 6)))
		mat.set_shader_parameter("top", float(a["top"]))
		mat.set_shader_parameter("bottom", float(a["bottom"]))
		for i: int in range(3): mat.set_shader_parameter("edge_%d" % i, Color(str((a["edge"] as Array)[i])))
		rig.set_meta("ash_mat", mat)
	var amount: float = RigPose.value(keys, t, 1.0, false) if not keys.is_empty() else 0.0
	mat.set_shader_parameter("amount", amount)
	for p: Variant in rig.meta.get("parts", []) as Array:
		var spr: Sprite2D = rig.sprite(str((p as Dictionary)["name"]))
		if spr.has_meta("drape"): (spr.get_meta("drape") as ShaderMaterial).set_shader_parameter("amount", amount)   # RigDrape: waving cloth has the ash in its own shader
		else: spr.material = mat if amount > 0.0 else null
