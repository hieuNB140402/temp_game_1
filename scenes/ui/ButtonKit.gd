class_name ButtonKit
extends RefCounted
## The one button kit (docs/ai_specs/10_redesign.md section 7). Five roles, each with the states normal, hover, pressed and locked,
## plus ONE shared "selected" face (bright ember, for tabs, filter chips and choices):
##   primary (ember: EQUIP, START, MERGE, OPEN, BUY)   reward (gold: UPGRADE, CLAIM, WATCH AD)   secondary (slate: CLOSE, CANCEL, UNEQUIP)
##   danger (blood red: a screen's corner X, abandon, give up)   special (violet: the S chest, Curses)
## `box(role, state)` is cached: one ChamferBox per role and state, shared by every button, never changed by a caller (duplicate it
## for a margin change). Every older kit (HomeChrome, HudChrome, ShopStyle, UiTheme, BattleThemeHelper, SlateButton, HomeIconButton,
## HangTab) builds its button faces from here. A button that is `disabled` shows the locked face, and its content (icon, label,
## caption) is dimmed by one hook (`attach_lock_dim`), so a locked button never looks pressable.

const ROLES: Array[String] = ["primary", "reward", "secondary", "danger", "special"]
const STATES: Array[String] = ["normal", "hover", "pressed", "selected", "locked"]
const SELECTED: String = "selected"
## The older family names (HomeChrome "slate", "gold", "nav_active", "play"; HudChrome "btn"; ShopStyle "violet"; the theme kinds) -> role.
const FAMILY_ROLE: Dictionary = {
	"slate": "secondary", "btn": "secondary", "tab": "secondary", "secondary": "secondary",
	"gold": "reward", "reward": "reward",
	"play": "primary", "primary": "primary",
	"danger": "danger",
	"violet": "special", "cursed": "special", "tab_cursed": "special", "special": "special",
	"nav_active": "selected", "selected": "selected"}
const STATE_ALIAS: Dictionary = {"press": "pressed", "disabled": "locked", "hover_pressed": "pressed"}
## The label of a button: cream; locked: a muted grey-brown. Both keep the ink outline.
const TEXT: Color = UiTokens.TEXT
const TEXT_LOCKED: Color = Color("857b70")
## What a locked button's content (icon, label, caption) is multiplied by.
const LOCK_CONTENT: Color = Color(0.58, 0.56, 0.6, 0.9)

static var _boxes: Dictionary = {}
static var _accents: Dictionary = {}
static var _empty: StyleBoxEmpty = StyleBoxEmpty.new()


## The role behind an older family name or a role name ("selected" for the nav_active family); unknown names are secondary.
static func role_of(family: String) -> String:
	return str(FAMILY_ROLE.get(family, "secondary"))


## The cached face of `role` in `state`. `state` "selected" gives the shared selected face whatever the role; the role "selected"
## gives that face in any state (hover, pressed, locked). Older family names are accepted as roles.
static func box(role: String, state: String = "normal") -> ChamferBox:
	var st: String = str(STATE_ALIAS.get(state, state))
	var r: String = role if role in ROLES or role == SELECTED else role_of(role)
	if st == SELECTED:
		r = SELECTED; st = "normal"
	elif not st in STATES:
		st = "normal"
	var key: String = r + "/" + st
	if not _boxes.has(key):
		_boxes[key] = ButtonKitFaces.build(r, st)
	return _boxes[key] as ChamferBox


## A face by an older kind name: "slate", "gold_hover", "play_press", "nav_active_disabled", "violet", "btn_disabled", "danger_press"...
static func from_kind(kind: String) -> ChamferBox:
	var state: String = "normal"
	var family: String = kind
	for sfx: Array in [["_hover", "hover"], ["_press", "pressed"], ["_disabled", "locked"]]:
		if kind.ends_with(str(sfx[0])):
			state = str(sfx[1]); family = kind.left(kind.length() - str(sfx[0]).length())
			break
	return box(role_of(family), state)


## True when `kind` ("gold_hover", "play"...) is a face of one of `families`.
static func is_kind_of(kind: String, families: Array[String]) -> bool:
	for sfx: String in ["_hover", "_press", "_disabled"]:
		if kind.ends_with(sfx):
			return kind.left(kind.length() - sfx.length()) in families
	return kind in families


## A face that wears an accent colour (the free colour argument of BattleThemeHelper.make_modal_button), cached per colour and state.
static func accent_box(col: Color, state: String = "normal") -> ChamferBox:
	var st: String = str(STATE_ALIAS.get(state, state))
	var key: String = col.to_html() + "/" + st
	if not _accents.has(key):
		var base: ChamferBox = ButtonKitFaces.accent(col)
		_accents[key] = base if st == "normal" else ButtonKitFaces.derive(base, st if st in ["hover", "pressed"] else "locked")
	return _accents[key] as ChamferBox


## The locked face of any ChamferBox (a button with a colour of its own, like DODGE and PARRY, gets its locked look this way).
static func locked_of(src: ChamferBox) -> ChamferBox:
	return ButtonKitFaces.derive(src, "locked")


