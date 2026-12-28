class_name SkyHud
extends Node2D
## The sky of chapters 4 and 5 in the battle world (SkyRule): the moon behind the fighters, one picture a phase and four marks of its cycle under it, or the
## black sun; the arena goes dark while the moon is out. The black flames burn at the hero's feet, one for each, and go out in a puff on a Perfect.
## Art: art_src/sky/sky_art.py (the battle's pixel, 4.96 pt). BattleHUD attaches it once per fight; nothing is built under another sky.

const DIR: String = "res://assets/sprites/vfx/sky/"
const PX: float = 4.96
const AT: Vector2 = Vector2(540.0, 565.0)      # between the spires, over the heads
const MARK: float = 15.0      # a cell of moon_marks.png (art_src/sky/moon_marks.py)
const NIGHT: Color = Color(0.42, 0.34, 0.56)   # the arena under a dead moon
const DAWN: Color = Color(1.16, 1.14, 1.2)     # and under the bright one
const FLAMES: Array = [Vector2(-74.0, 6.0), Vector2(70.0, 8.0), Vector2(-6.0, 22.0)]
const FPS: float = 11.0

var hud: BattleHUD
var rule: SkyRule
var _disc: Sprite2D
var _old: Sprite2D      # the phase before, fading out
var _marks: Node2D
var _mark_art: Texture2D
var _fire: Array[Sprite2D] = []
var _shown: int = -1
var _lit: int = 0
var _t: float = 0.0
var _tw: Tween
var _high: Array[Node] = []   # the flames that are up along him just now (surge): the small ones wait


## An attack that takes the sun out of the sky ("sky": true beside its "dim"): it is gone for as long as the field is dark.
static func leave(h: BattleHUD, d: Dictionary) -> void:
	if d.has("dawn"): FalseDawn.turn(h, d["dawn"] as Array)
	var sky: SkyHud = h.hero_actor.get_parent().find_child("SkyHud", true, false) as SkyHud
	if not bool(d.get("sky", false)) or sky == null or not is_instance_valid(sky._disc): return
	var a: Array = d["dim"] as Array
	var tw: Tween = sky._disc.create_tween()
	tw.tween_property(sky._disc, "modulate:a", 0.0, float(a[1]))
	tw.tween_interval(float(a[2]))
	tw.tween_property(sky._disc, "modulate:a", 1.0, float(a[3]))


static func attach(h: BattleHUD) -> void:
	var world: Node = h.hero_actor.get_parent()
	var node: SkyHud = world.get_node_or_null("SkyHud") as SkyHud
	var sky: SkyRule = h.fsm.run_fx.sky
	if node == null:
		if sky == null: return
		node = SkyHud.new()
		node.name = "SkyHud"; node.hud = h
		node._add.call_deferred(world)
	node._begin(sky)


## Behind the fighters, over the background (by draw order, as every backdrop here).
func _add(world: Node) -> void:
	world.add_child(self)
	world.move_child(self, (world.get_node("BattleAtmosphere") as Node).get_index())


func _begin(sky: SkyRule) -> void:
	rule = sky
	for c: Node in get_children(): c.queue_free()
	for s: Sprite2D in _fire: s.queue_free()
	_fire.clear(); _shown = -1; _lit = 0; _marks = null
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if rule == null: _tint(Color.WHITE, 0.0); return
	_disc = _sprite("moon_0" if rule.kind == "moon" else "sun", 1 if rule.kind == "moon" else 8)
	_old = _sprite("moon_0", 1); _old.modulate.a = 0.0
	if rule.kind != "moon": return
	_marks = Node2D.new()
	_marks.draw.connect(_draw_marks)
	add_child(_marks)


func _sprite(art: String, frames: int) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load(DIR + art + ".png") as Texture2D
	s.hframes = frames; s.scale = Vector2(PX, PX); s.position = AT
	add_child(s)
	return s


func _process(delta: float) -> void:
	if rule == null or hud == null or _disc == null: return
	_t += delta
	if rule.kind == "moon":
		if rule.step() != _shown and rule.round_no >= 0: _turn(rule.step())
		return
	_disc.frame = int(_t * 7.0) % 8
	if _lit != rule.flames: _light(rule.flames)
	for i: int in range(_fire.size()):
		_fire[i].frame = (int(_t * FPS) + i * 3) % 8
		_fire[i].global_position = hud.hero_actor.global_position + (FLAMES[i] as Vector2) - Vector2(0.0, 15.0 * PX * _fire[i].scale.y / PX)
		_fire[i].visible = hud.fsm.player_hp > 0 and not (i < _high.size() and is_instance_valid(_high[i]))


