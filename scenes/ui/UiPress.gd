class_name UiPress
extends RefCounted
## The one press state of the game (PLAN Task 20.219): while a finger holds a button, a black layer of strength DARK lies over it. Nothing shrinks, moves or springs back.
## The layer is laid by multiplying the button's own colour (`modulate`), which gives the same picture as black over it, in exactly its shape (cut corners, posters, icons),
## without a node, a rebuild or a draw call. UiRouter calls it for every BaseButton; DODGE and PARRY (group "no_press_fx") have their own look.
##   - it comes at once, stays at least LEAST (a quick tap is seen too) and fades in OUT;
##   - it goes when the finger lifts, slides off, swipes the list, when the page changes, the button hides or the game loses the screen: `tick` looks every frame;
##   - whatever else writes the colour meanwhile (a fade, a lock) wins and is kept.
## A button whose picture is another node (an unseen button over a chip) names it: `UiPress.face(btn, node)`. A plate drawn by a larger node paints itself:
## `UiPress.paint(btn, func(k: float) -> void)`, k from 1 (dark) to 0, with `UiPress.shade(k)` as its tint. A Control that is no button calls `down` and `up` itself.

const DARK: float = 0.4
const LEAST: float = 0.07
const OUT: float = 0.16

static var strength: float = DARK
static var _live: Array[Dictionary] = []


static func face(btn: Control, picture: CanvasItem) -> void: btn.set_meta(&"press_face", picture)
static func paint(btn: Control, painter: Callable) -> void: btn.set_meta(&"press_paint", painter)


## For a button without a face (a line of writing on a sheet): a black strip under its words, hidden until it is pressed.
static func ground(btn: Control) -> void:
	var strip := ColorRect.new()
	strip.name = "PressGround"
	strip.color = Color.BLACK
	strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	strip.visible = false
	strip.set_anchors_preset(Control.PRESET_FULL_RECT)
	btn.add_child(strip)
	btn.move_child(strip, 0)
	paint(btn, func(k: float) -> void: strip.visible = k > 0.0; strip.color.a = strength * k)


## The tint of a layer at `k`.
static func shade(k: float) -> Color:
	var v: float = 1.0 - strength * k
	return Color(v, v, v)


## How dark `c` is now, 0 to 1 (tests).
static func of(c: Object) -> float:
	for e: Dictionary in _live:
		if (e["src"] as WeakRef).get_ref() == c: return float(e["k"])
	return 0.0


static func down(src: Control) -> void:
	var painter: Callable = src.get_meta(&"press_paint", Callable()) as Callable
	var view: CanvasItem = src.get_meta(&"press_face", src) as CanvasItem
	for e: Dictionary in _live:
		if (e["view"] as WeakRef).get_ref() == view and e["painter"] == painter:   # pressed again while it fades
			e["src"] = weakref(src); e["on"] = true; e["age"] = 0.0; e["k"] = 1.0
			_lay(e); return
	var n: Dictionary = {"src": weakref(src), "view": weakref(view), "painter": painter, "on": true, "age": 0.0, "k": 1.0, "base": view.modulate, "last": view.modulate}
	_live.append(n)
	_lay(n)


static func up(src: Control) -> void:
	for e: Dictionary in _live:
		if (e["src"] as WeakRef).get_ref() == src: e["on"] = false


static func tick(delta: float) -> void:
	for i: int in range(_live.size() - 1, -1, -1):
		var e: Dictionary = _live[i]
		if (e["view"] as WeakRef).get_ref() == null:
			_live.remove_at(i); continue
		e["age"] = float(e["age"]) + delta
		var src: Control = (e["src"] as WeakRef).get_ref() as Control
		if src == null or not src.is_visible_in_tree() or not UiTap.holds(src): e["on"] = false
		var dark: bool = (bool(e["on"]) and _under_finger(src)) or float(e["age"]) < LEAST
		e["k"] = 1.0 if dark else maxf(0.0, float(e["k"]) - delta / OUT)
		_lay(e)
		if float(e["k"]) <= 0.0 and not bool(e["on"]): _live.remove_at(i)


## The finger is still on the button: not slid off, and the press not turned into a swipe.
static func _under_finger(src: Control) -> bool:
	var b: BaseButton = src as BaseButton
	return b == null or b.toggle_mode or b.get_draw_mode() in [BaseButton.DRAW_PRESSED, BaseButton.DRAW_HOVER_PRESSED]


static func _lay(e: Dictionary) -> void:
	var painter: Callable = e["painter"] as Callable
	if painter.is_valid():
		painter.call(float(e["k"])); return
	var view: CanvasItem = (e["view"] as WeakRef).get_ref() as CanvasItem
	var now: Color = view.modulate
	var last: Color = e["last"] as Color
	if now.r != last.r or now.g != last.g or now.b != last.b: e["base"] = now   # somebody else gave it a colour
	var base: Color = e["base"] as Color
	var v: float = 1.0 - strength * float(e["k"])
	view.modulate = Color(base.r * v, base.g * v, base.b * v, now.a)
	e["last"] = view.modulate
