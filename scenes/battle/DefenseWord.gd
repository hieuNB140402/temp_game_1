class_name DefenseWord
extends Node2D
## PERFECT over the hero, in the fight's own letters (art_src/ui_numbers/make_words.py): gold for a parry, ice for a dodge, as on the two buttons; a plain defence has no word. It bursts
## out white-hot; a parry throws sparks off along the cut, a dodge leaves two dark shades of the word behind it, as he leaves the blow. Drawn by whole points a pixel, as the damage numbers.

const WORDS: Dictionary = {"PERFECT_PARRY": preload("res://assets/sprites/ui/words/perfect_parry.png"), "PERFECT_DODGE": preload("res://assets/sprites/ui/words/perfect_dodge.png")}
const PX: float = 4.0
const LIFE: float = 0.85
const HOT_SEC: float = 0.07
const GAP: float = 14.0    # from his head to the word's foot
const SPARKS: Array[Vector3] = [Vector3(0.95, 260, -250), Vector3(0.9, 170, -330), Vector3(0.8, 90, -240), Vector3(1.0, 330, -120), Vector3(0.2, -190, -210), Vector3(0.1, -270, -110), Vector3(0.5, 30, -360), Vector3(0.65, -60, -290)]   # from where along the word, thrown how (points a second)

var result: String = "PERFECT_PARRY"
var _age: float = 0.0


static func show_on(hud: BattleHUD, what: String) -> DefenseWord:
	if what == "HIT": return null
	for c: Node in hud.floating_layer.get_children():
		if c is DefenseWord: c.queue_free()   # a string of blows: what is said is of the last one
	if not WORDS.has(what): return null
	var w := DefenseWord.new()
	w.result = what
	w.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	hud.floating_layer.add_child(w)
	w.position = _over(hud, w.half())
	return w


## Over his head, where the foot of something `half_wide` to each side stands.
static func _over(hud: BattleHUD, half_wide: float) -> Vector2:
	var who: UnitActor = hud.hero_actor
	return Vector2(maxf(half_wide + 10.0, who._home_pos.x), who._home_pos.y - float(HitNumbers.HEAD.get(who.unit_id, 300)) - GAP).round()


## Where the energy a defence paid comes out (its left end): beside the word, or, after a plain one, in the middle over his head.
static func beside(hud: BattleHUD) -> Vector2:
	for c: Node in hud.floating_layer.get_children():
		if c is DefenseWord and not c.is_queued_for_deletion(): return (c as DefenseWord).position + Vector2((c as DefenseWord).half() + 6.0, -30.0)
	var wide: float = EnergyGain.wide()
	return _over(hud, wide * 0.5) - Vector2(wide * 0.5, 30.0)


func half() -> float: return float((WORDS[result] as Texture2D).get_width()) * PX * 0.5


func _process(delta: float) -> void:
	_age += delta / maxf(0.01, Engine.time_scale)   # in real time: the slow moment of a Perfect does not hold it
	if _age >= LIFE: queue_free()
	queue_redraw()


func _draw() -> void:
	var tex: Texture2D = WORDS[result]
	var size: Vector2 = tex.get_size()
	var top: float = 1.5
	var k: float = lerpf(0.4, top, minf(1.0, _age / 0.06)) if _age < 0.06 else lerpf(top, 1.0, minf(1.0, (_age - 0.06) / 0.1))
	var px: float = maxf(1.0, roundf(k * PX))
	var gone: float = clampf((_age - LIFE + 0.25) / 0.25, 0.0, 1.0)
	var at := Vector2(-roundf(size.x * 0.5) * px, -size.y * px)
	if result == "PERFECT_DODGE":   # he was there a moment ago
		var away: float = minf(1.0, _age / 0.3)
		for i: int in [2, 1]:
			draw_texture_rect(tex, Rect2(at + Vector2(roundf(float(i) * 7.0 * away) * PX, 0.0), size * px), false, Color(0.3, 0.42, 0.62, (0.5 if i == 1 else 0.28) * (1.0 - clampf((_age - 0.25) / 0.3, 0.0, 1.0))))
	draw_texture_rect(tex, Rect2(at - Vector2(0.0, roundf(gone * 4.0) * PX), size * px), false, Color(3, 3, 3) if _age < HOT_SEC else Color(1, 1, 1, 1.0 - gone))
	if result == "PERFECT_PARRY" and _age > 0.05:
		var t: float = _age - 0.05
		for s: Vector3 in SPARKS:
			var left: float = 1.0 - t / 0.5
			if left <= 0.0: break
			var p := Vector2((s.x - 0.5) * size.x * PX + s.y * t, -10.0 + s.z * t + 620.0 * t * t)
			draw_rect(Rect2((p / PX).round() * PX, Vector2.ONE * PX * (2.0 if left > 0.55 else 1.0)), Color("fff2c0") if left > 0.7 else (Color("f0a63a") if left > 0.35 else Color("a8461a")))
