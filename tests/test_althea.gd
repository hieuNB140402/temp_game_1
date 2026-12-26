extends SceneTree
## Althea Cineris (mechanic "warden"): the rig, Moonwick, Hexburn, Moonmark, Enfeeble, Fracture, Ward, Iron Veil, skills S01 to S12, the ultimate. Shares that a sim may retune are read from the data.
##   godot --headless --path . -s tests/test_althea.gd      (prints ALTHEATEST pass=N fail=M)
const HERO: String = "hero_althea_cineris"
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM


func chk(n: String, c: bool) -> void:
	if c: ok += 1
	else: bad += 1; print("FAIL ", n)


func sk(n: String) -> Dictionary: return root.get_node("DataManager").call("get_skill", "sk_althea_" + n)


func fresh() -> WardenCombat:
	if fsm != null: fsm.queue_free()
	fsm = BattleFSM.new()
	root.add_child(fsm)
	fsm.force_crit_override = 0
	fsm.start_expedition_node(HERO, root.get_node("DataManager").call("get_stage", 1, 1), {"enemyId": "enemy_gargoyle", "role": "NORMAL"}, RunEffects.build([], {}, "NONE"))
	fsm.enemy_max_hp = 100000; fsm.enemy_hp = 100000
	return fsm.mech.hero as WardenCombat


## A number of a skill's "warden" block, or the plain share of her Max HP it stands for.
func num(n: String, key: String, i: int) -> float: return float(((sk(n)["warden"] as Dictionary)[key] as Array)[i])


func hp_share(share: float) -> int: return roundi(float(fsm.player_max_hp) * share)


func hit(n: String) -> int:
	var before: int = fsm.enemy_hp
	PlayerActionResolver.resolve(fsm, sk(n), 0)
	return before - fsm.enemy_hp


