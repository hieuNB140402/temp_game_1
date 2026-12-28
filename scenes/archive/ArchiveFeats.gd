class_name ArchiveFeats
extends ArchivePage
## The ACHIEVEMENTS of the ARCHIVE: a tab for each group (data/archive.json `featGroups`, a feat names its own in `group`) and under it a row for each
## achievement (FeatRow), those with a reward first and the finished ones last. One CLAIM ALL, there only while something waits, takes the rewards of all groups.

const SECTION: String = "FEATS"

var claim_btn: SlateButton
var tabs: Dictionary = {}      # group id -> its ArchiveKit.Tap
var group: String = ""

var _list: VBoxContainer
var _scroll: StoneScroll


func open_for(_section: String) -> void:
	_build_page("ACHIEVEMENTS")
	var row := HBoxContainer.new()
	row.name = "Tabs"
	row.add_theme_constant_override("separation", 14)
	body.add_child(row)
	for v: Variant in ArchiveBook.cfg()["featGroups"] as Array: row.add_child(_tab(v as Dictionary))
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 12)
	_scroll = StoneScroll.make(_list)
	body.add_child(_scroll)
	_scroll.resized.connect(_heights)
	claim_btn = _button("CLAIM ALL", "gold", 108.0, "gift")
	claim_btn.name = "ClaimBtn"
	claim_btn.pressed.connect(_on_claim)
	body.add_child(claim_btn)
	group = str(tabs.keys()[0])
	for id: String in tabs:
		if _waits(id): group = id; break
	refresh()


func refresh() -> void:
	for id: String in tabs:
		var t: ArchiveKit.Tap = tabs[id] as ArchiveKit.Tap
		var got: Array[int] = tiers(id)
		t.set_lit(id == group)
		(t.get_node("Count") as Label).text = "%d / %d" % got
		(t.get_node("Dot") as TextureRect).visible = _waits(id)
	for c: Node in _list.get_children():
		_list.remove_child(c)
		c.queue_free()
	var ids: Array[String] = of_group(group)
	var order: Dictionary = {}
	for i: int in ids.size():
		var id: String = ids[i]
		var done: bool = ArchiveBook.is_claimed(id, tier(id))
		order[id] = i + (0 if not ArchiveBook.waiting(SECTION, id).is_empty() else (2000 if done else 1000))
	ids.sort_custom(func(a: String, b: String) -> bool: return int(order[a]) < int(order[b]))
	for id: String in ids: _list.add_child(FeatRow.new().setup(id))
	claim_btn.visible = ArchiveBook.has_waiting(SECTION)
	_heights()


## A long screen gives its spare height to the rows, up to a point.
func _heights() -> void:
	var n: int = _list.get_child_count()
	if n == 0: return
	var h: float = clampf((_scroll.size.y + 12.0) / float(n) - 12.0, FeatRow.HIGH, FeatRow.HIGH * 1.25)
	for c: Node in _list.get_children(): (c as Control).custom_minimum_size.y = floorf(h)


func show_group(id: String) -> void:
	if id == group: return
	group = id
	_scroll.scroll_vertical = 0
	refresh()


## The first tier not claimed yet; the last one once all are.
static func tier(id: String) -> int:
	var n: int = ArchiveBook.goals(SECTION, id).size()
	for i: int in range(n):
		if not ArchiveBook.is_claimed(id, i): return i
	return n - 1


static func of_group(id: String) -> Array[String]:
	return ArchiveBook.ids(SECTION).filter(func(f: String) -> bool: return str(ArchiveBook.feat(f).get("group", "")) == id)


## The tiers of a group: [reached, all].
static func tiers(id: String) -> Array[int]:
	var out: Array[int] = [0, 0]
	for f: String in of_group(id):
		for g: Variant in ArchiveBook.goals(SECTION, f):
			out[1] += 1
			if ArchiveBook.is_reached(f, g as Dictionary): out[0] += 1
	return out


func _waits(id: String) -> bool:
	return of_group(id).any(func(f: String) -> bool: return not ArchiveBook.waiting(SECTION, f).is_empty())


func _tab(g: Dictionary) -> ArchiveKit.Tap:
	var id: String = str(g["id"])
	var t := ArchiveKit.Tap.new("a tab of the achievements")
	t.name = "Tab_%s" % id
	t.custom_minimum_size = Vector2(0.0, 150.0)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t.pressed.connect(show_group.bind(id))
	var pic: TextureRect = ArchiveKit.icon(str(g["icon"]))
	var word: Label = ArchiveKit.title(str(g["title"]), 34)
	var count: Label = ArchiveArt.text("", 27, UiKit.CREAM, false)
	count.name = "Count"
	for c: Control in [pic, word, count]: t.add_child(c)
	RedDot.on(t, false)
	t.resized.connect(func() -> void:
		var room: float = t.size.x - 126.0
		if room < 60.0: return
		UiKit.fit_font(word, room, 34, 22)
		ArchiveKit.put(pic, 18.0, 33.0, 84.0, 84.0)
		ArchiveKit.put(word, 112.0, 28.0, room, 48.0)
		ArchiveKit.put(count, 112.0, 78.0, room, 40.0))
	tabs[id] = t
	return t


func _on_claim() -> void:
	var was: Dictionary = Harvest.purse()
	var from: Rect2 = Harvest.rect_of(claim_btn)
	for id: String in ArchiveBook.ids(SECTION): ArchiveBook.claim(SECTION, id)
	refresh()
	Harvest.play(self, from, was)
