extends SceneTree
## The title ribbon (StoneSkin.ribbon_rect): never pulled out of shape. Whole pixels, always its own height, in the middle of its place, wide enough for its corners.
##   godot --headless --path . -s tests/test_ribbon.gd            (exit 1 on any failure)
func _initialize() -> void:
	await process_frame
	var bad: int = 0; var n: int = 0
	for h: float in [62.0, 93.0, 112.0, 150.0, 153.0, 190.0]:
		for w: float in [200.0, 271.0, 342.0, 462.0, 628.0, 772.0, 860.0, 1432.0]:
			var r := Rect2(100.0, 40.0, w, h)
			var o: Rect2 = StoneSkin.ribbon_rect(r)
			var k: float = o.size.y / StoneSkin.RIBBON.y
			n += 1
			if k != roundf(k) or o.size.y > h or o.size.y < h * 0.6 or o.size.x < StoneSkin.RIBBON.x * k or o.size.x < w or o.get_center().distance_to(r.get_center()) > 1.0:
				bad += 1; print("FAIL ribbon for %s is %s" % [r.size, o])
	for kind: String in ["ribbon", "ribbon_s"]:
		var p: Array = StoneSkin.PATCH[kind]
		n += 1
		if (p[0] as Rect2i).size.y - (p[3] as Vector4).y - (p[3] as Vector4).w != StoneSkin.RIBBON.y or not Rect2i(Vector2i.ZERO, Vector2i(StoneSkin.sheet().get_size())).encloses(p[0] as Rect2i): bad += 1; print("FAIL patch ", kind)
	for f: String in ["ui/icon_rules.png", "vfx/sky/moon_marks.png", "ui/crypt_map.png"]:
		n += 1
		if load("res://assets/sprites/" + f) == null: bad += 1; print("FAIL no ", f)
	print("RIBBONTEST pass=%d fail=%d" % [n - bad, bad])
	quit(1 if bad > 0 else 0)
