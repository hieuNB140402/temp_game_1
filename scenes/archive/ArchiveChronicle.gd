class_name ArchiveChronicle
extends GearSheet
## The CHRONICLE of the ARCHIVE (data/archive.json `chronicle`): the tale of the Black Eclipse, a prologue and a passage for every stage of the three
## chapters. A passage opens when its stage is cleared; it opens on the newest one.

var _scroll: StoneScroll
var _newest: Control


func open_for(_section: String) -> void:
	_build_screen("CHRONICLE")
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.mouse_filter = Control.MOUSE_FILTER_PASS
	list.add_theme_constant_override("separation", 10)
	_scroll = StoneScroll.make(list)
	body.add_child(_scroll)
	var chapter: int = -1
	for v: Variant in ArchiveBook.cfg().get("chronicle", []) as Array:
		var part: Dictionary = v as Dictionary
		var stage: String = str(part.get("stage", ""))
		var ch: int = int(stage.get_slice("-", 0))   # 0: the prologue
		if ch != chapter:
			if chapter > 0: list.add_child(_gap())
			chapter = ch
			list.add_child(ArchiveArt.text(Loc.t("CHAPTER %d") % ch if ch > 0 else "PROLOGUE", 38, UiKit.EMBER, false))
		_part(list, part, stage)
	if _newest != null and not str(_newest.get_meta("stage", "")).is_empty(): _show_newest.call_deferred()


## "1-4" of a passage: its stage's name, or the prologue's own title.
static func title_of(part: Dictionary) -> String:
	var stage: String = str(part.get("stage", ""))
	if stage.is_empty(): return Loc.t(str(part.get("title", "")))
	var dm: Node = (Engine.get_main_loop() as SceneTree).root.get_node("DataManager")
	var data: Dictionary = dm.call("get_stage", int(stage.get_slice("-", 0)), int(stage.get_slice("-", 1))) as Dictionary
	return "%s  %s" % [stage, Loc.t(str(data.get("name", "")))]


func _part(list: VBoxContainer, part: Dictionary, stage: String) -> void:
	if not ArchiveBook.is_told(part):
		list.add_child(ArchiveArt.locked_line(Loc.t("CLEAR STAGE %s TO READ") % stage))
		return
	var head: Label = ArchiveArt.text(title_of(part), 34, UiKit.GOLD, false, true)
	head.set_meta("stage", stage)
	list.add_child(head)
	list.add_child(ArchiveArt.text(str(part.get("text", "")), 30, UiKit.CREAM, false, true))
	list.add_child(_gap())
	_newest = head


func _gap() -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(0.0, 14.0)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


func _show_newest() -> void:
	await get_tree().process_frame   # the wrapped lines get their height
	if is_instance_valid(_newest): _scroll.scroll_vertical = int(_newest.position.y)
