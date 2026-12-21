extends SceneTree
## The ButtonKit sheet (Phase 4A), run on a copy under Xvfb:
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s res://tools/rig/buttons_kit_shot.gd -- <out dir>
## Writes kit_roles_states.png (5 roles x normal, hover, pressed, selected, locked: each cell a real SlateButton, icon + text, the
## hover and pressed faces forced through the style, locked = `disabled`) and kit_widgets.png (the same kit on the real widgets:
## the theme types, ShopButton, HomeIconButton, HangTab, CursedButton, DODGE / PARRY, a modal button with a free accent colour).

const STATES: Array[String] = ["normal", "hover", "pressed", "selected", "locked"]
const ROLE_USE: Dictionary = {"primary": "EQUIP START\nMERGE OPEN BUY", "reward": "UPGRADE CLAIM\nWATCH AD", "secondary": "CLOSE CANCEL\nUNEQUIP",
		"danger": "corner X\nabandon, give up", "special": "S chest\nCurses"}
const ROLE_TEXT: Dictionary = {"primary": "OPEN", "reward": "CLAIM", "secondary": "CLOSE", "danger": "GIVE UP", "special": "OPEN S"}

var out: String = ""
var host: Control


func _wait(n: int) -> void:
	for i: int in range(n): await process_frame


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	DirAccess.make_dir_recursive_absolute(out)
	await _wait(3)
	await _roles_sheet()
	await _widgets_sheet()
	print("DONE")
	quit()


func _begin() -> void:
	host = Control.new()
	host.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(host)
	var bg := ColorRect.new()
	bg.color = Color("14121a")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	host.add_child(bg)


