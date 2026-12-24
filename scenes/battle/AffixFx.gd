class_name AffixFx
extends RefCounted
## The auras of a Survival enemy's affixes, in the battle world (AffixHud places them on the enemy each frame): pixel sheets drawn by
## art_src/traps/auras.py, most of them a layer behind the enemy and one before him, each with a place of its own so three can be read at once.
##   FURY   a mane of fire off his back and shoulders        GUARD  cut crystals that circle him, until his Break
##   HEX    a demon face, blood and energy running out, circling over his head         REGEN  a thorned briar round his legs, sap running up it; withered once it has mended
##   SWIFT  lightning off his back and cut air behind him (never a copy of his own picture: the owner's rule)
## Once each (fire): guard_soak, guard_break, regen_mend on him; hex_hit on the hero.

const PX: float = 4.96
const DIR: String = "res://assets/sprites/vfx/auras/"
const COL: Dictionary = {"REGEN": Color("6fd38a"), "GUARD": Color("7fb0ff"), "FURY": Color("ff8a5c"), "HEX": Color("c48cff"), "SWIFT": Color("e8e2a0")}
const LOOPS: Dictionary = {"FURY": ["fury_back", "fury_front"], "GUARD": ["guard_back", "guard_front"], "HEX": ["hex_crown"],
	"REGEN": ["regen_back", "regen_front"], "REGEN_SPENT": ["regen_spent_back", "regen_spent_front"], "SWIFT": ["swift_back", "swift_front"]}
const BODY_H: Dictionary = {"enemy_malvok": 352.0}   # at scale 1, foot to crown; any other enemy (Vaelor, Veyrath) takes the 360 default (AffixHud)
const Z: int = 30

var on: Dictionary = {}   # a key of LOOPS -> its sprites, back first; only what this enemy wears
var body_h: float = 360.0
var _world: Node
var _once: Array[AnimatedSprite2D] = []   # one-shot sheets that ride on the enemy


func build(world: Node) -> void: _world = world


## Which auras run: the enemy's affixes, while it stands; a spent Regenerating is a dead briar, a broken Guard is gone.
func show(ids: Array[String], regen_spent: bool, guard_up: bool, alive: bool) -> void:
	for id: String in LOOPS:
		var want: bool = alive and ids.has(id)
		if id == "GUARD": want = want and guard_up
		elif id == "REGEN": want = want and not regen_spent
		elif id == "REGEN_SPENT": want = alive and regen_spent and ids.has("REGEN")
		if want == on.has(id): continue
		if want: on[id] = _loop(LOOPS[id] as Array)
		else:
			for s: AnimatedSprite2D in on[id]: s.queue_free()
			on.erase(id)


## Every frame: the auras on the enemy's body, sized to it.
func place(actor: UnitActor) -> void:
	var k: float = absf(actor.scale.y) * body_h / 360.0
	var foot: Vector2 = actor.global_position + Vector2(-10.0 * k, 0.0)
	for id: String in on:
		var list: Array = on[id]
		for s: AnimatedSprite2D in list:
			s.global_position = foot + (Vector2(-18.0, -424.0) * k if id == "HEX" else Vector2.ZERO)
			s.scale = Vector2(PX, PX) * k
		var back: AnimatedSprite2D = list[0]
		if list.size() < 2: continue
		back.z_index = actor.z_index   # behind the enemy by draw order, not by z: a lower z would put it under the backdrop
		if back.get_parent() == actor.get_parent() and back.get_index() > actor.get_index(): back.get_parent().move_child(back, actor.get_index())
	_once = _once.filter(func(s: Variant) -> bool: return is_instance_valid(s))
	for s: AnimatedSprite2D in _once: s.global_position = foot


func fire(sheet: String, at: Vector2, rides: bool = false) -> void:
	if _world == null: return
	var s: AnimatedSprite2D = FxFlip.play(_world, DIR + sheet, at, {"px": PX, "z": Z + 2})
	if rides and s != null: _once.append(s)


func _loop(sheets: Array) -> Array[AnimatedSprite2D]:
	var out: Array[AnimatedSprite2D] = []
	for n: Variant in sheets:
		var s: AnimatedSprite2D = FxFlip.play(_world, DIR + str(n), Vector2.ZERO, {"px": PX, "loop": true, "z": Z})
		if s != null: out.append(s)
	return out
