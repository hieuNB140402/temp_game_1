class_name VaelorRiftFx
extends RefCounted
## The arena effects of Sóng Hư Không (Vaelor's skill 3; VaelorRiftHud plays them). Everything lies on the tilted floor, and what stands
## where the hero stands comes in two sheets, one drawn behind him and one over him (art_src/enemy_vaelor/fx/rift.py):
##   crack  abyssal_fissure: a chasm torn open from the blade's bite toward the hero, on the floor behind both fighters; its size and
##          speed are set so its front reaches the hero's spot in `travel` s and runs on a little past him.
##   tell   abyssal_swell_s / _l: the floor under him heaves up in blocks with light in the gaps, embers rise.
##   rocks  abyssal_spike_s / _l: short rocks close round his feet on the impact; the tall ones run him through on strike(), with the
##          debris (burst): black and grey stone chunks, red-hot shards, embers, dust rolling both ways along the floor.

const CELL: float = 4.0
const FISSURE: String = "res://assets/sprites/vfx/enemy_vaelor/abyssal_fissure"
const SWELL: String = "res://assets/sprites/vfx/enemy_vaelor/abyssal_swell_"
const SPIKE: String = "res://assets/sprites/vfx/enemy_vaelor/abyssal_spike_"
const PX: float = 3.31        # the fighters' art pixel on screen
const SWELL_SEC: float = 0.45
const STRIKE_FRAME: int = 15  # abyssal_spike: the tall rocks start here (rift.py STRIKE)
const FRONT: Array[float] = [20.0, 55.0, 80.0, 115.0, 143.0]   # abyssal_fissure: how far its crack runs left of its pivot, frame by frame (art px)
const FRAME_SEC: float = 0.083                                # the time between those marks (the sheet runs at 60 fps)
const INK: Color = Color("0b070e")
const SOOT: Color = Color("181318")
const STONE: Array[Color] = [Color("2c2428"), Color("463a3a"), Color("685852")]
const RED: Array[Color] = [Color("360912"), Color("690e1a"), Color("a61822"), Color("db2c2a")]
const ORANGE: Color = Color("ff8a2a")
const GOLD: Color = Color("ffc64a")
const WHITE: Color = Color("fff2c0")


## The fissure from `bite` (on the floor) to past `to_x`, its front at to_x after `travel` s. Returns the sheet (null if missing).
static func crack(world: Node2D, behind: Node, bite: Vector2, to_x: float, travel: float) -> AnimatedSprite2D:
	var dist: float = maxf(40.0, bite.x - to_x)
	var px: float = clampf(dist / 115.0, 3.0, 4.2)   # the hero's spot is about 4/5 of the way along it
	var art: float = dist / px
	var f: float = 4.0
	for i: int in range(1, FRONT.size()):
		if FRONT[i] >= art:
			f = float(i - 1) + (art - FRONT[i - 1]) / (FRONT[i] - FRONT[i - 1])
			break
	var speed: float = clampf(f * FRAME_SEC / maxf(0.05, travel), 0.3, 2.5)
	return FxFlip.play(world, FISSURE, bite, {"px": px, "speed": speed, "z": 0, "behind": behind})


## The floor under the hero's spot heaving up in blocks, light in the gaps, for `life` s (big: a wider patch for the large rocks).
static func tell(world: Node2D, behind: Node, at: Vector2, life: float, big: bool) -> void:
	_layers(world, behind, SWELL + ("l" if big else "s"), at, PX, SWELL_SEC / maxf(0.05, life))
	var rx: float = 122.0 if big else 89.0
	var e := EnemyFxKit.emitter(world, EnemyFxKit.pixel(), 26 if big else 16, 0.8, Vector2(0, -160), Vector2.UP, 25.0, 60.0, 190.0,
			CELL, CELL * 1.5, EnemyFxKit.steps([WHITE, GOLD, ORANGE, RED[2], Color(RED[1], 0.0)]))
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
			CELL * 3.0, EnemyFxKit.steps([SOOT, STONE[1], INK, STONE[2], STONE[0]]), true)
	var shards := EnemyFxKit.emitter(world, px, int(14 * k), 0.6, Vector2(0, 1300), Vector2.UP, 48.0, 380.0 * k, 860.0 * k, CELL, CELL * 1.75,
			EnemyFxKit.steps([WHITE, GOLD, RED[3], RED[2]]))
	var embers := EnemyFxKit.emitter(world, px, int(20 * k), 1.1, Vector2(0, -70), Vector2.UP, 75.0, 60.0, 240.0 * k, CELL * 0.75, CELL * 1.25,
			EnemyFxKit.fade([GOLD, ORANGE, RED[2], Color(RED[1], 0.0)]))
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
