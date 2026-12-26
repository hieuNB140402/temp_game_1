class_name ArchiveChronicle
extends ArchivePage
## The CHRONICLE of the ARCHIVE (data/archive.json `chronicle`): the tale of the Black Eclipse. A picture of the place for the prologue and each chapter
## (ChapterStrip); a tap opens one, with its stages and under them, on old paper, the passage picked. A passage is told once its stage is cleared, and the
## page opens on the newest one.

const STAGES_A_ROW: int = 5

var strips: Array[ChapterStrip] = []   # 0: the prologue
var stage_btns: Array[ArchiveKit.Tap] = []
var chapter: int = -1

var _parts: Array[Array] = []          # the passages of each strip
var _picked: int = 0
var _scroll: StoneScroll
var _list: VBoxContainer
var _inside: VBoxContainer             # what the open strip shows under it
var _glide: Tween


func open_for(_section: String) -> void:
	_build_page("CHRONICLE")
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 14)
	_scroll = StoneScroll.make(_list)
	body.add_child(_scroll)
	_scroll.resized.connect(func() -> void:   # a long screen shows more of each picture
		for s: ChapterStrip in strips: s.custom_minimum_size.y = ChapterStrip.HIGH * clampf(_scroll.size.y / 1700.0, 1.0, 1.3))
	for v: Variant in ArchiveBook.cfg().get("chronicle", []) as Array:
		var ch: int = int(str((v as Dictionary).get("stage", "")).get_slice("-", 0))
		while _parts.size() <= ch: _parts.append([])
		_parts[ch].append(v)
	for ch: int in _parts.size():
		var s := ChapterStrip.new().setup(ch, _parts[ch])
		s.pressed.connect(open_chapter.bind(ch))
		_list.add_child(s)
		strips.append(s)
	_inside = VBoxContainer.new()
	_inside.name = "Inside"
	_inside.add_theme_constant_override("separation", 14)
	_list.add_child(_inside)
	var newest: int = 0
	for ch: int in _parts.size():
		if ArchiveBook.is_told(_parts[ch][0] as Dictionary): newest = ch
	open_chapter(newest)


## Opens a chapter on its newest passage, the one before it closes; its strip glides to the top.
func open_chapter(ch: int) -> void:
	if ch == chapter: return
	chapter = ch
	for i: int in strips.size(): strips[i].set_lit(i == ch)
	_list.move_child(_inside, _list.get_child_count() - 1)
	_list.move_child(_inside, strips[ch].get_index() + 1)
	var told: Array = _parts[ch].filter(func(p: Dictionary) -> bool: return ArchiveBook.is_told(p))
	read(maxi(0, _parts[ch].find(told.back())) if not told.is_empty() else 0)
	_to_top()


## Shows passage `index` of the open chapter.
func read(index: int) -> void:
	_picked = index
	for c: Node in _inside.get_children():
		_inside.remove_child(c)
		c.queue_free()
	stage_btns.clear()
	if chapter > 0: _inside.add_child(_stages())
	var part: Dictionary = _parts[chapter][index] as Dictionary
	var paper := ArchiveKit.Paper.new()
	paper.name = "Paper"
	var col := VBoxContainer.new()
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_theme_constant_override("separation", 12)
	paper.add_child(col)
	var head: Label = ArchiveKit.ink(title_of(part), 50)
	head.name = "PassageTitle"
	head.add_theme_font_override("font", UiTokens.title_font())
	head.add_theme_color_override("font_color", ArchiveKit.RED_INK)
	head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(head)
	col.add_child(ArchiveKit.ink(str(part.get("text", "")), 36))
	if str(part.get("stage", "")) == "%d-%d" % [Ending.LAST.x, Ending.LAST.y]: col.add_child(_ending_button())
	_inside.add_child(paper)


## "1-4" of a passage: its stage's name, or the prologue's own title.
static func title_of(part: Dictionary) -> String:
	var stage: String = str(part.get("stage", ""))
	if stage.is_empty(): return Loc.t(str(part.get("title", "")))
	var dm: Node = (Engine.get_main_loop() as SceneTree).root.get_node("DataManager")
	var data: Dictionary = dm.call("get_stage", int(stage.get_slice("-", 0)), int(stage.get_slice("-", 1))) as Dictionary
	return "%s  %s" % [stage, Loc.t(str(data.get("name", "")))]


## The ending again, with the hero he plays now.
func _ending_button() -> SlateButton:
	var b: SlateButton = SlateButton.new().setup("WATCH THE ENDING", "", "primary", 34)
	b.name = "EndingButton"
	b.custom_minimum_size = Vector2(0.0, 104.0)
	b.pressed.connect(func() -> void:
		if has_node("Ending"): return
		var hero: String = str((((get_node("/root/SaveManager").get("data") as Dictionary)["roster"]) as Dictionary).get("selectedHeroId", ""))
		Ending.play(self, hero))
	return b


func _stages() -> GridContainer:
	var grid := GridContainer.new()
	grid.columns = STAGES_A_ROW
	grid.add_theme_constant_override("h_separation", 14)
	grid.add_theme_constant_override("v_separation", 14)
	for i: int in _parts[chapter].size():
		var part: Dictionary = _parts[chapter][i] as Dictionary
		var told: bool = ArchiveBook.is_told(part)
		var b := ArchiveKit.Tap.new("a stage of the chronicle")
		b.name = "Stage_%s" % str(part["stage"])
		b.custom_minimum_size = Vector2(0.0, 108.0)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.set_lit(i == _picked)
		b.disabled = not told
		var word: Control = ArchiveKit.title(str(part["stage"]), 42, 0.0, true) if told else ArchiveKit.icon("lock")
		b.add_child(word)
		word.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 0 if told else 26)
		if not told: word.modulate = Color(1.0, 1.0, 1.0, 0.55)
		b.pressed.connect(read.bind(i))
		grid.add_child(b)
		stage_btns.append(b)
	return grid


func _to_top() -> void:
	await get_tree().process_frame   # the wrapped lines get their height
	if not is_inside_tree(): return
	if _glide != null: _glide.kill()
	_glide = create_tween()
	_glide.tween_property(_scroll, "scroll_vertical", int(strips[chapter].position.y), 0.2).set_trans(Tween.TRANS_SINE)
