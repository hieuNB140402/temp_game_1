extends SceneTree
## The faults the playtest of 2026-12-26 found (PLAN Task 20.162), each played as it was found: the save when the game is killed, rewards after a restart, a
## win that is paid as its screen opens, a fight over midnight, a late parry, MERGE and the Shop under a quick finger, the phone's Back, the card's number.
##   godot --headless --fixed-fps 60 --path . -s tests/test_playtest.gd        (prints PLAYTEST pass=N fail=M)
const PATH: String = "user://test_playtest_tmp.dat"
var ok: int = 0
var bad: int = 0
var sm: Node
var im: Node


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else:
		bad += 1
		print("FAIL ", name)


func frames(n: int) -> void:
	for _i: int in n: await process_frame


func tap(at: Vector2) -> void:
	for down: bool in [true, false]:
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_LEFT; ev.pressed = down; ev.position = at; ev.global_position = at
		root.push_input(ev, true)
		await process_frame


func spoil(path: String, keep: int) -> void:   # what a write that was cut short leaves
	var raw: PackedByteArray = FileAccess.get_file_as_bytes(path)
	var f: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	f.store_buffer(raw.slice(0, keep)); f.close()


func _initialize() -> void:
	await process_frame
	sm = root.get_node("SaveManager"); im = root.get_node("InventoryManager")
	sm.set("save_path", PATH); fresh_save()
	save_file(); claims(); late_wins(); card(); coach()
	await win(); await late_parry(); await merge(); await shop(); await back()
	for s: String in ["", ".tmp", ".bak", ".bad"]: DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH + s))
	print("PLAYTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func fresh_save() -> void:
	sm.call("reset_save")
	sm.get("data")["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate()}


func gold() -> int: return int(sm.call("get_currency", "gold"))


func save_file() -> void:
	sm.get("data")["currencies"]["gold"] = 111; sm.call("save_game")
	sm.get("data")["currencies"]["gold"] = 222; sm.call("save_game")
	chk("the save before the last is kept, no half file lies about", FileAccess.file_exists(PATH + ".bak") and not FileAccess.file_exists(PATH + ".tmp"))
	for keep: int in [0, 40, FileAccess.get_file_as_bytes(PATH).size() - 5]:
		spoil(PATH, keep); sm.call("load_game")
		chk("a save cut at %d bytes: the one before it is read" % keep, gold() == 111 and str(sm.get("data")["tutorial"]["step"]) == "DONE")
		sm.call("load_game")
		chk("... and is whole again", gold() == 111 and FileAccess.file_exists(PATH + ".bak"))
		sm.get("data")["currencies"]["gold"] = 111; sm.call("save_game"); sm.get("data")["currencies"]["gold"] = 222; sm.call("save_game")
	FileAccess.open(PATH + ".tmp", FileAccess.WRITE).store_string("half")   # killed while the new one was written
	sm.call("load_game")
	chk("a half written new save does not count", gold() == 222)
	DirAccess.rename_absolute(PATH, PATH + ".tmp"); sm.call("load_game")   # killed between the two renames
	chk("killed between the renames: the new save is taken", gold() == 222 and FileAccess.file_exists(PATH))
	spoil(PATH, 10); spoil(PATH + ".bak", 10); sm.call("load_game")
	chk("nothing to read: a fresh save, the broken one kept aside", gold() != 222 and FileAccess.file_exists(PATH + ".bad"))
	fresh_save(); sm.call("save_game")


func claims() -> void:
	var t: int = int(sm.call("get_now_unix"))
	var ret: Node = root.get_node("RetentionSystem")
	var d: Dictionary = sm.get("data")
	d["adMilestones"]["weeklyAdsWatched"] = 50; d["adMilestones"]["weeklyResetTimestamp"] = t
	var tier: int = int((ret.call("get_weekly_ad_tiers") as Array)[0]["ads"]) if ret.has_method("get_weekly_ad_tiers") else 5
	chk("a weekly ad tier is paid once", bool((ret.call("claim_weekly_ad_milestone", tier) as Dictionary)["claimed"]))
	(d["abyss"]["claimed"] as Array).append(5); d["survival"] = {"claimed": [5], "first": [5]}
	sm.call("save_game"); sm.call("load_game"); d = sm.get("data")
	chk("... also after a restart", not bool((ret.call("claim_weekly_ad_milestone", tier) as Dictionary)["claimed"]))
	chk("the Abyss and Survival remember theirs", (d["abyss"]["claimed"] as Array).has(5) and (d["survival"]["claimed"] as Array).has(5) and (d["survival"]["first"] as Array).has(5))
	chk("a list with a fraction stays as it is", SaveFile.whole([1.5, 2.0]) == [1.5, 2.0] and typeof(SaveFile.whole([1.0])[0]) == TYPE_INT)


func open_all() -> void:
	var pr: Dictionary = sm.get("data")["progression"]
	for s: Dictionary in root.get_node("DataManager").call("get_all_stages"): pr["clearedStages"]["%d:%d" % [int(s["chapter"]), int(s["stage"])]] = true
	pr["highestChapter"] = 5; pr["highestStage"] = 5


func late_wins() -> void:
	open_all()
	var s: Dictionary = TrialRun.store()
	s["cleared"] = [1, 2, 3]; s["claimed"] = [1, 2, 3]
	TrialRun.begin(4)
	TrialRun._begun["week"] = int(s["week"]) - 1; s["cleared"] = []; s["claimed"] = []   # Monday came while he fought
	var got: Dictionary = TrialRun.on_clear(4)
	chk("a floor won after Monday 00:00 is paid", bool(got["first"]) and int((got["reward"] as Dictionary).get("gold", 0)) > 0)
	chk("... and the new week starts at floor 1", TrialRun.next_floor() == 1 and (TrialRun.store()["cleared"] as Array).is_empty())
	TrialRun.store()["cleared"] = [4]; TrialRun.store()["claimed"] = [4]
	for f: int in [1, 2, 3]: TrialRun.begin(f); TrialRun.on_clear(f)
	chk("a tower with a hole in it (an older save) goes on", TrialRun.next_floor() == 5 and TrialRun.can_start(5))
	var b: Dictionary = BountyRun.store()
	BountyRun.begin(2)
	var due: Dictionary = (BountyRun.bounty(2)["reward"] as Dictionary).duplicate()
	BountyRun._begun["day"] = "2000-01-01"; b["claimed"] = []
	got = BountyRun.on_clear(2)
	chk("a bounty won after midnight pays yesterday's order", got["reward"] == due)
	chk("... and today's is still open", BountyRun.can_start(2) and BountyRun.claimed_count() == 0)


func card() -> void:
	var fsm := BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_expedition_node("hero_aldric_veyr", root.get_node("DataManager").call("get_stage", 1, 1), {"enemyId": "enemy_gargoyle", "role": "NORMAL"}, RunEffects.build([], {}, "NONE"))
	fsm.force_crit_override = 0; fsm.enemy_max_hp = 100000; fsm.enemy_hp = 80000
	fsm.hero_data["skillIds"] = (root.get_node("DataManager").call("get_hero", "hero_aldric_veyr").get("skillIds", []) as Array).duplicate()
	var seen: int = 0
	for id: Variant in fsm.hero_data["skillIds"]:
		var sk: Dictionary = root.get_node("DataManager").call("get_skill", str(id)) as Dictionary
		var b: Dictionary = sk.get("bastion", {}) as Dictionary
		if not (b.has("shieldToDamage") or b.has("detonateBleed")): continue
		seen += 1
		var g: int = 0
		while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 2000: fsm.step_combat(20); g += 1
		fsm.player_hp = fsm.player_max_hp; fsm.enemy_shield = 0; fsm.player_ap = 9
		fsm.mech.hero.shield = 300; fsm.mech.hero.shield_turns = 5; fsm.mech.hero.debuffs = {}
		(fsm._statuses["enemy"] as Array).clear(); fsm.mech.hero.add_bleed(fsm, 2)
		var est: int = int(SkillFacts.estimate(fsm, sk)["total"]); var was: int = fsm.enemy_hp
		fsm.submit_player_action(str(id)); g = 0
		while fsm.current_state == BattleFSM.State.PLAYER_ACTION and g < 2000: fsm.step_combat(10); g += 1
		var ticks: int = 0   # the Bleed that is left bites as the turn passes: not the skill's own damage
		for st: Variant in fsm._statuses["enemy"]: ticks += int((st as Dictionary).get("damagePerTurn", 0))
		chk("%s: the card says what the enemy loses (%d, %d)" % [str(sk["name"]), est, was - fsm.enemy_hp - ticks], absi(was - fsm.enemy_hp - ticks - est) <= 1)
	chk("both such skills were tried", seen >= 2)
	fsm.queue_free()


func coach() -> void:
	var t := TimingController.new()
	t.begin_enemy_combo(270, 300, 0)
	var hit: Dictionary = {"impactTimeMs": 1000, "canParry": true, "canDodge": true}
	chk("a parry far too soon is a slip", str(t.submit_defense_tap("PARRY", hit, 600)["result"]) == "MISS_WINDOW" and t.is_locked_out(760))
	t.forgive()
	chk("the fight that waits for him forgets it", str(t.submit_defense_tap("PARRY", hit, 760)["result"]) == "PARRY")


func win() -> void:
	fresh_save()
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", (em.get("nodes") as Array).size() - 1); em.set("contract_prompted_for_node", (em.get("nodes") as Array).size() - 1)
	change_scene_to_file("res://scenes/battle/BattleScene.tscn")
	await frames(20)
	var hud: BattleHUD = current_scene.get_node("HUD") as BattleHUD
	for _i: int in 600:
		if not hud.fsm.stage_data.is_empty() and hud.fsm.enemy_hp > 0: break
		await process_frame
	chk("the fight of 1-1 has begun", not hud.fsm.stage_data.is_empty())
	var was: int = gold()
	em.set("bonus_loot", {"gold": 300, "upgradeStones": 2})   # what the nodes before gave
	hud.fsm.enemy_hp = 0; hud.fsm.change_state(BattleFSM.State.BATTLE_VICTORY)
	await frames(5)
	var pay: Dictionary = hud._won["pay"] as Dictionary
	chk("the win is paid as its screen opens", gold() == was + int(pay["gold"]) and int(pay["gold"]) > 0)
	var items: int = (im.call("get_inventory") as Array).size()
	sm.call("load_game")   # the game was closed here
	chk("... and is in the save with the stage and its gear", gold() == was + int(pay["gold"]) and (sm.get("data")["progression"]["clearedStages"] as Dictionary).has("1:1") and (im.call("get_inventory") as Array).size() == items)
	var once: int = int(pay["gold"])
	hud._pending_ad_purpose = "boss_double_loot"; hud._on_ad_reward_granted("boss_double_loot")
	await frames(3)
	chk("the ad pays the same once more and one more piece", gold() == was + once * 2 and int(hud._won["pay"]["gold"]) == once * 2 and (im.call("get_inventory") as Array).size() == items + 1)
	hud.fsm.commit_victory_rewards(false, {}, [])
	chk("nothing is paid twice", gold() == was + once * 2)


## Eclipse Fall: its second blow parried late, when the clip of the third already plays: that one must still be swung.
func late_parry() -> void:
	var clash: ClashFx = current_scene.find_child("ClashFx", true, false) as ClashFx
	var hud: BattleHUD = current_scene.get_node("HUD") as BattleHUD
	var atk: Dictionary = {}
	for a: Dictionary in (root.get_node("DataManager").call("get_enemy", "enemy_eclipsed_knight") as Dictionary).get("attacks", []):
		if (a["hits"] as Array).size() >= 3: atk = a
	if atk.is_empty(): chk("the Eclipsed Knight has a move of three blows", false); return
	hud.fsm.active_attack = atk; hud.fsm.hit_index = 1
	hud.enemy_actor.current_pose = str((atk["hits"] as Array)[2]["clip"])
	chk("a late parry knows the blow it met", clash._parried_clip() == str((atk["hits"] as Array)[1]["clip"]))


func home() -> MainHome:
	change_scene_to_file("res://scenes/home/MainHome.tscn")
	await frames(20)
	return current_scene as MainHome


func merge() -> void:
	for i: int in 6: im.call("add_equipment_instance", "eq_sword_r", 1, false)
	var h: MainHome = await home()
	var bag: int = (im.call("get_inventory") as Array).size()
	var ms := MergeScreen.new()
	h.popup_host.add_child(ms); ms.open()
	await frames(8)
	for _i: int in 3: await tap(ms.merge_btn.get_global_rect().get_center())
	chk("MERGE takes no tap as its screen opens", ms.altar.rite == null and (im.call("get_inventory") as Array).size() == bag)
	await frames(40)
	(im.call("get_item_instance", ms.picked[0]) as Dictionary)["level"] = 4
	for it: Variant in sm.get("data")["inventory"]: if str((it as Dictionary)["instanceId"]) == ms.picked[0]: it["level"] = 4
	await tap(ms.merge_btn.get_global_rect().get_center())
	await tap(ms.merge_btn.get_global_rect().get_center())
	chk("an upgraded piece: it asks once more", ms.altar.rite == null and ms._sure and (im.call("get_inventory") as Array).size() == bag)
	await frames(40)
	await tap(ms.merge_btn.get_global_rect().get_center())
	chk("... and merges on the second answer", (im.call("get_inventory") as Array).size() == bag - 2)
	ms.altar.skip(); await frames(5)
	ms.close(); await frames(5)


func shop() -> void:
	var c: Dictionary = sm.get("data")["currencies"]
	c["gems"] = 60; c["goldenKeys"] = 0; c["standardKeys"] = 1; c["gold"] = 0
	var h: MainHome = current_scene as MainHome
	h.switch_tab("SHOP"); await frames(20)
	var tab: ShopLootboxTab = h.shop_tab_host.get_child(0) as ShopLootboxTab
	chk("the Shop opens on the chest he has a key for", tab.shrine.box_id == "box_standard" and not tab.shrine.one_btn.disabled)
	var dead: int = 0
	var r: Rect2 = tab.shrine.one_btn.get_global_rect()
	for x: int in range(int(r.position.x) + 30, int(r.end.x) - 30, 6):   # what lies under the finger all along the button
		var mv := InputEventMouseMotion.new()
		mv.position = Vector2(x, r.get_center().y); mv.global_position = mv.position
		root.push_input(mv, true); await process_frame
		if root.gui_get_hovered_control() != tab.shrine.one_btn: dead += 1
	chk("the whole button takes a tap (%d dead)" % dead, dead == 0)
	c["gems"] = 100000
	var was: int = 100000
	for _i: int in 10: tab._on_buy_keys("golden" if ShopData.blocks().has("golden") else str(ShopData.blocks()[-1]), 1); await frames(2)
	var spent: int = was - int(sm.call("get_currency", "gems"))
	var one: int = int((ShopData.offers(str(ShopData.blocks()[-1])) as Array)[0]["price"])
	chk("ten taps in a third of a second buy once (%d Gems)" % spent, spent == one)
	await frames(30)
	h.switch_tab("HOME"); await frames(5)


func back() -> void:
	var h: MainHome = current_scene as MainHome
	chk("Back may close the game from the bare Home", quit_on_go_back)
	HomeModals.open(h.settings_modal); await frames(3)
	chk("the settings are open: Back is theirs", not quit_on_go_back)
	root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	chk("... the game stays", not quit_on_go_back)
	await frames(40)
	chk("... the settings are gone, Back is the game's again", not h.settings_modal.visible and quit_on_go_back)
	for p: Array in [["daily", "res://scenes/home/DailyLoginPopup.tscn"], ["quests", "res://scenes/home/QuestsPopup.tscn"]]:
		if not ResourceLoader.exists(str(p[1])): chk("%s is there" % p[1], false); continue
		h._open_popup(str(p[0]), str(p[1])); await frames(5)
		chk("%s: Back is the board's" % p[0], not quit_on_go_back)
		root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
		chk("%s: it leaves the game open" % p[0], not quit_on_go_back)
		await frames(40)
		chk("%s: closed" % p[0], quit_on_go_back)
