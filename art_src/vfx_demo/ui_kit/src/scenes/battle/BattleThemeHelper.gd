class_name BattleThemeHelper
extends RefCounted
## Builds crisp dark-fantasy gothic stone & pixel-HUD StyleBoxes, banners, and AP orb indicators.

const COUNTER_CHOP_SEC: float = 0.19   # rig "counter" clip: the hold and the coil last this long, then the chop (impact 0.07 s later)
const COUNTER_REACH: float = 290.0   # the hero ends the counter lunge this far in front of the enemy origin


## End-of-fight dialogs (revive / victory / defeat) in the shared UI kit: pixel panel, gothic titles, button roles,
## a dim backdrop that fades in and cards that pop in. DODGE / PARRY are time-critical and skip the press feedback.
static func style_end_modals(hud: CanvasLayer, dodge: Button, parry: Button) -> void:
	dodge.add_to_group("no_press_fx")
	parry.add_to_group("no_press_fx")
	var overlay: ColorRect = hud.get_node("ModalOverlay") as ColorRect
	overlay.color = UiTokens.DIM
	overlay.visibility_changed.connect(func() -> void:
		if overlay.visible: UiMotion.fade_in(overlay))
	var roles: Dictionary = {"ReviveAdBtn": "BtnGold", "GiveUpBtn": "", "DoubleLootBtn": "BtnPrimary", "ContinueBtn": "BtnGold", "RetryBtn": "BtnPrimary", "HomeBtn": ""}
	var titles: Dictionary = {"ReviveCard": UiTokens.BLOOD_LIGHT, "VictoryCard": UiTokens.GOLD_LIGHT, "DefeatCard": UiTokens.BLOOD_LIGHT}
	for card_name: String in titles:
		var card: PanelContainer = overlay.get_node(card_name) as PanelContainer
		card.remove_theme_stylebox_override("panel")
		card.visibility_changed.connect(func() -> void:
			if card.visible: UiMotion.pop_in(card))
		var vb: VBoxContainer = card.get_node("VBox") as VBoxContainer
		vb.add_theme_constant_override("separation", 26)
		UiTokens.style(vb.get_node("Title") as Label, "title", UiTokens.GOLD_LIGHT if card_name == "VictoryCard" else UiTokens.BLOOD_LIGHT)
		UiLive.plaque(vb.get_node("Title") as Label, "blood" if card_name == "VictoryCard" else "iron")
		UiLive.glints(card)
		if card_name == "VictoryCard":
			UiLive.twinkle(card)
		for ch: Node in vb.get_children():
			var b: Button = ch as Button
			if b != null:
				b.theme_type_variation = str(roles.get(str(b.name), ""))
				b.remove_theme_font_size_override("font_size")
				b.custom_minimum_size.y = maxf(b.custom_minimum_size.y, UiTokens.TOUCH)
				if b.theme_type_variation == "BtnGold":
					UiLive.shine(b)
			elif ch is Label and ch.name != &"Title":
				UiTokens.style(ch as Label, "body", UiTokens.TEXT)


static func make_box(bg: Color, border: Color, bw: int = 2, radius: int = 4) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.border_width_left = bw
	sb.border_width_top = bw
	sb.border_width_right = bw
	sb.border_width_bottom = bw
	sb.corner_radius_top_left = radius
	sb.corner_radius_top_right = radius
	sb.corner_radius_bottom_right = radius
	sb.corner_radius_bottom_left = radius
	sb.anti_aliasing = false
	return sb


static func apply_hud_theme(hero_card: PanelContainer, enemy_card: PanelContainer, stone_frame: PanelContainer, hero_hp_bar: ProgressBar, enemy_hp_bar: ProgressBar, enemy_break_bar: ProgressBar, dodge_btn: Button, parry_btn: Button) -> void:
	var card_style: StyleBoxFlat = make_box(Color(0.065, 0.068, 0.095, 0.88), Color(0.42, 0.37, 0.30, 0.92), 2, 4)
	hero_card.add_theme_stylebox_override("panel", card_style)
	enemy_card.add_theme_stylebox_override("panel", card_style)
	stone_frame.add_theme_stylebox_override("panel", make_box(Color(0.085, 0.085, 0.105, 0.96), Color(0.28, 0.27, 0.32, 0.95), 3, 6))
	style_progress_bar(hero_hp_bar, Color(0.24, 0.78, 0.44), Color(0.10, 0.10, 0.14), Color(0.45, 0.42, 0.34))
	style_progress_bar(enemy_hp_bar, Color(0.84, 0.22, 0.28), Color(0.11, 0.08, 0.11), Color(0.48, 0.38, 0.34))
	style_progress_bar(enemy_break_bar, Color(0.32, 0.92, 1.0), Color(0.08, 0.12, 0.16), Color(0.26, 0.56, 0.66))
	style_thumb_button(dodge_btn, Color(0.35, 0.92, 1.0), Color(0.06, 0.15, 0.20, 0.98))
	style_thumb_button(parry_btn, Color(1.0, 0.84, 0.36), Color(0.17, 0.13, 0.07, 0.98))