## The next phase: the pictures change places slowly, the arena takes its light.
func _turn(step: int) -> void:
	var first: bool = _shown < 0
	_shown = step
	_old.texture = _disc.texture; _old.modulate.a = 0.0 if first else 1.0
	_disc.texture = load(DIR + "moon_%d.png" % step) as Texture2D
	_disc.modulate.a = 1.0 if first else 0.0
	_marks.queue_redraw()
	var tw: Tween = create_tween().set_parallel(true)
	tw.tween_property(_disc, "modulate:a", 1.0, 0.5)
	tw.tween_property(_old, "modulate:a", 0.0, 0.7)
	var p: String = rule.phase()
	_tint(NIGHT if p == "dark" else (DAWN if p == "bright" else Color.WHITE), 0.0 if first else 0.6)


func _tint(col: Color, secs: float) -> void:
	if _tw != null and _tw.is_valid(): _tw.kill()
	var list: Array[CanvasItem] = []
	for n: String in ["BgTexture", "BattleAtmosphere"]:
		var c: CanvasItem = hud.get_parent().get_node_or_null(n) as CanvasItem
		if c != null: list.append(c)
	if secs <= 0.0 or not is_inside_tree():
		for c: CanvasItem in list: c.self_modulate = col
		return
	_tw = create_tween().set_parallel(true)
	for c: CanvasItem in list: _tw.tween_property(c, "self_modulate", col, secs)


## Four marks under the moon, one a phase, each a small moon as it will be then: the one that is now is larger, with thorns and its phase's light.
func _draw_marks() -> void:
	if _mark_art == null: _mark_art = load(DIR + "moon_marks.png") as Texture2D   # held: a picture let go before the frame is drawn comes out white
	var n: int = rule._cycle().size()
	for o: int in range(n):
		var i: int = (_shown + 1 + o) % n   # the one that is now last, over its neighbours
		var c: Vector2 = AT + Vector2((float(i) - float(n - 1) * 0.5) * 11.0 * PX, 176.0)
		var cell := Rect2(float(i % 4) * MARK, MARK if i == _shown else 0.0, MARK, MARK)
		_marks.draw_texture_rect_region(_mark_art, Rect2(c - Vector2.ONE * MARK * PX * 0.5, Vector2.ONE * MARK * PX), cell)


## The flames take their toll (StageToll): each shoots up along him from its place, bites and sinks back.
func surge(n: int) -> void:
	var world: Node = hud.hero_actor.get_parent()
	if _lit != n: _light(n)
	_high.clear()
	for i: int in range(mini(n, FLAMES.size())):
		var at: Vector2 = hud.hero_actor._home_pos + (FLAMES[i] as Vector2) + Vector2(0.0, PX)
		_high.append(FxFlip.play(world, StageTollHud.DIR + "flame_lick", at, {"px": PX, "z": 21, "flip_x": i == 1} if i < 2 else {"px": PX, "z": 0, "behind": hud.hero_actor}))   # two at his sides lean in over him, the third stands up behind


func _light(n: int) -> void:
	var world: Node = hud.hero_actor.get_parent()
	while _fire.size() < n:
		var i: int = _fire.size()
		var s := Sprite2D.new()
		s.texture = load(DIR + "black_flame.png") as Texture2D
		s.hframes = 8; s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; s.z_index = 21 if i == 2 else hud.hero_actor.z_index
		world.add_child(s)
		if i != 2: world.move_child(s, hud.hero_actor.get_index())   # two behind him, one before his feet
		s.scale = Vector2(PX, 0.4)
		s.create_tween().tween_property(s, "scale:y", PX, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		_fire.append(s)
	while _fire.size() > n:
		var gone: Sprite2D = _fire.pop_back() as Sprite2D
		var fx: Node2D = VfxKit.root(world, gone.global_position + Vector2(0.0, 40.0), 0.8, 32)
		VfxKit.embers(fx, Vector2.ZERO, 9, Color("ff7a3a"), Color("3a0a12"), Vector2(70.0, 190.0), 60.0, Vector2.UP, -60.0, 0.55, Vector2(1.0, 2.0))
		var tw: Tween = gone.create_tween()
		tw.tween_property(gone, "scale:y", 0.3, 0.16).set_ease(Tween.EASE_IN)
		tw.tween_callback(gone.queue_free)
	_lit = n
