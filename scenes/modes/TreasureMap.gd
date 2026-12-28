class_name TreasureMap
extends Control
## Treasure Hunt's map between nodes, full screen in the battle scene: a plan of the crypt seen from above in the stone frame, the entrance
## at the bottom and the boss at the top, 2-3 rooms a row joined by causeways over ash, water or lava (the vault's own). The room the hero
## stands in is golden with his portrait beside it, the rooms he can walk to glow under torches, the way walked keeps its torches, the ones
## left behind go dark. Tap a lit room: the portrait walks the causeway and `chosen` fires. RETURN HOME keeps the map (`leave`).

signal chosen(id: String)
signal leave

const ICONS: Dictionary = {"START": "gate", "BATTLE": "sword", "ELITE": "swords", "BOSS": "skull", "TRAP": "trap", "CHEST": "chest", "MERCHANT": "shop", "ALTAR": "drop"}
const NAMES: Dictionary = {"START": "ENTRANCE", "BATTLE": "BATTLE", "ELITE": "ELITE", "BOSS": "BOSS", "TRAP": "TRAPS", "CHEST": "CHEST", "MERCHANT": "MERCHANT", "ALTAR": "ALTAR"}
const OWN: Array[String] = ["START", "BATTLE", "TRAP"]   # signs drawn for the map (TreasureMapArt); the others are the game's icons
const FACE: String = "res://assets/sprites/ui/avatars/%s.png"
const HUE: Dictionary = {"BOSS": Color("ff7a74"), "ELITE": Color(1.7, 1.3, 0.95)}
const HEAD: float = 76.0   # the hero's portrait

var _tr: TreasureRun
var _dim: ColorRect
var _stage: Control      # everything of the plan; slides in
var _clip: Control       # what the frame cuts off
var _ground: Control     # ash, water or lava: 4 frames a second
var _chart: Control      # rock, causeways and the quiet rooms: drawn when something changes
var _live: Control       # glowing causeways and rooms, torches
var _signs: Control      # the rooms' icons, the frame and the ribbon
var _top: Control        # the hero's portrait
var _face: Texture2D
var _frame: int = -1
var _way: Array = []         # every causeway: [from, to, light]; read again only when the map is laid out
var _lit: Array = []         # the rooms that glow: [middle, piece, light]
var avoid: Control   ## the expedition strip: the chart starts below it
var _avoid_y: float = -1.0
var _px: float = 4.0   # a cell of the plan: smaller on short screens, so the rows never touch
var _title: Label
var _sub: Label
var _hint: Label
var _home: Button
var _btns: Dictionary = {}     # id -> Button
var _held: Array = ["", Color.WHITE]   # the room under the finger and its tint (UiPress)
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
	_stage = _layer(self, Callable()); _clip = _layer(_stage, Callable()); _clip.clip_contents = true
	_ground = _layer(_clip, _draw_ground); _chart = _layer(_clip, _draw_chart); _live = _layer(_clip, _draw_live)
	_signs = _layer(_stage, _draw_signs); _top = _layer(_stage, _draw_top)
	for c: Control in [_clip, _top]: c.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_title = _label("title", UiTokens.GOLD_LIGHT); _sub = _label("caption", UiTokens.TEXT_MUTED); _hint = _label("small", UiTokens.TEXT_MUTED)
	_home = Button.new(); _home.name = "TreasureHome"; _home.text = "RETURN HOME (MAP KEPT)"; _home.custom_minimum_size = Vector2(560, 104)
	ButtonKit.assign(_home, "secondary"); _home.pressed.connect(func() -> void: leave.emit()); add_child(_home)
	resized.connect(_layout)


func _layer(parent: Control, draw_it: Callable) -> Control:
	var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if draw_it.is_valid(): c.draw.connect(draw_it)
	parent.add_child(c)
	return c


func _label(role: String, col: Color) -> Label:
	var l := Label.new(); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(l, role, col); l.add_theme_constant_override("outline_size", 6); l.add_theme_color_override("font_outline_color", UiTokens.INK)
	add_child(l)
	return l


