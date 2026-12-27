extends SceneTree
## Headless tests for Syzareth, the Joined Eclipse (data/enemies.json "enemy_syzareth", approved 2026-12-24), the last boss (5-5): his data (stats from a sim, seven attacks, which of
## them belong to which state, gold that can be parried and silver that can only be dodged), clips, sheets and points, his Vietnamese, sounds, ARCHIVE page and place, his turns, the
## change of state at half his life (a scene of its own, "awaken": no attack, no turn used up; Syzygy is rolled like the others, the most often), his two sets of pictures, and the Bounty that fields him after 5-5.
##   godot --headless --path . -s tests/test_syzareth.gd        (prints SYZARETHTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
const ID: String = "enemy_syzareth"
const RIG: String = "res://assets/sprites/units/enemy_syzareth/rig/rig.json"
const FX: String = "res://assets/sprites/vfx/enemy_syzareth"


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else:
		bad += 1
		print("FAIL ", name)


func _json(path: String) -> Dictionary: return JSON.parse_string(FileAccess.get_file_as_string(path)) as Dictionary


func fresh() -> void:
	if fsm != null: fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_expedition_node("hero_hellfire_samurai", root.get_node("DataManager").call("get_stage", 1, 4), {"enemyId": ID, "role": "BOSS"}, RunEffects.build([], {}, "NONE"))
	fsm.force_crit_override = 0
	fsm.karma.shield = 0
	fsm.player_max_hp = 9000; fsm.player_hp = 9000


func attack(id: String) -> Dictionary:
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary)["id"]) == "atk_syzareth_" + id: return a as Dictionary
	return {}


## One enemy turn of attack `id`; plan[i] = "NONE", "PARRY" or "DODGE" for hit i. Returns [results, hp lost].
func turn(id: String, plan: Array) -> Array:
	fresh()
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION: fsm.step_combat(10)
	fsm.active_attack = fsm.moves.shaped(fsm, attack(id))
	var hp0: int = fsm.player_hp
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
	return [results, hp0 - fsm.player_hp]


