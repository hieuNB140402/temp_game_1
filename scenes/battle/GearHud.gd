class_name GearHud
extends Node
## The battle screen's side of the gear passives (EventBus.gear_triggered, from GearPassives): the item's icon pops on the hero's status row, the violet thorns shoot into
## the enemy and the Blood Ward stands up or takes a blow, with a tag that names the piece (ActTag). The sheets are drawn by art_src/gear_passives/gear_fx.py. BattleHUD attaches it once.

const DIR: String = "res://assets/sprites/vfx/gear/"
const PX: float = 4.96
const SHEETS: Dictionary = {"VIOLET_THORNS": "thorns_violet", "shield": "ward_up", "soak": "ward_soak"}

var hud: BattleHUD


static func attach(h: BattleHUD, f: BattleFSM) -> void:
	var ids: Array[String] = []
	for id: String in f.relics.gear.sig:
		if SHEETS.has(id): ids.append(DIR + str(SHEETS[id]))
		if id == "BLOOD_WARD": ids.append(DIR + "ward_up"); ids.append(DIR + "ward_soak")
	if not ids.is_empty(): FxFlip.warm(ids)
	if h.get_node_or_null("GearHud") != null: return
	var node := GearHud.new()
	node.name = "GearHud"
	node.hud = h
	h.add_child(node)
	h.get_tree().root.get_node("EventBus").connect("gear_triggered", node._on_triggered)


func _on_triggered(id: String, _kind: String, what: String) -> void:
	StatusStrip.pop(hud, false, id)
	var hero: UnitActor = hud.hero_actor
	var foe: UnitActor = hud.enemy_actor
	if hero == null or foe == null or what.is_empty(): return
	if what != "soak": ActTag.gear(hud, id)   # the thorns and the ward say whose they are
	if what == "thorns" and not SHEETS.has(id): return   # Demon Thorns: only the tag and the damage (the owner, 2026-12-25)
	var at: Vector2 = foe.global_position + Vector2(-10.0, -170.0) if what == "thorns" else hero.global_position + Vector2(0.0, 8.0)
	FxFlip.play(hero.get_parent(), DIR + str(SHEETS[id if what == "thorns" else what]), at, {"px": PX, "z": 33})
