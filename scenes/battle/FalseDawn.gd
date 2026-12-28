class_name FalseDawn
extends TextureRect
## The light of a sun that an attack brings up over the field: "dawn": [how much day, 0 to 1.3, in how many seconds] beside a hit effect's "dim" (King Auremont's last move).
## One sheet behind the two fighters, drawn by dawn_light.gdshader; it goes out by itself if the enemy's turn ends before the night comes back.

const DAY: Shader = preload("res://assets/shaders/dawn_light.gdshader")
const PX: float = 4.963
const FROM: Vector2 = Vector2(-650.0, -350.0)                   # its corner in the arena; it reaches the far side of any screen (lay)
const SUN: Vector2 = Vector2(57.0, -58.0) * PX                  # from the hero's place (art_src/enemy_auremont/fx/noon.py)

var _hud: BattleHUD
var _level: float = 0.0
var _t: float = 0.0
var _tw: Tween


static func turn(h: BattleHUD, a: Array) -> void:
	var arena: Node = h.hero_actor.get_parent()
	var day: FalseDawn = arena.get_node_or_null("FalseDawn") as FalseDawn
	if day == null:
		if float(a[0]) <= 0.0: return
		day = FalseDawn.new()
		day.name = "FalseDawn"
		day._hud = h
		arena.add_child(day)
		arena.move_child(day, mini(h.hero_actor.get_index(), h.enemy_actor.get_index()))
	day._go(float(a[0]), float(a[1]))


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	lay(self)
	var m: ShaderMaterial = ink(self)
	m.set_shader_parameter("level", 0.0)
	var hero: UnitActor = _hud.hero_actor
	m.set_shader_parameter("sun", (hero.global_position + hero._home_pos - hero.position + SUN - global_position) / PX)


## Lays the daylight over all the arena, in whole pixels of the hero's (KingReveal and KingDawn use it too): a long phone shows more floor, a square screen more to the right.
static func lay(day: TextureRect) -> void:
	var seen: Vector2 = (Engine.get_main_loop() as SceneTree).root.get_visible_rect().size
	var cells: Vector2 = ((seen - FROM) / PX).ceil().max(Vector2(480.0, 320.0))
	day.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	CellPaint.on(day, DAY, cells).ink().set_shader_parameter("cells", cells)
	day.position = FROM; day.size = cells * PX


static func ink(day: TextureRect) -> ShaderMaterial: return (day.get_child(0) as CellPaint).ink()


func _go(to: float, sec: float) -> void:
	if _tw != null and _tw.is_valid(): _tw.kill()
	_tw = create_tween()
	_tw.tween_property(self, "_level", to, sec).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	if to <= 0.0: _tw.tween_callback(queue_free)


func _process(delta: float) -> void:
	_t += delta
	var m: ShaderMaterial = ink(self)
	m.set_shader_parameter("t", _t)
	m.set_shader_parameter("level", _level)
	if _hud.fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE] or _t < 0.2: return
	if _tw == null or not _tw.is_valid(): _go(0.0, 0.5)
