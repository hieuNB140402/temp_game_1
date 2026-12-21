class_name VeyrathNightfallHud
extends Node
## The battle screen's side of Veyrath's Đêm Tàn Cánh Rách (VeyrathNightfall; data/enemies.json atk_veyrath_nightfall). From the attack's data:
##   attack "darkSky": b      while it runs the sky goes dark: the arena's background and atmosphere dim to violet black (brightness b)
##   hit "heartbeat": [t...]  a red pulse of the dark sky t s from the hit's impact (the opener's heavy heartbeat)
##   hit "blaze": {"at", "from", "to"}   a red star burns on that rig point (the scythe's gem) from..to s around the impact
##   hit "shots": [{"id", "from": [points], "arrive", "travel", "px", "n", "gap", "spread", "aim"}]   kit sheets flying from rig points to
##                            the hero's chest, the last arriving `arrive` s from the impact: the gem's shockwave, the rain of wing
##                            spikes (n volleys `gap` s apart, alternating the points; "aim": turned to fly head first)
##   hit "skySplit": t        a crack of light splits the dark sky onto the hero t s from the impact, and the screen flashes
##   hit "toss": px           a landed hit throws the hero that high (the hook's toss; the hit's "push" throws him back)
## From VeyrathNightfall's events: soul motes stream from the hero into Veyrath on Hút Hồn (BattleHUD shows "+N HP"); the eaten Tử Khí
## ("MIASMA x3 CONSUMED"); "FEARED" and a FEAR n row under the hero's feet while it lasts, "-1 AP" as his turn comes; "ARMOR IGNORED".
## Attached by PassiveHud (it shows nothing for an enemy without the attack); a second attach only rebinds the FSM.

const CHEST: Vector2 = Vector2(0.0, -190.0)
const SKY_TINT: Color = Color(0.62, 0.5, 0.82)
const RED: Color = Color("ff245b")
const PINK: Color = Color("ff4d9b")
const VIOLET: Color = Color("c84bff")
const MARK: String = "res://assets/sprites/vfx/enemy_veyrath/tu_khi_mark"

var hud: BattleHUD
var fsm: BattleFSM
var _serial: int = 0
var _dark: bool = false
var _tint: Color = Color.WHITE
var _sky_tw: Tween
var _row: _FearRow


class _FearRow extends Control:   # FEAR n and a small cracked shield, centred on the node (the text baseline)
	const FS: int = 28
	const ICON: Array[String] = [".#####.", "##.####", "###.###", "####.##", ".##.##.", "..#.#..", "...#..."]
	var turns: int = 0

	func _draw() -> void:
		if turns <= 0: return
		var f: Font = UiTokens.bold_font()
		var txt: String = Loc.t("FEAR %d") % turns
		var w: float = f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, FS).x + 44.0
		var x: float = -w * 0.5
		for pass_i: int in range(2):
			for y: int in range(ICON.size()):
				for c: int in range(7):
					if ICON[y][c] != "#": continue
					var r := Rect2(Vector2(x + float(c) * 5.0, -34.0 + float(y) * 5.0), Vector2(5.0, 5.0))
					draw_rect(r.grow(3.0) if pass_i == 0 else r, UiTokens.INK if pass_i == 0 else VeyrathNightfallHud.PINK)
		draw_string_outline(f, Vector2(x + 44.0, 0.0), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, FS, 8, UiTokens.INK)
		draw_string(f, Vector2(x + 44.0, 0.0), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, FS, VeyrathNightfallHud.PINK)


static func attach(h: BattleHUD, f: BattleFSM) -> VeyrathNightfallHud:
	var old: VeyrathNightfallHud = h.get_node_or_null("VeyrathNightfallHud") as VeyrathNightfallHud
	if old != null:
		old.fsm = f
		return old
	var m := VeyrathNightfallHud.new()
	m.name = "VeyrathNightfallHud"
	m.hud = h
	m.fsm = f
	h.add_child(m)
	m._row = _FearRow.new()
	m._row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.floating_layer.add_child(m._row)
	var bus: Node = h.get_tree().root.get_node("EventBus")
	bus.connect("battle_state_changed", m._on_state)
	bus.connect("enemy_passive", m._on_passive)
	bus.connect("defense_resolved", m._on_defense)
	return m


func _world() -> Node: return hud.enemy_actor.get_parent()


