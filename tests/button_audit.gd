extends RefCounted
## The role audit behind tests/test_button_roles.gd and tests/test_button_roles_battle.gd (Phase 4A, docs/ai_specs/10_redesign.md section 7).
## `screen(label, host, modal)` walks every Button under `host` and checks:
##   (a) it has a `btn_role` (one of ButtonKit.ROLES), or a `btn_accent` (a deliberate colour), or a `btn_card` mark (a card or a bare tap target);
##   (b) a corner X ("X") is `danger`;
##   (c) in a modal dialog at most ONE visible button is `primary` (a list of cards passes modal = false and is checked per card by `per_card`);
##   (d) a WATCH AD button (its text or its name says so) is `reward`;
##   (e) a disabled role button shows the locked face of its role and, when it is on screen, has its content dimmed.
## It also keeps the numbers the test prints: screens, buttons, buttons per role, cards (with their reasons) and accents.
## The helper also builds the mid-game save and the screens (`rich_save`, `make_home`, ...) the way tools/rig/buttons_screens_base.gd does.

const AD_PARTS: Array[String] = ["WATCH AD", "(AD", "[AD", "AD)"]
const AD_NAMES: Array[String] = ["ChestAdBtn", "TrialAdBtn", "ReviveAdBtn", "DoubleLootBtn", "FastForwardBtn", "DoubleBtn", "WatchBtn", "ReliefBtn", "TrialBtn"]

var tree: SceneTree
var ok: int = 0
var bad: int = 0
var screens: int = 0
var buttons: int = 0
var accents: int = 0
var by_role: Dictionary = {}
var cards: Dictionary = {}
var sm: Node
var im: Node
var dm: Node
var em: Node
var bus: Node
var mon: Node
var ids: Dictionary = {}
var quiet: bool = false   # the self-test of the audit: `chk` does not count
var last_problems: Array[String] = []   # what the last `screen` found wrong


func _init(t: SceneTree) -> void:
	tree = t
	sm = t.root.get_node("SaveManager"); im = t.root.get_node("InventoryManager"); dm = t.root.get_node("DataManager")
	em = t.root.get_node("ExpeditionManager"); bus = t.root.get_node("EventBus"); mon = t.root.get_node("MonetizationManager")
	sm.save_path = "user://button_roles_%d.dat" % OS.get_process_id()


func chk(name: String, cond: bool) -> void:
	if quiet: return
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func wait(n: int) -> void:
	for i: int in range(n): await tree.process_frame


func finish() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("  screens=%d buttons=%d accents=%d by role=%s" % [screens, buttons, accents, str(by_role)])
	print("  cards: ", str(cards))


# ------------------------------------------------------------------ the audit

## The text a button shows: its own and the labels inside it.
static func text_of(b: Button) -> String:
	var s: String = b.text
	for l: Node in b.find_children("*", "Label", true, false):
		s += " " + (l as Label).text
	return s


static func is_ad(b: Button) -> bool:
	if str(b.name).split("_")[0] in AD_NAMES:
		return true
	var up: String = text_of(b).to_upper()
	for p: String in AD_PARTS:
		if up.contains(p):
			return true
	return false


## The role of a button, "" when it has none.
static func role_of(b: Button) -> String:
	return str(b.get_meta(&"btn_role", ""))


## The locked face a role button must show.
static func locked_face(b: Button) -> StyleBox:
	return ButtonKit.box("selected" if bool(b.get_meta(&"btn_selected", false)) else role_of(b), "locked")