## The five faces (normal, hover, pressed, disabled = locked, focus empty) of a role or older family name on `btn`, its `btn_role`
## meta, and the hook that dims its content while it is disabled. `selected` (or the family nav_active) uses the selected face.
static func set_faces(btn: Button, role_or_family: String, selected: bool = false) -> void:
	var face: String = role_of(role_or_family)
	var sel: bool = selected or face == SELECTED
	if face == SELECTED:
		face = "secondary"   # a selected tab is a secondary button that is picked
	btn.set_meta(&"btn_role", face)
	btn.set_meta(&"btn_selected", sel)
	var r: String = SELECTED if sel else face
	for st: String in ["normal", "hover", "pressed", "disabled", "hover_pressed", "focus"]:
		var sb: StyleBox = _empty
		match st:
			"normal": sb = box(r, "normal")
			"hover": sb = box(r, "hover")
			"pressed", "hover_pressed": sb = box(r, "pressed")
			"disabled": sb = box(r, "locked")
		btn.add_theme_stylebox_override(st, sb)
	attach_lock_dim(btn)


## `set_faces` plus the label colours (cream, locked grey-brown, ink outline). The size and font stay the caller's.
static func style(btn: Button, role: String, selected: bool = false) -> void:
	set_faces(btn, role, selected)
	for c: Array in [["font_color", TEXT], ["font_focus_color", TEXT], ["font_hover_color", TEXT.lightened(0.12)],
			["font_pressed_color", TEXT.darkened(0.08)], ["font_hover_pressed_color", TEXT.darkened(0.08)],
			["font_disabled_color", TEXT_LOCKED], ["font_outline_color", UiTokens.INK]]:
		btn.add_theme_color_override(str(c[0]), c[1] as Color)
	btn.add_theme_constant_override("outline_size", 4)


## The UiTheme type of each role: a button drawn by the theme (a .tscn button, a plain `Button.new()`) plays a role through `assign`.
const THEME_TYPE: Dictionary = {"primary": "BtnPrimary", "reward": "BtnGold", "secondary": "", "danger": "BtnDanger", "special": "BtnCursed"}


## Gives a THEME-drawn button its role: the matching UiTheme type (the faces and the label colours come from the theme), the `btn_role`
## meta a test audits, and the hook that dims its content while it is locked. `selected` marks a picked tab-like button (`btn_selected`);
## use `style` instead when the button needs the selected FACE.
static func assign(btn: Button, role: String, selected: bool = false) -> void:
	if selected:
		style(btn, role, true)
		return
	var r: String = role if role in ROLES else "secondary"
	btn.theme_type_variation = str(THEME_TYPE[r])
	btn.set_meta(&"btn_role", r)
	btn.set_meta(&"btn_selected", false)
	attach_lock_dim(btn)


## Marks a button that is a CARD or a bare touch target, not a role button (a poster, a floor, a tier, a Curse row, a Blessing card, a
## skill node, a gear cell, the invisible tap over the hero): `reason` says why it has no role. The role audit (tests/test_button_roles.gd) accepts it.
static func card(btn: Button, reason: String) -> void:
	btn.set_meta(&"btn_card", reason)


## The five faces of a theme type (Button, BtnPrimary...): the theme's own buttons take the same boxes as the code-built ones.
static func theme_faces(t: Theme, type_name: String, role: String) -> void:
	t.set_stylebox("normal", type_name, box(role, "normal"))
	t.set_stylebox("hover", type_name, box(role, "hover"))
	t.set_stylebox("pressed", type_name, box(role, "pressed"))
	t.set_stylebox("hover_pressed", type_name, box(role, "pressed"))
	t.set_stylebox("disabled", type_name, box(role, "locked"))
	t.set_stylebox("focus", type_name, _empty)


## Dims the content of `btn` (its children, or just `targets`) while it is disabled, and gives it back when it is not. The hook runs
## on the button's own redraw, which a change of `disabled` always asks for; the button's own `modulate` is never touched.
static func attach_lock_dim(btn: Button, targets: Array = []) -> void:
	if not targets.is_empty():
		btn.set_meta(&"lock_targets", targets)
	if btn.has_meta(&"lock_hook"):
		return
	btn.set_meta(&"lock_hook", true)
	btn.draw.connect(sync_lock_dim.bind(btn))
	sync_lock_dim(btn)


## Applies the dim now (the hook calls it on every redraw; a test can call it after setting `disabled`).
static func sync_lock_dim(btn: Button) -> void:
	if not is_instance_valid(btn):
		return
	var locked: bool = btn.disabled
	btn.set_meta(&"lock_dimmed", locked)
	var nodes: Array = btn.get_meta(&"lock_targets", []) as Array
	if nodes.is_empty():
		nodes = btn.get_children()
	for n: Variant in nodes:
		var c: CanvasItem = n as CanvasItem
		if c == null or not is_instance_valid(c):
			continue
		if locked and not c.has_meta(&"lock_orig"):
			c.set_meta(&"lock_orig", c.modulate)
			c.modulate = c.modulate * LOCK_CONTENT
			c.set_meta(&"lock_set", c.modulate)
		elif not locked and c.has_meta(&"lock_orig"):
			if c.modulate.is_equal_approx(c.get_meta(&"lock_set") as Color):   # somebody else changed it meanwhile: leave theirs
				c.modulate = c.get_meta(&"lock_orig") as Color
			c.remove_meta(&"lock_orig")
			c.remove_meta(&"lock_set")


## True while the hook has dimmed `btn` (it is disabled and has been redrawn or synced since).
static func is_dimmed(btn: Button) -> bool:
	return bool(btn.get_meta(&"lock_dimmed", false))
