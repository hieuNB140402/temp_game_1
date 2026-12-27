class_name VaelorRiftFx
extends RefCounted
## The arena effects of Opening Abyss (Vaelor's skill 3; VaelorRiftHud plays them). Everything lies on the tilted floor, and what stands
## where the hero stands comes in two sheets, one drawn behind him and one over him (art_src/enemy_vaelor/fx/pull.py):
##   crack  abyssal_fissure: a black gulf torn open from the blade's bite toward the hero, on the floor behind both fighters; its speed is
##          set so that its front reaches the hero's spot in `travel` s; it runs on a little past him and grinds shut.
##   tell   abyssal_swell_s / _l: the paving under him comes loose and floats over the dark, a cold light round its edge, grit rises.
##   rocks  abyssal_spike_s / _l: short rocks close round his feet on the impact; the tall ones run him through on strike(), with the
##          debris (burst): stone chunks, pale splinters, grit, dust rolling both ways along the floor.

const CELL: float = 4.0
const FISSURE: String = "res://assets/sprites/vfx/enemy_vaelor/abyssal_fissure"
const SWELL: String = "res://assets/sprites/vfx/enemy_vaelor/abyssal_swell_"
const SPIKE: String = "res://assets/sprites/vfx/enemy_vaelor/abyssal_spike_"
const PX: float = 4.96        # the hero's art pixel on screen
const SWELL_SEC: float = 0.45
const STRIKE_FRAME: int = 15  # abyssal_spike: the tall rocks start here (pull.py STRIKE)
const RUN: float = 180.0      # abyssal_fissure: how fast its front runs left of its pivot (art px a second, pull.py RUN)
const INK: Color = Color("14131b")
const STONE: Array[Color] = [Color("32333e"), Color("565966"), Color("80848f")]
const PALE: Color = Color("b6b8be")
const HAZE: Color = Color("423a58")
const RIM: Color = Color("887ea4")
const COLD: Color = Color("d4cee6")


## The fissure from `bite` (on the floor) to past `to_x`, its front at to_x after `travel` s. Returns the sheet (null if missing).
static func crack(world: Node2D, behind: Node, bite: Vector2, to_x: float, travel: float) -> AnimatedSprite2D:
	var dist: float = maxf(40.0, bite.x - to_x)
	var speed: float = clampf(dist / PX / RUN / maxf(0.05, travel), 0.5, 2.5)
	return FxFlip.play(world, FISSURE, bite, {"px": PX, "speed": speed, "z": 0, "behind": behind})


## The floor under the hero's spot heaving up in blocks, light in the gaps, for `life` s (big: a wider patch for the large rocks).
static func tell(world: Node2D, behind: Node, at: Vector2, life: float, big: bool) -> void:
	_layers(world, behind, SWELL + ("l" if big else "s"), at, PX, SWELL_SEC / maxf(0.05, life))
	var rx: float = 122.0 if big else 89.0
	var e := EnemyFxKit.emitter(world, EnemyFxKit.pixel(), 26 if big else 16, 0.8, Vector2(0, -160), Vector2.UP, 25.0, 60.0, 190.0,
			CELL, CELL * 1.5, EnemyFxKit.steps([COLD, RIM, STONE[2], HAZE, Color(HAZE, 0.0)]))
	EnemyFxKit.stream(e)
	e.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	e.emission_rect_extents = Vector2(rx * 0.7, 6.0)
	e.z_index = 30
	e.global_position = at + Vector2(0.0, -4.0)
	e.emitting = true
	var tw: Tween = e.create_tween()   # game time, like the FSM: it stops as the column bursts
	tw.tween_interval(life)
	tw.tween_property(e, "emitting", false, 0.0)
	VfxKit.expire(world, e, life + 1.0)


static func burst(world: Node2D, at: Vector2, big: bool) -> void:
	var k: float = 1.5 if big else 1.0
	var px: ImageTexture = EnemyFxKit.pixel()
	var chunks := EnemyFxKit.emitter(world, px, int(16 * k), 1.0, Vector2(0, 1600), Vector2.UP, 32.0, 520.0 * k, 980.0 * k, CELL * 1.5,
			CELL * 3.0, EnemyFxKit.steps([STONE[0], STONE[1], INK, STONE[2], STONE[0]]), true)
	var shards := EnemyFxKit.emitter(world, px, int(14 * k), 0.6, Vector2(0, 1300), Vector2.UP, 48.0, 380.0 * k, 860.0 * k, CELL, CELL * 1.75,
			EnemyFxKit.steps([COLD, PALE, STONE[2], STONE[1]]))
	var embers := EnemyFxKit.emitter(world, px, int(20 * k), 1.1, Vector2(0, -70), Vector2.UP, 75.0, 60.0, 240.0 * k, CELL * 0.75, CELL * 1.25,
			EnemyFxKit.fade([PALE, STONE[2], RIM, Color(HAZE, 0.0)]))
	for e: CPUParticles2D in [chunks, shards, embers]:
		e.z_index = 36
		e.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
		e.emission_rect_extents = Vector2(30.0 * k, 6.0)
		EnemyFxKit.fire(e, at + Vector2(0.0, -12.0))
		VfxKit.expire(world, e, 1.5)
	for dir: float in [-1.0, 1.0]:
		var d := EnemyFxKit.emitter(world, px, int(12 * k), 0.9, Vector2(0, -30), Vector2(dir, -0.18), 14.0, 110.0, 300.0 * k, CELL * 2.0,
				CELL * 3.5, EnemyFxKit.fade([Color(STONE[1], 0.75), Color(STONE[0], 0.45), Color(STONE[0], 0.0)]))
		d.damping_min = 140.0
		d.damping_max = 190.0
		d.z_index = 35
		EnemyFxKit.fire(d, at + Vector2(dir * 30.0 * k, -6.0))
		VfxKit.expire(world, d, 1.3)


## The rocks: the floor breaks and the short ones close round his feet; strike() then drives the tall ones up through that spot.
## Returns the two sprites (behind him, over him) for strike().
static func rocks(world: Node2D, behind: Node, at: Vector2, big: bool) -> Array[AnimatedSprite2D]:
	return _layers(world, behind, SPIKE + ("l" if big else "s"), at, PX, 1.0)


## The game has settled the hit: the tall rocks come now, not before (they would run on into it by themselves a little later).
static func strike(world: Node2D, sprites: Array, at: Vector2, big: bool) -> void:
	for v: Variant in sprites:
		if is_instance_valid(v) and (v as AnimatedSprite2D).frame < STRIKE_FRAME: (v as AnimatedSprite2D).frame = STRIKE_FRAME
	burst(world, at, big)


## An effect in two sheets, <id>_back drawn just before `behind` in the arena and <id>_front over the fighters.
static func _layers(world: Node2D, behind: Node, id: String, at: Vector2, px: float, speed: float) -> Array[AnimatedSprite2D]:
	return [FxFlip.play(world, id + "_back", at, {"px": px, "speed": speed, "z": 0, "behind": behind}),
			FxFlip.play(world, id + "_front", at, {"px": px, "speed": speed, "z": 34})]