func screen(label: String, host: Node, modal: bool = true) -> Array[Button]:
	screens += 1
	var all: Array[Button] = []
	for n: Node in host.find_children("*", "Button", true, false):
		if not n is CheckButton:   # the QA offline toggle is a switch, not a role button
			all.append(n as Button)
	var no_role: Array[String] = []
	var no_x: Array[String] = []
	var no_ad: Array[String] = []
	var no_lock: Array[String] = []
	var primaries: Array[String] = []
	for b: Button in all:
		buttons += 1
		var path: String = str(host.get_path_to(b))
		var r: String = role_of(b)
		if not r.is_empty() and r in ButtonKit.ROLES:
			by_role[r] = int(by_role.get(r, 0)) + 1
		elif b.has_meta(&"btn_accent"):
			accents += 1
		elif b.has_meta(&"btn_card"):
			var why: String = str(b.get_meta(&"btn_card"))
			cards[why] = int(cards.get(why, 0)) + 1
			continue   # a card has no role to audit
		else:
			no_role.append(path + " \"" + text_of(b).strip_edges().left(24) + "\"")
			continue
		if text_of(b).strip_edges() == "X" and r != "danger":
			no_x.append(path)
		if is_ad(b) and r != "reward":
			no_ad.append(path + " is " + r)
		if r == "primary" and b.is_visible_in_tree():
			primaries.append(path)
		if b.disabled and not r.is_empty() and not _locked_ok(b):
			no_lock.append(path)
	last_problems.assign(no_role + no_x + no_ad + no_lock + (primaries if modal and primaries.size() > 1 else []))
	chk("%s: every button has a role, an accent or a card mark  %s" % [label, str(no_role)], no_role.is_empty())
	chk("%s: a corner X is danger  %s" % [label, str(no_x)], no_x.is_empty())
	chk("%s: a WATCH AD button is reward  %s" % [label, str(no_ad)], no_ad.is_empty())
	chk("%s: a disabled button shows its locked face and dims its content  %s" % [label, str(no_lock)], no_lock.is_empty())
	if modal:
		chk("%s: at most one primary button  %s" % [label, str(primaries)], primaries.size() <= 1)
	return all


func _locked_ok(b: Button) -> bool:
	var dimmed_ok: bool = not (b.is_visible_in_tree() and b.get_child_count() > 0 and not ButtonKit.is_dimmed(b))
	if b is HomeChrome.HangTab:   # a tab hanging under a plate draws its own locked box
		var cb: ChamferBox = (b as HomeChrome.HangTab).current_box()
		return cb != null and cb.glow.a == 0.0 and cb.studs.a == 0.0 and dimmed_ok
	return b.get_theme_stylebox("disabled") == locked_face(b) and dimmed_ok


## At most one visible primary button under each node of `cards` (a list of cards: a row, a card of the Shop, a Modes card).
func per_card(label: String, cards_: Array) -> void:
	var worst: Array[String] = []
	for c: Variant in cards_:
		var n: int = 0
		for b: Node in (c as Node).find_children("*", "Button", true, false):
			if role_of(b as Button) == "primary" and (b as Button).is_visible_in_tree(): n += 1
		if n > 1: worst.append(str((c as Node).name))
	chk("%s: at most one primary button on each card  %s" % [label, str(worst)], worst.is_empty())


## The first visible button whose text contains `part` (case-insensitive).
func find(host: Node, part: String) -> Button:
	for n: Node in host.find_children("*", "Button", true, false):
		var b: Button = n as Button
		if b.is_visible_in_tree() and text_of(b).to_upper().contains(part.to_upper()):
			return b
	return null


## The corner X of a screen: the button whose whole text is "X".
func find_x(host: Node) -> Button:
	for n: Node in host.find_children("*", "Button", true, false):
		if text_of(n as Button).strip_edges() == "X":
			return n as Button
	return null


## `part` plays `role` (and is a role button at all).
func expect(label: String, host: Node, part: String, role: String) -> void:
	var b: Button = find(host, part)
	chk("%s: %s is %s (%s)" % [label, part, role, "missing" if b == null else role_of(b)], b != null and role_of(b) == role)


## Like `expect`, but the button's whole text is `text` (EQUIP, not EQUIPPED or UNEQUIP).
func expect_exact(label: String, host: Node, text: String, role: String) -> void:
	var found: Button = null
	for n: Node in host.find_children("*", "Button", true, false):
		var b: Button = n as Button
		if b.is_visible_in_tree() and text_of(b).strip_edges().to_upper() == text.to_upper():
			found = b
			break
	chk("%s: %s is %s (%s)" % [label, text, role, "missing" if found == null else role_of(found)], found != null and role_of(found) == role)


func press(host: Node, part: String) -> bool:
	var b: Button = find(host, part)
	if b == null:
		return false
	b.pressed.emit()
	return true


# ------------------------------------------------------------------ the mid-game save and the screens