func _on_state(st: int) -> void:
	if st == BattleFSM.State.ENEMY_TELEGRAPH:
		_begin()
	elif _dark and not st in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]:
		_dark = false
		_sky(Color.WHITE, 0.6)


## The attack starts: the sky darkens and every hit's effects are timed from its impact (as EnemyMoveDirector times the clips).
func _begin() -> void:
	_serial += 1
	var atk: Dictionary = fsm.active_attack
	if not atk.has("darkSky"): return
	var b: float = clampf(float(atk["darkSky"]), 0.1, 1.0)
	_tint = Color(SKY_TINT.r * b, SKY_TINT.g * b, SKY_TINT.b * b)
	_dark = true
	_sky(_tint, 0.45)
	var hold: float = float(fsm.moves.hold_ms(fsm)) / 1000.0
	var spd: float = maxf(0.1, float(atk.get("speed", 1.0)))
	var hits: Array = atk.get("hits", []) as Array
	for i: int in range(hits.size()):
		var hit: Dictionary = hits[i] as Dictionary
		var imp: float = hold + float(hit.get("impactTimeMs", 0)) / 1000.0
		for t: Variant in hit.get("heartbeat", []): _later(imp + float(t) / spd, i, _beat)
		if hit.has("blaze"):
			var bz: Dictionary = hit["blaze"] as Dictionary
			_later(imp + float(bz.get("from", -0.5)) / spd, i, _blaze.bind(str(bz.get("at", "scythe_gem")), (float(bz.get("to", 0.0)) - float(bz.get("from", -0.5))) / spd))
		for sh: Variant in hit.get("shots", []):
			var d: Dictionary = sh as Dictionary
			var n: int = maxi(1, int(d.get("n", 1)))
			for k: int in range(n):
				var arrive: float = imp + (float(d.get("arrive", 0.0)) - float(n - 1 - k) * float(d.get("gap", 0.06))) / spd
				_later(arrive - float(d.get("travel", 0.2)) / spd, i, _shot.bind(d, k, float(d.get("travel", 0.2)) / spd))
		if hit.has("skySplit"): _later(imp + float(hit["skySplit"]) / spd, i, _split)


func _later(t: float, idx: int, action: Callable) -> void:
	var serial: int = _serial
	get_tree().create_timer(maxf(0.01, t)).timeout.connect(func() -> void:
		if serial == _serial and fsm.hit_index <= idx and fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]:
			action.call())


func _sky_nodes() -> Array[CanvasItem]:
	var out: Array[CanvasItem] = []
	for n: String in ["Background", "ArenaBackdrop", "BgTexture", "ArenaFloor", "BattleAtmosphere"]:
		var c: CanvasItem = hud.get_parent().get_node_or_null(n) as CanvasItem
		if c != null: out.append(c)
	return out


func _sky(col: Color, sec: float) -> void:
	if _sky_tw != null and _sky_tw.is_valid(): _sky_tw.kill()
	_sky_tw = create_tween().set_parallel(true)
	for c: CanvasItem in _sky_nodes(): _sky_tw.tween_property(c, "modulate", col, sec).set_trans(Tween.TRANS_QUAD)


func _pulse(col: Color, up: float, down: float) -> void:
	if _sky_tw != null and _sky_tw.is_valid(): _sky_tw.kill()
	_sky_tw = create_tween().set_parallel(true)
	for c: CanvasItem in _sky_nodes(): _sky_tw.tween_property(c, "modulate", col, up)
	_sky_tw.chain()
	for c: CanvasItem in _sky_nodes(): _sky_tw.tween_property(c, "modulate", _tint if _dark else Color.WHITE, down)


func _beat() -> void:
	_pulse(_tint.lerp(Color(0.9, 0.12, 0.25), 0.45), 0.05, 0.24)
	EnemyFxKit.shake(hud, 4.0, 0.1)


func _blaze(point: String, sec: float) -> void:
	var rv: RigView = hud.enemy_actor.rig_view()
	if rv != null: VeyrathNightfallFx.blaze(_world(), rv, point, sec)


