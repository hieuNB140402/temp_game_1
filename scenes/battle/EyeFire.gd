class_name EyeFire
extends Node2D
## Diêm La Trảm: the hero's eyes burn. Drawn on the rig's head sprite (inside the rig's SubViewport, so it turns with the head and shares the
## rig's look), only on the eye pixels: `cells` = [[x, y, heat]...] in art px of the head's texture (heat 2 = the white-hot core, 1, 0 = the
## edge), each flickering through the fire ramp; nothing outside the eyes. data/skills.json "executeFx" "eyes": {t, secs, part, cells}.

const HOT: Array[Color] = [Color8(255, 240, 196), Color8(255, 178, 74), Color8(246, 98, 38), Color8(196, 30, 26)]   # white-hot -> red
var cells: Array = []
var grid: float = 6.0
var _k: int = 0
var _t: float = 0.0


## Lights the eyes of `actor`'s rig for cfg.secs (game time).
static func light(actor: UnitActor, cfg: Dictionary) -> void:
	var rv: RigView = actor.rig_view()
	if rv == null or rv.rig == null:
		return
	var head: Sprite2D = rv.rig.sprite(str(cfg.get("part", "head")))
	if head == null:
		return
	var e := EyeFire.new()
	e.cells = cfg.get("cells", []) as Array
	e.grid = float(rv.rig.meta.get("grid", 6))
	e.position = head.offset
	head.add_child(e)
	VfxKit.later(e, float(cfg.get("secs", 1.0)), e.queue_free, false)   # on the fire itself: a battle that is left takes the call with it


func _process(delta: float) -> void:
	_t += delta
	if _t >= 0.06:
		_t = 0.0
		_k += 1
		queue_redraw()


func _draw() -> void:
	for i: int in range(cells.size()):
		var c: Array = cells[i] as Array
		var heat: int = int(c[2])
		var f: int = (_k + i * 2) % 3
		var col: Color = HOT[[0, 0, 1][f]] if heat >= 2 else HOT[[1, 0, 1][f]] if heat == 1 else HOT[[2, 1, 3][f]]
		draw_rect(Rect2(Vector2(float(c[0]), float(c[1])) * grid, Vector2(grid, grid)), col)