func rich_save(opts: Dictionary = {}) -> void:
	sm.reset_save()
	var d: Dictionary = sm.data
	var cur: Dictionary = d["currencies"]
	cur["gold"] = 30000; cur["hellEmber"] = 200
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
	(d["abyss"] as Dictionary)["bestFloor"] = 12
	(d["relics"] as Dictionary)["owned"] = {"rl_broken_bell": 1, "rl_serrated_tsuba": 3, "rl_soul_mirror": 5, "rl_flaying_hook": 2}
	(d["relics"] as Dictionary)["equipped"] = {"hero_aldric_veyr": ["rl_serrated_tsuba", "rl_soul_mirror", ""]}
	tree.root.get_node("SkillTreeManager").call("unlock", "hero_aldric_veyr", "n_ram")
	(d["afkRewards"] as Dictionary)["lastClaimTimestamp"] = int(sm.call("get_now_unix")) - 5 * 3600
	var tiers: Array[Dictionary] = Economy.weekly_ad_tiers()
	var ms: Dictionary = d["adMilestones"]
	ms["weeklyAdsWatched"] = int(tiers[1]["ads"]); ms["claimedWeeklyTiers"] = [int(tiers[0]["ads"])]
	d["claimedQuests"] = {"q_clear_1": true}
	d["pityCounters"]["box_golden"] = 17
	cur["gold"] = 12000; cur["gems"] = 900; cur["standardKeys"] = 3; cur["goldenKeys"] = 1; cur["upgradeStones"] = 20; cur["hellEmber"] = 60
	if bool(opts.get("both_heroes", false)):
		(d["roster"] as Dictionary)["unlockedHeroes"] = ["hero_aldric_veyr", "hero_hellfire_samurai"]
	sm.call("save_game")
	bus.emit_signal("currencies_updated", sm.call("get_currencies"))


func _gear(opts: Dictionary) -> void:
	ids.clear()
	var plan: Array = [
		["katana_a", "eq_iron_katana", 3], ["katana_b", "eq_iron_katana", 5], ["katana_c", "eq_iron_katana", 8], ["cleaver", "eq_grave_cleaver", 10],
		["haori_a", "eq_tattered_haori", 4], ["haori_b", "eq_tattered_haori", 6], ["haori_c", "eq_tattered_haori", 9], ["plate", "eq_crypt_plate", 7],
		["signet", "eq_bone_signet", 5], ["loop", "eq_blood_loop", 6], ["charm", "eq_ember_charm", 1], ["haori_s", "eq_tattered_haori", 26], ["maxed", "eq_iron_katana", 30]]
	for p: Array in plan:
		var inst: Dictionary = im.call("add_equipment_instance", str(p[1]), int(p[2]), false) as Dictionary
		ids[str(p[0])] = str(inst["instanceId"])
	for key: String in ["cleaver", "plate", "signet"]:
		im.call("equip_item", "hero_aldric_veyr", ids[key])
	if bool(opts.get("samurai_wears", false)):
		(sm.data["roster"] as Dictionary)["unlockedHeroes"] = ["hero_aldric_veyr", "hero_hellfire_samurai"]
		im.call("equip_item", "hero_hellfire_samurai", ids["loop"])


func make_home(tab: String = "HOME") -> MainHome:
	var home: MainHome = load("res://scenes/home/MainHome.tscn").instantiate() as MainHome
	tree.root.add_child(home)
	tree.current_scene = home
	await wait(26)
	if tab != "HOME":
		home.switch_tab(tab)
		await wait(18)
	return home


func clean() -> void:
	tree.paused = false
	mon.set("simulate_offline", false)
	if tree.current_scene != null and is_instance_valid(tree.current_scene):
		tree.current_scene.queue_free()
	tree.current_scene = null
	await wait(6)


func last_of(host: Node, cls: String) -> Node:
	var found: Array[Node] = host.find_children("*", cls, true, false)
	return found[found.size() - 1] if not found.is_empty() else null


func battle_fsm(sc: Node) -> BattleFSM:
	for n: Node in sc.find_children("*", "BattleFSM", true, false): return n as BattleFSM
	return null


func run_state(fsm: BattleFSM, st: int, limit: int = 900) -> void:
	var g: int = 0
	while fsm.current_state != st and g < limit:
		await tree.process_frame
		g += 1


## The battle scene on the expedition `em` already holds, up to its first decision.
func make_battle(frames: int = 40) -> Node:
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	tree.root.add_child(sc)
	tree.current_scene = sc
	await wait(frames)
	var fsm: BattleFSM = battle_fsm(sc)
	if fsm != null: await run_state(fsm, BattleFSM.State.PLAYER_DECISION)
	await wait(14)
	return sc


func kill_enemy(fsm: BattleFSM) -> void:
	seed(11)
	fsm.enemy_hp = 0
	fsm._enter_post_action_check()


func fall(fsm: BattleFSM) -> void:
	fsm.player_hp = 0
	fsm._enter_post_action_check()
	await wait(30)
	if fsm.current_state == BattleFSM.State.REVIVE_PROMPT: fsm.resolve_revive(false)
