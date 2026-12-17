class_name PixelTex
extends RefCounted
## Tiled pixel textures for the UI frames, generated once and drawn at UiTokens.PX per art pixel:
## stone grain, a masonry wall (offset blocks with mortar, bevel and per-block shade) and molten flecks for ember buttons.

static var _cache: Dictionary = {}


static func _finish(key: String, img: Image) -> ImageTexture:
	img.resize(img.get_width() * int(UiTokens.PX), img.get_height() * int(UiTokens.PX), Image.INTERPOLATE_NEAREST)
	var tex: ImageTexture = ImageTexture.create_from_image(img)
	_cache[key] = tex
	return tex


## Stone grain: dark specks, light chips and short strata streaks (40x40 art px).
static func speckle() -> ImageTexture:
	if _cache.has("speckle"):
		return _cache["speckle"] as ImageTexture
	var n: int = 40
	var img: Image = Image.create(n, n, false, Image.FORMAT_RGBA8)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for i: int in range(150):
		img.set_pixel(rng.randi_range(0, n - 1), rng.randi_range(0, n - 1), Color(0, 0, 0, 0.42))
	for i: int in range(60):
		img.set_pixel(rng.randi_range(0, n - 1), rng.randi_range(0, n - 1), Color(1, 1, 1, 0.12))
	for i: int in range(14):
		var y: int = rng.randi_range(0, n - 1)
		var x0: int = rng.randi_range(0, n - 1)
		for k: int in range(rng.randi_range(3, 7)):
			img.set_pixel((x0 + k) % n, y, Color(0, 0, 0, 0.22))
	return _finish("speckle", img)


## Masonry: rows of 12 art px, blocks 14-26 wide offset per row, 1 px mortar, a light top-left and dark bottom-right
## edge per block, a per-block shade and a few chipped corners (72x48 art px, tiles seamlessly).
static func bricks() -> ImageTexture:
	if _cache.has("bricks"):
		return _cache["bricks"] as ImageTexture
	var w: int = 72
	var h: int = 48
	var rh: int = 12
	var img: Image = Image.create(w, h, false, Image.FORMAT_RGBA8)
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	for row: int in range(h / rh):
		var y0: int = row * rh
		var x: int = (row % 2) * 11
		var cuts: Array[int] = []
		var cx: int = x
		while cx < x + w:
			cuts.append(cx)
			cx += rng.randi_range(14, 26)
		cuts.append(x + w)
		for i: int in range(cuts.size() - 1):
			var a: int = cuts[i]
			var b: int = cuts[i + 1]
			if i == cuts.size() - 2:
				b = cuts[0] + w   # close the row seamlessly
			var shade: float = rng.randf_range(-0.07, 0.07)
			for yy: int in range(y0, y0 + rh):
				for xx: int in range(a, b):
					var px: int = posmod(xx, w)
					var c := Color(0, 0, 0, 0)
					if yy == y0 or xx == a:
						c = Color(0, 0, 0, 0.55)                       # mortar
					elif yy == y0 + 1 or xx == a + 1:
						c = Color(1, 1, 1, 0.10 + maxf(0.0, shade))    # lit edge
					elif yy == y0 + rh - 1 or xx == b - 1:
						c = Color(0, 0, 0, 0.22)                       # shadow edge
					elif shade < 0.0:
						c = Color(0, 0, 0, -shade * 1.6)
					else:
						c = Color(1, 1, 1, shade * 0.9)
					img.set_pixel(px, yy, c)
			if rng.randf() < 0.35:   # a chipped corner
				for d: int in range(3):
					img.set_pixel(posmod(b - 2 - d, w), y0 + rh - 2 - (2 - d), Color(0, 0, 0, 0.45))
	return _finish("bricks", img)


## Molten flecks: sparse bright specks for the lower half of ember buttons (36x24 art px).
static func flecks() -> ImageTexture:
	if _cache.has("flecks"):
		return _cache["flecks"] as ImageTexture
	var img: Image = Image.create(36, 24, false, Image.FORMAT_RGBA8)
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	for i: int in range(40):
		var x: int = rng.randi_range(0, 35)
		var y: int = rng.randi_range(0, 23)
		img.set_pixel(x, y, Color(1.0, 0.86, 0.45, rng.randf_range(0.25, 0.6)))
		if rng.randf() < 0.3:
			img.set_pixel((x + 1) % 36, y, Color(1.0, 0.7, 0.3, 0.25))
	return _finish("flecks", img)
