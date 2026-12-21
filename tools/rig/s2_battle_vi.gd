extends "res://tools/rig/buttons_screens_base.gd"
## Phase 4B, worker S2: the battle HUDs that the button captures do not reach (the Karma stances, Aldric's chips, the enemy passives of Malvok and Veyrath, the cues).
##   BLADE_LANG=vi godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/s2_battle_vi.gd -- <out dir> [karma bastion malvok veyrath cues]
## Every floating text that a group raises is also measured: "OFFSCREEN" is printed for a label that leaves the 1080 px column.

func _tag() -> String: return "s2"


func _groups() -> Array[String]: return ["karma", "bastion", "malvok", "veyrath", "cues"]


## As the base snap, but LOCMISS looks at the TRANSLATED text (LocAudit.scan reads the raw English key of a plain label).
func snap(num: int, shot_name: String) -> void:
	var img: Image = root.get_viewport().get_texture().get_image()
	if img.get_width() != OUT_W or img.get_height() != OUT_H: img.resize(OUT_W, OUT_H, Image.INTERPOLATE_NEAREST)
	var path: String = "%s/%02d_%s.png" % [out, num, shot_name]
	img.save_png(path)
	written.append(path)
	print("  shot ", path.get_file())
	if Loc.is_vi():
		LocAudit.scan(Node.new())   # loads the allow list (suspect() alone does not)
		_audit(root, shot_name, {})


func _audit(n: Node, shot_name: String, seen: Dictionary) -> void:
	var text: String = ""
	if n is Label: text = (n as Label).atr((n as Label).text)
	elif n is Button: text = (n as Button).atr((n as Button).text)
	elif n is RichTextLabel: text = (n as RichTextLabel).get_parsed_text()
	if not text.is_empty() and n is CanvasItem and (n as CanvasItem).is_visible_in_tree():
		for line: String in text.split("\n"):
			var bad: String = LocAudit.suspect(line)
			if not bad.is_empty() and not seen.has(bad) and not _has_vi_letter(bad):
				seen[bad] = true
				print("LOCMISS ", shot_name, " | ", bad)
	for c: Node in n.get_children(): _audit(c, shot_name, seen)


const VI_ALL: String = "àáâãèéêìíòóôõùúýăđĩũơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝĂĐĨŨƠƯẠẢẤẦẨẪẬẮẰẲẴẶẸẺẼẾỀỂỄỆỈỊỌỎỐỒỔỖỘỚỜỞỠỢỤỦỨỪỬỮỰỲỴỶỸ"


## LocAudit.VI_LETTERS lacks many Vietnamese letters (à, á, ú ... and the upper-case tone marks): a text with one of those is Vietnamese.
func _has_vi_letter(s: String) -> bool:
	for i: int in s.length():
		if VI_ALL.contains(s[i]): return true
	return false


func _fight(hero: String, enemy: String) -> Node:
	rich_save({"both_heroes": true})
	(sm.data["roster"] as Dictionary)["selectedHeroId"] = hero
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	((em.get("nodes") as Array)[0] as Dictionary)["enemyId"] = enemy
	return await make_battle(48)


## The floating texts alive now: print each one that does not fit the screen; returns their texts.
func _measure(hud: BattleHUD, tag: String) -> Array[String]:
	var seen: Array[String] = []
	for ft: Node in hud.floating_layer.get_children():
		var lbl: Label = ft.get("label") as Label
		if lbl == null: continue
		var r: Rect2 = lbl.get_global_rect()
		seen.append(lbl.atr(lbl.text))
		if r.position.x < -1.0 or r.end.x > 1081.0: print("OFFSCREEN ", tag, " | ", seen[seen.size() - 1], " | ", r)
	return seen