static func style_progress_bar(bar: ProgressBar, fill_col: Color, bg_col: Color, border_col: Color) -> void:
	if bar == null:
		return
	bar.add_theme_stylebox_override("background", make_box(bg_col, border_col, 2, 2))
	bar.add_theme_stylebox_override("fill", make_box(fill_col, border_col.lightened(0.15), 1, 1))


static func style_thumb_button(btn: Button, accent: Color, bg: Color) -> void:
	if btn == null:
		return
	var normal: StyleBoxFlat = make_box(bg, accent, 4, 8)
	normal.shadow_color = Color(0.0, 0.0, 0.0, 0.65)
	normal.shadow_size = 6
	normal.shadow_offset = Vector2(0, 4)
	var hover: StyleBoxFlat = make_box(bg.lightened(0.08), accent.lightened(0.18), 4, 8)
	var pressed: StyleBoxFlat = make_box(bg.darkened(0.18), accent.lightened(0.30), 5, 8)
	var disabled: StyleBoxFlat = make_box(Color(0.10, 0.10, 0.12, 0.85), Color(0.26, 0.26, 0.30, 0.6), 3, 8)
	btn.add_theme_stylebox_override("normal", normal)
	btn.add_theme_stylebox_override("hover", hover)
	btn.add_theme_stylebox_override("pressed", pressed)
	btn.add_theme_stylebox_override("focus", hover)
	btn.add_theme_stylebox_override("disabled", disabled)


static func style_skill_button(btn: Button) -> void:
	if btn == null:
		return
	var normal: StyleBoxFlat = make_box(Color(0.13, 0.12, 0.16, 0.96), Color(0.48, 0.41, 0.28, 0.95), 3, 6)
	var hover: StyleBoxFlat = make_box(Color(0.19, 0.17, 0.22, 0.98), Color(0.88, 0.72, 0.38, 1.0), 3, 6)
	var pressed: StyleBoxFlat = make_box(Color(0.09, 0.08, 0.11, 1.0), Color(1.0, 0.86, 0.45, 1.0), 3, 6)
	var disabled: StyleBoxFlat = make_box(Color(0.09, 0.09, 0.11, 0.72), Color(0.24, 0.23, 0.26, 0.65), 2, 6)
	btn.add_theme_stylebox_override("normal", normal)
	btn.add_theme_stylebox_override("hover", hover)
	btn.add_theme_stylebox_override("pressed", pressed)
	btn.add_theme_stylebox_override("focus", hover)
	btn.add_theme_stylebox_override("disabled", disabled)
	btn.add_theme_color_override("font_color", Color(0.95, 0.90, 0.78))
	btn.add_theme_color_override("font_hover_color", Color(1.0, 0.95, 0.62))
	btn.add_theme_color_override("font_disabled_color", Color(0.45, 0.44, 0.48))


static func set_banner(bg: PanelContainer, lbl: Label, txt: String, text_col: Color, border_col: Color, pop: bool) -> void:
	lbl.text = txt
	lbl.add_theme_color_override("font_color", text_col)
	bg.add_theme_stylebox_override("panel", make_box(Color(0.05, 0.05, 0.08, 0.90), border_col, 2, 4))
	if pop:
		bg.scale = Vector2(1.12, 1.12)
		var tw: Tween = bg.create_tween()
		tw.tween_property(bg, "scale", Vector2.ONE, 0.14).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## The last row of the skill list: pass the turn to the enemy (no action, no AP).
static func add_skip_button(box: VBoxContainer, on_pick: Callable) -> Button:
	var btn: Button = make_modal_button("SKIP TURN   [0 AP]   (pass to the enemy)", Color(0.58, 0.62, 0.72), 86.0, 26)
	btn.name = "SkipTurnBtn"
	btn.pressed.connect(on_pick)
	box.add_child(btn)
	return btn


