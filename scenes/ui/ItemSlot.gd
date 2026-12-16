class_name ItemSlot
extends Button
## Reusable rarity-coded equipment slot button for inventory & 4-slot loadout.

signal item_selected(instance_id: String)

const RARITY_COLORS: Dictionary = {
	"COMMON": Color(0.55, 0.58, 0.64, 1.0),
	"RARE": Color(0.24, 0.56, 1.0, 1.0),
	"EPIC": Color(0.76, 0.36, 1.0, 1.0),
}

@onready var icon_rect: TextureRect = $VBox/IconRect
@onready var badge_lbl: Label = $VBox/BadgeLbl
@onready var name_lbl: Label = $VBox/NameLbl

const SLOT_ICONS: Dictionary = {"WEAPON": "sword", "ARMOR": "armor", "RING": "ring", "TALISMAN": "talisman"}
const RARITY_TINT: Dictionary = {"COMMON": Color(1.0, 1.0, 1.0), "RARE": Color(0.62, 0.80, 1.0), "EPIC": Color(0.88, 0.62, 1.0)}

var instance_id: String = ""


func _ready() -> void:
	pressed.connect(func() -> void: item_selected.emit(instance_id))


func set_item(item_data: Dictionary, template_data: Dictionary, equipped_tag: bool = false, slot_hint: String = "") -> void:
	var ir: TextureRect = get_node("VBox/IconRect") as TextureRect
	var bl: Label = get_node("VBox/BadgeLbl") as Label
	var nl: Label = get_node("VBox/NameLbl") as Label
	if item_data.is_empty() or template_data.is_empty():
		instance_id = ""
		ir.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ir.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		ir.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		ir.texture = UiKit.icon(str(SLOT_ICONS[slot_hint])) if SLOT_ICONS.has(slot_hint) else null
		ir.visible = ir.texture != null
		ir.modulate = Color(1.0, 1.0, 1.0, 0.30)
		bl.text = slot_hint if not slot_hint.is_empty() else "EMPTY"
		bl.remove_theme_color_override("font_color")
		nl.text = "empty"
		self_modulate = Color(0.75, 0.75, 0.8)
		modulate = Color.WHITE
		return

	instance_id = str(item_data.get("instanceId", ""))
	var tmpl_id: String = str(template_data.get("id", ""))
	var rarity: String = str(item_data.get("rarity", "COMMON"))
	var level: int = int(item_data.get("level", 1))
	var icon_path: String = "res://assets/sprites/items/%s.png" % tmpl_id
	if ResourceLoader.exists(icon_path):
		ir.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		ir.texture = load(icon_path)
		ir.visible = true
	else:
		ir.visible = false

	var eq_str: String = " [EQ]" if equipped_tag else ""
	bl.text = "%s | %s%s" % [rarity, str(template_data.get("slot", "")), eq_str]
	bl.add_theme_color_override("font_color", RARITY_COLORS.get(rarity, Color.WHITE))
	nl.text = "%s\nLv.%d" % [str(template_data.get("name", tmpl_id)), level]
	ir.modulate = Color.WHITE
	self_modulate = RARITY_TINT.get(rarity, Color.WHITE)
	modulate = Color.WHITE
