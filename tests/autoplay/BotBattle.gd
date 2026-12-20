extends RefCounted
## The autoplay bot's choice on its turn: sometimes pause, sometimes hold a skill to read its details (the release
## must cast nothing), sometimes SKIP TURN, otherwise a skill: at random, or (a "hoarding" fight) basics until the
## dearest skill is affordable. Unaffordable skills are now tappable (they only pulse), so they get a small weight.
## EXECUTE (a staggered enemy, CombatMechHud) is usually taken.


static func cost(b: Button) -> int:
	return int(b.get_meta(&"ap_cost", 0))


static func decide(bot: RefCounted, hud: Node) -> void:
	var rng: RandomNumberGenerator = bot.get("rng")
	var hv: Variant = bot.get_meta(&"held_btn") if bot.has_meta(&"held_btn") else null   # a null default counts as "no default"
	if hv != null:
		if not is_instance_valid(hv):   # the skill bar was rebuilt during the hold: casting the freed button would error every tick
			bot.remove_meta(&"held_btn")
			return
		var held: Button = hv as Button
		if float(bot.get("t")) >= float(bot.get_meta(&"held_until", 0.0)):
			held.button_up.emit()
			held.pressed.emit()   # the release after a hold must not cast
			var fsm: BattleFSM = bot.get("_fsm") as BattleFSM
			if fsm != null and fsm.current_state != BattleFSM.State.PLAYER_DECISION:
				bot.get("checks").call("bad", "hold_release_cast", "releasing a held skill changed the state to %s" % BattleFSM.State.keys()[fsm.current_state])
			bot.call("count", "hold:released")
			bot.remove_meta(&"held_btn")
		return
	if float(bot.get("_act_cd")) > 0.0:
		return
	bot.set("_act_cd", rng.randf_range(0.15, 0.7))
	if rng.randf() < 0.01:
		var pm: PauseMenu = hud.get("_pause") as PauseMenu
		if pm != null and pm.button.is_visible_in_tree():
			bot.call("press", pm.button, "pause")
			return
	var btns: Array[Button] = bot.call("_buttons", hud.get("decision_box"), null)
	if btns.is_empty():
		return
	var skills: Array[Button] = btns.filter(func(b: Button) -> bool: return b.name != &"SkipTurnBtn" and b.name != &"ExecuteBtn")   # EXECUTE has no hold-to-read
	if rng.randf() < 0.05 and not skills.is_empty():
		var h: Button = skills[rng.randi() % skills.size()]
		h.button_down.emit()
		bot.set_meta(&"held_btn", h)
		bot.set_meta(&"held_until", float(bot.get("t")) + rng.randf_range(0.45, 1.2))
		bot.call("count", "hold:" + str(h.get_node_or_null("Row/Name").get("text") if h.get_node_or_null("Row/Name") != null else h.name))
		return
	if bool(bot.get("_hoard")) and not skills.is_empty():
		var ok: Array[Button] = skills.filter(func(b: Button) -> bool: return bool(b.get_meta(&"affordable", true)))
		ok.sort_custom(func(a: Button, b: Button) -> bool: return cost(a) > cost(b))
		var pick: Button = ok[0] if not ok.is_empty() and cost(ok[0]) >= 6 else (ok.back() if not ok.is_empty() else skills[0])
		bot.call("press", pick, "skill")
		return
	bot.call("press", bot.call("_weighted", btns, func(b: Button) -> float:
		if b.name == &"SkipTurnBtn":
			return 0.2
		if b.name == &"ExecuteBtn":
			return 6.0   # usually taken when the enemy is staggered, sometimes passed over for a normal skill
		return 2.0 if bool(b.get_meta(&"affordable", true)) else 0.1), "skill")