func g_karma() -> void:
	var sc: Node = await _fight("hero_hellfire_samurai", "enemy_malvok")
	var fsm: BattleFSM = battle_fsm(sc)
	var hud: BattleHUD = battle_hud(sc)
	var k: KarmaCombat = fsm.karma
	if k == null:
		missing("karma")
		return
	k.stance = KarmaCombat.Stance.INFERNO
	k.notify()
	await _wait(6)
	snap(101, "karma_stance_name")
	k.stance = KarmaCombat.Stance.REALM; k.realm_turns = 3; k.shield = 2; k.shield_turns = 2; k.body_turns = 2; k.counter_last = true
	k.mark_turns = 2; k.brittle_turns = 2; k.stacks = 4
	k.notify()
	await _wait(12)
	snap(102, "karma_hud_all")
	k.stance = KarmaCombat.Stance.PURGATORY; k.realm_turns = 0
	k.notify()
	await _wait(8)
	snap(103, "karma_purgatory")
	# a long banner with a skill name, as a counter shows it
	BattleThemeHelper.set_banner(hud.state_banner_bg, hud.state_banner, Loc.t("COUNTERATTACK! %s") % Loc.up("Reverse Scale Riposte"), Color(1.0, 0.86, 0.42), Color(0.95, 0.26, 0.28), true)
	await _wait(6)
	snap(104, "banner_counter")
	for key: String in ["KHÔNG CHẶN ĐƯỢC: CHUẨN BỊ DODGE", "UNBLOCKABLE: PREPARE DODGE", "TELEGRAPH: PREPARE PARRY"]:
		BattleThemeHelper.set_banner(hud.state_banner_bg, hud.state_banner, key, Color(1.0, 0.86, 0.44), Color(0.9, 0.7, 0.3), false)
		await _wait(2)
		print("BANNER ", key, " font ", hud.state_banner.get_theme_font_size("font_size"), " minw ", hud.state_banner.get_combined_minimum_size().x, " bg ", hud.state_banner_bg.size.x)


func g_bastion() -> void:
	var sc: Node = await _fight("hero_aldric_veyr", "enemy_malvok")
	var fsm: BattleFSM = battle_fsm(sc)
	var hud: BattleHUD = battle_hud(sc)
	var b: BastionCombat = fsm.mech.hero as BastionCombat
	if b == null:
		missing("bastion")
		return
	b.debuffs = {"ARMOR_BREAK": 2, "WEAK": 1}
	b.shield = 120; b.shield_max = 120; b.shield_turns = 2; b.atk_up = 0.2; b.atk_turns = 2; b.counter_turns = 2
	(fsm._statuses["enemy"] as Array).append({"type": "BLEED", "src": "bastion", "damagePerTurn": 5, "duration": 3})
	b.ap_back = 2; b.last_burst = 33
	b.applied = ["ARMOR_BREAK", "WEAK", "BLEED", "BLEED_REFRESH", "SHIELD", "ATK_UP", "COUNTER", "AP", "BREAK_UP", "BLEED_BURST", "SHIELD_SPENT"]
	await _wait(6)
	_measure(hud, "bastion")
	snap(111, "bastion_hud")
	b.weak_cut = 12; b.counters += 1; b.last_counter = 40
	await _wait(8)
	_measure(hud, "bastion2")
	snap(112, "bastion_hud2")


func g_malvok() -> void:
	var sc: Node = await _fight("hero_aldric_veyr", "enemy_malvok")
	var fsm: BattleFSM = battle_fsm(sc)
	var hud: BattleHUD = battle_hud(sc)
	var st: Array = fsm._statuses["player"] as Array
	st.append({"type": "BLEED", "src": EnemyPassives.SRC, "damagePerTurn": 4, "duration": 3})
	st.append({"type": "BLEED", "src": EnemyPassives.SRC, "damagePerTurn": 4, "duration": 3})
	st.append({"type": "RUST", "damagePerTurn": 0, "healMult": 0.5, "duration": 3})
	await _wait(12)
	for ev: Array in [["bleed", 2], ["rust", 12], ["rust_heal", 0], ["carapace_hit", 30]]:
		bus.emit_signal("enemy_passive", ev[0], ev[1])
	await _wait(5)
	_measure(hud, "malvok")
	snap(121, "malvok_passives")
	var h: Node = hud.get_node_or_null("PassiveHud")
	if h != null: h.call("_set_braced", true)
	await _wait(6)
	snap(122, "malvok_braced")


