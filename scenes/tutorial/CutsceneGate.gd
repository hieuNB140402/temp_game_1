class_name CutsceneGate
extends Node2D
## The gate of the sanctuary in the third cutscene (CutsceneStage), a picture of art_src/tutorial/gate.py: the front with its saints and the dead sun, the
## hall in the dark behind it, two leaves that turn on their hinges, the bar across them on the outside.
## `climb`: the morning, up the inner side of the leaves from the ground.
## `bar`: 0 it lies there, up to 1 it is cut and falls; `doors`: 0 shut, 1 open; `inside`: 1 = seen from the hall, where the marks of the hands are.

const ART: String = "res://assets/sprites/tutorial/gate.png"
const P: float = 4.0            # the pixel of the backgrounds
const CELL: Vector2 = Vector2(300.0, 200.0)
const GROUND: float = 190.0
const HALF: int = 42            # the opening, from its middle to the arch
const HIGH: float = 126.0
const BAR: Rect2 = Rect2(0.0, 1000.0, 120.0, 20.0)
const BAR_AT: float = 60.0      # its middle, above the ground
const MID: float = 150.0
const BLACK: Color = Color("060609")
const SKY: Color = Color("aab6bd")
const GOLD: Color = Color("ffd694")
const NIGHT_AT: Vector2 = Vector2(96.0, 100.0)    # the part of bg_battle.png that is seen through the gap
enum Cell { FRONT, HALL, OUTSIDE, INSIDE, WITHIN }

var _tex: Texture2D
var _night: Texture2D
var _num: Dictionary = {}


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_tex = load(ART) as Texture2D
	_night = load(BattleBackdrop.DIR + "bg_battle.png") as Texture2D


func show_as(num: Dictionary) -> void:
	_num = num
	var l: float = float(num["light"]) * lerpf(1.16, 0.8, float(num["night"]))
	modulate = Color(l, l, l)
	queue_redraw()


func _part(cell: Cell, from: Vector2, size_: Vector2, at: Vector2, tint: Color = Color.WHITE) -> void:
	draw_texture_rect_region(_tex, Rect2(at * P, size_ * P), Rect2(from + Vector2(0.0, CELL.y * float(cell)), size_), tint)


func _draw() -> void:
	if _num.is_empty() or _tex == null: return
	if float(_num["inside"]) > 0.0: _draw_inside(); return
	_part(Cell.HALL, Vector2(MID - HALF, GROUND - HIGH), Vector2(HALF * 2, HIGH), Vector2(-HALF, -HIGH))
	_leaves(Cell.OUTSIDE, Vector2.ZERO)
	_part(Cell.FRONT, Vector2.ZERO, CELL, Vector2(-MID, -GROUND))
	_bar(float(_num["bar"]))


## The two leaves turn into the hall on their hinges, column by column, so from outside only their outer side is ever seen, from the hall the inner one.
func _leaves(cell: Cell, off: Vector2) -> int:
	var open: float = float(_num["doors"])
	var wide: int = maxi(4, int(round(float(HALF) * cos(open * 1.32))))
	var shade: Color = Color.WHITE.darkened(open * 0.35)
	for i: int in range(wide):
		var board: float = floorf(float(i) / float(wide) * float(HALF))
		_part(cell, Vector2(MID - HALF + board, GROUND - HIGH), Vector2(1.0, HIGH), off + Vector2(-HALF + i, -HIGH), shade)
		_part(cell, Vector2(MID + HALF - 1.0 - board, GROUND - HIGH), Vector2(1.0, HIGH), off + Vector2(HALF - 1 - i, -HIGH), shade)
	return HALF - wide


## Seen from the hall: the night outside is brighter than the dark in here. It comes in through the gap, lies on the floor, and creeps down the wood
## (`seen`, 0 to 1) from the height of a shoulder to the ground.
func _draw_inside() -> void:
	var off := Vector2(roundf((540.0 - position.x) / P), 0.0)
	var climb: float = float(_num["climb"])
	var day: float = float(_num["dawn"])
	draw_rect(Rect2(Vector2(-3000.0, -3000.0), Vector2(6000.0, 6000.0)), BLACK)
	draw_texture_rect_region(_night, Rect2((off + Vector2(-HALF, -HIGH)) * P, Vector2(HALF * 2, HIGH) * P), Rect2(NIGHT_AT, Vector2(HALF * 2, HIGH)), Color(1.14, 1.15, 1.2).lerp(Color(2.1, 1.72, 1.24), day))
	var gap: int = _leaves(Cell.INSIDE, off)
	var high: float = climb * (HIGH + 16.0) - 2.0
	var low: float = lerpf(66.0, -14.0, float(_num["seen"]))     # how high above the ground the light has come
	for k: int in range(int(HIGH)):
		var a: float = clampf((low - float(k)) / 14.0, 0.0, 1.0) if k < 74 else clampf((float(k) - 74.0) / 34.0, 0.0, 0.55)
		a = lerpf(0.93, roundf(a * 6.0) / 6.0 * 0.93, clampf(float(_num["seen"]) * 9.0, 0.0, 1.0))
		var sunlit: float = roundf(clampf((high - float(k)) / 12.0, 0.0, 1.0) * 6.0) / 6.0
		a *= 1.0 - sunlit
		for side: int in [-1, 1]:
			draw_rect(Rect2((off + Vector2(-HALF if side < 0 else gap, -k - 1)) * P, Vector2(HALF - gap, 1.0) * P), Color(BLACK, a))
			if sunlit > 0.0: draw_rect(Rect2((off + Vector2(-HALF if side < 0 else gap, -k - 1)) * P, Vector2(HALF - gap, 1.0) * P), Color(GOLD, sunlit * 0.2))
	_part(Cell.WITHIN, Vector2.ZERO, CELL, off + Vector2(-MID, -GROUND), Color(0.5, 0.52, 0.6).lerp(Color(1.0, 0.86, 0.7), day * 0.75))
	for k: int in range(46 + int(day * 60.0)):      # the light on the floor
		var half: float = float(gap) + float(k) * 0.55 * minf(1.0, float(gap) / 8.0)
		draw_rect(Rect2((off + Vector2(-half, k)) * P, Vector2(half * 2.0, 1.0) * P), Color(SKY.lerp(GOLD, day), maxf(0.0, (0.42 + day * 0.2 - float(k / 6) * lerpf(0.05, 0.034, day)) * minf(1.0, float(gap) / 6.0))))


## Whole it lies across the leaves; cut, its halves drop to the ground, one after the other, and come to rest aslant.
func _bar(u: float) -> void:
	for half: int in range(2):
		var fall: float = clampf(u * 1.35 - 0.35 * float(half), 0.0, 1.0)
		var y: int = -int(BAR_AT) - 10 + int(fall * fall * (BAR_AT - 5.0))
		var slope: float = (0.2 if half == 0 else -0.15) * sin(minf(1.0, fall) * PI * 0.55)
		for i: int in range(60):
			var x: int = i + half * 60
			var dy: int = int(float(i if half == 0 else 59 - i) * slope)
			if y + dy > -15: dy = -15 - y
			if u > 0.0 and (i > 57 if half == 0 else i < 2) and (i + half) % 2 == 0: continue     # splinters
			draw_texture_rect_region(_tex, Rect2(Vector2(x - 60, y + dy) * P, Vector2(1.0, 20.0) * P), Rect2(BAR.position + Vector2(x, 0.0), Vector2(1.0, 20.0)))
