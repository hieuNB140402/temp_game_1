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
	## The ButtonKit role of each end-dialog button: the primary is the one to press (CONTINUE, RETRY); an ad is a reward; leaving is secondary.
	var roles: Dictionary = {"ReviveAdBtn": "reward", "GiveUpBtn": "secondary", "DoubleLootBtn": "reward", "ContinueBtn": "primary", "RetryBtn": "primary", "HomeBtn": "secondary"}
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
				ButtonKit.assign(b, str(roles.get(str(b.name), "secondary")))
				b.remove_theme_font_size_override("font_size")
				b.custom_minimum_size.y = maxf(b.custom_minimum_size.y, UiTokens.TOUCH)
				if str(b.get_meta(&"btn_role")) == "reward" or b.name == &"ContinueBtn":
					UiLive.shine(b)
			elif ch is Label and ch.name != &"Title":
				UiTokens.style(ch as Label, "body", UiTokens.TEXT)


const BANNER_FS: int = 32   # the turn banner's font (BattleScene.tscn)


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
	var card_style: StyleBox = PixelKinds.tinted(Color(0.075, 0.072, 0.10, 0.92), Color(0.42, 0.37, 0.30), 2)
	hero_card.add_theme_stylebox_override("panel", card_style)
	enemy_card.add_theme_stylebox_override("panel", card_style)
	stone_frame.add_theme_stylebox_override("panel", HudChrome.make("panel"))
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


## DODGE and PARRY: a face of their own colour (the accent), not a role; locked, ButtonKit's locked look of that face (grey, no glow).
static func style_thumb_button(btn: Button, accent: Color, bg: Color) -> void:
	if btn == null:
		return
	var normal: ChamferBox = HudChrome.accent(bg, accent, 0.4)
	var hover: ChamferBox = HudChrome.accent(bg.lightened(0.08), accent.lightened(0.18), 0.5)
	btn.add_theme_stylebox_override("normal", normal)
	btn.add_theme_stylebox_override("hover", hover)
	btn.add_theme_stylebox_override("pressed", HudChrome.accent(bg.darkened(0.18), accent.lightened(0.30), 0.7))
	btn.add_theme_stylebox_override("focus", hover)
	btn.add_theme_stylebox_override("disabled", ButtonKit.locked_of(normal))
	btn.set_meta(&"btn_accent", accent)   # a colour, not a role: it has no `btn_role`
	ButtonKit.attach_lock_dim(btn)


## A plain text button of the skill tree (UNLOCK, EQUIP, loadout slots): a secondary ButtonKit button.
static func style_skill_button(btn: Button) -> void:
	if btn == null:
		return
	ButtonKit.style(btn, "secondary")


## The turn banner; an empty text hides it (the hero's own turn has none, as in the 2026-12-21 layout).
static func set_banner(bg: PanelContainer, lbl: Label, txt: String, text_col: Color, border_col: Color, pop: bool) -> void:
	lbl.text = txt
	bg.visible = not txt.is_empty()
	_fit_banner(bg, lbl, txt)
	lbl.add_theme_color_override("font_color", text_col)
	var plaque: PixelBox = PixelBox.make("primary"); plaque.fill_top = border_col.darkened(0.35); plaque.fill_bottom = border_col.darkened(0.75); plaque.trim = border_col.lightened(0.35)
	PixelKinds.margins(plaque, 40, 0); bg.add_theme_stylebox_override("panel", plaque)
	if pop:
		bg.scale = Vector2(1.12, 1.12)
		var tw: Tween = bg.create_tween()
		tw.tween_property(bg, "scale", Vector2.ONE, 0.14).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## A longer text (Vietnamese is 20 to 30 percent longer) shrinks the font so the line stays inside the plaque, never below 20.
static func _fit_banner(bg: PanelContainer, lbl: Label, txt: String) -> void:
	var fs: int = BANNER_FS
	var room: float = maxf(300.0, bg.offset_right - bg.offset_left - 96.0)
	var f: Font = lbl.get_theme_font("font")
	var w: float = f.get_string_size(lbl.tr(txt), HORIZONTAL_ALIGNMENT_LEFT, -1, BANNER_FS).x if f != null and not txt.is_empty() else 0.0
	if w > room:
		fs = maxi(20, floori(float(BANNER_FS) * room / w))
	lbl.add_theme_font_size_override("font_size", fs)


