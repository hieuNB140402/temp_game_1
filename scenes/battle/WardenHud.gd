class_name WardenHud
extends Node
## What Althea's statuses look like (WardenCombat), on the fighters:
##   on her:        a Moonwick ember for every stack at the kit's five orbit points round her hat and shoulders (rig.json "fx_points")
##   on the enemy:  a small Hexburn flame for every stack at its feet and shoulder, the Moonmark hanging on its chest
## Her statuses are icons in the status strips (StatusBook).

const DIR: String = "res://assets/sprites/vfx/hero_althea/"
const PX: float = 4.963
const HEX_AT: Array[Vector2] = [Vector2(-70.0, -34.0), Vector2(52.0, -34.0), Vector2(-46.0, -214.0)]

static var fx_ctx: Dictionary = {}   # what her layers ask about (FxLayers "minStacks", "needs"); empty for the other heroes

var hud: BattleHUD
var _wisps: Array[AnimatedSprite2D] = []
var _hexes: Array[AnimatedSprite2D] = []
var _mark: AnimatedSprite2D
var _mirror: AnimatedSprite2D
var _t: float = 0.0


static func attach(h: BattleHUD) -> void:
	if h.get_node_or_null("WardenHud") != null: return
	var v := WardenHud.new()
	v.name = "WardenHud"
	v.hud = h
	h.add_child(v)


func _exit_tree() -> void:
	fx_ctx = {}


func _make(id: String, z: int) -> AnimatedSprite2D:
	return FxFlip.play(hud.hero_actor.get_parent(), DIR + id, Vector2.ZERO, {"px": PX, "z": z, "loop": true})


func _process(delta: float) -> void:
	var w: WardenCombat = hud.fsm.mech.hero as WardenCombat if hud.fsm != null and hud.fsm.mech != null else null
	if w == null: return
	if _wisps.is_empty():
		for i: int in range(5): _wisps.append(_make("moonwick", 3)); _wisps[i].frame = i * 5
		for i: int in range(3): _hexes.append(_make("hexflame", 3)); _hexes[i].frame = i * 10
		_mark = _make("moonmark_hold", 3)
		_mirror = _make("mirror_hold", 3)
	_t += delta
	var rv: RigView = hud.hero_actor.rig_view()
	var dead: bool = hud.hero_actor.current_pose in ["defeated", "ult"]   # in the ultimate her embers fly into the eclipse
	for i: int in range(5):
		_wisps[i].visible = i < w.moonwick and rv != null and not dead
		if _wisps[i].visible: _wisps[i].global_position = rv.point_world("moonwick_orbit_%d" % i) + Vector2(0.0, 6.0 * sin(_t * 2.6 + float(i) * 1.3))
	var hx: int = WardenCombat.hex_stacks(hud.fsm) if hud.fsm.enemy_hp > 0 else 0
	for i: int in range(3):
		_hexes[i].visible = i < hx
		_hexes[i].global_position = hud.enemy_actor.global_position + HEX_AT[i]
	fx_ctx = {"stacks": w.moonwick, "hexburn": hx > 0, "moonmark": w.has("MOONMARK")}
	_mirror.visible = w.mirror_left > 0 and not dead
	_mirror.modulate.a = 0.75 + 0.25 * sin(_t * 3.0)
	_mirror.global_position = hud.hero_actor.global_position + Vector2(205.0, -223.0)
	_mark.visible = w.has("MOONMARK") and hud.fsm.enemy_hp > 0
	_mark.global_position = hud.enemy_actor.global_position + Vector2(-10.0, -205.0)


## The Spellmirror's beam, once the enemy that struck is back where it stands (a parry throws it there).
static func answer(hud: BattleHUD) -> void:
	var host: Node = hud.hero_actor.get_parent().get_node("BattleJuiceController")
	var stand: Vector2 = hud.enemy_actor.global_position - hud.enemy_actor.position + hud.enemy_actor.get("_home_pos")
	VfxKit.later(host, 0.32, func() -> void:
		if is_instance_valid(hud) and is_instance_valid(hud.hero_actor):
			FxLayers.play(host, "vfx_althea_answer", {"hero": hud.hero_actor.global_position, "enemy": stand, "hero_node": hud.hero_actor, "enemy_node": hud.enemy_actor}))
