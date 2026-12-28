class_name UiTap
extends RefCounted
## One touch, one answer (PLAN Task 20.216). The engine lets every finger press a button of its own, and a new page takes the second tap of a double tap, so
## one gesture could open two pages. UiRouter hands every touch here before the interface sees it:
##   - while a finger holds a button, no other finger presses anything;
##   - for REST seconds after a page or board opened, closed or changed, a new touch does nothing (the clock is the game's, so tests may run fast);
##   - a finger that was down when the page changed presses nothing when it lifts.
## DODGE and PARRY (the group "no_press_fx") always answer while the fight runs. A page tells of itself with `view(self)` (UiMotion.fade_in does it for whatever fills the screen);
## a change inside a page with `turn()`. A Control that is no button and answers a tap calls `hold(self)` as it is pressed and leaves a `canceled` release alone.

const REST: float = 0.3
const MOUSE: int = -1

static var clock: float = 0.0
static var _turned: float = -10.0
static var _stamp: int = 0                # counts the changes of page
static var _down: Dictionary = {}         # finger -> the stamp when it went down
static var _dead: Dictionary = {}         # fingers whose touch was refused, until they lift
static var _held: WeakRef = weakref(null)


static func turn() -> void:
	_turned = clock
	_stamp += 1


## `page` opened just now; it tells by itself when it goes.
static func view(page: CanvasItem) -> void:
	turn()
	if page.has_meta(&"ui_tap"): return
	page.set_meta(&"ui_tap", true)
	page.visibility_changed.connect(turn)
	page.tree_exiting.connect(turn)


static func hold(c: Control) -> void: _held = weakref(c)


static func holds(c: Control) -> bool: return _held.get_ref() == c


static func let_go(c: Control) -> void:
	if _held.get_ref() == c: _held = weakref(null)


## The game lost the screen: no finger is down any more.
static func forget() -> void:
	_down.clear(); _dead.clear(); _held = weakref(null)


## True: nobody may see this event.
static func refuses(ev: InputEvent, tree: SceneTree) -> bool:
	var drag: InputEventScreenDrag = ev as InputEventScreenDrag
	if drag != null: return _dead.has(drag.index)
	var touch: InputEventScreenTouch = ev as InputEventScreenTouch
	var click: InputEventMouseButton = ev as InputEventMouseButton
	if touch == null and (click == null or click.button_index != MOUSE_BUTTON_LEFT): return false
	var id: int = touch.index if touch != null else MOUSE
	if ev.is_pressed():
		_dead.erase(id)
		if not _defends(touch.position if touch != null else click.position, tree) and (clock - _turned < REST or _second(id)):
			_down.erase(id); _dead[id] = true
			return true
		_down[id] = _stamp
		return false
	if _dead.has(id):
		_dead.erase(id)
		return true
	if int(_down.get(id, _stamp)) != _stamp:
		if touch != null: touch.canceled = true
		else: click.canceled = true
	_down.erase(id)
	return false


## Another finger holds something already.
static func _second(id: int) -> bool:
	var c: Control = _held.get_ref() as Control
	if id == MOUSE or c == null or not c.is_visible_in_tree(): return false
	return _down.keys().any(func(k: int) -> bool: return k != MOUSE and k != id)


static func _defends(at: Vector2, tree: SceneTree) -> bool:
	if tree.paused: return false
	return tree.get_nodes_in_group("no_press_fx").any(func(n: Node) -> bool:
		var b: BaseButton = n as BaseButton
		return b != null and b.is_visible_in_tree() and not b.disabled and b.get_global_rect().has_point(at))