## A title that stays inside `max_w` px: the font shrinks (never below `min_fs`) when the translated text is longer than the room.
static func fit_title(lbl: Label, txt: String, max_w: float, min_fs: int = 26) -> void:
	lbl.text = txt
	if not lbl.has_meta(&"base_fs"):
		lbl.set_meta(&"base_fs", lbl.get_theme_font_size("font_size"))
	var base: int = int(lbl.get_meta(&"base_fs"))
	var f: Font = lbl.get_theme_font("font")
	var w: float = f.get_string_size(lbl.tr(txt), HORIZONTAL_ALIGNMENT_LEFT, -1, base).x if f != null else 0.0
	lbl.add_theme_font_size_override("font_size", base if w <= max_w else maxi(min_fs, floori(float(base) * max_w / w)))


## A modal button: `role` (a ButtonKit role) wins when given; otherwise `accent` tints the rim of a secondary face (the old free
## colour per call site). Locked, it shows the kit's locked face either way.
static func make_modal_button(txt: String, accent: Color, min_h: float = 96.0, font_sz: int = 24, role: String = "") -> Button:
	var btn := Button.new()
	btn.text = txt
	btn.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	btn.custom_minimum_size = Vector2(0, min_h)
	btn.add_theme_font_size_override("font_size", font_sz)
	ButtonKit.style(btn, role if not role.is_empty() else "secondary")
	if role.is_empty():
		btn.add_theme_stylebox_override("normal", ButtonKit.accent_box(accent, "normal"))
		btn.add_theme_stylebox_override("hover", ButtonKit.accent_box(accent, "hover"))
		btn.add_theme_stylebox_override("pressed", ButtonKit.accent_box(accent, "pressed"))
		btn.add_theme_stylebox_override("hover_pressed", ButtonKit.accent_box(accent, "pressed"))
		btn.add_theme_stylebox_override("disabled", ButtonKit.accent_box(accent, "locked"))
		btn.remove_meta(&"btn_role")   # a free colour, not a role yet
		btn.set_meta(&"btn_accent", accent)
	return btn


## Buff/stance skills: hold a pose in place (no dash) and return to idle.
static func play_self_cast(actor: UnitActor, skill: Dictionary) -> void:
	var clip: String = str(skill.get("windupAnim", skill.get("anim", "idle")))
	# A "hurt" tween (HP cost) or a return-home tween may still be running; both end by resetting the pose to idle, which would cut the clip.
	actor.return_to_home(0.12, false)
	actor.set_pose(clip)
	SkillVfx.windup_fx(actor, str(skill.get("windupAnim", "")))
	KarmaVfxEx.start_self(actor, skill)   # Thế Thủ / Bất Diệt Hỏa Thân time their effects from here (no-op for other skills)
	var secs: float = float(SkillEffects.windup_ms(skill)) / 1000.0 if skill.has("windupAnim") else 0.75
	VfxKit.later(actor, secs, func() -> void: actor.set_pose("idle"), false)


## Counter after a parry: the dash waits `lead_sec` (the parry beat); uses the rig's heavy `counter` clip when there is one.
static func play_counter_dash(actor: UnitActor, enemy: UnitActor, lead_sec: float) -> void:
	VfxKit.later(actor, lead_sec, func() -> void:
		if not is_instance_valid(enemy):
			return
		if HeroStateFx.counter(actor, enemy): return   # a hero who fights from her place
		var rig: Variant = actor.get("_rig")
		if rig != null and (rig as RigView).rig.has_anim("counter"):
			_rig_counter(actor, enemy)
		else:
			actor.play_attack_dash(enemy.position.x, true, "strike"), false)


