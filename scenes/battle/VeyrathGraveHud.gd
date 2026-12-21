class_name VeyrathGraveHud
extends Node
## The battle screen's side of Mưa Khí Mộ Địa (VeyrathGrave, Veyrath's skill 6). The hits' own effects come from their "fx" entries
## (EnemyMoveDirector ignores these keys), timed like EnemyMoveDirector's (t s from the hit's impact, divided by the attack's speed):
##   {"mist": "roll", "t", "travel"}   mist pours off the blade and the grave mist (VeyrathGraveFx.Mist) rolls from under Veyrath to the
##       hero in `travel` s (it reaches him on the impact) and on across the floor; it stays until the attack is over, then dithers away.
##   {"tell": 1 | 2, "t", "life"}   cracks and a glowing ring under the hero for `life` s: one burst (1), or three (2) in a line from
##       Veyrath's side to under the hero (the kit's sheets burst along it in turn, the biggest under him).
##   {"spikes": 1 | 2, "t"}   the debris of that burst (the kit's grave_spikes sheets themselves are plain "id" entries).
##   {"phantom": 1, "t", "travel"}   the phantom scythe (grave_phantom + two afterimages) leaves the blade level at the hero's chest
##       height and crosses him `travel` s later, on across the arena.
## The defence: a hit's "graveDodge" says how the hero gets clear of it when he dodges: "hop" (straight up, the mist's billow and the
## level sweep pass under him) or "leap" (up and back, out of the spikes). A parried phantom shatters on his blade. A mist hit that lands
## billows round him. "grave_buffs" (VeyrathGrave): "BUFFS -1 TURN", each buff's turns, and a ring of its colour closing on him.
## Attached by PassiveHud for every fight; it shows nothing unless the enemy's attacks use it. A second attach only rebinds the FSM.

const PHANTOM: String = "res://assets/sprites/vfx/enemy_veyrath/grave_phantom"
const GHOST: String = "res://assets/sprites/vfx/enemy_veyrath/grave_phantom_ghost"
const SHARD: String = "res://assets/sprites/vfx/enemy_veyrath/grave_shard"
const CHEST: Vector2 = Vector2(0.0, -190.0)
const SPOTS_1: Array[float] = [0.0]
const SPOTS_2: Array[float] = [0.0, 155.0, 300.0]   # a fissure of spikes running from Veyrath's side to the big burst under the hero
const CALL_COL: Color = Color("d46bff")
const LEAD: float = 80.0   # the phantom's blade tip runs this far ahead of the point it is played at (grave_phantom's pivot, at px 5)

var hud: BattleHUD
var fsm: BattleFSM
var _serial: int = 0
var _mist: VeyrathGraveFx.Mist = null
var _phantoms: Array[AnimatedSprite2D] = []


static func attach(h: BattleHUD, f: BattleFSM) -> VeyrathGraveHud:
	var old: VeyrathGraveHud = h.get_node_or_null("VeyrathGraveHud") as VeyrathGraveHud
	if old != null:
		old.fsm = f
		return old
	var m := VeyrathGraveHud.new()
	m.name = "VeyrathGraveHud"
	m.hud = h
	m.fsm = f
	h.add_child(m)
	var bus: Node = h.get_tree().root.get_node("EventBus")
	bus.connect("battle_state_changed", m._on_state)
	bus.connect("enemy_passive", m._on_passive)
	bus.connect("defense_resolved", m._on_defense)
	return m


func _world() -> Node2D:
	return hud.hero_actor.get_parent() as Node2D


func _on_state(state: int) -> void:
	if fsm == null: return
	if state == BattleFSM.State.ENEMY_TELEGRAPH:
		_schedule()
	elif state == BattleFSM.State.BATTLE_INIT:
		_serial += 1
		if _mist != null and is_instance_valid(_mist): _mist.free_all()
		_mist = null
	elif state != BattleFSM.State.ENEMY_HIT_RESOLVE and _mist != null and is_instance_valid(_mist):
		_mist.clear(0.9)   # the attack is over: the mist dithers away while he settles
		_mist = null


## The active attack's own effects, each at its hit's impact + t (the FSM's telegraph hold, then the hit's impactTimeMs).
func _schedule() -> void:
	_serial += 1
	var atk: Dictionary = fsm.active_attack
	var spd: float = float(atk.get("speed", 1.0))
	var hold: float = float(fsm.moves.hold_ms(fsm))
	var hits: Array = atk.get("hits", []) as Array
	for i: int in range(hits.size()):
		var hit: Dictionary = hits[i] as Dictionary
		for fx: Variant in hit.get("fx", []):
			var d: Dictionary = fx as Dictionary
			if not (d.has("mist") or d.has("tell") or d.has("spikes") or d.has("phantom")): continue
			var at: float = (hold + float(hit.get("impactTimeMs", 0))) / 1000.0 + float(d.get("t", 0.0)) / spd
			VfxKit.later(self, maxf(0.01, at), _fx.bind(_serial, i, d, spd), false)


