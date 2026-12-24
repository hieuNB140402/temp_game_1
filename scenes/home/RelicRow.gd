class_name RelicRow
extends HBoxContainer
## The Hero tab's three Relic slots under the name plate (RelicVault): an equipped Relic shows its icon, name and level; an open slot is
## empty; a closed one shows a lock and what opens it. Tapping an open slot opens RelicPopup for it. Slate frames, as on Home.

signal changed

const RARITY_TINT: Dictionary = {"COMMON": Color(1.0, 1.0, 1.0), "RARE": Color(0.62, 0.80, 1.0), "EPIC": Color(0.88, 0.62, 1.0)}
const RARITY_COL: Dictionary = {"COMMON": Color(0.86, 0.84, 0.78), "RARE": Color(0.45, 0.72, 1.0), "EPIC": Color(0.82, 0.55, 1.0)}

var hero_id: String = ""
var _shows: int = 0   # what the row shows now (a hash): the same again costs nothing


func refresh(new_hero_id: String) -> void:
	hero_id = new_hero_id
	var open: int = RelicVault.slots_open()
	var eq: Array[String] = RelicVault.equipped(hero_id)
	var key: int = [hero_id, open, eq, eq.map(func(id: String) -> int: return RelicVault.level(id) if not id.is_empty() else 0)].hash()
	if key == _shows:
		return
	_shows = key
	add_theme_constant_override("separation", 12)
	for c: Node in get_children(): c.queue_free()
	for i: int in range(eq.size()):
		add_child(_slot(i, eq[i], i < open))


func _slot(i: int, id: String, open: bool) -> Button:
	var b := Button.new()
	b.name = "RelicSlot%d" % (i + 1)
	b.custom_minimum_size = Vector2(0, 120)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.focus_mode = Control.FOCUS_NONE
	HomeChrome.states(b, "slate")
	var hb := HBoxContainer.new()   # the picture on the left, the words beside it
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 18)
	hb.offset_top = 8.0; hb.offset_bottom = -8.0
	hb.add_theme_constant_override("separation", 8)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(hb)
	var d: Dictionary = RelicVault.def(id)
	var ic: TextureRect = UiKit.icon_rect("lock" if not open else str(d.get("icon", "star")) if not id.is_empty() else "star", 92 if not id.is_empty() else 64)
	ic.modulate = Color(1, 1, 1, 1.0 if not id.is_empty() else (0.55 if not open else 0.25))
	hb.add_child(ic)
	var vb := VBoxContainer.new()
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 0)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(vb)
	var top := Label.new()
	var bottom := Label.new()
	for l: Label in [top, bottom]:
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_constant_override("line_spacing", -1)
		vb.add_child(l)
	if not open:
		top.text = "LOCKED"; bottom.text = RelicVault.slot_label(i)
		UiTokens.style(top, "caption", UiTokens.TEXT_DIM); UiTokens.style(bottom, "caption", UiTokens.TEXT_MUTED)
		b.disabled = true
	elif id.is_empty():
		top.text = Loc.t("RELIC %d") % (i + 1); bottom.text = "empty"
		UiTokens.style(top, "caption", UiTokens.TEXT_MUTED); UiTokens.style(bottom, "caption", UiTokens.TEXT_DIM)
		b.self_modulate = Color(0.75, 0.75, 0.8)
	else:
		var rarity: String = str(d.get("rarity", "COMMON"))
		top.text = str(d.get("name", "")); bottom.text = "%s  Lv.%d" % [Loc.t(rarity), RelicVault.level(id)]
		UiTokens.style(top, "caption", UiTokens.TEXT); UiTokens.style(bottom, "caption", RARITY_COL.get(rarity, UiTokens.TEXT) as Color)
		b.self_modulate = RARITY_TINT.get(rarity, Color.WHITE) as Color
	for l: Label in [top, bottom]: l.add_theme_font_size_override("font_size", 20)
	b.pressed.connect(func() -> void: open_slot(i))
	return b


func open_slot(i: int) -> void:
	if i >= RelicVault.slots_open(): return
	var popup := RelicPopup.new()
	GearInfo.popup_host(self).add_child(popup)
	popup.open_for(hero_id, i)
	popup.closed.connect(func() -> void: refresh(hero_id); changed.emit())
