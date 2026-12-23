class_name ArchiveFeats
extends GearSheet
## The ACHIEVEMENTS of the ARCHIVE: a row for each, with the tier it is on, how far it is and what that tier pays. One CLAIM takes every waiting reward.

const SECTION: String = "FEATS"

var claim_btn: SlateButton
var _list: VBoxContainer


func open_for(_section: String) -> void:
	_build_screen("ACHIEVEMENTS")
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.mouse_filter = Control.MOUSE_FILTER_PASS
	_list.add_theme_constant_override("separation", 12)
	body.add_child(StoneScroll.make(_list))
	claim_btn = _button("CLAIM", "play", 104.0, "gift")
	claim_btn.name = "ClaimBtn"
	claim_btn.pressed.connect(_on_claim)
	body.add_child(claim_btn)
	refresh()


func refresh() -> void:
	for c: Node in _list.get_children():
		_list.remove_child(c)
		c.queue_free()
	for id: String in ArchiveBook.ids(SECTION): _list.add_child(_row(id))
	var ready: bool = ArchiveBook.has_waiting(SECTION)
	claim_btn.disabled = not ready
	claim_btn.label.text = "CLAIM" if ready else "NO REWARD YET"


## The first tier not claimed yet; the last one once all are.
static func tier(id: String) -> int:
	var n: int = ArchiveBook.goals(SECTION, id).size()
	for i: int in range(n):
		if not ArchiveBook.is_claimed(id, i): return i
	return n - 1


func _row(id: String) -> PanelContainer:
	var f: Dictionary = ArchiveBook.feat(id)
	var i: int = tier(id)
	var goal: Dictionary = (f["goals"] as Array)[i] as Dictionary
	var claimed: bool = ArchiveBook.is_claimed(id, i)
	var ready: bool = not ArchiveBook.waiting(SECTION, id).is_empty()
	var p := PanelContainer.new()
	p.name = "Row_%s" % id
	p.mouse_filter = Control.MOUSE_FILTER_PASS
	p.custom_minimum_size = Vector2(0.0, 184.0)
	var box: ChamferBox = RankStyle.frame(Color("f2c44a") if ready else (Color("5fae5a") if claimed else RankStyle.NONE))
	box.content_margin_left = 20.0; box.content_margin_right = 20.0; box.content_margin_top = 14.0; box.content_margin_bottom = 16.0
	p.add_theme_stylebox_override("panel", box)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 20)
	p.add_child(hb)
	hb.add_child(ArchiveArt.icon(str(f.get("icon", "star")), 88.0))
	var mid := VBoxContainer.new()
	mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mid.alignment = BoxContainer.ALIGNMENT_CENTER
	mid.add_theme_constant_override("separation", 4)
	hb.add_child(mid)
	mid.add_child(ArchiveArt.text(str(f["title"]), 30, UiKit.GOLD, false, true))
	mid.add_child(ArchiveArt.text(Loc.t(str(f["text"])) % int(goal["need"]), 25, UiKit.CREAM, false, true))
	var have: int = ArchiveBook.progress(id, goal)
	var bar: ProgressBar = ShopStyle.pity_bar(int(goal["need"]), have, UiKit.GOLD)
	var room := MarginContainer.new()   # the bar's frame reaches a little outside it
	room.mouse_filter = Control.MOUSE_FILTER_PASS
	for side: Array in [["left", 8], ["right", 8], ["top", 9], ["bottom", 7]]: room.add_theme_constant_override("margin_" + str(side[0]), int(side[1]))
	room.add_child(bar)
	mid.add_child(room)
	mid.add_child(ArchiveArt.text("%s     %s / %s" % [Loc.t("TIER %d / %d") % [i + 1, (f["goals"] as Array).size()], UiKit.fmt_int(have), UiKit.fmt_int(int(goal["need"]))], 22, UiKit.CYAN, false))
	var pay := VBoxContainer.new()
	pay.custom_minimum_size = Vector2(150.0, 0.0)
	pay.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_child(pay)
	if claimed: pay.add_child(ArchiveArt.text("ALL DONE", 22, Color("9fe08a"), true, true))
	else: pay.add_child(ArchiveArt.reward(goal, false))
	return p


func _on_claim() -> void:
	for id: String in ArchiveBook.ids(SECTION): ArchiveBook.claim(SECTION, id)
	refresh()
