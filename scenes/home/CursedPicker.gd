class_name CursedPicker
extends ScenePage
## The Cursed Expedition of one cleared stage (CursedRun): the Curses as stone tablets on a crypt wall. A tap wakes one (it burns violet) or lets it sleep again, up to
## CursedRun.max_curses(); under them stand what the last one touched does, the skulls taken, the extra loot, and START. It opens with the last pick.

signal started(ids: Array)

const SLAB := Vector2(312.0, 264.0)
const FOOT: float = 520.0
const VIOLET: Color = CursedOverlay.VIOLET

var chapter: int = 1
var stage: int = 1
var picked: Array[String] = []
var slabs: Dictionary = {}   # curse id -> Button
var _last: String = ""       # the tablet touched last
var _foot: Control
var _start: Button


func open_for(ch: int, st: int) -> void:
	chapter = ch; stage = st
	picked = CursedRun.last_pick()
	if not picked.is_empty(): _last = picked[-1]
	_shell("CURSED EXPEDITION", "res://assets/sprites/ui/scene_crypt.png", Color(0.95, 0.8, 1.05))
	var mark: int = CursedRun.mark(ch, st)
	var gems: int = CursedRun.mark_gems(get_tree().root.get_node("DataManager").call("get_stage", ch, st) as Dictionary, CursedRun.full_mark())
	set_marks([["torii", "%d-%d" % [ch, st]]] + ([["st_corrupted", "x%d" % mark]] if mark > 0 else []) + ([["gem", "x%d: +%s" % [CursedRun.full_mark(), UiKit.fmt_short(gems)]]] if gems > 0 else []))
	_foot = Control.new()
	_foot.name = "Foot"
	_foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(_foot)
	refresh()


func refresh() -> void:
	for b: Variant in slabs.values(): (b as Node).queue_free()
	slabs.clear()
	for c: Dictionary in ModeCatalog.curses():
		var b: Button = _slab(c)
		slabs[str(c["id"])] = b
		page.add_child(b)
	_arrange()


func _lay(s: Vector2) -> void:
	var n: int = slabs.size()
	if n == 0: return
	var cols: int = 3 if s.x < SLAB.x * 5.0 else 5
	var rows: int = ceili(float(n) / float(cols))
	var room: float = s.y - TOP - 20.0 - FOOT
	var k: float = minf(1.0, minf((s.x - 48.0) / (SLAB.x * float(cols) + 20.0 * float(cols - 1)), room / (SLAB.y * float(rows) + 16.0 * float(rows - 1))))
	var gap_x: float = minf(30.0, (s.x - 48.0 - SLAB.x * k * float(cols)) / float(cols - 1))
	var gap_y: float = clampf((room - SLAB.y * k * float(rows)) / float(rows), 12.0, 110.0)
	var i: int = 0
	for b: Variant in slabs.values():
		var at := Vector2(i % cols, i / cols)
		(b as Control).scale = Vector2(k, k)
		(b as Control).position = Vector2(s.x * 0.5 + (at.x - float(cols) * 0.5) * (SLAB.x * k + gap_x) + gap_x * 0.5, TOP + 20.0 + at.y * (SLAB.y * k + gap_y)).round()
		i += 1
	_foot.position = Vector2(0.0, s.y - FOOT); _foot.size = Vector2(s.x, FOOT)
	_fill_foot()


func _slab(c: Dictionary) -> Button:
	var id: String = str(c["id"])
	var on: bool = picked.has(id)
	var full: bool = picked.size() >= CursedRun.max_curses() and not on
	var b: Button = tap("Curse_" + id, "a Curse tablet: taken = burning, full = dark", _toggle.bind(id))
	b.size = SLAB
	b.disabled = full
	b.add_child(art("SLAB_ON" if on else "SLAB"))
	pic(b, str(c.get("icon", "skull")), 104.0, Vector2(104.0, 32.0))
	var nm: Label = ArchiveArt.text(str(c.get("name", "")), 28, UiKit.CREAM if on else Color("cfc8d6"), true, true)
	put(b, nm, Rect2(36.0, 134.0, 240.0, 68.0))
	nm.add_theme_constant_override("line_spacing", -8)
	nm.set_deferred("size", Vector2(240.0, 68.0))
	line(b, "+%d%%" % roundi(float(c.get("rewardPct", 0.0)) * 100.0), 30, UiKit.GOLD, Rect2(60.0, 198.0, 192.0, 40.0))
	if full: tone(b, Color(0.45, 0.45, 0.5))
	return b


func _toggle(id: String) -> void:
	_last = id
	if picked.has(id): picked.erase(id)
	elif picked.size() < CursedRun.max_curses(): picked.append(id)
	refresh()


func _fill_foot() -> void:
	clear(_foot)
	var w: float = minf(_foot.size.x - 60.0, 960.0)
	var x: float = (_foot.size.x - w) * 0.5
	var plate := Panel.new()
	plate.add_theme_stylebox_override("panel", HomeChrome.make("chip"))
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	put(_foot, plate, Rect2(x, 16.0, w, 150.0))
	var c: Dictionary = {}
	for one: Dictionary in ModeCatalog.curses(): if str(one["id"]) == _last: c = one
	var say: Label = ArchiveArt.text(str(c.get("desc", "Tap Curses to take them")), 30, UiKit.CREAM, true, true)
	say.name = "CurseText"
	put(_foot, say, Rect2(x + 40.0, 28.0, w - 80.0, 126.0))
	say.set_deferred("size", Vector2(w - 80.0, 126.0))
	var row := HBoxContainer.new()
	row.name = "Tally"
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 14)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	put(_foot, row, Rect2(x, 186.0, w, 130.0))
	for i: int in CursedRun.max_curses():
		var sk: TextureRect = UiKit.icon_rect("skull", 84)
		sk.modulate = Color(0.86, 0.55, 1.0) if i < picked.size() else Color(0.2, 0.18, 0.24)
		row.add_child(sk)
	var gap := Control.new(); gap.custom_minimum_size.x = 40.0; row.add_child(gap)
	for cur: String in ["gold", "upgradeStones", "hellEmber"]: row.add_child(UiKit.currency_icon(cur, 60))
	row.add_child(ArchiveArt.text("+%d%%" % pct(), 64, UiKit.GOLD if not picked.is_empty() else UiTokens.TEXT_DIM))
	_start = go(_foot, "CursedStartBtn", "START" if not picked.is_empty() else "PICK A CURSE", "special", Rect2(x, 350.0, w, 136.0), 46, func() -> void: if not picked.is_empty(): started.emit(picked.duplicate()))
	_start.disabled = picked.is_empty()


func pct() -> int: return roundi(CursedRun.reward_pct(CursedRun.picks(picked)) * 100.0)