func _label(text: String, fs: int, col: Color, pos: Vector2, width: float = 0.0, align: int = HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Label.new()
	l.text = text
	l.position = pos
	if width > 0.0:
		l.size = Vector2(width, float(fs) * 1.4)
		l.horizontal_alignment = align as HorizontalAlignment
	UiKit.style_label(l, fs, col, 4)
	host.add_child(l)
	return l


func _snap(file: String) -> void:
	await _wait(6)
	root.get_viewport().get_texture().get_image().save_png("%s/%s" % [out, file])
	host.queue_free()
	await _wait(3)


func _cell(role: String, state: String, pos: Vector2, size: Vector2, fs: int = 28) -> SlateButton:
	var b := SlateButton.new().setup(str(ROLE_TEXT[role]), "key", role, fs)
	b.position = pos
	b.custom_minimum_size = size
	b.size = size
	match state:
		"hover": b.add_theme_stylebox_override("normal", ButtonKit.box(role, "hover"))
		"pressed": b.add_theme_stylebox_override("normal", ButtonKit.box(role, "pressed"))
		"selected": b.set_family("nav_active")
		"locked": b.disabled = true
	host.add_child(b)
	return b


func _roles_sheet() -> void:
	_begin()
	_label("ButtonKit: 5 roles x 5 states", 56, UiKit.GOLD, Vector2(40.0, 30.0))
	_label("locked = the face greyed, darkened, no glow, no studs; content dimmed", 22, UiTokens.TEXT_MUTED, Vector2(40.0, 112.0))
	var x0: float = 168.0
	var cw: float = 160.0
	var gap: float = 10.0
	for i: int in range(STATES.size()):
		_label(STATES[i].to_upper(), 26, UiKit.CREAM, Vector2(x0 + float(i) * (cw + gap), 170.0), cw, HORIZONTAL_ALIGNMENT_CENTER)
	var y: float = 220.0
	var rh: float = 150.0
	for role: String in ButtonKit.ROLES:
		_label(role.to_upper(), 22, UiKit.GOLD, Vector2(14.0, y + 22.0))
		_label(str(ROLE_USE[role]), 15, UiTokens.TEXT_MUTED, Vector2(14.0, y + 56.0))
		for i: int in range(STATES.size()):
			_cell(role, STATES[i], Vector2(x0 + float(i) * (cw + gap), y), Vector2(cw, 110.0), 26)
		y += rh
	# the same faces at a second size, and a locked row beside the live one, so the dim reads against a neighbour
	_label("selected is one shared face (the bottom tabs, filter chips, the language and FPS choice)", 22, UiTokens.TEXT_MUTED, Vector2(40.0, y + 6.0))
	y += 60.0
	_label("LOCKED NEXT TO LIVE (same size)", 26, UiKit.CREAM, Vector2(40.0, y))
	y += 50.0
	var x: float = 40.0
	for role: String in ButtonKit.ROLES:
		_cell(role, "normal", Vector2(x, y), Vector2(176.0, 100.0), 26)
		_cell(role, "locked", Vector2(x, y + 116.0), Vector2(176.0, 100.0), 26)
		x += 196.0
	y += 250.0
	_label("HOVER / PRESSED SIDE BY SIDE ON A WIDE BUTTON", 26, UiKit.CREAM, Vector2(40.0, y))
	y += 50.0
	var states3: Array[String] = ["normal", "hover", "pressed"]
	for k: int in range(states3.size()):
		var wide := _cell("primary", states3[k], Vector2(40.0 + float(k) * 350.0, y), Vector2(330.0, 130.0))
		wide.label.text = "START  " + states3[k]
	y += 170.0
	for k: int in range(states3.size()):
		var wide := _cell("secondary", states3[k], Vector2(40.0 + float(k) * 350.0, y), Vector2(330.0, 130.0))
		wide.label.text = "CLOSE  " + states3[k]
	await _snap("kit_roles_states.png")


func _widgets_sheet() -> void:
	_begin()
	_label("ButtonKit on the real widgets", 56, UiKit.GOLD, Vector2(40.0, 30.0))
	var y: float = 130.0
	_label("THEME TYPES (plain Buttons): normal / locked", 26, UiKit.CREAM, Vector2(40.0, y))
	y += 46.0
	var variations: Array[String] = ["", "BtnSecondary", "BtnPrimary", "BtnGold", "BtnDanger", "BtnCursed"]
	for i: int in range(variations.size()):
		for locked: int in range(2):
			var b := Button.new()
			b.text = (variations[i] if variations[i] != "" else "Button").trim_prefix("Btn").to_upper()
			b.theme_type_variation = variations[i]
			b.disabled = locked == 1
			b.position = Vector2(40.0 + float(locked) * 520.0, y + float(i) * 82.0)
			b.size = Vector2(460.0, 74.0)
			host.add_child(b)
	y += 6.0 * 82.0 + 8.0
	_label("SHOP BUTTONS: open / shut (play, gold, violet, slate)", 26, UiKit.CREAM, Vector2(40.0, y))
	y += 46.0
	var fams: Array[String] = ["play", "gold", "violet", "slate"]
	for i: int in range(fams.size()):
		for locked: int in range(2):
			var sb := ShopButton.new().setup("1 KEY" if i % 2 == 0 else "", "key", "OPEN" if i != 1 else "WATCH AD", fams[i], 30)
			sb.disabled = locked == 1
			sb.position = Vector2(40.0 + float(locked) * 520.0, y + float(i) * 100.0)
			sb.size = Vector2(460.0, 92.0)
			host.add_child(sb)
	y += 4.0 * 100.0 + 8.0
	_label("HOME ICON BUTTONS / HANG TABS: normal, selected, ready (gold), locked", 26, UiKit.CREAM, Vector2(40.0, y))
	y += 46.0
	for i: int in range(4):
		var ib := HomeIconButton.new()
		ib.frame_name = "slate"; ib.caption = "DAILY"; ib.icon_name = "gift"; ib.icon_px = 56; ib.font_size = 22
		host.add_child(ib)
		ib.position = Vector2(40.0 + float(i) * 190.0, y)
		ib.size = Vector2(170.0, 140.0)
		match i:
			1: ib.set_selected(true)
			2: ib.set_ready(true)
			3: ib.disabled = true
	for i: int in range(4):
		var tab: HomeChrome.HangTab = (CursedButton.new() if i >= 2 else HomeChrome.HangTab.new("tab")) as HomeChrome.HangTab
		host.add_child(tab)
		tab.hang = 0.0
		if i < 2:
			var l := Label.new()
			l.text = "AFK"
			UiKit.style_label(l, 28, UiKit.CREAM, 5)
			tab.row.add_child(l)
		tab.position = Vector2(40.0 + float(i) * 255.0, y + 150.0)
		tab.size = Vector2(240.0, 110.0)
		tab.disabled = i % 2 == 1
	y += 270.0
	_label("BATTLE: DODGE / PARRY, modal buttons, skill-tree buttons, arrows", 26, UiKit.CREAM, Vector2(40.0, y))
	y += 46.0
	var thumbs: Array = [["DODGE", Color(0.35, 0.92, 1.0), Color(0.06, 0.15, 0.20, 0.98)], ["PARRY", Color(1.0, 0.84, 0.36), Color(0.17, 0.13, 0.07, 0.98)]]
	for i: int in range(2):
		for locked: int in range(2):
			var tb := Button.new()
			tb.text = str((thumbs[i] as Array)[0])
			BattleThemeHelper.style_thumb_button(tb, (thumbs[i] as Array)[1] as Color, (thumbs[i] as Array)[2] as Color)
			tb.add_theme_font_size_override("font_size", 32)
			tb.disabled = locked == 1
			tb.position = Vector2(40.0 + float(i * 2 + locked) * 255.0, y)
			tb.size = Vector2(240.0, 110.0)
			host.add_child(tb)
	y += 130.0
	for i: int in range(4):
		var mb: Button = BattleThemeHelper.make_modal_button(["RESUME", "EXIT TO HOME", "REROLL", "KEEP FIGHTING"][i], [Color(1.0, 0.84, 0.36), Color(0.95, 0.36, 0.38), Color(0.45, 0.88, 1.0), Color(0.75, 0.7, 0.62)][i] as Color, 96.0, 24, "" if i < 3 else "primary")
		mb.disabled = i == 2
		mb.position = Vector2(40.0 + float(i) * 255.0, y)
		mb.size = Vector2(240.0, 96.0)
		host.add_child(mb)
	y += 116.0
	for i: int in range(2):
		var sk := Button.new()
		sk.text = ["UNLOCK", "EQUIP"][i]
		BattleThemeHelper.style_skill_button(sk)
		sk.add_theme_font_size_override("font_size", 26)
		sk.disabled = i == 1
		sk.position = Vector2(40.0 + float(i) * 255.0, y)
		sk.size = Vector2(240.0, 96.0)
		host.add_child(sk)
	var ar: Button = HomeChrome.arrow(-1, "Arrow")
	ar.position = Vector2(560.0, y); ar.size = Vector2(110.0, 96.0)
	host.add_child(ar)
	var ar2: Button = HomeChrome.arrow(1, "Arrow2")
	ar2.position = Vector2(690.0, y); ar2.size = Vector2(110.0, 96.0)
	ar2.disabled = true
	host.add_child(ar2)
	await _snap("kit_widgets.png")
