extends SceneTree
## Phase 3 (state and flow): run effects (Blessings, contract, mutators as data), the hero's state carried across expedition
## nodes, and the one-step reward after a won node (loot into the bag, Blessing cards, next node, one summary at the end).
##   godot --headless --path . -s tests/test_run.gd        (prints RUNTEST pass=N fail=M)
## Phase 2 (2026-12-21): the 12 small Blessings (none heals, a Max HP one gives room not HP), one pick a fight (no TAKE 2), Gilded Hand's gold, and
## the Ashen Crossroads numbers (Campfire 10%, Bonfire 20% + 3 AP, Altar 20%, Merchant 80 Gold + 2 AP).
var ok: int = 0
var bad: int = 0


func chk(name: String, cond: bool) -> void:
	if cond:
		ok += 1
	else:
		bad += 1
		print("FAIL ", name)


func _wait(sec: float) -> void:
	await create_timer(sec, true).timeout


func _fsm(sc: Node) -> BattleFSM:
	for n: Node in sc.find_children("*", "BattleFSM", true, false):
		return n as BattleFSM
	return null


func _bare_fsm(hero: String, ch: int, st: int) -> BattleFSM:
	var f := BattleFSM.new()
	f.auto_process = false
	root.add_child(f)
	f.start_battle(hero, ch, st)
	f.force_crit_override = 0
	return f


## One parry (`outcome`) in a fresh fight with the given blessings held: [AP gained, HP change].
func _parry_gain(dm: Node, ids: Array, outcome: String) -> Array:
	var f: BattleFSM = _bare_fsm("hero_hellfire_samurai", 1, 1)
	var held: Array = []
	for id: Variant in ids: held.append(dm.get_blessing(str(id)))
	f.run_fx = RunEffects.build(held, {}, "NONE")
	f.player_hp = 50
	f.player_ap = 2
	PlayerActionResolver.on_parry(f, outcome)
	var out: Array = [f.player_ap - 2, f.player_hp - 50]
	f.queue_free()
	return out