## Shows `tr`'s map where the hero stands.
func show_run(tr: TreasureRun) -> void:
	_tr = tr; _walk = -1.0; _walk_to = ""
	for b: Variant in _btns.values(): remove_child(b as Node); (b as Node).queue_free()   # at once: the new buttons keep their names
	_btns.clear(); _at.clear(); _frame = -1
	var hero: String = FACE % str((((get_node("/root/SaveManager").get("data") as Dictionary).get("roster", {})) as Dictionary).get("selectedHeroId", ""))
	_face = load(hero) as Texture2D if ResourceLoader.exists(hero) else UiKit.icon("helmet")
	if ResourceLoader.exists(hero):   # shrunk smoothly once: drawn small with the map's hard filter it lost lines of pixels
		var img: Image = _face.get_image()
		img.resize(int(HEAD), int(HEAD), Image.INTERPOLATE_LANCZOS)
		_face = ImageTexture.create_from_image(img); _face.resource_name = hero
	var ch: Array[String] = tr.choices()
	for row: Variant in tr.rows():
		for nd: Variant in row as Array:
			var id: String = str((nd as Dictionary)["id"])
			var b := Button.new(); b.name = "MapNode_" + id.replace(":", "_"); b.flat = true; b.focus_mode = Control.FOCUS_NONE; ButtonKit.card(b, "a map node: no frame, its caption shows if it can be picked")
			for st: String in ["normal", "hover", "pressed", "disabled", "focus"]: b.add_theme_stylebox_override(st, StyleBoxEmpty.new())
			var cap := Label.new(); cap.text = str(NAMES.get(str((nd as Dictionary)["type"]), "?")); cap.mouse_filter = Control.MOUSE_FILTER_IGNORE
			cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; cap.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); cap.grow_horizontal = Control.GROW_DIRECTION_BOTH
			UiTokens.style(cap, "caption", UiTokens.GOLD_LIGHT if ch.has(id) else (UiTokens.TEXT if id == tr.pos() else UiTokens.TEXT_MUTED)); cap.add_theme_stylebox_override("normal", _plaque(ch.has(id)))
			if _gone(id): cap.modulate.a = 0.45
			cap.add_theme_constant_override("outline_size", 6); cap.add_theme_color_override("font_outline_color", UiTokens.INK)
			b.add_child(cap)
			b.disabled = not ch.has(id)
			b.pressed.connect(func() -> void: _pick(id))
			UiPress.paint(b, func(k: float) -> void: _held = [id, UiPress.shade(k)]; b.modulate = UiPress.shade(k); _live.queue_redraw(); _signs.queue_redraw())
			add_child(b); _btns[id] = b
	move_child(_home, -1)
	var td: Dictionary = tr.tdef()
	BattleThemeHelper.fit_title(_title, Loc.up(str(td.get("name", "TREASURE MAP"))), 560.0)
	var last: int = tr.rows().size() - 1
	var curse_n: int = (tr.run.get("curses", []) as Array).size()
	_sub.text = Loc.t("TIER %d  •  ROW %d/%d%s") % [tr.tier(), tr.row_of(tr.pos()), last, "" if curse_n == 0 else Loc.t("  •  CURSED x%d +%d%% LOOT") % [curse_n, roundi(tr.reward_pct() * 100.0)]]
	_hint.text = "Tap a glowing node to move on." if not ch.is_empty() else ""
	visible = true; modulate.a = 1.0
	_layout()
	UiMotion.slide_in(_stage, 40.0, 0.22)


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
	_title.position = Vector2(_box.position.x, _box.position.y + 6.0); _title.size = Vector2(_box.size.x, 64.0); _title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER   # on the ribbon
	_sub.reset_size(); _sub.position = Vector2(_box.get_center().x - _sub.size.x * 0.5, _box.position.y + 92.0)
	_clip.set_anchors_preset(Control.PRESET_TOP_LEFT); _clip.position = _box.position + Vector2(14.0, 14.0); _clip.size = _box.size - Vector2(28.0, 28.0)
	for c: Control in [_ground, _chart, _live]: c.set_anchors_preset(Control.PRESET_TOP_LEFT); c.position = -_clip.position; c.size = size
	_hint.position = Vector2(safe.position.x, safe.end.y - 222.0); _hint.size = Vector2(safe.size.x, 34.0)
	_home.size = _home.custom_minimum_size; _home.position = Vector2(safe.position.x + (safe.size.x - _home.size.x) * 0.5, safe.end.y - 176.0)
	var rows: Array = _tr.rows()
	var first: float = _box.position.y + 200.0; var bottom: float = _box.end.y - 112.0
	var step: float = (bottom - first) / float(maxi(1, rows.size() - 1))
	_px = clampf(floorf((step - 34.0) / 26.0), 2.0, 4.0)   # a room and its caption fit in a step
	for row: Variant in rows:
		for nd: Variant in row as Array:
			var d: Dictionary = nd as Dictionary
			var c := Vector2(_box.position.x + 108.0 + float(d["x"]) * (_box.size.x - 216.0), bottom - float(d["row"]) * step)
			_at[str(d["id"])] = c
			var b: Button = _btns.get(str(d["id"])) as Button
			var hs: float = _hs(str(d["type"]))
			if b != null: b.size = Vector2(194.0, 2.0 * hs + 44.0); b.position = c - Vector2(97.0, hs + 8.0)   # the plate, the caption under it
	_way = _ways(); _lit.clear()
	for id: Variant in _at:
		if _light(str(id)) in ["lit", "here"]: _lit.append([_at[id], _room(str(id)), _light(str(id)), str(id)])
	for c: Control in [_ground, _chart, _live, _signs, _top]: c.queue_redraw()


