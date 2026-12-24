class_name RigFlicker
extends RefCounted
## Parts that burn on their own, whatever clip plays: their picture is a strip of frames side by side (RigZ.apply calls this every frame).
##   rig.json "flicker": {"fps", "frames", "parts": [part, ...]}   (Syzareth: the flames on its arms and tail, a horn, the ring in its chest)


static func apply(rig: CutoutRig) -> void:
	var f: Dictionary = rig.meta["flicker"] as Dictionary
	var n: int = int(f["frames"])
	var t: float = float(rig.get_meta("flicker_t", 0.0)) + rig.get_process_delta_time()
	rig.set_meta("flicker_t", t)
	var k: int = int(t * float(f["fps"])) % n
	for part: Variant in f["parts"] as Array:
		var spr: Sprite2D = rig.sprite(str(part))
		if spr.hframes != n: spr.hframes = n
		if spr.frame != k: spr.frame = k
