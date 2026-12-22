class_name PassiveHud
extends Node
## The battle screen's side of EnemyPassives (EventBus.enemy_passive). On the hero: the Bleed stacks under its feet (three blood drops, lit as they
## land; under, so the damage numbers never cover them) and the Rust count beside them, a rust tint on the body while Rust lasts; blood dripping off the body while stacks run, rust flakes falling while Rust lasts; a spurt and
## "BLEED 2/3" per stack; at the burst, a spray of blood and rust, a cross flare and "RUSTED"; a heal it cut says "HEAL HALVED". On the enemy:
## Spined Carapace, the spines glowing (EnemyRigGlow) with a call over its head while it is braced, sparks and "RESISTED" when a leap hits it.
## BattleHUD attaches it once per fight (like CombatMechHud); a second attach only rebinds the FSM. No rings or domes.

const BLEED_COL: Color = Color("d8323c")
const RUST_COL: Color = Color("d07a3a")
const RUST_DARK: Color = Color("6b3a1c")
const CHEST: Vector2 = Vector2(0.0, -190.0)   # the hero's chest, in its actor's space
const PX: float = 6.0                          # world px per art pixel of the hero's rig
const RUST_TINT: Color = Color(1.0, 0.84, 0.72)

var hud: BattleHUD
var fsm: BattleFSM
var _chips: _Chips
var _call: VBoxContainer
var _drip: CPUParticles2D
var _flakes: CPUParticles2D
var _spurt: CPUParticles2D
var _spray: CPUParticles2D
var _poll: float = 0.0


## BLEED and its blood drops, then RUST n, drawn in place (the drops are no font glyphs) and centred on the node's position (the text baseline).
class _Chips extends Control:
	const DROP: Array[String] = ["..#..", "..#..", ".###.", ".###.", "#####", "#####", ".###."]
	const RED: Color = Color("d8323c")
	const RUST: Color = Color("d07a3a")
	const FS: int = 28
	const PX: float = 5.0
	var stacks: int = 0
	var total: int = 3
	var rust: int = 0

	func _draw() -> void:
		var f: Font = UiTokens.bold_font()
		var bleed_txt: String = Loc.t("BLEED")
		var bleed_w: float = f.get_string_size(bleed_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, FS).x + 12.0 + float(total) * 6.0 * PX
		var rust_txt: String = Loc.t("RUST %d") % rust
		var w: float = (bleed_w if stacks > 0 else 0.0) + (20.0 if stacks > 0 and rust > 0 else 0.0) + (f.get_string_size(rust_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, FS).x if rust > 0 else 0.0)
		var x: float = -w * 0.5
		if stacks > 0:
			_text(f, Vector2(x, 0.0), bleed_txt, RED)
			x += f.get_string_size(bleed_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, FS).x + 12.0
			for i: int in range(total):
				_drop(Vector2(x, -7.0 * PX + 2.0), i < stacks)
				x += 6.0 * PX
			x += 20.0
		if rust > 0:
			_text(f, Vector2(x, 0.0), rust_txt, RUST)

	func _text(f: Font, at: Vector2, s: String, col: Color) -> void:
		draw_string_outline(f, at, s, HORIZONTAL_ALIGNMENT_LEFT, -1, FS, 8, UiTokens.INK)
		draw_string(f, at, s, HORIZONTAL_ALIGNMENT_LEFT, -1, FS, col)

	func _drop(at: Vector2, lit: bool) -> void:
		for pass_i: int in range(2):   # an ink outline first, then the drop
			for y: int in range(DROP.size()):
				for x: int in range(5):
					if DROP[y][x] != "#": continue
					var r := Rect2(at + Vector2(float(x), float(y)) * PX, Vector2(PX, PX))
					if pass_i == 0:
						draw_rect(r.grow(3.0), UiTokens.INK)
						continue
					var c: Color = RED if lit else UiTokens.STONE_600
					if lit and x == 1 and y == 4: c = Color("ff9aa0")   # a glint
					elif lit and y == 6: c = UiTokens.BLOOD
					draw_rect(r, c)


