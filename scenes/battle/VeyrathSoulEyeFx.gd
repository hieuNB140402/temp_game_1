class_name VeyrathSoulEyeFx
extends Node2D
## The arena side of Nhãn Hồn Phệ Mệnh (VeyrathSoulEye), owned by VeyrathSoulEyeHud (the eye in the floor, the torn souls are the hits' "fx"):
## - the gaze: the soul_beam sheet from his near eye to the hero's chest where he stands; a parry glances it off the katana into the sky;
## - the soul chain, drawn here link by link (chain_parts) from the scythe's gem: its hook flies, latches on and winds round the hero (the
##   far half of the coils is drawn behind him, _back), slips off a dodge onto the floor, or snaps shut on air and drops short of a perfect
##   dodge and crumbles; it is wrenched taut, bursts as the hit is settled, and the stolen soul flies back into Veyrath. A parry cuts it.
## Drawn in arena space (top_level, z over the units, like the enemies' FxFlip sheets).

const PX: float = 3.31   # the hero's effects' pixel
const DIR: String = "res://assets/sprites/vfx/enemy_veyrath/"
const PARTS: Texture2D = preload("res://assets/sprites/vfx/enemy_veyrath/chain_parts/parts.png")
const CELL: Vector2 = Vector2(24.0, 18.0)
const PITCH: float = 6.4 * PX   # link to link
const BEAM_LEN: float = 120.0   # soul_beam: its pivot to where it strikes, in sheet px
const PINK: Color = Color("76428e")
const SOOT: Array[Color] = [Color("140a1c"), Color("28123a"), Color("482662")]
const VIOLET: Color = Color("c84bff")
const PALE: Color = Color("f4d6ff")
const CHEST: Vector2 = Vector2(28.0, -190.0)   # where the gaze and the chain strike: the front of the hero's chest (hero space)
const FLY_SEC: float = 0.10
const COILS: Array[Vector3] = [Vector3(-222.0, 58.0, -0.22), Vector3(-160.0, 66.0, 0.2), Vector3(-100.0, 60.0, -0.18)]   # height, half width, tilt

var hud: BattleHUD
var state: String = ""   # "", fly, latched, bound, anchor, miss, cut, burst
var taut: bool = false
var cutting: bool = false   # a parry is on its way to the chain
var _t: float = 0.0
var _end: Vector2 = Vector2.ZERO
var _from_end: Vector2 = Vector2.ZERO
var _clock: float = 0.0
var _back: Node2D   # the far half of the coils, a sibling just before the hero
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
	fx._back = Node2D.new()
	fx._back.name = "VeyrathSoulChainBack"
	fx._back.top_level = true
	fx._back.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	h.hero_actor.get_parent().add_child(fx._back)
	fx._back.draw.connect(func() -> void: fx._coils(fx._back, false))
	return fx


func _world() -> Node: return hud.enemy_actor.get_parent()
func _rv() -> RigView: return hud.enemy_actor.rig_view()
func target() -> Vector2: return hud.hero_actor.to_global(CHEST)
func ground() -> Vector2: return hud.hero_actor.global_position + hud.hero_actor._home_pos - hud.hero_actor.position   # where he stands, though he leaps
func gem() -> Vector2: return _rv().point_world("scythe_gem") if _rv() != null else hud.enemy_actor.global_position + Vector2(-150, -200)


# The gaze ------------------------------------------------------------------------------------------------------------------------------
func beam() -> void:
	var rv: RigView = _rv()
	if rv == null: return
	var at: Vector2 = rv.point_world("eye_glow_near")
	var v: Vector2 = ground() + CHEST - at
	FxFlip.play(_world(), DIR + "soul_beam", at, {"px": clampf(v.length() / BEAM_LEN, 3.2, 5.0), "rot": rad_to_deg(atan2(-v.y, -v.x)), "z": 36})
	EnemyFxKit.shake(hud, 6.0, 0.16)


