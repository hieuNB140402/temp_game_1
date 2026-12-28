extends SceneTree
## A red dot of Home leads to something, and goes out with it (PLAN Task 20.224), with real touches. SKILLS of every hero: lit > the skill screen marks exactly the skills that
## can be opened and has the first on show > all opened > no mark > BACK > dark on Home and on HERO. Then DAILY, QUESTS, the AFK chest, ARCHIVE and HERO the same way.
## PART=SKILLS|HERO|REST runs one part; HERO=<id> one hero of SKILLS; SHOT=<dir> saves pictures (then under Xvfb). Run with --fixed-fps 60.

const HEROES: Array[String] = ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]

var fails: int = 0
var home: MainHome
var sm: Node
var stm: Node


func chk(what: String, ok: bool) -> void:
	if not ok: fails += 1
	print(("ok   " if ok else "FAIL ") + what)


func wait(sec: float) -> void:
	for i: int in range(ceili(sec * 60.0)): await process_frame


func tap(c: Control) -> void:
	var at: Vector2 = c.get_global_rect().get_center()
	for down: bool in [true, false]:
		var e := InputEventScreenTouch.new()
		e.index = 0; e.pressed = down; e.position = root.get_final_transform() * at
		Input.parse_input_event(e); Input.flush_buffered_events()
		await wait(0.05)
	await wait(0.5)   # a page that has just opened takes no touch for 0.3 s


func shot(what: String) -> void:
	var dir: String = OS.get_environment("SHOT")
	if dir.is_empty(): return
	await RenderingServer.frame_post_draw
	root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, what])


func _initialize() -> void:
	await process_frame
	sm = root.get_node("SaveManager"); stm = root.get_node("SkillTreeManager")
	var part: String = OS.get_environment("PART")
	sm.set("save_path", "user://test_red_dots_%s.dat" % part)
	if part in ["", "SKILLS"]:
		for h: String in HEROES:
			if OS.get_environment("HERO") in ["", h]: await _skills(h)
		await _poor()
		await _trial()
	if part in ["", "HERO"]: await _hero()
	if part in ["", "REST"]: await _rest()
	print("test_red_dots: %s (%d failures)" % ["PASSED" if fails == 0 else "FAILED", fails])
	quit(0 if fails == 0 else 1)


