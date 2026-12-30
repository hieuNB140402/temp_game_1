extends SceneTree
## Shared base of the Phase 4A button captures (buttons_screens_a.gd ... _g.gd). One capture script = a list of groups; a group is a
## function `g_<name>` that builds a fixed mid-game state, opens screens and saves 1080 x 1920 PNGs named <NN>_<screen>.png (the numbers
## are fixed per screen so a later run lines up with an earlier one, and the contact sheet pairs files by name).
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/buttons_screens_a.gd -- <out dir> [group ...]
## Run unchanged on the "before" copy and on the work copy. Only the public surface of the game is used (scene paths, node names, public
## methods and a few well known private members); a missing piece prints "MISSING ..." and the capture goes on.
##
## RICH=1: every resource at 88.8M, as wide as an amount reads; WIDE lines name a chip that runs out of its frame.
## The mid-game save (`rich_save`): gold 12,000, gems 900, 3 keys and 1 golden key, 20 stones, 60 Hell Ember; stages 1-1..1-10 and 2-1
## cleared (the next one is 2-2), stage 1-5 chosen, Aldric active, the Samurai (2,400 Gems) still locked; 14 pieces of gear of every rank
## (three Worn Iron Katanas and three Ashen Haoris to merge), 4 worn; 3 Relics (Abyss best floor 12: two slots open, the third closed);
## a Daily gift and quests to claim, 5 hours of AFK gold waiting; the S chest's pity at 17; the weekly ad bonus with one tier taken.

const OUT_W: int = 1080
const OUT_H: int = 1920

var out: String = ""
var only: PackedStringArray = []
var sm: Node
var im: Node
var dm: Node
var em: Node
var bus: Node
var mon: Node
var written: Array[String] = []
var ids: Dictionary = {}   # the gear of the rich save: key -> instance id
var _live: Array[Node] = []


## The temp save's name: one per script, so two scripts never share a file.
func _tag() -> String:
	return "x"


## The groups of the script, in order (each is a function `g_<name>`).
func _groups() -> Array[String]:
	return []


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	if args.is_empty():
		push_error("usage: -- <out dir> [group ...]")
		quit(1)
		return
	out = args[0]
	only = args.slice(1)
	DirAccess.make_dir_recursive_absolute(out)
	await _wait(2)
	sm = root.get_node("SaveManager"); im = root.get_node("InventoryManager"); dm = root.get_node("DataManager")
	em = root.get_node("ExpeditionManager"); bus = root.get_node("EventBus"); mon = root.get_node("MonetizationManager")
	sm.save_path = "user://buttons_screens_%s.dat" % _tag()
	Loc.apply_env()   # BLADE_LANG=vi: every shot is taken in Vietnamese and the untranslated texts are listed (LOCMISS)
	for g: String in _groups():
		if not only.is_empty() and not only.has(g): continue
		print("GROUP ", g, "  t=", Time.get_ticks_msec() / 1000)
		await call("g_" + g)
		await _clean()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("DONE ", written.size(), " files")
	quit()


func _wait(n: int) -> void:
	for i: int in range(n): await process_frame