func _process(delta: float) -> void:
	if not visible or _tr == null: return
	_t += delta; _live.queue_redraw(); _top.queue_redraw()
	if not TreasureMapArt.STILL.has(_tr.tier()) and int(_t * 4.0) != _frame: _frame = int(_t * 4.0); _ground.queue_redraw()
	if avoid != null and avoid.visible and not is_equal_approx(avoid.get_global_rect().end.y, _avoid_y): _layout()   # the strip settled


func _gone(id: String) -> bool:
	return not _tr.visited(id) and id != _tr.pos() and _tr.row_of(id) <= _tr.row_of(_tr.pos())


## The light a room stands in.
func _light(id: String) -> String:
	if id == _tr.pos(): return "here"
	return "lit" if _tr.choices().has(id) else ("walked" if _tr.visited(id) else ("gone" if _gone(id) else "dark"))


func _plaque(open: bool) -> StyleBoxFlat:
	var s := StyleBoxFlat.new(); s.bg_color = Color(0.03, 0.027, 0.04, 0.82); s.set_border_width_all(2); s.border_color = UiTokens.GOLD_DARK if open else UiTokens.IRON_DARK
	s.content_margin_left = 9.0; s.content_margin_right = 9.0
	return s


func _draw_ground() -> void:
	if _tr != null: TreasureMapArt.ground(_ground, _box, _tr.tier(), maxi(0, _frame), _px)


## What _way holds.
func _ways() -> Array:
	var out: Array = []; var ch: Array[String] = _tr.choices(); var path: Array = _tr.run.get("visited", []) as Array
	for row: Variant in _tr.rows():
		for nd: Variant in row as Array:
			var a: String = str((nd as Dictionary)["id"])
			for l: Variant in (nd as Dictionary)["links"] as Array:
				var b: String = str(l)
				var walked: bool = path.has(a) and path.has(b) and path.find(b) == path.find(a) + 1
				out.append([_at.get(a, Vector2.ZERO), _at.get(b, Vector2.ZERO), "walked" if walked else ("lit" if a == _tr.pos() and ch.has(b) else ("gone" if _gone(a) or _tr.row_of(a) < _tr.row_of(_tr.pos()) else "dark"))])
	return out


func _draw_chart() -> void:
	if _tr == null: return
	var tone: Color = TreasureMapArt.TINT.get(_tr.tier(), Color.WHITE)
	TreasureMapArt.rocks(_chart, _box.grow(-10.0), int(_tr.run.get("seed", 1)), _px, tone)
	for part: String in ["foot", ""]:
		for w: Array in _way:
			var fade := Color(tone, 0.55 if str(w[2]) == "gone" else 1.0)
			TreasureMapArt.causeway(_chart, w[0], w[1], part if not part.is_empty() else ("here" if str(w[2]) == "walked" else str(w[2])), _px, fade.darkened(0.25) if str(w[2]) == "walked" else fade)
	for id: Variant in _at: TreasureMapArt.put(_chart, _room(str(id)), _at[id], _px, tone)


func _room(id: String) -> String:
	return ("boss_" if str(_tr.node(id).get("type", "")) == "BOSS" else "room_") + _light(id)


