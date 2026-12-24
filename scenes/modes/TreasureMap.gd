class_name TreasureMap
extends Control
## Treasure Hunt's map between nodes, full screen in the battle scene: an old stitched-leather chart in an iron frame, the entrance at
## the bottom and the boss at the top, 2-3 nodes a row joined by dotted trails. The hero's node is lit with his helm above it, the
## nodes he can walk to pulse, the way already walked is gilded, the ones left behind fade. Tap a lit node: the helm walks the trail
## and `chosen` fires. RETURN HOME keeps the map for later (`leave`). No rings: plates are diamonds, trails squares.

signal chosen(id: String)
signal leave

const ICONS: Dictionary = {"START": "torii", "BATTLE": "sword", "ELITE": "swords", "BOSS": "skull", "TRAP": "bolt", "CHEST": "chest", "MERCHANT": "shop", "ALTAR": "drop"}
const NAMES: Dictionary = {"START": "ENTRANCE", "BATTLE": "BATTLE", "ELITE": "ELITE", "BOSS": "BOSS", "TRAP": "TRAPS", "CHEST": "CHEST", "MERCHANT": "MERCHANT", "ALTAR": "ALTAR"}
const TINT: Dictionary = {"BATTLE": Color("c9b9a0"), "ELITE": Color("ff9d45"), "BOSS": Color("ff6b6b"), "TRAP": Color("ffcf6b"), "CHEST": Color("f3d27c"), "MERCHANT": Color("a3dcff"), "ALTAR": Color("d9505a"), "START": Color("8c8799")}
const LEATHER := Color("2c1d15")
const LEATHER_LIGHT := Color("3b281c")
const LEATHER_DARK := Color("1d130d")
const STITCH := Color("6b4a2e")
const TRAIL := Color("7a5a3a")
const PX: float = 6.0

var _tr: TreasureRun
var _dim: ColorRect
var _chart: Control
var avoid: Control   ## the expedition strip: the chart starts below it
var _avoid_y: float = -1.0
var _k: float = 1.0   # plate scale: smaller on short screens, so the rows never touch
var _title: Label
var _sub: Label
var _hint: Label
var _home: Button
var _btns: Dictionary = {}     # id -> Button
var _at: Dictionary = {}       # id -> centre in the chart
var _box: Rect2
var _t: float = 0.0
var _walk: float = -1.0        # 0..1 while the helm walks to the picked node
var _walk_to: String = ""


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	z_index = 6
	_dim = ColorRect.new(); _dim.color = Color(0.02, 0.012, 0.02, 0.95); _dim.mouse_filter = Control.MOUSE_FILTER_STOP
	_dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); add_child(_dim)
	_chart = Control.new(); _chart.mouse_filter = Control.MOUSE_FILTER_IGNORE; _chart.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_chart.draw.connect(_draw_chart); add_child(_chart)
	_title = _label("title", UiTokens.GOLD_LIGHT); _sub = _label("caption", UiTokens.TEXT_MUTED); _hint = _label("small", UiTokens.TEXT_MUTED)
	_home = Button.new(); _home.name = "TreasureHome"; _home.text = "RETURN HOME (MAP KEPT)"; _home.custom_minimum_size = Vector2(560, 104)
	ButtonKit.assign(_home, "secondary"); _home.pressed.connect(func() -> void: leave.emit()); add_child(_home)
	resized.connect(_layout)


func _label(role: String, col: Color) -> Label:
	var l := Label.new(); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(l, role, col); l.add_theme_constant_override("outline_size", 6); l.add_theme_color_override("font_outline_color", UiTokens.INK)
	add_child(l)
	return l