## One PNG: <out>/<NN>_<name>.png at 1080 x 1920 (the window is that size; a smaller one is scaled up and the run says so).
func _cut_audit(shot_name: String) -> void:
	for l: Label in root.find_children("*", "Label", true, false):
		if not l.is_visible_in_tree() or l.text.strip_edges().is_empty(): continue
		var f: Font = l.get_theme_font("font")
		var fs: int = l.get_theme_font_size("font_size")
		var t: String = l.atr(l.text)
		if l.uppercase: t = t.to_upper()
		var why: String = ""
		if l.autowrap_mode == TextServer.AUTOWRAP_OFF:
			var w: float = f.get_multiline_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
			if w > l.size.x + 1.0: why = "width %d > %d" % [w, l.size.x]
		else:
			var n: int = l.get_line_count()
			var h: float = n * f.get_height(fs) + (n - 1) * l.get_theme_constant("line_spacing")
			if l.max_lines_visible > 0 and n > l.max_lines_visible: why = "%d lines, %d shown" % [n, l.max_lines_visible]
			elif h > l.size.y + 2.0: why = "height %d > %d" % [h, l.size.y]
		if not why.is_empty(): print("CUT ", l.get_parent().name, " | ", t.replace("\n", "/").left(60), " | ", why, " | ", shot_name)


	for b: Button in root.find_children("*", "Button", true, false):   # the words of a button keep clear of its edge
		if not b.is_visible_in_tree(): continue
		var f: Font = b.get_theme_font("font")
		var w: float = f.get_multiline_string_size(b.atr(b.text), HORIZONTAL_ALIGNMENT_LEFT, -1, b.get_theme_font_size("font_size")).x
		if b.autowrap_mode == TextServer.AUTOWRAP_OFF and w > b.size.x - 16.0 and b.text.length() > 1: print("CUT button | ", b.atr(b.text).left(60), " | %d in %d" % [w, b.size.x], " | ", shot_name)
		for l: Label in b.find_children("*", "Label", true, false):
			var r: Rect2 = l.get_global_rect()
			var e: Rect2 = b.get_global_rect()
			if l.is_visible_in_tree() and not l.text.is_empty() and (r.end.x > e.end.x - 10.0 or r.position.x < e.position.x + 4.0) and l.autowrap_mode == TextServer.AUTOWRAP_OFF:
				var tw: float = l.get_theme_font("font").get_multiline_string_size(l.atr(l.text), HORIZONTAL_ALIGNMENT_LEFT, -1, l.get_theme_font_size("font_size")).x
				if l.horizontal_alignment != HORIZONTAL_ALIGNMENT_CENTER or tw > e.size.x - 16.0: print("CUT in button | ", l.atr(l.text).left(60), " | ends %d, button %d" % [r.end.x, e.end.x], " | ", shot_name)


## Pixel pictures drawn with the hard filter at a size that is not a whole multiple of theirs: lines of pixels go missing (SCALE), and rich text that its box cuts.
func _scale_audit(shot_name: String) -> void:
	for t: TextureRect in root.find_children("*", "TextureRect", true, false):
		if not t.is_visible_in_tree() or t.texture == null or t.size.x < 2.0 or t.size.y < 2.0: continue
		var at: CanvasItem = t
		while at.texture_filter == CanvasItem.TEXTURE_FILTER_PARENT_NODE and at.get_parent() is CanvasItem: at = at.get_parent() as CanvasItem
		if not at.texture_filter in [CanvasItem.TEXTURE_FILTER_PARENT_NODE, CanvasItem.TEXTURE_FILTER_NEAREST]: continue
		var src: Vector2 = t.texture.get_size()
		var k: Vector2 = t.size / src * t.get_global_transform().get_scale()
		var s: float = maxf(k.x, k.y) if t.stretch_mode == TextureRect.STRETCH_KEEP_ASPECT_COVERED else minf(k.x, k.y)
		if t.stretch_mode in [TextureRect.STRETCH_KEEP, TextureRect.STRETCH_KEEP_CENTERED, TextureRect.STRETCH_TILE]: s = 1.0
		if absf(s - roundf(s)) < 0.01 and s > 0.5: continue
		print("SCALE %.2f | %s | %s | %s" % [s, str(src), t.texture.resource_path.get_file() if not t.texture.resource_path.is_empty() else t.texture.get_class(), str(t.get_parent().name) + "/" + str(t.name)], " | ", shot_name)
	for r: RichTextLabel in root.find_children("*", "RichTextLabel", true, false):
		if r.is_visible_in_tree() and not r.text.is_empty() and (r.get_content_height() > r.size.y + 2.0 or r.get_line_count() > 1 and r.size.x < 60.0): print("CUT rich | ", r.get_parsed_text().left(50), " | %d in %d" % [r.get_content_height(), r.size.y], " | ", shot_name)


## A chip of a resource that runs out of what holds it, sideways (WIDE).
func _chip_audit(shot_name: String) -> void:
	for n: Node in root.find_children("*", "PanelContainer", true, false):
		if not (n is CostChip or n is CurrencyChip) or not (n as Control).is_visible_in_tree(): continue
		var r: Rect2 = (n as Control).get_global_rect()
		var up: Node = n.get_parent()
		while up is Control:
			var u: Rect2 = (up as Control).get_global_rect()
			if (up is Button or up is PanelContainer or up is Panel or up.get_parent() == root or not up.get_parent() is Control) and u.size.x > 1.0 and (r.end.x > u.end.x + 1.0 or r.position.x < u.position.x - 1.0):
				print("WIDE ", n.name, " | ", (n.get("value_label") as Label).text, " | chip %d..%d in %s %d..%d | " % [r.position.x, r.end.x, up.name, u.position.x, u.end.x], shot_name); break
			up = up.get_parent()


