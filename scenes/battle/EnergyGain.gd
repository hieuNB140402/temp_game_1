class_name EnergyGain
extends Control
## "+1" and the energy icon in the fight's own letters (art_src/ui_numbers/make_words.py, gain.png). On PARRY it stands still; over the hero (burst) it leaps out beside PERFECT, or alone
## after a plain parry, the swirl a beat after the number (both grow to the right, away from the word), then rises and goes, by whole points a pixel.
## "-1" in red (loss.png) when a debuff takes energy (lose): over his head, and it sinks.

const SHEET: Texture2D = preload("res://assets/sprites/ui/words/gain.png")
const LOSS: Texture2D = preload("res://assets/sprites/ui/words/loss.png")
const ICON: Texture2D = preload("res://assets/sprites/ui/energy/point.png")
const PX: float = 4.0
const LIFE: float = 0.8
const AFTER: float = 0.1   # the word has settled by then: the number does not leap over it

var amount: int = 1
var bursting: bool = false
var _age: float = 0.0


static func make(n: int) -> EnergyGain:
	var g := EnergyGain.new()
	g.amount = clampi(n, -9, 9)
	g.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	g.mouse_filter = Control.MOUSE_FILTER_IGNORE
	g.custom_minimum_size = Vector2(wide(), maxf(cell().y * PX, ICON.get_height()))
	g.size = g.custom_minimum_size
	return g


static func wide() -> float: return cell().x * PX + ICON.get_width()
static func cell() -> Vector2: return Vector2(floorf(SHEET.get_width() / 9.0), SHEET.get_height())


## Out of `at` (its left end, half way up) in the layer of the floating words.
static func burst(hud: BattleHUD, n: int, at: Vector2) -> EnergyGain:
	var g: EnergyGain = make(n)
	for c: Node in hud.floating_layer.get_children():
		if c is EnergyGain: c.queue_free()   # a string of parries: the new one alone
	g.bursting = true
	hud.floating_layer.add_child(g)
	g.position = Vector2(minf(at.x, hud.get_viewport().get_visible_rect().size.x - g.size.x - 8.0), at.y - g.size.y * 0.5).round()
	return g


static func lose(hud: BattleHUD, n: int) -> void:
	var who: UnitActor = hud.hero_actor
	burst(hud, -n, Vector2(maxf(8.0, who._home_pos.x - wide() * 0.5), who._home_pos.y - float(HitNumbers.HEAD.get(who.unit_id, 300)) - 60.0))


func _ready() -> void: set_process(bursting)   # on a button it stays


func _process(delta: float) -> void:
	_age += delta / maxf(0.01, Engine.time_scale)
	if _age >= LIFE: queue_free()
	queue_redraw()


func _big(age: float) -> float:
	if not bursting: return 1.0
	return clampf(age / 0.06, 0.0, 1.0) * 1.25 if age < 0.06 else lerpf(1.25, 1.0, minf(1.0, (age - 0.06) / 0.1))


func _draw() -> void:
	var c: Vector2 = cell()
	var up: float = -roundf(minf(1.0, _age / LIFE) * (6.0 if amount > 0 else -5.0)) * PX if bursting else 0.0
	var ink := Color(1, 1, 1, 1.0 - clampf((_age - LIFE + 0.25) / 0.25, 0.0, 1.0)) if bursting else Color.WHITE
	var px: float = roundf(_big(_age - AFTER) * PX)
	var mid := Vector2(c.x * maxf(px, PX), size.y * 0.5 + up)   # where the number ends and the icon begins
	if px > 0.0:
		draw_texture_rect_region(SHEET if amount > 0 else LOSS, Rect2(mid - Vector2(c.x, roundf(c.y * 0.5)) * px, c * px), Rect2(Vector2(float(absi(amount) - 1) * c.x, 0), c), Color(2.4, 2.4, 2.4, ink.a) if bursting and _age < AFTER + 0.07 else ink)
	var k: float = _big(_age - AFTER - 0.05)
	if k > 0.0:
		var s: Vector2 = (ICON.get_size() * k).round()
		draw_texture_rect(ICON, Rect2((mid + Vector2(2.0, -s.y * 0.5)).round(), s), false, ink)
