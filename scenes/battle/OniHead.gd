class_name OniHead
extends Node
## The oni head the samurai wears while Undying Flame Body lasts (KarmaAura owns this): his rig's head picture is changed for the owner's
## (rig/head_oni.png, the same 23 x 20 art px), the ponytail goes, and a mane of fire burns on it. The fire hangs on the head joint inside the rig,
## so every clip, afterimage and flash has it, but it always burns upwards. Data: data/karma_fx.json layers of vfx_karma_body with "role"
## "head" (the lasting fire), "head_in" and "head_out" (the change; the picture changes "swap" s into it), "z" = the draw order in the rig (the head is 20).

const VFX: String = "vfx_karma_body"
const PICTURE: String = "res://assets/sprites/units/hero_hellfire_samurai/rig/head_oni.png"
const SKULL: Vector2 = Vector2(3.0, -51.0)   # the middle of the skull from the head joint, rig px
const META: StringName = &"oni_head"

var on: bool = false
var _hero: UnitActor
var _old: Texture2D
var _fire: Array[AnimatedSprite2D] = []
var _turn: int = 0   # each change makes the ones still under way void


## The sheet to play for a hero: the one with the oni head on it ("<id>_oni") while he wears it, when there is one.
static func sheet(unit: Variant, id: String) -> String:
	if unit is Node and is_instance_valid(unit) and (unit as Node).has_meta(META) and FxFlip.available(id + "_oni"): return id + "_oni"
	return id


func set_on(hero: UnitActor, want: bool, shown: bool) -> void:
	if want == on and hero == _hero: return
	if hero.rig_view() == null or hero.rig_view().rig.joint("head") == null or not ResourceLoader.exists(PICTURE): return
	if _hero != null and is_instance_valid(_hero) and hero != _hero: _hero.remove_meta(META)
	if hero != _hero:   # another fight, another actor
		_hero = hero
		_old = hero.rig_view().rig.sprite("head").texture
		_fire.clear()
		on = false
		if not want: return
	on = want
	_turn += 1
	var wait: float = 0.0
	if shown:
		for d: Dictionary in BodyFire.layers_of("head_in" if want else "head_out"):
			wait = float(d.get("swap", 0.0))
			_burn(d, false)
	if wait > 0.0: VfxKit.later(self, wait, _change.bind(want, _turn))
	else: _change(want, _turn)


func _change(want: bool, turn: int) -> void:
	if turn != _turn or not is_instance_valid(_hero): return
	var rig: CutoutRig = _hero.rig_view().rig
	rig.sprite("head").texture = load(PICTURE) as Texture2D if want else _old
	rig.sprite("ponytail").visible = not want
	if want: _hero.set_meta(META, true)
	else: _hero.remove_meta(META)
	for s: AnimatedSprite2D in _fire:
		if is_instance_valid(s) and s.has_meta(&"lasting"): s.queue_free()
	if want:
		for d: Dictionary in BodyFire.layers_of("head"): _burn(d, true)


func _burn(d: Dictionary, lasting: bool) -> void:
	var spr: AnimatedSprite2D = FxFlip.play(_hero.rig_view().rig.joint("head"), str(d["fx"]), Vector2.ZERO, {"px": 6.0, "z": d.get("z", 19), "abs_z": true, "loop": lasting})
	if spr == null: return
	if lasting: spr.set_meta(&"lasting", true)
	_fire.append(spr)
	_place(spr)


func _place(spr: AnimatedSprite2D) -> void:
	var joint: Node2D = _hero.rig_view().rig.joint("head")
	spr.global_transform = Transform2D(0.0, Vector2(6.0, 6.0), 0.0, joint.to_global(SKULL))   # upright, whatever way the head leans


func _process(_delta: float) -> void:
	if _fire.is_empty() or not is_instance_valid(_hero): return
	for i: int in range(_fire.size() - 1, -1, -1):
		if is_instance_valid(_fire[i]) and not _fire[i].is_queued_for_deletion(): _place(_fire[i])
		else: _fire.remove_at(i)