static func attach(h: BattleHUD, f: BattleFSM) -> PassiveHud:
	MiasmaHud.attach(h, f)   # Veyrath's Tử Khí row (shows nothing for other enemies)
	VeyrathRendHud.attach(h, f)   # Veyrath's Daze and Armor Break (his Bleed shows in the row here)
	VeyrathGaleHud.attach(h, f)   # Veyrath's Mù Mờ row, Vũ Dực Hắc Phong's gusts and the torn buff (nothing for other enemies)
	VeyrathSoulEyeHud.attach(h, f)   # Veyrath's Nhãn Hồn Phệ Mệnh: eye beams, soul chain, the curse chips
	VeyrathFrenzyHud.attach(h, f)   # Veyrath's Loạn Trảm Oan Hồn: Lá Chắn Hồn Cốt on him, Xé Giáp on the hero
	VeyrathGraveHud.attach(h, f)   # Mưa Khí Mộ Địa's mist, ground tells, phantom scythe, "BUFFS -1 TURN" (nothing for other enemies)
	VeyrathNightfallHud.attach(h, f)   # Veyrath's Đêm Tàn Cánh Rách: the dark sky, the spikes, Fear (nothing for other attacks)
	VaelorFlurryHud.attach(h, f)   # a hit's "bleedFx" as its Bleed takes hold (Vaelor's Mưa Lưỡi Kiếm Đỏ; nothing for other hits)
	VaelorRiftHud.attach(h, f)   # Vaelor's Sóng Hư Không: the fissure, the ground tells, the stone columns (nothing for other attacks)
	VaelorRoarHud.attach(h, f)   # Vaelor's Gầm Thét Long Tộc: the sonic rings, the hero's glitch, ROAR n/3 (nothing for other attacks)
	WardenHud.attach(h)   # Althea's embers, flames and marks
	BastionHud.attach(h, f)   # Aldric's statuses: the rows under the enemy and under him, the calls (nothing for other heroes)
	var old: PassiveHud = h.get_node_or_null("PassiveHud") as PassiveHud
	if old != null:
		old.fsm = f
		old._sync()
		return old
	var p := PassiveHud.new()
	p.name = "PassiveHud"
	p.hud = h
	p.fsm = f
	h.add_child(p)
	p._build()
	return p


func _build() -> void:
	_chips = _Chips.new()
	_chips.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.floating_layer.add_child(_chips)
	_call = VBoxContainer.new()
	_call.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_call.add_theme_constant_override("separation", -6)
	for t: Array in [["SPINED CARAPACE", "heading", UiTokens.EMBER_LIGHT], ["LEAP SKILLS -30%", "caption", UiTokens.TEXT]]:
		var l := Label.new()
		l.text = str(t[0])
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		UiTokens.style(l, str(t[1]), t[2] as Color)
		_call.add_child(l)
	_call.visible = false
	hud.floating_layer.add_child(_call)
	get_tree().root.get_node("EventBus").connect("enemy_passive", _on_passive)
	_build_fx.call_deferred()   # the battle world may still be adding its children when the HUD attaches


func _build_fx() -> void:
	var world: Node = hud.hero_actor.get_parent()
	var px: ImageTexture = EnemyFxKit.pixel()
	_drip = _emitter(world, EnemyFxKit.pixel(1, 2), 10, 0.8, Vector2(0, 700), Vector2.DOWN, 10.0, 20.0, 60.0, EnemyFxKit.fade([BLEED_COL, BLEED_COL, UiTokens.BLOOD, Color(UiTokens.BLOOD_DARK, 0.0)]))
	_flakes = _emitter(world, px, 16, 1.8, Vector2(25, 80), Vector2(0.4, 1.0), 60.0, 10.0, 40.0, EnemyFxKit.steps([RUST_COL, RUST_COL, RUST_DARK, Color(RUST_DARK, 0.0)]))
	for e: CPUParticles2D in [_drip, _flakes]:
		e.one_shot = false
		e.explosiveness = 0.0
		e.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
		e.emission_rect_extents = Vector2(44.0, 80.0)
	_spurt = _emitter(world, px, 26, 0.6, Vector2(0, 1100), Vector2(-1.0, -0.7), 35.0, 220.0, 480.0, EnemyFxKit.fade([Color("ff6a6a"), BLEED_COL, UiTokens.BLOOD, Color(UiTokens.BLOOD, 0.0)]))
	_spray = _emitter(world, px, 46, 0.9, Vector2(0, 980), Vector2(0.0, -1.0), 110.0, 220.0, 620.0, EnemyFxKit.steps([BLEED_COL, UiTokens.BLOOD, RUST_COL, RUST_DARK, Color(RUST_DARK, 0.0)]))
	_spray.color_initial_ramp = EnemyFxKit.steps([BLEED_COL, BLEED_COL, RUST_COL])
	_sync()


