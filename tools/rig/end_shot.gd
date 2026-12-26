extends "res://tools/rig/buttons_screens_base.gd"
## Every end of a run on the EndScreen (scenes/battle/EndScreen.gd): the campaign (won, doubled, Second Wind, lost) and the six modes.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/end_shot.gd -- <out dir> [campaign modes]
## A taller window is saved as it is (TALL=1).

var n: int = 0


func _tag() -> String: return "end"
func _groups() -> Array[String]: return ["campaign", "modes"] if not OS.has_environment("CAMPAIGN") else ["campaign"]


func shoot(shot_name: String) -> void:
	n += 1
	if not OS.has_environment("TALL"): snap(n, shot_name); return
	_cut_audit(shot_name)
	if DisplayServer.get_name() != "headless": root.get_viewport().get_texture().get_image().save_png("%s/%02d_%s.png" % [out, n, shot_name])


func fight(wait_decision: bool = true) -> BattleHUD:
	var sc: Node = await make_battle(40, wait_decision)
	return battle_hud(sc)


func fall(hud: BattleHUD) -> void:
	hud.fsm.enemy_hp = maxi(1, hud.fsm.enemy_max_hp * 23 / 100)
	hud.fsm.player_hp = 0
	hud.fsm.change_state(BattleFSM.State.BATTLE_DEFEAT)


func kill(hud: BattleHUD) -> void:
	hud.fsm.enemy_hp = 0
	hud.fsm._enter_post_action_check()


func last_node(ch: int, st: int, foe: String) -> void:
	em.call("start_stage_expedition", ch, st)
	var last: int = (em.get("nodes") as Array).size() - 1
	em.set("node_index", last); em.set("contract_prompted_for_node", last)
	((em.get("nodes") as Array)[last] as Dictionary)["enemyId"] = foe


func g_campaign() -> void:
	n = 0
	rich_save()
	last_node(2, 2, "enemy_malvok")
	var hud: BattleHUD = await fight()
	(em.get("bonus_loot") as Dictionary)["relics"] = ["rl_cursed_crown", "rl_soul_mirror"]
	seed(3)
	kill(hud)
	await _wait(120)
	shoot("won")
	(hud.end_screen.find_child("DoubleLootBtn", true, false) as Button).pressed.emit()
	await _wait(60)
	shoot("won_doubled")
	await _clean()
	last_node(2, 2, "enemy_malvok")   # won before: a little Gold and the experience
	hud = await fight()
	kill(hud)
	await _wait(120)
	shoot("won_again")
	(hud.end_screen.find_child("DoubleLootBtn", true, false) as Button).pressed.emit()
	await _wait(60)
	shoot("won_again_doubled")
	await _clean()
	rich_save()
	last_node(2, 2, "enemy_malvok")
	hud = await fight()
	hud.fsm.enemy_hp = hud.fsm.enemy_max_hp * 23 / 100
	hud.fsm.player_hp = 0
	hud.fsm._enter_post_action_check()
	await _wait(60)
	shoot("second_wind")
	hud.fsm.resolve_revive(false)
	await _wait(110)
	shoot("lost")
	Torches.store(); (sm.data["torches"] as Dictionary).merge({"left": 0, "part": 700}, true)
	(hud.end_screen.find_child("RetryBtn", true, false) as Button).pressed.emit()
	await _wait(30)
	shoot("lost_no_torch")


func g_modes() -> void:
	n = 10
	rich_save({"all_cleared": true})
	em.call("start_trial", 1)
	var hud: BattleHUD = await fight()
	kill(hud)
	await _wait(130)
	shoot("trial_won")
	await _clean()
	em.call("start_trial", 2)
	hud = await fight(); fall(hud)
	await _wait(100)
	shoot("trial_lost")
	await _clean()
	em.call("start_abyss", 7)
	hud = await fight()
	var ab: AbyssRun = em.get("abyss") as AbyssRun
	ab.banked["gold"] = 640; ab.banked["upgradeStones"] = 4; ab.stretch["gold"] = 210; ab.stretch["gems"] = 6
	fall(hud)
	await _wait(100)
	shoot("abyss_lost")
	(hud.end_screen.find_child("LeaveBtn", true, false) as Button).pressed.emit()
	await _wait(90)
	shoot("abyss_paid")
	await _clean()
	em.call("start_bounty", 0)
	hud = await fight()
	BountyOverlay.watch(hud._exp_overlay).conds.clear()
	kill(hud)
	await _wait(130)
	shoot("bounty_won")
	await _clean()
	em.call("start_bounty", 1)
	hud = await fight()
	BountyOverlay.watch(hud._exp_overlay)._break(Loc.t("Hit %d times: only %d hits were allowed.") % [4, 3])
	await _wait(120)
	shoot("bounty_failed")
	await _clean()
	em.call("start_bossrush", "NORMAL")
	hud = await fight(); fall(hud)
	await _wait(100)
	shoot("rush_lost")
	await _clean()
	em.call("start_bossrush", "NORMAL")
	hud = await fight()
	BossRushOverlay._cleared(hud._exp_overlay, (em.get("rush") as BossRushRun).finish(true))
	await _wait(100)
	shoot("rush_won")
	await _clean()
	em.call("start_survival")
	hud = await fight()
	var sr: SurvivalRun = em.get("survival") as SurvivalRun
	sr.cleared = 6; sr.wave = 7; sr.paid = {"gold": 400, "gems": 10}
	fall(hud)
	await _wait(100)
	shoot("survival_lost")
	await _clean()
	em.call("start_treasure", 2, 7)
	hud = await fight(false)
	hud.enemy_actor.visible = false   # the Keeper has fallen
	var tr: TreasureRun = em.get("treasure") as TreasureRun
	tr.bag()["gold"] = 900; tr.bag()["upgradeStones"] = 6
	tr.run["found"] = ["eq_katana_sr", "rl_cursed_crown"]
	TreasureOverlay.summary(hud._exp_overlay, true)
	await _wait(100)
	shoot("treasure_won")