## The katana bats the gaze away: it glances off the blade at `at` and shoots up into the sky.
func deflect(at: Vector2) -> void:
	var dir: Vector2 = Vector2(0.55, -0.84).normalized()
	FxFlip.play(_world(), DIR + "soul_beam", at, {"px": PX, "rot": rad_to_deg(atan2(-dir.y, -dir.x)), "z": 37})
	VfxKit.flare(_world(), at, PALE, 210.0, 0.24)
	ClashVfx.streaks(_world(), at, 16, 50.0, 140.0, 230.0, VIOLET, 0.3, -PI * 0.3, PI * 0.8)


# The chain -----------------------------------------------------------------------------------------------------------------------------
func throw(pending: String = "") -> void:
	_to("fly")
	taut = false
	_pending = pending
	VfxKit.flare(_world(), gem(), PINK, 150.0, 0.2)


## The chain hit's outcome: HIT binds, DODGE leaves it on the floor at the hero's feet, PERFECT_DODGE sends it on past him.
func outcome(result: String) -> void:
	if state == "": return
	_from_end = _tip()
	if result == "HIT": _to("bound")
	elif result == "PERFECT_DODGE": _to("miss")
	elif result == "DODGE": _to("anchor")


## The hit is settled: the chain bursts round him (or on the floor, off a plain dodge).
func burst() -> void:
	if not state in ["bound", "anchor", "latched"]: return
	var p: Vector2 = _tip()
	var at: Vector2 = ground() if state == "bound" else Vector2(p.x, ground().y)
	FxFlip.play(_world(), DIR + "soul_burst_back", at, {"px": PX, "z": 0, "behind": hud.hero_actor})
	FxFlip.play(_world(), DIR + "soul_burst_front", at, {"px": PX, "z": 34})
	EnemyFxKit.shake(hud, 14.0, 0.28, 0.06)
	_from_end = p
	_to("burst")


## The soul flies back into Veyrath (Hút Hồn landed).
func drain() -> void:
	var a: Vector2 = target()
	for k: int in range(3):
		var to: Vector2 = _rv().point_world("eye_glow_near") + Vector2(20.0, 60.0) if _rv() != null else hud.enemy_actor.global_position
		var spr: AnimatedSprite2D = FxFlip.play(_world(), DIR + "soul_wraith", a + Vector2(0.0, float(k - 1) * 44.0), {"px": PX * (1.15 if k == 1 else 0.85), "z": 37,
				"to": to, "travel": 0.42, "arc": float(1 - k) * 60.0, "delay": 0.06 * float(k), "loop": true, "life": 0.42})
		if spr != null: spr.speed_scale = 1.3
	VfxKit.later(self, 0.46, _arrive, false)


## A parry cuts the chain on the katana before it bursts: the cut end whips back to the gem.
func cut(at: Vector2) -> void:
	cutting = false
	if not state in ["bound", "anchor", "latched"]: return
	VfxKit.flare(_world(), at, PALE, 200.0, 0.22)
	ClashVfx.streaks(_world(), at, 14, 40.0, 120.0, 200.0, PINK, 0.3)
	_from_end = at
	_to("cut")


## The attack is over: a chain still whole goes; one already cut, burst or falling plays out.
func clear() -> void:
	if cutting or state in ["burst", "cut", "miss"]: return
	_to("")
	queue_redraw()
	_back.queue_redraw()


func _to(s: String) -> void:
	state = s
	_t = 0.0


func _tip() -> Vector2:
	match state:
		"fly":
			return gem().lerp(ground() + CHEST, clampf(_t / FLY_SEC, 0.0, 1.0))
		"latched":
			return ground() + CHEST
		"bound":
			return target() + Vector2(24.0, 12.0)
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
	if state == "miss" and absf(_t - 0.3) < delta * 0.5 + 0.001: _shards(0.6)
	if state == "miss" and _t > 0.75: _to("")
	elif state == "cut" and _t > 0.3: _to("")
	elif state == "burst" and _t > 0.3: _to("")
	queue_redraw()
	_back.queue_redraw()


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
		"burst": return clampf(1.0 - _t / 0.3, 0.0, 1.0)
	return 1.0


