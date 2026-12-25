class_name ArchiveRecords
extends ArchivePage
## The RECORDS of the ARCHIVE on one page: a war banner for the best of each mode, how the fights, the parries and the dodges went as bars of their share,
## then the other lifetime numbers and how full the collection is. The rows share the height of the screen.

const GAP: float = 14.0
const MODES: Array = [["scroll", "Stages cleared", "stages"], ["hourglass", "Deepest floor of the Abyss", "abyss"], ["torii", "Best week in the Trial Tower", "trial"], ["armor", "Best wave in the Arena", "survival"]]
## [icon, the share's words and key, the whole's words and key, light, dark]; the bar is the share of the whole, or of both together.
const SHARES: Array = [
	["swords", "Fights won", "wins", "Fights lost", "losses", Color("5fae5a"), Color("2f6a35")],
	["parry_up", "Perfect Parries", "perfectParry", "Parries", "parry", Color("ffd24a"), Color("a86a1c")],
	["bolt", "Perfect Dodges", "perfectDodge", "Dodges", "dodge", Color("ff7a5a"), Color("9c2620")],
]
const FIGHTS: Array = [["sword", "Biggest hit", "bestHit"], ["reverse_scale", "Longest run of Perfects", "bestChain"], ["star", "Fights without a scratch", "flawless"],
	["break", "Enemies Staggered", "stagger"], ["skull", "Executions", "execute"]]
const COLLECTION: Array = [["card_monsters", "Monsters met", "MONSTERS"], ["card_heroes", "Characters unlocked", "HEROES"], ["talisman", "Relics found", "relics"]]
const HEIGHTS: Array[float] = [0.30, 0.108, 0.108, 0.108, 0.188, 0.188]   # shares of the page

var _box: Control
var _rows: Array[Array] = []


func open_for(_section: String) -> void:
	_build_page("RECORDS")
	_box = Control.new()
	_box.name = "Records"
	_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(_box)
	_rows.append(MODES.map(func(r: Array) -> Control: return _plaque(ArchiveKit.Banner.new(), r, 82, 0.7)))
	for s: Array in SHARES: _rows.append([_share(s)])
	for g: Array in [FIGHTS, COLLECTION]: _rows.append(g.map(func(r: Array) -> Control: return _plaque(ArchiveKit.card(), r, 44, 0.92)))
	for r: Array in _rows:
		for c: Control in r: _box.add_child(c)
	_box.resized.connect(_place)


static func value(key: String) -> String:
	if key in ["MONSTERS", "HEROES"]: return "%d / %d" % [ArchiveBook.open_count(key), ArchiveBook.ids(key).size()]
	return UiKit.fmt_int(ArchiveBook.stat(key))


func _place() -> void:
	var room: float = _box.size.y - GAP * float(HEIGHTS.size() - 1)
	var y: float = 0.0
	for i: int in _rows.size():
		var h: float = floorf(room * HEIGHTS[i])
		var n: int = _rows[i].size()
		var w: float = floorf((_box.size.x - GAP * float(n - 1)) / float(n))
		for k: int in n: ArchiveKit.put(_rows[i][k] as Control, float(k) * (w + GAP), y, w, h)
		y += h + GAP


## A picture, a number and what it counts, under each other in the upper `part` of `p` (a banner's tail stays free).
func _plaque(p: Control, r: Array, px: int, part: float) -> Control:
	p.name = "Record_%s" % str(r[2])
	var pic: TextureRect = ArchiveKit.icon(str(r[0]))
	var num: Label = ArchiveArt.text(value(str(r[2])), px, UiTokens.GOLD_LIGHT)
	var word: Label = ArchiveArt.text(str(r[1]), 24, UiKit.CREAM, true, true)
	word.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	word.add_theme_constant_override("line_spacing", -5)
	var says: Control = ArchiveKit.boxed(word)
	for c: Control in [pic, num, says]: p.add_child(c)
	p.resized.connect(func() -> void:
		var h: float = p.size.y * part
		var words: float = 84.0
		var line: float = float(px) * 1.25
		var side: float = minf(minf(h - line - words - 26.0, p.size.x - 40.0), 230.0)
		if side < 20.0: return
		var y: float = 20.0 + (h - 26.0 - side - line - words) * 0.5
		ArchiveKit.put(pic, (p.size.x - side) * 0.5, y, side, side)
		UiKit.fit_font(num, p.size.x - 32.0, px, 24)
		ArchiveKit.put(num, 8.0, y + side, p.size.x - 16.0, line)
		ArchiveKit.put(says, 16.0, y + side + line, p.size.x - 32.0, words))
	return p


func _share(s: Array) -> Control:
	var p: Panel = ArchiveKit.card()
	p.name = "Share_%s" % str(s[2])
	var part: int = ArchiveBook.stat(str(s[2]))
	var whole: int = ArchiveBook.stat(str(s[4])) + (part if str(s[4]) == "losses" else 0)
	var pic: TextureRect = ArchiveKit.icon(str(s[0]))
	var bar: ProgressBar = ArchiveKit.bar(part, whole, s[5] as Color, s[6] as Color)
	var left: Array[Label] = [ArchiveArt.text(value(str(s[2])), 46, UiTokens.GOLD_LIGHT, false), ArchiveArt.text(str(s[1]), 26, UiKit.CREAM, false)]
	var right: Array[Label] = [ArchiveArt.text(value(str(s[4])), 46, UiKit.CREAM, false), ArchiveArt.text(str(s[3]), 26, UiKit.CREAM, false)]
	for l: Label in right: l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	for c: Control in [pic, bar, left[0], left[1], right[0], right[1]]: p.add_child(c)
	p.resized.connect(func() -> void:
		var h: float = p.size.y
		var side: float = minf(h - 60.0, 130.0)
		var half: float = (p.size.x - 192.0) * 0.5
		var y: float = (h - 146.0) * 0.5
		ArchiveKit.put(pic, 24.0 + (120.0 - side) * 0.5, (h - side) * 0.5, side, side)
		for i: int in 2:
			var row: float = y + (-8.0 if i == 0 else 62.0)
			ArchiveKit.put(left[i], 160.0, row, half, 66.0 if i == 0 else 34.0)
			ArchiveKit.put(right[i], 160.0 + half, row, half, 66.0 if i == 0 else 34.0)
		ArchiveKit.put(bar, 164.0, y + 110.0, p.size.x - 200.0, 24.0))
	return p