func _initialize() -> void:
	await process_frame
	await process_frame
	root.get_node("SaveManager").set("save_path", "user://syzareth_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	test_data()
	test_words()
	test_place()
	test_turns()
	test_phase()
	await test_forms()
	await test_let_go()
	await test_whole()
	await test_practice()
	if fsm != null: fsm.queue_free()
	await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://syzareth_test_tmp.dat"))
	print("SYZARETHTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_data() -> void:
	fresh()
	var e: Dictionary = fsm.enemy_data
	var bs: Dictionary = e["baseStats"] as Dictionary
	chk("the one SS boss, 816 / 52 / 24 / Break 200, two phases", str(e["tier"]) == "BOSS" and str(e["rank"]) == "SS" and int(bs["maxHp"]) == 816 and int(bs["attack"]) == 52
			and int(bs["defense"]) == 24 and int(bs["maxBreakGauge"]) == 200 and is_equal_approx(float(e["phase2ThresholdHpRatio"]), 0.5))
	var mults: Dictionary = {"hunt": [0.55, 0.7], "through": [0.4, 0.45, 0.7], "devour": [0.4, 0.4, 0.75], "closing": [0.35, 0.35, 0.45, 0.8], "hands": [0.35, 0.35, 0.4, 0.5, 0.7], "halves": [0.35, 0.35, 0.4, 0.45, 0.75],
		"syzygy": [0.25, 0.25, 0.25, 0.25, 0.25, 0.35, 1.2]}
	chk("seven attacks", (e["attacks"] as Array).size() == 7)
	chk("their multipliers", mults.keys().all(func(k: String) -> bool: return (attack(k)["hits"] as Array).map(func(h: Variant) -> float: return float((h as Dictionary)["damageMultiplier"])) == mults[k]))
	# D dodge only, B both: every hit can be dodged
	var answers: Dictionary = {"hunt": "BB", "through": "BBD", "devour": "BBD", "closing": "BBBB", "hands": "BDDBD", "halves": "DBDBD", "syzygy": "BBBBBBD"}
	for k: String in answers:
		var got: String = ""
		for h: Variant in attack(k)["hits"]:
			var p: bool = bool((h as Dictionary)["canParry"]); var d: bool = bool((h as Dictionary)["canDodge"])
			got += "B" if p and d else ("P" if p else "D")
		chk("%s is answered %s" % [k, answers[k]], got == str(answers[k]))
	var phases: Dictionary = {"hunt": [1, 1], "through": [1, 99], "devour": [1, 99], "closing": [1, 1], "hands": [2, 99], "halves": [2, 99], "syzygy": [2, 99]}
	chk("Hunting Shadow and The Closing Night only before the change, the twin moves only after it", phases.keys().all(func(k: String) -> bool:
		return [int(attack(k).get("phase", 1)), int(attack(k).get("maxPhase", 99))] == phases[k]))
	var rig: Dictionary = _json(RIG)
	var anims: Dictionary = rig["anims"] as Dictionary
	var pts: Dictionary = rig.get("fx_points", {}) as Dictionary
	var good: Array = [true, true, true]
	var used: Dictionary = {"bleed_g": true, "bleed_s": true}   # RigHalves names these two
	for a: Variant in e["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]:
			good[0] = good[0] and (anims.get(str((h as Dictionary)["clip"]), {}) as Dictionary).has("hit")
			for f: Variant in (h as Dictionary)["fx"]:
				var fx: Dictionary = f as Dictionary
				if fx.has("id"):
					used[str(fx["id"]).get_file()] = true
					good[1] = good[1] and FileAccess.file_exists(str(fx["id"]) + "/sheet.json")
				if fx.has("at"): good[2] = good[2] and (str(fx["at"]).begins_with("hero_") or pts.has(str(fx["at"])))
	chk("every hit has a clip with a hit time, every sheet and point exists", good[0] and good[1] and good[2])
	var raw: String = JSON.stringify(rig) + FileAccess.get_file_as_string("res://data/karma_fx.json")   # his entrance is drawn by the layers "state_<id>_enter"
	var idle: Array = Array(DirAccess.get_directories_at(FX)).filter(func(n: String) -> bool: return not used.has(n.trim_suffix("_wide").trim_suffix("_twin")) and not raw.contains("/" + n))
	chk("no sheet in his folder is unused %s" % str(idle), idle.is_empty())
	chk("the second state has its own colours: every <sheet>_twin beside its sheet", Array(DirAccess.get_directories_at(FX)).filter(func(n: String) -> bool: return n.ends_with("_twin") and not raw.contains("/" + n)).all(func(n: String) -> bool:
		return DirAccess.dir_exists_absolute(FX + "/" + n.trim_suffix("_twin"))))
	chk("the states and the change are there", ["idle", "hurt", "stagger", "stunned", "hurt_stunned", "recover", "defeated", "awaken"].all(func(n: String) -> bool: return anims.has(n)))


func test_words() -> void:
	var vi: Dictionary = _json("res://data/i18n/vi_battle.json")
	chk("his moves and title have their Vietnamese", (fsm.enemy_data["attacks"] as Array).all(func(a: Variant) -> bool: return vi.has(str((a as Dictionary)["name"])))
			and str(_json("res://data/i18n/vi_data_b.json").get("The Joined Eclipse", "")) == "Kẻ Khép Hai Vầng")
	var clips: Dictionary = ((_json("res://data/audio.json")["enemies"] as Dictionary).get(ID, {}) as Dictionary).get("clips", {}) as Dictionary
	var silent: Array = []
	for a: Variant in fsm.enemy_data["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]: if not clips.has(str((h as Dictionary)["clip"])): silent.append((h as Dictionary)["clip"])
	chk("every blow, the change, a hit on him, the stagger and the end have sounds %s" % str(silent), silent.is_empty() and ["awaken", "hurt", "stagger", "recover", "defeated"].all(func(c: String) -> bool: return clips.has(c)))
	var layers: Dictionary = _json("res://data/audio.json")["enemies"][ID] as Dictionary
	chk("his own blows, never the shared knock on the hero; the battle track goes quiet before the last shadow", (layers.get("silences", []) as Array).has("hurt") and JSON.stringify((clips.get("atk_syzygy_7", []))).contains("hush:"))
	var page: Dictionary = ArchiveBook.monster(ID)
	var va: Dictionary = _json("res://data/i18n/vi_archive.json")
	chk("his ARCHIVE page: three parts in both languages, and a portrait", (page.get("parts", []) as Array).size() == 3 and (page["parts"] as Array).all(func(p: Variant) -> bool:
		return va.has(str((p as Dictionary)["title"])) and va.has(str((p as Dictionary)["text"]))) and ResourceLoader.exists("res://assets/sprites/ui/archive/%s.png" % ID))
	var words: Array = []
	for s: Variant in _json("res://data/archive.json")["lexicon"]: for x: Variant in (s as Dictionary)["entries"]: words.append(str((x as Dictionary)["name"]))
	chk("the dictionary explains the two hands", words.has("Sun hand") and words.has("Moon hand") and va.has("Sun hand") and va.has("Moon hand"))
	for c: Variant in _json("res://data/archive.json")["chronicle"]:
		if str((c as Dictionary).get("stage", "")) == "5-5": chk("the passage of 5-5 has him in it, in both languages", str((c as Dictionary)["text"]).contains("held the sun in one hand") and va.has(str((c as Dictionary)["text"])))


func test_place() -> void:
	var where: Array = []
	for v: Variant in _json("res://data/stages.json")["stages"]:
		for n: Variant in (v as Dictionary)["nodes"]:
			if str((n as Dictionary)["enemyId"] if (n as Dictionary).has("enemyId") else "") == ID: where.append([int((v as Dictionary)["chapter"]), int((v as Dictionary)["stage"]), str((n as Dictionary)["role"]), float((n as Dictionary)["hpScale"]), float((n as Dictionary)["atkScale"])])
	chk("he ends 5-5 and stands nowhere else, x90 / x16.5 %s" % str(where), where == [[5, 5, "BOSS", 90.0, 16.5]])
	var dm: Node = root.get_node("DataManager")
	var last: Dictionary = dm.call("get_stage", 5, 5); var before: Dictionary = dm.call("get_stage", 5, 4)
	var met: int = 0; var early: int = 0; var misplaced: int = 0; var unfair: int = 0; var changed: int = 0
	for d: int in 90:
		var late: Array[Dictionary] = BountyRun.board("syz%d" % d, last)
		for b: Dictionary in BountyRun.board("syz%d" % d, before): if str(b["enemyId"]) == ID: early += 1
		for b: Dictionary in late:
			if str(b["enemyId"]) != ID: continue
			met += 1
			if str(b["tier"]) != "HARD": misplaced += 1
			if not is_equal_approx(float(b["hpScale"]), snappedf(90.0 * 0.75, 0.01)) or (b["conditions"] as Array).size() != 2: changed += 1
			for c: Variant in b["conditions"]: if str((c as Dictionary)["id"]) in ["dodge_only", "parry_only", "turns", "hits"]: unfair += 1
	chk("Bounty: about a third of the days, for the Hard one, only after 5-5 (%d of 90)" % met, met > 18 and met < 45 and early == 0 and misplaced == 0)
	chk("Bounty: three quarters of his strength, two conditions he leaves room for", unfair == 0 and changed == 0)


func test_turns() -> void:
	chk("gold is parried, silver dodged", (turn("hands", ["PARRY", "DODGE", "DODGE", "PARRY", "DODGE"])[0] as Array).all(func(r: Variant) -> bool: return str(r).begins_with("PERFECT")))
	var wrong: Array = turn("hands", ["PARRY", "PARRY", "PARRY", "PARRY", "PARRY"])
	chk("silver cannot be parried %s" % str(wrong[0]), (wrong[0] as Array) == ["PERFECT_PARRY", "MISS_WINDOW", "MISS_WINDOW", "PERFECT_PARRY", "MISS_WINDOW"] and int(wrong[1]) > 0)
	for all_of: String in ["hands", "halves"]: chk("%s: every hit can be dodged" % all_of, int(turn(all_of, ["DODGE", "DODGE", "DODGE", "DODGE", "DODGE"])[1]) == 0)
	chk("Two Halves answered right costs nothing", int(turn("halves", ["DODGE", "PARRY", "DODGE", "PARRY", "DODGE"])[1]) == 0)
	chk("Syzygy: six of either, the shadow dodged", int(turn("syzygy", ["PARRY", "DODGE", "PARRY", "DODGE", "PARRY", "DODGE", "DODGE"])[1]) == 0)
	chk("no parry holds the shadow", int(turn("syzygy", ["PARRY"])[1]) > 0)


func test_phase() -> void:
	fresh()
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION: fsm.step_combat(10)
	var seen: Dictionary = {}
	for i: int in 200: seen[str(CombatFormula.roll_weighted_attack(fsm.enemy_data["attacks"], 1)["id"]).trim_prefix("atk_syzareth_")] = true
	chk("the first state rolls its four moves", seen.size() == 4 and not seen.has("hands") and not seen.has("halves") and not seen.has("syzygy"))
	seen.clear()
	for i: int in 200: seen[str(CombatFormula.roll_weighted_attack(fsm.enemy_data["attacks"], 2)["id"]).trim_prefix("atk_syzareth_")] = true
	chk("the second state rolls its five, Syzygy among them", seen.size() == 5 and not seen.has("hunt") and not seen.has("closing") and seen.has("syzygy"))
	var w: Dictionary = {}
	for k: String in ["through", "devour", "hands", "halves", "syzygy"]: w[k] = float(attack(k)["weight"])
	chk("Syzygy is two in five of them", absf(float(w["syzygy"]) / (w.values() as Array).reduce(func(a: float, b: float) -> float: return a + b) - 0.4) < 0.01)
	chk("it brings no change of form with it", not attack("syzygy").has("opener") and not attack("syzygy").has("holdMs") and not attack("syzygy").has("prelude"))
	var said: Array = []
	var note: Callable = func(clip: String) -> void: said.append(clip)
	root.get_node("EventBus").connect("enemy_form_changing", note)
	var clip_ms: float = float(((_json(RIG)["anims"] as Dictionary)["awaken"] as Dictionary).get("duration", 0.0)) * 1000.0
	fsm.enemy_hp = int(fsm.enemy_max_hp * 0.5) + 1
	fsm.submit_player_action(str(fsm.hero_data["basicAttackId"]))
	var t: Array = _to_attack()
	chk("half his life: he changes first, as long as the clip, and only then his turn begins (%d ms)" % int(t[0]), fsm.enemy_phase == 2 and said == ["awaken"] and int(t[0]) >= int(clip_ms) + EnemyMoves.REST_MS and int(t[0]) < int(clip_ms) + 1400)
	chk("nothing hits the hero meanwhile, and the attack is one of the second state", int(t[1]) == 0 and int(fsm.active_attack.get("phase", 1)) <= 2 and int(fsm.active_attack.get("maxPhase", 99)) >= 2)
	chk("the change uses up no turn of his", fsm.moves.turns == 1 and fsm.hit_index == 0)
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION: fsm.step_combat(10)
	fsm.skip_turn()
	t = _to_attack()
	chk("once only: his next turn comes after the usual rest (%d ms)" % int(t[0]), said.size() == 1 and int(t[0]) <= EnemyMoves.REST_MS + 40)
	fresh(); said.clear()   # the same blow staggers him: he changes when he has a turn again
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION: fsm.step_combat(10)
	fsm.enemy_hp = int(fsm.enemy_max_hp * 0.5) + 1; fsm.enemy_break = fsm.enemy_max_break - 1
	fsm.submit_player_action(str(fsm.hero_data["basicAttackId"]))
	fsm.step_combat(10)
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and fsm.current_state != BattleFSM.State.ENEMY_TELEGRAPH: fsm.step_combat(10)
	chk("staggered by that blow he does not change yet", fsm.enemy_phase == 2 and fsm.current_state == BattleFSM.State.PLAYER_DECISION and said.is_empty())
	fsm.skip_turn()
	_to_attack()
	chk("he changes once he is up again", said == ["awaken"])
	root.get_node("EventBus").disconnect("enemy_form_changing", note)


## Steps to the enemy's next attack. Returns [ms of the rest before it, hp the hero lost].
func _to_attack() -> Array:
	var ms: int = 0
	var hp: int = fsm.player_hp
	var guard: int = 0
	while fsm.current_state != BattleFSM.State.ENEMY_TELEGRAPH and guard < 3000:
		if fsm.current_state == BattleFSM.State.TURN_START and not fsm.is_player_turn: ms += 10
		fsm.step_combat(10)
		guard += 1
	return [ms, hp - fsm.player_hp]


func test_forms() -> void:
	var data: Dictionary = _json(RIG)
	var missing: Array = []
	for p: Variant in data["parts"]:
		if not ResourceLoader.exists(RIG.get_base_dir() + "/" + str((data["forms"]["twin"] as Dictionary)["dir"]) + str((p as Dictionary)["texture"])): missing.append((p as Dictionary)["name"])
	chk("every part has its picture in the second state %s" % str(missing), missing.is_empty())
	var rig := CutoutRig.new()
	root.add_child(rig)
	rig.load_rig(RIG)
	await process_frame
	var first: String = rig.sprite("head").texture.resource_path
	RigForm.wear(rig, "twin", ["core"])
	chk("the change starts at the chest: one part, not yet the form", rig.sprite("core").texture.resource_path.contains("twin") and rig.sprite("head").texture.resource_path == first and RigForm.worn(rig) != "twin")
	RigForm.wear(rig, "twin")
	var wrong: Array = (data["parts"] as Array).filter(func(p: Variant) -> bool: return not rig.sprite(str((p as Dictionary)["name"])).texture.resource_path.contains("twin"))
	chk("then all of him, each part once", wrong.is_empty() and RigForm.worn(rig) == "twin")
	rig.queue_free()


## The sheets only his first form uses, and those of the change itself, leave the memory with the change (15 MB); in practice he turns back, so there they stay.
func test_let_go() -> void:
	var em: Node = root.get_node("ExpeditionManager")
	var was: String = str(em.get("mode"))
	for real: bool in [true, false]:
		em.set("mode", "STAGE" if real else "PRACTICE")
		var rv := RigView.new()
		root.add_child(rv)
		var rig := CutoutRig.new()
		rv.add_child(rig); rig.load_rig(RIG)
		var loops := EnemyRigLoops.new()
		rig.add_child(loops); loops.setup(rig)
		var own: Array = (rig.meta["loops"] as Array).filter(func(l: Variant) -> bool: return (l as Dictionary).get("form", "*") == "").map(func(l: Variant) -> String: return str((l as Dictionary)["sheet"]))
		chk("the sheets of the first form are in memory", own.size() == 6 and own.all(func(i: Variant) -> bool: return FxFlip._cache.has(i)))
		loops.apply({"splash": 1.0})
		RigForm.wear(rig, "twin")
		loops.apply({"splash": 1.0})
		chk("one that still plays is not taken away", own.all(func(i: Variant) -> bool: return FxFlip._cache.has(i)))
		for l: Array in loops._loops: (l[1] as AnimatedSprite2D).hide()
		loops.apply({})
		chk("%s: they %s" % [em.get("mode"), "are let go" if real else "stay"], own.all(func(i: Variant) -> bool: return FxFlip._cache.has(i) != real))
		if not real:
			RigForm.wear(rig, "total")
			loops.apply({}); loops.apply({"splash": 1.0})
			chk("back in the first form its own sheet plays, not the other's", loops._loops.filter(func(l: Array) -> bool: return (l[1] as AnimatedSprite2D).visible).map(func(l: Array) -> String: return str(l[5]).get_file()) == ["splash_total"])
		rv.queue_free()
		await process_frame
	em.set("mode", was)
	var arena: Array = FxWarm._named(((_json(RIG)["anims"] as Dictionary)["awaken"] as Dictionary)["arena"]).keys()
	for i: Variant in arena: FxFlip.frames(str(i))
	FxWarm.changed(ID, "awaken")
	var left: Array = arena.filter(func(i: Variant) -> bool: return FxFlip._cache.has(i))
	var used: String = JSON.stringify(_json("res://data/enemies.json")) + JSON.stringify((_json(RIG)["anims"] as Dictionary)["defeated"]) + JSON.stringify((_json(RIG)["anims"] as Dictionary)["enter"])
	chk("of the change's own sheets only those another move uses stay %s" % str(left), left.size() < arena.size() and left.all(func(i: Variant) -> bool: return used.contains(str(i))))


## No sheet that hangs on him is cut by the edge of his picture (RigView is a square): drawn for a pixel half as large, his end and four more once stood twice their size in it (Task 20.191).
## What is "free" hangs on the picture instead of in it. Every clip, frame by frame.
func test_whole() -> void:
	var rv := RigView.attach(root, RIG)
	var side: float = float(rv.rig.meta["size"])
	var pts: Dictionary = rv.rig.meta["fx_points"] as Dictionary
	var cut: Array[String] = []
	var seen: int = 0
	for form: String in ["total", "twin"]:
		RigForm.wear(rv.rig, form)
		for v: Variant in rv.rig.meta["loops"] as Array:
			var d: Dictionary = v as Dictionary
			if bool(d.get("free", false)) or (d.has("form") and str(d["form"]) != ("" if form == "total" else form)): continue
			var id: String = str(d["sheet"])
			var sf: SpriteFrames = FxFlip.frames(id)
			var at: Array = pts[str(d["at"])] as Array
			var cell: float = float(d.get("cell", rv.rig.meta["grid"]))
			for clip: String in rv.rig.meta["anims"] as Dictionary:
				if not rv.rig.has_fx(clip, str(d["param"])): continue
				var a: Dictionary = (rv.rig.meta["anims"] as Dictionary)[clip] as Dictionary
				var up: float = -1.0
				for i: int in range(int(float(a["duration"]) * 30.0)):
					var t: float = float(i) / 30.0
					if RigPose.value((a["fx"] as Dictionary)[str(d["param"])] as Array, t, float(a["duration"]), bool(a.get("loop", false))) > 0.5:
						if up < 0.0: up = t
					elif bool(d.get("loop", true)): up = -1.0
					var f: int = int((t - up) * 60.0)
					if up < 0.0 or f >= sf.get_frame_count("default"): continue
					rv.rig.seek(clip, t)
					var j: Node2D = rv.rig.joint(str(at[0]))
					var tex: AtlasTexture = sf.get_frame_texture("default", f) as AtlasTexture
					var k: Vector2 = j.global_scale.abs() * cell
					var box := Rect2(j.to_global(Vector2(float(at[1][0]), float(at[1][1]))) + (tex.margin.position - (FxFlip._pivot[id] as Vector2)) * k, tex.region.size * k)
					seen += 1
					var what: String = "%s in %s" % [id.get_file(), clip]
					if not Rect2(-0.5, -0.5, side + 1.0, side + 1.0).encloses(box) and not cut.has(what): cut.append(what)
	chk("no sheet on him is cut by the edge of his picture (%d pictures) %s" % [seen, str(cut)], seen > 200 and cut.is_empty())
	var free: Array = rv.rig.efx.loops._free
	chk("his end hangs on the picture, not in it, in both forms", free.size() == 2 and free.all(func(f: Array) -> bool: return (f[0] as Node).get_parent() == rv.view))
	rv.rig.play("defeated", 0.0)
	for i: int in range(70): rv.rig._process(1.0 / 30.0)
	var spr: AnimatedSprite2D = free.filter(func(f: Array) -> bool: return (f[0] as AnimatedSprite2D).visible).map(func(f: Array) -> AnimatedSprite2D: return f[0])[0]
	chk("on the ring in his chest", spr.global_position.distance_to(rv.point_world("core")) < 1.0)
	rv.queue_free()
	await process_frame


## In practice nothing takes him to his second form, so each attack comes in the form that has it.
func test_practice() -> void:
	var wants: Dictionary = {"The Two Hands": "twin", "Syzygy": "twin", "Hunting Shadow": "total"}
	for what: String in wants:
		root.get_node("ExpeditionManager").call("start_practice", PracticeCoach.node(ID, what))
		var scene: Node = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate()
		root.add_child(scene)
		await process_frame
		var coach: PracticeCoach = scene.find_child("PracticeCoach", true, false) as PracticeCoach
		for f: int in range(900):
			await process_frame
			if coach.fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: break
		chk("practice: %s in its own form" % what, str(coach.fsm.active_attack.get("name", "")) == what and RigForm.worn(coach._hud.enemy_actor.rig_view().rig) == str(wants[what]))
		scene.queue_free()
		await process_frame
		await process_frame
	PracticeCoach.came_back()
