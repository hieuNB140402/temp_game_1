class_name EndScreen
extends Control
## The end of a run, won or lost, in every mode, and the Second Wind before a fall: the fight stays on the upper part of the screen (the hero
## stands there, or the enemy that is left looms over him), the title over it, and the result where the skills were: experience, loot as
## pictures, what else counts, ways to grow, the buttons at the foot. One spec a call (`open`); it goes with the ModalOverlay it lies on.
##
## spec: won, title, exp (bool, default true), note (one line), facts [{cap, text, gold}], loot {currency: amount}, items [gear or Relic ids],
## lost {currency: amount}, grow (bool), hint (what the first button leads to), buttons [button spec]: see `btn`.

const TITLE_PX: int = 84
const TITLE_W: float = 700.0
const SIDE: float = 50.0
const PAD: float = 44.0             # from the panel's rim to its first and last line
const GAP: int = 20
const HERO_GROWS: float = 1.25
const FOE_GROWS: float = 1.3
const FOE_STEP: float = 70.0
const ROAD_ROOM: float = EndRoad.H + 60.0   # a long phone has this much over: the road of the run goes there

var spec: Dictionary = {}
var title_lbl: Label
var note_lbl: Label                 # null when the spec has none
var btn_box: VBoxContainer
var loot: EndLoot
var _hud: BattleHUD
var _top: Control
var _plate: Panel
var _exp_slot: VBoxContainer        # stays through a second `open` (an ad paid): the experience is told once
var _body: VBoxContainer
var _moved: Tween
var _room: float = 0.0              # the height the column may take: down to the safe area


static func attach(hud: BattleHUD) -> EndScreen:
	var e := EndScreen.new()
	e.name = "EndScreen"
	e._hud = hud
	hud.modal_overlay.color = Color(0.0, 0.0, 0.0, 0.0)   # the fight stays bright
	hud.modal_overlay.add_child(e)
	return e


## A button of the foot. `id` is its node name; `lead` an icon with a short text before the rest ("ad", "x2").
static func btn(id: String, role: String, text: String, on_press: Callable, more: Dictionary = {}) -> Dictionary:
	var d: Dictionary = {"id": id, "role": role, "text": text, "press": on_press}
	d.merge(more)
	return d


static func home_btn(hud: BattleHUD) -> Dictionary: return btn("HomeBtn", "secondary", "RETURN HOME", hud._on_home_pressed)


func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var shade := TextureRect.new()   # the sky darkens behind the title
	var g := Gradient.new()
	g.set_color(0, Color(0.0, 0.0, 0.0, 0.78)); g.set_color(1, Color(0.0, 0.0, 0.0, 0.0))
	var gt := GradientTexture2D.new()
	gt.gradient = g; gt.width = 4; gt.height = 64; gt.fill_to = Vector2(0.0, 1.0)
	shade.texture = gt
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	shade.offset_bottom = 520.0
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	_top = VBoxContainer.new()
	(_top as VBoxContainer).add_theme_constant_override("separation", 56)
	_top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_top)
	_plate = Panel.new()
	_plate.add_theme_stylebox_override("panel", HomeChrome.make("plate"))
	add_child(_plate)
	var column := VBoxContainer.new()
	column.name = "Column"
	column.add_theme_constant_override("separation", GAP)
	_plate.add_child(column)
	_exp_slot = VBoxContainer.new()
	_exp_slot.name = "ExpSlot"
	column.add_child(_exp_slot)
	_body = VBoxContainer.new()
	_body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_body.add_theme_constant_override("separation", GAP)
	column.add_child(_body)
	_body.show_behind_parent = true   # LEVEL UP and its fire go over the loot; a z_index on them would show through the boards opened over this screen


func _ready() -> void:
	resized.connect(_lay_out)
	visibility_changed.connect(func() -> void: if not is_visible_in_tree(): _let_go())
	ResponsiveLayout.on_safe_area_changed(self, _lay_out)


## Shows `s`. `after`: seconds to wait first (a hero whose death is worth seeing).
func open(s: Dictionary, after: float = 0.0) -> void:
	spec = s
	if after > 0.0:
		_hud.modal_overlay.visible = false
		VfxKit.later(self, after, func() -> void: if _hud.fsm.current_state == BattleFSM.State.BATTLE_DEFEAT: open(s))
		return
	AbyssOverlay.clear_toasts(_hud._exp_overlay)
	_hud._pause.set_available(false)
	for c: Node in _hud.get_children():   # the HUD of the fight is not drawn; what it shows and hides meanwhile stays its own business
		if c is CanvasItem and c != _hud.modal_overlay: (c as CanvasItem).visibility_layer = 0
	_build_top()
	_lay_out()
	if bool(s.get("exp", true)): ExpCard.show_on(_exp_slot)
	_build_body()
	var was: bool = _hud.modal_overlay.visible
	_hud.modal_overlay.visible = true
	if not was: UiTap.view(self); UiMotion.slide_in(_plate, 60.0, 0.32)
	_pose()


