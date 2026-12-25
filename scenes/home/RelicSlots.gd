class_name RelicSlots
extends VBoxContainer
## The HERO screen's three Relic slots, a column of square buttons beside the hero (RelicVault): a worn Relic shows its picture and level in the
## colour of its rarity, an open slot is empty (with a red dot while a Relic
## waits unworn), a closed one shows a lock and what opens it. A tap on an open slot opens RelicPopup for it.

signal changed

const RARITY_TINT: Dictionary = {"COMMON": Color(1.0, 1.0, 1.0), "RARE": Color(0.62, 0.80, 1.0), "EPIC": Color(0.88, 0.62, 1.0)}
const RARITY_COL: Dictionary = {"COMMON": Color(0.86, 0.84, 0.78), "RARE": Color(0.45, 0.72, 1.0), "EPIC": Color(0.82, 0.55, 1.0)}

var _shows: int = 0   # what the column shows now (a hash): the same again costs nothing


func refresh() -> void:
	var open: int = RelicVault.slots_open()
	var eq: Array[String] = RelicVault.equipped()
	var key: int = [open, eq, eq.map(func(id: String) -> int: return RelicVault.level(id) if not id.is_empty() else 0), RelicVault.owned_ids().size()].hash()
	if key == _shows:
		return
	_shows = key
	for c: Node in get_children():
		remove_child(c)
		c.queue_free()
	for i: int in range(eq.size()):
		add_child(_slot(i, eq[i], i < open))


func _slot(i: int, id: String, open: bool) -> Button:
	var b := Button.new()
	b.name = "RelicSlot%d" % (i + 1)
	b.size_flags_vertical = Control.SIZE_EXPAND_FILL
	b.focus_mode = Control.FOCUS_NONE
	b.disabled = not open
	HomeChrome.states(b, "slate")
	var d: Dictionary = RelicVault.def(id)
	var worn: bool = not id.is_empty()
	var ic: TextureRect = UiKit.icon_rect("lock" if not open else str(d.get("icon", "star")) if worn else "star", 96)
	ic.modulate.a = 1.0 if worn else (0.55 if not open else 0.25)
	ic.set_anchors_preset(Control.PRESET_FULL_RECT)
	ic.offset_left = 24.0; ic.offset_right = -24.0; ic.offset_top = 16.0; ic.offset_bottom = -40.0
	ic.custom_minimum_size = Vector2.ZERO
	b.add_child(ic)
	var foot: Label = ArchiveArt.text("Lv.%d" % RelicVault.level(id) if worn else "empty" if open else RelicVault.slot_label(i), 22 if worn else 18, UiKit.CREAM, true, not worn)
	foot.name = "Foot"
	foot.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	foot.offset_left = 14.0; foot.offset_right = -14.0; foot.offset_top = -44.0 if worn or open else -62.0; foot.offset_bottom = -10.0
	foot.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	foot.add_theme_constant_override("line_spacing", -4)
	b.add_child(foot)
	if worn: b.self_modulate = RARITY_TINT.get(str(d.get("rarity", "COMMON")), Color.WHITE) as Color
	if open and not worn and RelicVault.owned_ids().any(func(o: String) -> bool: return not RelicVault.equipped().has(o)): HeroStage.corner_dot(b, true)
	b.pressed.connect(open_slot.bind(i))
	return b


func open_slot(i: int) -> void:
	if i >= RelicVault.slots_open(): return
	var popup := RelicPopup.new()
	GearInfo.popup_host(self).add_child(popup)
	popup.open_for(i)
	popup.closed.connect(func() -> void: refresh(); changed.emit())