func _initialize() -> void:
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://test_run_tmp.dat"
	sm.reset_save()
	var dm: Node = root.get_node("DataManager")
	var em: Node = root.get_node("ExpeditionManager")

	# ---------------------------------------------------------------- run effects: stat bonuses
	var fx: RunEffects = RunEffects.build([dm.get_blessing("bl_iron_resolve"), dm.get_blessing("bl_keen_reflex"), dm.get_blessing("bl_iron_resolve")],
		{"id": "c", "parryPenaltyMs": 30, "enemyAtkMult": 1.4}, "NONE")
	var m: Dictionary = fx.mods()
	chk("bonuses sum: two Ashen Edge = +10% attack", is_equal_approx(float(m["atkPct"]), 0.10))
	chk("parry window: +8 blessing - 30 contract = -22 (an int)", typeof(m["parryWindowMs"]) == TYPE_INT and int(m["parryWindowMs"]) == -22)
	chk("the contract's enemy attack multiplier", is_equal_approx(fx.enemy_atk_mult(), 1.4))
	chk("sources are tagged", fx.effects.size() == 4 and str(fx.effects[3]["source"]) == "CONTRACT")
	chk("Poison Miasma is a data mutator", not (dm.get_mutator("POISON_MIASMA") as Dictionary).is_empty() and (dm.get_mutator("NONE") as Dictionary).is_empty())
	chk("no blessing carries the old parry stat keys", dm.get_all_blessings().all(func(b: Dictionary) -> bool: return not (b["bonuses"] as Dictionary).has("parryHealPct") and not (b["bonuses"] as Dictionary).has("parryBonusAp")))

	# ---------------------------------------------------------------- the 12 blessings: small, none heals
	var bls: Array[Dictionary] = dm.get_all_blessings()
	chk("12 blessings, 4 of each rarity", bls.size() == 12 and ["COMMON", "RARE", "EPIC"].all(func(r: String) -> bool: return bls.filter(func(b: Dictionary) -> bool: return str(b["rarity"]) == r).size() == 4))
	chk("Blood Chalice, Sanctified Guard, Vampiric Covenant, Aegis of Cinders are gone", ["bl_crimson_thirst", "bl_ember_parry", "bl_undying_covenant", "bl_infernal_aegis"].all(func(id: String) -> bool: return (dm.get_blessing(id) as Dictionary).is_empty()))
	chk("no blessing drains, heals or lifesteals (no lifestealRatio bonus, no healMaxHpPct trigger)", bls.all(func(b: Dictionary) -> bool: return not (b["bonuses"] as Dictionary).has("lifestealRatio") and (b.get("triggers", []) as Array).all(func(t: Dictionary) -> bool: return not t.has("healMaxHpPct") and not t.has("loseMaxHpPct"))))
	var small: Dictionary = {"atkPct": 0.15, "defPct": 0.15, "maxHpPct": 0.15, "critRate": 0.15, "critDamage": 0.15, "goldPct": 0.15, "breakMult": 0.15, "parryWindowMs": 20}
	chk("every bonus is small (at most 15%, 20 ms of Parry window)", bls.all(func(b: Dictionary) -> bool: return (b["bonuses"] as Dictionary).keys().all(func(k: String) -> bool: return small.has(k) and float((b["bonuses"] as Dictionary)[k]) <= float(small[k]) + 0.0001)))
	chk("a rarity is a step up: the Attack blessings are +5% COMMON, +12% EPIC", is_equal_approx(float(dm.get_blessing("bl_iron_resolve")["bonuses"]["atkPct"]), 0.05) and is_equal_approx(float(dm.get_blessing("bl_eclipse_sovereign")["bonuses"]["atkPct"]), 0.12))
	var st_mods: Dictionary = RunEffects.build([dm.get_blessing("bl_stone_heart"), dm.get_blessing("bl_gilded_hand")], {}, "NONE").mods()
	chk("Stoneheart +8% Max HP and Gilded Hand +8% Gold are plain bonuses", is_equal_approx(float(st_mods["maxHpPct"]), 0.08) and is_equal_approx(float(st_mods["goldPct"]), 0.08))
	var plain: Dictionary = {"maxHp": 1000, "attack": 100, "defense": 50, "critRate": 0.1, "critDamage": 1.5, "parryWindowMs": 200, "breakDamageMult": 1.0}
	chk("Stoneheart gives the bar more room (1000 -> 1080)", int(CombatFormula.apply_blessing_modifiers(plain, st_mods)["maxHp"]) == 1080)

	# ---------------------------------------------------------------- run effects: triggers (mutator)
	var f: BattleFSM = _bare_fsm("hero_hellfire_samurai", 2, 1)   # a Poison Miasma stage
	chk("a single battle picks up the stage mutator", f.run_fx.mutator == "POISON_MIASMA" and f.run_fx.effects.size() == 1)
	f.player_hp = f.player_max_hp
	var hp0: int = f.player_hp
	f.run_fx.fire("turn_start", f, {"player": true})
	chk("miasma: -2% Max HP at the hero's turn start", f.player_hp == hp0 - maxi(1, roundi(float(f.player_max_hp) * 0.02)))
	var hp1: int = f.player_hp
	f.run_fx.fire("turn_start", f, {"player": false})
	chk("miasma: nothing on the enemy's turn", f.player_hp == hp1)
	f.player_hp = 1
	f.run_fx.fire("turn_start", f, {"player": true})
	chk("miasma never kills (stops at 1 HP)", f.player_hp == 1)
	f.player_hp = 100
	(f._statuses["player"] as Array).append({"type": "BURN", "damagePerTurn": 10, "duration": 2})
	f.current_state = BattleFSM.State.ENEMY_HIT_RESOLVE
	PlayerActionResolver.on_parry(f, "PARRY")
	chk("miasma: a plain parry gives back what a turn takes and cleanses nothing", f.player_hp == 100 + maxi(1, roundi(float(f.player_max_hp) * 0.02)) and (f._statuses["player"] as Array).size() == 1)
	f.player_hp = 100
	PlayerActionResolver.on_parry(f, "PERFECT_PARRY")
	chk("miasma: a perfect parry cleanses and heals 5%", (f._statuses["player"] as Array).is_empty() and absi(f.player_hp - 100 - roundi(float(f.player_max_hp) * 0.05)) <= 1)
	f.queue_free()

	# ---------------------------------------------------------------- run effects: triggers (blessings)
	var base_plain: Array = _parry_gain(dm, [], "PARRY")   # [AP gained, HP change] of one parry with the blessings given (a fresh fight each)
	var base_perfect: Array = _parry_gain(dm, [], "PERFECT_PARRY")
	chk("Pulse Conduit: a plain parry gives no extra AP", int(_parry_gain(dm, ["bl_surging_spirit"], "PARRY")[0]) == int(base_plain[0]))
	chk("Pulse Conduit: a PERFECT parry gives +1 AP", int(_parry_gain(dm, ["bl_surging_spirit"], "PERFECT_PARRY")[0]) == int(base_perfect[0]) + 1)
	chk("Spirit Surge: every parry gives +1 AP (plain and perfect)", int(_parry_gain(dm, ["bl_spirit_surge"], "PARRY")[0]) == int(base_plain[0]) + 1 and int(_parry_gain(dm, ["bl_spirit_surge"], "PERFECT_PARRY")[0]) == int(base_perfect[0]) + 1)
	chk("Spirit Surge + Pulse Conduit: a perfect parry gives +2 AP", int(_parry_gain(dm, ["bl_spirit_surge", "bl_surging_spirit"], "PERFECT_PARRY")[0]) == int(base_perfect[0]) + 2)
	chk("Spirit Surge: +6 ms Parry window", int(RunEffects.build([dm.get_blessing("bl_spirit_surge")], {}, "NONE").mods()["parryWindowMs"]) == 6)
	chk("no blessing heals on a parry (HP after a perfect parry is the HP before)", bls.all(func(b: Dictionary) -> bool: return int(_parry_gain(dm, [str(b["id"])], "PERFECT_PARRY")[1]) == int(base_perfect[1])))

	# ---------------------------------------------------------------- carry across nodes
	em.call("start_stage_expedition", 1, 3)   # N, N, E, ELITE, R, BOSS
	chk("a new run carries nothing", (em.call("carry_for_next_node") as Dictionary).is_empty())
	f = BattleFSM.new()
	f.auto_process = false
	root.add_child(f)
	f.start_expedition_node("hero_hellfire_samurai", em.get("stage_data"), em.call("get_current_node"), em.call("run_effects"), em.call("carry_for_next_node"), false)
	var k: KarmaCombat = f.karma
	chk("first node starts fresh (full HP, Ash)", f.player_hp == f.player_max_hp and k.stance == KarmaCombat.Stance.ASH)
	var base_atk: int = int(f.player_stats["attack"])
	SkillEffects.on_cast({"id": "test_buff", "selfBuff": {"turns": 3, "atkPct": 0.2}}, f.player_stats, f._buffs, f._statuses["player"])
	var buffed_atk: int = int(f.player_stats["attack"])
	(f._statuses["player"] as Array).append({"type": "BLEED", "damagePerTurn": 7, "duration": 2})
	f.player_hp = 61
	f.player_ap = 7
	k.stance = KarmaCombat.Stance.PURGATORY
	k.shield = 2; k.shield_turns = 2; k.realm_turns = 2; k.body_turns = 3
	k.stacks = 6; k.mark_turns = 2; k.brittle_turns = 2
	em.call("record_battle_clear", f.player_hp, f.player_ap, RunCarry.capture(f))
	em.call("advance_to_next_node")
	chk("node 2 is a battle", str((em.call("get_current_node") as Dictionary).get("type")) == "BATTLE")
	f.start_expedition_node("hero_hellfire_samurai", em.get("stage_data"), em.call("get_current_node"), em.call("run_effects"), em.call("carry_for_next_node"), false)
	k = f.karma
	# the next node opens with the hero's next turn, so everything counts down once, as in any turn: the bleed bites (-7),
	# the buff 3 -> 2 turns, the shield 2 -> 1, the realm 2 -> 1, Undying Flame 3 -> 2
	chk("HP and AP carry (the bleed ticks once at the turn start)", f.player_hp == 61 - 7 and f.player_ap == 7)
	chk("the buff carries with its turns and its attack", f._buffs.size() == 1 and int((f._buffs[0] as Dictionary)["turns"]) == 2 and int(f.player_stats["attack"]) == buffed_atk and buffed_atk > base_atk)
	chk("statuses on the hero carry with their turns", (f._statuses["player"] as Array).size() == 1 and int((f._statuses["player"][0] as Dictionary)["duration"]) == 1)
	chk("stance, shield, realm and Undying Flame carry", k.stance == KarmaCombat.Stance.PURGATORY and k.shield == 2 and k.shield_turns == 1 and k.realm_turns == 1 and k.body_turns == 2)
	chk("what was on the old enemy is gone", k.stacks == 0 and k.mark_turns == 0 and k.brittle_turns == 0 and (f._statuses["enemy"] as Array).is_empty())
	# the buff is not counted twice: carrying again keeps the same attack
	em.call("record_battle_clear", f.player_hp, f.player_ap, RunCarry.capture(f))
	em.call("advance_to_next_node")   # EVENT
	em.call("advance_to_next_node")   # ELITE
	f.start_expedition_node("hero_hellfire_samurai", em.get("stage_data"), em.call("get_current_node"), em.call("run_effects"), em.call("carry_for_next_node"), false)
	chk("a carried buff is applied once, not stacked", int(f.player_stats["attack"]) == buffed_atk and f._buffs.size() == 1)
	chk("the bag: 2 of 4 battles' share of the stage loot", (em.call("bag_totals") as Dictionary)["gold"] == roundi(float((em.get("stage_data")["rewards"] as Dictionary)["gold"]) * StagePay.mult("gold", true) * 0.5))
	em.call("record_battle_clear", f.player_hp, f.player_ap, RunCarry.capture(f))
	chk("an elite's stones (data) and Hell Ember go into the bag", int((em.get("bonus_loot") as Dictionary)["upgradeStones"]) == roundi(float(Economy.elite_stones()) * StagePay.mult("stones", true)) and int((em.get("bonus_loot") as Dictionary).get("hellEmber", 0)) > 0)
	em.call("start_stage_expedition", 1, 3)
	chk("a new run drops the carry and the bag", (em.call("carry_for_next_node") as Dictionary).is_empty() and int((em.call("bag_totals") as Dictionary)["gold"]) == 0)
	f.queue_free()

	# ---------------------------------------------------------------- Gilded Hand: +8% Gold on the battles won after the pick (a stage run)
	em.call("start_stage_expedition", 1, 3)
	var stage_gold: float = float(((em.get("stage_data") as Dictionary)["rewards"] as Dictionary)["gold"]) * StagePay.mult("gold", true)   # a first win
	var shares: float = float(em.call("battle_node_count"))
	em.call("record_battle_clear", 100, 3, {})
	chk("no Gilded Hand: a cleared battle adds nothing to the bag's bonus gold", int((em.get("bonus_loot") as Dictionary)["gold"]) == 0)
	em.call("add_blessing", "bl_gilded_hand")
	em.call("record_battle_clear", 100, 3, {})
	chk("Gilded Hand: the next battle adds 8%% of its gold share (%d)" % int((em.get("bonus_loot") as Dictionary)["gold"]), int((em.get("bonus_loot") as Dictionary)["gold"]) == roundi(stage_gold * 0.08 / shares) and roundi(stage_gold * 0.08 / shares) > 0)
	em.call("add_blessing", "bl_gilded_hand")
	em.set("bonus_loot", {"gold": 0, "upgradeStones": 0, "standardKeys": 0})
	em.call("record_battle_clear", 100, 3, {})
	chk("two Gilded Hands: 16% of the share", int((em.get("bonus_loot") as Dictionary)["gold"]) == roundi(stage_gold * 0.16 / shares))
	em.call("start_abyss", 1)
	var seen: Dictionary = {}
	for bl: Variant in em.call("roll_blessing_choices", 12, "COMMON"): seen[str((bl as Dictionary)["id"])] = true
	chk("the Abyss (no gold bonus there) never offers Gilded Hand, the other 11 blessings stay", not seen.has("bl_gilded_hand") and seen.size() == 11)
	em.call("start_stage_expedition", 1, 3)
	var seen2: Dictionary = {}
	for bl: Variant in em.call("roll_blessing_choices", 12, "COMMON"): seen2[str((bl as Dictionary)["id"])] = true
	chk("a stage run offers all 12", seen2.size() == 12)

	# ---------------------------------------------------------------- the Ashen Crossroads and the pre-boss sanctuary: no healing of note
	var cx: Dictionary = dm.get_expedition_crossroads()
	chk("the numbers are data: Campfire 10%, Bonfire 20% + 3 AP, Altar 20% of current HP, Merchant 80 Gold + 2 AP", is_equal_approx(float(cx["campfireHealPct"]), 0.10) and is_equal_approx(float(cx["bonfireHealPct"]), 0.20) and int(cx["bonfireAp"]) == 3 and is_equal_approx(float(cx["altarHpCostPct"]), 0.20) and int(cx["merchantGold"]) == 80 and int(cx["merchantAp"]) == 2)
	var labels: Array = []
	for ch: Variant in (dm.get_expedition_events()[0] as Dictionary)["choices"] as Array: labels.append(str((ch as Dictionary)["label"]))
	chk("the event's labels say the same", labels == ["Campfire Rest (+10% Max HP)", "Sacred Bonfire [AD] (+20% HP, +3 AP)", "Cursed Altar (-20% HP -> EPIC Blessing)", "Merchant (80 Gold -> RARE Blessing + 2 AP)"])
	em.set("persistent_hp", 100); em.set("persistent_ap", 2)
	var camp: Dictionary = em.call("apply_campfire", 400, 10, false)
	chk("Campfire: +10% Max HP (100 -> 140), no AP", int(camp["hp"]) == 140 and int(camp["ap"]) == 2 and int(em.get("persistent_hp")) == 140)
	var fire: Dictionary = em.call("apply_campfire", 400, 10, true)
	chk("Sacred Bonfire: +20% Max HP (140 -> 220) and +3 AP (2 -> 5), no full heal", int(fire["hp"]) == 220 and int(fire["ap"]) == 5)
	em.set("persistent_hp", 390); em.set("persistent_ap", 9)
	fire = em.call("apply_campfire", 400, 10, true)
	chk("... never past Max HP or Max AP", int(fire["hp"]) == 400 and int(fire["ap"]) == 10)
	em.set("persistent_hp", -1); em.set("persistent_ap", -1)
	camp = em.call("apply_campfire", 400, 10, false)
	chk("a run with no HP carried yet starts from full: the Campfire changes nothing", int(camp["hp"]) == 400)
	em.set("persistent_hp", 300)
	var n_bl: int = (em.get("active_blessings") as Array).size()
	var alt: Dictionary = em.call("apply_cursed_altar", 400)
	chk("Cursed Altar: -20% of current HP (300 -> 240) for an EPIC Blessing", int(alt["hp"]) == 240 and str((alt["blessing"] as Dictionary)["rarity"]) == "EPIC" and (em.get("active_blessings") as Array).size() == n_bl + 1)
	em.set("persistent_hp", 1)
	chk("... never below 1 HP", int((em.call("apply_cursed_altar", 400) as Dictionary)["hp"]) == 1)
	var gold_now: int = int(sm.call("get_currency", "gold"))
	if gold_now > 0: sm.call("spend_currency", "gold", gold_now)
	em.set("persistent_ap", 2); n_bl = (em.get("active_blessings") as Array).size()
	chk("Merchant: without 80 Gold nothing is sold", not bool((em.call("apply_merchant", 10) as Dictionary)["bought"]) and (em.get("active_blessings") as Array).size() == n_bl and int(em.get("persistent_ap")) == 2)
	sm.call("add_currency", "gold", 100)
	var mer: Dictionary = em.call("apply_merchant", 10)
	chk("Merchant: 80 Gold buys a RARE (or better) Blessing and +2 AP", bool(mer["bought"]) and int(sm.call("get_currency", "gold")) == 20 and int(mer["ap"]) == 4 and str((mer["blessing"] as Dictionary)["rarity"]) in ["RARE", "EPIC"] and (em.get("active_blessings") as Array).size() == n_bl + 1)
	em.call("start_stage_expedition", 1, 3)

	# ---------------------------------------------------------------- the reward step in the real battle scene
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	em.call("start_stage_expedition", 1, 3)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc)
	current_scene = sc
	for i: int in range(40):
		await process_frame
	var fsm: BattleFSM = _fsm(sc)
	var hud: BattleHUD = sc.get_node("HUD") as BattleHUD
	var ov: ExpeditionOverlay = hud.get("_exp_overlay") as ExpeditionOverlay
	var sheet: RewardSheet = ov.find_child("RewardSheet", true, false) as RewardSheet
	chk("scene, overlay and sheet are there", fsm != null and ov != null and sheet != null and not sheet.visible)
	fsm.player_hp = 77
	fsm.enemy_hp = 0
	fsm._enter_post_action_check()
	await process_frame
	chk("a won node shows no victory dialog", fsm.current_state == BattleFSM.State.BATTLE_VICTORY and not (hud.get("modal_overlay") as Control).visible)
	await _wait(0.15)
	var flying: int = 0
	for n: Node in ov.get_children():
		if n is TextureRect: flying += 1
	chk("loot icons fly from the enemy", flying >= 2)
	await _wait(0.5)
	chk("the Blessing cards are up (no full-screen dialog)", sheet.visible and not (ov.get("_board") as EventBoard).is_open())
	var cards: Array[Button] = []
	for n: Node in sheet.find_children("Bless_*", "Button", true, false):
		cards.append(n as Button)
	chk("three cards, each a big touch target", cards.size() == 3 and cards.all(func(b: Button) -> bool: return b.size.y >= 300.0))
	chk("one pick a fight: the title asks for one", (sheet.get("_title") as Label).text == "CHOOSE A BLESSING")
	await _wait(0.6)
	var bag: Dictionary = ov.get("_bag")
	chk("the bag shows the node's share once the loot lands", (bag["gold"] as Label).text == str(int((em.call("bag_totals") as Dictionary)["gold"])) and int((em.call("bag_totals") as Dictionary)["gold"]) > 0)
	var before_bl: int = (em.get("active_blessings") as Array).size()
	var max_before: int = fsm.player_max_hp
	var pool3: Array[Dictionary] = [dm.get_blessing("bl_stone_heart"), dm.get_blessing("bl_iron_resolve"), dm.get_blessing("bl_keen_reflex")]   # a Max HP Blessing on purpose: it must not heal
	ov.set("_blessing_choices", pool3)
	ov.call("_render_blessing_modal", false)
	await _wait(0.4)
	var stone_card: Button = sheet.find_child("Bless_bl_stone_heart", true, false) as Button
	chk("the cards show the three we dealt", stone_card != null and sheet.find_child("Bless_bl_iron_resolve", true, false) != null)
	stone_card.pressed.emit()
	await _wait(0.6)
	chk("a tap picks the Blessing", (em.get("active_blessings") as Array).size() == before_bl + 1)
	chk("... and the next node starts at once with the HP carried as it was (%d, expected 77): Stoneheart gives room, not HP (Max HP %d -> %d)" % [fsm.player_hp, max_before, fsm.player_max_hp], int(em.get("node_index")) == 1 and fsm.current_state == BattleFSM.State.PLAYER_DECISION and fsm.player_hp == 77 and fsm.player_max_hp > max_before)
	chk("the sheet is gone", not sheet.visible)

	# an elite pick: one pick, no TAKE 2; a Blood Contract's guaranteed EPIC makes all three EPIC
	var mon: Node = root.get_node("MonetizationManager")
	ov.call("_open_blessing_picker", "ELITE", false)
	await _wait(0.5)
	cards.clear()
	for n: Node in sheet.find_children("Bless_*", "Button", true, false): cards.append(n as Button)
	var reroll: SlateButton = sheet.find_child("Reroll", true, false) as SlateButton
	chk("an elite pick: three cards, RARE or better, one pick (no TAKE 2 button, only the reroll)", cards.size() == 3 and (sheet.get("_title") as Label).text == "CHOOSE A BLESSING" and reroll != null and (sheet.get("_ads") as Node).get_child_count() == 1)
	chk("... RARE or better", (ov.get("_blessing_choices") as Array).all(func(b: Dictionary) -> bool: return str(b["rarity"]) in ["RARE", "EPIC"]))
	ov.call("_open_blessing_picker", "ELITE", true)
	chk("a guaranteed EPIC: all three cards are EPIC", (ov.get("_blessing_choices") as Array).size() == 3 and (ov.get("_blessing_choices") as Array).all(func(b: Dictionary) -> bool: return str(b["rarity"]) == "EPIC"))
	await _wait(0.5)
	# the reroll ad: no pick while it plays, once a popup, and a late reward does not reopen the cards on the next node
	cards.clear()
	for n: Node in sheet.find_children("Bless_*", "Button", true, false): cards.append(n as Button)
	var held_bl: int = (em.get("active_blessings") as Array).size()
	ov.call("_request_ad", "blessing_reroll")
	cards[0].pressed.emit()
	await _wait(0.1)
	chk("no pick while the reroll ad plays", (em.get("active_blessings") as Array).size() == held_bl)
	await _wait(float(mon.get("mock_ad_delay_sec")) + 0.3)
	reroll = sheet.find_child("Reroll", true, false) as SlateButton
	chk("reroll: three new cards, still one pick, and the reroll is spent for this popup", sheet.visible and (sheet.get("_title") as Label).text == "CHOOSE A BLESSING" and (ov.get("_blessing_choices") as Array).size() == 3 and reroll != null and reroll.disabled)
	ov.set("_pending_ad", "blessing_reroll")
	ov.call("_step_to_next_node")
	await _wait(0.4)
	root.get_node("EventBus").emit_signal("ad_reward_granted", "blessing_reroll")
	await _wait(0.3)
	chk("a late reroll reward does not reopen the Blessings: the Crossroads stay", sheet.find_children("Bless_bl_*", "Button", true, false).is_empty() and sheet.find_child("Bless_campfire", true, false) != null)

	# the step ended on node 2, the Crossroads: its cards say the data's numbers; the pre-boss sanctuary offers the same rests and its RARE Blessing
	ov.call("_show_event_modal", false)
	await _wait(0.5)
	var said: Array[String] = _said(sheet)
	chk("the Crossroads: Campfire +10%, Bonfire +20% and +3 AP, Altar -20%, Merchant 80 Gold and +2 AP", said.size() == 4 and said[0].contains("Campfire") and said[0].contains("+10% HP") and said[1].contains("+20% HP") and said[1].contains("+3 AP") and said[1].contains("AD") and said[2].contains("-20% HP") and said[2].contains("EPIC") and said[3].contains("80") and said[3].contains("RARE") and said[3].contains("+2 AP"))
	chk("... in the battle's panel, the field in view", sheet.visible and not (ov.get("_board") as EventBoard).is_open())
	ov.call("_show_event_modal", true)
	await _wait(0.5)
	said = _said(sheet)
	chk("the pre-boss sanctuary: the same Campfire and Bonfire, then the Whetstone's RARE Blessing", said.size() == 3 and said[0].contains("+10% HP") and said[1].contains("+20% HP") and said[2].contains("Whetstone") and said[2].contains("RARE"))
	# the ad of the Bonfire comes to nothing: the other cards can be tapped again
	(sheet.find_child("Bless_bonfire", true, false) as Button).pressed.emit()
	chk("no other choice while the ad plays", not sheet.is_open())
	root.get_node("EventBus").emit_signal("ad_failed_or_closed", "campfire_overcharge")
	chk("... and the cards are free again when it was closed", sheet.is_open())
	# a Blood Contract: signed by its card, declined by the last one
	ov.call("_show_contract_modal", "ELITE")
	await _wait(0.5)
	said = _said(sheet)
	chk("the Blood Contract: Greed pays a Key and x1.5 Gold for +25% ATK, Razor Edge an EPIC Blessing for +20% ATK and 20 ms, and a way past", said.size() == 3 and said[0].contains("Greed") and said[0].contains("+1") and said[0].contains("x1.5 Gold") and said[0].contains("+25%") and said[1].contains("EPIC") and said[1].contains("x1.5 Stones") and said[1].contains("+20%") and said[1].contains("-20ms") and said[2].contains("Decline"))
	var contract0: Dictionary = (em.get("active_contract") as Dictionary).duplicate()
	(sheet.find_child("Bless_ct_razor_oath", true, false) as Button).pressed.emit()
	await _wait(0.6)
	chk("a tap signs it and the fight starts", str((em.get("active_contract") as Dictionary).get("id", "")) == "ct_razor_oath" and not sheet.visible)
	em.set("active_contract", contract0)

	# the last node: the victory card is the run's one summary
	em.set("node_index", (em.get("nodes") as Array).size() - 1)
	fsm.enemy_hp = 0
	fsm.current_state = BattleFSM.State.PLAYER_ACTION
	fsm._enter_post_action_check()
	await _wait(0.2)
	chk("the final node shows the summary card", hud.end_screen.is_visible_in_tree() and hud.end_screen.title_lbl.text == "VICTORY" and not sheet.visible)
	await _wait(4)
	var under: Array[String] = []
	for n: Node in current_scene.find_children("*", "Button", true, false) if current_scene != null else hud.get_parent().find_children("*", "Button", true, false):
		var b: Button = n as Button
		if not b.is_visible_in_tree() or hud.end_screen.is_ancestor_of(b): continue
		var hit: Array[bool] = [false]
		var on: Callable = func() -> void: hit[0] = true
		b.button_down.connect(on)
		for down: bool in [true, false]:
			var ev := InputEventMouseButton.new()
			ev.button_index = MOUSE_BUTTON_LEFT; ev.pressed = down; ev.position = b.get_global_rect().get_center(); ev.global_position = ev.position
			root.push_input(ev, true)
			if down: await process_frame
			if hit[0]: break
		b.button_down.disconnect(on)
		if hit[0]: under.append(str(b.name))
	chk("no button of the fight can be tapped under the end screen %s" % str(under), under.is_empty())
	chk("... with its loot as tiles, no HUD of the fight under it", hud.end_screen.loot.find_child("Loot_gold", true, false) != null and hud.hero_card.get_parent_control().visibility_layer == 0)
	var im: Node = root.get_node("InventoryManager")
	var had: int = (im.call("get_inventory") as Array).size()
	hud._drops.clear(); hud._pending_ad_purpose = "boss_double_loot"
	hud._on_ad_reward_granted("boss_double_loot")
	chk("the ad doubles the loot and adds a piece of gear that is shown", hud._drops.size() == 1 and hud.end_screen.loot.find_child("Loot_" + hud._drops[0], true, false) != null and (hud.end_screen.find_child("DoubleLootBtn", true, false) as Button).disabled)
	var won: Array[String] = hud._drops.duplicate()
	var inv: Array = im.call("get_inventory") as Array
	chk("... and what was shown is what is paid", inv.size() == had + 1 and str((inv[-1] as Dictionary)["templateId"]) == won[0])

	print("RUNTEST pass=%d fail=%d" % [ok, bad])
	sm.save_path = "user://test_run_tmp.dat"
	quit(1 if bad > 0 else 0)


## All the words on each card of the sheet, in order.
func _said(sheet: RewardSheet) -> Array[String]:
	var out: Array[String] = []
	for c: Node in sheet.find_children("Bless_*", "Button", true, false):
		var t: String = ""
		for l: Node in c.find_children("*", "Label", true, false): t += (l as Label).text + " | "
		out.append(t)
	return out
