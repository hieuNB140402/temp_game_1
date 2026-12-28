extends SceneTree
## Headless tests for the Hellfire Samurai's "The Last Seal Keeper" mechanic (stances, Karma Fire, 12 skills, skill-tree migration).
##   godot --headless --path . -s tests/test_karma.gd        (prints KARMATEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
var last_impact: int = 0
var SKILLS: Array[String] = ["sk_karma_chain", "sk_karma_wave", "sk_karma_rush", "sk_karma_pyre", "sk_karma_guard", "sk_karma_absorb", "sk_karma_riposte", "sk_karma_body", "sk_karma_mark", "sk_karma_step", "sk_karma_sever", "sk_karma_realm"]


func chk(name: String, cond: bool) -> void:
	if cond:
		ok += 1
	else:
		bad += 1
		print("FAIL ", name)


## A fresh fight against the first stage's enemy with the hero's whole 12-skill list equipped, no crits, a huge enemy HP pool.
func fresh() -> void:
	if fsm != null:
		fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_battle("hero_hellfire_samurai", 1, 1)
	fsm.hero_data["skillIds"] = SKILLS.duplicate()
	fsm.force_crit_override = 0
	fsm.enemy_max_hp = 100000
	fsm.enemy_hp = 100000
	fsm.enemy_max_break = 1000000   # no break-stun: a stunned enemy skips its turn and would shift every turn-based check
	fsm.player_ap = 9


## Plays one player action up to the post-action check (the enemy turn has just begun, or the player decides again after an extra action); returns the damage the impact reported.
func act(skill_id: String) -> int:
	last_impact = 0
	chk("%s accepted" % skill_id, fsm.submit_player_action(skill_id))
	var guard: int = 0
	while fsm.current_state == BattleFSM.State.PLAYER_ACTION and guard < 100:
		fsm.step_combat(50)
		guard += 1
	return last_impact


func player_turn() -> void:
	# the enemy answers (nothing is parried: the hit timeouts resolve it) and the next player turn begins
	var guard: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and fsm.current_state != BattleFSM.State.BATTLE_DEFEAT and guard < 400:
		fsm.step_combat(100)
		guard += 1


func hit_player() -> void:
	fsm._apply_enemy_hit_to_player({"damageMultiplier": 1.0, "canParry": true})