func _draw() -> void:
	if state == "": return
	var a: Vector2 = gem()
	var b: Vector2 = _tip()
	var jolt: Vector2 = Vector2(0.0, PX * (1.0 if int(_clock * 30.0) % 2 == 0 else -1.0)) if taut else Vector2.ZERO
	var n: int = maxi(1, int(a.distance_to(b) / PITCH))
	var sag: float = _sag()
	var pts: Array[Vector2] = []
	for i: int in range(int(float(n) * _left()) + 1):
		var u: float = float(i) / float(n)
		pts.append(a.lerp(b, u) + Vector2(0.0, (sag + sin(_clock * 9.0 - u * 6.0) * minf(sag, 5.0)) * 4.0 * u * (1.0 - u)) + jolt * (4.0 * u * (1.0 - u)))
	_links(self, pts, false)
	if state in ["fly", "latched", "miss", "anchor", "cut"] and _left() >= 0.6 and pts.size() > 1:
		draw_set_transform(pts[-1], (pts[-1] - pts[-2]).angle(), Vector2(PX, PX) * 1.2)
		draw_texture_rect_region(PARTS, Rect2(-CELL * 0.5, CELL), Rect2(CELL.x * 2.0, 0.0, CELL.x, CELL.y))
	draw_set_transform(Vector2.ZERO)
	_coils(self, true)


## The coils round the bound hero: they close in as they latch, strain and tremble when the chain is taut. near: the half in front of him.
func _coils(on: Node2D, near: bool) -> void:
	if state != "bound": return
	var tight: float = 1.0 + 1.1 * pow(1.0 - clampf(_t / 0.13, 0.0, 1.0), 2.0) - (0.1 if taut else 0.03 * sin(_clock * 7.0))
	for k: int in range(COILS.size()):
		var c: Vector3 = COILS[k]
		var mid: Vector2 = hud.hero_actor.to_global(Vector2(0.0, c.x))
		var n: int = int(PI * c.y * 1.12 / PITCH)
		var pts: Array[Vector2] = []
		for i: int in range(n + 1):
			var q: float = PI * float(i) / float(n) + (0.0 if near else PI)
			var off: Vector2 = Vector2(cos(q) * c.y * tight, sin(q) * c.y * 0.26)
			pts.append(mid + off + Vector2(0.0, off.x * c.z))
		_links(on, pts, not near)


## Links along the points, seen face on and edge on by turns (dark: in shadow, behind the hero).
func _links(on: Node2D, pts: Array[Vector2], dark: bool) -> void:
	for pass_i: int in range(2):   # the open links first, the edge ones thread through them
		for i: int in range(pass_i, pts.size(), 2):
			var d: Vector2 = pts[mini(i + 1, pts.size() - 1)] - pts[maxi(i - 1, 0)]
			on.draw_set_transform(pts[i], d.angle(), Vector2(PX, PX))
			on.draw_texture_rect_region(PARTS, Rect2(-CELL * 0.5, CELL), Rect2(CELL.x * float(pass_i + (3 if dark else 0)), 0.0, CELL.x, CELL.y))
	on.draw_set_transform(Vector2.ZERO)
	if dark: return
	for i: int in range(0, pts.size(), 2):   # black smoke lifting off the iron
		for k: int in range(3):
			var u: float = fposmod(_clock * 1.5 + float(i) * 0.37 + float(k) * 0.33, 1.0)
			var s: float = PX * roundf(3.0 * (1.0 - u) + 0.6)
			var p: Vector2 = pts[i] + Vector2(sin(float(i) * 1.9 + u * 5.0) * 9.0, -8.0 - 34.0 * u)
			on.draw_rect(Rect2((p / PX).round() * PX, Vector2(s, s)), Color(SOOT[(i / 2 + k) % 3], 0.85 - 0.5 * u))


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
