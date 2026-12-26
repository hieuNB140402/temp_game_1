extends SceneTree
## Headless tests for Vaelor, Keeper of the Rift (data/enemies.json "enemy_vaelor", approved 2026-12-20): his four attacks and their data
## (multipliers, which hits can be parried, every hit's clip in his rig), Mưa Lưỡi Kiếm Đỏ's thrust leaving a Bleed (VeyrathRend's `bleed`
## field, only when it lands), Gầm Thét Long Tộc's three rings Dazing the hero only when all three land (VaelorRoar), and his place:
## the chapter 1-6 on elite nodes draw Malvok or Vaelor, Veyrath is the boss of 1-10, 2-5 and 3-5. Real enemy turns through step_combat.
##   godot --headless --path . -s tests/test_vaelor.gd        (prints VAELORTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
var events: Array[String] = []


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else:
		bad += 1
		print("FAIL ", name)


func fresh() -> void:
	if fsm != null: fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	var st: Dictionary = root.get_node("DataManager").call("get_stage", 1, 6)
	fsm.start_expedition_node("hero_hellfire_samurai", st, {"enemyId": "enemy_vaelor", "role": "ELITE"}, RunEffects.build([], {}, "NONE"))
	fsm.force_crit_override = 0
	fsm.karma.shield = 0
	events.clear()


func attack(id: String) -> Dictionary:
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == id: return a as Dictionary
	return {}


func has(kind: String) -> int:
	var n: int = 0
	for st: Variant in fsm._statuses["player"]:
		if str((st as Dictionary).get("type", "")) == kind: n += 1
	return n


## One enemy turn of attack `id`; plan[i] = "NONE" or "DODGE" for hit i. Returns the defence results.
func turn(id: String, plan: Array) -> Array:
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION: fsm.step_combat(10)
	fsm.active_attack = fsm.moves.shaped(fsm, attack(id))
	fsm.skip_turn()
	var results: Array = []
	var tapped: Dictionary = {}
	var guard: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and guard < 4000:
		guard += 1
		if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and not tapped.has(fsm.hit_index):
			var hit: Dictionary = (fsm.active_attack["hits"] as Array)[fsm.hit_index]
			var want: String = str(plan[mini(fsm.hit_index, plan.size() - 1)])
			if want != "NONE" and fsm._state_elapsed_ms >= int(hit["impactTimeMs"]) - 20:
				tapped[fsm.hit_index] = true
				results.append(str(fsm.submit_defense_tap(want).get("result", "")))
				continue
		fsm.step_combat(10)
	return results