func snap(num: int, shot_name: String) -> void:
	_chip_audit(shot_name)
	_cut_audit(shot_name)
	_scale_audit(shot_name)
	if DisplayServer.get_name() == "headless":
		_loc_audit(shot_name)
		return
	var img: Image = root.get_viewport().get_texture().get_image()
	if img.get_width() != OUT_W or img.get_height() != OUT_H:
		print("NOTE window is ", img.get_width(), "x", img.get_height(), ", scaled to ", OUT_W, "x", OUT_H)
		img.resize(OUT_W, OUT_H, Image.INTERPOLATE_NEAREST)
	var path: String = "%s/%02d_%s.png" % [out, num, shot_name]
	img.save_png(path)
	written.append(path)
	print("  shot ", path.get_file())
	_loc_audit(shot_name)


func _loc_audit(shot_name: String) -> void:
	if Loc.is_en(): return
	for s: String in LocAudit.scan(root): print("LOCMISS ", shot_name, " | ", s)
	for s: String in Loc.missing: print("NOENTRY ", s.c_escape())
	Loc.missing.clear()


func missing(what: String) -> void:
	print("MISSING ", what)


## Everything a group left on screen goes; the world is put back as the next group expects it.
func _clean() -> void:
	paused = false
	Engine.time_scale = 1.0
	mon.set("simulate_offline", false)
	for n: Node in _live:
		if is_instance_valid(n): n.queue_free()
	_live.clear()
	if current_scene != null and is_instance_valid(current_scene):
		current_scene.queue_free()
	current_scene = null
	await _wait(6)


func keep(n: Node) -> Node:
	_live.append(n)
	return n


# ------------------------------------------------------------------ the mid-game save

func rich_save(opts: Dictionary = {}) -> void:
	sm.reset_save()
	var d: Dictionary = sm.data
	var cur: Dictionary = d["currencies"]
	cur["gold"] = 30000; cur["hellEmber"] = 200   # enough to take the skill-tree steps below, then the wallet is set
	var cleared: Dictionary = (d["progression"] as Dictionary)["clearedStages"]
	var upto: Array[String] = ["1:1", "1:2", "1:3", "1:4", "1:5", "1:6", "1:7", "1:8", "1:9", "1:10", "2:1"]
	if bool(opts.get("all_cleared", false)):
		upto.append_array(["2:2", "2:3", "2:4", "2:5", "3:1", "3:2", "3:3", "3:4", "3:5"])
	for k: String in upto: cleared[k] = true
	var prog: Dictionary = d["progression"]
	prog["highestChapter"] = 2 if not bool(opts.get("all_cleared", false)) else 3
	prog["highestStage"] = 2 if not bool(opts.get("all_cleared", false)) else 5
	prog["selectedChapter"] = 1; prog["selectedStage"] = 5
	_gear(opts)
	var abyss: Dictionary = d["abyss"]
	abyss["bestFloor"] = 12
	(d["relics"] as Dictionary)["owned"] = {"rl_broken_bell": 1, "rl_serrated_tsuba": 3, "rl_soul_mirror": 5, "rl_flaying_hook": 2}
	(d["relics"] as Dictionary)["worn"] = ["rl_serrated_tsuba", "rl_soul_mirror", ""]   # slot 3 is still closed (Abyss floor 25)
	var stm: Node = root.get_node("SkillTreeManager")
	stm.call("unlock", "hero_aldric_veyr", "n_rend")   # n_ram, n_combo and n_quake are free; n_pierce is "ready"
	var now: int = int(sm.call("get_now_unix"))
	(d["afkRewards"] as Dictionary)["lastClaimTimestamp"] = now - 5 * 3600
	var tiers: Array[Dictionary] = Economy.weekly_ad_tiers()
	var ms: Dictionary = d["adMilestones"]
	ms["weeklyAdsWatched"] = int(tiers[1]["ads"]); ms["claimedWeeklyTiers"] = [int(tiers[0]["ads"])]
	d["claimedQuests"] = {"q_clear_1": true}
	d["pityCounters"]["box_golden"] = 17
	cur["gold"] = 12000; cur["gems"] = 900; cur["standardKeys"] = 3; cur["goldenKeys"] = 1; cur["upgradeStones"] = 20; cur["hellEmber"] = 60
	if OS.has_environment("RICH"):   # as wide as an amount can read
		for c: String in cur: cur[c] = 88888888
	if bool(opts.get("both_heroes", false)):
		var roster: Dictionary = d["roster"]
		roster["unlockedHeroes"] = ["hero_aldric_veyr", "hero_hellfire_samurai"]
	sm.call("save_game")
	bus.emit_signal("currencies_updated", sm.call("get_currencies"))


