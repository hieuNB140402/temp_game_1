class_name RigZ
extends RefCounted
## Timed draw order for a CutoutRig, and what else a rig may have, (CutoutRig.evaluate calls apply every frame).
##   clip "zt": {part: [[t0, t1, z], ...]}   the part draws at z while t0 <= t < t1, else at its clip "z" or rig.json order
##   rig.json "hidden": [part, ...]           parts shown only by a clip that has a track for them (a shield's other faces); any other clip
##                                            keeps them at scale 0 (RigPose), so a clip that never mentions them cannot show all faces at once


static func apply(rig: CutoutRig, clip: Dictionary, t: float) -> void:
	if rig.meta.has("swaps"): RigSwap.apply(rig, clip, t)
	if rig.meta.has("drape"): RigDrape.apply(rig, clip, t)
	if rig.meta.has("flicker"): RigFlicker.apply(rig)
	var zt: Dictionary = clip.get("zt", {}) as Dictionary
	if not zt.is_empty():
		var over: Dictionary = clip.get("z", {}) as Dictionary
		for part: Variant in zt.keys():
			var spr: Sprite2D = rig.sprite(str(part))
			if spr == null: continue
			var z: int = int(over.get(part, rig._z_rest.get(part, spr.z_index)))
			for iv: Variant in zt[part]:
				var a: Array = iv as Array
				if t >= float(a[0]) and t < float(a[1]): z = int(a[2])
			spr.z_index = z
