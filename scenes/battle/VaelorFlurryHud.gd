class_name VaelorFlurryHud
extends Node
## The battle screen's side of a hit's own landing effect: a hit with "bleedFx" (Vaelor's Mưa Lưỡi Kiếm Đỏ, its thrust) plays those
## pixel sheets on the hero when its Bleed takes hold (EventBus.enemy_passive "rend_bleed": VeyrathRend left the BLEED status, so the hit
## landed for damage; nothing on a parry, a dodge or a hit the hero's shields ate). Entries as in a hit's "fx" (EnemyMoveDirector):
## {"id", "at" ("hero_chest" default, "hero_ground"), "dx", "dy", "rot", "flip", "px", "additive"}.
## The Bleed itself (the status, its tick, the Bleed row, the spurt and "BLEEDING -n A TURN") is VeyrathRend / VeyrathRendHud / PassiveHud.
## Attached by PassiveHud (it does nothing for hits without the field); a second attach only rebinds the FSM.

const CHEST: Vector2 = Vector2(0.0, -190.0)

var hud: BattleHUD
var fsm: BattleFSM


static func attach(h: BattleHUD, f: BattleFSM) -> VaelorFlurryHud:
	var old: VaelorFlurryHud = h.get_node_or_null("VaelorFlurryHud") as VaelorFlurryHud
	if old != null:
		old.fsm = f
		return old
	var v := VaelorFlurryHud.new()
	v.name = "VaelorFlurryHud"
	v.hud = h
	v.fsm = f
	h.add_child(v)
	h.get_tree().root.get_node("EventBus").connect("enemy_passive", v._on_passive)
	return v


func _on_passive(kind: String, _value: int) -> void:
	if kind != "rend_bleed" or fsm == null or hud == null: return
	var hits: Array = fsm.active_attack.get("hits", []) as Array
	if fsm.hit_index < 0 or fsm.hit_index >= hits.size(): return
	var hit: Dictionary = hits[fsm.hit_index] as Dictionary
	for e: Variant in hit.get("bleedFx", []):
		var d: Dictionary = e as Dictionary
		var at: String = str(d.get("at", "hero_chest"))
		var pos: Vector2 = hud.hero_actor.global_position + (CHEST if at == "hero_chest" else Vector2.ZERO)
		pos += Vector2(float(d.get("dx", 0.0)), float(d.get("dy", 0.0)))
		FxFlip.play(hud.enemy_actor.get_parent(), str(d.get("id", "")), pos,
				{"px": float(d.get("px", 3.3)), "rot": float(d.get("rot", 0.0)), "flip_x": bool(d.get("flip", false)),
				"additive": bool(d.get("additive", false)), "z": 36})
