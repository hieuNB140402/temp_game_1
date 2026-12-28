class_name RunRail
extends Control
## The road of a run as one progress bar: a molten rail with a plate for every node (its picture says what waits there). Nodes behind are lit in dull gold,
## the one being fought stands out, the ones ahead are cold stone. `finish` stamps the fight just won, `go` burns the rail on to the next node.
## Small in the top band, large in NodeStep. Redrawn only while something moves.

signal arrived

const ICONS: Dictionary = {"NORMAL": "swords", "EVENT": "torii", "ELITE": "helmet", "REST": "heart", "BOSS": "skull", "CHEST": "chest", "MERCHANT": "shop", "ALTAR": "drop", "WON": "check"}
const SIGNS: Dictionary = {"START": "gate", "TRAP": "trap"}   # drawn for the Treasure map (TreasureMapArt); UNKNOWN has no picture
const COLD: Color = Color(0.86, 0.88, 1.0, 0.72)
const SPENT: Color = Color(1.15, 0.86, 0.52)

var kinds: Array[String] = []
var at: int = 0              # the node the run stands on
var won: bool = false        # ... and it is done already
var held: bool = false       # NodeStep is showing the way: this one waits for it
var side: float = 58.0       # a plate; the one being fought is a sixth larger
var _head: float = 0.0       # how far the rail burns, in nodes
var _pop: float = 0.0        # 1 > 0 after a stamp or an arrival
var _bits: Array[Dictionary] = []
var _run: Tween
var _dark: Dictionary = {}     # plate -> its tint while a finger holds it (StageRoad)
var _trough: StoneBar = StoneBar.frame(3.0)
var _fire: StoneBar = StoneBar.fill(UiTokens.EMBER_LIGHT, UiTokens.EMBER, 3.0)


static func kind_of(node: Dictionary) -> String:
	var k: String = str(node.get("role", node.get("type", "NORMAL")))
	return k if ICONS.has(k) else "NORMAL"


func _init() -> void:
	name = "RunRail"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = UiKit.ICON_FILTER
	set_process(false)


func show_run(em: Node) -> void:
	var road: Dictionary = ModeRoad.of(em)
	kinds = road["kinds"]
	if held or _run != null: return
	if str(em.get("mode")) == "TREASURE" and int(road["at"]) == at + 1: go(at + 1, 0.5)   # its map lies over the field: the small road burns on by itself
	else: put(int(road["at"]))


## A run or a floor begins again: nothing on it is won yet.
func fresh() -> void:
	if not held: won = false


func put(i: int, is_won: bool = false) -> void:
	if i == at and won: queue_redraw(); return   # stamped already: a refresh does not take it back
	at = i; won = is_won; _head = float(i)
	queue_redraw()


## The fight on this node is won: its plate is struck and sheds embers.
func finish() -> void:
	won = true
	_strike(at)


## The rail burns from the node it stands on to node `i`.
func go(i: int, secs: float) -> void:
	if _run != null: _run.kill()
	_head = float(at); won = true
	set_process(true)
	_run = create_tween()
	_run.tween_property(self, "_head", float(i), secs).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_run.tween_callback(func() -> void:
		_run = null; at = i; won = false
		_strike(i); arrived.emit())


func spot(i: float) -> Vector2:
	var pad: float = side * 0.62
	return Vector2(pad + (size.x - pad * 2.0) * i / float(maxi(1, kinds.size() - 1)), size.y * 0.5)


func _strike(i: int) -> void:
	_pop = 1.0
	for k: int in range(16):
		_bits.append({"p": spot(float(i)) + Vector2(randf_range(-0.4, 0.4), randf_range(-0.3, 0.3)) * side, "v": Vector2(randf_range(-1.0, 1.0), randf_range(-2.2, -0.5)) * side, "t": randf_range(0.35, 0.8)})
	set_process(true)


func _process(delta: float) -> void:
	_pop = maxf(0.0, _pop - delta * 3.2)
	if _run != null and randf() < 0.7:
		_bits.append({"p": spot(_head) + Vector2(0.0, randf_range(-0.1, 0.1) * side), "v": Vector2(randf_range(-1.4, -0.2), randf_range(-1.3, -0.2)) * side, "t": randf_range(0.25, 0.55)})
	for b: Dictionary in _bits:
		b["t"] = float(b["t"]) - delta; b["v"] = (b["v"] as Vector2) + Vector2(0.0, side * 1.6 * delta); b["p"] = (b["p"] as Vector2) + (b["v"] as Vector2) * delta
	_bits = _bits.filter(func(b: Dictionary) -> bool: return float(b["t"]) > 0.0)
	if _run == null and _pop <= 0.0 and _bits.is_empty(): set_process(false)
	queue_redraw()


