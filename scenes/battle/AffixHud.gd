class_name AffixHud
extends Node
## The battle screen's side of a Survival enemy's affixes (EnemyAffixes, EventBus.enemy_affix): the auras on the enemy (AffixFx) and what plays when one acts. Their
## icons lead the enemy's status strip (StatusBook, dimmed once spent), which pops the one that acts and explains them on a tap. BattleHUD attaches it once per
## fight; a second attach only rebinds the FSM. Nothing shows for an enemy without affixes.

var hud: BattleHUD
var fsm: BattleFSM
var fx := AffixFx.new()
var _fx_ready: bool = false
var _poll: float = 0.0


static func attach(h: BattleHUD, f: BattleFSM) -> AffixHud:
	var node: AffixHud = h.get_node_or_null("AffixHud") as AffixHud
	if node == null:
		node = AffixHud.new()
		node.name = "AffixHud"
		node.hud = h
		h.add_child(node)
		h.get_tree().root.get_node("EventBus").connect("enemy_affix", node._on_affix)
		node._build_fx.call_deferred()   # the battle world may still be adding its children
	node.fsm = f
	node._sync()
	return node


func _build_fx() -> void:
	fx.build(hud.hero_actor.get_parent())
	_fx_ready = true
	_sync()


## A fight (a wave) starts: the auras of this enemy.
func _sync() -> void:
	fx.body_h = float(AffixFx.BODY_H.get(str(fsm.enemy_data.get("id", "")), 360.0))
	_poll = 0.0
	_state()


## The auras follow what is left.
func _state() -> void:
	var a: EnemyAffixes = fsm.affixes
	if _fx_ready: fx.show(a.ids, a.regen_used, a.guard_up, fsm.enemy_hp > 0)


func _process(delta: float) -> void:
	if fsm == null or not _fx_ready or hud.enemy_actor == null: return
	fx.place(hud.enemy_actor, delta)
	_poll -= delta
	if _poll <= 0.0:
		_poll = 0.15
		_state()


func _on_affix(kind: String, value: int) -> void:
	if fsm == null or hud == null: return
	var e: UnitActor = hud.enemy_actor
	var h: float = fx.body_h * absf(e.scale.y)
	var mid: Vector2 = e.global_position + Vector2(-20.0, -0.45 * h)
	var host: Node = hud.get_parent().get_node_or_null("BattleJuiceController")
	match kind:
		"REGEN":
			StatusStrip.pop(hud, true, "REGEN")
			fx.fire("REGEN", mid, Vector2(80.0, 0.38 * h))
			if host != null: VfxKit.flare(host, mid, AffixFx.COL["REGEN"] as Color, 160.0, 0.5, 0.35)
			var tw: Tween = e.visual_root.create_tween()   # the glow of a heal, as for the hero's
			tw.tween_property(e.visual_root, "modulate", Color(0.70, 1.35, 1.15), 0.10)
			tw.tween_property(e.visual_root, "modulate", Color.WHITE, 0.22)
			hud._spawn_floating_text(Loc.t("REGENERATES +%d HP") % value, e.position + Vector2(0.0, -400.0), AffixFx.COL["REGEN"] as Color, 36)   # one line, clear of a damage tick under it
		"GUARD":
			StatusStrip.pop(hud, true, "GUARD")
			fx.fire("GLINT", mid, Vector2(90.0, 0.4 * h))
		"GUARD_BROKEN":
			StatusStrip.pop(hud, true, "GUARD")
			fx.fire("GUARD", mid, Vector2(90.0, 0.4 * h))
			if host != null: VfxKit.flare(host, mid, AffixFx.COL["GUARD"] as Color, 190.0, 0.55, 0.2)   # no word: the Break's own GUARD BREAK! says it
		"HEX":
			StatusStrip.pop(hud, true, "HEX")
			fx.fire("HEX", hud.hero_actor.global_position + Vector2(0.0, -190.0), Vector2(30.0, 50.0))
	_state()
