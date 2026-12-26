class_name HomeGuide
extends Control
## The tutorial on Home (TutorialFlow): wear the sword, look at the skills, press PLAY; only the lit place takes the finger. After it, one line the first
## time SHOP, QUESTS, the ARCHIVE and UPGRADE open; a tap puts it away. It looks at what is open and points, the screens know nothing of it.

const FIRST: Dictionary = {
	"SHOP": "Chests hold gear. Keys open them for free.",
	"QUESTS": "Finish daily tasks to open the three gifts. Milestones pay once.",
	"ARCHIVE": "Every foe you meet opens a page here. A red gem means a reward waits.",
	"UPGRADE": "Gold and Stones make a piece stronger, up to level 30.",
}

var veil: TutorialVeil
var line: TutorialLine
var skip_btn: SlateButton
var home: MainHome
var _look: String = ""


static func attach(main: MainHome) -> void:
	if not TutorialFlow.guides(): return
	var g := HomeGuide.new()
	g.name = "HomeGuide"
	g.home = main
	main.add_child(g)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	veil = TutorialVeil.new()
	add_child(veil)
	line = TutorialLine.new()
	add_child(line)
	skip_btn = SlateButton.new().setup("SKIP", "", "slate", 28)
	skip_btn.size = Vector2(190.0, 84.0)
	skip_btn.pressed.connect(func() -> void: TutorialFlow.skip(); _rest())
	add_child(skip_btn)
	veil.free = [skip_btn] as Array[Control]
	veil.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and (e as InputEventMouseButton).pressed and not _look.is_empty(): _look = ""; _rest())
	_rest()


func _rest() -> void:
	veil.close(); line.say("", 0.0, size.x)
	skip_btn.visible = false
	if not TutorialFlow.guides(): queue_free()


func _process(delta: float) -> void:
	veil.step(delta); line.step(delta)
	if not _look.is_empty(): return
	if TutorialFlow.ON_HOME.has(TutorialFlow.step()): _lesson()
	else: _first()


func _tab() -> HeroGearTab: return home.hero_tab_host.get_child(0) as HeroGearTab


func _popup(kind: Variant) -> Control:
	for p: Node in home.popup_host.get_children():
		if is_instance_of(p, kind) and not p.is_queued_for_deletion() and (p as Control).visible: return p as Control
	return null


## One place to press and the words for it. While it moves (a page fading in) the light goes with it.
func _point(at: Control, words: String, how_dark: float = 0.6) -> void:
	if at == null or not at.is_visible_in_tree(): veil.open([] as Array[Rect2], [] as Array[Rect2], 0.0); return     # nothing to press for a moment, and nothing else can be
	var r: Rect2 = at.get_global_rect()
	veil.open([r] as Array[Rect2], [] as Array[Rect2], how_dark)
	line.say(words, 0.0, size.x)
	var over: float = r.position.y - line.size.y - 96.0
	line.position.y = over if over > size.y * 0.3 or r.end.y + line.size.y + 220.0 > size.y else r.end.y + 44.0
	skip_btn.visible = how_dark > 0.0      # over an open page it would hide what is to be seen
	skip_btn.position = Vector2(size.x * 0.5 - 95.0, line.position.y - 100.0 if line.position.y < r.position.y else line.position.y + line.size.y + 16.0)


func _lesson() -> void:
	var at_home: bool = home._active_tab == "HOME"
	match TutorialFlow.step():
		"GEAR":
			var iid: String = str(TutorialFlow.book().get("sword", ""))
			if GearInfo.worn().has(iid) or (get_tree().root.get_node("InventoryManager").call("get_item_instance", iid) as Dictionary).is_empty(): TutorialFlow.to("SKILLS"); veil.close(); return
			var dlg: ItemDialog = _popup(ItemDialog) as ItemDialog
			if at_home: _point(home.home_view.tabs["HERO"] as Control, "One of the fallen left you his sword.")
			elif dlg != null: _point(dlg.equip_btn, "Whoever fights wears it.")
			else: _point(_cell(iid), "Here it is.")
		"SKILLS":
			if not at_home and _tab()._drawer.visible: _tab().put_bag_away()      # a tap on a piece of the strip pulls the bag out behind its dialog
			var tree: SkillTreePopup = _popup(SkillTreePopup) as SkillTreePopup
			if tree != null:
				set_meta(&"saw", true)
				_point(tree.find_child("BackBtn", true, false) as Control, "Hell Ember opens new skills. Gold raises their level.", 0.0)
			elif has_meta(&"saw"): TutorialFlow.to("PLAY"); veil.close()
			else: _point(home.home_view._skills_btn if at_home else _tab()._stage.skills_btn, "Your skills are here. More of them wait.")
		"PLAY":
			if at_home: _point(home.home_view._play, "The gate is waiting.")
			else: _point(_tab().find_child("BackBtn", true, false) as Control, "Now, to the gate.")


func _cell(iid: String) -> Control:
	for c: GearCell in _tab()._strip._cells:
		if c.visible and c.instance_id == iid:
			_tab()._scroll.ensure_control_visible(c)
			return c
	return null


func _first() -> void:
	var now: String = home._active_tab
	var quests: Control = home._popups.get("quests") as Control
	if quests != null and quests.visible: now = "QUESTS"
	elif _popup(UpgradeScreen) != null: now = "UPGRADE"
	if not FIRST.has(now) or not TutorialFlow.fresh(now): return
	_look = now
	TutorialFlow.saw(now)
	veil.open([] as Array[Rect2], [] as Array[Rect2], 0.5)
	line.say(str(FIRST[now]), size.y * 0.44, size.x)
