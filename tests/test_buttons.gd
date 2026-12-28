extends SceneTree
## Headless tests for the ButtonKit (Phase 4A, docs/ai_specs/10_redesign.md section 7): five roles x the states normal, hover, pressed,
## locked and the one shared selected face; the cache; `style()`; the theme types; a disabled SlateButton, ShopButton, HomeIconButton
## and HangTab shows a locked face and dims its content; the older family names still work.
##   godot --headless --path . -s tests/test_buttons.gd        (prints BUTTONSTEST pass=N fail=M)

var ok: int = 0
var bad: int = 0


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func _wait(n: int) -> void:
	for i: int in range(n): await process_frame


func _lum(b: ChamferBox) -> float:
	return (b.fill_top.get_luminance() + b.fill_bottom.get_luminance()) * 0.5


func _sat(b: ChamferBox) -> float:
	return (b.fill_top.s + b.fill_bottom.s) * 0.5


func _same_fill(a: ChamferBox, b: ChamferBox) -> bool:
	return a.fill_top.is_equal_approx(b.fill_top) and a.fill_bottom.is_equal_approx(b.fill_bottom)


func _initialize() -> void:
	await _wait(2)
	test_boxes()
	test_style()
	await test_theme()
	test_families()
	await test_locked_buttons()
	test_helpers()
	print("BUTTONSTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_boxes() -> void:
	chk("five roles and five states", ButtonKit.ROLES.size() == 5 and ButtonKit.STATES.size() == 5)
	var all_boxes: bool = true
	for r: String in ButtonKit.ROLES:
		for s: String in ButtonKit.STATES:
			if not ButtonKit.box(r, s) is ChamferBox: all_boxes = false
	chk("every role and state returns a ChamferBox", all_boxes)
	chk("the cache returns the same object", ButtonKit.box("primary", "normal") == ButtonKit.box("primary", "normal") and ButtonKit.box("danger", "locked") == ButtonKit.box("danger", "locked"))
	chk("each state is its own object", ButtonKit.box("reward", "normal") != ButtonKit.box("reward", "hover") and ButtonKit.box("reward", "hover") != ButtonKit.box("reward", "pressed"))
	chk("the selected face is shared by every role", ButtonKit.box("primary", "selected") == ButtonKit.box("danger", "selected") and ButtonKit.box("special", "selected") == ButtonKit.box("selected", "normal"))
	for r: String in ButtonKit.ROLES:
		var n: ChamferBox = ButtonKit.box(r, "normal")
		var lk: ChamferBox = ButtonKit.box(r, "locked")
		chk("%s: locked is clearly darker than normal (%.2f -> %.2f)" % [r, _lum(n), _lum(lk)], _lum(lk) < _lum(n) * 0.75)
		chk("%s: locked has lost its colour (%.2f -> %.2f)" % [r, _sat(n), _sat(lk)], _sat(lk) < _sat(n) * 0.5 or _sat(lk) < 0.08)
		chk("%s: locked has no glow and no studs" % r, lk.glow.a == 0.0 and lk.face_glow.a == 0.0 and lk.studs.a == 0.0)
		chk("%s: selected differs from the normal face" % r, not _same_fill(ButtonKit.box(r, "selected"), n))
		chk("%s: hover is lighter than normal" % r, _lum(ButtonKit.box(r, "hover")) > _lum(n))
		chk("%s: pressed is the normal face (UiPress lays the black over it)" % r, _same_fill(ButtonKit.box(r, "pressed"), n) and ButtonKit.box(r, "pressed").content_margin_left == n.content_margin_left)
	var danger: ChamferBox = ButtonKit.box("danger", "normal")
	chk("danger is red, not orange (hue %.2f)" % danger.fill_top.h, danger.fill_top.h > 0.94 or danger.fill_top.h < 0.02)
	chk("primary is ember orange and reward gold (hues %.2f, %.2f)" % [ButtonKit.box("primary").fill_top.h, ButtonKit.box("reward").fill_top.h], ButtonKit.box("primary").fill_top.h < 0.08 and ButtonKit.box("reward").fill_top.h > 0.09 and ButtonKit.box("reward").fill_top.h < 0.14)
	chk("special is violet", ButtonKit.box("special").fill_top.h > 0.7 and ButtonKit.box("special").fill_top.h < 0.8)
	chk("a locked primary is not an active primary", not _same_fill(ButtonKit.box("primary", "locked"), ButtonKit.box("primary", "normal")) and ButtonKit.box("primary", "locked").glow.a == 0.0)
	chk("the state aliases work (press, disabled)", ButtonKit.box("gold", "disabled") == ButtonKit.box("reward", "locked") and ButtonKit.box("play", "press") == ButtonKit.box("primary", "pressed"))
	chk("a locked selected tab is dull too", _lum(ButtonKit.box("selected", "locked")) < _lum(ButtonKit.box("selected", "normal")) * 0.75)


func test_style() -> void:
	var b := Button.new()
	ButtonKit.style(b, "primary")
	chk("style sets btn_role", str(b.get_meta(&"btn_role", "")) == "primary")
	var five: bool = true
	for st: String in ["normal", "hover", "pressed", "disabled", "focus"]:
		if not b.has_theme_stylebox_override(st): five = false
	chk("style sets the five stylebox overrides", five)
	chk("normal = the role's face, disabled = its locked face, focus is empty", b.get_theme_stylebox("normal") == ButtonKit.box("primary", "normal") and b.get_theme_stylebox("disabled") == ButtonKit.box("primary", "locked") and b.get_theme_stylebox("focus") is StyleBoxEmpty)
	chk("hover and pressed are the role's faces", b.get_theme_stylebox("hover") == ButtonKit.box("primary", "hover") and b.get_theme_stylebox("pressed") == ButtonKit.box("primary", "pressed"))
	chk("cream label, muted when locked, same ink outline", b.get_theme_color("font_color") == ButtonKit.TEXT and b.get_theme_color("font_disabled_color") == ButtonKit.TEXT_LOCKED and b.get_theme_color("font_outline_color") == UiTokens.INK)
	var s := Button.new()
	ButtonKit.style(s, "danger", true)
	chk("style selected swaps normal, hover and pressed to the selected face", s.get_theme_stylebox("normal") == ButtonKit.box("danger", "selected") and s.get_theme_stylebox("hover") == ButtonKit.box("selected", "hover") and s.get_theme_stylebox("pressed") == ButtonKit.box("selected", "pressed"))
	chk("... and keeps the role in btn_role", str(s.get_meta(&"btn_role", "")) == "danger" and bool(s.get_meta(&"btn_selected", false)))
	var t := Button.new()
	ButtonKit.style(t, "reward")
	var u := Button.new()
	ButtonKit.style(u, "reward")
	chk("two buttons of one role share their faces (no new boxes)", t.get_theme_stylebox("normal") == u.get_theme_stylebox("normal"))
	var a := Button.new(); HomeChrome.states(a, "slate")
	var c := Button.new(); HomeChrome.states(c, "slate")
	chk("HomeChrome.states builds no box of its own any more", a.get_theme_stylebox("normal") == c.get_theme_stylebox("normal") and a.get_theme_stylebox("normal") == ButtonKit.box("secondary", "normal"))
	for n: Button in [b, s, t, u, a, c]: n.free()


func test_theme() -> void:
	var th: Theme = UiTheme.build()
	for v: Array in [["Button", "secondary"], ["BtnSecondary", "secondary"], ["BtnPrimary", "primary"], ["BtnGold", "reward"], ["BtnDanger", "danger"], ["BtnCursed", "special"]]:
		var tn: String = str(v[0])
		var role: String = str(v[1])
		chk("UiTheme type %s exists and is the %s role" % [tn, role], th.has_stylebox("normal", tn) and th.get_stylebox("normal", tn) == ButtonKit.box(role, "normal") and th.get_stylebox("disabled", tn) == ButtonKit.box(role, "locked")
				and th.get_stylebox("hover", tn) == ButtonKit.box(role, "hover") and th.get_stylebox("pressed", tn) == ButtonKit.box(role, "pressed") and th.get_stylebox("focus", tn) is StyleBoxEmpty)
	chk("BtnSecondary is a variation of Button", th.get_type_variation_base("BtnSecondary") == "Button" and th.get_type_variation_base("BtnPrimary") == "Button")
	chk("the theme's locked text is muted", th.get_color("font_disabled_color", "BtnGold") == ButtonKit.TEXT_LOCKED)
	var b := Button.new()
	b.theme = th
	b.theme_type_variation = "BtnDanger"
	b.disabled = true
	root.add_child(b)
	await _wait(2)
	chk("a disabled BtnDanger button reads the locked danger face", b.get_theme_stylebox("disabled") == ButtonKit.box("danger", "locked"))
	var plain := Button.new()
	root.add_child(plain)
	await _wait(2)
	chk("a plain Button (project theme) reads the secondary faces", plain.get_theme_stylebox("normal") == ButtonKit.box("secondary", "normal") and plain.get_theme_stylebox("disabled") == ButtonKit.box("secondary", "locked"))
	b.free()
	plain.free()


func test_families() -> void:
	var want: Dictionary = {"slate": "secondary", "gold": "reward", "nav_active": "selected", "play": "primary", "violet": "special", "btn": "secondary", "danger": "danger", "primary": "primary"}
	for fam: String in want:
		var role: String = str(want[fam])
		var n: ChamferBox = ButtonKit.from_kind(fam)
		chk("family %s maps to %s (normal)" % [fam, role], n == ButtonKit.box(role, "normal") and ButtonKit.role_of(fam) == role)
		chk("family %s: hover, press and disabled kinds" % fam, ButtonKit.from_kind(fam + "_hover") == ButtonKit.box(role, "hover") and ButtonKit.from_kind(fam + "_press") == ButtonKit.box(role, "pressed") and ButtonKit.from_kind(fam + "_disabled") == ButtonKit.box(role, "locked"))
	var m: ChamferBox = HomeChrome.make("play")
	chk("HomeChrome.make('play') is the primary face as a copy", m != ButtonKit.box("primary") and _same_fill(m, ButtonKit.box("primary")) and m.rim_w == 5.0)
	m.fill_top = Color.RED
	chk("changing that copy leaves the cache alone", ButtonKit.box("primary").fill_top != Color.RED)
	chk("HomeChrome.make still builds a non-button face (banner, chip)", HomeChrome.make("banner").studs.a > 0.0 and HomeChrome.make("chip").cut == 9.0)
	chk("HudChrome.make('danger_disabled') is the locked danger face", _same_fill(HudChrome.make("danger_disabled"), ButtonKit.box("danger", "locked")) and HudChrome.make("chip").cut == 6.0)
	chk("ShopStyle.violet_box gives the special faces", _same_fill(ShopStyle.violet_box("violet_press"), ButtonKit.box("special", "pressed")) and _same_fill(ShopStyle.violet_box(), ButtonKit.box("special")))
	for pair: Array in [[HudChrome, "btn", "secondary"], [HudChrome, "primary", "primary"], [HudChrome, "danger", "danger"]]:
		var b := Button.new()
		HudChrome.states(b, str(pair[1]))
		chk("HudChrome.states(%s) = %s, with a locked look" % [pair[1], pair[2]], str(b.get_meta(&"btn_role")) == str(pair[2]) and b.get_theme_stylebox("disabled") == ButtonKit.box(str(pair[2]), "locked"))
		b.free()
	for fam: String in ["violet", "gold", "play", "slate"]:
		var b := Button.new()
		ShopStyle.states(b, fam)
		chk("ShopStyle.states(%s) has a locked look" % fam, b.get_theme_stylebox("disabled") == ButtonKit.box(ButtonKit.role_of(fam), "locked") and b.get_theme_stylebox("disabled") != b.get_theme_stylebox("normal"))
		b.free()
	var sl := SlateButton.new().setup("OK", "key", "gold")
	chk("SlateButton takes an old family name", sl.get_theme_stylebox("normal") == ButtonKit.box("reward") and str(sl.get_meta(&"btn_role")) == "reward")
	sl.set_family("nav_active")
	chk("... set_family swaps it (nav_active = selected face, still a secondary button)", sl.get_theme_stylebox("normal") == ButtonKit.box("secondary", "selected") and str(sl.get_meta(&"btn_role")) == "secondary")
	sl.set_family("danger")
	chk("... and a role name works too", sl.get_theme_stylebox("normal") == ButtonKit.box("danger"))
	sl.free()
	var ar: Button = HomeChrome.arrow(-1, "T")
	chk("HomeChrome.arrow is a secondary button", ar.get_theme_stylebox("normal") == ButtonKit.box("secondary") and ar.get_theme_stylebox("disabled") == ButtonKit.box("secondary", "locked"))
	ar.free()


## A disabled button of each kind: the locked face, and its content dimmed (and given back when it opens again).
func test_locked_buttons() -> void:
	var host := Control.new()
	host.size = Vector2(1080.0, 1920.0)
	root.add_child(host)
	var slate := SlateButton.new().setup("CLOSE", "key", "slate")
	slate.custom_minimum_size = Vector2(300.0, 100.0)
	var shop := ShopButton.new().setup("1 KEY", "key", "OPEN", "play")
	var gold_icon := HomeIconButton.new()
	gold_icon.frame_name = "slate"; gold_icon.caption = "DAILY"; gold_icon.icon_name = "gift"
	gold_icon.custom_minimum_size = Vector2(200.0, 160.0)
	var tab := HomeChrome.HangTab.new("tab_cursed")
	tab.hang = 0.0
	tab.custom_minimum_size = Vector2(300.0, 120.0)
	tab.row.add_child(UiKit.icon_rect("skull", 44))
	var plain := Button.new()
	plain.text = "PLAIN"
	ButtonKit.style(plain, "reward")
	var list: Array[Button] = [slate, shop, gold_icon, tab, plain]
	var vb := VBoxContainer.new()
	host.add_child(vb)
	for b: Button in list:
		vb.add_child(b)
	await _wait(3)
	var open_dim: bool = true
	for b: Button in list:
		if ButtonKit.is_dimmed(b): open_dim = false
	chk("an enabled button dims nothing", open_dim)
	for b: Button in list:
		b.disabled = true
	await _wait(3)
	chk("a disabled SlateButton shows the locked secondary face", slate.get_theme_stylebox("disabled") == ButtonKit.box("secondary", "locked") and _lum(slate.get_theme_stylebox("disabled") as ChamferBox) < _lum(slate.get_theme_stylebox("normal") as ChamferBox) * 0.75)
	chk("... its icon and label dim", ButtonKit.is_dimmed(slate) and (slate.get_child(0) as Control).modulate != Color.WHITE and slate.modulate == Color.WHITE)
	chk("a disabled ShopButton shows the locked primary face and dims its content", shop.get_theme_stylebox("disabled") == ButtonKit.box("primary", "locked") and ButtonKit.is_dimmed(shop) and (shop.get_child(0) as Control).modulate != Color.WHITE and shop.modulate == Color.WHITE)
	chk("a disabled HomeIconButton shows the locked face and dims its icon", gold_icon.get_theme_stylebox("disabled") == ButtonKit.box("secondary", "locked") and ButtonKit.is_dimmed(gold_icon) and (gold_icon.get_child(0) as Control).modulate != Color.WHITE)
	chk("a disabled HangTab draws the locked face of its own and dims its row", tab.current_box() != null and _lum(tab.current_box()) < _lum(HomeChrome.make("tab_cursed")) * 0.75 and tab.row.modulate != Color.WHITE and tab.row.modulate.a < 1.0)
	chk("a disabled plain kit button reads its locked face and its locked text", plain.get_theme_stylebox("disabled") == ButtonKit.box("reward", "locked") and plain.get_theme_color("font_disabled_color") == ButtonKit.TEXT_LOCKED)
	var locked_hole: bool = true
	for b: Button in [slate, shop, gold_icon]:   # disabled never keeps the glow of its role
		if (b.get_theme_stylebox("disabled") as ChamferBox).glow.a != 0.0: locked_hole = false
	chk("a locked button has no glow", locked_hole)
	for b: Button in list:
		b.disabled = false
	await _wait(3)
	chk("when the button opens again its content is given back", not ButtonKit.is_dimmed(slate) and (slate.get_child(0) as Control).modulate == Color.WHITE and (shop.get_child(0) as Control).modulate == Color.WHITE and tab.row.modulate == Color.WHITE and tab.current_box() != null and _lum(tab.current_box()) > 0.04)
	var cursed := CursedButton.new()
	host.add_child(cursed)
	cursed.disabled = true
	await _wait(3)
	chk("CursedButton can be locked", ButtonKit.is_dimmed(cursed) and _same_fill(cursed.get_theme_stylebox("disabled") as ChamferBox, ButtonKit.box("special", "locked")) and _lum(cursed.get_theme_stylebox("disabled") as ChamferBox) < _lum(cursed.get_theme_stylebox("normal") as ChamferBox))
	# the hook gives content back only when nobody changed it meanwhile, and connects once however often a kit call restyles the button
	var own := Button.new()
	var kid := Label.new()
	own.add_child(kid)
	host.add_child(own)
	ButtonKit.style(own, "secondary"); ButtonKit.set_faces(own, "gold"); ButtonKit.attach_lock_dim(own)
	own.disabled = true
	await _wait(2)
	chk("restyling a button does not stack the lock hook", own.draw.get_connections().size() == 1 and kid.modulate != Color.WHITE)
	kid.modulate = Color(1, 0, 0, 1)   # another script changes it while it is locked
	own.disabled = false
	await _wait(2)
	chk("a change made by someone else while locked is not overwritten", kid.modulate == Color(1, 0, 0, 1) and not kid.has_meta(&"lock_orig"))
	host.queue_free()
	await _wait(2)


func test_helpers() -> void:
	var accent := Color(0.95, 0.36, 0.38)
	var m: Button = BattleThemeHelper.make_modal_button("LEAVE", accent, 96.0, 24)
	chk("make_modal_button keeps the free accent colour (no role)", not m.has_meta(&"btn_role") and (m.get_meta(&"btn_accent") as Color) == accent and m.get_theme_stylebox("normal") == ButtonKit.accent_box(accent, "normal"))
	chk("... its locked look comes from the kit", m.get_theme_stylebox("disabled") == ButtonKit.accent_box(accent, "locked") and _lum(m.get_theme_stylebox("disabled") as ChamferBox) < _lum(m.get_theme_stylebox("normal") as ChamferBox) * 0.75)
	chk("... and the accent shows in the rim", (m.get_theme_stylebox("normal") as ChamferBox).rim_light.r > (m.get_theme_stylebox("normal") as ChamferBox).rim_light.b)
	var r: Button = BattleThemeHelper.make_modal_button("OPEN", accent, 96.0, 24, "primary")
	chk("make_modal_button: a role wins over the accent", str(r.get_meta(&"btn_role")) == "primary" and r.get_theme_stylebox("normal") == ButtonKit.box("primary") and not r.has_meta(&"btn_accent"))
	var sk := Button.new()
	BattleThemeHelper.style_skill_button(sk)
	chk("style_skill_button is a secondary kit button", str(sk.get_meta(&"btn_role")) == "secondary" and sk.get_theme_stylebox("disabled") == ButtonKit.box("secondary", "locked"))
	var th := Button.new()
	BattleThemeHelper.style_thumb_button(th, Color(0.35, 0.92, 1.0), Color(0.06, 0.15, 0.20, 0.98))
	var tn: ChamferBox = th.get_theme_stylebox("normal") as ChamferBox
	var tl: ChamferBox = th.get_theme_stylebox("disabled") as ChamferBox
	chk("DODGE keeps its cyan; locked it is grey, dark, without glow", tn.rim_light.b > tn.rim_light.r and tl.glow.a == 0.0 and _lum(tl) < _lum(tn) and tl.rim_light.s < 0.2)
	for n: Button in [m, r, sk, th]: n.free()
