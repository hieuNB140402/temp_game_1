class_name RunEnd
extends RefCounted
## What the EndScreen says at the end of a campaign run: won, lost, or the Second Wind offered before a fall. The modes write their own
## (TrialOverlay, AbyssOverlay, BountyOverlay, TreasureOverlay, BossRushOverlay, SurvivalOverlay).


static func victory(hud: BattleHUD) -> void:
	var em: Node = hud.get_tree().root.get_node_or_null("ExpeditionManager")
	var cleared: Dictionary = hud.get_tree().root.get_node("SaveManager").get("data").get("progression", {}).get("clearedStages", {})
	var bonus: Dictionary = bonus_of(em)
	var pay: Dictionary = CombatFormula.compute_victory_rewards(hud.fsm.stage_data, cleared, hud._double_loot_claimed, bonus)
	var items: Array = []
	items.append_array(hud._drops)
	items.append_array(relics(bonus.get("relics", []) as Array))
	var online: bool = hud._is_online()
	var on: bool = em != null and str(em.get("mode")) == "STAGE" and (em.get("curses") as Array).is_empty() and next_of(hud) != Vector2i.ZERO   # a stage played under Curses is a visit: back Home
	var go: Array = [EndScreen.btn("NextStageBtn", "primary", "NEXT STAGE", hud._on_next_stage), EndScreen.btn("ContinueBtn", "secondary", "RETURN HOME", hud._on_victory_continue)] if on \
		else [EndScreen.btn("ContinueBtn", "primary", "CONTINUE", hud._on_victory_continue)]
	hud.end_screen.open({"won": true, "title": "VICTORY", "loot": pay, "items": items, "buttons": [
		EndScreen.btn("DoubleLootBtn", "reward", "+1", hud._trigger_rewarded_ad.bind("boss_double_loot"), {"lead": "ad" if not hud._double_loot_claimed else "check", "lead_text": "x2", "icon": "chest", "off": hud._double_loot_claimed or not online})] + go})
	if hud._double_loot_claimed and hud.end_screen.loot != null: UiMotion.pulse(hud.end_screen.loot, 0.05)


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
		EndScreen.btn("RetryBtn", "primary", "RETRY", hud._on_retry_pressed), EndScreen.home_btn(hud)]}, HeroStateFx.death_secs(hud.hero_actor))


static func revive(hud: BattleHUD) -> void:
	var em: Node = hud.get_tree().root.get_node_or_null("ExpeditionManager")
	var facts: Array = [{"cap": "HP", "text": "60%"}]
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