static func make_modal_button(txt: String, accent: Color, min_h: float = 96.0, font_sz: int = 24) -> Button:
	var btn := Button.new()
	btn.text = txt
	btn.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	btn.custom_minimum_size = Vector2(0, min_h)
	btn.add_theme_font_size_override("font_size", font_sz)
	style_skill_button(btn)
	btn.add_theme_stylebox_override("normal", make_box(Color(0.12, 0.11, 0.16, 0.98), accent, 3, 6))
	btn.add_theme_stylebox_override("hover", make_box(Color(0.18, 0.16, 0.23, 1.0), accent.lightened(0.22), 3, 6))
	return btn


static func rebuild_skill_buttons(box: VBoxContainer, dm: Node, hero_data: Dictionary, player_stats: Dictionary, on_pick: Callable) -> Dictionary:
	for child: Node in box.get_children():
		child.queue_free()
	var btn_map: Dictionary = {}
	var ids: Array[String] = [str(hero_data.get("basicAttackId", ""))]
	for sid: Variant in hero_data.get("skillIds", []):
		ids.append(str(sid))
	for sid: String in ids:
		var sk: Dictionary = dm.call("get_skill", sid)
		if sk.is_empty():
			continue
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(0, 126 if ids.size() <= 4 else 86)
		btn.add_theme_font_size_override("font_size", 30 if ids.size() <= 4 else 24)
		style_skill_button(btn)
		var ap_cost: int = int(sk.get("apCost", 0))
		btn.text = skill_button_text(sk, ap_cost, player_stats)
		btn.pressed.connect(func() -> void: on_pick.call(sid))
		box.add_child(btn)
		btn_map[sid] = {"btn": btn, "cost": ap_cost, "skill": sk, "stats": player_stats}
	return btn_map


## "NAME   [-2 AP]   (info)": a skill's own `info` text (hero mechanics) or the generic break / buff / drain line.
static func skill_button_text(sk: Dictionary, ap_cost: int, player_stats: Dictionary) -> String:
	var tag: String = "+%d AP" % int(sk.get("apGain", 0)) if ap_cost == 0 and int(sk.get("apGain", 0)) > 0 else ("-%d AP" % ap_cost if ap_cost > 0 else "0 AP")
	var drain_pct: int = roundi((float(sk.get("lifestealRatio", 0.0)) + float(player_stats.get("lifestealBonus", 0.0))) * 100.0)
	var det_st: String = str(sk.get("detonateStatus", ""))
	var info: String = str(sk["info"]) if sk.has("info") else "Break %d" % int(sk.get("breakDamage", 0))
	if not sk.has("info") and bool(sk.get("selfOnly", false)): info = "Buff"
	if not sk.has("info") and float(sk.get("hpCostPct", 0.0)) > 0.0: info += " | HP -%d%%" % roundi(float(sk.get("hpCostPct", 0.0)) * 100.0)
	if not sk.has("info") and drain_pct > 0: info += " | Drain %d%%" % drain_pct
	elif not sk.has("info") and not det_st.is_empty(): info += " | Burst %s" % det_st
	return "%s   [%s]   (%s)" % [str(sk.get("name", "")).to_upper(), tag, info]


## Re-prices the skill buttons (a hero mechanic can change a skill's AP cost) and greys out what the current AP cannot pay.
static func refresh_skill_buttons(btn_map: Dictionary, fsm: BattleFSM, current_ap: int) -> void:
	for entry: Dictionary in btn_map.values():
		var cost: int = fsm.skill_cost(entry["skill"] as Dictionary)
		var btn: Button = entry["btn"] as Button
		btn.disabled = current_ap < cost
		if cost != int(entry["cost"]):
			entry["cost"] = cost
			btn.text = skill_button_text(entry["skill"] as Dictionary, cost, entry["stats"] as Dictionary)


## Buff/stance skills: hold a pose in place (no dash) and return to idle.
static func play_self_cast(actor: UnitActor, skill: Dictionary) -> void:
	var clip: String = str(skill.get("windupAnim", skill.get("anim", "idle")))
	# A "hurt" tween (HP cost) or a return-home tween may still be running; both end by resetting the pose to idle, which would cut the clip.
	actor.return_to_home(0.12, false)
	actor.set_pose(clip)
	SkillVfx.windup_fx(actor, str(skill.get("windupAnim", "")))
	KarmaVfxEx.start_self(actor, skill)   # Thế Thủ / Bất Diệt Hỏa Thân time their effects from here (no-op for other skills)
	var secs: float = float(SkillEffects.windup_ms(skill)) / 1000.0 if skill.has("windupAnim") else 0.75
	actor.get_tree().create_timer(secs).timeout.connect(func() -> void: if is_instance_valid(actor): actor.set_pose("idle"))