## Shows `tr`'s map where the hero stands.
func show_run(tr: TreasureRun) -> void:
	_tr = tr; _walk = -1.0; _walk_to = ""
	for b: Variant in _btns.values(): remove_child(b as Node); (b as Node).queue_free()   # at once: the new buttons keep their names
	_btns.clear()
	var ch: Array[String] = tr.choices()
	for row: Variant in tr.rows():
		for nd: Variant in row as Array:
			var id: String = str((nd as Dictionary)["id"])
			var b := Button.new(); b.name = "MapNode_" + id.replace(":", "_"); b.flat = true; b.focus_mode = Control.FOCUS_NONE; ButtonKit.card(b, "a map node: no frame, its caption shows if it can be picked")
			for st: String in ["normal", "hover", "pressed", "disabled", "focus"]: b.add_theme_stylebox_override(st, StyleBoxEmpty.new())
			var cap := Label.new(); cap.text = str(NAMES.get(str((nd as Dictionary)["type"]), "?")); cap.mouse_filter = Control.MOUSE_FILTER_IGNORE
			cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; cap.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); cap.grow_horizontal = Control.GROW_DIRECTION_BOTH
			UiTokens.style(cap, "caption", UiTokens.TEXT if ch.has(id) else UiTokens.TEXT_DIM); cap.add_theme_constant_override("outline_size", 6); cap.add_theme_color_override("font_outline_color", UiTokens.INK)
			b.add_child(cap)
			b.disabled = not ch.has(id)
			b.pressed.connect(func() -> void: _pick(id))
			add_child(b); _btns[id] = b
	move_child(_home, -1)
	var td: Dictionary = tr.tdef()
	_title.text = Loc.up(str(td.get("name", "TREASURE MAP")))
	var last: int = tr.rows().size() - 1
	var curse_n: int = (tr.run.get("curses", []) as Array).size()
	_sub.text = Loc.t("TIER %d  •  ROW %d/%d%s") % [tr.tier(), tr.row_of(tr.pos()), last, "" if curse_n == 0 else Loc.t("  •  CURSED x%d +%d%% LOOT") % [curse_n, roundi(tr.reward_pct() * 100.0)]]
	_hint.text = "Tap a glowing node to move on." if not ch.is_empty() else ""
	visible = true; modulate.a = 1.0
	_layout()
	UiMotion.slide_in(_chart, 40.0, 0.22)


func _pick(id: String) -> void:
	if _walk >= 0.0: return
	for b: Variant in _btns.values(): (b as Button).disabled = true
	_walk_to = id; _walk = 0.0
	var tw: Tween = create_tween()
	tw.tween_property(self, "_walk", 1.0, 0.45).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_property(self, "modulate:a", 0.0, 0.18)
	tw.tween_callback(func() -> void: visible = false; chosen.emit(id))


func _layout() -> void:
	if _tr == null: return
	var sa: Node = get_node_or_null("/root/SafeArea")
	var inv: Transform2D = get_global_transform().affine_inverse()
	var safe: Rect2 = Rect2(Vector2.ZERO, size)   # the safe column, in this control's space
	if sa != null:
		var g: Rect2 = sa.call("content_rect", get_viewport_rect().size) as Rect2
		safe = Rect2(inv * g.position, g.size)
	_avoid_y = avoid.get_global_rect().end.y if avoid != null and avoid.visible else -1.0
	var top: float = maxf(safe.position.y + 24.0, (inv * Vector2(0.0, _avoid_y)).y + 22.0 if _avoid_y >= 0.0 else 0.0)
	_box = Rect2(safe.position.x + 34.0, top, safe.size.x - 68.0, safe.end.y - 236.0 - top)   # below the strip, above the hint
	_title.position = Vector2(_box.position.x, _box.position.y + 14.0); _title.size = Vector2(_box.size.x, 0.0)
	_sub.position = Vector2(_box.position.x, _title.position.y + _title.get_combined_minimum_size().y); _sub.size = Vector2(_box.size.x, 34.0)   # under the title, whatever its font needs
	_hint.position = Vector2(safe.position.x, safe.end.y - 222.0); _hint.size = Vector2(safe.size.x, 34.0)
	_home.size = _home.custom_minimum_size; _home.position = Vector2(safe.position.x + (safe.size.x - _home.size.x) * 0.5, safe.end.y - 176.0)
	var rows: Array = _tr.rows()
	var first: float = _box.position.y + 180.0; var bottom: float = _box.end.y - 92.0
	var step: float = (bottom - first) / float(maxi(1, rows.size() - 1))
	_k = clampf((step - 48.0) / 112.0, 0.55, 1.0)   # the boss's plate, the plate below it and a caption fit in a step
	for row: Variant in rows:
		for nd: Variant in row as Array:
			var d: Dictionary = nd as Dictionary
			var c := Vector2(_box.position.x + 96.0 + float(d["x"]) * (_box.size.x - 192.0), bottom - float(d["row"]) * step)
			_at[str(d["id"])] = c
			var b: Button = _btns.get(str(d["id"])) as Button
			var hs: float = _hs(str(d["type"]))
			if b != null: b.size = Vector2(170.0, 2.0 * hs + 44.0); b.position = c - Vector2(85.0, hs + 8.0)   # the plate, the caption under it
	_chart.queue_redraw()