func _shot(d: Dictionary, k: int, travel: float) -> void:
	var rv: RigView = hud.enemy_actor.rig_view()
	var pts: Array = d.get("from", ["scythe_gem"]) as Array
	if rv == null or pts.is_empty(): return
	var from: Vector2 = rv.point_world(str(pts[k % pts.size()]))
	var sp: float = float(d.get("spread", 0.0))
	var to: Vector2 = hud.hero_actor.to_global(CHEST) + Vector2(randf_range(-sp, sp) * 0.5, randf_range(-sp, sp))
	var dir: Vector2 = to - from
	var opts: Dictionary = {"px": float(d.get("px", 4.0)), "to": to, "travel": travel, "z": 36}
	if bool(d.get("aim", false)): opts["rot"] = rad_to_deg(atan2(-dir.y, -dir.x))   # the sheet flies left: turn it head first
	if bool(d.get("loop", false)): opts.merge({"loop": true, "life": travel + 0.02})
	FxFlip.play(_world(), str(d.get("id", "")), from, opts)


func _split() -> void:
	var foot: Vector2 = hud.hero_actor.global_position
	VeyrathNightfallFx.split(_world(), Vector2(foot.x + 40.0, foot.y - 900.0), foot, 0.4)
	_pulse(_tint.lerp(Color(1.0, 0.4, 0.55), 0.55), 0.04, 0.4)   # the sky lights up red as it splits
	get_tree().create_timer(0.08).timeout.connect(func() -> void: VfxKit.flash(hud, Color(1.0, 0.36, 0.5, 0.28), 0.18))


func _on_passive(kind: String, value: int) -> void:
	var hero: UnitActor = hud.hero_actor
	match kind:
		"nightfall_drain":
			VeyrathNightfallFx.motes(_world(), hero.to_global(CHEST), hud.enemy_actor.global_position + Vector2(-40.0, -230.0))
		"nightfall_consume":
			for i: int in range(value):
				FxFlip.play(_world(), MARK, hero.to_global(CHEST) + Vector2((float(i) - float(value - 1) * 0.5) * 70.0, -40.0), {"px": 5.0, "z": 40, "loop": true, "life": 0.45})
			var bonus: float = 0.0
			var hits: Array = fsm.active_attack.get("hits", []) as Array
			if fsm.hit_index < hits.size(): bonus = float((hits[fsm.hit_index] as Dictionary).get("consumeMiasma", 0.0))
			hud._spawn_floating_text(Loc.t("MIASMA x%d CONSUMED +%d%%") % [value, roundi(bonus * float(value) * 100.0)], hero.position + Vector2(60.0, -410.0), VIOLET, 34)
		"nightfall_fear":
			var f: Dictionary = VeyrathNightfall.fear(fsm)
			hud._spawn_floating_text("FEARED", hero.position + Vector2(-20.0, -350.0), PINK, 50)
			hud._spawn_floating_text(Loc.t("DMG TAKEN +%d%%  -%d AP") % [roundi(float(f.get("vuln", 0.0)) * 100.0), int(f.get("ap", 1))], hero.position + Vector2(-20.0, -306.0), PINK, 28)
		"nightfall_fear_ap":
			if value > 0: get_tree().create_timer(0.9).timeout.connect(func() -> void: hud._spawn_floating_text(Loc.t("FEAR: -%d AP") % value, hero.position + Vector2(0.0, -300.0), PINK, 36))
		"nightfall_pierce":
			hud._spawn_floating_text("ARMOR IGNORED", hero.position + Vector2(30.0, -470.0), RED, 34)


## A landed hit with "toss" throws the hero up (the visual only; the push, if any, is EnemyMoveDirector's).
func _on_defense(result: String, _dmg: int) -> void:
	var hits: Array = fsm.active_attack.get("hits", []) as Array
	if result != "HIT" or fsm.hit_index >= hits.size(): return
	var up: float = float((hits[fsm.hit_index] as Dictionary).get("toss", 0.0))
	if up <= 0.0: return
	var vr: Node2D = hud.hero_actor.visual_root
	var tw: Tween = vr.create_tween()
	tw.tween_property(vr, "position:y", -up, 0.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(vr, "position:y", 0.0, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_property(vr, "position:y", -14.0, 0.06).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(vr, "position:y", 0.0, 0.07).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)


func _process(_delta: float) -> void:
	if hud == null or fsm == null or _row == null: return
	_row.position = hud.hero_actor.position + Vector2(0.0, HeroRows.y(hud, "fear", _row.turns > 0))
	var n: int = VeyrathNightfall.fear_turns(fsm) if fsm.player_hp > 0 else 0
	if n != _row.turns:
		_row.turns = n
		_row.queue_redraw()