## Counter after a parry: the dash waits `lead_sec` (the parry beat); uses the rig's heavy `counter` clip when there is one.
static func play_counter_dash(actor: UnitActor, enemy: UnitActor, lead_sec: float) -> void:
	actor.get_tree().create_timer(lead_sec).timeout.connect(func() -> void:
		if not is_instance_valid(actor) or not is_instance_valid(enemy):
			return
		var rig: Variant = actor.get("_rig")
		if rig != null and (rig as RigView).rig.has_anim("counter"):
			_rig_counter(actor, enemy)
		else:
			actor.play_attack_dash(enemy.position.x, true, "strike"))


## Rig counter: the "counter" clip starts on the raised katana of the parry; this tween only moves the body: stand through the hold and the coil, lunge during the chop, hold, go home.
static func _rig_counter(actor: UnitActor, enemy: UnitActor) -> void:
	actor.set_pose("counter")
	var dir: float = 1.0 if actor.is_player else -1.0
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_interval(COUNTER_CHOP_SEC)
	tw.tween_callback(actor.spawn_afterimage_trail.bind(4, 0.014, Color(1.0, 0.45, 0.16, 0.7)))
	var tx: float = enemy.position.x - dir * COUNTER_REACH
	tx = maxf(tx, actor.position.x) if dir > 0.0 else minf(tx, actor.position.x)   # never step back: the lunge comes from the clip's root motion
	tw.tween_property(actor, "position:x", tx, 0.07).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
	tw.tween_interval(0.30)
	tw.tween_callback(actor.return_to_home.bind(0.22))


## Skills with a `windupAnim`: the ritual clip plays in place first, then the usual dash and strike.
static func play_windup_strike(actor: UnitActor, enemy_x: float, skill: Dictionary) -> void:
	actor.set_pose(str(skill.get("windupAnim", "idle")))
	SkillVfx.windup_fx(actor, str(skill.get("windupAnim", "")))
	actor.get_tree().create_timer(float(SkillEffects.windup_ms(skill)) / 1000.0).timeout.connect(func() -> void: if is_instance_valid(actor): actor.play_attack_dash(enemy_x, false, str(skill.get("anim", "strike"))))


static func format_victory_summary(stage_data: Dictionary, cleared: Dictionary, double_loot: bool, bonus: Dictionary) -> String:
	var rew: Dictionary = CombatFormula.compute_victory_rewards(stage_data, cleared, double_loot, bonus)
	var key_line: String = ("\nKeys: +%d" % int(rew["standardKeys"])) if int(rew.get("standardKeys", 0)) > 0 else ""
	var gear_line: String = "\nBonus Gear Chest: +1!" if double_loot else ""
	var ember_line: String = ("\nHell Ember: +%d" % int(rew["hellEmber"])) if int(rew.get("hellEmber", 0)) > 0 else ""
	return "Gold: +%d\nStones: +%d\nGems: +%d%s%s%s" % [int(rew["gold"]), int(rew["upgradeStones"]), int(rew["gems"]), ember_line, key_line, gear_line]


static func build_ap_orbs(container: HBoxContainer, max_ap: int) -> Array[Panel]:
	for child: Node in container.get_children():
		child.queue_free()
	var orbs: Array[Panel] = []
	for _i: int in range(max_ap):
		var orb := Panel.new()
		orb.custom_minimum_size = Vector2(22, 22)
		orb.pivot_offset = Vector2(11, 11)
		orb.add_theme_stylebox_override("panel", make_box(Color(0.14, 0.13, 0.18), Color(0.36, 0.33, 0.40), 2, 11))
		container.add_child(orb)
		orbs.append(orb)
	return orbs


static func update_ap_orbs(orbs: Array[Panel], current_ap: int, _prev_ap: int) -> void:
	var lit_style: StyleBoxFlat = make_box(Color(1.0, 0.84, 0.28), Color(1.0, 0.96, 0.72), 2, 11)
	var dim_style: StyleBoxFlat = make_box(Color(0.13, 0.12, 0.17), Color(0.34, 0.32, 0.40), 2, 11)
	for i: int in range(orbs.size()):
		var orb: Panel = orbs[i]
		var is_lit: bool = i < current_ap
		orb.add_theme_stylebox_override("panel", lit_style if is_lit else dim_style)   # the pop / spark motion is HudFx.ap_gain / ap_spend
