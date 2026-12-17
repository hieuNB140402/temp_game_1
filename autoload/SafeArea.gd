extends Node
## The screen's safe area (notch, status bar, navigation bar) in viewport units, and the centred content column
## every screen lays out in (at most MAX_W wide, so a tablet or a square window does not stretch the UI).
## Read it here instead of DisplayServer: the safe area is taken relative to the window (not the screen), clamped to
## it, and re-read when the window resizes, the app returns from the background or regains focus.
## Tests and captures can simulate a notch with simulate(), or in a debug build with the environment variable
## BP_SAFE_SIM="top,bottom,left,right" (viewport units).

signal changed

const MAX_W: float = 1080.0

var insets: Dictionary = {"top": 0.0, "bottom": 0.0, "left": 0.0, "right": 0.0}
var _sim: Dictionary = {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if OS.is_debug_build():
		var env: PackedStringArray = OS.get_environment("BP_SAFE_SIM").split(",", false)
		if env.size() == 4:
			simulate(env[0].to_float(), env[1].to_float(), env[2].to_float(), env[3].to_float())
	get_viewport().size_changed.connect(refresh)
	refresh()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_RESUMED or what == NOTIFICATION_APPLICATION_FOCUS_IN \
			or what == NOTIFICATION_WM_SIZE_CHANGED:
		refresh.call_deferred()


## Pretend the screen has these insets (viewport units) until clear_simulation().
func simulate(top: float, bottom: float, left: float = 0.0, right: float = 0.0) -> void:
	_sim = {"top": top, "bottom": bottom, "left": left, "right": right}
	refresh()


func clear_simulation() -> void:
	_sim = {}
	refresh()


func refresh() -> void:
	var next: Dictionary = _sim.duplicate() if not _sim.is_empty() else _measure()
	if next != insets:
		insets = next
		changed.emit()


func top() -> float:
	return float(insets["top"])


func bottom() -> float:
	return float(insets["bottom"])


## The column every screen's content uses: inside the safe area, centred on the screen's centre line (so layouts stay
## symmetric even when only one side has a cutout), at most MAX_W wide.
func content_rect(vp: Vector2 = Vector2.ZERO) -> Rect2:
	if vp == Vector2.ZERO:
		vp = get_viewport().get_visible_rect().size
	var side: float = maxf(float(insets["left"]), float(insets["right"]))
	var w: float = minf(MAX_W, vp.x - 2.0 * side)
	return Rect2((vp.x - w) * 0.5, top(), w, vp.y - top() - bottom())


## The space between the screen edges and content_rect(): what a full-screen layout leaves on each side.
func margins(vp: Vector2 = Vector2.ZERO) -> Dictionary:
	if vp == Vector2.ZERO:
		vp = get_viewport().get_visible_rect().size
	var r: Rect2 = content_rect(vp)
	return {"left": r.position.x, "top": r.position.y, "right": vp.x - r.end.x, "bottom": vp.y - r.end.y}


func _measure() -> Dictionary:
	var zero: Dictionary = {"top": 0.0, "bottom": 0.0, "left": 0.0, "right": 0.0}
	if not OS.has_feature("mobile"):   # a desktop's safe area is the screen minus its panels: not this window's business
		return zero
	var vp: Vector2 = get_viewport().get_visible_rect().size
	var win_pos: Vector2i = DisplayServer.window_get_position()
	var win: Vector2i = DisplayServer.window_get_size()
	var safe: Rect2i = DisplayServer.get_display_safe_area()
	if win.x <= 0 or win.y <= 0 or safe.size.x <= 0 or safe.size.y <= 0 or vp.x <= 0.0:
		return zero
	var s: Rect2i = safe.intersection(Rect2i(win_pos, win))
	if s.size.x <= 0 or s.size.y <= 0:
		return zero
	var k: float = vp.x / float(win.x)   # canvas_items + expand: one scale for both axes
	return {
		"top": float(s.position.y - win_pos.y) * k,
		"bottom": float(win_pos.y + win.y - s.end.y) * k,
		"left": float(s.position.x - win_pos.x) * k,
		"right": float(win_pos.x + win.x - s.end.x) * k,
	}
