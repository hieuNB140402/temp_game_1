extends SceneTree
## Headless tests for the ARCHIVE's second batch: the counts of a fight (BattleTally), achievements, records, the dictionary, and practice against every enemy.
##   godot --headless --fixed-fps 60 --path . -s tests/test_archive_more.gd        (prints ARCHIVE2TEST pass=N fail=M; DRILL=<enemy id,...> trains only those)
const ALDRIC: String = "hero_aldric_veyr"
const SECS: float = 40.0   # game seconds of practice per enemy
var ok: int = 0
var bad: int = 0
var sm: Node
var bus: Node


func chk(what: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", what)


func _initialize() -> void:
	await process_frame
	sm = root.get_node("SaveManager"); bus = root.get_node("EventBus")
	sm.save_path = "user://test_archive_more_%s.dat" % OS.get_environment("DRILL").md5_text().left(6)
	sm.reset_save()
	if OS.get_environment("DRILL").is_empty():
		_tally()
		_feats()
		_tales()
		await _screens()
	await _too_strong()
	await _drills()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("ARCHIVE2TEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _tally() -> void:
	var t := BattleTally.new()
	root.add_child(t)
	for r: String in ["PERFECT_PARRY", "PARRY", "PERFECT_DODGE", "DODGE"]: bus.emit_signal("defense_resolved", r, 0)
	bus.emit_signal("player_action_impact", "x", 432, false)
	bus.emit_signal("enemy_staggered", true); bus.emit_signal("enemy_staggered", false)
	bus.emit_signal("execution_landed", true); bus.emit_signal("execution_landed", false)
	t.finish(true, "ELITE")
	var want: Dictionary = {"parry": 2, "dodge": 2, "perfectParry": 1, "perfectDodge": 1, "bestHit": 432, "bestChain": 2, "stagger": 1, "execute": 1, "flawless": 1, "flawlessElite": 1}
	for k: String in want: chk("tally %s" % k, ArchiveBook.stat(k) == int(want[k]))
	bus.emit_signal("defense_resolved", "HIT", 5)
	bus.emit_signal("defense_resolved", "PERFECT_PARRY", 0)
	t.finish(false, "")
	chk("a hit breaks the run, a loss counts", ArchiveBook.stat("bestChain") == 2 and ArchiveBook.stat("losses") == 1 and ArchiveBook.stat("flawless") == 1)
	t.free()


func _feats() -> void:
	for id: String in ArchiveBook.ids("FEATS"):
		var last: int = 0
		for g: Variant in ArchiveBook.goals("FEATS", id):
			chk("%s: the tiers climb" % id, int((g as Dictionary)["need"]) > last)
			last = int((g as Dictionary)["need"])
	ArchiveBook.note_stats({"perfectParry": 300}, {})
	chk("two tiers wait", ArchiveBook.waiting("FEATS", "feat_perfectParry") == [0, 1] and ArchiveBook.has_waiting("FEATS"))
	var before: int = int(sm.data["currencies"]["gems"])
	var paid: Dictionary = ArchiveBook.claim("FEATS", "feat_perfectParry")
	chk("both are paid once", int(paid["gems"]) > 0 and int(sm.data["currencies"]["gems"]) - before == int(paid["gems"]) and ArchiveBook.waiting("FEATS", "feat_perfectParry").is_empty())
	chk("the row shows the third tier", ArchiveFeats.tier("feat_perfectParry") == 2)
	ArchiveBook.note_win("enemy_malvok", ALDRIC)
	chk("fights won come from every hero", ArchiveBook.progress("feat_wins", {"type": "wins", "need": 25}) == 1)


## The chronicle has a passage for every stage, in order; the Relics each have an origin; both open with the save.
func _tales() -> void:
	var told: Array = ArchiveBook.cfg()["chronicle"] as Array
	var want: Array[String] = [""]
	for st: Dictionary in root.get_node("DataManager").call("get_all_stages"): want.append("%d-%d" % [int(st["chapter"]), int(st["stage"])])
	chk("a prologue and a passage for each stage", told.map(func(p: Variant) -> String: return str((p as Dictionary).get("stage", ""))) == Array(want))
	chk("only the prologue on a new save", told.filter(func(p: Variant) -> bool: return ArchiveBook.is_told(p as Dictionary)).size() == 1)
	sm.data["progression"]["clearedStages"] = {"1:1": true, "1:2": true}
	chk("a cleared stage tells its passage", told.filter(func(p: Variant) -> bool: return ArchiveBook.is_told(p as Dictionary)).size() == 3)
	for id: String in ArchiveBook.ids("RELICS"): chk("%s has an origin" % id, not ArchiveBook.relic_story(id).is_empty())
	chk("no Relic yet", ArchiveBook.ids("RELICS").size() == 12 and ArchiveBook.open_count("RELICS") == 0)
	sm.data["relics"]["owned"] = {"rl_soul_mirror": 1}
	chk("a found Relic opens", ArchiveBook.is_open("RELICS", "rl_soul_mirror") and ArchiveBook.open_count("RELICS") == 1)


func _screens() -> void:
	var kinds: Array = []
	for g: Variant in ArchiveBook.cfg()["lexicon"] as Array:
		for e: Variant in (g as Dictionary)["entries"] as Array: kinds.append(str((e as Dictionary).get("kind", "")))
	for k: String in StatusBook.TEXTS: chk("the dictionary has %s" % k, kinds.has(k))
	var home: MainHome = (load("res://scenes/home/MainHome.tscn") as PackedScene).instantiate() as MainHome
	root.add_child(home)
	await process_frame
	home.switch_tab("ARCHIVE")
	for s: String in ["FEATS", "RECORDS", "LEXICON", "CHRONICLE", "RELICS", "PRACTICE"]:
		(home.archive_view.tiles[s] as Button).pressed.emit()
		await process_frame
		var top: GearSheet = home.popup_host.get_child(home.popup_host.get_child_count() - 1) as GearSheet
		chk("%s opens" % s, top != null and top.find_children("*", "Label", true, false).size() > 6)
		await _reads(s, top)
		if s == "PRACTICE":
			(top as ArchiveShelf).read("enemy_malvok")
			await process_frame
			chk("the drill lists Malvok's seven attacks", top.find_children("Attack*", "Button", true, false).size() == 7)
		top.close()
		await process_frame
	home.queue_free()
	await process_frame


## The reading pages do what they show: tabs and CLAIM, every record, chapters and stages, Relics, the dictionary.
func _reads(section: String, page: GearSheet) -> void:
	match section:
		"FEATS":
			var p: ArchiveFeats = page as ArchiveFeats
			var known: Array = (ArchiveBook.cfg()["featGroups"] as Array).map(func(g: Variant) -> String: return str((g as Dictionary)["id"]))
			for id: String in ArchiveBook.ids("FEATS"): chk("%s has a group" % id, known.has(str(ArchiveBook.feat(id).get("group", ""))))
			ArchiveBook.note_stats({"stagger": 12}, {})
			p.refresh()
			(p.tabs["BATTLE"] as Button).pressed.emit()
			await process_frame
			var rows: Array[Node] = p.find_children("Row_*", "FeatRow", true, false)
			chk("the tab lists its group, the reward first", rows.size() == ArchiveFeats.of_group("BATTLE").size() and rows[0].name == "Row_feat_stagger" and p.claim_btn.visible)
			p.claim_btn.pressed.emit()
			chk("CLAIM takes all and goes", not ArchiveBook.has_waiting("FEATS") and not p.claim_btn.visible and p.group == "BATTLE")
		"RECORDS":
			for g: Array in [ArchiveRecords.MODES, ArchiveRecords.FIGHTS, ArchiveRecords.COLLECTION]:
				for r: Array in g: chk("record %s is shown" % r[2], page.find_child("Record_%s" % r[2], true, false) != null)
			chk("three shares", page.find_children("Share_*", "Panel", true, false).size() == 3)
		"CHRONICLE":
			var p: ArchiveChronicle = page as ArchiveChronicle
			chk("it opens on the newest passage", p.chapter == 1 and (p.find_child("PassageTitle", true, false) as Label).text.begins_with("1-2"))
			chk("told stages can be read, the others are shut", not p.stage_btns[0].disabled and not p.stage_btns[1].disabled and p.stage_btns[2].disabled and p.strips[2].disabled and not p.strips[0].disabled)
			p.stage_btns[0].pressed.emit()
			chk("a stage shows its passage", (p.find_child("PassageTitle", true, false) as Label).text.begins_with("1-1"))
			p.strips[0].pressed.emit()
			chk("the prologue has no stages", p.chapter == 0 and p.stage_btns.is_empty())
		"RELICS":
			var p: ArchiveRelics = page as ArchiveRelics
			chk("it opens on a found Relic", p.picked == "rl_soul_mirror" and p._story.text == ArchiveBook.relic_story("rl_soul_mirror"))
			(p.cells["rl_flaying_hook"] as Button).pressed.emit()
			chk("a Relic not found has no name", p._name.text == "???")
		"LEXICON":
			var p: ArchiveLexicon = page as ArchiveLexicon
			for i: int in p.cells.size():
				p.pick(i)
				chk("entry %d fits its card" % i, p._text.get_minimum_size().y <= 190.0 and p._pic.texture != null)


## A hero far too strong parries everything and counters: the enemy goes down to 1 HP at most, stands whole again and comes back (2026-12-25: a counter that
## killed it ended the practice and broke the fight).
func _too_strong() -> void:
	var was: Variant = sm.data["roster"]["selectedHeroId"]
	for hero: String in ["hero_hellfire_samurai", "hero_aldric_veyr", "hero_althea_cineris", "hero_valeria_veyr"]:
		sm.data["roster"]["selectedHeroId"] = hero
		root.get_node("ExpeditionManager").call("start_practice", PracticeCoach.node("enemy_gargoyle", ""))
		var scene: Node = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate()
		root.add_child(scene)
		await process_frame
		var coach: PracticeCoach = scene.find_child("PracticeCoach", true, false) as PracticeCoach
		var fsm: BattleFSM = coach.fsm
		var seen: Dictionary = {"low": 999999, "counters": 0, "hits": 0}
		var watch: Callable = func(who: bool, hp: int, _m: int) -> void:
			if not who: seen["low"] = mini(int(seen["low"]), hp)
		var count: Callable = func() -> void: seen["counters"] = int(seen["counters"]) + 1
		root.get_node("EventBus").connect("unit_hp_changed", watch)
		root.get_node("EventBus").connect("counterattack_triggered", count)
		for f: int in range(4800):
			await process_frame
			fsm.player_stats["attack"] = 9999999
			if fsm.current_state in [BattleFSM.State.REVIVE_PROMPT, BattleFSM.State.BATTLE_DEFEAT, BattleFSM.State.BATTLE_VICTORY] or int(seen["counters"]) >= 4: break
			if fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
			var hits: Array = fsm.active_attack.get("hits", []) as Array
			if fsm.hit_index < hits.size() and fsm._state_elapsed_ms >= int((hits[fsm.hit_index] as Dictionary).get("impactTimeMs", 0)) - 20: fsm.submit_defense_tap("PARRY")
		chk("%s: a counter that would kill never ends the practice (%s, %d counters)" % [hero, BattleFSM.State.keys()[int(fsm.current_state)], int(seen["counters"])], int(seen["counters"]) >= 4)
		chk("%s: the enemy is never seen at 0 HP (%d)" % [hero, int(seen["low"])], int(seen["low"]) == 1)
		for f: int in range(700):
			if fsm.current_state == BattleFSM.State.PLAYER_DECISION: break
			await process_frame
		chk("%s: it stands whole again" % hero, fsm.current_state == BattleFSM.State.PLAYER_DECISION and fsm.enemy_hp == fsm.enemy_max_hp)
		root.get_node("EventBus").disconnect("unit_hp_changed", watch)
		root.get_node("EventBus").disconnect("counterattack_triggered", count)
		scene.queue_free()
		await process_frame
		await process_frame
	PracticeCoach.came_back()
	sm.data["roster"]["selectedHeroId"] = was


## Every enemy, every attack, a player who presses at random, some hits taken: the fight never ends and nothing is counted.
func _drills() -> void:
	var only: PackedStringArray = OS.get_environment("DRILL").split(",", false)
	var stats: String = JSON.stringify(sm.data["archive"]["stats"])
	for id: String in ArchiveBook.ids("MONSTERS"):
		if not only.is_empty() and not only.has(id): continue
		root.get_node("ExpeditionManager").call("start_practice", PracticeCoach.node(id, ""))
		var scene: Node = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate()
		root.add_child(scene)
		await process_frame
		var coach: PracticeCoach = scene.find_child("PracticeCoach", true, false) as PracticeCoach
		chk("%s: the coach is there" % id, coach != null)
		if coach == null: continue
		var fsm: BattleFSM = coach.fsm
		var hud: BattleHUD = coach._hud
		chk("%s: the dialogs open over the practice controls" % id, coach.get_index() < hud._pause.get_index() and coach.get_index() < hud.get_node("ModalOverlay").get_index() and coach.get_index() > hud.get_node("BottomPanel").get_index())
		var used: Dictionary = {}
		var over: bool = false
		var skills_seen: bool = false
		for f: int in range(int(SECS * 60.0)):
			await process_frame
			if f == 900: coach.toggle_slow()
			if fsm.current_state in [BattleFSM.State.REVIVE_PROMPT, BattleFSM.State.BATTLE_DEFEAT, BattleFSM.State.BATTLE_VICTORY]: over = true; break
			if hud.decision_box.visible or hud._turn_plate.visible: skills_seen = true
			if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE:
				used[str(fsm.active_attack.get("name", ""))] = true
				if f % 47 == 0: hud._submit_defense("PARRY" if randi() % 2 == 0 else "DODGE")
		chk("%s: never over (%s)" % [id, BattleFSM.State.keys()[int(fsm.current_state)]], not over)
		chk("%s: the skills never show" % id, not skills_seen)
		chk("%s: it kept attacking (%d defended, %d missed, %d attacks)" % [id, coach.counts[0] + coach.counts[1], coach.counts[3], used.size()], coach.counts[3] + coach.counts[0] + coach.counts[1] >= 8 and used.size() >= 2)
		chk("%s: slow motion holds" % id, Engine.time_scale <= PracticeCoach.SLOW_SPEED + 0.001)
		print("  ", id, " ", coach.counts, " ", used.keys())
		scene.queue_free()
		await process_frame
		await process_frame
		chk("%s: full speed after it" % id, is_equal_approx(Engine.time_scale, 1.0))
		chk("%s: Home will open the ARCHIVE" % id, PracticeCoach.came_back() and not PracticeCoach.came_back())
	chk("practice counts nothing", JSON.stringify(sm.data["archive"]["stats"]) == stats)
