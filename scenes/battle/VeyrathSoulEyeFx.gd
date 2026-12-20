class_name VeyrathSoulEyeFx
extends Node2D
## The arena side of Nhãn Hồn Phệ Mệnh (VeyrathSoulEye), owned by VeyrathSoulEyeHud:
## - the twin eye beams: the kit's eye_beam_twin sheet, its pivot on each eye, sized to reach the front of the hero's chest; a parry
##   glances one off the katana up into the sky, a hit flares on the chest;
## - the soul chain, drawn here in pixels of the effects' size (PX) from the scythe's gem: it flies, latches on, binds the hero (two
##   loops crossed over the body), slips off a dodge onto the floor, or snaps shut on air and drops short of a perfect dodge and crumbles; it is wrenched taut
##   and bursts (the kit's gem_shockwave), and the stolen soul runs back along it into Veyrath. A parry cuts it on the katana.
## Drawn in arena space (top_level, z over the units, like the enemies' FxFlip sheets).

const PX: float = 5.0   # the chain's pixel: the hero's own art pixel (4.96 pt)
const BEAM: String = "res://assets/sprites/vfx/enemy_veyrath/eye_beam_twin"
const RING: String = "res://assets/sprites/vfx/enemy_veyrath/gem_shockwave"
const BEAM_LEN: float = 88.3   # the sheet's pivot to its far end, in sheet px
const PINK: Color = Color("ff4d9b")
const ROSE: Color = Color("b0306a")
const VIOLET: Color = Color("c84bff")
const PALE: Color = Color("f4d6ff")
const INK: Color = Color("1c0a26")
const SMOKE: Color = Color("9450d8")
const HOT: Color = Color("ff8fc4")
const CHEST: Vector2 = Vector2(28.0, -190.0)   # where the beams and the chain strike: the front of the hero's chest (hero space)
const FLY_SEC: float = 0.10

var hud: BattleHUD
var state: String = ""   # "", fly, latched, bound, anchor, miss, cut, burst
var taut: bool = false
var _t: float = 0.0
var _end: Vector2 = Vector2.ZERO
var _from_end: Vector2 = Vector2.ZERO
var _flow: float = -1.0
var _clock: float = 0.0
var _pending: String = ""   # a defence that came before the chain left the gem: applied as it arrives


static func make(h: BattleHUD) -> VeyrathSoulEyeFx:
	var fx := VeyrathSoulEyeFx.new()
	fx.name = "VeyrathSoulEyeFx"
	fx.hud = h
	fx.top_level = true
	fx.z_as_relative = false
	fx.z_index = 36
	fx.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	h.enemy_actor.get_parent().add_child(fx)
	return fx


func _world() -> Node: return hud.enemy_actor.get_parent()
func _rv() -> RigView: return hud.enemy_actor.rig_view()
func target() -> Vector2: return hud.hero_actor.to_global(CHEST)
func gem() -> Vector2: return _rv().point_world("scythe_gem") if _rv() != null else hud.enemy_actor.global_position + Vector2(-150, -200)


# Beams ---------------------------------------------------------------------------------------------------------------------------------
func beam() -> void:
	var rv: RigView = _rv()
	if rv == null: return
	var to: Vector2 = target()
	for eye: String in ["eye_glow_far", "eye_glow_near"]:
		var at: Vector2 = rv.point_world(eye)
		var v: Vector2 = to - at
		FxFlip.play(_world(), BEAM, at, {"px": clampf(v.length() / BEAM_LEN, 4.2, 7.5), "rot": rad_to_deg(atan2(-v.y, -v.x)), "additive": true, "z": 36})
		VfxKit.flare(_world(), at, PALE, 90.0, 0.16)
	EnemyFxKit.shake(hud, 5.0, 0.1)


func beam_hit() -> void:
	var p: Vector2 = target()
	VfxKit.flare(_world(), p, VIOLET, 170.0, 0.24)
	VfxKit.flare(_world(), p, PALE, 110.0, 0.2, deg_to_rad(45.0))
	ClashVfx.embers(_world(), p, 20, VIOLET)


## The katana bats the beam away: it glances off the blade at `at` and shoots up into the sky behind the hero's foe.
func deflect(at: Vector2) -> void:
	var dir: Vector2 = Vector2(0.55, -0.84).normalized()
	FxFlip.play(_world(), BEAM, at, {"px": 4.2, "rot": rad_to_deg(atan2(-dir.y, -dir.x)), "additive": true, "z": 37})
	VfxKit.flare(_world(), at, PALE, 210.0, 0.24)
	VfxKit.flare(_world(), at, VIOLET, 150.0, 0.2, deg_to_rad(45.0))
	ClashVfx.streaks(_world(), at, 16, 50.0, 140.0, 230.0, VIOLET, 0.3, -PI * 0.3, PI * 0.8)


# The chain -----------------------------------------------------------------------------------------------------------------------------
func throw(pending: String = "") -> void:
	_to("fly")
	taut = false
	_flow = -1.0
	_pending = pending
	VfxKit.flare(_world(), gem(), PINK, 150.0, 0.2)


