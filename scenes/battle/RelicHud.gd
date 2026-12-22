class_name RelicHud
extends Node
## The battle screen's side of the Relics (EventBus.relic_triggered, from RelicEffects): they sit at the end of the hero's status strip (StatusBook), and the one that
## acts pops there. BattleHUD attaches it once per fight.

var hud: BattleHUD


static func attach(h: BattleHUD, _f: BattleFSM) -> void:
	if h.get_node_or_null("RelicHud") != null: return
	var node := RelicHud.new()
	node.name = "RelicHud"
	node.hud = h
	h.add_child(node)
	h.get_tree().root.get_node("EventBus").connect("relic_triggered", node._on_triggered)


func _on_triggered(id: String, _text: String, _on_enemy: bool) -> void: StatusStrip.pop(hud, false, id)
