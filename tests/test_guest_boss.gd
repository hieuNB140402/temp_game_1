extends SceneTree
## Syzareth as a guest of the modes (PLAN Task 20.243, data/modes.json `guest`): only once 5-5 is cleared, in every mode listed, with both of his forms and never the king who
## comes after him in the campaign; met twice in one run he begins in his first form again. Run with --fixed-fps 60.

const HIM: String = "enemy_syzareth"
var fails: int = 0
var em: Node
var sm: Node


func chk(what: String, ok: bool) -> void:
	if not ok: fails += 1
	print(("ok   " if ok else "FAIL ") + what)


func wait(sec: float) -> void:
	for i: int in range(ceili(sec * 60.0)): await process_frame


func save(all: bool) -> void:
	sm.call("reset_save")
	var d: Dictionary = sm.get("data") as Dictionary
	d["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate() + ["RULES"]}
	for st: Variant in root.get_node("DataManager").call("get_all_stages") as Array:
		var key: String = ModeScale.key_of(st as Dictionary)
		if all or key != "5:5": d["progression"]["clearedStages"][key] = true


func _initialize() -> void:
	await process_frame
	em = root.get_node("ExpeditionManager"); sm = root.get_node("SaveManager")
	sm.set("save_path", "user://test_guest_boss.dat")
	for open: bool in [false, true]: _where(open)
	await _fights()
	print("test_guest_boss: %s (%d failures)" % ["PASSED" if fails == 0 else "FAILED", fails])
	quit(0 if fails == 0 else 1)


func _where(open: bool) -> void:
	save(open)
	var word: String = "after 5-5" if open else "before 5-5"
	var w: int = TrialRun.week_index()
	var tops: Array = range(w, w + 8).map(func(k: int) -> String: return str(TrialRun.tower(k)[9]["enemyId"]))
	chk("Trial, %s: the top of the tower %s" % [word, "is his every second week" if open else "is never his"], tops.count(HIM) == (4 if open else 0) and (not open or tops[0] != tops[1]))
	var fair: bool = range(w, w + 104).all(func(k: int) -> bool:
		var top: Dictionary = TrialRun.tower(k)[9]
		return str(top["enemyId"]) != HIM or ((top["rules"] as Array).size() == 2 and not (top["rules"] as Array).any(func(r: Dictionary) -> bool: return str(r["id"]) == "tr_parry_only")))
	chk("... never under Parry Only, always with both rules", fair)
	chk("Abyss, %s: floors 20 and 40, not 10 and 30" % word, [10, 20, 30, 40].map(func(f: int) -> bool: return AbyssRun.boss_enemy(f) == HIM) == ([false, true, false, true] if open else [false, false, false, false]))
	chk("Arena, %s: waves 10 and 20, not 5 and 15" % word, [5, 10, 15, 20].map(func(f: int) -> bool: return SurvivalRun.main_of(f) == HIM) == ([false, true, false, true] if open else [false, false, false, false]))
	chk("Boss Rush, %s" % word, BossRushRun.roster() == (Array(["enemy_malvok", "enemy_vaelor", HIM], TYPE_STRING, &"", null) if open else Array(["enemy_malvok", "enemy_vaelor", "enemy_veyrath"], TYPE_STRING, &"", null)))
	var met: Dictionary = {}
	for t: int in [1, 2, 3]:
		for sd: int in range(1, 41):
			var tr: TreasureRun = TreasureRun.begin(t, sd * 91)
			var last: Array = tr.rows()[tr.rows().size() - 1] as Array
			if str(tr.battle_cfg(last[0] as Dictionary)["enemyId"]) == HIM: met[t] = int(met.get(t, 0)) + 1
	chk("Treasure, %s: only the richest vault, about every second map %s" % [word, str(met)], met.is_empty() if not open else met.keys() == [3] and int(met[3]) in range(12, 29))
	if not open: return
	for n: Dictionary in [BossRushRun.new("NORMAL", 3).node(2), SurvivalRun.new(3).node(10)]:
		chk("no node of a mode brings the king", str(n["enemyId"]) == HIM and not n.has("becomes"))
	chk("the rush names him by his own title", str(BossRushRun.new("NORMAL", 3).node(2)["title"]) == "The Joined Eclipse")


## The Arena's wave 10 and wave 20 in one run, in the real scene.
func _fights() -> void:
	save(true)
	em.call("start_survival", 5)
	var r: SurvivalRun = em.get("survival") as SurvivalRun
	chk("Arena: he is read behind the Loading screen", HIM in RunFoes.ahead(em))
	r.wave = 10; (em.get("nodes") as Array)[int(em.get("node_index"))] = r.node()
	var sc: Node = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate()
	root.add_child(sc); current_scene = sc
	await wait(0.2)
	var hud: BattleHUD = sc.get_node("HUD") as BattleHUD; var fsm: BattleFSM = hud.fsm
	await _meets(hud, fsm, "wave 10")
	fsm.enemy_hp = 0; fsm.change_state(BattleFSM.State.BATTLE_VICTORY)
	await wait(3.0)
	chk("nobody comes after him: the wave is won", str(fsm.enemy_data["id"]) == HIM and r.cleared == 10)
	sc.queue_free(); await wait(0.1)
	r.wave = 20
	(em.get("nodes") as Array)[int(em.get("node_index"))] = r.node(20)
	sc = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate(); root.add_child(sc); current_scene = sc
	await wait(0.2)
	hud = sc.get_node("HUD") as BattleHUD
	await _meets(hud, hud.fsm, "wave 20")
	em.set("active_run", false); sc.queue_free(); await wait(0.1)


func _meets(hud: BattleHUD, fsm: BattleFSM, what: String) -> void:
	var t: int = 0
	while (UnitEntrance.of(hud.enemy_actor) != null or fsm.current_state != BattleFSM.State.PLAYER_DECISION) and t < 1500: t += 1; await process_frame
	var rig: CutoutRig = hud.enemy_actor.rig_view().rig
	chk("%s: Syzareth, in his first form" % what, str(fsm.enemy_data["id"]) == HIM and RigForm.worn(rig) != "twin" and fsm.enemy_phase == 1)
	fsm.player_max_hp = 9999999; fsm.player_hp = 9999999
	fsm.enemy_hp = roundi(float(fsm.enemy_max_hp) * 0.45)
	t = 0
	while (RigForm.worn(rig) != "twin" or fsm.enemy_phase != 2) and t < 3600:
		t += 1
		if fsm.current_state == BattleFSM.State.PLAYER_DECISION and t % 30 == 0: fsm.submit_player_action(str(fsm.hero_data.get("basicAttackId", "")))
		await process_frame
	chk("%s: below half his life the twin form (%d frames)" % [what, t], RigForm.worn(rig) == "twin" and fsm.enemy_phase == 2)
