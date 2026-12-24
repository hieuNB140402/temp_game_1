class_name TreasureMapArt
extends RefCounted
## The pieces of the Treasure Hunt's map: a plan of the crypt seen from above (assets/sprites/ui/crypt_map.png, drawn by art_src/traps/crypt.py, which prints PIECE).
## Everything comes from one sheet, so a layer is one draw call. A cell is `px` on screen; the signs (sword, trap, gate) are half of that.

const SHEET: String = "res://assets/sprites/ui/crypt_map.png"
const GROUND: Dictionary = {1: "ash", 2: "water", 3: "lava"}   # by vault: the Ashen Crypts, the Drowned Cathedral, the Hellfire Vaults
const STILL: Dictionary = {2: true}   # the drowned floor does not move (the owner's word: its ripples looked like lag)
const TINT: Dictionary = {1: Color(1.0, 0.98, 0.95), 2: Color(0.86, 0.99, 1.04), 3: Color(1.08, 0.93, 0.89)}
const TILE: float = 128.0
const PIECE: Dictionary = {"ash0": Rect2(0, 0, 128, 128), "ash1": Rect2(130, 0, 128, 128), "ash2": Rect2(260, 0, 128, 128), "ash3": Rect2(390, 0, 128, 128),
	"water0": Rect2(0, 130, 128, 128), "water1": Rect2(130, 130, 128, 128), "water2": Rect2(260, 130, 128, 128), "water3": Rect2(390, 130, 128, 128),
	"lava0": Rect2(0, 260, 128, 128), "lava1": Rect2(130, 260, 128, 128), "lava2": Rect2(260, 260, 128, 128), "lava3": Rect2(390, 260, 128, 128), "sword": Rect2(0, 390, 36, 36),
	"trap": Rect2(38, 390, 36, 36), "gate": Rect2(76, 390, 36, 36), "boss_dark": Rect2(114, 390, 34, 30), "boss_gone": Rect2(150, 390, 34, 30),
	"boss_lit": Rect2(186, 390, 34, 30), "boss_here": Rect2(222, 390, 34, 30), "boss_walked": Rect2(258, 390, 34, 30), "room_dark": Rect2(294, 390, 28, 26),
	"room_gone": Rect2(324, 390, 28, 26), "room_lit": Rect2(354, 390, 28, 26), "room_here": Rect2(384, 390, 28, 26), "room_walked": Rect2(414, 390, 28, 26),
	"rock1": Rect2(444, 390, 24, 26), "rock0": Rect2(470, 390, 30, 22), "rock2": Rect2(0, 428, 34, 18), "torch0": Rect2(36, 428, 9, 14), "torch1": Rect2(47, 428, 9, 14),
	"torch2": Rect2(58, 428, 9, 14), "torch3": Rect2(69, 428, 9, 14), "torch4": Rect2(80, 428, 9, 14), "torch5": Rect2(91, 428, 9, 14), "foot": Rect2(102, 428, 11, 11),
	"slab_dark0": Rect2(115, 428, 9, 9), "slab_dark1": Rect2(126, 428, 9, 9), "slab_dark2": Rect2(137, 428, 9, 9), "slab_gone0": Rect2(148, 428, 9, 9),
	"slab_gone1": Rect2(159, 428, 9, 9), "slab_gone2": Rect2(170, 428, 9, 9), "slab_lit0": Rect2(181, 428, 9, 9), "slab_lit1": Rect2(192, 428, 9, 9),
	"slab_lit2": Rect2(203, 428, 9, 9), "slab_here0": Rect2(214, 428, 9, 9), "slab_here1": Rect2(225, 428, 9, 9), "slab_here2": Rect2(236, 428, 9, 9),
	"slab_walked0": Rect2(247, 428, 9, 9), "slab_walked1": Rect2(258, 428, 9, 9), "slab_walked2": Rect2(269, 428, 9, 9)}

static var _tex: Texture2D = null


static func sheet() -> Texture2D:
	if _tex == null: _tex = load(SHEET) as Texture2D
	return _tex


## Draws a piece with its middle at `at`.
static func put(c: CanvasItem, piece: String, at: Vector2, px: float, tone: Color = Color.WHITE) -> void:
	var r: Rect2 = PIECE[piece]
	c.draw_texture_rect_region(sheet(), Rect2((at - r.size * px * 0.5).round(), r.size * px), r, tone)


static func half(piece: String, px: float) -> Vector2:
	return (PIECE[piece] as Rect2).size * px * 0.5


## The ground under the causeways: `frame` 0..3.
static func ground(c: CanvasItem, box: Rect2, tier: int, frame: int, px: float) -> void:
	var r: Rect2 = PIECE[str(GROUND.get(tier, "ash")) + str(frame % 4)]
	var y: float = box.position.y
	while y < box.end.y:
		var x: float = box.position.x
		while x < box.end.x:
			c.draw_texture_rect_region(sheet(), Rect2(x, y, TILE * px, TILE * px), r); x += TILE * px
		y += TILE * px


## The cave's rock along the edges of `box`, the same for a map every time (`sd`).
static func rocks(c: CanvasItem, box: Rect2, sd: int, px: float, tone: Color) -> void:
	var rng := RandomNumberGenerator.new(); rng.seed = sd
	for side: int in range(4):
		var a: Vector2 = [box.position, Vector2(box.end.x, box.position.y), Vector2(box.position.x, box.end.y), box.position][side]
		var b: Vector2 = [Vector2(box.end.x, box.position.y), box.end, box.end, Vector2(box.position.x, box.end.y)][side]
		var n: int = int(a.distance_to(b) / (19.0 * px))
		for k: int in range(n + 1): put(c, "rock%d" % rng.randi_range(0, 2), a.lerp(b, float(k) / float(n)) + Vector2(rng.randf_range(-4.0, 4.0), rng.randf_range(-4.0, 4.0)) * px, px, tone.darkened(rng.randf() * 0.3))


## A causeway of slabs from `a` to `b`. `part` "foot": the dark footing (draw it for every causeway first), else the light of the slabs.
static func causeway(c: CanvasItem, a: Vector2, b: Vector2, part: String, px: float, tone: Color, clear: Vector2 = Vector2.ZERO) -> void:
	var n: int = maxi(2, roundi(a.distance_to(b) / (6.5 * px)))
	for k: int in range(1, n):
		var p: Vector2 = (a.lerp(b, float(k) / float(n)) / px).round() * px
		if clear != Vector2.ZERO and (_in(p - a, clear) or _in(p - b, clear)): continue   # nothing over a room
		put(c, "foot" if part == "foot" else "slab_%s%d" % [part, (k * 2 + int(a.x)) % 3], p, px, tone)


static func _in(d: Vector2, h: Vector2) -> bool:
	return absf(d.x) < h.x and absf(d.y) < h.y
