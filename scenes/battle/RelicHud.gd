class_name RelicHud
extends Node
## The battle screen's side of the Relics (EventBus.relic_triggered, from RelicEffects). The hero's equipped Relics sit as small icons at the
## right end of the stance line in its card; the one that acts pops and glows, and its name with what it did rises over the hero or the
## enemy. BattleHUD attaches it once per fight; a second attach only rebinds the FSM and the icons. No rings or domes.

const ICON_PX: int = 34
const RARITY_COL: Dictionary = {"COMMON": Color(0.95, 0.90, 0.78), "RARE": Color(0.55, 0.88, 1.0), "EPIC": Color(0.80, 0.66, 1.0)}

var hud: BattleHUD
var fsm: BattleFSM
var _row: HBoxContainer
var _icons: Dictionary = {}   # relic id -> TextureRect


static func attach(h: BattleHUD, f: BattleFSM) -> RelicHud:
	var node: RelicHud = h.get_node_or_null("RelicHud") as RelicHud
	if node == null:
		node = RelicHud.new()
		node.name = "RelicHud"
		node.hud = h
		h.add_child(node)
		h.get_tree().root.get_node("EventBus").connect("relic_triggered", node._on_triggered)
	node.fsm = f
	node._sync()
	return node


## The icon row, hung on the stance line of the hero's card (KarmaHud's label) or, without one, on the card's last line.
func _sync() -> void:
	if _row == null or not is_instance_valid(_row):
		var box: Control = hud.hero_card.get_node("VBox") as Control
		var host: Control = box.get_child(box.get_child_count() - 1) as Control
		_row = HBoxContainer.new()
		_row.name = "RelicIcons"
		_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_row.add_theme_constant_override("separation", 4)
		_row.alignment = BoxContainer.ALIGNMENT_END
		host.add_child(_row)
		_row.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_MINSIZE)
		_row.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		_row.grow_vertical = Control.GROW_DIRECTION_BOTH
	for c: Node in _row.get_children(): c.queue_free()
	_icons.clear()
	for id: String in fsm.relics.ids:
		var d: Dictionary = RelicVault.def(id)
		var ic: TextureRect = UiKit.icon_rect(str(d.get("icon", "star")), ICON_PX)
		ic.self_modulate = Color.WHITE.lerp(Color(str(d.get("tint", "#ffffff"))), 0.35)
		ic.pivot_offset = Vector2(ICON_PX, ICON_PX) * 0.5
		_row.add_child(ic)
		_icons[id] = ic


func _on_triggered(relic_id: String, text: String, on_enemy: bool) -> void:
	var d: Dictionary = RelicVault.def(relic_id)
	var ic: TextureRect = _icons.get(relic_id) as TextureRect
	if ic != null and is_instance_valid(ic):
		ic.scale = Vector2(1.7, 1.7); ic.modulate = Color(2.2, 1.9, 1.4)
		var tw: Tween = ic.create_tween().set_parallel()
		tw.tween_property(ic, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_property(ic, "modulate", Color.WHITE, 0.5)
	var actor: Node2D = hud.enemy_actor if on_enemy else hud.hero_actor
	var at: Vector2 = actor.position + Vector2(0.0 if on_enemy else 10.0, -480.0)   # above the combat words (PERFECT PARRY, STRIKE!, BLOODFIRE BURST) that rise from about -400
	hud._spawn_floating_text(str(d.get("name", "")).to_upper(), at, RARITY_COL.get(str(d.get("rarity", "COMMON")), Color.WHITE) as Color, 24)
	if not text.is_empty(): hud._spawn_floating_text(text, at + Vector2(0.0, 34.0), Color(str(d.get("tint", "#ffd36a"))).lightened(0.25), 32)
