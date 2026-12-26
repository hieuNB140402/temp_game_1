extends SceneTree
## Headless tests for the ARCHIVE tab (data/archive.json, ArchiveBook, scenes/archive/): the data, meeting and beating enemies, milestones, claiming once,
## an old save, the screens and their red dots.
##   godot --headless --path . -s tests/test_archive.gd        (prints ARCHIVETEST pass=N fail=M)
const ALDRIC: String = "hero_aldric_veyr"
var ok: int = 0
var bad: int = 0
var sm: Node


## The red dots that are lit on a page.
func _dots(page: Node) -> Array[Node]: return page.find_children("Dot", "TextureRect", true, false).filter(func(d: Node) -> bool: return (d as Control).visible)


func chk(what: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", what)


func _initialize() -> void:
	await process_frame
	sm = root.get_node("SaveManager")
	sm.save_path = "user://test_archive.dat"
	sm.reset_save()
	_data()
	_book()
	_battle()
	await _screens()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("ARCHIVETEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func gold() -> int: return int((sm.data["currencies"] as Dictionary)["gold"])
func gems() -> int: return int((sm.data["currencies"] as Dictionary)["gems"])


func _data() -> void:
	var all: Array = (JSON.parse_string(FileAccess.get_file_as_string("res://data/enemies.json")) as Dictionary)["enemies"] as Array
	chk("eight sections", (ArchiveBook.cfg()["sections"] as Array).size() == 8)
	for e: Variant in all: chk("%s has a page" % (e as Dictionary)["id"], ArchiveBook.ids("MONSTERS").has(str((e as Dictionary)["id"])))
	for section: String in ["MONSTERS", "HEROES"]:
		for id: String in ArchiveBook.ids(section):
			chk("%s exists" % id, not ArchiveBook.unit(section, id).is_empty())
			chk("%s: a story part for every milestone" % id, ArchiveBook.parts(section, id).size() == ArchiveBook.goals(section, id).size())
			chk("%s has a portrait" % id, ArchiveArt.portrait_tex(section, id) != UiKit.icon("skull"))
			for p: Variant in ArchiveBook.parts(section, id):
				for k: String in ["title", "text"]:
					var t: String = str((p as Dictionary)[k])
					chk("%s: %s in plain letters" % [id, k], not t.is_empty() and not t.contains("'"))


func _book() -> void:
	chk("nothing met on a new save", ArchiveBook.open_count("MONSTERS") == 0)
	chk("the free hero waits with his first reward", ArchiveBook.waiting("HEROES", ALDRIC) == [0] and ArchiveBook.has_waiting())
	ArchiveBook.note_met("trap_gauntlet")
	chk("a vault trap is no monster", not ArchiveBook.is_met("trap_gauntlet"))
	ArchiveBook.note_met("enemy_gargoyle")
	chk("met opens the page", ArchiveBook.is_open("MONSTERS", "enemy_gargoyle") and ArchiveBook.waiting("MONSTERS", "enemy_gargoyle") == [0])
	var list: Array = ArchiveBook.goals("MONSTERS", "enemy_gargoyle")
	for i: int in range(int(list[1]["need"])): ArchiveBook.note_win("enemy_gargoyle", ALDRIC)
	chk("kills reach the second milestone", ArchiveBook.waiting("MONSTERS", "enemy_gargoyle") == [0, 1])
	chk("the hero counts the same wins", ArchiveBook.wins(ALDRIC) == int(list[1]["need"]))
	var g: int = gold()
	var d: int = gems()
	var paid: Dictionary = ArchiveBook.claim("MONSTERS", "enemy_gargoyle")
	chk("claim pays both milestones", gold() - g == int(list[0]["gold"]) + int(list[1]["gold"]) and gems() - d == int(list[0]["gems"]) + int(list[1]["gems"]) and int(paid["gold"]) == gold() - g)
	g = gold()
	ArchiveBook.claim("MONSTERS", "enemy_gargoyle")
	chk("a second claim pays nothing", gold() == g)
	chk("an unmet enemy pays nothing", int(ArchiveBook.claim("MONSTERS", "enemy_vaelor")["gold"]) == 0)
	sm.save_game()
	sm.load_game()
	chk("claims survive the save file", ArchiveBook.is_claimed("enemy_gargoyle", 1) and not ArchiveBook.is_claimed("enemy_gargoyle", 2))
	(sm.data as Dictionary).erase("archive")
	chk("a save from before the ARCHIVE works", ArchiveBook.kills("enemy_gargoyle") == 0 and ArchiveBook.has_waiting())


## A real run reports through the overlay's launch and the manager's clear.
func _battle() -> void:
	sm.reset_save()
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 1)
	var id: String = str((em.call("get_current_node") as Dictionary).get("enemyId", ""))
	em.call("record_battle_clear", 500, 5)
	chk("a cleared battle counts for the enemy and the hero", ArchiveBook.kills(id) == 1 and ArchiveBook.wins(ALDRIC) == 1)


## The papers of the heroes: a large count beside its picture, the gem as long as something waits, the lit gifts on his page.
func _heroes(home: MainHome) -> void:
	var won: int = ArchiveBook.wins(ALDRIC)
	(ArchiveBook._store()["wins"] as Dictionary)[ALDRIC] = 123456
	HeroLevels._all()[ALDRIC] = {"xp": HeroLevels.xp_at(16), "spent": {}, "resets": 0, "gifts": [5]}
	home._open_archive("HEROES")
	await process_frame
	await process_frame
	var shelf: ArchiveShelf = home.popup_host.get_child(home.popup_host.get_child_count() - 1) as ArchiveShelf
	var cell: Control = shelf.find_child("Cell_" + ALDRIC, true, false) as Control
	var tally: Control = cell.get_node("Tally") as Control
	var icon: Rect2 = (tally.find_child("Icon", true, false) as Control).get_global_rect()
	var count: Rect2 = (tally.find_child("Count", true, false) as Control).get_global_rect()
	chk("a large count lies beside its picture, both on the plate inside the paper", not icon.intersects(count) and tally.get_global_rect().encloses(icon) and tally.get_global_rect().encloses(count) and cell.get_global_rect().encloses(tally.get_global_rect()))
	chk("the red dot of a hero who waits is seen", (cell.get_node("Dot") as Control).is_visible_in_tree())
	chk("... on the corner of his paper, not cut by the scroll", (cell.get_node("Dot") as Control).get_global_rect().has_point(cell.get_global_rect().position + Vector2(cell.size.x, 0.0)) and (shelf.find_child("ShelfScroll", true, false) as Control).get_global_rect().encloses((cell.get_node("Dot") as Control).get_global_rect()))
	shelf.read(ALDRIC)
	await process_frame
	await process_frame
	var page: ArchiveEntry = shelf.get_child(shelf.get_child_count() - 1) as ArchiveEntry
	chk("a light behind every milestone and gift that waits (levels 10 and 15)", page.find_children("*", "WarmLight", true, false).size() == ArchiveBook.waiting("HEROES", ALDRIC).size() + 2)
	chk("... and a red dot on its corner", _dots(page).size() == ArchiveBook.waiting("HEROES", ALDRIC).size() + 2)
	page.claim_btn.pressed.emit()
	await process_frame
	chk("... and none once they are taken", page.find_children("*", "WarmLight", true, false).is_empty() and _dots(page).is_empty() and page.claim_btn.disabled)
	(ArchiveBook._store()["wins"] as Dictionary)[ALDRIC] = won   # so many wins would open achievements too
	page.close()
	await process_frame
	await process_frame
	chk("no dot on his paper after that", not shelf.find_child("Cell_" + ALDRIC, true, false).has_node("Dot"))
	shelf.close()
	await process_frame


func _screens() -> void:
	sm.reset_save()
	for i: int in range(12): ArchiveBook.note_win("enemy_malvok", ALDRIC)
	var home: MainHome = (load("res://scenes/home/MainHome.tscn") as PackedScene).instantiate() as MainHome
	root.add_child(home)
	await process_frame
	home.switch_tab("ARCHIVE")
	await process_frame
	var tab: ArchiveTab = home.archive_view
	chk("the tab shows", tab.visible and (home.home_view.tabs["ARCHIVE"] as HomeTile).dot.visible)
	chk("eight cards, all open", tab.tiles.size() == 8 and tab.tiles.values().all(func(t: ModeTile) -> bool: return t.can_start and not t.disabled))
	chk("every section has a poster of its own", (ArchiveBook.cfg()["sections"] as Array).all(func(s: Dictionary) -> bool: return tab.tiles.has(s["id"]) and ModePoster.ARCHIVE_CELLS.has(s["id"])))
	chk("the count and the gem of a reward", (tab.tiles["MONSTERS"] as ModeTile).marks() == ["1/%d" % ArchiveBook.ids("MONSTERS").size()] and (tab.tiles["MONSTERS"] as ModeTile).gem.visible and not (tab.tiles["RELICS"] as ModeTile).gem.visible)
	chk("... the fights won, and nothing on PRACTICE", (tab.tiles["RECORDS"] as ModeTile).marks() == ["12"] and (tab.tiles["PRACTICE"] as ModeTile).marks().is_empty())
	(tab.tiles["MONSTERS"] as Button).pressed.emit()
	await process_frame
	var shelf: ArchiveShelf = home.popup_host.get_child(home.popup_host.get_child_count() - 1) as ArchiveShelf
	chk("BACK beside the title, no X", shelf.find_child("BackBtn", true, false) != null and shelf.find_child("CloseBtn", true, false) == null)
	chk("a dot on the paper that waits", shelf.find_child("Cell_enemy_malvok", true, false).has_node("Dot") and (shelf.find_child("Cell_enemy_malvok", true, false).get_node("Dot") as Control).is_visible_in_tree() and not shelf.find_child("Cell_enemy_gargoyle", true, false).has_node("Dot"))
	chk("an unmet enemy is shut", (shelf.find_child("Cell_enemy_vaelor", true, false) as Button).disabled)
	(shelf.find_child("Cell_enemy_malvok", true, false) as Button).pressed.emit()
	await process_frame
	var page: ArchiveEntry = shelf.get_child(shelf.get_child_count() - 1) as ArchiveEntry
	chk("the page can be claimed", not page.claim_btn.disabled)
	chk("the first part is told, the third is shut", page.find_child("Passage", true, false) != null and page.find_children("Part*", "Button", true, false).size() == ArchiveBook.parts("MONSTERS", "enemy_malvok").size())
	page._read_part(2)
	chk("... until its milestone", page.part == 2 and page.find_child("Passage", true, false) == null)
	var due: int = ArchiveBook.waiting("MONSTERS", "enemy_malvok").size()
	chk("a light and a red dot on every milestone of an enemy that waits (%d)" % due, due > 0 and page.find_children("*", "WarmLight", true, false).size() == due and _dots(page).size() == due)
	page.claim_btn.pressed.emit()
	await process_frame
	chk("... and none once they are taken", page.find_children("*", "WarmLight", true, false).is_empty() and _dots(page).is_empty())
	chk("claimed: the button is dead", page.claim_btn.disabled and ArchiveBook.waiting("MONSTERS", "enemy_malvok").is_empty())
	shelf.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	chk("the phone Back leaves the page on top first", not shelf.is_queued_for_deletion())
	page.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	chk("... which closes", page.is_queued_for_deletion() and not shelf.is_queued_for_deletion())
	await process_frame
	await process_frame
	chk("no gem is left on the enemy's paper, nor on the poster of the MONSTERS", not shelf.find_child("Cell_enemy_malvok", true, false).has_node("Dot") and not ArchiveBook.has_waiting("MONSTERS"))
	await _heroes(home)
	for section: String in ["HEROES"]:
		for id: String in ArchiveBook.ids(section): ArchiveBook.claim(section, id)
	shelf.close()
	await create_timer(0.5).timeout
	chk("no dot is left", not (home.home_view.tabs["ARCHIVE"] as HomeTile).dot.visible)
	home.queue_free()
	await process_frame
