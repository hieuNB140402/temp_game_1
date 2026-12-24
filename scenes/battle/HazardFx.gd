class_name HazardFx
extends RefCounted
## A hit with "hazard" on screen: Infernal Ground's eruption (RunRules) and the Treasure Hunt traps. TrapFx draws them; the enemy does not
## swing at them, he steps back home. Void Curse's echo mark is here too.


static func is_hazard(fsm: BattleFSM) -> bool:
	var hits: Array = fsm.active_attack.get("hits", []) as Array
	return fsm.hit_index < hits.size() and bool((hits[fsm.hit_index] as Dictionary).get("hazard", false))


static func _host(hud: BattleHUD) -> Node:
	return hud.hero_actor.get_parent().get_node_or_null("BattleJuiceController")


## A Treasure Hunt trap's kind ("fire", "blade"; Infernal Ground: "").
static func kind(hud: BattleHUD) -> String:
	var hits: Array = hud.fsm.active_attack.get("hits", []) as Array
	return str((hits[hud.fsm.hit_index] as Dictionary).get("trap", "")) if hud.fsm.hit_index < hits.size() else ""


static func warn(hud: BattleHUD, secs: float) -> void:
	if _host(hud) == null: return
	if kind(hud).is_empty(): hud.enemy_actor.return_to_home(0.3)
	TrapFx.warn(hud, "ground" if kind(hud).is_empty() else kind(hud), secs)


static func erupt(hud: BattleHUD, trap_kind: String = "") -> void:
	if _host(hud) != null: TrapFx.strike(hud, "ground" if trap_kind.is_empty() else trap_kind)


## Void Curse's echo: the enemy's last hit comes once more. A violet cross-flare and streaks on him so it reads at a glance.
static func echo_mark(hud: BattleHUD) -> void:
	var host: Node = _host(hud)
	if host == null: return
	var at: Vector2 = hud.enemy_actor.global_position + Vector2(-20.0, -150.0)
	VfxKit.flare(host, at, Color(0.78, 0.5, 1.0, 0.95), 230.0, 0.45)
	var fx: Node2D = VfxKit.root(host, at, 0.8, 32)
	VfxKit.embers(fx, Vector2.ZERO, 16, Color(0.92, 0.76, 1.0), Color(0.45, 0.2, 0.8), Vector2(120.0, 240.0), 180.0, Vector2.UP, 0.0, 0.5, Vector2(1.5, 2.5))
