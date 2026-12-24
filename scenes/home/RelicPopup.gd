class_name RelicPopup
extends Control
## The Relic list for one slot of one hero (RelicVault): every Relic of data/relics.json, the owned ones first. An owned Relic can be put in
## the slot (moving it from another slot), taken out, or upgraded with Upgrade Stones and Gold; one not found yet shows what it does and
## where Relics come from. Built in code, like SkillTreePopup.

signal closed

var hero_id: String = ""
var slot: int = 0
var _list: VBoxContainer
var _wallet: Dictionary = {}   # currency id -> its CostChip


func open_for(new_hero_id: String, new_slot: int) -> void:
	hero_id = new_hero_id; slot = new_slot
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_build_shell()
	_refresh()
	UiMotion.fade_in(self)


func _build_shell() -> void:
	var dim := ColorRect.new()
	dim.color = Color(0.0, 0.0, 0.0, 0.80)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var column := SafeFrame.new()   # clear of the notch and the bars, centred, at most 1080 wide
	column.pad = Vector4(24.0, 24.0, 24.0, 24.0)
	add_child(column)
	var panel := PanelContainer.new()
	var frame: PixelBox = PixelBox.make("panel"); PixelKinds.margins(frame, 0, 0); panel.add_theme_stylebox_override("panel", frame); UiLive.glints(panel)
	column.add_child(panel)
	var margin := MarginContainer.new()
	for side: String in ["left", "right", "top", "bottom"]: margin.add_theme_constant_override("margin_" + side, 56)
	panel.add_child(margin)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 12)
	margin.add_child(vb)
	var head := HBoxContainer.new()
	vb.add_child(head)
	var title := Label.new()
	title.text = Loc.t("RELICS — SLOT %d") % (slot + 1)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiTokens.style(title, "heading", UiTokens.GOLD_LIGHT)
	head.add_child(title)
	var close_btn := Button.new()
	close_btn.text = "X"; close_btn.custom_minimum_size = Vector2(96, 96)
	close_btn.add_theme_font_size_override("font_size", 28); ButtonKit.assign(close_btn, "danger")
	close_btn.pressed.connect(_on_close)
	head.add_child(close_btn)
	_wallet = CostChip.wallet(vb, ["upgradeStones", "gold"])
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vb.add_child(scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 10)
	scroll.add_child(_list)


func _refresh() -> void:
	var sm: Node = get_tree().root.get_node("SaveManager")
	for cur: String in _wallet: (_wallet[cur] as CostChip).set_amount(int(sm.call("get_currency", cur)))
	for c: Node in _list.get_children(): c.queue_free()
	var owned: Array[Dictionary] = []
	var missing: Array[Dictionary] = []
	for d: Dictionary in get_tree().root.get_node("DataManager").call("get_all_relics"):
		(owned if RelicVault.level(str(d["id"])) > 0 else missing).append(d)
	for d: Dictionary in owned + missing: _list.add_child(_card(d))


func _card(d: Dictionary) -> PanelContainer:
	var id: String = str(d["id"])
	var lvl: int = RelicVault.level(id)
	var eq: Array[String] = RelicVault.equipped(hero_id)
	var card := PanelContainer.new()
	card.theme_type_variation = "Card"
	if lvl <= 0: card.modulate = Color(1, 1, 1, 0.55)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 18)
	card.add_child(hb)
	var ic: TextureRect = UiKit.icon_rect(str(d.get("icon", "star")), 120)
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ic.self_modulate = Color.WHITE if lvl > 0 else Color(0.25, 0.25, 0.3)
	hb.add_child(ic)
	var body := VBoxContainer.new()
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 4)
	hb.add_child(body)
	var rarity: String = str(d.get("rarity", "COMMON"))
	var name_lbl := Label.new()
	name_lbl.text = "%s   %s" % [Loc.t(str(d.get("name", ""))), ("Lv.%d/%d" % [lvl, RelicVault.max_level()]) if lvl > 0 else Loc.t("NOT FOUND")]
	UiTokens.style(name_lbl, "body", RelicRow.RARITY_COL.get(rarity, UiTokens.TEXT) as Color)
	body.add_child(name_lbl)
	var where: String = ""
	var at: int = eq.find(id)
	if at >= 0: where = Loc.t("  ·  IN SLOT %d") % (at + 1)
	var sub := Label.new()
	sub.text = Loc.t(rarity) + where
	UiTokens.style(sub, "caption", UiTokens.TEXT_MUTED)
	body.add_child(sub)
	var desc := Label.new()
	desc.text = RelicVault.describe(id, maxi(1, lvl)) if lvl > 0 else RelicVault.describe(id, 1) + "\n" + Loc.t("Found on Elites, Bosses and in the Abyss.")
	desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiTokens.style(desc, "small", UiTokens.TEXT)
	body.add_child(desc)
	if lvl > 0:
		var cost: Dictionary = RelicVault.upgrade_cost(id)
		if not bool(cost["maxed"]):
			var nxt := Label.new()
			nxt.text = "Lv.%d: %s" % [lvl + 1, RelicVault.describe(id, lvl + 1)]
			nxt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			UiTokens.style(nxt, "caption", UiTokens.JADE_LIGHT)
			body.add_child(nxt)
		var btns := HBoxContainer.new()
		btns.add_theme_constant_override("separation", 10)
		var lift := MarginContainer.new()   # clear of the text above: the buttons glow past their edge
		lift.add_theme_constant_override("margin_top", 14)
		lift.add_child(btns)
		body.add_child(lift)
		var in_this: bool = at == slot
		btns.add_child(_btn("TAKE OUT" if in_this else ("MOVE HERE" if at >= 0 else "EQUIP"), "secondary" if in_this else "primary", false, func() -> void:
			if in_this: RelicVault.unequip(hero_id, slot)
			else: RelicVault.equip(hero_id, id, slot)
			_refresh()))
		btns.add_child(_upgrade_btn(id, cost))
	return card


## UPGRADE with its price as two framed icons and numbers (red where the player is short), or MAXED.
func _upgrade_btn(id: String, cost: Dictionary) -> Button:
	var maxed: bool = bool(cost["maxed"])
	var b: SlateButton = SlateButton.new().setup("MAXED" if maxed else "UPGRADE", "", "reward", 22)
	b.custom_minimum_size = Vector2(0, 96)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.size_flags_stretch_ratio = 1.7
	b.disabled = maxed
	if not maxed:
		var sm: Node = get_tree().root.get_node("SaveManager")
		for cur: String in ["upgradeStones", "gold"]:
			var short: bool = int(sm.call("get_currency", cur)) < int(cost[cur])
			b.label.get_parent().add_child(CostChip.new().setup(cur, int(cost[cur]), 22, short))
			b.disabled = b.disabled or short
	b.pressed.connect(func() -> void:
		if bool(RelicVault.upgrade(id).get("upgraded", false)): _refresh())
	return b


func _btn(text: String, role: String, off: bool, on_press: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(0, 96)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.add_theme_font_size_override("font_size", 22)
	ButtonKit.assign(b, role)
	b.focus_mode = Control.FOCUS_NONE
	b.disabled = off
	b.pressed.connect(on_press)
	return b


func _on_close() -> void:
	closed.emit()
	queue_free()