func _draw_live() -> void:
	if _tr == null: return
	var pulse: float = 0.5 + 0.5 * sin(_t * 4.0)
	var glow: Color = Color.WHITE.lerp(Color(1.75, 1.35, 0.8), pulse)
	var k: int = 0
	for w: Array in _way:
		if str(w[2]) == "lit": TreasureMapArt.causeway(_live, w[0], w[1], "lit", _px, glow, Vector2(18.0, 17.0) * _px)
		if str(w[2]) == "walked": _torch((w[0] as Vector2).lerp(w[1], 0.5) + Vector2(-6.0, -6.0) * _px, k); k += 1
	for r: Array in _lit:
		var at: Vector2 = r[0]
		var h: Vector2 = TreasureMapArt.half(str(r[1]), _px)
		if str(r[2]) == "lit":
			_live.draw_rect(Rect2(at - h, h * 2.0).grow(_px * (1.0 + roundf(pulse))), Color(UiTokens.GOLD_LIGHT, 0.35 + 0.6 * pulse), false, _px)
			TreasureMapArt.put(_live, str(r[1]), at, _px, Color.WHITE.lerp(Color(1.3, 1.22, 1.05), pulse) * _tint(str(r[3])))
		for sx: float in [-1.0, 1.0]: _torch(at + Vector2(sx * (h.x - 3.0 * _px), -h.y - 2.0 * _px), k); k += 1


func _tint(id: String) -> Color: return _held[1] as Color if str(_held[0]) == id else Color.WHITE


func _torch(at: Vector2, k: int) -> void:
	TreasureMapArt.put(_live, "torch%d" % ((int(_t * 10.0) + k * 2) % 6), at, _px)


func _draw_signs() -> void:
	if _tr == null: return
	for id: Variant in _at:
		var light: String = _light(str(id)); var at: Vector2 = _at[id]
		var t: String = str(_tr.node(str(id)).get("type", "BATTLE"))
		var tone: Color = {"dark": Color(0.72, 0.74, 0.8), "gone": Color(0.4, 0.42, 0.5, 0.55), "walked": Color(0.5, 0.45, 0.42)}.get(light, Color.WHITE)
		tone *= _tint(str(id))
		var isz: float = (22.0 if t == "BOSS" else 17.0) * _px
		if OWN.has(t): TreasureMapArt.put(_signs, str(ICONS[t]), at - Vector2(0.0, _px), _px * 0.5, tone)
		else: _signs.draw_texture_rect(UiKit.icon(str(ICONS.get(t, "star"))), Rect2(at - Vector2(isz * 0.5, isz * 0.5 + _px), Vector2(isz, isz)), false, tone * (HUE.get(t, Color.WHITE) as Color))
		if light == "walked": _signs.draw_texture_rect(UiKit.icon("check"), Rect2(at + Vector2(4.0, -12.0) * _px, Vector2(9.0, 9.0) * _px), false, UiTokens.GOLD_LIGHT)
	StoneSkin.draw(_signs.get_canvas_item(), "frame", _box)
	StoneSkin.draw(_signs.get_canvas_item(), "ribbon", Rect2(_box.get_center().x - 330.0, _box.position.y + 8.0, 660.0, 62.0))


## The hero's portrait at the left of his room; it walks the causeway to the room he picked.
func _draw_top() -> void:
	if _tr == null or not _at.has(_tr.pos()): return
	var at: Vector2 = _at[_tr.pos()]
	if _walk >= 0.0: at = at.lerp(_at.get(_walk_to, at), _walk)
	var x: float = at.x - 14.0 * _px - 20.0 - roundf(2.0 + 2.0 * sin(_t * 3.0)) * 2.0
	var r := Rect2(Vector2(x - HEAD, at.y - HEAD * 0.5).round(), Vector2(HEAD, HEAD))
	_top.draw_rect(r.grow(8.0), UiTokens.INK); _top.draw_rect(r.grow(5.0), UiTokens.GOLD_LIGHT); _top.draw_rect(r.grow(2.0), UiTokens.INK); _top.draw_rect(r, Color("2a2230"))
	_top.draw_texture_rect(_face, r, false)
	for k: int in range(4): _top.draw_rect(Rect2(r.end.x + 8.0 + float(k) * 3.0, r.get_center().y - 12.0 + float(k) * 3.0, 3.0, 24.0 - float(k) * 6.0), UiTokens.GOLD_LIGHT)


func _hs(t: String) -> float:
	return (15.0 if t == "BOSS" else 13.0) * _px
