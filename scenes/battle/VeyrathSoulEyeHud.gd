class_name VeyrathSoulEyeHud
extends Node
## The battle screen's side of Nhãn Hồn Phệ Mệnh (VeyrathSoulEye): its effects in the arena (VeyrathSoulEyeFx: the eye beams, the soul
## chain), timed from the hits like EnemyMoveDirector's and told the outcome of each defence; the calls ("HEAL BLOCKED", "WEAKENED",
## "BOUND: PARRY ONLY", "CHAIN BROKEN", "SOUL DRAIN"); and under the hero's feet, below the Bleed and Miasma rows, one chip per curse
## while it lasts (HEAL BLOCK n, WEAK n) and BOUND while the chain holds him. A perfectly dodged chain plays Veyrath's atk_souleye_break.
## A hit takes part through its "souleye" key: "beam", "chain" or "burst". Attached by PassiveHud; a second attach rebinds the FSM.

const HEAL_COL: Color = Color("57d98a")
const WEAK_COL: Color = Color("b98cff")
const BIND_COL: Color = Color("ff4d9b")
const CALL_Y: float = -420.0
const BEAM_LEAD: float = 0.04   # the beam leaves the eyes this long before its impact
const TAUT_LEAD: float = 0.08   # the chain snaps taut this long before it bursts

var hud: BattleHUD
var fsm: BattleFSM
var fx: VeyrathSoulEyeFx
var _row: _Row
var _serial: int = 0
var _poll: float = 0.0
var _outcome: Dictionary = {}   # hit index -> its defence, when it came before the effect (an early dodge of the chain)


