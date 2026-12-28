extends SceneTree
## The gifts on the page of a hero and of an enemy in the ARCHIVE (PLAN Task 20.223), with real touches: a tap takes that one gift, once, and leaves the others;
## CLAIM ALL takes the rest. Run with --fixed-fps 60.

const ALDRIC: String = "hero_aldric_veyr"
const FOE: String = "enemy_malvok"

var fails: int = 0
var sm: Node
var home: MainHome
var shelf: ArchiveShelf
var page: ArchiveEntry


func chk(what: String, ok: bool) -> void:
	if not ok: fails += 1
	print(("ok   " if ok else "FAIL ") + what)


func wait(frames: int) -> void:
	for i: int in range(frames): await process_frame


func touch(i: int, at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i; e.pressed = down; e.position = root.get_final_transform() * at
	Input.parse_input_event(e); Input.flush_buffered_events()


func tap(at: Vector2, times: int = 1) -> void:
	for n: int in range(times):
		touch(0, at, true); await wait(2); touch(0, at, false); await wait(3)


func have() -> Vector2i: return Vector2i(int(sm.data["currencies"]["gold"]), int(sm.data["currencies"]["gems"]))
func pay(g: Dictionary) -> Vector2i: return Vector2i(int(g.get("gold", 0)), int(g.get("gems", 0)))
func dots() -> int: return page.find_children("*", "TextureRect", true, false).filter(func(n: Node) -> bool: return n is RedDot and (n as Control).is_visible_in_tree()).size()
func takes() -> Array[Node]: return page.find_children("Take_*", "Button", true, false)
func box(id: String) -> Control: return page.find_child(id, true, false) as Control


## What waits on the page: the name of its box -> what it pays.
func due() -> Dictionary:
	var out: Dictionary = {}
	for i: int in ArchiveBook.waiting(page.section, page.id): out["Goal%d" % i] = pay(ArchiveBook.goals(page.section, page.id)[i] as Dictionary)
	if page.section == "HEROES":
		for g: Variant in HeroLevels.gifts():
			if HeroLevels.is_ready(page.id, g as Dictionary): out["Gift_%d" % int((g as Dictionary)["level"])] = pay(g as Dictionary)
	return out


func _initialize() -> void:
	await process_frame
	sm = root.get_node("SaveManager")
	sm.set("save_path", "user://test_gift_tap.dat")
	sm.call("reset_save")
	sm.data["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate()}
	home = (load("res://scenes/home/MainHome.tscn") as PackedScene).instantiate() as MainHome
	root.add_child(home); current_scene = home
	home.switch_tab("ARCHIVE")
	await wait(30)
	await _page("HEROES", ALDRIC)
	await _page("MONSTERS", FOE)
	await _words()
	home.queue_free()
	await wait(3)
	print("test_gift_tap: %s (%d failures)" % ["PASSED" if fails == 0 else "FAILED", fails])
	quit(0 if fails == 0 else 1)


func _fill(section: String, id: String) -> void:
	var store: Dictionary = ArchiveBook._store()
	(store["claimed"] as Dictionary).erase(id)
	if section == "HEROES":
		(store["wins"] as Dictionary)[id] = 1284
		HeroLevels._all()[id] = {"xp": HeroLevels.xp_at(17) + 40, "spent": {}, "resets": 0, "gifts": []}
	else:
		ArchiveBook.note_met(id)
		(store["kills"] as Dictionary)[id] = 1032


func _open(section: String, id: String) -> void:
	home._open_archive(section)
	await wait(30)
	shelf = home.popup_host.get_child(home.popup_host.get_child_count() - 1) as ArchiveShelf
	shelf.read(id)
	await wait(30)
	page = shelf.get_child(shelf.get_child_count() - 1) as ArchiveEntry


func _page(section: String, id: String) -> void:
	_fill(section, id)
	await _open(section, id)
	var list: Dictionary = due()
	chk("%s: %d gifts wait, each a button with a dot (%d, %d)" % [section, list.size(), takes().size(), dots()], list.size() >= 3 and takes().size() == list.size() and dots() == list.size())
	var least: float = 1000.0
	for n: Node in takes(): least = minf(least, minf((n as Control).size.x, (n as Control).size.y))
	chk("... large enough for a finger (%d)" % roundi(least), least >= float(UiTokens.TOUCH))
	for a: Node in takes():
		for b: Node in takes():
			if a != b and (a as Control).get_global_rect().grow(-1.0).intersects((b as Control).get_global_rect().grow(-1.0)): chk("%s and %s lie over each other" % [a.name, b.name], false)
	if section == "HEROES":
		var was: Vector2i = have()
		await tap(box("Gift_30").get_global_rect().get_center())
		chk("a gift not reached yet does nothing", have() == was and due() == list)
	# one alone, one tapped quickly four times, one with two fingers on two gifts
	var names: Array = list.keys()
	var one: String = names[-1]
	await _one(one, list, func(at: Vector2) -> void: await tap(at))
	one = names[0]
	await _one(one, list, func(at: Vector2) -> void: await tap(at, 4))
	if section == "HEROES":
		var other: Vector2 = box(due().keys()[1]).get_global_rect().get_center()
		await _one(due().keys()[0], list, func(at: Vector2) -> void:
			touch(0, at, true); await wait(2); touch(1, other, true); await wait(2); touch(1, other, false); await wait(2); touch(0, at, false); await wait(3))
	Harvest.finish()
	# the paper on the shelf keeps its dot until the last one
	page.close()
	await wait(30)
	var cell: Node = shelf.find_child("Cell_" + id, true, false)
	chk("... his paper still has its dot", cell.has_node("Dot") and ArchiveBook.has_waiting(section))
	shelf.read(id)
	await wait(30)
	page = shelf.get_child(shelf.get_child_count() - 1) as ArchiveEntry
	var rest := Vector2i.ZERO
	for v: Vector2i in due().values(): rest += v
	var had: Vector2i = have()
	var n_left: int = due().size()
	await tap(page.claim_btn.get_global_rect().get_center(), 3)
	chk("CLAIM ALL takes the %d left, once: %s" % [n_left, rest], n_left > 0 and have() - had == rest and due().is_empty())
	chk("... nothing is lit, the button is dead", page.claim_btn.disabled and dots() == 0 and takes().is_empty())
	Harvest.finish()
	page.close()
	await wait(30)
	chk("... and the dot of the paper is gone", not shelf.find_child("Cell_" + id, true, false).has_node("Dot"))
	shelf.close()
	await wait(30)


func _one(id: String, all: Dictionary, how: Callable) -> void:
	var was: Vector2i = have()
	var before: Dictionary = due()
	var part: int = page.part
	await how.call(box(id).get_global_rect().get_center())
	chk("%s alone: %s" % [id, all[id]], have() - was == all[id])
	before.erase(id)
	chk("... the others wait on, lit, and the button is alive", due() == before and dots() == before.size() and takes().size() == before.size() and page.claim_btn.disabled == before.is_empty())
	chk("... it is not a button any more, the story stays", box("Take_" + id) == null and box(id) != null and page.part == part)
	await wait(10)


## CLAIM ALL fits its button in every language.
func _words() -> void:
	_fill("MONSTERS", FOE)
	for l: String in Loc.LANGS:
		Loc.set_language(l)
		await _open("MONSTERS", FOE)
		var lb: Label = page.claim_btn.label
		var w: float = lb.get_theme_font("font").get_string_size(lb.atr(lb.text), HORIZONTAL_ALIGNMENT_LEFT, -1, lb.get_theme_font_size("font_size")).x
		chk("%s: '%s' %d of %s" % [l, lb.atr(lb.text), roundi(w), page.claim_btn.get_global_rect()], w + 130.0 < page.claim_btn.size.x and page.get_global_rect().encloses(page.claim_btn.get_global_rect()))
		page.close(); shelf.close()
		await wait(30)
		home._open_archive("FEATS")
		await wait(30)
		var feats: ArchiveFeats = home.popup_host.get_child(home.popup_host.get_child_count() - 1) as ArchiveFeats
		lb = feats.claim_btn.label
		w = lb.get_theme_font("font").get_string_size(lb.atr(lb.text), HORIZONTAL_ALIGNMENT_LEFT, -1, lb.get_theme_font_size("font_size")).x
		chk("... and on the achievements, %d of %d" % [roundi(w), roundi(feats.claim_btn.size.x)], lb.text == "CLAIM ALL" and w + 130.0 < feats.claim_btn.size.x)
		feats.close()
		await wait(30)