func _process(delta: float) -> void:
	if not visible: return
	_t += delta; _chart.queue_redraw()
	if avoid != null and avoid.visible and not is_equal_approx(avoid.get_global_rect().end.y, _avoid_y): _layout()   # the strip settled


func _draw_chart() -> void:
	if _tr == null: return
	var c: Control = _chart
	c.draw_rect(_box.grow(10.0), UiTokens.IRON_DARK)                       # the iron frame
	c.draw_rect(_box.grow(4.0), UiTokens.GOLD_DARK, false, 3.0)
	c.draw_rect(_box, LEATHER)
	var r := RandomNumberGenerator.new(); r.seed = int(_tr.run.get("seed", 1))
	for i: int in range(700):                                               # worn leather: darker and lighter flecks on the pixel step
		var p := Vector2(snappedf(r.randf_range(_box.position.x, _box.end.x - PX), PX), snappedf(r.randf_range(_box.position.y, _box.end.y - PX), PX))
		c.draw_rect(Rect2(p, Vector2(PX * float(r.randi_range(1, 3)), PX)), LEATHER_DARK if r.randf() < 0.6 else LEATHER_LIGHT)
	var inset: Rect2 = _box.grow(-18.0)                                     # the stitching round the edge
	for side: int in range(4):
		var a: Vector2 = [inset.position, Vector2(inset.end.x, inset.position.y), inset.end, Vector2(inset.position.x, inset.end.y)][side]
		var b: Vector2 = [Vector2(inset.end.x, inset.position.y), inset.end, Vector2(inset.position.x, inset.end.y), inset.position][side]
		var n: int = int(a.distance_to(b) / 26.0)
		for k: int in range(n): c.draw_rect(Rect2(a.lerp(b, (float(k) + 0.3) / float(n)) - Vector2(5.0, 1.5), Vector2(10.0, 3.0) if side % 2 == 0 else Vector2(3.0, 10.0)), STITCH)
	for k: int in range(4):                                                 # gilded corner brackets
		var o: Vector2 = [_box.position, Vector2(_box.end.x, _box.position.y), _box.end, Vector2(_box.position.x, _box.end.y)][k]
		var sx: float = 1.0 if k in [0, 3] else -1.0; var sy: float = 1.0 if k < 2 else -1.0
		c.draw_rect(Rect2(o + Vector2(min(0.0, sx * 54.0), min(0.0, sy * 8.0)), Vector2(54.0, 8.0)), UiTokens.GOLD)
		c.draw_rect(Rect2(o + Vector2(min(0.0, sx * 8.0), min(0.0, sy * 54.0)), Vector2(8.0, 54.0)), UiTokens.GOLD)
	var pulse: float = 0.5 + 0.5 * sin(_t * 4.0)
	var ch: Array[String] = _tr.choices()
	var path: Array = _tr.run.get("visited", []) as Array
	var here_row: int = _tr.row_of(_tr.pos())
	for row: Variant in _tr.rows():                                         # trails
		for nd: Variant in row as Array:
			var a_id: String = str((nd as Dictionary)["id"])
			for l: Variant in (nd as Dictionary)["links"] as Array:
				var b_id: String = str(l)
				var walked: bool = path.has(a_id) and path.has(b_id) and path.find(b_id) == path.find(a_id) + 1
				var col: Color = UiTokens.GOLD if walked else (UiTokens.EMBER_LIGHT.lerp(UiTokens.GOLD_LIGHT, pulse) if a_id == _tr.pos() and ch.has(b_id) else Color(TRAIL, 0.2 if _tr.row_of(a_id) < here_row else 0.7))
				_dots(c, _at.get(a_id, Vector2.ZERO), _at.get(b_id, Vector2.ZERO), col, 10.0 if walked or col.a > 0.9 else 8.0)
	for id: Variant in _at:
		_plate(c, str(id), ch, pulse, here_row)
	var helm_at: Vector2 = _at.get(_tr.pos(), Vector2.ZERO)
	if _walk >= 0.0: helm_at = helm_at.lerp(_at.get(_walk_to, helm_at), _walk)
	var bob: float = sin(_t * 3.0) * 5.0
	var side: float = _hs(_tr.node(_tr.pos()).get("type", "BATTLE") as String) + 8.0 + absf(bob)   # the helm stands at the plate's left, clear of the row above
	c.draw_texture_rect(UiKit.icon("helmet"), Rect2(helm_at + Vector2(-side - 72.0, -30.0), Vector2(56.0, 56.0)), false)
	c.draw_colored_polygon(PackedVector2Array([helm_at + Vector2(-side - 14.0, -10.0), helm_at + Vector2(-side - 14.0, 10.0), helm_at + Vector2(-side, 0.0)]), UiTokens.GOLD_LIGHT)