func fresh(hero: String, gold: int, ember: int, more: Callable = Callable()) -> void:
	if home != null:
		home.queue_free(); await wait(0.05)
	sm.call("reset_save")
	var d: Dictionary = sm.get("data")
	d["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate()}
	d["currencies"]["gold"] = gold; d["currencies"]["hellEmber"] = ember
	d["roster"]["unlockedHeroes"] = HEROES.duplicate(); d["roster"]["selectedHeroId"] = hero
	if more.is_valid(): more.call(d)
	home = (load("res://scenes/home/MainHome.tscn") as PackedScene).instantiate() as MainHome
	root.add_child(home); current_scene = home
	await wait(0.6)


func dot(id: String) -> bool:
	return (home.home_view._skills_btn.dot if id == "SKILLS" else (home.home_view.tabs[id] as HomeTile).dot).visible


func page(kind: Variant) -> Control:
	for p: Node in home.popup_host.get_children():
		if is_instance_of(p, kind) and not p.is_queued_for_deletion(): return p as Control
	return null


func can(hero: String) -> Array[String]:
	var out: Array[String] = []
	for n: Dictionary in (stm.call("get_tree_def", hero) as Dictionary)["nodes"]:
		if bool((stm.call("can_unlock", hero, str(n["id"])) as Dictionary)["ok"]): out.append(str(n["id"]))
	return out


## The skills with a dot on their picture that a player sees whole.
func marked(p: SkillTreePopup) -> Array[String]:
	var out: Array[String] = []
	for id: String in p._node_btns:
		for d: Node in (p._node_btns[id] as Node).get_children():
			if d is RedDot and (d as Control).is_visible_in_tree(): out.append(id)
	return out


func whole(p: SkillTreePopup, id: String) -> bool:
	for d: Node in (p._node_btns[id] as Node).get_children():
		if d is RedDot: return p._tree_scroll.get_global_rect().grow(0.5).encloses((d as Control).get_global_rect())
	return false


func _skills(hero: String) -> void:
	await fresh(hero, 1500, 75)   # enough for some, not for all
	var waits: Array[String] = can(hero)
	chk("%s: %d skills can be opened, SKILLS is lit" % [hero, waits.size()], not waits.is_empty() and dot("SKILLS"))
	await shot(hero + "_1_home")
	await tap(home.home_view._skills_btn)
	var p: SkillTreePopup = page(SkillTreePopup) as SkillTreePopup
	chk("%s: the screen marks exactly those %s" % [hero, marked(p)], marked(p) == waits)
	chk("%s: the first of them is on show, its dot whole, its button live" % hero, p._sel == waits[0] and whole(p, waits[0]) and p._actions._unlock_btn.visible and not p._actions._unlock_btn.disabled)
	await shot(hero + "_2_inside")
	for i: int in range(12):
		var left: Array[String] = can(hero)
		if left.is_empty(): break
		p._show_node(left[0]); await wait(0.1)
		await tap(p._node_btns[left[0]] as Control)
		await tap(p._actions._unlock_btn)
		chk("%s: %s opened, the marks follow" % [hero, left[0]], not can(hero).has(left[0]) and marked(p) == can(hero))
	await shot(hero + "_3_done")
	await tap(p.find_child("BackBtn", true, false) as Control)
	chk("%s: nothing left to open, back on Home SKILLS is dark" % hero, page(SkillTreePopup) == null and can(hero).is_empty() and not dot("SKILLS"))
	await shot(hero + "_4_home")


## Nothing in the wallet: no dot, no mark, the first skill on show as before.
func _poor() -> void:
	await fresh(HEROES[0], 0, 0)
	chk("an empty wallet: SKILLS is dark", not dot("SKILLS"))
	await tap(home.home_view._skills_btn)
	var p: SkillTreePopup = page(SkillTreePopup) as SkillTreePopup
	chk("... and nothing is marked inside", marked(p).is_empty() and p._sel == str(((stm.call("get_tree_def", HEROES[0]) as Dictionary)["nodes"] as Array)[0]["id"]))


## A hero on trial: his SKILLS and STATS are shut on the HERO screen, so neither may light Home.
func _trial() -> void:
	await fresh("hero_valeria_veyr", 9000, 500, func(d: Dictionary) -> void:
		d["roster"]["unlockedHeroes"] = [HEROES[0]]
		d["roster"]["heroTrial"] = {"heroId": "hero_valeria_veyr", "expiresAt": int(sm.call("get_now_unix")) + 600}
		HeroLevels._all()["hero_valeria_veyr"] = {"xp": HeroLevels.xp_at(4), "spent": {}, "resets": 0, "gifts": []})
	chk("a hero on trial: SKILLS is dark", not dot("SKILLS"))
	await tap(home.home_view._skills_btn); home._open_skill_tree(); await wait(0.1)
	chk("... and shut: a tap opens nothing, nor does the way from a lost fight", home.home_view._skills_btn.disabled and page(SkillTreePopup) == null)
	chk("... and HERO is lit by gear or a Relic only", dot("HERO") == (not HeroWaits.free_slots().is_empty() or HeroWaits.relic()))
	(sm.get("data")["roster"]["unlockedHeroes"] as Array).append("hero_valeria_veyr"); home.call("_refresh_all"); await wait(0.1)
	await tap(home.home_view._skills_btn)
	chk("bought: SKILLS opens", page(SkillTreePopup) != null)


## The HERO screen: SKILLS there goes out with the last skill, and Home's HERO with it.
func _hero() -> void:
	var hero: String = HEROES[1]
	await fresh(hero, 1500, 75)
	var gear: bool = not HeroWaits.free_slots().is_empty() or HeroWaits.relic()
	chk("HERO is lit", dot("HERO"))
	await tap(home.home_view.tabs["HERO"] as Control)
	var stage: HeroStage = (home.hero_tab_host.get_child(0) as HeroGearTab)._stage
	chk("SKILLS on the HERO screen is lit", stage.skills_btn.dot.visible)
	await tap(stage.skills_btn)
	var p: SkillTreePopup = page(SkillTreePopup) as SkillTreePopup
	chk("the same marks inside", marked(p) == can(hero) and not can(hero).is_empty())
	while not can(hero).is_empty():
		p._show_node(can(hero)[0]); await wait(0.1)
		await tap(p._node_btns[can(hero)[0]] as Control)
		await tap(p._actions._unlock_btn)
	await tap(p.find_child("BackBtn", true, false) as Control)
	chk("all opened: SKILLS is dark there", not stage.skills_btn.dot.visible)
	home.switch_tab("HOME"); await wait(0.5)
	chk("... and on Home, HERO only for free gear or Relics", not dot("SKILLS") and dot("HERO") == gear)


## The other dots: each is lit, what it stands for is taken, it is dark again.
func _rest() -> void:
	await fresh(HEROES[0], 0, 0, func(d: Dictionary) -> void:
		d["afkRewards"]["lastClaimTimestamp"] = int(sm.call("get_now_unix")) - 11 * 3600
		for id: String in DailyTasks._today()["ids"] as Array: DailyTasks.note(id, 9999))
	var v: HomeStageView = home.home_view
	chk("DAILY is lit", v.daily_btn.dot.visible)
	await tap(v.daily_btn)
	(home._popups["daily"] as Node).call("_claim", false); Harvest.finish(); await wait(0.5)
	(home._popups["daily"] as Node).call("close"); await wait(0.5)
	chk("the day's gift taken: DAILY is dark", not v.daily_btn.dot.visible)
	chk("QUESTS is lit", v.quests_btn.dot.visible)
	await tap(v.quests_btn)
	for i: int in range(DailyTasks.chests().size()): (home._popups["quests"] as Node).call("_claim_chest", i); Harvest.finish(); await wait(0.1)
	(home._popups["quests"] as Control).visible = false; await wait(0.5)
	chk("the chests taken: QUESTS is dark", not v.quests_btn.dot.visible)
	chk("the AFK chest is lit", v._afk_tab.dot.visible)
	await tap(v._afk_tab)
	(home._popups["afk"] as Node).call("_on_claim"); Harvest.finish(); await wait(0.5)
	(home._popups["afk"] as Control).visible = false; await wait(0.5)
	chk("the chest emptied: AFK is dark", not v._afk_tab.dot.visible)
	ArchiveBook.note_met("enemy_malvok"); home._refresh_badges()
	chk("ARCHIVE is lit by an enemy just met", dot("ARCHIVE"))
	home.switch_tab("ARCHIVE"); home._open_archive("MONSTERS"); await wait(0.5)
	var shelf: ArchiveShelf = page(ArchiveShelf) as ArchiveShelf
	ArchiveBook.claim("MONSTERS", "enemy_malvok")
	for s: String in ["HEROES", "FEATS"]:
		for id: String in ArchiveBook.ids(s): ArchiveBook.claim(s, id)
	shelf.call("close"); await wait(0.5)
	home.switch_tab("HOME"); await wait(0.4)
	chk("all taken: ARCHIVE is dark", not dot("ARCHIVE"))
	HeroLevels._all()[HEROES[0]] = {"xp": HeroLevels.xp_at(3), "spent": {}, "resets": 0, "gifts": []}
	(sm.get("data")["currencies"] as Dictionary)["hellEmber"] = 0; home._refresh_badges()   # what was just claimed could open a skill
	chk("HERO is lit by two free points", dot("HERO"))
	HeroLevels.spend(HEROES[0], {"attack": 2})
	home.switch_tab("HERO"); await wait(0.4); home.switch_tab("HOME"); await wait(0.4)
	chk("points spent: HERO only for free gear or Relics", dot("HERO") == (not HeroWaits.free_slots().is_empty() or HeroWaits.relic()))
