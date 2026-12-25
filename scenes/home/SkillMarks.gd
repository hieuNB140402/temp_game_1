class_name SkillMarks
extends RefCounted
## The two marks of a skill, drawn as pixel art: its level as a chain of cut stones (LevelGems) and the war pennant of a skill that is
## taken into battle (Pennant).

const MAX_LEVEL: int = 5   # skill_tree.json "levels"
## One stone: o ink, b its bronze setting, h m d the light, the body and the shade of the stone.
const GEM: Array[String] = ["....o....", "...obo...", "..obhbo..", ".obhhmbo.", "obhhmmdbo", "obhmmmdbo", "obhmmddbo", ".obmmdbo.", "..obdbo..", "...obo...", "....o...."]
const LIT: Dictionary = {"o": Color("0b090e"), "b": Color("c98a3a"), "h": Color("ffd98a"), "m": Color("ff6a24"), "d": Color("a81f1c")}
const FULL: Dictionary = {"o": Color("0b090e"), "b": Color("ffd873"), "h": Color("ffffff"), "m": Color("ffd24a"), "d": Color("d9801c")}   # the top level
const DARK: Dictionary = {"o": Color("0b090e"), "b": Color("5d525c"), "h": Color("3b3542"), "m": Color("28232e"), "d": Color("1a161f")}


## A picture of letters: a run of one letter is one rectangle.
static func stamp(tb: TriBatch, rows: Array[String], at: Vector2, px: float, cols: Dictionary) -> void:
	for y: int in rows.size():
		var x: int = 0
		while x < rows[y].length():
			var n: int = 1
			while x + n < rows[y].length() and rows[y][x + n] == rows[y][x]: n += 1
			if rows[y][x] != ".": tb.rect(Rect2(at + Vector2(x, y) * px, Vector2(n, 1.0) * px), cols[rows[y][x]] as Color)
			x += n


## The level: five stones on an iron chain, burning as far as it goes; at the top level all of them turn to gold.
class LevelGems extends Control:
	var level: int = 0
	var px: float = 3.0

	func show_level(new_level: int, new_px: float) -> LevelGems:
		level = new_level; px = new_px
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		custom_minimum_size = Vector2(float(SkillMarks.MAX_LEVEL) * 10.0 - 1.0, 11.0) * px
		return self

	func _draw() -> void:
		var tb := TriBatch.new()
		tb.rect(Rect2(Vector2(4.0, 4.0) * px, Vector2(float(SkillMarks.MAX_LEVEL - 1) * 10.0, 3.0) * px), SkillMarks.DARK["o"] as Color)
		tb.rect(Rect2(Vector2(4.0, 5.0) * px, Vector2(float(SkillMarks.MAX_LEVEL - 1) * 10.0, 1.0) * px), Color("7a6a62"))
		for i: int in SkillMarks.MAX_LEVEL:
			var at := Vector2(float(i) * 10.0, 0.0) * px
			var cols: Dictionary = SkillMarks.FULL if level >= SkillMarks.MAX_LEVEL else (SkillMarks.LIT if i < level else SkillMarks.DARK)
			if i < level:
				for k: int in 4: tb.poly(ChamferBox.diamond(at + Vector2(4.5, 5.5) * px, (6.8 - 0.6 * k) * px, (7.8 - 0.6 * k) * px), PackedColorArray([Color(cols["m"] as Color, 0.09)]))
			SkillMarks.stamp(tb, SkillMarks.GEM, at, px, cols)
		tb.flush(get_canvas_item())


## The pennant: blood red cloth on a gilt rod with crossed swords, hanging from the picture's top edge.
class Pennant extends Control:
	const W: int = 17
	const LONG: int = 23
	var px: float = 3.0

	func hang(new_px: float) -> Pennant:
		px = new_px
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		custom_minimum_size = Vector2(W, LONG) * px
		size = custom_minimum_size
		var ic: TextureRect = UiKit.icon_rect("swords", int(13.0 * px))
		ic.position = Vector2(2.0, 3.0) * px; ic.size = Vector2(13.0, 13.0) * px
		add_child(ic)
		return self

	func _draw() -> void:
		var tb := TriBatch.new()
		for x: int in range(1, W - 1):   # a swallow tail: the middle ends higher
			var end: int = LONG - 1 - maxi(0, 6 - absi(x - 8))
			var c: Color = Color("7d1620") if x > 3 and x < 13 else Color("5a0e18")
			if x == 1 or x == W - 2: c = Color("d99a3c")
			tb.rect(Rect2(Vector2(x, 1.0) * px, Vector2(1.0, float(end)) * px), Color("0b090e"))
			tb.rect(Rect2(Vector2(x, 1.0) * px, Vector2(1.0, float(end - 1)) * px), c)
			tb.rect(Rect2(Vector2(x, float(end - 1)) * px, Vector2(1.0, 1.0) * px), Color("d99a3c"))
		tb.rect(Rect2(Vector2.ZERO, Vector2(W, 3.0) * px), Color("0b090e"))
		tb.rect(Rect2(Vector2(1.0, 1.0) * px, Vector2(W - 2, 1.0) * px), Color("ffd873"))
		tb.flush(get_canvas_item())