func _emitter(parent: Node, tex: Texture2D, amount: int, life: float, grav: Vector2, dir: Vector2, spread: float, vmin: float, vmax: float, ramp: Gradient) -> CPUParticles2D:
	var e: CPUParticles2D = EnemyFxKit.emitter(parent, tex, amount, life, grav, dir, spread, vmin, vmax, PX, PX * 1.6, ramp)
	e.z_as_relative = false
	e.z_index = 40
	return e


## A fight (or a node) starts: the chips and the spines show the FSM as it is now (stacks and Rust carried from the last node).
func _sync() -> void:
	_set_braced(fsm.passives.braced)
	_poll = 0.0
	_process(0.0)


func _set_braced(on: bool) -> void:
	_call.visible = on
	var g: EnemyRigGlow = _glow()
	if g != null: g.on = on
	if on:
		_call.scale = Vector2(1.5, 1.5)
		_call.create_tween().tween_property(_call, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _glow() -> EnemyRigGlow:
	var rv: RigView = hud.enemy_actor.rig_view()
	return rv.rig.efx.glow if rv != null and rv.rig.efx != null else null


func _chest() -> Vector2:
	return hud.hero_actor.to_global(CHEST)


func _on_passive(kind: String, value: int) -> void:
	var at: Vector2 = hud.hero_actor.position + Vector2(0.0, -300.0)
	match kind:
		"bleed":
			if _spurt != null: EnemyFxKit.fire(_spurt, _chest())
			hud._spawn_floating_text(Loc.t("BLEED %d/%d") % [value, int(fsm.passives.rust.get("burstAt", 3))], at, BLEED_COL, 34)
		"rust":
			if _spray != null: EnemyFxKit.fire(_spray, _chest())
			var host: Node = hud.get_parent().get_node_or_null("BattleJuiceController")
			if host != null:
				VfxKit.flare(host, _chest(), RUST_COL, 150.0, 0.5, 0.35)
			hud._spawn_floating_text(Loc.t("RUSTED: HEALING -%d%%") % roundi(100.0 * (1.0 - float(fsm.passives.rust.get("healMult", 0.5)))), at + Vector2(0, -40), RUST_COL, 36)
			hud.get_tree().root.get_node("EventBus").emit_signal("camera_shake_requested", 8.0, 0.16)
		"rust_heal":
			hud._spawn_floating_text("HEAL HALVED", hud.hero_actor.position + Vector2(0.0, -340.0), RUST_COL, 30)
		"carapace":
			_set_braced(value > 0)
		"carapace_hit":
			var g: EnemyRigGlow = _glow()
			if g != null: g.glance()
			hud._spawn_floating_text(Loc.t("RESISTED -%d%%") % value, hud.enemy_actor.position + Vector2(0.0, -190.0), UiTokens.EMBER_LIGHT, 34)   # mid-body: under the damage number and the call
	_poll = 0.0


func _process(delta: float) -> void:
	if hud == null or fsm == null or _drip == null: return
	_chips.position = hud.hero_actor.position + Vector2(0.0, HeroRows.y(hud, "bleed", _chips.stacks > 0 or _chips.rust > 0))
	_call.position = hud.enemy_actor.position + Vector2(-_call.size.x * 0.5, -455.0)
	_call.pivot_offset = _call.size * 0.5
	_drip.global_position = _chest()
	_flakes.global_position = _chest() + Vector2(0.0, -40.0)
	_poll -= delta
	if _poll > 0.0: return
	_poll = 0.1
	var n: int = EnemyPassives.stacks(fsm._statuses["player"] as Array) + VeyrathRend.bleeds(fsm._statuses["player"] as Array)
	var r: int = EnemyPassives.rust_turns(fsm)
	var alive: bool = fsm.player_hp > 0
	if n > 0 and n != _chips.stacks: _drip.amount = 6 + 5 * mini(n, 3)   # more stacks, a heavier drip
	_drip.emitting = n > 0 and alive
	_flakes.emitting = r > 0 and alive
	if (r > 0) != (_chips.rust > 0):   # the body takes a rust tint while it lasts (only the alpha of visual_root is animated elsewhere)
		var vr: Node2D = hud.hero_actor.visual_root
		var t: Color = RUST_TINT if r > 0 else Color.WHITE
		vr.modulate = Color(t.r, t.g, t.b, vr.modulate.a)
	if n != _chips.stacks or r != _chips.rust:
		_chips.stacks = n
		_chips.rust = r
		_chips.total = maxi(1, int(fsm.passives.rust.get("burstAt", 3))) if not fsm.passives.rust.is_empty() else maxi(1, n)   # no Rust passive: one drop a Bleed
		_chips.queue_redraw()
	if _call.visible != fsm.passives.braced: _set_braced(fsm.passives.braced)