func _initialize() -> void:
	await process_frame
	await process_frame
	root.get_node("SaveManager").set("save_path", "user://vaelor_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	root.get_node("EventBus").connect("enemy_passive", func(k: String, v: int) -> void: events.append("%s:%d" % [k, v]))
	test_data()
	test_placement()
	test_flurry_bleed()
	test_roar_daze()
	test_pull()
	if fsm != null: fsm.queue_free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://vaelor_test_tmp.dat"))
	print("VAELORTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_data() -> void:
	fresh()
	var ids: Array = (fsm.enemy_data.get("attacks", []) as Array).map(func(a: Variant) -> String: return str((a as Dictionary)["id"]))
	chk("four attacks, no placeholder", ids == ["atk_vaelor_cleave", "atk_vaelor_flurry", "atk_vaelor_rift", "atk_vaelor_roar"])
	var mults: Dictionary = {}
	for a: Variant in fsm.enemy_data["attacks"]:
		mults[str((a as Dictionary)["id"])] = ((a as Dictionary)["hits"] as Array).map(func(h: Variant) -> float: return float((h as Dictionary)["damageMultiplier"]))
	chk("multipliers as the design table", mults["atk_vaelor_cleave"] == [1.4] and mults["atk_vaelor_flurry"] == [0.45, 0.45, 0.5, 0.7]
			and mults["atk_vaelor_rift"] == [0.6, 0.8] and mults["atk_vaelor_roar"] == [0.35, 0.35, 0.35])
	var dodge_only: Array = []
	for a: Variant in fsm.enemy_data["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]:
			if not bool((h as Dictionary)["canParry"]): dodge_only.append(str((a as Dictionary)["id"]))
	chk("dodge only: the cleave, the thrust, both spikes, the three rings", dodge_only == ["atk_vaelor_cleave", "atk_vaelor_flurry", "atk_vaelor_rift", "atk_vaelor_rift",
			"atk_vaelor_roar", "atk_vaelor_roar", "atk_vaelor_roar"])
	var rig: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/units/enemy_vaelor/rig/rig.json")) as Dictionary
	var anims: Dictionary = rig.get("anims", {}) as Dictionary
	var clips_ok: bool = true
	for a: Variant in fsm.enemy_data["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]:
			var c: String = str((h as Dictionary).get("clip", ""))
			if not anims.has(c) or not (anims[c] as Dictionary).has("hit"): clips_ok = false
	chk("every hit has its clip, with a hit time", clips_ok)
	chk("the states are there", ["idle", "hurt", "stagger", "stunned", "hurt_stunned", "recover", "defeated"].all(func(n: String) -> bool: return anims.has(n)))
	chk("an elite like Malvok", str(fsm.enemy_data.get("tier", "")) == "NORMAL" and int((fsm.enemy_data["baseStats"] as Dictionary)["maxHp"]) == 340)


func test_placement() -> void:
	var dm: Node = root.get_node("DataManager")
	var pools_ok: bool = true
	for ch: int in [1, 2, 3]:
		for st: int in range(1, 11):
			var s: Dictionary = dm.call("get_stage", ch, st) as Dictionary
			if s.is_empty(): continue
			for n: Variant in s.get("nodes", []):
				var nd: Dictionary = n as Dictionary
				if str(nd.get("role", "")) == "BOSS" and not bool(s.get("isBoss", false)) and not str(nd.get("enemyId", "")) in ["enemy_malvok", "enemy_vaelor"]: pools_ok = false
	chk("an ordinary stage ends with Malvok or Vaelor", pools_ok)
	var bosses: Array = []
	for cs: Array in [[1, 10], [2, 5], [3, 5]]:
		for n: Variant in (dm.call("get_stage", cs[0], cs[1]) as Dictionary).get("nodes", []):
			if str((n as Dictionary).get("role", "")) == "BOSS": bosses.append(str((n as Dictionary)["enemyId"]))
	chk("Veyrath is the boss of 1-10, 2-5, 3-5", bosses == ["enemy_veyrath", "enemy_veyrath", "enemy_veyrath"])
	var vey: Dictionary = dm.call("get_enemy", "enemy_veyrath") as Dictionary
	chk("... a BOSS, Warden +20%", str(vey.get("tier", "")) == "BOSS" and int((vey["baseStats"] as Dictionary)["maxHp"]) == 816)


func test_flurry_bleed() -> void:
	fresh()
	turn("atk_vaelor_flurry", ["NONE", "NONE", "NONE", "NONE"])
	chk("the thrust that lands leaves a Bleed", has("BLEED") == 1 and events.any(func(e: String) -> bool: return e.begins_with("rend_bleed:")))
	fresh()
	turn("atk_vaelor_flurry", ["NONE", "NONE", "NONE", "DODGE"])
	chk("a dodged thrust leaves none", has("BLEED") == 0)


func test_roar_daze() -> void:
	fresh()
	var ap0: int = fsm.player_ap
	turn("atk_vaelor_roar", ["NONE", "NONE", "NONE"])
	chk("three rings counted", events.has("roar_ring:1") and events.has("roar_ring:2") and events.has("roar_ring:3"))
	chk("all three landed: Dazed, 1 AP gone at his turn", has("DAZE") == 1 and fsm.player_ap == ap0 - 1)
	fresh()
	var r: Array = turn("atk_vaelor_roar", ["NONE", "DODGE", "NONE"])
	chk("a ring dodged: no Daze", r.size() == 1 and str(r[0]).ends_with("DODGE") and has("DAZE") == 0)


## Task 20.182, "the pull of the Rift": what bursts out of the hero waits for the hit, the torn floor comes after an early dodge too, the code and
## the sheets agree on how fast the abyss runs and when the stones strike, and no fire is left in his attacks.
func test_pull() -> void:
	fresh()
	var out: Dictionary = {"atk_cleave_1": "crush_l", "atk_flurry_1": "crush_s", "atk_flurry_2": "crush_s", "atk_flurry_3": "claw_shut", "atk_flurry_4": "void_out"}
	var dir: String = "res://assets/sprites/vfx/enemy_vaelor/"
	for a: Variant in fsm.enemy_data.get("attacks", []):
		for h: Variant in (a as Dictionary)["hits"] as Array:
			var hit: Dictionary = h as Dictionary
			var clip: String = str(hit["clip"])
			var rows: Dictionary = {}
			for r: Variant in hit["fx"] as Array:
				if (r as Dictionary).has("id"): rows[str((r as Dictionary)["id"]).get_file()] = r
			for n: String in rows: chk("%s: the sheet of %s is there" % [clip, n], FileAccess.file_exists(dir + n + "/sheet.json"))
			if out.has(clip): chk("%s: %s waits for a hit" % [clip, out[clip]], rows.has(out[clip]) and str((rows[out[clip]] as Dictionary).get("on", "")) == "HIT")
			if clip == "atk_cleave_1": chk("the slabs come after an early dodge too", bool((rows["slab_rip_back"] as Dictionary).get("stays", false)) and bool((rows["slab_rip_front"] as Dictionary).get("stays", false)))
			if hit.has("ring"): chk("%s: he breathes in before it leaves his mouth" % clip, float((rows["roar_draw"] as Dictionary)["t"]) < float((hit["ring"] as Dictionary)["born"]))
	var gulf: Dictionary = _sheet("abyssal_fissure")
	chk("the abyss reaches the hero while its sheet runs", (gulf["frames"] as Array).size() / 60.0 > 90.0 / VaelorRiftFx.RUN)
	chk("the stones have frames left when they strike", (_sheet("abyssal_spike_s_back")["frames"] as Array).size() > VaelorRiftFx.STRIKE_FRAME + 20)
	for n: String in ["gravity_arc", "rain_rise", "rain_claw", "slab_rip_back", "crush_l", "void_out", "abyssal_fissure", "abyssal_swell_s_front", "abyssal_spike_l_back", "roar_ring_m_front", "lava_drag"]:
		var fire: Array = ((_sheet(n)["meta"] as Dictionary)["palette"] as Array).filter(func(c: Variant) -> bool: return Color(str(c)).r > Color(str(c)).b + 0.25)
		chk("%s: no fire in it %s" % [n, str(fire)], fire.is_empty())
	for n: String in ["lava_rip", "lava_pierce"]: chk("%s: the old sheet is gone" % n, not DirAccess.dir_exists_absolute(dir + n))


func _sheet(n: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/vfx/enemy_vaelor/%s/sheet.json" % n)) as Dictionary
