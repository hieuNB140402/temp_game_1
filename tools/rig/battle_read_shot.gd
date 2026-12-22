extends "res://tools/rig/buttons_screens_base.gd"
## The battle screen's reading aids (2026-12-23): status strips, their sheet, the hold card, the picture buttons, the colour cues.
##   BLADE_LANG=vi godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/battle_read_shot.gd -- <out dir> [aldric samurai althea cues hold]

func _tag() -> String: return "read"


func _groups() -> Array[String]: return ["aldric", "samurai", "althea", "cues", "hold"]


func _fight(hero: String, enemy: String) -> BattleHUD:
	rich_save({"both_heroes": true})
	(sm.data["roster"] as Dictionary)["selectedHeroId"] = hero
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	((em.get("nodes") as Array)[0] as Dictionary)["enemyId"] = enemy
	var hud: BattleHUD = battle_hud(await make_battle(48))
	await _wait(24)
	return hud


func _hold(hud: BattleHUD, sid: String, num: int, shot: String) -> void:
	var m: Dictionary = hud._skill_btn_map[sid]
	var b: Button = m["btn"] as Button
	SkillDetail.show_for(b, m["skill"], int(b.get_meta(&"ap_cost", m["cost"])), hud.fsm, SkillInfo.tree_desc(str(hud.fsm.hero_data["id"]), sid, self))
	await _wait(14)
	snap(num, shot)
	SkillDetail.hide_from(b)
	await _wait(8)


func g_aldric() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_malvok")
	snap(1, "aldric_clean")
	var b: BastionCombat = hud.fsm.mech.hero
	b.debuffs = {"ARMOR_BREAK": 2, "WEAK": 1}; b.shield = 120; b.shield_max = 120; b.shield_turns = 2; b.atk_up = 0.2; b.atk_turns = 2; b.counter_turns = 2
	(hud.fsm._statuses["enemy"] as Array).append({"type": "BLEED", "src": "bastion", "damagePerTurn": 5, "duration": 3})
	(hud.fsm._statuses["player"] as Array).append_array([{"type": "BLEED", "src": EnemyPassives.SRC, "damagePerTurn": 4, "duration": 3}, {"type": "MIASMA", "stacks": 3, "damagePerTurn": 0, "duration": 4}])
	await _wait(3)
	snap(2, "aldric_pop")
	await _wait(20)
	snap(3, "aldric_statuses")
	StatusSheet.open(hud, false)
	await _wait(14)
	snap(4, "aldric_sheet")
	(hud.get_node("StatusSheet") as Node).queue_free()
	for i: int in range(mini(3, hud._skill_btn_map.size())): await _hold(hud, str(hud._skill_btn_map.keys()[i]), 5 + i, "aldric_card_%d" % i)


func g_samurai() -> void:
	var hud: BattleHUD = await _fight("hero_hellfire_samurai", "enemy_malvok")
	var k: KarmaCombat = hud.fsm.karma
	k.stance = KarmaCombat.Stance.REALM; k.realm_turns = 3; k.shield = 2; k.shield_turns = 2; k.body_turns = 2; k.counter_last = true; k.mark_turns = 2; k.brittle_turns = 2; k.stacks = 4
	k.notify()
	(hud.fsm._statuses["player"] as Array).append_array([{"type": "BLEED", "src": EnemyPassives.SRC, "damagePerTurn": 4, "duration": 3}, {"type": "RUST", "damagePerTurn": 0, "healMult": 0.5, "duration": 3}, {"type": "WEAKEN", "dmgMult": 0.8, "duration": 3}, {"type": "MIASMA", "stacks": 3, "damagePerTurn": 0, "duration": 4}])
	await _wait(24)
	snap(11, "samurai_statuses")
	for i: int in range(1, mini(4, hud._skill_btn_map.size())): await _hold(hud, str(hud._skill_btn_map.keys()[i]), 11 + i, "samurai_card_%d" % i)


func g_althea() -> void:
	var hud: BattleHUD = await _fight("hero_althea_cineris", "enemy_gargoyle")
	var w: WardenCombat = hud.fsm.mech.hero as WardenCombat
	w.moonwick = 3; w.debuffs = {"MOONMARK": 2, "ENFEEBLE": 2, "FRACTURE": 1}; w.shield = 60; w.veil_turns = 2; w.atk_up = 0.2; w.atk_turns = 2
	await _wait(24)
	snap(21, "althea_statuses")
	StatusSheet.open(hud, true)
	await _wait(14)
	snap(22, "althea_sheet_enemy")
	(hud.get_node("StatusSheet") as Node).queue_free()
	for i: int in range(1, mini(4, hud._skill_btn_map.size())): await _hold(hud, str(hud._skill_btn_map.keys()[i]), 22 + i, "althea_card_%d" % i)


## A parry cue and a dodge cue, in the middle of the enemy's turn.
func g_cues() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_kobold_mage")
	var got: Dictionary = {}
	for turn: int in range(12):
		if got.size() == 2: break
		hud.fsm.player_hp = hud.fsm.player_max_hp
		hud.fsm.skip_turn()
		for i: int in range(400):
			await process_frame
			var hits: Array = hud.fsm.active_attack.get("hits", []) as Array
			if hud.fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and hud.fsm.hit_index < hits.size():
				var h: Dictionary = hits[hud.fsm.hit_index] as Dictionary
				var kind: String = "parry" if bool(h.get("canParry", true)) else "dodge"
				if not got.has(kind) and int(h["impactTimeMs"]) - hud.fsm._state_elapsed_ms < 160:
					got[kind] = true
					snap(31 if kind == "parry" else 32, "cue_" + kind)
			if hud.fsm.current_state == BattleFSM.State.PLAYER_DECISION and i > 20: break
	if got.size() < 2: missing("cue " + str(got.keys()))


## The card opening, frame by frame: it must never change its size or its place once it shows.
func g_hold() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_gargoyle")
	var m: Dictionary = hud._skill_btn_map.values()[1]
	SkillDetail.show_for(m["btn"], m["skill"], int(m["cost"]), hud.fsm, SkillInfo.tree_desc("hero_aldric_veyr", str(m["skill"]["id"]), self))
	var seen: Dictionary = {}
	for i: int in range(20):
		await process_frame
		var c: SkillDetail = SkillDetail._card_for(m["btn"])
		if c._panel.modulate.a > 0.0: seen["%s %s" % [c.position, c._panel.size]] = true
	print("CARD RECTS WHILE SHOWN: ", seen.keys())