func _initialize() -> void:
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://test_save_tmp.dat"
	sm.reset_save()
	var dm: Node = root.get_node("DataManager")
	root.get_node("EventBus").connect("player_action_impact", func(_n: String, dmg: int, _c: bool) -> void: last_impact = dmg)
	root.get_node("EventBus").connect("player_hit_landed", func(_d: int, _c: bool, _i: int, _n: int, total: int) -> void: last_impact = total)

	# ---------------------------------------------------------------- data
	var hero: Dictionary = dm.get_hero("hero_hellfire_samurai")
	chk("samurai has the karma mechanic and 4 start AP", str(hero.get("mechanic")) == "karma" and int((hero["baseStats"] as Dictionary)["startAp"]) == 4)
	for sid: String in SKILLS:
		chk("%s exists with a karma block" % sid, not dm.get_skill(sid).is_empty() and (dm.get_skill(sid) as Dictionary).has("karma"))
	chk("the 8 old samurai skills are gone", dm.get_skill("sk_hellfire_sear").is_empty() and dm.get_skill("sk_hellfire_naraka").is_empty())
	var tree: Dictionary = dm.get_skill_tree("hero_hellfire_samurai")
	var node_skills: Array = []
	for n: Variant in tree["nodes"] as Array:
		node_skills.append(str((n as Dictionary)["skillId"]))
	chk("the tree has the 12 skills, loadout 6", node_skills.size() == 12 and int(tree["maxLoadout"]) == 6 and SKILLS.all(func(s: String) -> bool: return node_skills.has(s)))

	# ---------------------------------------------------------------- start, AP, stances
	fresh()
	fsm.player_ap = int(fsm.player_stats["startAp"])
	chk("starts in Ash with 4 AP and no Karma Fire", fsm.karma != null and fsm.karma.stance == KarmaCombat.Stance.ASH and fsm.player_ap == 4 and fsm.karma.stacks == 0)
	var lost: int = act("sk_hellfire_basic")
	chk("basic attack: 2 hits dealt damage", lost > 0)
	chk("basic attack in Ash: +2 AP (4 -> 6), 1 Karma Fire", fsm.player_ap == 6 and fsm.karma.stacks == 1)
	fsm.player_ap = 5
	PlayerActionResolver.on_parry(fsm, "PARRY")
	chk("parry in Ash: +1 +1 AP", fsm.player_ap == 7)
	PlayerActionResolver.on_parry(fsm, "PERFECT_PARRY")
	chk("perfect parry in Ash: +2 +1 AP", fsm.player_ap == 9)
	fresh()
	fsm.karma.stance = KarmaCombat.Stance.INFERNO
	fsm.player_ap = 3
	var inferno_dmg: int = act("sk_hellfire_basic")
	chk("Inferno: basic gives +1 AP only and engraves 1+1", fsm.player_ap == 4 and fsm.karma.stacks == 2)
	fresh()
	fsm.force_crit_override = 0
	var ash_dmg: int = act("sk_hellfire_basic")
	chk("Inferno deals +35%% damage (%d vs %d)" % [inferno_dmg, ash_dmg], float(inferno_dmg) > float(ash_dmg) * 1.3 and float(inferno_dmg) < float(ash_dmg) * 1.4)
	fsm.karma.stance = KarmaCombat.Stance.INFERNO
	var hp0: int = fsm.player_hp
	hit_player()
	var taken_inferno: int = hp0 - fsm.player_hp
	fsm.player_hp = hp0
	fsm.karma.stance = KarmaCombat.Stance.PURGATORY
	hit_player()
	var taken_purg: int = hp0 - fsm.player_hp
	fsm.player_hp = hp0
	fsm.karma.stance = KarmaCombat.Stance.ASH
	hit_player()
	var taken_ash: int = hp0 - fsm.player_hp
	chk("incoming: Inferno +20%%, Purgatory -30%% (%d / %d / %d)" % [taken_inferno, taken_ash, taken_purg], float(taken_inferno) > float(taken_ash) * 1.1 and float(taken_purg) < float(taken_ash) * 0.8)
	fsm.player_hp = hp0

	# ---------------------------------------------------------------- Build 1: Mark -> Hellchain Slash -> Hellrend -> Netherworld Step
	fresh()
	fsm.player_ap = 4
	chk("Mark costs 2", fsm.skill_cost(dm.get_skill("sk_karma_mark")) == 2)
	act("sk_karma_mark")
	chk("Mark on a clean target: still the player's decision (extra action), AP 2", fsm.current_state == BattleFSM.State.PLAYER_DECISION and fsm.player_ap == 2 and fsm.karma.mark_turns == 2)
	var hp_pre_chain: int = fsm.enemy_hp
	act("sk_karma_chain")
	chk("Hellchain Slash from Ash with the mark: (2+1) x2 = 6 Karma Fire, Inferno stance, 0 AP", fsm.karma.stacks == 6 and fsm.karma.stance == KarmaCombat.Stance.INFERNO and fsm.player_ap == 0)
	chk("the mark is spent and the turn really ended (enemy turn)", fsm.karma.mark_turns == 0 and fsm.current_state != BattleFSM.State.PLAYER_DECISION)
	var per_stack: int = maxi(1, roundi(float(fsm.karma.cfg["burnPctAtk"]) * float(fsm.player_stats["attack"])))
	chk("Karma Fire burned the enemy at the start of its turn (6 stacks x %d)" % per_stack, hp_pre_chain - fsm.enemy_hp - last_impact == 6 * per_stack)
	player_turn()
	fsm.player_ap = 4
	var rush_dmg: int = act("sk_karma_rush")
	chk("Hellrend on 6 stacks refunds 2 AP (4 - 4 + 2)", fsm.player_ap == 2 and rush_dmg > 0)
	player_turn()
	fsm.player_ap = 4
	fsm.karma.stacks = 6
	act("sk_karma_step")
	chk("... its cut and its blast are one number", last_impact > 6 * roundi(float(fsm.karma.cfg["blastTrueDmgPerStackAtk"]) * float(fsm.player_stats["attack"])))
	chk("Netherworld Step on 6 stacks: +3 AP, stacks gone, marked again, back to Ash", fsm.player_ap == 3 and fsm.karma.stacks == 0 and fsm.karma.mark_turns == 2 and fsm.karma.stance == KarmaCombat.Stance.ASH)

	# ---------------------------------------------------------------- the extra action does not chain
	fresh()
	fsm.player_ap = 9
	act("sk_karma_mark")
	fsm.karma.mark_turns = 0
	fsm.karma.stacks = 0
	act("sk_karma_mark")
	chk("a second Mark on a clean target in the same turn ends the turn", fsm.current_state != BattleFSM.State.PLAYER_DECISION)

	# ---------------------------------------------------------------- stacks, bonuses, conditions
	fresh()
	act("sk_karma_wave")
	chk("Bloodfire Cross on 0 stacks: 2 Karma Fire, Ash", fsm.karma.stacks == 2 and fsm.karma.stance == KarmaCombat.Stance.ASH)
	player_turn()
	fsm.karma.stacks = 3
	act("sk_karma_wave")
	chk("... on 3+ stacks it engraves 3 (3 -> 6)", fsm.karma.stacks == 6)
	fresh()
	fsm.karma.stacks = 8
	act("sk_karma_pyre")
	chk("Heavenfire Descent: 5 stacks (capped at 9), Inferno, 7 AP spent", fsm.karma.stacks == 9 and fsm.karma.stance == KarmaCombat.Stance.INFERNO and fsm.player_ap == 2 and fsm.karma.brittle_turns == 0)
	player_turn()
	fsm.player_ap = 9
	var normal: int = act("sk_hellfire_basic")
	player_turn()
	fsm.player_ap = 9
	fsm.karma.stacks = 0
	act("sk_karma_pyre")
	chk("Heavenfire Descent in Inferno: Armor Break for 2 turns", fsm.karma.brittle_turns == 2)
	fresh()
	fsm.karma.stance = KarmaCombat.Stance.INFERNO
	var plain: int = act("sk_hellfire_basic")
	fresh()
	fsm.karma.stance = KarmaCombat.Stance.INFERNO
	fsm.karma.brittle_turns = 2
	var brittle_dmg: int = act("sk_hellfire_basic")
	chk("Armor Break is +25%% damage taken by the enemy (%d vs %d)" % [brittle_dmg, plain], float(brittle_dmg) > float(plain) * 1.2 and float(brittle_dmg) < float(plain) * 1.3 and normal > 0)
	fresh()
	fsm.karma.stance = KarmaCombat.Stance.INFERNO
	fsm.karma.stacks = 7
	fsm.enemy_shield = 3
	fsm.enemy_max_shield = 3
	var sever_open: int = act("sk_karma_sever")
	fresh()
	fsm.karma.stance = KarmaCombat.Stance.INFERNO
	fsm.karma.stacks = 6
	fsm.enemy_shield = 3
	fsm.enemy_max_shield = 3
	var sever_shielded: int = act("sk_karma_sever")
	chk("Soulsever in Inferno with 7 stacks ignores the shield and armour (%d vs %d)" % [sever_open, sever_shielded], float(sever_open) > float(sever_shielded) * 2.5)
	chk("... and does not consume the stacks, ends in Ash", fsm.karma.stacks >= 6 and fsm.karma.stance == KarmaCombat.Stance.ASH)

	# ---------------------------------------------------------------- Purgatory: shield, absorb, riposte, body
	fresh()
	act("sk_karma_guard")
	chk("Oni Guard: Purgatory, 1 shield layer, parry window widened", fsm.karma.stance == KarmaCombat.Stance.PURGATORY and fsm.karma.shield == 1 and int(fsm.player_stats["parryWindowMs"]) > 125)
	var php: int = fsm.player_hp
	hit_player()
	chk("the shield eats one hit", fsm.player_hp == php and fsm.karma.shield == 0)
	hit_player()
	chk("the next hit hurts (Purgatory -30%)", fsm.player_hp < php)
	fresh()
	fsm.player_hp = int(float(fsm.player_max_hp) * 0.4)
	var ap_before: int = fsm.player_ap
	act("sk_karma_guard")
	chk("Oni Guard below 60%% HP: +1 AP and a double shield", fsm.player_ap == ap_before - 2 + 1 and fsm.karma.shield == 2)
	fresh()
	fsm.karma.stacks = 5
	fsm.player_hp = 100
	act("sk_karma_absorb")
	chk("Ember Devour: 3 stacks absorbed, 25%% max HP healed", fsm.karma.stacks == 2 and fsm.player_hp == 100 + roundi(float(fsm.player_max_hp) * 0.0833 * 3.0))
	fresh()
	fsm.karma.stance = KarmaCombat.Stance.INFERNO
	fsm.karma.stacks = 4
	(fsm._statuses["player"] as Array).append({"type": "POISON", "damagePerTurn": 5, "duration": 3})
	var ap_abs: int = fsm.player_ap
	act("sk_karma_absorb")
	chk("... in Inferno it costs 0 AP and cleanses", fsm.player_ap == ap_abs and (fsm._statuses["player"] as Array).is_empty() and fsm.karma.stacks == 1)
	fresh()
	var riposte_cost_plain: int = fsm.skill_cost(dm.get_skill("sk_karma_riposte"))
	fsm.karma._counter_now = true
	fsm.karma.on_turn_start(true)
	chk("Reverse Scale after a Counterattack: 1 AP instead of 4 (%d)" % riposte_cost_plain, riposte_cost_plain == 4 and fsm.skill_cost(dm.get_skill("sk_karma_riposte")) == 1)
	act("sk_karma_riposte")
	chk("... engraves 3 and goes to Inferno", fsm.karma.stacks == 3 and fsm.karma.stance == KarmaCombat.Stance.INFERNO)
	fresh()
	act("sk_karma_body")
	var ehp: int = fsm.enemy_hp
	PlayerActionResolver.on_parry(fsm, "PARRY")
	chk("Oni Possession: a parry burns the enemy back and engraves 1", fsm.enemy_hp < ehp and fsm.karma.stacks == 1 and fsm.karma.stance == KarmaCombat.Stance.PURGATORY)

	# ---------------------------------------------------------------- Counterattack in Purgatory, realm
	fresh()
	fsm.karma.stance = KarmaCombat.Stance.PURGATORY
	fsm.karma.stacks = 3
	fsm.current_state = BattleFSM.State.PLAYER_COUNTERATTACK
	PlayerActionResolver.resolve(fsm, dm.get_skill("sk_hellfire_counter"), 1)
	chk("Counterattack in Purgatory doubles the stacks (3 -> 6)", fsm.karma.stacks == 6)
	fresh()
	act("sk_karma_realm")
	chk("Asura Realm: costs 9, both stances for 3 turns, 4 stacks", fsm.karma.stance == KarmaCombat.Stance.REALM and fsm.karma.realm_turns == 3 and fsm.karma.stacks == 4 and fsm.player_ap == 0)
	player_turn()
	fsm.player_ap = 9
	act("sk_karma_guard")
	chk("inside the realm a stance change is ignored (the shield still comes)", fsm.karma.stance == KarmaCombat.Stance.REALM and fsm.karma.shield >= 1)
	player_turn()
	fsm.player_ap = 9
	fsm.karma.stacks = 6
	act("sk_karma_step")
	chk("inside the realm Netherworld Step does not consume the stacks", fsm.karma.stacks >= 6)
	fsm.current_state = BattleFSM.State.PLAYER_COUNTERATTACK
	var hp_c: int = fsm.enemy_hp
	PlayerActionResolver.resolve(fsm, dm.get_skill("sk_hellfire_counter"), 1)
	chk("... and every Counterattack sets off a free blast", hp_c - fsm.enemy_hp > 6 * 30)
	fsm.current_state = BattleFSM.State.PLAYER_DECISION
	fsm.karma.on_turn_start(true)
	fsm.karma.on_turn_start(true)
	chk("the realm ends after its 3 turns: back to Ash", fsm.karma.stance == KarmaCombat.Stance.ASH and fsm.karma.realm_turns == 0)

	# ---------------------------------------------------------------- the split floor: it seals right after the blow, whatever the realm's turns
	var arena := Node2D.new()
	root.add_child(arena)
	var man := Node2D.new()
	arena.add_child(man)
	var ground := RealmFloor.new()
	arena.add_child(ground)
	var on_floor: Callable = func() -> int: return arena.find_children("*", "AnimatedSprite2D", true, false).size()
	ground.set_turns(3, man, man, true)
	await create_timer(1.15).timeout
	var sealing: int = on_floor.call()
	await create_timer(1.6).timeout
	chk("Asura Realm: the ground seals after the cast and nothing stays on it while the realm lasts", sealing == 1 and int(on_floor.call()) == 0 and RealmFloor.layer("floor").is_empty())
	ground.set_turns(2, man, man, true)    # the realm runs on
	ground.set_turns(0, man, man, true)
	ground.set_turns(2, man, man, false)   # carried into the next fight
	await create_timer(1.15).timeout
	chk("... only the cast splits it, not the turns that run out or are carried on", int(on_floor.call()) == 0)
	arena.free()

	# ---------------------------------------------------------------- shield refresh, new wave, cost / AP gates
	fresh()
	fsm.karma.stacks = 5
	chk("Karma Fire thins the phase-2 shield (3 layers, 5 stacks -> 2)", fsm.karma.shield_refresh(3) == 2 and fsm.karma.shield_refresh(0) == 0)
	fsm.karma.stance = KarmaCombat.Stance.INFERNO
	fsm._spawn_wave(0)
	chk("a new enemy resets the stacks on it; the stance stays on the hero", fsm.karma.stacks == 0 and fsm.karma.stance == KarmaCombat.Stance.INFERNO)
	fresh()
	fsm.player_ap = 8
	chk("a 9 AP skill cannot be cast with 8", not fsm.submit_player_action("sk_karma_realm"))
	chk("a hero without the mechanic gets none", KarmaCombat.create({"id": "hero_x"}) == null)

	# ---------------------------------------------------------------- skill-tree migration
	sm.reset_save()
	sm.data["skillTree"]["hero_hellfire_samurai"] = {"unlocked": ["n_grudge", "n_ward"], "loadout": ["sk_hellfire_grudge"]}
	var e0: int = sm.get_currency("hellEmber")
	var g0: int = sm.get_currency("gold")
	var stm: Node = root.get_node("SkillTreeManager")
	var refunded: Dictionary = stm.migrate("hero_hellfire_samurai")
	chk("old tree progress is refunded (5+15 Ember, 250+700 Gold)", int(refunded.get("hellEmber", -1)) == 20 and int(refunded.get("gold", -1)) == 950 and sm.get_currency("hellEmber") == e0 + 20 and sm.get_currency("gold") == g0 + 950)
	chk("... and the new tree starts clean with the whole first branch", stm.get_unlocked_skill_ids("hero_hellfire_samurai") == ["sk_karma_chain", "sk_karma_wave", "sk_karma_rush", "sk_karma_pyre"] and stm.get_loadout("hero_hellfire_samurai") == ["sk_karma_chain", "sk_karma_wave", "sk_karma_rush", "sk_karma_pyre"])
	chk("migration runs once", stm.migrate("hero_hellfire_samurai").is_empty())
	sm.add_currency("hellEmber", 200, false)
	sm.add_currency("gold", 9000, false)
	chk("tree order: Ember Devour needs Oni Guard first", not bool(stm.can_unlock("hero_hellfire_samurai", "n_absorb")["ok"]) and stm.unlock("hero_hellfire_samurai", "n_guard") and bool(stm.can_unlock("hero_hellfire_samurai", "n_absorb")["ok"]))

	# ---------------------------------------------------------------- effects wiring: karma_burn / last_blast, and the pilot skills' clips (docs/ai_specs/04)
	fresh()
	var burns: Array = []
	var bus: Node = root.get_node("EventBus")
	bus.connect("karma_burn", func(st: int, dmg: int) -> void: burns.append([st, dmg]))
	fsm.karma.stacks = 0
	fsm.karma.burn(fsm.player_stats)
	chk("no Karma Fire, no burn announced", burns.is_empty())
	fsm.karma.stacks = 4
	var burn_dmg: int = fsm.karma.burn(fsm.player_stats)
	chk("the burn is announced with its stacks and damage", burns.size() == 1 and int(burns[0][0]) == 4 and int(burns[0][1]) == burn_dmg and burn_dmg > 0)
	fresh()
	fsm.karma.stacks = 6
	act("sk_karma_step")
	chk("Netherworld Step records how many stacks it blasted (the effect needs it)", int(fsm.karma.snapshot()["last_blast"]) == 6 and fsm.karma.stacks == 0)
	for st: int in [KarmaCombat.Stance.ASH, KarmaCombat.Stance.INFERNO, KarmaCombat.Stance.REALM]:   # nothing to set off: the cut lands all the same (once it did nothing at all)
		fresh()
		fsm.karma.stance = st as KarmaCombat.Stance; fsm.karma.stacks = 0
		var hp_s: int = fsm.enemy_hp
		act("sk_karma_step")
		chk("Netherworld Step without Karma Fire still cuts (%d HP), and engraves none" % (hp_s - fsm.enemy_hp), hp_s > fsm.enemy_hp and fsm.karma.stacks == 0)
	var rig: Dictionary = (JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/units/hero_hellfire_samurai/rig/rig.json")) as Dictionary)["anims"] as Dictionary
	for nm: String in ["idle", "telegraph", "hurt", "parry_dodge"]:   # the katana is in the scabbard: both of its blades ("blade", "blade_in") must be hidden the whole clip
		var gone: bool = true
		for part: String in ["blade", "blade_in"]:
			var tr: Array = ((rig[nm] as Dictionary)["tracks"] as Array).filter(func(x: Dictionary) -> bool: return x["part"] == part and x.has("keys"))
			gone = gone and tr.size() == 1 and ((tr[0] as Dictionary)["keys"] as Array).all(func(k: Array) -> bool: return float(k[4]) == 0.0)
		chk("standing still, clip %s: no steel shows under the scabbard" % nm, gone)
	for sid: String in ["sk_karma_chain", "sk_karma_rush", "sk_karma_guard", "sk_karma_step"]:
		var sk: Dictionary = dm.call("get_skill", sid) as Dictionary
		var clip: String = str(sk.get("windupAnim", sk.get("anim", "")))
		chk("%s plays an own rig clip (%s) and an own VFX" % [sid, clip], rig.has(clip) and clip.begins_with("skill_") and (KarmaVfx.has_vfx(str(sk.get("vfxId", ""))) or not FxLayers.layers(str(sk.get("vfxId", ""))).is_empty()))
	var guard_clip: Dictionary = rig["skill_guard"] as Dictionary
	var guard_ms: int = int((dm.call("get_skill", "sk_karma_guard") as Dictionary)["windupMs"])
	chk("Oni Guard's clip is as long as its action (850 ms + windupMs - 600)", absf(float(guard_clip["duration"]) * 1000.0 - float(guard_ms + 250)) < 1.0)
	var sheathed: bool = false
	var drawn: bool = false
	for tr: Variant in guard_clip["tracks"]:
		if str((tr as Dictionary)["part"]) == "blade":
			for key: Variant in (tr as Dictionary)["keys"]:
				sheathed = sheathed or float((key as Array)[4]) <= 0.0
				drawn = drawn or float((key as Array)[4]) >= 1.0
	chk("Oni Guard draws the katana from the scabbard and puts it back (the blade grows from nothing), drawn over the body while the fingers wipe it", sheathed and drawn and (guard_clip["z"] as Dictionary).has("blade"))

	# ---------------------------------------------------------------- the second half of the kit: clips, effects, pixelfx layers, reflect signal (docs/ai_specs/04, 05)
	var rig2: Dictionary = (JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/units/hero_hellfire_samurai/rig/rig.json")) as Dictionary)["anims"] as Dictionary
	for sid2: String in ["sk_karma_pyre", "sk_karma_riposte", "sk_karma_realm", "sk_karma_wave", "sk_karma_mark", "sk_karma_absorb", "sk_karma_sever"]:
		var sk2: Dictionary = dm.call("get_skill", sid2) as Dictionary
		var clip2: String = str(sk2.get("anim", ""))
		var motion2: String = str(sk2.get("motion", ""))
		chk("%s has its own rig clip (%s) and effect, and its motion is known" % [sid2, clip2], rig2.has(clip2) and (KarmaVfx.has_vfx(str(sk2.get("vfxId", ""))) or not FxLayers.layers(str(sk2.get("vfxId", ""))).is_empty()) and ["", "march", "stay", "pierce", "shadow_step", "leap"].has(motion2))
		# the action is 0.85 s plus how much later than 340 ms the blow lands (SkillEffects.timeline_extra_ms); a clip on the spot or a leap lasts its stayMs
		var dur2: float = float((rig2[clip2] as Dictionary)["duration"])
		var act2: float = 0.85 + maxf(0.0, float(int(sk2.get("impactMs", 340)) - 340) + int(sk2.get("tailMs", 0))) / 1000.0
		var fits2: bool = dur2 <= float(sk2.get("stayMs", 850)) / 1000.0 + 0.005 if ["stay", "leap"].has(motion2) else dur2 <= act2 + 0.005
		if motion2 == "march":   # SkillMotion._march plays the whole road by itself: the clip is as long as the road, ends at home, and he is back before the enemy's wind-up (0.45 s after the action) is over
			var road2: Array = sk2.get("march", []) as Array
			fits2 = road2.size() > 1 and absf(float((road2[-1] as Array)[0]) - dur2) < 0.02 and is_zero_approx(float((road2[-1] as Array)[1])) and dur2 <= act2 + 0.45
		chk("%s: its clip fits its action (0.85 s + the blow's delay, its stayMs on the spot, or its road)" % sid2, fits2)
	var body2: Dictionary = dm.call("get_skill", "sk_karma_body") as Dictionary
	chk("Oni Possession: its clip is as long as its action (850 ms + windupMs - 600)", absf(float((rig2["skill_body"] as Dictionary)["duration"]) * 1000.0 - float(int(body2["windupMs"]) + 250)) < 1.0 and KarmaVfx.has_vfx(str(body2["vfxId"])))
	var exe: Dictionary = dm.call("get_skill", "sk_hellfire_execute") as Dictionary
	var exe_clip: float = float((rig2[str(exe["anim"])] as Dictionary)["duration"]) * 1000.0
	chk("Yama's Slash: its own clip lasts executeStayMs and the blow lands inside it", str(exe["anim"]) == "skill_execute" and str(exe.get("motion", "")) == "execute" and absf(exe_clip - float(exe["executeStayMs"])) < 1.0 and int(exe["impactMs"]) < int(exe["executeStayMs"]))
	var layer_fx: Array[String] = []
	for vid: String in ["vfx_karma_wave", "vfx_karma_rush", "vfx_karma_pyre", "vfx_karma_riposte", "vfx_karma_step", "vfx_karma_absorb", "vfx_karma_guard", "vfx_karma_body", "vfx_karma_mark", "vfx_karma_sever", "vfx_karma_realm", "vfx_execute"]:
		for l: Variant in FxLayers.layers(vid):
			if (l as Dictionary).has("fx"): layer_fx.append(str((l as Dictionary)["fx"]))   # a beat (the oni head) has no sheet
	chk("every pixelfx layer of the twelve skills has its rendered frames (and a pivot)", layer_fx.size() >= 60 and layer_fx.all(func(f: String) -> bool: return FxFlip.available(f) and FxFlip.frames(f) != null and FxFlip.frames(f).get_frame_count("default") >= 1))
	chk("the pixelfx layers replace the procedural parts they list, others stay", FxLayers.dropped("vfx_karma_realm", "rift") and FxLayers.dropped("vfx_karma_wave", "kite") and FxLayers.dropped("vfx_karma_mark", "sigil") and FxLayers.dropped("vfx_karma_absorb", "drink") and FxLayers.dropped("vfx_karma_sever", "line") and FxLayers.dropped("vfx_karma_step", "smoke") and FxLayers.dropped("vfx_karma_guard", "sparks") and FxLayers.dropped("vfx_karma_body", "embers") and FxLayers.dropped("vfx_execute", "cut") and not FxLayers.dropped("vfx_karma_sever", "nothing") and not FxLayers.dropped("vfx_karma_pyre", "pillars"))
	chk("a missing effect is not available (the procedural effect would stay)", not FxFlip.available("no_such_effect") and FxFlip.frames("no_such_effect") == null)
	var reflects: Array = []
	bus.connect("karma_reflect", func(dmg: int) -> void: reflects.append(dmg))
	fresh()
	var none: int = fsm.karma.on_parry(fsm)
	chk("a parry without Oni Possession reflects nothing and announces nothing", none == 0 and reflects.is_empty())
	fsm.karma.body_turns = 2
	var refl: int = fsm.karma.on_parry(fsm)
	chk("a parry under Oni Possession reflects fire and announces it with the damage", refl > 0 and reflects.size() == 1 and int(reflects[0]) == refl)

	# --- the oni head of Oni Possession
	var act: UnitActor = (load("res://scenes/battle/UnitActor.tscn") as PackedScene).instantiate() as UnitActor if ResourceLoader.exists("res://scenes/battle/UnitActor.tscn") else UnitActor.new()
	root.add_child(act)
	act.setup_unit("hero_hellfire_samurai", true)
	var oni_rig: CutoutRig = act.rig_view().rig
	var own: Texture2D = oni_rig.sprite("head").texture
	var shade: String = "res://assets/sprites/vfx/hero_samurai/dodge_shade"
	chk("the oni head is exactly the size of his own", (load(OniHead.PICTURE) as Texture2D).get_size() == own.get_size())
	chk("its fire sheets are there", BodyFire.layers_of("head").size() == 1 and BodyFire.layers_of("head_in").size() == 1 and BodyFire.layers_of("head_out").size() == 1)
	var oni := OniHead.new()
	root.add_child(oni)
	oni.set_on(act, false, false)
	chk("without the buff he wears his own head", oni_rig.sprite("head").texture == own and oni_rig.sprite("ponytail").visible and OniHead.sheet(act, shade) == shade)
	oni.set_on(act, true, false)
	chk("under Oni Possession he wears the oni head, no ponytail, the fire on it", oni_rig.sprite("head").texture.resource_path == OniHead.PICTURE and not oni_rig.sprite("ponytail").visible and oni._fire.size() == 1)
	act.set_pose("skill_chain")
	await process_frame
	chk("a skill keeps it, and the sheets of his picture have it too", oni_rig.sprite("head").texture.resource_path == OniHead.PICTURE and OniHead.sheet(act, shade) == shade + "_oni")
	oni.set_on(act, false, false)
	await process_frame
	chk("when it ends his own head is back and the fire is gone", oni_rig.sprite("head").texture == own and oni_rig.sprite("ponytail").visible and OniHead.sheet(act, shade) == shade and oni_rig.joint("head").find_children("*", "AnimatedSprite2D", false, false).is_empty())
	# --- the fire on his whole body (BodyBlaze)
	var blaze: BodyBlaze = BodyBlaze.light(act)
	chk("the body fire burns over his own picture, on his art pixels", blaze != null and (blaze._ink == (blaze.find_children("*", "CellPaint", true, false)[0] as CellPaint).ink()) and (((blaze.find_children("*", "CellPaint", true, false)[0] as CellPaint).paint as TextureRect).texture == act.rig_view().view.texture) and is_equal_approx(float(blaze._ink.get_shader_parameter("cells")), 144.0))
	blaze._process(0.5); blaze.flare(); blaze._feed()
	chk("it catches, and a parry makes it flare", is_equal_approx(blaze._power, 1.0) and is_equal_approx(float(blaze._ink.get_shader_parameter("flare")), 1.0))
	blaze.die(); blaze._process(0.6)
	chk("when the buff ends it goes out", blaze.is_queued_for_deletion())
	oni.queue_free(); act.queue_free()
	await process_frame

	print("KARMATEST pass=%d fail=%d" % [ok, bad])
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_save_tmp.dat"))
	quit()