func g_veyrath() -> void:
	var sc: Node = await _fight("hero_aldric_veyr", "enemy_veyrath")
	var fsm: BattleFSM = battle_fsm(sc)
	var hud: BattleHUD = battle_hud(sc)
	var st: Array = fsm._statuses["player"] as Array
	st.append({"type": "MIASMA", "stacks": 3, "damagePerTurn": 0, "duration": 4})
	st.append({"type": "DAZE", "apLoss": 1, "duration": 2})
	st.append({"type": "ARMOR_BREAK", "dmgTaken": 0.15, "duration": 3, "turns": 2})
	st.append({"type": "HEAL_BLOCK", "healMult": 0.5, "duration": 3})
	st.append({"type": "WEAKEN", "dmgMult": 0.8, "duration": 3})
	st.append({"type": "BLEED", "src": EnemyPassives.SRC, "damagePerTurn": 4, "duration": 3})
	await _wait(14)
	snap(131, "veyrath_chips")
	for ev: Array in [["miasma", 3], ["rend_bleed", 4], ["rend_daze", 1], ["rend_burst", 20], ["rend_armor", 15], ["rend_daze_drain", 1]]:
		bus.emit_signal("enemy_passive", ev[0], ev[1])
	await _wait(5)
	_measure(hud, "veyrath_a")
	snap(132, "veyrath_calls_a")
	await _wait(50)
	for ev: Array in [["blind", 1], ["buff_torn", 0], ["souleye_heal_block", 2], ["souleye_weaken", 2], ["souleye_bind", 0], ["souleye_break", 1], ["souleye_drain", 0], ["souleye_weak_hit", 20], ["souleye_heal_cut", 8]]:
		bus.emit_signal("enemy_passive", ev[0], ev[1])
	await _wait(5)
	_measure(hud, "veyrath_b")
	snap(133, "veyrath_calls_b")
	await _wait(50)
	for ev: Array in [["nightfall_consume", 3], ["nightfall_fear", 2], ["nightfall_fear_ap", 1], ["nightfall_pierce", 40], ["frenzy_denied", 0], ["frenzy_absorb", 25], ["frenzy_break", 0], ["frenzy_rend", 0], ["roar_ring", 1]]:
		bus.emit_signal("enemy_passive", ev[0], ev[1])
	await _wait(5)
	_measure(hud, "veyrath_c")
	snap(134, "veyrath_calls_c")
	await _wait(50)
	# the torn buffs of Mua Khi Mo Dia: each entry with its name and turns
	VeyrathGrave.last = [{"name": "ASURA REALM", "before": 3, "after": 2, "col": "d97bff"}, {"name": "FLAME BODY", "before": 1, "after": 0, "col": "ff9a55"},
		{"name": "SHIELD", "before": 2, "after": 1, "col": "9fd0ff"}, {"name": "Raise the Bulwark", "before": 2, "after": 1, "col": "cdbd9d"}]
	bus.emit_signal("enemy_passive", "grave_buffs", 4)
	await _wait(5)
	_measure(hud, "veyrath_grave")
	snap(135, "veyrath_grave")


func g_cues() -> void:
	var sc: Node = await _fight("hero_aldric_veyr", "enemy_gargoyle")
	var hud: BattleHUD = battle_hud(sc)
	for t: String in ["PERFECT PARRY! +2 AP", "UNBLOCKABLE: PREPARE DODGE", "WAIT FOR STRIKE!", "SHIELD -1 (%d LEFT)", "NOT PERFECT!", "THE GROUND BURNS!", "ECHO! AGAIN!", "FEINT! HOLD...", "ERUPTION! DODGE!", "TOO EARLY!", "CRITICAL!", "GUARD BREAK!"]:
		hud._spawn_floating_text(Loc.t(t) % 2 if t.contains("%d") else t, hud.hero_actor.position + Vector2(0, -300), Color.WHITE, 52)
		await _wait(1)
	await _wait(4)
	_measure(hud, "cues")
	snap(141, "cues_stack")
