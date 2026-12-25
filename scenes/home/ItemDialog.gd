class_name ItemDialog
extends GearBoard
## One piece of gear (a tap on a bag cell or on a worn slot; PLAN Task 20.106): a GearBoard with the piece beside what is worn in its slot (GearDuel), its own
## passive and EQUIP / UNEQUIP. The hammer goes to the upgrade screen on this item.

signal changed
signal upgrade_requested(instance_id: String)

var instance_id: String = ""
var equip_btn: SlateButton
var upgrade_btn: SlateButton


func open_for(new_instance_id: String) -> void:
	instance_id = new_instance_id
	var im: Node = get_tree().root.get_node("InventoryManager")
	var item: Dictionary = im.call("get_item_instance", instance_id)
	if item.is_empty():
		queue_free()
		return
	var slot: String = GearInfo.slot_of(item)
	var worn: bool = GearInfo.worn().has(instance_id)
	var other_id: String = str((im.call("get_equipped_map") as Dictionary).get(slot, ""))
	var other: Dictionary = im.call("get_item_instance", other_id) if not worn and not other_id.is_empty() else {}
	_build_board()
	body.add_child(GearDuel.new().setup(item, other, worn, tall))
	var sig: VBoxContainer = GearSignature.box(item)
	if sig != null: body.add_child(_inset(sig))
	_buttons(slot, worn)


## The words of the passive keep clear of the board's rim.
func _inset(c: Control) -> MarginContainer:
	var m := MarginContainer.new()
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for side: String in ["margin_left", "margin_right"]: m.add_theme_constant_override(side, 14)
	m.add_child(c)
	return m


func _buttons(slot: String, worn: bool) -> void:
	equip_btn = SlateButton.new().setup("UNEQUIP" if worn else "EQUIP", "", "slate" if worn else "play", 38)
	equip_btn.name = "EquipBtn"
	equip_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	equip_btn.pressed.connect(_on_equip.bind(slot, worn))
	upgrade_btn = SlateButton.new().setup("", "upgrade", "gold")
	upgrade_btn.name = "UpgradeBtn"
	upgrade_btn.label.visible = false
	upgrade_btn._icon.custom_minimum_size = Vector2(64.0, 64.0)   # two points a pixel of the picture
	upgrade_btn.pressed.connect(func() -> void:
		upgrade_requested.emit(instance_id)
		close())
	_add_foot([equip_btn, upgrade_btn] as Array[SlateButton])


func _on_equip(slot: String, worn: bool) -> void:
	var im: Node = get_tree().root.get_node("InventoryManager")
	if worn:
		im.call("unequip_slot", slot)
	else:
		im.call("equip_item", instance_id)
	changed.emit()
	close()
