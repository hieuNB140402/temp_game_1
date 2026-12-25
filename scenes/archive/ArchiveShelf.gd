class_name ArchiveShelf
extends ArchivePage
## The monsters or the heroes of the ARCHIVE, each on a paper pinned to the wall: the likeness, the rank, how often beaten or how many wins, the name in ink, a red
## gem while a reward waits. An enemy not met yet is a black shape, a hero not unlocked a dark one. A tap opens the page (ArchiveEntry), in PRACTICE the
## attacks to train (ArchiveDrill).

const GAP: float = 8.0

var section: String = "MONSTERS"
var practice: bool = false   # the PRACTICE section: the same enemies, a tap picks what to train

var _grid: GridContainer


func open_for(new_section: String) -> void:
	practice = new_section == "PRACTICE"
	section = "MONSTERS" if practice else new_section
	_build_page("PRACTICE" if practice else ("MONSTERS" if section == "MONSTERS" else "CHARACTERS"), ArchivePaper.WOOD, Color(0.95, 0.95, 0.95))
	var scroll := ScrollContainer.new()
	scroll.name = "ShelfScroll"
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER   # the cut paper at the edge shows there is more
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(scroll)
	_grid = GridContainer.new()
	_grid.columns = 3 if section == "MONSTERS" else 2
	_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_grid.add_theme_constant_override("h_separation", int(GAP))
	_grid.add_theme_constant_override("v_separation", 12)
	scroll.add_child(_grid)
	refresh()


func refresh() -> void:
	ScenePage.clear(_grid)
	var list: Array[String] = ArchiveBook.ids(section)
	for i: int in range(list.size()): _grid.add_child(_cell(list[i], i))


func _cell(id: String, at: int) -> Button:
	var open: bool = ArchiveBook.is_open(section, id)
	var unit: Dictionary = ArchiveBook.unit(section, id)
	var b: Button = ScenePage.tap("Cell_%s" % id, "a paper: the whole of it opens what it shows", func() -> void: read(id))
	b.disabled = not open
	b.size_flags_horizontal = Control.SIZE_EXPAND
	var hero: bool = section == "HEROES"
	var side := Vector2(504.0, 832.0) if hero else (ArchivePaper.CELLS["SMALL_1"] as Rect2).size * ArchivePaper.PX
	b.custom_minimum_size = side
	var view: Rect2 = _hero_likeness(b, id, side, open) if hero else _foe_likeness(b, id, at, open)
	if open or hero:
		var badge: Control = RankStyle.badge(str(unit.get("rank", "B")), false, 64.0 if hero else 48.0)
		b.add_child(badge)
		badge.position = view.position + Vector2(12.0, 12.0)
	ArchivePaper.ink(b, str(unit.get("name", "")) if open or hero else "???", 50 if hero else 34, Rect2(20.0, view.end.y + 6.0, side.x - 40.0, side.y - view.end.y - 32.0),
		ArchivePaper.INK if open else ArchivePaper.FADED, true)
	if not open:
		if hero: ScenePage.pic(b, "lock", 110.0, view.get_center() - Vector2(55.0, 55.0))
		return b
	if practice: return b
	var n: Control = _tally("swords", ArchiveBook.wins(id), 60.0) if hero else _tally("skull", ArchiveBook.kills(id), 38.0)
	b.add_child(n)
	n.position = Vector2(view.position.x + 12.0, view.end.y - n.get_combined_minimum_size().y - 16.0)
	if ArchiveBook.is_waiting(section, id):
		var gem: Control = ModeTile.Gem.new()
		gem.name = "Gem"
		gem.visible = true   # it is made hidden
		b.add_child(gem)
		var k: float = 1.0 if hero else 0.72
		gem.scale = Vector2(k, k)
		gem.position = Vector2(view.end.x - ModeTile.Gem.SIDE * k - 10.0, view.position.y + 10.0)
	return b


## The fights won or the times beaten: the picture and the number side by side on a dark plate.
static func _tally(icon: String, n: int, side: float) -> PanelContainer:
	var p := PanelContainer.new()
	p.name = "Tally"
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.05, 0.04, 0.05, 0.9); s.border_color = Color("8a6a34")
	s.set_border_width_all(2)
	s.content_margin_left = side * 0.16; s.content_margin_right = side * 0.28; s.content_margin_top = 4.0; s.content_margin_bottom = 4.0
	p.add_theme_stylebox_override("panel", s)
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", roundi(side * 0.2))
	p.add_child(row)
	var pic: TextureRect = UiKit.icon_rect(icon, roundi(side))
	pic.name = "Icon"
	row.add_child(pic)
	var l: Label = ArchiveArt.text(UiKit.fmt_int(n), 36 if side > 50.0 else 26, UiKit.CREAM)
	l.name = "Count"
	row.add_child(l)
	return p


## Returns the dark window of the paper, where the likeness shows.
func _foe_likeness(b: Button, id: String, at: int, open: bool) -> Rect2:
	b.add_child(ArchivePaper.art("SMALL_%d" % (at % 3 + 1)))
	var view := Rect2(36.0, 40.0, 256.0, 232.0)
	ScenePage.put(b, ScenePage.foe(id, open), view.grow(-6.0))
	return view


func _hero_likeness(b: Button, id: String, side: Vector2, open: bool) -> Rect2:
	var paper: NinePatchRect = ArchivePaper.make()
	b.add_child(paper)
	ArchivePaper.fit(paper, Rect2(Vector2.ZERO, side))
	var view := Rect2(36.0, 48.0, side.x - 76.0, side.y - 168.0)
	var frame := Panel.new()
	ScenePage.put(b, frame, view)
	var hole: Control = ArchivePaper.window(frame)
	var t := TextureRect.new()
	t.name = "Foe"
	var cell: int = HeroCard.ORDER.find(id)
	if cell >= 0:
		var part := AtlasTexture.new()
		part.atlas = load(HeroCard.SHEET) as Texture2D
		var room: Vector2 = view.size - Vector2(16.0, 16.0)
		var tall: float = floorf(HeroCard.CELL.x * room.y / room.x)
		part.region = Rect2(HeroCard.CELL.x * float(cell), floorf((HeroCard.CELL.y - tall) * 0.4), HeroCard.CELL.x, tall)
		t.texture = part
	else: t.texture = ArchiveArt.portrait_tex("HEROES", id)
	UiKit.crisp(t)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if not open: t.self_modulate = Color(0.3, 0.3, 0.36)
	hole.add_child(t)
	return view


func read(id: String) -> void:
	if practice:
		var drill := ArchiveDrill.new()
		add_child(drill)
		drill.open_for(id)
		return
	var page := ArchiveEntry.new()
	add_child(page)
	page.closed.connect(refresh)
	page.open_for(section, id)