## The chain hit's outcome: HIT binds, DODGE leaves it on the floor at the hero's feet, PERFECT_DODGE sends it on past him.
func outcome(result: String) -> void:
	if state == "": return
	_from_end = _tip()
	if result == "HIT": _to("bound")
	elif result == "PERFECT_DODGE": _to("miss")
	elif result == "DODGE": _to("anchor")


func burst() -> void:
	if not state in ["bound", "anchor", "latched"]: return
	var p: Vector2 = _tip()
	FxFlip.play(_world(), RING, p, {"px": 5.2, "z": 37})
	VfxKit.flare(_world(), p, PINK, 260.0, 0.28)
	VfxKit.flare(_world(), p, PALE, 170.0, 0.22, deg_to_rad(45.0))
	ClashVfx.streaks(_world(), p, 24, 60.0, 170.0, 300.0, PINK, 0.34)
	_shards(1.0)
	_from_end = p
	_to("burst")


## The soul runs back along the chain into Veyrath (Hút Hồn landed).
func drain() -> void:
	_flow = 0.0
	if state == "": _to("burst")


## A parry cuts the chain on the katana before it bursts: the cut end whips back to the gem.
func cut(at: Vector2) -> void:
	if not state in ["bound", "anchor", "latched"]: return
	VfxKit.flare(_world(), at, PALE, 200.0, 0.22)
	ClashVfx.streaks(_world(), at, 14, 40.0, 120.0, 200.0, PINK, 0.3)
	_from_end = at
	_to("cut")


func clear() -> void:
	_to("")
	queue_redraw()


func _to(s: String) -> void:
	state = s
	_t = 0.0


func _tip() -> Vector2:
	match state:
		"fly":
			return gem().lerp(target(), clampf(_t / FLY_SEC, 0.0, 1.0))
		"latched", "bound":
			return target()
		"anchor":
			return _from_end.lerp(hud.hero_actor.global_position + Vector2(70.0, -8.0), clampf(_t / 0.12, 0.0, 1.0))
		"miss":   # it snaps shut on the air he left and drops short of him, slack
			var short: Vector2 = Vector2(hud.hero_actor.global_position.x + 120.0, hud.hero_actor.global_position.y - 6.0)
			return _from_end.lerp(short, clampf(_t / 0.18, 0.0, 1.0))
		"cut":
			return _from_end.lerp(gem(), clampf(_t / 0.22, 0.0, 1.0))
	return _from_end


func _process(delta: float) -> void:
	_clock += delta
	if state == "": return
	_t += delta
	if state == "fly" and _t >= FLY_SEC:
		_to("latched")
		if _pending != "": outcome(_pending)
		_pending = ""
	if _flow >= 0.0:
		var was: float = _flow
		_flow += delta / 0.5
		if was < 0.66 and _flow >= 0.66: _arrive()
	if state == "miss" and absf(_t - 0.3) < delta * 0.5 + 0.001: _shards(0.6)
	if state == "miss" and _t > 0.75: _to("")
	elif state == "cut" and _t > 0.3: _to("")
	elif state == "burst" and _t > (0.5 if _flow < 0.0 else 0.6): _to("")
	queue_redraw()


func _sag() -> float:
	if taut: return 0.0
	match state:
		"fly": return 6.0
		"latched", "bound": return 30.0
		"anchor": return 12.0
		"miss": return 40.0 * clampf(_t / 0.2, 0.0, 1.0)
	return 0.0


## How much of the chain is left, from the gem out (it crumbles from the far end).
func _left() -> float:
	match state:
		"miss": return clampf(1.0 - (_t - 0.3) / 0.45, 0.0, 1.0)
		"cut": return clampf(1.0 - _t / 0.3, 0.0, 1.0)
		"burst": return 1.0 if _flow >= 0.0 and _flow < 1.0 else clampf(1.0 - _t / 0.5, 0.0, 1.0)
	return 1.0


func _draw() -> void:
	if state == "": return
	var a: Vector2 = gem()
	var b: Vector2 = _tip()
	var shake: Vector2 = Vector2(0.0, PX * (1.0 if int(_clock * 30.0) % 2 == 0 else -1.0)) if taut and state == "bound" else Vector2.ZERO
	var cells: Array[Vector2] = _cells(a, b + shake, _sag(), _left())
	_links(cells)
	if state in ["fly", "miss"] and _left() >= 1.0 and not cells.is_empty(): _head(cells[-1], (b - a).normalized())
	if state == "bound":
		var h: UnitActor = hud.hero_actor
		var pulse: bool = int(_clock * 6.0) % 2 == 0
		for seg: Array in [[Vector2(-58, -270), Vector2(52, -112)], [Vector2(54, -262), Vector2(-50, -118)], [Vector2(-62, -150), Vector2(60, -158)]]:
			var c2: Array[Vector2] = _cells(h.to_global(seg[0] as Vector2), h.to_global(seg[1] as Vector2), 0.0, 1.0)
			_links(c2, pulse)
	if _flow >= 0.0 and _flow < 1.0 and cells.size() > 4:   # the soul running back to Veyrath: bright beads from the hero to the gem
		for k: int in range(6):
			var u: float = clampf(_flow * 1.5 - float(k) * 0.1, 0.0, 1.0)
			if u <= 0.0 or u >= 1.0: continue
			var i: int = clampi(int((1.0 - u) * float(cells.size() - 1)), 0, cells.size() - 1)
			_bead(cells[i], 2 if k % 2 == 0 else 1)