func _initialize() -> void:
	await process_frame
	await process_frame
	var rig := CutoutRig.new()
	chk("the rig loads", rig.load_rig("res://assets/sprites/units/%s/rig/rig.json" % HERO))
	for c: String in ["idle", "hurt", "parry_dodge", "parry", "defeated", "basic", "counter", "s01", "s02", "s03", "s04", "s05", "s06", "s07", "s08", "s09", "s10", "s11", "s12", "ult"]: chk("clip " + c, rig.has_anim(c))
	var shown: Callable = func(part: String) -> bool: return rig.sprite(part).visible and rig.sprite(part).self_modulate.a > 0.5   # RigSwap hides a part by its alpha
	rig.seek("defeated", 0.5)
	chk("one face shows, her eyes closed", shown.call("s_head_face_closed") and not shown.call("s_head_face_blink") and not shown.call("s_head_face"))
	rig.seek("idle", 0.0)
	chk("the next clip opens them", shown.call("s_head_face") and not shown.call("s_head_face_closed"))
	rig.free()
	for vid: String in ["vfx_althea_basic", "vfx_althea_s01", "vfx_althea_s02", "vfx_althea_s03", "vfx_althea_s04", "vfx_althea_s05", "vfx_althea_s06", "vfx_althea_s07", "vfx_althea_answer", "vfx_althea_s08", "vfx_althea_s09", "vfx_althea_s10", "vfx_althea_s11", "vfx_althea_s12", "vfx_althea_ult"]:
		for l: Variant in FxLayers.layers(vid):
			if (l as Dictionary).has("fx"): chk("%s has %s" % [vid, str((l as Dictionary)["fx"]).get_file()], FxFlip.available(str((l as Dictionary)["fx"])))
	var open_mb: float = 0.0
	for d: String in DirAccess.get_directories_at("res://assets/sprites/vfx/hero_althea"):
		if not d.begins_with("luna_"): continue
		var id: String = "res://assets/sprites/vfx/hero_althea/" + d
		var sf: SpriteFrames = FxFlip.frames(id)
		chk(d + " is packed (one byte a pixel: few.py, pack.py)", sf != null and FxFlip.ink(id) != null)
		if sf != null: open_mb += (sf.get_frame_texture("default", 0) as AtlasTexture).atlas.get_size().x * (sf.get_frame_texture("default", 0) as AtlasTexture).atlas.get_size().y / 1000000.0
	chk("all her sheets together stay small in memory (%.0f MB)" % open_mb, open_mb < 40.0)
	var w: WardenCombat = fresh()
	chk("the mechanic is hers", w != null)
	var plain: int = hit("spark")
	chk("S01: 1 Hexburn, 1 Moonwick", WardenCombat.hex_stacks(fsm) == 1 and w.moonwick == 1)
	chk("a Moonwick makes the next one stronger", hit("spark") > plain)
	for i: int in range(5): hit("spark")
	chk("caps: 3 Hexburn, 5 Moonwick", WardenCombat.hex_stacks(fsm) == 3 and w.moonwick == 5)
	var hp: int = fsm.enemy_hp
	fsm.is_player_turn = false
	fsm._tick_active_statuses()
	chk("Hexburn burns on the enemy's turn", hp - fsm.enemy_hp == 3 * roundi(float(fsm.player_stats["attack"]) * 0.12))
	fsm._tick_active_statuses()
	chk("and runs out after 2", WardenCombat.hex_stacks(fsm) == 0)
	w = fresh()
	hp = fsm.enemy_hp
	hit("aegis")
	chk("S02 does no damage", fsm.enemy_hp == hp)
	chk("S02: a Ward, Iron Veil 2, 1 Moonwick", w.shield == hp_share(num("aegis", "ward", 0)) and w.veil_turns == 2 and w.moonwick == 1)
	var r: Dictionary = w.incoming({"damage": 100, "hp": 300}, 400)
	chk("Iron Veil cuts the hit, the Ward eats first", int(r["damage"]) + int(r["absorbed"]) == roundi(100.0 * (1.0 - float(w.cfg["veilCut"]))) and int(r["absorbed"]) > 0)
	w.on_turn_end(false); w.on_turn_end(false)
	chk("both end after 2 enemy turns", w.shield == 0 and w.veil_turns == 0)
	w = fresh()
	hit("moonmark")
	chk("S03: Moonmark for 3 turns", int(w.debuffs["MOONMARK"]) == 3)
	for i: int in range(3): w.on_turn_end(false)
	chk("then it is gone", not w.has("MOONMARK"))
	w = fresh()
	var cold: int = hit("lash")
	w = fresh()
	hit("spark"); w.moonwick = 0
	fsm.is_player_turn = false; fsm._tick_active_statuses(); w.on_player_turn(fsm)
	chk("S04 hits a burning enemy 25% harder", absf(float(hit("lash")) / float(cold) - 1.25) < 0.03)
	chk("and renews Hexburn", int((fsm._statuses["enemy"] as Array)[0]["duration"]) == 2)
	w = fresh()
	hit("shackle")
	chk("S05: Enfeeble and Fracture for 2 turns", int(w.debuffs["ENFEEBLE"]) == 2 and int(w.debuffs["FRACTURE"]) == 2)
	chk("Enfeeble cuts the enemy's hit", int(w.incoming({"damage": 100, "hp": 300}, 400)["damage"]) == roundi(100.0 * (1.0 - float(w.cfg["enfeebleCut"]))))
	chk("Fracture: it takes 15% more", absf(float(hit("lash")) / float(cold) - 1.15) < 0.03)
	w = fresh()
	fsm.player_hp = 100
	hit("mend")
	chk("S06 heals a little", fsm.player_hp == 100 + hp_share(num("mend", "heal", 0)) and w.shield == 0)
	fsm.player_hp = 100; w.moonwick = 3
	hit("mend")
	chk("S06 spends 2 Moonwick: more heal and a Ward", fsm.player_hp == 100 + hp_share(num("mend", "heal", 0) + 2.0 * num("mend", "heal", 1)) and w.moonwick == 1 and w.shield == hp_share(2.0 * num("mend", "heal", 3)))
	w = fresh()
	hit("mirror")
	chk("S07: a Spellmirror for 2 answers", w.mirror_left == 2 and w.moonwick == 1)
	hp = fsm.enemy_hp; w.on_defense(fsm, "HIT")
	var by_hit: int = hp - fsm.enemy_hp
	w.on_defense(fsm, "PERFECT_DODGE")
	chk("a dodge does not use it", w.mirror_left == 1)
	hp = fsm.enemy_hp; w.on_defense(fsm, "PERFECT_PARRY")
	chk("a parry is answered harder, then it is used up", by_hit > 0 and hp - fsm.enemy_hp > by_hit and w.mirror_left == 0)
	hit("mirror"); w.on_turn_end(false); w.on_turn_end(false)
	chk("unused it ends after 2 enemy turns", w.mirror_left == 0)
	w = fresh()
	cold = hit("rift")
	hit("moonmark"); fsm._set_player_ap(3)
	chk("S08 shatters the Moonmark: +60%, 1 AP, the mark is gone", absf(float(hit("rift")) / float(cold) - 1.6) < 0.03 and fsm.player_ap == 4 and not w.has("MOONMARK"))
	w = fresh()
	fsm.player_hp = 100
	var dealt: int = hit("renewal")
	chk("S09 gives back a part of its damage and Astral Might 20% for 3 turns", fsm.player_hp == 100 + roundi(float(dealt) * float(sk("renewal")["lifestealRatio"])) and w.atk_turns == 3 and is_equal_approx(w.atk_up, 0.2))
	w = fresh()
	cold = hit("judgement")
	chk("S10: Fracture for 3 turns", int(w.debuffs["FRACTURE"]) == 3)
	w = fresh(); w.moonwick = 5
	chk("S10 spends 3 of 5 Moonwick for more damage", hit("judgement") > roundi(float(cold) * 1.4) and w.moonwick == 2)
	w = fresh()
	hit("crucible")
	chk("S11: 2 Hexburn, a light Ward, no curse out of nothing", WardenCombat.hex_stacks(fsm) == 2 and w.shield == hp_share(num("crucible", "ward", 0)) and not w.has("ENFEEBLE") and not w.has("FRACTURE"))
	w.debuffs["ENFEEBLE"] = 1
	hit("crucible")
	chk("S11 renews the curse that is on", int(w.debuffs["ENFEEBLE"]) == 3 and not w.has("FRACTURE"))
	w = fresh()
	cold = hit("sovereign")
	chk("S12: a Ward, Astral Might 2 turns", w.shield == hp_share(num("sovereign", "ward", 0)) and w.atk_turns == 2)
	w = fresh()
	hit("spark"); hit("moonmark"); w.moonwick = 5
	chk("S12 sets everything off", hit("sovereign") > roundi(float(cold) * 1.9) and w.moonwick == 0 and WardenCombat.hex_stacks(fsm) == 0 and not w.has("MOONMARK"))
	w = fresh()
	chk("the ultimate is her EXECUTE, 0 AP, with her own ending", str(fsm.hero_data["executionId"]) == "sk_althea_execute" and bool(sk("execute")["execution"]) and int(sk("execute")["apCost"]) == 0 and str(sk("execute")["landedFx"]) == "none")
	chk("no EXECUTE before the enemy is staggered", not fsm.mech.can_execute(fsm))
	cold = hit("execute")
	w = fresh(); w.moonwick = 5; fsm.player_hp = 100
	chk("the ultimate spends all 5 Moonwick for more damage", hit("execute") > roundi(float(cold) * 1.3) and w.moonwick == 0)
	chk("then a small heal and a Ward", fsm.player_hp == 100 + hp_share(num("execute", "heal", 0)) and w.shield == hp_share(num("execute", "ward", 0)))
	var tree: Dictionary = ((JSON.parse_string(FileAccess.get_file_as_string("res://data/skill_tree.json")) as Dictionary)["trees"] as Dictionary)[HERO] as Dictionary
	var free: Array = (tree["nodes"] as Array).filter(func(n: Variant) -> bool: return int((n as Dictionary)["cost"]["hellEmber"]) == 0)
	chk("her tree: 4 branches of 3, the first skill of the first 3 branches free, 6 slots", (tree["branches"] as Array).size() == 4 and (tree["nodes"] as Array).size() == 12 and free.map(func(n: Variant) -> String: return str((n as Dictionary)["skillId"])) == ["sk_althea_spark", "sk_althea_moonmark", "sk_althea_aegis"] and int(tree["maxLoadout"]) == 6)
	_gown()
	print("ALTHEATEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


## The gown (RigDrape): the short skirt is one with the long cloth, which waves only from below their seam; both legs keep together.
func _gown() -> void:
	var rig := CutoutRig.new()
	root.add_child(rig)
	chk("her rig loads", rig.load_rig("res://assets/sprites/units/hero_althea_cineris/rig/rig.json"))
	var turned: Array[String] = []
	var apart: Array[String] = []
	for clip: String in rig.meta["anims"] as Dictionary:
		for i: int in range(41):
			rig.seek(clip, rig.duration(clip) * float(i) / 40.0)
			if rig.joint("skirt_front").transform.get_rotation() != 0.0 or rig.joint("gown").transform.get_rotation() != 0.0: turned.append(clip)
			if maxf(absf(rig.joint("leg_back_lower").rotation_degrees), absf(rig.joint("leg_front_lower").rotation_degrees)) > 26.0: apart.append(clip)
	chk("the short skirt never turns against the gown %s" % str(turned.slice(0, 3)), turned.is_empty())
	chk("the crossed legs never come apart %s" % str(apart.slice(0, 3)), apart.is_empty())
	var hang: Dictionary = (rig.meta["drape"] as Dictionary)["gown"] as Dictionary
	chk("the gown hangs still down to the seam and waves in its own shader", float(hang["top"]) >= 6.0 and rig.sprite("gown").material is ShaderMaterial and rig.sprite("gown").has_meta("drape"))
	rig.free()