func _fx(serial: int, idx: int, d: Dictionary, spd: float) -> void:
	if serial != _serial or fsm.hit_index > idx or not fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]:
		return   # the attack ended (a stagger cut it short, the hero fell) or a new one began
	var hero: UnitActor = hud.hero_actor
	var world: Node2D = _world()
	var rv: RigView = hud.enemy_actor.rig_view()
	if d.has("mist"):
		if rv != null: VeyrathGraveFx.pour(world, rv.point_world("scythe_tip"))
		if _mist == null or not is_instance_valid(_mist):
			_mist = VeyrathGraveFx.Mist.new()
			add_child(_mist)
			_mist.setup(world, hero)
		_mist.roll(hud.enemy_actor.global_position.x - 60.0, hero.global_position.x, float(d.get("travel", 0.24)) / spd)
	if d.has("tell"):
		var wide: bool = int(d["tell"]) >= 2
		VeyrathGraveFx.tell(world, hero.global_position + Vector2(0.0, 4.0), SPOTS_2 if wide else SPOTS_1, 150.0 if not wide else 120.0,
				float(d.get("life", 0.5)) / spd)
	if d.has("spikes"):
		VeyrathGraveFx.burst(world, hero.global_position, SPOTS_2 if int(d["spikes"]) >= 2 else SPOTS_1)
	if d.has("phantom"):
		_phantom(world, hero, rv, float(d.get("travel", 0.1)) / spd)


## The phantom scythe: from the blade's tip, level at the hero's chest, across him `sec` later and on off the arena's left edge.
func _phantom(world: Node2D, hero: UnitActor, rv: RigView, sec: float) -> void:
	var y: float = hero.global_position.y + CHEST.y
	var x0: float = rv.point_world("scythe_tip").x if rv != null else hud.enemy_actor.global_position.x - 260.0
	var x1: float = -260.0
	var total: float = sec * (x0 - x1) / maxf(1.0, x0 - hero.global_position.x - LEAD)   # its blade's tip meets the hero on the impact
	_phantoms.clear()
	var main: AnimatedSprite2D = FxFlip.play(world, PHANTOM, Vector2(x0, y), {"px": 5.0, "to": Vector2(x1, y), "travel": total, "z": 36})
	for k: int in range(2):
		var g: AnimatedSprite2D = FxFlip.play(world, GHOST, Vector2(x0, y), {"px": 5.0, "to": Vector2(x1, y), "travel": total, "z": 35,
				"delay": 0.035 * float(k + 1)})
		if g != null: _phantoms.append(g)
	if main != null: _phantoms.insert(0, main)
	VfxKit.flare(world, Vector2(x0, y), Color("f4d6ff"), 90.0, 0.25, deg_to_rad(10.0))


func _hit() -> Dictionary:
	var hits: Array = fsm.active_attack.get("hits", []) as Array
	return hits[fsm.hit_index] as Dictionary if fsm.hit_index < hits.size() else {}


## Runs after BattleHUD's and EnemyMoveDirector's handlers, so a hop replaces the usual dodge step.
func _on_defense(result: String, _dmg: int) -> void:
	if fsm == null: return
	var hit: Dictionary = _hit()
	if hit.is_empty(): return
	var hero: UnitActor = hud.hero_actor
	var is_phantom: bool = false
	var is_mist: bool = false
	for fx: Variant in hit.get("fx", []):
		is_phantom = is_phantom or (fx as Dictionary).has("phantom")
		is_mist = is_mist or (fx as Dictionary).has("mist")
	if result in ["PARRY", "PERFECT_PARRY"] and is_phantom:
		_shatter(hero)
	elif result in ["DODGE", "PERFECT_DODGE"] and hit.has("graveDodge"):
		_hop(hero, str(hit["graveDodge"]))
	elif result == "HIT" and is_mist:
		VeyrathGraveFx.puff(_world(), hero.global_position + Vector2(0.0, -30.0))


func _hop(hero: UnitActor, kind: String) -> void:
	var home: Vector2 = hero._home_pos
	var leap: bool = kind == "leap"
	var tw: Tween = hero.create_tween()
	hero.adopt_action_tween(tw)
	hero.position = home
	tw.set_parallel(true)
	tw.tween_property(hero, "position:y", home.y - (95.0 if leap else 125.0), 0.14).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(hero, "position:x", home.x - (130.0 if leap else 20.0), 0.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.chain().tween_property(hero, "position:y", home.y, 0.13).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.chain().tween_interval(0.12)
	tw.chain().tween_property(hero, "position:x", home.x, 0.24).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	tw.chain().tween_callback(hero.set_pose.bind("idle"))


## A parried phantom breaks on the hero's blade: it stops there in a spray of violet shards; its afterimages vanish.
func _shatter(hero: UnitActor) -> void:
	var at: Vector2 = hero.global_position + CHEST + Vector2(70.0, 0.0)
	for p: AnimatedSprite2D in _phantoms:
		if is_instance_valid(p): p.queue_free()
	_phantoms.clear()
	FxFlip.play(_world(), SHARD, at, {"px": 5.0, "z": 37})
	FxFlip.play(_world(), SHARD, at + Vector2(40.0, -20.0), {"px": 4.0, "z": 37, "delay": 0.05, "flip_x": true})
	VfxKit.flare(_world(), at, Color("f4d6ff"), 150.0, 0.3, deg_to_rad(18.0))


func _on_passive(kind: String, value: int) -> void:
	if fsm == null or kind != "grave_buffs" or value <= 0: return
	var hero: UnitActor = hud.hero_actor
	hud._spawn_floating_text("BUFFS -1 TURN", hero.position + Vector2(0.0, -430.0), CALL_COL, 44)
	var y: float = -380.0
	for e: Variant in VeyrathGrave.last:
		var d: Dictionary = e as Dictionary
		var col := Color(str(d["col"]))
		var nm: String = Loc.up(str(d["name"]))   # a hero buff or a skill name, translated and upper-cased here
		var txt: String = "%s %d > %d" % [nm, int(d["before"]), int(d["after"])] if int(d["after"]) > 0 else Loc.t("%s ENDS") % nm
		hud._spawn_floating_text(txt, hero.position + Vector2(0.0, y), col, 30)
		VeyrathGraveFx.drain(_world(), hero.global_position + CHEST, col)
		y += 36.0
