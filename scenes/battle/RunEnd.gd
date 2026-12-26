class_name RunEnd
extends RefCounted
## What the EndScreen says at the end of a campaign run: won, lost, or the Second Wind offered before a fall. The modes write their own
## (TrialOverlay, AbyssOverlay, BountyOverlay, TreasureOverlay, BossRushOverlay, SurvivalOverlay).


## The run is won: everything it gives and the stage itself go into the save now, before the screen is read, so a game closed here has lost nothing.
static func victory(hud: BattleHUD) -> void:
	var em: Node = hud.get_tree().root.get_node_or_null("ExpeditionManager")
	if hud._won.is_empty():
		var last: bool = Ending.due(hud.fsm.stage_data, hud.get_tree().root.get_node("SaveManager").get("data")["progression"]["clearedStages"] as Dictionary)
		hud._drops = CombatFormula.roll_drops(hud.fsm.stage_data, StagePay.gear(bool(bonus_of(em).get("first", StagePay.is_first(hud.fsm.stage_data))), false))
		var found: Array = relics(bonus_of(em).get("relics", []) as Array)   # before they are granted: which are new
		hud._won = {"pay": hud.fsm.commit_victory_rewards(false, bonus_of(em), hud._drops), "relics": found}
		if last:   # the first win of the last stage: its ending, then the result
			Ending.play(hud, str(hud.fsm.hero_data.get("id", "")), hud.enemy_actor.get_parent() as CanvasItem).over.connect(victory.bind(hud))
			return
	var pay: Dictionary = hud._won["pay"] as Dictionary
	var first: bool = bool(pay.get("first", true))
	var items: Array = []
	items.append_array(hud._drops)
	items.append_array(hud._won["relics"] as Array)
	var online: bool = hud._is_online()
	var on: bool = em != null and str(em.get("mode")) == "STAGE" and (em.get("curses") as Array).is_empty() and next_of(hud) != Vector2i.ZERO   # a stage played under Curses is a visit: back Home
	var go: Array = [EndScreen.btn("NextStageBtn", "primary", "NEXT STAGE", hud._on_next_stage, {"icon": TorchBoard.sign_of(next_of(hud).x, next_of(hud).y)}), EndScreen.btn("ContinueBtn", "secondary", "RETURN HOME", hud._on_victory_continue)] if on \
		else [EndScreen.btn("ContinueBtn", "primary", "CONTINUE", hud._on_victory_continue)]
	hud.end_screen.open({"won": true, "title": "VICTORY", "loot": pay, "items": items, "buttons": [
		EndScreen.btn("DoubleLootBtn", "reward", "+1" if first else "", hud._trigger_rewarded_ad.bind("boss_double_loot"), {"lead": "ad" if not hud._double_loot_claimed else "check", "lead_text": "x2", "icon": "chest" if first else "coin", "off": hud._double_loot_claimed or not online})] + go})
	if hud._double_loot_claimed and hud.end_screen.loot != null: UiMotion.pulse(hud.end_screen.loot, 0.05)


## The ad was watched: the same again of what it doubles, and after a first win one more piece of gear, paid at once.
static func double(hud: BattleHUD) -> void:
	var sm: Node = hud.get_tree().root.get_node("SaveManager")
	var pay: Dictionary = hud._won["pay"] as Dictionary
	var bonus: Dictionary = hud.fsm.mech.victory_loot(hud.fsm, bonus_of(hud.get_tree().root.get_node_or_null("ExpeditionManager"))).merged({"first": pay["first"]}, true)
	var cleared: Dictionary = sm.get("data")["progression"]["clearedStages"]
	var once: Dictionary = CombatFormula.compute_victory_rewards(hud.fsm.stage_data, cleared, false, bonus)
	var twice: Dictionary = CombatFormula.compute_victory_rewards(hud.fsm.stage_data, cleared, true, bonus)
	for k: String in ["gold", "upgradeStones", "gems", "hellEmber"]:
		var more: int = int(twice[k]) - int(once[k])
		if more > 0: sm.call("add_currency", k, more, false)
		pay[k] = int(pay.get(k, 0)) + more
	for tid: String in CombatFormula.roll_drops(hud.fsm.stage_data, StagePay.gear(bool(pay["first"]), true) - StagePay.gear(bool(pay["first"]), false)):
		hud.get_tree().root.get_node("InventoryManager").call("add_equipment_instance", tid, 1, false)
		hud._drops.append(tid)
	sm.call("save_game")
	victory(hud)


## The stage after `ch`-`st`, or zero after the last one.
static func next_stage(dm: Node, ch: int, st: int) -> Vector2i:
	if dm == null or ch <= 0: return Vector2i.ZERO
	for at: Vector2i in [Vector2i(ch, st + 1), Vector2i(ch + 1, 1)]:
		if not (dm.call("get_stage", at.x, at.y) as Dictionary).is_empty(): return at
	return Vector2i.ZERO


static func next_of(hud: BattleHUD) -> Vector2i:
	return next_stage(hud.get_tree().root.get_node_or_null("DataManager"), int(hud.fsm.stage_data.get("chapter", 0)), int(hud.fsm.stage_data.get("stage", 0)))


static func defeat(hud: BattleHUD) -> void:
	hud.end_screen.open({"won": false, "title": "DEFEAT", "grow": true, "buttons": [
		EndScreen.btn("RetryBtn", "primary", "RETRY", hud._on_retry_pressed, {"icon": TorchBoard.sign_of(int(hud.fsm.stage_data.get("chapter", 1)), int(hud.fsm.stage_data.get("stage", 1)))}), EndScreen.home_btn(hud)]}, HeroStateFx.death_secs(hud.hero_actor))


static func revive(hud: BattleHUD) -> void:
	var em: Node = hud.get_tree().root.get_node_or_null("ExpeditionManager")
	var facts: Array = [{"cap": "HP", "text": "%d%%" % roundi(100.0 * float(hud.fsm.revive_hp()) / float(maxi(1, hud.fsm.player_max_hp)))}]
	if em != null and bool(em.get("active_run")): facts.append({"cap": "BLESSINGS KEPT", "text": str((em.get("active_blessings") as Array).size())})
	hud.end_screen.open({"won": false, "exp": false, "title": "DEFEATED?", "facts": facts, "buttons": [
		EndScreen.btn("ReviveAdBtn", "reward", "REVIVE", hud._trigger_rewarded_ad.bind("expedition_second_wind"), {"icon": "ad", "off": not hud._is_online()}),
		EndScreen.btn("GiveUpBtn", "secondary", "ACCEPT DEFEAT", func() -> void: hud.fsm.resolve_revive(false))]})


static func bonus_of(em: Node) -> Dictionary: return em.get("bonus_loot") as Dictionary if em != null and bool(em.get("active_run")) else {}


## Relics about to be granted, as the EndLoot wants them: the first of a kind is new, one more turns into Hell Ember.
static func relics(ids: Array) -> Array:
	var out: Array = []
	for i: int in ids.size(): out.append({"id": str(ids[i]), "ember": 0 if RelicVault.level(str(ids[i])) == 0 and ids.find(ids[i]) == i else RelicVault.duplicate_ember(str(ids[i]))})
	return out