func _let_go() -> void:
	for c: Node in _hud.get_children():
		if c is CanvasItem: (c as CanvasItem).visibility_layer = 1
	if _hud.fsm.current_state == BattleFSM.State.BATTLE_DEFEAT: return   # the Second Wind turned down: the enemy goes on looming while the hero falls
	if _moved != null: _moved.kill(); _moved = null
	_hud.hero_actor.scale = Vector2.ONE
	_hud.enemy_actor.scale = Vector2.ONE


## Won, the hero grows a little where he stands; lost, the enemy comes closer.
func _pose() -> void:
	if _moved != null: _moved.kill()
	var won: bool = bool(spec.get("won", false))
	var who: UnitActor = _hud.hero_actor if won else _hud.enemy_actor
	_moved = who.create_tween()
	_moved.tween_property(who, "scale", Vector2.ONE * (HERO_GROWS if won else FOE_GROWS), 0.7).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


func _build_top() -> void:
	_clear(_top)
	var won: bool = bool(spec.get("won", false))
	var mid := CenterContainer.new()
	mid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_top.add_child(mid)
	title_lbl = Label.new()
	UiTokens.style(title_lbl, "title", UiTokens.GOLD_LIGHT if won else UiTokens.BLOOD_LIGHT)
	title_lbl.add_theme_font_size_override("font_size", TITLE_PX)
	UiLive.plaque(title_lbl, "blood" if won else "iron")
	mid.add_child(title_lbl)
	BattleThemeHelper.fit_title(title_lbl, str(spec.get("title", "")), TITLE_W)
	var fsm: BattleFSM = _hud.fsm
	if won or fsm.enemy_hp <= 0 or fsm.enemy_max_hp <= 0 or not fsm.run_fx.first("hazard").is_empty(): return
	var line := CenterContainer.new()   # what is left of the one who won
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_top.add_child(line)
	var bar := ProgressBar.new()
	bar.name = "FoeBar"
	bar.show_percentage = false
	bar.custom_minimum_size = Vector2(620.0, 46.0)
	bar.max_value = fsm.enemy_max_hp; bar.value = fsm.enemy_hp
	StoneBar.dress(bar, Color("ff5a55"), Color("8a1420"), 3.0)
	line.add_child(bar)
	var pct: Label = ArchiveArt.text("%d%%" % maxi(1, roundi(100.0 * float(fsm.enemy_hp) / float(fsm.enemy_max_hp))), 32, UiKit.CREAM)
	pct.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bar.add_child(pct)


## The result, for the room there is: the buttons one under the other, or HOME beside the last one, then the loot in smaller tiles; the road of the run when
## a long phone has room over.
func _build_body() -> void:
	var room: float = _room - (_exp_slot.get_combined_minimum_size().y + GAP if _exp_slot.get_child_count() > 0 else 0.0)
	_exp_slot.visible = _exp_slot.get_child_count() > 0
	_fill(false, false)
	var need: float = _body.get_combined_minimum_size().y
	if need > room:
		_fill(true, false)
		var over: float = _body.get_combined_minimum_size().y - room
		if over > 0.0 and loot != null: _fill(true, false, loot.get_combined_minimum_size().y - over)
	elif need + ROAD_ROOM < room and EndRoad.fits(_hud.fsm.get_node("/root/ExpeditionManager")): _fill(false, true)


