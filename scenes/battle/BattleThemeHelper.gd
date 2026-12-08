class_name BattleThemeHelper
extends RefCounted
## Builds crisp dark-fantasy gothic stone & pixel-HUD StyleBoxes, banners, and AP orb indicators.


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


static func apply_hud_theme(hero_card: PanelContainer, enemy_card: PanelContainer, stone_frame: PanelContainer, hero_hp_bar: ProgressBar, enemy_hp_bar: ProgressBar, enemy_break_bar: ProgressBar, strike_meter: ProgressBar, dodge_btn: Button, parry_btn: Button) -> void:
	var card_style: StyleBoxFlat = make_box(Color(0.065, 0.068, 0.095, 0.88), Color(0.42, 0.37, 0.30, 0.92), 2, 4)
	hero_card.add_theme_stylebox_override("panel", card_style)
	enemy_card.add_theme_stylebox_override("panel", card_style)
	stone_frame.add_theme_stylebox_override("panel", make_box(Color(0.085, 0.085, 0.105, 0.96), Color(0.28, 0.27, 0.32, 0.95), 3, 6))
	style_progress_bar(hero_hp_bar, Color(0.24, 0.78, 0.44), Color(0.10, 0.10, 0.14), Color(0.45, 0.42, 0.34))
	style_progress_bar(enemy_hp_bar, Color(0.84, 0.22, 0.28), Color(0.11, 0.08, 0.11), Color(0.48, 0.38, 0.34))
	style_progress_bar(enemy_break_bar, Color(0.32, 0.92, 1.0), Color(0.08, 0.12, 0.16), Color(0.26, 0.56, 0.66))
	style_progress_bar(strike_meter, Color(1.0, 0.86, 0.35), Color(0.07, 0.07, 0.10, 0.92), Color(0.55, 0.48, 0.36))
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


static func style_intent_tag(tag: PanelContainer, lbl: Label, intent_icon: String, hit_count: int) -> void:
	var is_red: bool = intent_icon == "UNBLOCKABLE"
	var col: Color = Color(1.0, 0.28, 0.34) if is_red else Color(1.0, 0.82, 0.42)
	var bg_col: Color = Color(0.22, 0.06, 0.09, 0.95) if is_red else Color(0.16, 0.13, 0.07, 0.95)
	lbl.text = "%s (%dx)" % [intent_icon, hit_count]
	lbl.add_theme_color_override("font_color", col)
	tag.add_theme_stylebox_override("panel", make_box(bg_col, col, 2, 4))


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


static func update_ap_orbs(orbs: Array[Panel], current_ap: int, prev_ap: int) -> void:
	var lit_style: StyleBoxFlat = make_box(Color(1.0, 0.84, 0.28), Color(1.0, 0.96, 0.72), 2, 11)
	var dim_style: StyleBoxFlat = make_box(Color(0.13, 0.12, 0.17), Color(0.34, 0.32, 0.40), 2, 11)
	for i: int in range(orbs.size()):
		var orb: Panel = orbs[i]
		var is_lit: bool = i < current_ap
		orb.add_theme_stylebox_override("panel", lit_style if is_lit else dim_style)
		if is_lit and i >= prev_ap and prev_ap >= 0:
			orb.scale = Vector2(1.45, 1.45)
			var tw: Tween = orb.create_tween()
			tw.tween_property(orb, "scale", Vector2.ONE, 0.20).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