class _Row extends Control:
	const FS: int = 28
	const PX: float = 5.0
	const ICONS: Dictionary = {
		"heal": [".#.#.", "#####", "#####", ".###.", "..#.."],
		"weak": ["..#..", "..#..", "#.#.#", ".###.", "..#.."],
		"bind": ["##...", "#.#..", ".###.", "..#.#", "...##"]}
	var chips: Array = []   # [icon, text, colour]
	var width: float = 0.0

	func _draw() -> void:
		if chips.is_empty(): return
		var f: Font = UiTokens.bold_font()
		var w: float = 0.0
		for c: Array in chips: w += 5.0 * PX + 8.0 + f.get_string_size(str(c[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, FS).x + 22.0
		width = w
		var x: float = -(w - 22.0) * 0.5
		for c: Array in chips:
			_icon(Vector2(x, -5.0 * PX + 1.0), str(c[0]), c[2] as Color)
			x += 5.0 * PX + 8.0
			draw_string_outline(f, Vector2(x, 0.0), str(c[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, FS, 8, UiTokens.INK)
			draw_string(f, Vector2(x, 0.0), str(c[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, FS, c[2] as Color)
			x += f.get_string_size(str(c[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, FS).x + 22.0

	func _icon(at: Vector2, id: String, col: Color) -> void:
		var rows: Array = ICONS[id] as Array
		for pass_i: int in range(2):
			for y: int in range(rows.size()):
				for x: int in range(5):
					if str(rows[y])[x] != "#": continue
					var r := Rect2(at + Vector2(float(x), float(y)) * PX, Vector2(PX, PX))
					if pass_i == 0: draw_rect(r.grow(3.0), UiTokens.INK)
					else: draw_rect(r, VeyrathSoulEyeFx.VIOLET if id == "heal" and x == 4 - y else col)   # the heart is struck through


static func attach(h: BattleHUD, f: BattleFSM) -> VeyrathSoulEyeHud:
	var old: VeyrathSoulEyeHud = h.get_node_or_null("VeyrathSoulEyeHud") as VeyrathSoulEyeHud
	if old != null:
		old.fsm = f
		return old
	var v := VeyrathSoulEyeHud.new()
	v.name = "VeyrathSoulEyeHud"
	v.hud = h
	v.fsm = f
	h.add_child(v)
	v._build()
	return v


func _build() -> void:
	_row = _Row.new()
	_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.floating_layer.add_child(_row)
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("enemy_passive", _on_passive)
	bus.connect("battle_state_changed", _on_state)
	bus.connect("defense_resolved", _on_defense)
	(func() -> void: fx = VeyrathSoulEyeFx.make(hud)).call_deferred()   # the battle world may still be adding its children


func _on_state(state: int) -> void:
	if fx == null: return
	if state != BattleFSM.State.ENEMY_TELEGRAPH:
		if state in [BattleFSM.State.PLAYER_DECISION, BattleFSM.State.BATTLE_VICTORY, BattleFSM.State.BATTLE_DEFEAT, BattleFSM.State.BATTLE_INIT] \
				and fx.state in ["fly", "latched", "bound", "anchor"]:
			fx.clear()   # the attack ended with the chain still out (a stagger cut it short)
		return
	_serial += 1
	_outcome = {}
	var atk: Dictionary = fsm.active_attack
	var spd: float = maxf(0.1, float(atk.get("speed", 1.0)))
	var hold: float = float(fsm.moves.hold_ms(fsm)) / 1000.0
	var hits: Array = atk.get("hits", []) as Array
	for i: int in range(hits.size()):
		var hit: Dictionary = hits[i] as Dictionary
		var t_imp: float = hold + float(hit.get("impactTimeMs", 0)) / 1000.0
		match str(hit.get("souleye", "")):
			"beam": _at(t_imp - BEAM_LEAD / spd, i, fx.beam)
			"chain": _at(t_imp - VeyrathSoulEyeFx.FLY_SEC / spd, i, func() -> void: fx.throw(str(_outcome.get(i, ""))))
			"burst":
				_at(t_imp - TAUT_LEAD / spd, i, func() -> void: fx.taut = true)
				_at(t_imp, i, fx.burst)


func _at(t: float, idx: int, action: Callable) -> void:
	get_tree().create_timer(maxf(0.01, t)).timeout.connect(_fire.bind(_serial, idx, action))


## The hit's own effect plays even when the hero met it early (an early dodge, the last hit parried: the FSM has moved on), but never for
## a hit the attack no longer has (the chain perfectly dodged) or for an attack that is over.
func _fire(serial: int, idx: int, action: Callable) -> void:
	if serial != _serial or idx >= (fsm.active_attack.get("hits", []) as Array).size() or fsm.current_state in [BattleFSM.State.BATTLE_DEFEAT, BattleFSM.State.REVIVE_PROMPT, BattleFSM.State.BATTLE_VICTORY]: return
	action.call()


## The defence of a hit of this attack (the FSM still points at it).
func _on_defense(result: String, _dmg: int) -> void:
	var hits: Array = fsm.active_attack.get("hits", []) as Array
	if fx == null or fsm.hit_index >= hits.size(): return
	var kind: String = str((hits[fsm.hit_index] as Dictionary).get("souleye", ""))
	var parried: bool = result in ["PARRY", "PERFECT_PARRY"]
	match kind:
		"beam":
			if result == "HIT": fx.beam_hit()
			elif parried: VfxKit.later(hud, UnitActor.CLASH_LEAD_SEC, func() -> void: fx.deflect(_contact()))
		"chain":
			if fx.state == "": _outcome[fsm.hit_index] = result   # met before it was thrown
			else: fx.outcome(result)
		"burst":
			fx.taut = false
			if parried: VfxKit.later(hud, UnitActor.CLASH_LEAD_SEC, func() -> void: fx.cut(_contact()))


## Where the katana meets what comes at it (as ClashFx: 40% up the blade once the parry stroke has put it there).
func _contact() -> Vector2:
	var rv: Variant = hud.hero_actor.get("_rig")
	if rv != null and (rv as RigView).rig.current == "parry": return (rv as RigView).blade_world(0.4)
	return hud.hero_actor.global_position + Vector2(110.0, -175.0)


func _call(txt: String, col: Color, size: int, on_enemy: bool = false, dy: float = 0.0) -> void:
	var a: UnitActor = hud.enemy_actor if on_enemy else hud.hero_actor
	hud._spawn_floating_text(txt, a.position + Vector2(0.0, CALL_Y + dy), col, size)


func _on_passive(kind: String, value: int) -> void:
	if not kind.begins_with("souleye_") or fx == null: return
	var chest: Vector2 = hud.hero_actor.to_global(Vector2(0.0, -190.0))
	match kind:
		"souleye_heal_block":
			_call("HEAL BLOCKED", HEAL_COL, 40)
			_call(Loc.t("HEALING -%d%% %d TURNS") % [roundi(100.0 * (1.0 - _mult("HEAL_BLOCK", "healMult"))), value], HEAL_COL, 26, false, 46.0)
			VfxKit.flare(fx.get_parent(), chest, HEAL_COL, 150.0, 0.3)
		"souleye_weaken":
			_call("WEAKENED", WEAK_COL, 40)
			_call(Loc.t("DAMAGE -%d%% %d TURNS") % [roundi(100.0 * (1.0 - _mult("WEAKEN", "dmgMult"))), value], WEAK_COL, 26, false, 46.0)
			VfxKit.flare(fx.get_parent(), chest, WEAK_COL, 150.0, 0.3)
		"souleye_bind":
			_call("BOUND: PARRY ONLY", BIND_COL, 40)
		"souleye_break":
			_serial += 1   # the attack ends here: nothing more of it plays
			_call("CHAIN BROKEN!", BIND_COL, 46)
			_call("COMBO BROKEN", UiTokens.EMBER_LIGHT, 36, true, 40.0)
			VfxKit.later(hud, 0.1, func() -> void: hud.enemy_actor.play_clip("atk_souleye_break"))
		"souleye_drain":
			fx.drain()
			_call("SOUL DRAIN", VeyrathSoulEyeFx.VIOLET, 36, true, 30.0)
		"souleye_weak_hit":
			hud._spawn_floating_text(Loc.t("WEAKENED -%d%%") % value, hud.enemy_actor.position + Vector2(0.0, -230.0), WEAK_COL, 30)
		"souleye_heal_cut":
			_call(Loc.t("HEAL BLOCKED -%d") % value, HEAL_COL, 32, false, 80.0)
	_poll = 0.0


func _mult(kind: String, key: String) -> float:
	for st: Variant in fsm._statuses["player"]:
		if typeof(st) == TYPE_DICTIONARY and str((st as Dictionary).get("type", "")) == kind: return float((st as Dictionary).get(key, 1.0))
	return 1.0


func _process(delta: float) -> void:
	if hud == null or fsm == null or _row == null: return
	_row.position = hud.hero_actor.position + Vector2(0.0, HeroRows.y(hud, "souleye", not _row.chips.is_empty()))
	_row.position.x = maxf(_row.position.x, 24.0 + _row.width * 0.5)   # a long row stays on the screen
	_poll -= delta
	if _poll > 0.0: return
	_poll = 0.1
	var chips: Array = []
	var hb: int = VeyrathSoulEye.turns(fsm, VeyrathSoulEye.HEAL_BLOCK)
	var wk: int = VeyrathSoulEye.turns(fsm, VeyrathSoulEye.WEAKEN)
	if hb > 0: chips.append(["heal", Loc.t("HEAL BLOCK %d") % hb, HEAL_COL])
	if wk > 0: chips.append(["weak", Loc.t("WEAK %d") % wk, WEAK_COL])
	if VeyrathSoulEye.bound(fsm): chips.append(["bind", Loc.t("BOUND"), BIND_COL])
	if fsm.player_hp <= 0: chips = []
	if str(chips) != str(_row.chips):
		_row.chips = chips
		_row.queue_redraw()