func _draw() -> void:
	if kinds.is_empty() or size.x < side: return
	var h: float = roundf(side * 0.36)
	var a: Vector2 = spot(0.0)
	var road := Rect2(a.x, roundf(a.y - h * 0.5), spot(float(kinds.size() - 1)).x - a.x, h)
	draw_style_box(_trough, road)
	if _head > 0.0: draw_style_box(_fire, Rect2(road.position, Vector2(spot(_head).x - a.x, h)))
	var tb := TriBatch.new()
	for i: int in range(kinds.size()): _plate(tb, i)
	tb.flush(get_canvas_item())
	for i: int in range(kinds.size()):
		var s: float = _side(i) * 0.70
		var tone: Color = Color.WHITE if _is_here(i) else (SPENT if _is_done(i) else COLD)
		tone *= _tint(i)
		if SIGNS.has(kinds[i]): TreasureMapArt.put(self, str(SIGNS[kinds[i]]), spot(float(i)), s * 0.5 / maxf(1.0, TreasureMapArt.half(str(SIGNS[kinds[i]]), 1.0).y), tone)
		elif ICONS.has(kinds[i]): draw_texture_rect(UiKit.icon(str(ICONS[kinds[i]])), Rect2((spot(float(i)) - Vector2(s, s) * 0.5).round(), Vector2(s, s)), false, tone)
	if _run != null: _flame(tb, spot(_head))
	var px: float = maxf(4.0, roundf(side / 14.0))
	for b: Dictionary in _bits:
		var t: float = float(b["t"])
		tb.rect(Rect2((b["p"] as Vector2).round(), Vector2(px, px)), Color("fff0b0") if t > 0.45 else (Color("ffb040") if t > 0.2 else Color("b43a14")))
	tb.flush(get_canvas_item())


func _is_done(i: int) -> bool: return float(i) < _head - 0.01 or (i == at and won)
func _is_here(i: int) -> bool: return i == at and not won


func _side(i: int) -> float:
	var s: float = side * (1.17 if _is_here(i) else 0.92)
	return s * (1.0 + 0.22 * _pop) if i == at else s


func _plate(tb: TriBatch, i: int) -> void:
	var r: float = _side(i) * 0.5
	var c: Vector2 = spot(float(i)).round()
	var here: bool = _is_here(i)
	var done: bool = _is_done(i)
	var rim: Color = Color("f0c766") if here else (Color("a8702c") if done else Color("73737f"))
	tb.poly(_oct(c, r + 3.0), PackedColorArray([Color("0c0a0b")]))
	tb.poly(_oct(c, r), PackedColorArray([rim * _tint(i)]))
	tb.poly(_oct(c, r - 4.0), PackedColorArray([Color("0c0a0b")]))
	var top: Color = Color("7a2f16") if here else (Color("3a2415") if done else Color("3c3c45"))
	var low: Color = Color("3c120a") if here else (Color("20130c") if done else Color("26262d"))
	if i == at and _pop > 0.0: top = top.lerp(Color("ffb44a"), _pop * 0.7)
	top *= _tint(i); low *= _tint(i)
	tb.poly(_oct(c, r - 6.0), PackedColorArray([top, top, top, low, low, low, low, top]))


func _tint(i: int) -> Color: return _dark.get(i, Color.WHITE) as Color


## A square with its corners cut, from the top edge round.
static func _oct(c: Vector2, r: float) -> PackedVector2Array:
	var k: float = r * 0.5
	return PackedVector2Array([c + Vector2(-k, -r), c + Vector2(k, -r), c + Vector2(r, -k), c + Vector2(r, k), c + Vector2(k, r), c + Vector2(-k, r), c + Vector2(-r, k), c + Vector2(-r, -k)])


## The tongue of fire at the head of the rail, in square pixels: it leans back along the way it came.
func _flame(tb: TriBatch, c: Vector2) -> void:
	var px: float = maxf(3.0, roundf(side / 16.0))
	var t: float = float(Time.get_ticks_msec()) * 0.012
	for col: int in range(-4, 5):
		var fall: float = 1.0 - absf(float(col)) / 5.0
		var tall: int = roundi(fall * fall * 9.0 * (0.75 + 0.35 * sin(t + float(col) * 1.7)) + 1.0)
		for row: int in range(-2, tall):
			if row < 0 and absi(col) > 2 + row: continue
			var heat: float = fall - float(maxi(row, 0)) / 11.0
			var tone: Color = Color("fff3c0") if heat > 0.62 else (Color("ffb43a") if heat > 0.36 else (Color("f2701a") if heat > 0.14 else Color("a8300e")))
			tb.rect(Rect2((c + Vector2(float(col) - float(maxi(row, 0)) * 0.35, float(-row)) * px).round(), Vector2(px, px)), tone)