## Rig counter: the "counter" clip starts on the raised katana of the parry; this tween only moves the body: stand through the hold and the coil, lunge during the chop, hold, go home.
static func _rig_counter(actor: UnitActor, enemy: UnitActor) -> void:
	actor.set_pose("counter")
	var dir: float = 1.0 if actor.is_player else -1.0
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	var step: Array = actor.rig_view().rig.meta.get("counter_step", []) as Array   # [start, secs, reach]: a hero who takes one planted step instead of the dash (Aldric)
	if step.size() == 3:
		HeroStateFx.counter_layers(actor, enemy)
		tw.tween_interval(float(step[0]))
		var to_x: float = enemy.position.x - dir * float(step[2])
		var trail := DashTrail.new(actor, actor.rig_view().rig.meta.get("counter_trail", {}) as Dictionary, enemy, to_x)   # the samurai's afterimages; none for Aldric
		if actor.rig_view().rig.meta.has("parry_front") or actor.rig_view().rig.meta.has("counter_front"): tw.tween_callback(actor.set.bind("z_index", 1))   # HeroStateFx puts it back at idle
		tw.tween_method(trail.move, actor.position.x, to_x, float(step[1])).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
		tw.tween_interval(0.30)
		tw.tween_callback(actor.return_to_home.bind(0.22))
		return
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
	VfxKit.later(actor, float(SkillEffects.windup_ms(skill)) / 1000.0, func() -> void: actor.play_attack_dash(enemy_x, false, str(skill.get("anim", "strike"))), false)


static func format_victory_summary(stage_data: Dictionary, cleared: Dictionary, double_loot: bool, bonus: Dictionary, run_line: String = "") -> String:
	var rew: Dictionary = CombatFormula.compute_victory_rewards(stage_data, cleared, double_loot, bonus)
	var key_line: String = ("\n" + Loc.t("Keys: +%d") % int(rew["standardKeys"])) if int(rew.get("standardKeys", 0)) > 0 else ""
	var gear_line: String = ("\n" + Loc.t("Bonus Gear Chest: +1!")) if double_loot else ""
	var ember_line: String = ("\n" + Loc.t("Hell Ember: +%d") % int(rew["hellEmber"])) if int(rew.get("hellEmber", 0)) > 0 else ""
	for rid: Variant in bonus.get("relics", []):   # Relics from the run's bag: NEW, or a duplicate paid as Hell Ember
		var dup: bool = RelicVault.level(str(rid)) > 0
		ember_line += "\n" + Loc.t("Relic: %s %s") % [Loc.t(str(RelicVault.def(str(rid)).get("name", ""))), (Loc.t("(owned: +%d Hell Ember)") % int((RelicVault.cfg().get("duplicateEmber", {}) as Dictionary).get(str(RelicVault.def(str(rid)).get("rarity", "")), 1))) if dup else Loc.t("(NEW!)")]
	return "%s\n%s\n%s%s%s%s%s%s" % [Loc.t("Gold: +%d") % int(rew["gold"]), Loc.t("Stones: +%d") % int(rew["upgradeStones"]), Loc.t("Gems: +%d") % int(rew["gems"]), ember_line, key_line, gear_line, CursedOverlay.victory_lines(bonus), run_line]


static func build_ap_orbs(container: HBoxContainer, max_ap: int) -> Array[Panel]:
	for child: Node in container.get_children():
		if child is Panel:   # the AP count label beside the crystals stays
			child.queue_free()
	var orbs: Array[Panel] = []
	for i: int in range(max_ap):
		var orb := Panel.new()
		orb.custom_minimum_size = HudStyle.GEM
		orb.pivot_offset = HudStyle.GEM * 0.5
		orb.size_flags_vertical = Control.SIZE_SHRINK_CENTER   # the row is taller than the icon
		orb.add_theme_stylebox_override("panel", HudStyle.gem(false))
		container.add_child(orb)
		container.move_child(orb, i)
		orbs.append(orb)
	for child: Node in container.get_children():
		if child is Label:   # "AP n/m" leads the row
			container.move_child(child, 0)
	return orbs


static func update_ap_orbs(orbs: Array[Panel], current_ap: int, _prev_ap: int) -> void:
	var lit_style: StyleBox = HudStyle.gem(true)
	var dim_style: StyleBox = HudStyle.gem(false)
	for i: int in range(orbs.size()):
		var orb: Panel = orbs[i]
		var is_lit: bool = i < current_ap
		orb.add_theme_stylebox_override("panel", lit_style if is_lit else dim_style)   # the pop / spark motion is HudFx.ap_gain / ap_spend