func _fill(beside: bool, road: bool, loot_h: float = INF) -> void:
	_clear(_body)
	note_lbl = null; loot = null
	if road: _body.add_child(EndRoad.make(_hud.get_tree().root.get_node("ExpeditionManager"), bool(spec.get("won", false))))
	if not str(spec.get("note", "")).is_empty():
		note_lbl = ArchiveArt.text(str(spec["note"]), 28, UiKit.CREAM, true, true)
		note_lbl.custom_minimum_size.x = _width()
		_body.add_child(note_lbl)
	var facts: Array = spec.get("facts", []) as Array
	if not facts.is_empty(): _body.add_child(_facts(facts))
	var pay: Dictionary = spec.get("loot", {}) as Dictionary
	var items: Array = spec.get("items", []) as Array
	_space()
	if EndLoot.count(pay, items) > 0:
		loot = EndLoot.make(pay, items, _width(), loot_h)
		_body.add_child(loot)
	if EndLoot.count(spec.get("lost", {}) as Dictionary, []) > 0: _body.add_child(EndLoot.lost_row(spec["lost"] as Dictionary))
	if bool(spec.get("grow", false)): _body.add_child(EndGrow.make(_hud))
	_space()
	btn_box = VBoxContainer.new()
	btn_box.name = "Buttons"
	btn_box.add_theme_constant_override("separation", GAP)
	_body.add_child(btn_box)
	if not str(spec.get("hint", "")).is_empty(): btn_box.add_child(ArchiveArt.text(str(spec["hint"]), 26, UiTokens.TEXT_MUTED))
	var list: Array = spec.get("buttons", []) as Array
	for i: int in list.size():
		var b: ShopButton = _button(list[i] as Dictionary)
		if beside and i == list.size() - 1 and i > 0:   # HOME stands small, left of the one before it; CONTINUE right of the ad
			var last: Control = btn_box.get_child(-1) as Control
			var row := HBoxContainer.new()
			row.add_theme_constant_override("separation", GAP)
			btn_box.add_child(row)
			last.reparent(row, false)
			row.add_child(b)
			b.custom_minimum_size.y = maxf(b.custom_minimum_size.y, last.custom_minimum_size.y)
			if str((list[i] as Dictionary)["role"]) == "secondary": row.move_child(b, 0); b.size_flags_stretch_ratio = 0.55
		else: btn_box.add_child(b)


## At the end of the frame: the button that led here is still busy with its tap.
static func _clear(box: Node) -> void:
	for c: Node in box.get_children():
		box.remove_child(c)
		c.queue_free()


func _space() -> void:
	var c := Control.new()
	c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_body.add_child(c)


func _button(d: Dictionary) -> ShopButton:
	var b := ShopButton.new()
	b.name = str(d["id"])
	var main: bool = str(d["role"]) == "primary"
	b.setup("", str(d.get("icon", "")), str(d["text"]), str(d["role"]), 46 if main else 36)
	ButtonKit.assign(b, str(d["role"]))
	if d.has("lead"): b.set_lead(str(d["lead"]), str(d.get("lead_text", "")))
	if str(d.get("icon", "")) == "torch": b._icon.custom_minimum_size = UiKit.TORCH_BOX
	b.custom_minimum_size.y = 144.0 if main else (128.0 if str(d["role"]) == "reward" else 108.0)
	b.disabled = bool(d.get("off", false))
	b.pressed.connect(d["press"] as Callable)
	if main or str(d["role"]) == "reward": UiLive.shine(b)
	return b


## "TRIES 2", "BEST 12": a small word over its number, one chip each.
func _facts(list: Array) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.name = "Facts"
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 14)
	for f: Dictionary in list:
		var chip := PanelContainer.new()
		var face: ChamferBox = HomeChrome.make("chip")
		face.content_margin_top = 16.0; face.content_margin_bottom = 14.0   # the words keep clear of the stone rim
		chip.add_theme_stylebox_override("panel", face)
		chip.custom_minimum_size.x = 300.0
		if list.size() > 1: chip.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(chip)
		var vb := VBoxContainer.new()
		vb.add_theme_constant_override("separation", -4)
		chip.add_child(vb)
		vb.add_child(ArchiveArt.text(str(f["cap"]), 22, UiKit.GOLD if bool(f.get("gold", false)) else UiTokens.TEXT_MUTED))
		vb.add_child(ArchiveArt.text(str(f["text"]), 36, UiKit.GOLD if bool(f.get("gold", false)) else UiKit.CREAM))
	return row


func _width() -> float: return _plate.size.x - SIDE * 2.0


## The panel begins where the fight's own does; on a tablet it keeps the content column.
func _lay_out() -> void:
	if not is_inside_tree(): return
	var m: Dictionary = ResponsiveLayout.get_column_margins(self)
	var vp: Vector2 = get_viewport_rect().size
	var y: float = float(ResponsiveLayout.compute_arena_metrics(vp)["arena_bottom_y"])
	_top.position = Vector2(float(m["left"]), float(m["top"]) + 78.0)
	_top.size = Vector2(vp.x - float(m["left"]) - float(m["right"]), 0.0)
	_plate.position = Vector2(float(m["left"]), y)
	_plate.size = Vector2(vp.x - float(m["left"]) - float(m["right"]), vp.y - y + 12.0)   # its lower rim is off the screen
	var col: Control = _plate.get_node("Column") as Control
	col.position = Vector2(SIDE, PAD)
	_room = _plate.size.y - 12.0 - PAD * 1.6 - float(m["bottom"])
	col.size = Vector2(_width(), _room)