## The cells (PX squares on the arena's PX grid) of a sagging line from a to b; `left` keeps that share of it from a.
func _cells(a: Vector2, b: Vector2, sag: float, left: float) -> Array[Vector2]:
	var out: Array[Vector2] = []
	var n: int = maxi(1, int(a.distance_to(b) / PX))
	var last: Vector2 = Vector2(INF, INF)
	for i: int in range(int(float(n) * left) + 1):
		var u: float = float(i) / float(n)
		var p: Vector2 = a.lerp(b, u) + Vector2(0.0, sag * 4.0 * u * (1.0 - u))
		var c: Vector2 = (p / PX).round() * PX
		if c != last: out.append(c)
		last = c
	return out


## Chain links along the cells: rings seen face on (two sides) and edge on (a bar) by turns, an ink outline, smoke curling round it.
func _links(cells: Array[Vector2], lit: bool = false) -> void:
	if cells.size() < 2: return
	var d: Vector2 = (cells[-1] - cells[0]).normalized() if cells[-1] != cells[0] else Vector2.LEFT
	var nrm: Vector2 = (Vector2(-d.y, d.x) * PX).round()
	if nrm.length() < PX * 0.5: nrm = Vector2(0.0, PX)
	var px: Array[Vector2] = []
	var col: Array[Color] = []
	for i: int in range(cells.size()):
		var ph: int = i % 8
		var c: Vector2 = cells[i]
		if ph < 4 and ph != 0:   # a ring face on: its two sides
			px.append_array([c - nrm, c + nrm]); col.append_array([PALE if lit or ph == 2 else HOT, PINK])
		else:   # the joint and the ring edge on: a bar
			px.append(c); col.append(HOT if ph == 6 else PINK)
	for p: Vector2 in px: draw_rect(Rect2(p - Vector2(PX, PX), Vector2(PX * 3.0, PX * 3.0)), INK)
	for i: int in range(px.size()): draw_rect(Rect2(px[i] - Vector2(PX, PX) * 0.5, Vector2(PX, PX)), col[i])
	for i: int in range(0, cells.size(), 3):   # smoke
		var w: float = sin(_clock * 5.0 + float(i) * 0.7)
		var off: Vector2 = nrm * (2.0 + roundf(w)) * (1.0 if i % 2 == 0 else -1.0)
		draw_rect(Rect2(cells[i] + off - Vector2(PX, PX) * 0.5, Vector2(PX, PX)), Color(SMOKE if i % 2 == 0 else VIOLET, 0.7))


func _head(at: Vector2, d: Vector2) -> void:
	var f: Vector2 = (d * PX).round()
	var nrm: Vector2 = (Vector2(-d.y, d.x) * PX).round()
	var cells: Array[Vector2] = [at + f * 2.0, at + f, at, at + nrm, at - nrm, at - f + nrm * 2.0, at - f - nrm * 2.0, at - f]
	for c: Vector2 in cells: draw_rect(Rect2(c - Vector2(PX, PX) * 1.5, Vector2(PX * 3.0, PX * 3.0)), INK)
	for i: int in range(cells.size()): draw_rect(Rect2(cells[i] - Vector2(PX, PX) * 0.5, Vector2(PX, PX)), PALE if i < 2 else PINK)


func _bead(at: Vector2, r: int) -> void:
	var s: float = PX * float(2 * r + 1)
	draw_rect(Rect2(at - Vector2(s, s) * 0.5 - Vector2(PX, PX), Vector2(s, s) + Vector2(PX, PX) * 2.0), INK)
	draw_rect(Rect2(at - Vector2(s, s) * 0.5, Vector2(s, s)), VIOLET)
	draw_rect(Rect2(at - Vector2(PX, PX) * 0.5, Vector2(PX, PX)), PALE)


## The stolen soul reaches him: a violet flare on the gem and his body flushed violet.
func _arrive() -> void:
	VfxKit.flare(_world(), gem(), VIOLET, 200.0, 0.3)
	VfxKit.flare(_world(), gem(), PALE, 120.0, 0.24, deg_to_rad(45.0))
	var vr: Node2D = hud.enemy_actor.visual_root
	var tw: Tween = vr.create_tween()
	tw.tween_property(vr, "modulate", Color(1.35, 0.8, 1.6), 0.08)
	tw.tween_property(vr, "modulate", Color.WHITE, 0.3)


## The chain shatters: pink pixel shards off its whole length.
func _shards(amount: float) -> void:
	var a: Vector2 = gem()
	var b: Vector2 = _tip()
	for k: int in range(6):
		ClashVfx.embers(_world(), a.lerp(b, (float(k) + 0.5) / 6.0), int(6.0 * amount), PINK if k % 2 == 0 else VIOLET)
