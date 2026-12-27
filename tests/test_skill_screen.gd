extends SceneTree
## The skill screen: no text is cut, for every skill of every hero, open and closed (run it with BLADE_LANG=vi too), and the three scrolls move by touch.
##   godot --headless --path . -s tests/test_skill_screen.gd        (prints SKILLSCREENTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func _initialize() -> void:
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	var stm: Node = root.get_node("SkillTreeManager")
	sm.set("save_path", "user://test_skill_screen.dat")
	root.size = Vector2i(1080, 1920)
	Input.emulate_touch_from_mouse = true   # a mouse counts as a finger, as on the phone
	for hid: String in ["hero_hellfire_samurai", "hero_aldric_veyr", "hero_althea_cineris", "hero_valeria_veyr"]:
		sm.call("reset_save"); Loc.apply_env()
		for open: bool in [false, true]:
			var nodes: Array = (stm.call("get_tree_def", hid) as Dictionary)["nodes"]
			if open:
				sm.get("data")["currencies"]["gold"] = 999999; sm.get("data")["currencies"]["hellEmber"] = 9999
				for i: int in range(4):
					for n: Dictionary in nodes: stm.call("unlock", hid, str(n["id"]))
			var pop := SkillTreePopup.new()
			root.add_child(pop); pop.open_for(hid)
			for i: int in range(5): await process_frame
			_texts(pop, "%s %s" % [hid, "open" if open else "new"])
			if not open: _title(pop, hid)
			for n: Dictionary in nodes:
				pop.call("_on_pick", str(n["id"]))
				for i: int in range(3): await process_frame
				_texts(pop.get("_detail") as Node, "%s detail" % n["id"])
			if not open:
				await _drags(pop, hid)
				await _loadout(pop, hid)
				await _passive(pop, hid)
			pop.queue_free()
			await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_skill_screen.dat"))
	print("SKILLSCREENTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


## Every label shows all its text: one line fits the width, wrapped text the height; inside a scroll the height is free.
func _texts(scope: Node, where: String) -> void:
	for l: Label in scope.find_children("*", "Label", true, false):
		if not l.is_visible_in_tree() or l.text.strip_edges().is_empty(): continue
		var f: Font = l.get_theme_font("font")
		var fs: int = l.get_theme_font_size("font_size")
		var txt: String = l.atr(l.text)
		if l.autowrap_mode == TextServer.AUTOWRAP_OFF:
			chk("%s: '%s' fits its width" % [where, txt], f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x <= l.size.x + 1.0)
			chk("%s: '%s' stays on the screen" % [where, txt], l.get_global_rect().end.x <= 1080.0)
			continue
		if l.get_parent() is StoneScroll: continue
		var h: float = float(l.get_line_count()) * f.get_height(fs) + float(l.get_line_count() - 1) * float(l.get_theme_constant("line_spacing"))
		chk("%s: '%s' fits its height" % [where, txt], h <= l.size.y + 1.0 and l.get_line_count() <= 2)
		for w: String in txt.split(" "): chk("%s: '%s' no broken word" % [where, w], f.get_string_size(w, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x <= l.size.x)


## The ribbon carries the name of the hero whose tree this is, and that name stands nowhere else on the screen.
func _title(pop: Control, hid: String) -> void:
	var who: String = Loc.up(str((root.get_node("DataManager").call("get_hero", hid) as Dictionary)["name"]))   # in the language of the game
	var l: Label = pop.find_child("HeroName", true, false) as Label
	chk("%s: the title is the name of the hero" % hid, l != null and l.text == who)
	chk("%s: the name stands once" % hid, pop.find_children("*", "Label", true, false).filter(func(x: Label) -> bool: return x.is_visible_in_tree() and x.atr(x.text).to_upper() == who).size() == 1)
	var back: Rect2 = (pop.find_child("BackBtn", true, false) as Control).get_global_rect()
	chk("%s: the ribbon stays clear of BACK" % hid, l.get_global_rect().position.x - 60.0 >= back.end.x)


func _drags(pop: Control, hid: String) -> void:
	var over: int = 0
	for s: StoneScroll in pop.find_children("*", "ScrollContainer", true, false):
		var bar: VScrollBar = s.get_v_scroll_bar()
		var more: bool = bar.max_value > bar.page + 1.0
		chk("%s: the bar shows only when there is more" % hid, bar.visible == more)
		if not more: continue
		over += 1
		var sel: String = str(pop.get("_sel"))
		s.scroll_vertical = 0
		var at: Vector2 = s.get_global_rect().get_center()
		await _finger(at, true); 
		for i: int in range(6):
			var m := InputEventMouseMotion.new()
			m.position = at - Vector2(0.0, 12.0 * float(i + 1)); m.global_position = m.position
			m.relative = Vector2(0.0, -12.0); m.button_mask = MOUSE_BUTTON_MASK_LEFT
			root.push_input(m, true); await process_frame
		await _finger(at - Vector2(0.0, 72.0), false)
		chk("%s: a drag scrolls (%s)" % [hid, s.get_parent().get_class()], s.scroll_vertical > 0)
		chk("%s: a drag picks no skill" % hid, str(pop.get("_sel")) == sel)
		s.scroll_vertical = 99999
		await process_frame
		var c: Control = s.get_child(0) as Control
		chk("%s: the end can be reached" % hid, c.get_global_rect().end.y <= s.get_global_rect().end.y + 1.0)
	for c: Control in (pop.get("_node_btns") as Dictionary).values(): chk("%s: every picture has one size" % hid, c.size == SkillTreePopup.CARD)
	print("%s: %d areas scroll" % [hid, over])


## PASSIVE opens what the hero is by nature; its texts carry the numbers the fight uses.
func _passive(pop: Control, hid: String) -> void:
	var hero: Dictionary = root.get_node("DataManager").call("get_hero", hid)
	(pop.find_child("PassiveBar", true, false) as Button).pressed.emit()
	for i: int in 4: await process_frame
	var d: Node = pop.get_node_or_null("PassiveDialog")
	chk("%s: PASSIVE opens its dialog" % hid, d != null)
	if d == null: return
	_texts(d, "%s passive" % hid)
	d.call("close"); await process_frame
	var c: Dictionary = hero["mechanicConfig"]
	var pct: Callable = func(v: float) -> String: return "%d%%" % roundi(v * 100.0)
	var want: Dictionary = {}
	match hid:
		"hero_aldric_veyr": want = {"armor_break": [pct.call(c["armorBreakTaken"])], "bleed": [pct.call(c["bleedPctAtk"]), "%d turns" % int(c["bleedTurns"]), "Up to %d" % int(c["bleedMax"])], "weaken": [pct.call(c["weakDealt"])], "counter": [pct.call(c["counterMult"])]}
		"hero_hellfire_samurai":
			var s: Dictionary = c["stances"]
			want = {"karma_fire": ["Up to %d" % int(c["maxStacks"]), pct.call(c["burnPctAtk"])], "ash": ["%d more AP" % int(s["ASH"]["parryApBonus"])], "inferno": [pct.call(float(s["INFERNO"]["dealt"]) - 1.0), pct.call(float(s["INFERNO"]["taken"]) - 1.0), "%d more Karma" % int(s["INFERNO"]["engrave"])], "purgatory": [pct.call(1.0 - float(s["PURGATORY"]["taken"]))]}
		"hero_althea_cineris": want = {"moonwick": ["Up to %d" % int(c["moonwickMax"]), pct.call(c["moonwickDmg"])], "hexburn": ["Up to %d" % int(c["hexMax"]), pct.call(c["hexPctAtk"])], "enfeeble": [pct.call(c["enfeebleCut"])], "fracture": [pct.call(c["fractureTaken"])], "spellmirror": ["next %d hits" % int(c["mirrorMax"])]}
		"hero_valeria_veyr": want = {"crimson_mark": ["Up to %d" % int(c["markMax"]), pct.call(c["markPctAtk"])], "parry_up": ["adds %d Crimson" % int(c["parryMarks"]), "%d Break" % int(c["parryBreak"])], "corrupted": [pct.call(c["dark"]["dealt"]), pct.call(c["dark"]["taken"])]}
	for p: Dictionary in hero["passive"]:
		for part: String in want.get(str(p["kind"]), []): chk("%s: %s says %s" % [hid, p["name"], part], str(p["text"]).contains(part))
		want.erase(str(p["kind"]))
	chk("%s: every number of the mechanic is told" % hid, want.is_empty())


## A tap on a skill of the loadout shows it and leaves it in; EQUIP / UNEQUIP and an empty slot change it.
func _loadout(pop: Control, hid: String) -> void:
	var stm: Node = root.get_node("SkillTreeManager")
	var row: HBoxContainer = pop.get("_loadout_row")
	var had: Array = (stm.call("get_loadout", hid) as Array).duplicate()
	(row.get_child(1) as Button).pressed.emit()
	await process_frame; await process_frame
	chk("%s: a tap in the loadout shows the skill" % hid, str(pop.call("_picked_skill")) == str(had[1]) and stm.call("get_loadout", hid) == had)
	(pop.find_child("EquipBtn", true, false) as Button).pressed.emit()
	await process_frame; await process_frame
	chk("%s: UNEQUIP takes it out" % hid, not (stm.call("get_loadout", hid) as Array).has(had[1]))
	(row.get_child(5) as Button).pressed.emit()
	await process_frame; await process_frame
	for n: Dictionary in (stm.call("get_tree_def", hid) as Dictionary)["nodes"]:
		if str(n["skillId"]) == str(had[1]): ((pop.get("_node_btns") as Dictionary)[str(n["id"])] as Button).pressed.emit()
	await process_frame; await process_frame
	chk("%s: an empty slot, then a skill: it goes in" % hid, (stm.call("get_loadout", hid) as Array).has(had[1]) and not bool(pop.get("_calling")))


func _finger(at: Vector2, down: bool) -> void:
	var b := InputEventMouseButton.new()
	b.button_index = MOUSE_BUTTON_LEFT; b.pressed = down; b.position = at; b.global_position = at
	b.button_mask = MOUSE_BUTTON_MASK_LEFT if down else 0
	root.push_input(b, true)
	await process_frame