func _gear(opts: Dictionary) -> void:
	ids.clear()
	var plan: Array = [   # key, template, level
		["katana_a", "eq_katana_r", 3], ["katana_b", "eq_sword_r", 5], ["katana_c", "eq_grimoire_r", 8], ["katana_d", "eq_katana_r", 12],
		["cleaver", "eq_spear_sr", 10], ["odachi", "eq_sword_ss", 5], ["reaver", "eq_katana_sss", 1],
		["haori_a", "eq_plate_r", 4], ["haori_b", "eq_vestment_r", 6], ["haori_c", "eq_warplate_r", 9],
		["shroud", "eq_cloak_sr", 4], ["plate", "eq_plate_s", 7],
		["signet", "eq_ruby_ring_r", 5], ["band", "eq_sapphire_ring_sr", 2], ["loop", "eq_pendant_s", 6], ["sunband", "eq_pendant_sss", 1],
		["charm", "eq_scroll_r", 1], ["bell", "eq_soulstone_s", 3], ["heart", "eq_soulstone_sss", 1],
		["haori_s", "eq_plate_r", 26], ["maxed", "eq_katana_r", 30],
	]
	for p: Array in plan:
		var inst: Dictionary = im.call("add_equipment_instance", str(p[1]), int(p[2]), false) as Dictionary
		ids[str(p[0])] = str(inst["instanceId"])
	for key: String in ["cleaver", "plate", "signet"]:   # worn by Aldric: a weapon, an armor and a ring; the talisman slot stays free
		im.call("equip_item", ids[key])


# ------------------------------------------------------------------ screens and buttons

func make_home(tab: String = "HOME") -> MainHome:
	var home: MainHome = load("res://scenes/home/MainHome.tscn").instantiate() as MainHome
	root.add_child(home)
	current_scene = home
	await _wait(26)
	if tab != "HOME":
		home.switch_tab(tab)
		await _wait(18)
	return home


func hero_tab(home: MainHome) -> HeroGearTab:
	return home.hero_tab_host.get_child(0) as HeroGearTab


## The last child of `host` of the given class (the dialog just opened), or null.
func last_of(host: Node, cls: String) -> Node:
	var found: Array[Node] = host.find_children("*", cls, true, false)
	return found[found.size() - 1] if not found.is_empty() else null


## A visible button whose own text or a label inside it contains `part` (case-insensitive).
func find_button(host: Node, part: String) -> Button:
	for b: Node in host.find_children("*", "Button", true, false):
		var btn: Button = b as Button
		if not btn.is_visible_in_tree(): continue
		var s: String = btn.text + " " + btn.atr(btn.text) + " " + String(btn.name)   # English key, the shown text (BLADE_LANG=vi) and the node name
		for l: Node in btn.find_children("*", "Label", true, false): s += " " + (l as Label).text + " " + l.atr((l as Label).text)
		if s.to_upper().contains(part.to_upper()): return btn
	return null


func press(host: Node, part: String) -> bool:
	var b: Button = find_button(host, part)
	if b == null:
		missing("button " + part)
		return false
	b.pressed.emit()
	return true


func run_state(fsm: BattleFSM, st: int, limit: int = 900) -> void:
	var g: int = 0
	while fsm.current_state != st and g < limit:
		await process_frame
		g += 1


## The battle scene on the expedition `em` already holds: returns it once the first decision is up.
func make_battle(frames: int = 40, wait_decision: bool = true) -> Node:
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc)
	current_scene = sc
	await _wait(frames)
	var fsm: BattleFSM = battle_fsm(sc)
	if fsm != null and wait_decision: await run_state(fsm, BattleFSM.State.PLAYER_DECISION)
	await _wait(14)
	return sc


func battle_fsm(sc: Node) -> BattleFSM:
	for n: Node in sc.find_children("*", "BattleFSM", true, false): return n as BattleFSM
	return null


func battle_hud(sc: Node) -> BattleHUD:
	return sc.get_node_or_null("HUD") as BattleHUD


func overlay(sc: Node) -> ExpeditionOverlay:
	for n: Node in sc.find_children("*", "ExpeditionOverlay", true, false): return n as ExpeditionOverlay
	return null