func _dots(c: Control, a: Vector2, b: Vector2, col: Color, sz: float) -> void:
	var n: int = maxi(2, int(a.distance_to(b) / 22.0))
	for k: int in range(1, n):
		var p: Vector2 = a.lerp(b, float(k) / float(n))
		c.draw_rect(Rect2(Vector2(snappedf(p.x, 2.0), snappedf(p.y, 2.0)) - Vector2(sz, sz) * 0.5, Vector2(sz, sz)), col)


## A diamond stone plate with the node's icon: lit for the hero's, pulsing for a choice, gilded when walked, faded when left behind.
func _plate(c: Control, id: String, ch: Array[String], pulse: float, here_row: int) -> void:
	var nd: Dictionary = _tr.node(id)
	var at: Vector2 = _at[id]
	var t: String = str(nd.get("type", "BATTLE"))
	var hs: float = _hs(t)
	var here: bool = id == _tr.pos(); var choice: bool = ch.has(id); var walked: bool = _tr.visited(id)
	var gone: bool = not walked and _tr.row_of(id) <= here_row
	var fill: Color = UiTokens.GOLD_DARK if here else (UiTokens.STONE_700 if choice else (UiTokens.STONE_800 if not gone else UiTokens.STONE_900))
	var edge: Color = UiTokens.GOLD_LIGHT if here else (UiTokens.EMBER_LIGHT.lerp(UiTokens.GOLD_LIGHT, pulse) if choice else (UiTokens.GOLD_DARK if walked else UiTokens.IRON))
	var a: float = 0.4 if gone else 1.0
	if here or choice: _diamond(c, at, hs + 10.0 + (pulse * 6.0 if choice else 4.0), Color(edge, 0.22 if choice else 0.3))
	_diamond(c, at, hs + 6.0, Color(UiTokens.INK, a))
	_diamond(c, at, hs, Color(edge, a))
	_diamond(c, at, hs - 6.0, Color(fill, a))
	_diamond(c, at + Vector2(0.0, -hs * 0.35), hs * 0.42, Color(1.0, 1.0, 1.0, 0.05 * a))   # a dull sheen on the upper half
	var isz: float = hs * 1.04
	var tint: Color = TINT.get(t, Color.WHITE) as Color
	c.draw_texture_rect(UiKit.icon(str(ICONS.get(t, "star"))), Rect2(at - Vector2(isz, isz) * 0.5, Vector2(isz, isz)), false, Color(tint, a) if not walked or here else Color(tint.darkened(0.35), 0.8))
	if walked and not here: c.draw_texture_rect(UiKit.icon("check"), Rect2(at + Vector2(hs * 0.3, -hs * 0.9), Vector2(30.0, 30.0) * _k), false, UiTokens.GOLD_LIGHT)


func _hs(t: String) -> float:
	return (60.0 if t == "BOSS" else 52.0) * _k


func _diamond(c: Control, at: Vector2, hs: float, col: Color) -> void:
	c.draw_colored_polygon(PackedVector2Array([at + Vector2(0.0, -hs), at + Vector2(hs, 0.0), at + Vector2(0.0, hs), at + Vector2(-hs, 0.0)]), col)
